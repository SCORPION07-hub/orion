"""Simulação causal em grade (Fase 6) — somente simulação.

Grade a cada ``grade_minutes`` (ancorada no epoch: candle de abertura
com ``ts % (grade*60) == 0``), janela trailing completa, decisão
estritamente causal (só candles até o fechamento da grade), entrada =
open do candle seguinte à decisão, expiração = close do candle que
fecha ``expiry_minutes`` após o instante da decisão. Desfecho
win/loss/tie (empate devolve a unidade, menos custo), payout e custo
do config, risco do motor aplicado e persistente ao longo da grade.

Tudo é registrado no ``SystemRegistry`` do diretório dado: decisão
ANTES do desfecho (registros separados, desfecho referencia
``decision_id``), e um resumo final. Diretórios dentro de
``storage/fase5`` ou ``storage/history_4y`` são recusados — simulação
nunca escreve na base prospectiva histórica nem no holdout.

Determinístico: mesmos candles + mesmo config => mesmo relatório,
exceto ``executado_em`` (rotulado). Sem estimador treinado, todas as
decisões são AGUARDAR (correto: sem calibração não há vantagem
demonstrada) — os sinais por estratégia ainda são reportados como
hipóteses, com desfecho hipotético rotulado, sem virar operação.

Isto NÃO comprova rentabilidade: é encanamento de simulação sobre os
dados fornecidos (origem rotulada sintético/histórico/fixture).
"""
from __future__ import annotations

import hashlib
import time
from collections import Counter, defaultdict

from binary import BinaryEngine, EngineConfig, ProbabilityEstimator
from binary.ev import breakeven_p
from binary.risk import BinaryRiskState

from .config import SystemConfig
from .pipeline import decisao_dict, input_hash_candles
from .registro import SystemRegistry, recusar_diretorio_protegido


def _desfecho(direcao: int, entrada: float, expiracao: float,
              payout: float, custo: float):
    if expiracao == entrada:
        return "tie", -custo
    venceu = (expiracao > entrada) == (direcao > 0)
    return ("win", payout - custo) if venceu else ("loss", -1.0 - custo)


def _metricas_operacoes(ops, payout):
    """ops: lista de (resultado, pnl) em ordem cronológica."""
    n = len(ops)
    wins = sum(1 for r, _ in ops if r == "win")
    losses = sum(1 for r, _ in ops if r == "loss")
    ties = sum(1 for r, _ in ops if r == "tie")
    decisivas = wins + losses
    pnl_total = sum(p for _, p in ops)
    # Drawdown máximo da curva acumulada, em unidades.
    acumulado = pico = drawdown = 0.0
    for _, pnl in ops:
        acumulado += pnl
        pico = max(pico, acumulado)
        drawdown = max(drawdown, pico - acumulado)
    return {
        "n": n, "wins": wins, "losses": losses, "ties": ties,
        "win_rate_decisiva": (wins / decisivas) if decisivas else None,
        "ev_por_operacao": (pnl_total / n) if n else None,
        "pnl_unidades": pnl_total,
        "drawdown_maximo": drawdown,
        "breakeven": breakeven_p(payout),
    }


def run_simulation(candles, config: SystemConfig | None = None,
                   registry_dir=None, origem: str = "historico",
                   estimator=None) -> dict:
    """Roda a simulação e devolve o relatório (dict serializável)."""
    cfg = config or SystemConfig()
    candles = sorted(list(candles or ()), key=lambda c: c.ts)
    if origem not in ("historico", "sintetico", "fixture", "mock"):
        raise ValueError(
            f"origem de simulação inválida: {origem!r} (simulação nunca "
            "é 'mercado_atual')")
    # Rótulo honesto a partir da fonte das candles.
    fontes = {c.source for c in candles if c.source}
    if any(f.startswith("sintetico") for f in fontes):
        origem = "sintetico"
    elif any(f.startswith("fixture") for f in fontes):
        origem = "fixture"
    elif any(f.startswith("mock") for f in fontes):
        origem = "mock"

    destino = registry_dir if registry_dir is not None \
        else cfg.data_dir / "simulacao"
    recusar_diretorio_protegido(destino)
    registry = SystemRegistry(destino)

    simbolos = {c.symbol for c in candles}
    if len(simbolos) > 1:
        raise ValueError(f"candles de símbolos misturados: "
                         f"{sorted(simbolos)}")
    symbol = candles[0].symbol if candles else cfg.symbol
    por_ts = {c.ts: c for c in candles}
    if len(por_ts) != len(candles):
        raise ValueError("candles duplicados por ts na simulação")

    engine = BinaryEngine(
        EngineConfig(expiry_minutes=cfg.expiry_minutes),
        probability_estimator=estimator or ProbabilityEstimator())
    risk_state = BinaryRiskState()
    grade_s = cfg.grade_minutes * 60
    expiry_s = cfg.expiry_minutes * 60
    hash_entrada = input_hash_candles(candles)
    run_id = "sim-" + hashlib.sha256(
        f"{hash_entrada}|{cfg.symbol}|{cfg.payout}|"
        f"{cfg.expiry_minutes}|{cfg.grade_minutes}|"
        f"{cfg.trailing_candles}|{cfg.custo_por_operacao}|{origem}"
        .encode()).hexdigest()[:16]

    decisoes = []
    distribuicao = Counter()
    ops_operativas = []          # (resultado, pnl) cronológico
    janelas_operativas = []      # (entrada_ts, expiracao_ts) p/ n_eff
    por_estrategia = defaultdict(list)   # nome -> [(resultado, pnl)]
    por_regime = defaultdict(list)       # trend -> [(resultado, pnl)]
    n_por_regime = Counter()
    sinais_por_regime = Counter()

    for i, candle in enumerate(candles):
        if candle.ts % grade_s != 0:
            continue
        if i + 1 < cfg.trailing_candles:
            continue  # trailing completo exigido (contexto consistente)
        decision_ts = candle.close_ts
        entrada_ts = decision_ts            # open do candle seguinte
        expiracao_ts = decision_ts + expiry_s
        candle_entrada = por_ts.get(entrada_ts)
        candle_expiracao = por_ts.get(expiracao_ts - 60)
        if candle_entrada is None or candle_expiracao is None:
            continue  # sem futuro completo p/ rotular: não decide
        janela = candles[i + 1 - cfg.trailing_candles:i + 1]
        # Causalidade: janela termina no candle da grade; nada depois
        # de decision_ts entra na decisão.
        result = engine.decide(janela, payout=cfg.payout,
                               now=decision_ts, risk_state=risk_state,
                               symbol=symbol)
        registro_decisao = decisao_dict(
            result, origem=origem,
            input_hash=input_hash_candles(janela), alertas=[],
            monitor_estado="simulacao", registrado_em=decision_ts,
            candles=janela)
        registro_decisao["run_id"] = run_id
        registro_decisao["candles_recentes"] = []  # não inflar o livro
        registry.append("decisao", registro_decisao)

        distribuicao[result.decision.value] += 1
        trend = result.context.trend if result.context else "indefinida"
        n_por_regime[trend] += 1
        entrada = candle_entrada.open
        expiracao = candle_expiracao.close

        # Hipóteses por estratégia: desfecho hipotético rotulado,
        # mesmo quando a decisão agregada é AGUARDAR.
        for sinal in result.strategy_signals:
            if sinal.direction != 0:
                por_estrategia[sinal.strategy].append(_desfecho(
                    sinal.direction, entrada, expiracao, cfg.payout,
                    cfg.custo_por_operacao))

        desfecho = None
        if result.is_operative:
            sinais_por_regime[trend] += 1
            resultado, pnl = _desfecho(
                result.decision.sign, entrada, expiracao, cfg.payout,
                cfg.custo_por_operacao)
            desfecho = {"resultado": resultado, "pnl_unidades": pnl,
                        "preco_entrada_referencia": entrada,
                        "preco_expiracao_referencia": expiracao,
                        "preco_entrada_corretora": None,
                        "preco_liquidacao_corretora": None,
                        "entrada_ts": entrada_ts,
                        "expiracao_ts": expiracao_ts}
            ops_operativas.append((resultado, pnl))
            janelas_operativas.append((entrada_ts, expiracao_ts))
            por_regime[trend].append((resultado, pnl))
            risk_state.register_result(resultado == "win",
                                       tie=resultado == "tie")
            registry.append("desfecho", {
                "decision_id": registro_decisao["decision_id"],
                "run_id": run_id, "origem": origem, **desfecho})
        decisoes.append({
            "decision_id": registro_decisao["decision_id"],
            "decision_ts": decision_ts,
            "decisao": result.decision.value,
            "trend": trend,
            "volatility": (result.context.volatility
                           if result.context else None),
            "desfecho": desfecho["resultado"] if desfecho else None,
            "pnl_unidades": desfecho["pnl_unidades"] if desfecho else None,
        })

    # n_eff: janelas operativas não sobrepostas (guloso cronológico).
    n_eff, livre_a_partir = 0, None
    for entrada_ts, expiracao_ts in janelas_operativas:
        if livre_a_partir is None or entrada_ts >= livre_a_partir:
            n_eff += 1
            livre_a_partir = expiracao_ts

    metricas = _metricas_operacoes(ops_operativas, cfg.payout)
    relatorio = {
        "run_id": run_id,
        "origem": origem,
        "symbol": symbol,
        "modo": "simulacao",
        "aviso": ("simulação sobre dados rotulados; não comprova "
                  "rentabilidade nem vantagem estatística"),
        "config": cfg.to_dict(),
        "input_hash": hash_entrada,
        "n_candles": len(candles),
        "n_decisoes": len(decisoes),
        "n_sinais": len(ops_operativas),
        "n_eff": n_eff,
        "distribuicao": {d: distribuicao.get(d, 0)
                         for d in ("CALL", "PUT", "AGUARDAR")},
        "win_rate_decisiva": metricas["win_rate_decisiva"],
        "breakeven": metricas["breakeven"],
        "ev_por_operacao": metricas["ev_por_operacao"],
        "pnl_unidades": metricas["pnl_unidades"],
        "drawdown_maximo": metricas["drawdown_maximo"],
        "wins": metricas["wins"], "losses": metricas["losses"],
        "ties": metricas["ties"],
        "por_estrategia": {
            nome: dict(_metricas_operacoes(ops, cfg.payout),
                       hipotetico=True)
            for nome, ops in sorted(por_estrategia.items())},
        "por_regime": {
            trend: dict(_metricas_operacoes(por_regime.get(trend, []),
                                           cfg.payout),
                        n_decisoes=n_por_regime[trend],
                        n_sinais=sinais_por_regime.get(trend, 0))
            for trend in sorted(n_por_regime)},
        "decisoes": decisoes,
        "registry_dir": str(destino),
        "executado_em": time.time(),
    }
    resumo = {k: v for k, v in relatorio.items() if k != "decisoes"}
    registry.append("simulacao_resumo", resumo)
    return relatorio
