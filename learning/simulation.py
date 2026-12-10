"""Simulação contínua (Fase 3, sub-etapa 3.7).

Orquestra o ciclo completo do aprendizado:

Coletar -> Contextualizar -> Analisar -> Simular -> Avaliar ->
Registrar -> Aprender -> Validar -> Propor melhorias.

Uma rodada recebe uma lista de "trabalhos" (jobs), cada um com a
série já preparada (segmento de desenvolvimento ou validação), a
hipótese pré-registrada e a estratégia — e executa, em ordem:
contextos, experimentos (laboratório), aprendizados (motor),
propostas (evolução), recomendações (seletor), snapshots e
relatório (monitor).

Regras:
- NUNCA toca no holdout: o segmento de cada job é validado
  antes de qualquer trabalho (o laboratório também recusa).
- Tudo é simulação (origin="simulada" nos trades); nenhuma
  operação real, nenhuma ordem.
- Reexecução da mesma rodada não duplica experimentos
  (identidade determinística do laboratório); contextos,
  aprendizados e hipóteses também são deduplicados pelos
  módulos; recomendações e snapshots acumulam por rodada.
- Os dados "novos" (forward) de uma rodada ao vivo ainda não
  existem: coletar agora sobreporia a janela do holdout. A
  primeira rodada ao vivo aguarda dados posteriores ao fim do
  holdout. Até lá, as rodadas usam dados de desenvolvimento e
  séries sintéticas (testes).
"""
import json
from datetime import datetime, timezone

from learning import context as ctx_mod
from learning import engine as engine_mod
from learning import evolution as evolution_mod
from learning import lab as lab_mod
from learning import monitor as monitor_mod
from learning import selector as selector_mod

__all__ = ["run_cycle"]

_ALLOWED_SEGMENTS = ("desenvolvimento", "validacao")


def _now() -> datetime:
    return datetime.now(timezone.utc)


def run_cycle(memory, jobs, lab_config=None, as_of=None,
              report_dir="storage/reports") -> dict:
    """Executa uma rodada completa do ciclo de aprendizado.

    ``jobs``: lista de dicts com as chaves:
    - hypothesis: HypothesisRecord pré-registrado;
    - df: DataFrame OHLCV do segmento (com aquecimento incluído);
    - signal_fn: função que recebe o DataFrame com indicadores e
      devolve a coluna de sinais;
    - strategy_name, strategy_version, symbol, timeframe, source;
    - segment: "desenvolvimento" ou "validacao" ("holdout" é
      recusado antes de qualquer trabalho);
    - train, test: tamanhos do walk-forward;
    - family_m: int | None (família declarada antes);
    - r1_seed_offset: int (padrão 0);
    - data_manifest: dict | None (manifesto dos dados usados).

    Devolve o resumo da rodada: experimentos (com flag
    ``ja_existia`` nas reexecuções), aprendizados, hipóteses do
    motor, propostas de evolução, recomendações, snapshots e o
    caminho do relatório de monitoramento.
    """
    now = as_of if as_of is not None else _now()
    if now.tzinfo is None:
        now = now.replace(tzinfo=timezone.utc)
    for job in jobs:
        if job.get("segment") not in _ALLOWED_SEGMENTS:
            raise ValueError(
                "holdout recusado — a simulação contínua não avalia "
                f"o segmento {job.get('segment')!r} nesta fase")

    resumo = {"started_at": now.isoformat(), "experimentos": [],
              "aprendizados": 0, "hipoteses_motor": 0,
              "propostas_evolucao": 0, "recomendacoes": [],
              "snapshots": 0, "relatorio_monitoramento": None}
    config_base = lab_config or lab_mod.LabConfig()

    for job in jobs:
        symbol = job["symbol"]
        timeframe = job["timeframe"]
        df = job["df"]
        # 1. Contextualizar (deduplicado por as_of).
        ctx_ids = ctx_mod.record_contexts(
            memory, df, symbol, timeframe,
            warm_up=config_base.warm_up)
        ctx_map = {config_base.warm_up + k: cid
                   for k, cid in enumerate(ctx_ids)}
        if not ctx_map:
            rows = [r for r in memory.fetch_all("contexts")
                    if r["symbol"] == symbol
                    and r["timeframe"] == timeframe
                    and r["features_version"] == "ctx-v1"]
            rows.sort(key=lambda r: r["as_of"])
            ctx_map = {config_base.warm_up + k: r["context_id"]
                       for k, r in enumerate(rows)}
        # 2. Simular + avaliar + registrar (laboratório).
        config = lab_mod.LabConfig(
            fee_pct=config_base.fee_pct,
            slippage_bps=config_base.slippage_bps,
            warm_up=config_base.warm_up,
            min_warm_up=config_base.min_warm_up,
            initial_capital=config_base.initial_capital,
            r1_n_sims=config_base.r1_n_sims,
            r1_seed_base=config_base.r1_seed_base,
            bootstrap_seed=config_base.bootstrap_seed,
            bootstrap_n_resamples=config_base.bootstrap_n_resamples,
            wf_train_size=job.get("train", config_base.wf_train_size),
            wf_test_size=job.get("test", config_base.wf_test_size),
            family_m=job.get("family_m"),
            git_commit=config_base.git_commit)
        try:
            res = lab_mod.run_experiment(
                memory, job["hypothesis"], df, job["signal_fn"],
                job["strategy_name"], job["strategy_version"],
                symbol, timeframe, job["segment"], config=config,
                data_manifest=job.get("data_manifest"),
                contexts=ctx_map,
                r1_seed_offset=job.get("r1_seed_offset", 0))
            res = dict(res)
            res["ja_existia"] = False
        except lab_mod.DuplicateExperimentError:
            res = _resultado_existente(
                memory, job["hypothesis"].hypothesis_id)
            res["ja_existia"] = True
        res["rotulo"] = (f"{symbol} {timeframe} "
                         f"{job['strategy_name']} "
                         f"{job['strategy_version']}")
        resumo["experimentos"].append(res)

    # 3. Aprender (motor) e 4. Propor evolução (Nível 2).
    resumo["aprendizados"] = len(engine_mod.learn(memory, as_of=now))
    resumo["hipoteses_motor"] = len(
        engine_mod.propose_hypotheses(memory, as_of=now))
    resumo["propostas_evolucao"] = len(
        evolution_mod.propose_from_learnings(memory, as_of=now))

    # 5. Recomendar (seletor) por (símbolo, timeframe).
    pares = sorted({(job["symbol"], job["timeframe"]) for job in jobs})
    for symbol, timeframe in pares:
        rows = [r for r in memory.fetch_all("contexts")
                if r["symbol"] == symbol and r["timeframe"] == timeframe]
        if not rows:
            continue
        rows.sort(key=lambda r: r["as_of"])
        rec = selector_mod.recommend(
            memory, symbol, timeframe, rows[-1]["context_id"], now)
        resumo["recomendacoes"].append({
            "symbol": symbol, "timeframe": timeframe,
            "action": rec.action,
            "strategy_name": rec.strategy_name})

    # 6. Monitorar (snapshots + relatório). O segmento do snapshot
    # é o da avaliação mais recente da combinação.
    combos = sorted({(r["strategy_name"], r["strategy_version"],
                      r["symbol"], r["timeframe"])
                     for r in memory.fetch_all("evaluations")})
    for name, version, symbol, timeframe in combos:
        evs = [r for r in memory.fetch_all("evaluations")
               if (r["strategy_name"] == name
                   and r["strategy_version"] == version
                   and r["symbol"] == symbol
                   and r["timeframe"] == timeframe)]
        evs.sort(key=lambda r: (r["created_at"], r["seq"]))
        monitor_mod.snapshot_performance(
            memory, name, version, symbol, timeframe,
            evs[-1]["segment"], as_of=now)
        resumo["snapshots"] += 1
    resumo["relatorio_monitoramento"] = \
        monitor_mod.write_monitoring_report(memory, report_dir)
    resumo["finished_at"] = _now().isoformat()
    return resumo


def _resultado_existente(memory, hypothesis_id: str) -> dict:
    """Resultado já registrado (mesmo formato de run_experiment)."""
    exps = [r for r in memory.fetch_all("experiments")
            if r["hypothesis_id"] == hypothesis_id]
    if len(exps) != 1:
        raise RuntimeError(
            f"esperava 1 experimento para a hipótese {hypothesis_id}, "
            f"achei {len(exps)}")
    exp = exps[0]
    evs = [r for r in memory.fetch_all("evaluations")
           if r["experiment_id"] == exp["experiment_id"]]
    if len(evs) != 1:
        raise RuntimeError(
            f"esperava 1 avaliação para o experimento "
            f"{exp['experiment_id']}, achei {len(evs)}")
    ev = evs[0]
    summary = json.loads(exp["result_summary_json"])
    bootstrap = json.loads(ev["bootstrap_json"]) \
        if ev.get("bootstrap_json") else None
    return {
        "experiment_id": exp["experiment_id"],
        "evaluation_id": ev["evaluation_id"],
        "n_trades": ev["n_trades"],
        "total_return": ev["total_return"],
        "profit_factor": ev["profit_factor"],
        "expectancy": ev["expectancy"],
        "max_drawdown": ev["max_drawdown"],
        "r1_pvalue": ev["r1_pvalue"],
        "bootstrap_ci_low": bootstrap["ci_low"] if bootstrap else None,
        "bootstrap_ci_high": bootstrap["ci_high"] if bootstrap else None,
        "wf_windows": summary.get("wf_windows"),
        "wf_windows_pf_gt_1": summary.get("wf_windows_pf_gt_1"),
    }
