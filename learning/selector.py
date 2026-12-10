"""Seletor inteligente (Fase 3, sub-etapa 3.4).

Monta a tabela de evidências — uma VISÃO derivada sobre
``evaluations`` + ``trades`` + ``contexts``, nunca uma tabela —
e emite ``RecommendationRecord`` a partir dos 8 critérios
conjuntivos da §7.2 de ``docs/FASE3_PROPOSTA_TECNICA.md``.

O seletor só recomenda — nunca opera: não há caminho de código
para corretoras ou execução de ordens. As ações possíveis são
``simular`` | ``recomendar`` | ``ficar_de_fora``.
"""
import json
import uuid

from core.contracts import FrozenDict, RecommendationRecord
from core.library import current_state

__all__ = [
    "REGIMES",
    "evidence_table",
    "check_criteria",
    "recommend",
]

# Regimes do contexto ctx-v1 (Anexo A da proposta técnica).
REGIMES = ("tendencia", "consolidacao", "indefinido")

# Limites da §7.2 (todos conjuntivos).
MIN_TRADES_GLOBAL = 30       # critério 6: amostra global mínima
MIN_TRADES_REGIME = 30       # critério 8: amostra mínima por célula
MIN_PROFIT_FACTOR = 1.2      # critério 2
MAX_DRAWDOWN = 0.30          # critério 5 (fração: 0.30 = 30%)
MIN_WF_WINDOWS = 6           # critério 4: 6 janelas de walk-forward
MIN_WF_WINDOWS_PF_GT_1 = 4   # critério 4: PF > 1 em ao menos 4 janelas
R1_ALPHA = 0.05              # critério 3: p corrigido < 0,05


def _parse_json(value):
    """Um campo ``*_json`` lido do banco (string canônica) -> dict/None."""
    if value is None:
        return None
    if isinstance(value, dict):
        return value
    return json.loads(value)


def _latest_evaluations(memory, symbol=None, timeframe=None):
    """A avaliação MAIS RECENTE de cada combinação, por ``created_at``.

    Desempate por ``seq``: o ``created_at`` é gerado pela memória no
    append (microssegundos), então dois appends seguidos podem cair
    no mesmo instante — o ``seq`` decide, e o último append vence.
    """
    evaluations = memory.fetch_all("evaluations")
    latest = {}
    for row in evaluations:
        if symbol is not None and row["symbol"] != symbol:
            continue
        if timeframe is not None and row["timeframe"] != timeframe:
            continue
        key = (row["strategy_name"], row["strategy_version"],
               row["symbol"], row["timeframe"])
        current = latest.get(key)
        if current is None or (row["created_at"], row["seq"]) >= (
                current["created_at"], current["seq"]):
            latest[key] = row
    return latest


def _regime_stats(trades, contexts_by_id, key):
    """Agrega os trades de uma combinação por regime.

    Devolve ``{regime: {"n_trades", "expectancy", "profit_factor",
    "win_rate"}}``. Regimes sem trades aparecem com ``n_trades=0``
    e métricas ``None`` — ausência de evidência, não ausência de
    linha.
    """
    stats = {regime: {"n_trades": 0, "wins": 0, "gains": 0.0,
                      "losses": 0.0, "returns": []}
            for regime in REGIMES}
    for trade in trades:
        if (trade["strategy_name"], trade["strategy_version"],
                trade["symbol"], trade["timeframe"]) != key:
            continue
        ctx = contexts_by_id.get(trade["context_id"])
        if ctx is None:
            continue  # trade sem contexto: sem regime atribuível
        regime = ctx["regime"]
        if regime not in stats:
            continue  # regime fora do ctx-v1: ignorado
        bucket = stats[regime]
        ret = trade["return_net"]
        bucket["n_trades"] += 1
        bucket["returns"].append(ret)
        if ret > 0:
            bucket["wins"] += 1
            bucket["gains"] += ret
        elif ret < 0:
            bucket["losses"] += -ret
    out = {}
    for regime, bucket in stats.items():
        n = bucket["n_trades"]
        if n == 0:
            out[regime] = {"n_trades": 0, "expectancy": None,
                           "profit_factor": None, "win_rate": None}
            continue
        if bucket["losses"] == 0:
            profit_factor = (float("inf") if bucket["gains"] > 0
                             else None)
        else:
            profit_factor = bucket["gains"] / bucket["losses"]
        out[regime] = {
            "n_trades": n,
            "expectancy": sum(bucket["returns"]) / n,
            "profit_factor": profit_factor,
            "win_rate": bucket["wins"] / n,
        }
    return out


def evidence_table(memory, symbol=None, timeframe=None):
    """Tabela de evidências: visão derivada, por estratégia × regime.

    Para cada combinação (estratégia, versão, símbolo, timeframe)
    com ao menos uma ``EvaluationRecord``:

    - uma linha global (``regime=None``) com a avaliação MAIS
      RECENTE: métricas, R1 bruto, bootstrap e walk-forward;
    - uma linha por regime (``tendencia`` / ``consolidacao`` /
      ``indefinido``) com ``n_trades``, expectância, profit factor
      e win rate calculados dos trades (via ``contexts``), e os
      demais campos herdados da linha global — R1, bootstrap e
      walk-forward são globais, não por regime.

    Filtra por ``symbol``/``timeframe`` quando informados.
    """
    latest = _latest_evaluations(memory, symbol, timeframe)
    experiments = {row["experiment_id"]: _parse_json(
        row["result_summary_json"])
        for row in memory.fetch_all("experiments")}
    contexts_by_id = {row["context_id"]: row
                      for row in memory.fetch_all("contexts")}
    trades = memory.fetch_all("trades")

    table = []
    for key in sorted(latest):
        ev = latest[key]
        bootstrap = _parse_json(ev["bootstrap_json"])
        summary = experiments.get(ev["experiment_id"]) or {}
        metrics = _parse_json(ev["metrics_json"]) or {}
        global_row = {
            "strategy_name": ev["strategy_name"],
            "strategy_version": ev["strategy_version"],
            "symbol": ev["symbol"],
            "timeframe": ev["timeframe"],
            "regime": None,
            "n_trades": ev["n_trades"],
            "expectancy": ev["expectancy"],
            "profit_factor": ev["profit_factor"],
            "win_rate": metrics.get("win_rate"),
            "max_drawdown": ev["max_drawdown"],
            # R1 BRUTO, como gravado (a correção é feita em
            # check_criteria, nunca aqui).
            "r1_pvalue": ev["r1_pvalue"],
            "bootstrap_ci_low": (bootstrap or {}).get("ci_low"),
            "bootstrap_ci_high": (bootstrap or {}).get("ci_high"),
            "family_m": ev["family_m"],
            "wf_windows": summary.get("wf_windows"),
            "wf_windows_pf_gt_1": summary.get("wf_windows_pf_gt_1"),
            "fee_pct": ev["fee_pct"],
            "evaluation_id": ev["evaluation_id"],
        }
        table.append(global_row)
        by_regime = _regime_stats(trades, contexts_by_id, key)
        for regime in REGIMES:
            cell = by_regime[regime]
            row = dict(global_row)
            row.update({
                "regime": regime,
                "n_trades": cell["n_trades"],
                "expectancy": cell["expectancy"],
                "profit_factor": cell["profit_factor"],
                "win_rate": cell["win_rate"],
            })
            table.append(row)
    return table


def check_criteria(cell, library_state=None):
    """Avalia os 8 critérios conjuntivos da §7.2 sobre uma célula.

    ``cell`` é uma linha de ``evidence_table``. ``library_state`` é
    o estado atual da estratégia na biblioteca (``current_state``);
    a biblioteca tem precedência sobre os números: uma estratégia
    ``REPROVADA`` nunca é aprovada, por melhores que sejam os
    números.

    Devolve ``{"veredicto", "criterios", "motivos"}``. O veredicto
    é ``"aprovada"`` somente se TODOS os critérios aplicáveis
    forem ``True``. O critério 8 (amostra por regime) só se aplica
    quando ``cell["regime"]`` não é ``None``; nesse caso o valor é
    ``None`` (não aplicável).
    """
    criterios = {}
    motivos = []

    expectancy = cell.get("expectancy")
    ci_low = cell.get("bootstrap_ci_low")
    criterios["expectancia"] = (
        expectancy is not None and expectancy > 0
        and ci_low is not None and ci_low > 0)
    if not criterios["expectancia"]:
        motivos.append(
            "expectancia <= 0 ou limite inferior do bootstrap <= 0")

    profit_factor = cell.get("profit_factor")
    criterios["profit_factor"] = (
        profit_factor is not None and profit_factor > MIN_PROFIT_FACTOR)
    if not criterios["profit_factor"]:
        motivos.append(
            f"profit_factor <= {MIN_PROFIT_FACTOR} "
            f"(valor: {profit_factor})")

    pvalue = cell.get("r1_pvalue")
    family_m = cell.get("family_m")
    if pvalue is None or family_m is None:
        criterios["r1"] = False
        motivos.append("R1 sem p-valor ou sem family_m declarado")
    else:
        p_corrigido = min(1.0, pvalue * 2 * family_m)
        criterios["r1"] = p_corrigido < R1_ALPHA
        if not criterios["r1"]:
            motivos.append(
                "R1 sem significancia apos correcao de Bonferroni "
                f"(p bruto {pvalue}, familia 2m com m={family_m}, "
                f"p corrigido {p_corrigido:.4f} >= {R1_ALPHA})")

    wf_windows = cell.get("wf_windows")
    wf_pf = cell.get("wf_windows_pf_gt_1")
    criterios["walk_forward"] = (
        wf_windows is not None and wf_pf is not None
        and wf_windows == MIN_WF_WINDOWS
        and wf_pf >= MIN_WF_WINDOWS_PF_GT_1)
    if not criterios["walk_forward"]:
        motivos.append(
            "walk-forward inconsistente (PF > 1 em menos de "
            f"{MIN_WF_WINDOWS_PF_GT_1} das {MIN_WF_WINDOWS} janelas)")

    drawdown = cell.get("max_drawdown")
    criterios["drawdown"] = (
        drawdown is not None and drawdown < MAX_DRAWDOWN)
    if not criterios["drawdown"]:
        motivos.append(
            f"drawdown maximo >= {MAX_DRAWDOWN:.0%} (valor: {drawdown})")

    n_trades = cell.get("n_trades")
    criterios["amostra_global"] = (
        n_trades is not None and n_trades >= MIN_TRADES_GLOBAL)
    if not criterios["amostra_global"]:
        motivos.append(
            f"amostra global < {MIN_TRADES_GLOBAL} trades "
            f"(valor: {n_trades})")

    fee_pct = cell.get("fee_pct")
    criterios["custos"] = fee_pct is not None and fee_pct > 0
    if not criterios["custos"]:
        motivos.append("custos ausentes")

    regime = cell.get("regime")
    if regime is None:
        criterios["amostra_regime"] = None
    else:
        criterios["amostra_regime"] = (
            n_trades is not None and n_trades >= MIN_TRADES_REGIME)
        if not criterios["amostra_regime"]:
            motivos.append(
                f"amostra no regime {regime!r} < {MIN_TRADES_REGIME} "
                f"trades (valor: {n_trades})")

    veredicto = "aprovada" if all(
        v for v in criterios.values() if v is not None) else "sem_evidencia"
    if library_state == "REPROVADA":
        veredicto = "sem_evidencia"
        motivos.insert(0, "estratégia REPROVADA na biblioteca")
    return {"veredicto": veredicto, "criterios": criterios,
            "motivos": motivos}


def recommend(memory, symbol, timeframe, context_id, as_of):
    """Emite a recomendação do seletor para (símbolo, timeframe).

    Considera as linhas globais da tabela de evidências, aplica os
    critérios da §7.2 com o estado atual da biblioteca e, entre as
    aprovadas, escolhe a de maior limite inferior do bootstrap
    (desempate: maior profit factor). Estratégia ``VALIDADA`` ->
    ``recomendar``; ``EM INVESTIGACAO`` / ``NOVA`` /
    ``EM MONITORAMENTO`` -> ``simular``. Sem aprovada ->
    ``ficar_de_fora``.

    A recomendação é qualificada pelo regime do contexto atual:
    se a célula (estratégia × regime atual) tiver menos de 30
    trades, o resumo registra ``regime_evidence: "sem evidencia"``
    e o ``risk_note`` avisa que não há afirmação sobre o regime.

    Grava o ``RecommendationRecord`` na memória e o devolve. Nunca
    devolve ação fora de ``simular`` | ``recomendar`` |
    ``ficar_de_fora``.
    """
    table = evidence_table(memory, symbol, timeframe)
    global_rows = [row for row in table if row["regime"] is None]

    aprovadas = []
    for row in global_rows:
        state = current_state(memory, row["strategy_name"],
                              row["strategy_version"])
        resultado = check_criteria(row, state)
        if resultado["veredicto"] == "aprovada":
            aprovadas.append((row, state))

    ctx = memory.get_row("contexts", "context_id", context_id)
    if ctx is None:
        raise ValueError(f"contexto não encontrado: {context_id!r}")
    regime_atual = ctx["regime"]

    if not aprovadas:
        summary = {"motivo": "sem evidencia",
                   "avaliacoes": len(global_rows)}
        risk_note = (
            "Nenhuma estratégia passou em todos os critérios da §7.2. "
            "Esta recomendação é um registro de análise — não é uma "
            "ordem de compra ou venda e não executa operações.")
        rec = RecommendationRecord(
            recommendation_id=str(uuid.uuid4()),
            as_of=as_of,
            symbol=symbol,
            timeframe=timeframe,
            context_id=context_id,
            action="ficar_de_fora",
            strategy_name=None,
            strategy_version=None,
            evidence_summary=FrozenDict(summary),
            risk_note=risk_note,
            approved_by=None,
        )
        memory.append_recommendation(rec)
        return rec

    aprovadas.sort(
        key=lambda item: (item[0]["bootstrap_ci_low"],
                          item[0]["profit_factor"]),
        reverse=True)
    winner, winner_state = aprovadas[0]
    action = ("recomendar" if winner_state == "VALIDADA"
              else "simular")

    summary = {
        "strategy_name": winner["strategy_name"],
        "strategy_version": winner["strategy_version"],
        "evaluation_id": winner["evaluation_id"],
        "n_trades": winner["n_trades"],
        "expectancy": winner["expectancy"],
        "profit_factor": winner["profit_factor"],
        "max_drawdown": winner["max_drawdown"],
        "r1_pvalue": winner["r1_pvalue"],
        "bootstrap_ci_low": winner["bootstrap_ci_low"],
        "bootstrap_ci_high": winner["bootstrap_ci_high"],
        "family_m": winner["family_m"],
        "wf_windows": winner["wf_windows"],
        "wf_windows_pf_gt_1": winner["wf_windows_pf_gt_1"],
    }
    drawdown = winner["max_drawdown"]
    risk_note = (
        f"Drawdown máximo da avaliação: {drawdown * 100:.1f}%. "
        "Esta recomendação é um registro de análise — não é uma "
        "ordem de compra ou venda e não executa operações.")

    # Qualificação por regime (§7.2, item 8): o mínimo por regime só
    # vale para afirmações sobre o regime. Com menos de 30 trades
    # na célula do regime atual, a recomendação sai sem
    # qualificação por regime.
    regime_cell = next(
        (row for row in table
         if row["regime"] == regime_atual
         and row["strategy_name"] == winner["strategy_name"]
         and row["strategy_version"] == winner["strategy_version"]
         and row["symbol"] == winner["symbol"]
         and row["timeframe"] == winner["timeframe"]),
        None)
    if regime_cell is None or regime_cell["n_trades"] < MIN_TRADES_REGIME:
        summary["regime_evidence"] = "sem evidencia"
        risk_note += (" Sem afirmação sobre o regime atual por "
                      "amostra insuficiente.")
    else:
        summary["regime_evidence"] = "com evidencia"

    rec = RecommendationRecord(
        recommendation_id=str(uuid.uuid4()),
        as_of=as_of,
        symbol=symbol,
        timeframe=timeframe,
        context_id=context_id,
        action=action,
        strategy_name=winner["strategy_name"],
        strategy_version=winner["strategy_version"],
        evidence_summary=FrozenDict(summary),
        risk_note=risk_note,
        approved_by=None,
    )
    memory.append_recommendation(rec)
    return rec
