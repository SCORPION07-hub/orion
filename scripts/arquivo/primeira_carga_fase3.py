# ARQUIVADO (Wave 2a, 10/12/2026) — NÃO EXECUTAR.
# Ver scripts/arquivo/README.md. Este script lê o holdout sem
# HoldoutSession (H1/P-38) e é recusado pela guarda atual.
# Preservado como registro histórico (git log --follow).
"""Primeira carga da Fase 3: reexecução de EXP-1/EXP-2 no desenvolvimento.

Uso:
    .venv/bin/python scripts/primeira_carga_fase3.py [--db PATH] [--no-checkpoint]

O que faz (nesta ordem):
  1. Pré-verificação: contagens por tabela + verify_integrity() no
     banco indicado (o padrão é o banco REAL).
  2. Para cada uma das 7 séries: carrega o histórico de 4 anos,
     trunca no início do holdout (split_development, 24 meses de
     desenvolvimento) e registra os contextos ctx-v1 do segmento.
  3. Registra as hipóteses de REPLICAÇÃO (origem "humano",
     pré-registradas antes de qualquer teste) e reexecuta EXP-1
     (14 combinações, família m=14) e EXP-2 (V2 em BTC 1h, m=1)
     SOMENTE no desenvolvimento, pelo laboratório. Os números
     antigos (storage/reports/reevaluation_lab_4y_2026-12-06.json
     e exp2_2026-12-06.json) são referência de REGRESSÃO, não
     validação independente: n_trades exato e total_return/R1/
     bootstrap dentro de 1e-9 relativo. Qualquer divergência
     interrompe a carga com erro.
  4. Motor: learn() + propose_hypotheses() sobre as avaliações.
  5. Seletor: recommend() para cada (símbolo, timeframe).
  6. Monitor: snapshot_performance() por combinação + relatório.
  7. Pós-verificação: contagens + verify_integrity() + checkpoint
     (salvo --no-checkpoint).

HOLDOUT FECHADO: nenhuma etapa lê o segmento de validação. O
laboratório recusa segment="holdout". Nada aqui opera com
dinheiro real.

Ensaio: rode primeiro com --db <banco temporário> e
--no-checkpoint; só depois rode sem argumentos (banco real).
O script é idempotente nos registros de identidade: reexecutar
não duplica experimentos (identidade determinística), contextos
(por as_of), aprendizados nem hipóteses (por título/statement).
Recomendações e snapshots acumulam por rodada, por desenho
(são registros datados, não duplicatas).
"""
import argparse
import json
import sys
from datetime import date, datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from core.memory import APPEND_TABLES, Memory  # noqa: E402
from data.history import load_history  # noqa: E402
from learning import context as ctx_mod  # noqa: E402
from learning import engine as engine_mod  # noqa: E402
from learning import lab as lab_mod  # noqa: E402
from learning import monitor as monitor_mod  # noqa: E402
from learning import selector as selector_mod  # noqa: E402
from strategies import macd_signals, trend_rsi_signals  # noqa: E402
from strategies.holdout import prepare_segment, split_development  # noqa: E402
from strategies.trend_rsi_breakout import generate_signals as v2_signals  # noqa: E402

REPO = Path(__file__).resolve().parent.parent
REAL_DB = REPO / "storage" / "memory" / "orion_memory.sqlite"
WARM_UP = 250
DEV_MONTHS = 24
HOLDOUT_MONTHS = 12
TOL = 1e-9

# (símbolo, fonte, timeframe, treino WF, teste WF) — mesma ordem de
# scripts/reevaluate_lab.py.
ASSETS = [
    ("BTC", "coinbase", "1h", 4320, 2160),
    ("BTC", "coinbase", "1d", 250, 125),
    ("ETH", "coinbase", "1d", 250, 125),
    ("PETR4", "brapi", "1d", 250, 125),
    ("VALE3", "brapi", "1d", 250, 125),
    ("HGLG11", "yahoo", "1d", 250, 125),
    ("MXRF11", "yahoo", "1d", 250, 125),
]

# (nome da estratégia no relatório, strategy_name, version, signal_fn,
#  offset do R1, família)
STRATEGIES = [
    ("TrendRSI", "trend_rsi", "v1.0.0", trend_rsi_signals, 0, 14),
    ("MACD", "macd", "v1.0.0", macd_signals, 1, 14),
]
V2 = ("TrendRSI-Breakout", "trend_rsi_breakout", "v2.0.0", v2_signals, 1, 1)


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def _counts(memory) -> dict:
    return {t: memory.count(t) for t in APPEND_TABLES}


def _close_enough(obtido, esperado, tol=TOL) -> bool:
    if obtido is None and esperado is None:
        return True
    if obtido is None or esperado is None:
        return False
    if esperado == 0:
        return abs(obtido) <= tol
    return abs(obtido - esperado) / abs(esperado) <= tol


def _check_regression(rotulo, resultado, esperado) -> list:
    """Compara o resultado do laboratório com o JSON de referência."""
    erros = []
    dev = esperado["development"]
    if resultado["n_trades"] != dev["n_trades"]:
        erros.append(
            f"{rotulo}: n_trades {resultado['n_trades']} != "
            f"{dev['n_trades']} (esperado)")
    if not _close_enough(resultado["total_return"], dev["total_return"]):
        erros.append(
            f"{rotulo}: total_return {resultado['total_return']} != "
            f"{dev['total_return']} (esperado)")
    r1_esp = esperado["r1"]["pvalue"] if esperado["r1"] else None
    if not _close_enough(resultado["r1_pvalue"], r1_esp):
        erros.append(
            f"{rotulo}: r1_pvalue {resultado['r1_pvalue']} != "
            f"{r1_esp} (esperado)")
    boot_esp = esperado["bootstrap"]
    ci_esp = boot_esp.get("ci_low") if isinstance(boot_esp, dict) else None
    if not _close_enough(resultado["bootstrap_ci_low"], ci_esp):
        erros.append(
            f"{rotulo}: bootstrap_ci_low {resultado['bootstrap_ci_low']} "
            f"!= {ci_esp} (esperado)")
    return erros


def _get_or_register_hypothesis(memory, title, statement, criteria):
    """Hipótese de replicação: reusa a existente (por título) ou registra.

    A identidade do experimento depende do hypothesis_id; sem
    reuso, cada reexecução do script criaria uma hipótese nova e
    o laboratório não reconheceria a duplicata. Com reuso, a
    segunda execução encontra os experimentos já registrados e é
    recusada como duplicata (nada é duplicado).
    """
    from core.contracts import HypothesisRecord
    for row in memory.fetch_all("hypotheses"):
        if row["title"] == title:
            return HypothesisRecord(
                hypothesis_id=row["hypothesis_id"],
                title=row["title"],
                statement=row["statement"],
                origin=row["origin"],
                preregistered_at=datetime.fromisoformat(
                    str(row["preregistered_at"]).replace("Z", "+00:00")),
                approval_criteria=tuple(
                    json.loads(row["approval_criteria_json"])),
                experiment_ids=())
    return lab_mod.register_hypothesis(
        memory, title, statement, criteria, origin="humano")


def _manifest_segmento(dev_seg, symbol, timeframe, source) -> dict:
    stamps = dev_seg["timestamp"]
    return {
        "symbol": symbol,
        "timeframe": timeframe,
        "source": source,
        "segment": "desenvolvimento",
        "rows": int(len(dev_seg)),
        "period_start": stamps.iloc[0].isoformat(),
        "period_end": stamps.iloc[-1].isoformat(),
    }


def _resultado_existente(memory, hypothesis_id: str) -> dict:
    """Resultado já registrado de um experimento (reexecução).

    Devolve o mesmo formato de ``run_experiment`` a partir das
    linhas armazenadas, para a comparação de regressão. Usado
    quando o laboratório recusa a reexecução como duplicata.
    """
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
        "ja_existia": True,
    }


def primeira_carga(db_path: Path, manifest_path, mirror_path,
                   checkpoint: bool) -> dict:
    memory = Memory(db_path, project_root=REPO,
                    manifest_path=manifest_path, mirror_path=mirror_path)
    relatorio = {"db": str(db_path), "started_at": _now_iso(),
                 "pre_counts": {}, "experimentos": [],
                 "erros_regressao": [], "aprendizados": 0,
                 "hipoteses_motor": 0, "recomendacoes": [],
                 "snapshots": 0, "post_counts": {}}
    try:
        pre = memory.verify_integrity(persist=False)
        if pre.verdict != "ok":
            raise RuntimeError(
                f"pré-verificação falhou: veredicto {pre.verdict}, "
                f"mismatches={list(pre.mismatches)}")
        relatorio["pre_counts"] = _counts(memory)
        print(f"pré-verificação ok: {pre.rows_checked} linhas, "
              f"checkpoint_ok={pre.checkpoint_ok}", flush=True)

        exp1 = json.loads((REPO / "storage" / "reports"
                           / "reevaluation_lab_4y_2026-12-06.json")
                          .read_text(encoding="utf-8"))
        exp1_por_serie = {(r["asset"], r["timeframe"]): r for r in exp1}
        exp2 = json.loads((REPO / "storage" / "reports"
                           / "exp2_2026-12-06.json")
                          .read_text(encoding="utf-8"))
        exp2_v2 = exp2["strategies"]["TrendRSI-Breakout V2"]

        for symbol, source, timeframe, train, test in ASSETS:
            df, _manifest = load_history(source, symbol, timeframe,
                                         period="4y")
            dev_start, dev_end = split_development(
                df, warm_up=WARM_UP, dev_months=DEV_MONTHS,
                holdout_months=HOLDOUT_MONTHS)
            dev_seg = prepare_segment(df, dev_start, dev_end, WARM_UP)
            # Contextos do segmento (para vincular os trades).
            ctx_ids = ctx_mod.record_contexts(
                memory, dev_seg, symbol, timeframe, warm_up=WARM_UP)
            ctx_map = {WARM_UP + k: cid
                       for k, cid in enumerate(ctx_ids)}
            # Em reexecução, os contextos já existem: reconstrói o
            # mapa a partir do banco (mesma ordem de iloc[250:]).
            if not ctx_map:
                rows = [r for r in memory.fetch_all("contexts")
                        if r["symbol"] == symbol
                        and r["timeframe"] == timeframe
                        and r["features_version"] == "ctx-v1"]
                rows.sort(key=lambda r: r["as_of"])
                ctx_map = {WARM_UP + k: r["context_id"]
                           for k, r in enumerate(rows)}
            print(f"{symbol} {timeframe}: {len(ctx_map)} contextos, "
                  f"segmento {len(dev_seg)} linhas", flush=True)
            manifest = _manifest_segmento(dev_seg, symbol, timeframe,
                                          source)
            combos = list(STRATEGIES)
            if symbol == "BTC" and timeframe == "1h":
                combos.append(V2)
            for nome, strat_name, version, fn, offset, family in combos:
                if nome == "TrendRSI-Breakout":
                    esperado = exp2_v2
                else:
                    esperado = exp1_por_serie[(symbol, timeframe)][
                        "strategies"][nome]
                rotulo = f"{symbol} {timeframe} {nome}"
                titulo = (f"Replicação EXP-1/EXP-2: {strat_name} "
                          f"{version} em {symbol} {timeframe} "
                          f"(desenvolvimento)")
                statement = (
                    f"A reexecução de {strat_name} {version} em {symbol} "
                    f"{timeframe} no desenvolvimento reproduz os "
                    f"resultados de referência: n_trades="
                    f"{esperado['development']['n_trades']} e "
                    f"total_return="
                    f"{esperado['development']['total_return']} "
                    f"(tolerância relativa 1e-9).")
                hip = _get_or_register_hypothesis(
                    memory, titulo, statement,
                    ("n_trades exato", "total_return dentro de 1e-9",
                     "R1 p-valor dentro de 1e-9",
                     "bootstrap IC inferior dentro de 1e-9"))
                config = lab_mod.LabConfig(
                    wf_train_size=train, wf_test_size=test,
                    family_m=family)
                try:
                    res = lab_mod.run_experiment(
                        memory, hip, dev_seg, fn, strat_name, version,
                        symbol, timeframe, "desenvolvimento",
                        config=config, data_manifest=manifest,
                        contexts=ctx_map, r1_seed_offset=offset)
                except lab_mod.DuplicateExperimentError:
                    # Reexecução: o experimento já existe; compara
                    # o registro armazenado (não duplica nada).
                    res = _resultado_existente(
                        memory, hip.hypothesis_id)
                erros = _check_regression(rotulo, res, esperado)
                relatorio["experimentos"].append({
                    "rotulo": rotulo, "experiment_id": res["experiment_id"],
                    "evaluation_id": res["evaluation_id"],
                    "ja_existia": res.get("ja_existia", False),
                    "n_trades": res["n_trades"],
                    "total_return": res["total_return"],
                    "profit_factor": res["profit_factor"],
                    "expectancy": res["expectancy"],
                    "r1_pvalue": res["r1_pvalue"],
                    "bootstrap_ci_low": res["bootstrap_ci_low"],
                    "wf_windows": res["wf_windows"],
                    "wf_windows_pf_gt_1": res["wf_windows_pf_gt_1"],
                    "erros_regressao": erros})
                relatorio["erros_regressao"].extend(erros)
                print(f"  {rotulo}: n={res['n_trades']} "
                      f"ret={res['total_return']:.6f} "
                      f"erros={erros}", flush=True)
                if erros:
                    raise RuntimeError(
                        f"regressão falhou em {rotulo}: {erros}")

        # Motor de aprendizado sobre as avaliações registradas.
        aprendizados = engine_mod.learn(memory)
        relatorio["aprendizados"] = len(aprendizados)
        hipoteses = engine_mod.propose_hypotheses(memory)
        relatorio["hipoteses_motor"] = len(hipoteses)
        print(f"motor: {len(aprendizados)} aprendizados, "
              f"{len(hipoteses)} hipóteses", flush=True)

        # Seletor: uma recomendação por (símbolo, timeframe).
        pares = sorted({(r["symbol"], r["timeframe"])
                        for r in memory.fetch_all("evaluations")})
        now = datetime.now(timezone.utc)
        for symbol, timeframe in pares:
            rows = [r for r in memory.fetch_all("contexts")
                    if r["symbol"] == symbol
                    and r["timeframe"] == timeframe]
            if rows:
                rows.sort(key=lambda r: r["as_of"])
                rec = selector_mod.recommend(
                    memory, symbol, timeframe, rows[-1]["context_id"], now)
                relatorio["recomendacoes"].append({
                    "symbol": symbol, "timeframe": timeframe,
                    "action": rec.action,
                    "strategy_name": rec.strategy_name})
        # Monitor: um snapshot por combinação.
        combos = sorted({(r["strategy_name"], r["strategy_version"],
                          r["symbol"], r["timeframe"])
                         for r in memory.fetch_all("evaluations")})
        for name, version, symbol, timeframe in combos:
            monitor_mod.snapshot_performance(
                memory, name, version, symbol, timeframe,
                "desenvolvimento", as_of=now)
            relatorio["snapshots"] += 1
        print(f"seletor: {relatorio['recomendacoes']}", flush=True)
        print(f"monitor: {relatorio['snapshots']} snapshots", flush=True)

        post = memory.verify_integrity(persist=False)
        if post.verdict != "ok":
            raise RuntimeError(
                f"pós-verificação falhou: veredicto {post.verdict}, "
                f"mismatches={list(post.mismatches)}")
        relatorio["post_counts"] = _counts(memory)
        print(f"pós-verificação ok: {post.rows_checked} linhas",
              flush=True)
        if checkpoint:
            info = memory.checkpoint()
            relatorio["checkpoint"] = info
            print(f"checkpoint: {info.get('checkpoint_id')} "
                  f"commit={info.get('publication_commit')}", flush=True)
        relatorio["finished_at"] = _now_iso()
        return relatorio
    finally:
        memory.close()


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Primeira carga da Fase 3 (reexecução EXP-1/EXP-2).")
    parser.add_argument("--db", type=Path, default=REAL_DB,
                        help="banco SQLite (padrão: banco real)")
    parser.add_argument("--no-checkpoint", action="store_true",
                        help="não escreve checkpoint (ensaio)")
    args = parser.parse_args()
    is_real = args.db.resolve() == REAL_DB.resolve()
    manifest = mirror = None
    if not is_real:
        # Ensaio: manifesto/espelho temporários, nunca os reais.
        tmp = args.db.parent
        manifest = tmp / "manifest.json"
        mirror = tmp / "mirror.json"
    relatorio = primeira_carga(args.db, manifest, mirror,
                               checkpoint=not args.no_checkpoint)
    out_dir = REPO / "storage" / "reports"
    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / (f"primeira_carga_fase3_{date.today().isoformat()}"
                     f"{'' if is_real else '_ensaio'}.json")
    out.write_text(json.dumps(relatorio, indent=2, ensure_ascii=False,
                              default=str), encoding="utf-8")
    print(f"relatório salvo em {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
