"""Seletor inteligente (Fase 3, sub-etapa 3.4).

Monta a tabela de evidências — uma VISÃO derivada sobre
``evaluations`` + ``trades`` + ``contexts``, nunca uma tabela —
e emite ``RecommendationRecord`` a partir dos 8 critérios
conjuntivos da §7.2 de ``docs/FASE3_PROPOSTA_TECNICA.md``.

O seletor só recomenda — nunca opera: não há caminho de código
para corretoras ou execução de ordens. As ações possíveis são
``simular`` | ``recomendar`` | ``ficar_de_fora``.

Fase 3, Etapa 1, W1-B2 (P-17/P-18/P-19/P-26/P-27):

- SEL-1 (P-17, opção b2): o critério 4 de walk-forward é
  ``wf_windows >= 4`` (pré-condição separada) E
  ``wf_windows_pf_gt_1 >= ceil(2W/3)`` — ``== 6`` descartado.
- PF-3/PF-inf (P-19): semântica única de PF (``inf`` sem perdas,
  ``None`` sem trades — ver ``strategies/metrics.profit_factor``);
  PF ``inf`` NÃO passa sozinho no critério 2: exige n >= 30 e
  registro explícito de "sem perdas observadas".
- SEL-2 (P-18): ``check_criteria_forward`` (A1–A12/R1–R4, com as
  correções E5/E6/E7/E9/E17), mapeamento C6 via
  ``evidence_summary`` + marcador legível por máquina
  (``decision_code`` + ``rejection_criteria``) e acessor único
  ``verdict_of``.
- BIN-1 (P-26): o binomial é métrica complementar — nunca critério
  de aprovação. Nenhum caminho decisório o lê: a guarda
  ``_guard_no_binomial`` recusa células que o carreguem.

Fase 3, Etapa 1, Wave 2a (EVO-ERRATA, E11, SEL-2, SEL-PF,
SEL-MIX, M12 — ver ``docs/DECISOES_FASE3_EXECUCAO.md``):

- SEL-PF: o PF de regime é calculado pela função canônica ÚNICA
  ``strategies/metrics.profit_factor_from_pnls`` (PnL em moeda),
  a mesma do motor (``learning/engine._cell``) — a soma de
  ``return_net`` (1,28 vs 1,12) foi eliminada.
- SEL-MIX (I-40): a linha de regime NÃO herda mais IC/R1/WF/
  drawdown globais — esses campos são ``None`` na célula, com
  marcadores de escopo (``r1_scope`` etc.). Não existe IC/R1/WF
  por célula nesta rodada (P-36: R1 por célula é "n/a por
  célula"; P-33: IC por célula é descritivo, não critério) —
  herdar o global como se fosse da célula era o defeito.
- E11 (P-23): ``check_criteria`` e ``check_criteria_forward``
  aceitam ``evaluation_set`` e recusam decidir (``ValueError``)
  quando o conjunto mistura Ns de R1 ou ``family_m``; a
  ``evidence_table`` expõe ``r1_n_sims`` na linha global.
  D-X29 (Wave 3/4): ``recommend()`` (e o caminho forward)
  expressa a recusa como ``ficar_de_fora`` com motivo explícito
  no ``evidence_summary``, sem levantar — o validador e os
  ``check_criteria*`` mantêm o ``ValueError``.
- SEL-2 (fiação forward): ``evidence_table(forward=True)``
  estende a célula com os campos forward (``n_months``/
  ``months_span``, ``profit_factor_stress``, blocos trimestrais
  A8/R4, ``regime_cells``, ``outperformance_diluted``) e
  ``recommend(forward=True)`` decide por ``check_criteria_forward``.
- M12 (I-41): a ordenação em ``recommend`` é explícita —
  ``recommend_sort_key`` (CI desc, PF desc, desempate léxico).
"""
import json
import math
import uuid

from core.contracts import FrozenDict, RecommendationRecord
from core.library import current_state
from learning.lab import validate_evaluation_set
from strategies.metrics import (
    profit_factor_from_pnls,
    profit_factor_stressed,
)

__all__ = [
    "REGIMES",
    "BINOMIAL_LABEL",
    "evidence_table",
    "quarterly_blocks",
    "check_criteria",
    "check_criteria_forward",
    "forward_decision_summary",
    "verdict_of",
    "wf_min_approvals",
    "pf_passes",
    "recommend_sort_key",
    "recommend",
]

# Rótulo canônico da quarentena BIN-1 (P-26) — o mesmo de
# strategies/metrics.py::BINOMIAL_LABEL.
BINOMIAL_LABEL = "métrica complementar — nunca critério de aprovação"

# Regimes do contexto ctx-v1 (Anexo A da proposta técnica).
# M-11 (Wave 4): "indefinido" existe no contrato (ADX NaN →
# "indefinido") e tem 0 ocorrências em dados reais (21.014
# contextos, 0 "indefinido", 11/12/2026) — não é removido (o
# contrato ctx-v1 vive em learning/context.py e core/contracts.py,
# fora do escopo), e sim tratado explicitamente: a célula
# "indefinido" nunca aprova (veto em check_criteria) e nunca
# conta como regime positivo no A11.
REGIMES = ("tendencia", "consolidacao", "indefinido")

# Limites da §7.2 (todos conjuntivos).
MIN_TRADES_GLOBAL = 30       # critério 6: amostra global mínima
MIN_TRADES_REGIME = 30       # critério 8: amostra mínima por célula
MIN_PROFIT_FACTOR = 1.2      # critério 2
MAX_DRAWDOWN = 0.30          # critério 5 (fração: 0.30 = 30%)
R1_ALPHA = 0.05              # critério 3: p corrigido < 0,05

# SEL-1 (P-17, opção b2): pré-condição separada `wf_windows >= 4`
# e fração `ceil(2W/3)` de janelas com PF > 1. O `== 6` antigo
# falhava sempre no segmento de 4 anos (14 janelas) e era
# insatisfazível nas 1d do desenvolvimento (2–3 janelas).
WF_MIN_WINDOWS = 4           # pré-condição: ao menos 4 janelas
MIN_TRADES_PF_INF = 30       # PF inf só passa no critério 2 com n >= 30

# Limiares forward A1–A12/R1–R4 (Fase 4 §4.6, P-19 — provisórios
# até o congelamento, com as correções E5/E6/E7/E9/E17).
FWD_MIN_TRADES = 30          # A1, R1–R4
FWD_MIN_MONTHS = 12          # A2, R1–R4 (E7: R3 também exige)
FWD_MAX_MONTHS_SPAN = 15     # A2 (E9): 12 meses em no máximo 15
FWD_MIN_EXPECTANCY = 0.002   # A4: 0,2%/trade
FWD_MIN_PROFIT_FACTOR = 1.2  # A5
FWD_MIN_REGIME_TRADES = 10   # A11: 10 trades por regime
FWD_MAX_DRAWDOWN = 0.30      # A9
FWD_R2_MAX_PF = 0.8          # R2: PF claramente negativo
FWD_R3_MIN_DRAWDOWN = 0.50   # R3: drawdown catastrófico
FWD_MIN_BLOCK_TRADES = 5     # A8/R4: bloco com < 5 trades é "sem avaliação"
FWD_MIN_BLOCKS_EVALUATED = 3  # A8/R4 (E7): < 3 avaliados = inconclusivo
FWD_MIN_BLOCKS_PF_GT_1 = 3   # A8: PF > 1 em ao menos 3 blocos avaliados
FWD_R1_ALPHA = {"12m": 0.01, "24m": 0.04}  # A7, por marco (P-14)
# A6: multiplicador de estresse de custos (P-19) — o mesmo de
# learning/sensitivity.STRESS_MULTIPLIER; duplicado aqui (e não
# importado) porque sensitivity importa este módulo (pf_passes).
FWD_STRESS_MULTIPLIER = 1.5


def wf_min_approvals(windows):
    """Aprovações mínimas de WF para W janelas (SEL-1 b2).

    ``ceil(2W/3)``: 4 janelas -> 3; 6 -> 4; 7 -> 5; 14 -> 10.
    O `floor` violaria a fração declarada de 2/3 e é descartado.
    """
    return math.ceil(2 * int(windows) / 3)


def pf_passes(profit_factor, n_trades, threshold):
    """PF passa o corte `threshold`? (PF-3/PF-inf, P-19.)

    PF finito: ``> threshold``. PF ``inf`` (sem perdas observadas)
    NÃO passa sozinho: exige n >= 30 — sem perdas observadas não
    é evidência (mesmo tratamento do PF-None). PF ``None`` (sem
    trades) nunca passa.
    """
    if profit_factor is None:
        return False
    if profit_factor == math.inf:
        return n_trades is not None and n_trades >= MIN_TRADES_PF_INF
    return profit_factor > threshold


def _guard_no_binomial(cell):
    """Guarda de leitura BIN-1 (P-26): nenhum caminho decisório
    pode ler o binomial. A célula que carrega valor-p binomial é
    recusada (fail-closed) — o chamador deve retirá-lo antes de
    decidir. O binomial permanece calculável como métrica
    complementar (ver `strategies/metrics.py`), nunca como entrada
    de decisão."""
    if cell is None:
        return
    for key in ("win_rate_pvalue", "binomial_pvalue", "binomial"):
        if key in cell:
            raise ValueError(
                "binomial recusado como entrada decisória "
                f"({BINOMIAL_LABEL})")


def _parse_json(value):
    """Um campo ``*_json`` lido do banco (string canônica) -> dict/None."""
    if value is None:
        return None
    if isinstance(value, dict):
        return value
    return json.loads(value)


def _latest_evaluations(memory, symbol=None, timeframe=None,
                        segment=None):
    """A avaliação MAIS RECENTE de cada combinação, por ``created_at``.

    Desempate por ``seq``: o ``created_at`` é gerado pela memória no
    append (microssegundos), então dois appends seguidos podem cair
    no mesmo instante — o ``seq`` decide, e o último append vence.
    Com ``segment``, só avaliações daquele segmento (ex.: a tabela
    forward só olha ``segment="forward"``).
    """
    evaluations = memory.fetch_all("evaluations")
    latest = {}
    for row in evaluations:
        if symbol is not None and row["symbol"] != symbol:
            continue
        if timeframe is not None and row["timeframe"] != timeframe:
            continue
        if segment is not None and row["segment"] != segment:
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

    O PF é a definição canônica ÚNICA (SEL-PF):
    ``strategies/metrics.profit_factor_from_pnls`` sobre os PnLs
    em moeda (``exit_capital - entry_capital``) — a MESMA função
    do motor (``learning/engine._cell``). Somar ``return_net``
    (percentual) dava 1,28 onde o motor media 1,12 (MACD BTC 1h,
    consolidação) e fazia o corte 1,2 passar numa camada e falhar
    na outra. A expectância continua sendo a média dos retornos,
    como no motor.
    """
    stats = {regime: {"n_trades": 0, "wins": 0, "pnls": [],
                      "returns": []}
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
        if ("exit_capital" in trade and "entry_capital" in trade
                and trade["exit_capital"] is not None
                and trade["entry_capital"] is not None):
            bucket["pnls"].append(trade["exit_capital"]
                                  - trade["entry_capital"])
        else:
            bucket["pnls"].append(ret)
    out = {}
    for regime, bucket in stats.items():
        n = bucket["n_trades"]
        if n == 0:
            out[regime] = {"n_trades": 0, "expectancy": None,
                           "profit_factor": None, "win_rate": None}
            continue
        out[regime] = {
            "n_trades": n,
            "expectancy": sum(bucket["returns"]) / n,
            "profit_factor": profit_factor_from_pnls(bucket["pnls"]),
            "win_rate": bucket["wins"] / n,
        }
    return out


def _entry_month(entry_time):
    """Mês de entrada (``YYYY-MM``) de um trade (str ou datetime)."""
    if isinstance(entry_time, str):
        return entry_time[:7]
    return entry_time.strftime("%Y-%m")


def _months_span(months):
    """Span em meses entre o primeiro e o último mês (inclusivo).

    ``months`` é um conjunto de ``YYYY-MM``. Devolve 0 sem meses.
    """
    if not months:
        return 0
    first, last = min(months), max(months)
    y1, m1 = int(first[:4]), int(first[5:7])
    y2, m2 = int(last[:4]), int(last[5:7])
    return (y2 - y1) * 12 + (m2 - m1) + 1


def quarterly_blocks(trades):
    """Blocos trimestrais A8/R4 (Fase 4 §4.6) a partir dos trades.

    Agrupa os trades por trimestre de calendário (``YYYY-Qn``) de
    entrada e toma os 4 trimestres que terminam no trimestre do
    último trade — a janela de 12 meses que A8/R4 avaliam. Cada
    bloco com >= 5 trades é "avaliado"; os demais são "sem
    avaliação" (não contam nem a favor nem contra). O PF do bloco
    é a definição canônica (PnL em moeda); PF ``inf`` (sem perdas
    no bloco) conta como PF > 1 — é literalmente maior que 1.

    Devolve ``{"blocks_pf_gt_1", "blocks_evaluated", "blocks"}``,
    com ``blocks`` listando cada trimestre (``quarter``,
    ``n_trades``, ``profit_factor``, ``evaluated``). Sem trades,
    nenhum bloco avaliado (0/0) — inconclusivo, nunca aprovação.
    """
    by_quarter = {}
    last_month = None
    for trade in trades:
        month = _entry_month(trade["entry_time"])
        if last_month is None or month > last_month:
            last_month = month
        year, month_n = int(month[:4]), int(month[5:7])
        quarter = (month_n - 1) // 3 + 1
        key = (year, quarter)
        bucket = by_quarter.setdefault(key, [])
        if ("exit_capital" in trade and "entry_capital" in trade
                and trade["exit_capital"] is not None
                and trade["entry_capital"] is not None):
            bucket.append(trade["exit_capital"]
                          - trade["entry_capital"])
        else:
            bucket.append(trade["return_net"])
    blocks = []
    if last_month is not None:
        year, month_n = int(last_month[:4]), int(last_month[5:7])
        total = year * 4 + (month_n - 1) // 3
        for offset in range(3, -1, -1):
            q_total = total - offset
            q_year, q_num = divmod(q_total, 4)
            q_num += 1
            pnls = by_quarter.get((q_year, q_num), [])
            n = len(pnls)
            blocks.append({
                "quarter": f"{q_year}-Q{q_num}",
                "n_trades": n,
                "profit_factor": (profit_factor_from_pnls(pnls)
                                  if n else None),
                "evaluated": n >= FWD_MIN_BLOCK_TRADES,
            })
    evaluated = [b for b in blocks if b["evaluated"]]
    return {
        "blocks_pf_gt_1": sum(
            1 for b in evaluated
            if b["profit_factor"] is not None
            and b["profit_factor"] > 1),
        "blocks_evaluated": len(evaluated),
        "blocks": blocks,
    }


def evidence_table(memory, symbol=None, timeframe=None, forward=False):
    """Tabela de evidências: visão derivada, por estratégia × regime.

    Para cada combinação (estratégia, versão, símbolo, timeframe)
    com ao menos uma ``EvaluationRecord``:

    - uma linha global (``regime=None``) com a avaliação MAIS
      RECENTE: métricas, R1 bruto, bootstrap e walk-forward;
    - uma linha por regime (``tendencia`` / ``consolidacao`` /
      ``indefinido``) com ``n_trades``, expectância, profit factor
      e win rate calculados dos trades (via ``contexts``).

    SEL-MIX (I-40): a linha de regime NÃO herda IC/R1/WF/
    drawdown globais — esses campos são ``None`` na célula, com
    marcadores de escopo (``r1_scope`` etc.). Não existe IC/R1/WF
    por célula nesta rodada (P-36: R1 por célula é "n/a por
    célula"; P-33: IC por célula é descritivo, não critério) — e
    herdar o global como se fosse da célula fazia
    ``check_criteria`` aprovar a célula com números que não são
    dela. O que a célula tem de próprio — ``n_trades``,
    ``expectancy``, ``profit_factor`` (canônico, PnL em moeda),
    ``win_rate`` — continua calculado dos trades. ``fee_pct`` e
    ``evaluation_id`` são metadados da avaliação de origem, não
    estatísticas da célula, e permanecem.

    Filtra por ``symbol``/``timeframe`` quando informados.

    Com ``forward=True`` (SEL-2): só avaliações do segmento
    ``"forward"`` entram, e a linha global ganha os campos
    forward que ``check_criteria_forward`` lê — ``n_months``/
    ``months_span`` (A2), ``profit_factor_stress`` (A6, custos
    ×1,5 da avaliação, recomputo linear declarado de
    ``strategies/metrics.profit_factor_stressed``),
    ``blocks_pf_gt_1``/``blocks_evaluated`` (A8/R4, blocos
    trimestrais — ver ``quarterly_blocks``), ``regime_cells``
    (A11) e ``outperformance_diluted`` (A10, do ``metrics_json``
    gravado). Os campos forward são calculados sobre os trades
    DO EXPERIMENTO da avaliação (``experiment_id``) — a janela
    forward é o experimento, não todos os trades da combinação.
    Sem avaliação forward, a tabela é vazia (nenhum experimento
    forward existe nem é executado nesta fase).
    """
    segment = "forward" if forward else None
    latest = _latest_evaluations(memory, symbol, timeframe, segment)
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
            # M-26 (D-X13): IC de Wilson da taxa de acerto, como
            # INFORMAÇÃO (exibido e registrado) — nunca critério:
            # nenhum caminho decisório o lê.
            "win_rate_ci": metrics.get("win_rate_ci"),
            "max_drawdown": ev["max_drawdown"],
            # R1 BRUTO, como gravado (a correção é feita em
            # check_criteria, nunca aqui).
            "r1_pvalue": ev["r1_pvalue"],
            "bootstrap_ci_low": (bootstrap or {}).get("ci_low"),
            "bootstrap_ci_high": (bootstrap or {}).get("ci_high"),
            "family_m": ev["family_m"],
            # E11: o N do R1 da avaliação — o gate
            # `validate_evaluation_set` lê este campo.
            "r1_n_sims": ev["r1_n_sims"],
            "wf_windows": summary.get("wf_windows"),
            "wf_windows_pf_gt_1": summary.get("wf_windows_pf_gt_1"),
            "fee_pct": ev["fee_pct"],
            "evaluation_id": ev["evaluation_id"],
        }
        if forward:
            exp_trades = [t for t in trades
                          if t.get("experiment_id")
                          == ev["experiment_id"]]
            months = {_entry_month(t["entry_time"])
                      for t in exp_trades}
            blocks = quarterly_blocks(exp_trades)
            by_regime_fwd = _regime_stats(
                exp_trades, contexts_by_id, key)
            global_row.update({
                "segment": ev["segment"],
                "n_months": len(months),
                "months_span": _months_span(months),
                "profit_factor_stress": profit_factor_stressed(
                    exp_trades, ev["fee_pct"] * FWD_STRESS_MULTIPLIER,
                    ev["slippage_bps"] * FWD_STRESS_MULTIPLIER),
                "blocks_pf_gt_1": blocks["blocks_pf_gt_1"],
                "blocks_evaluated": blocks["blocks_evaluated"],
                "regime_cells": [
                    {"regime": regime,
                     "n_trades": by_regime_fwd[regime]["n_trades"],
                     "expectancy":
                         by_regime_fwd[regime]["expectancy"]}
                    for regime in REGIMES],
                "outperformance_diluted": metrics.get(
                    "outperformance_diluted"),
            })
        table.append(global_row)
        by_regime = _regime_stats(
            [t for t in trades
             if not forward or t.get("experiment_id")
             == ev["experiment_id"]],
            contexts_by_id, key)
        for regime in REGIMES:
            cell = by_regime[regime]
            row = dict(global_row)
            row.update({
                "regime": regime,
                "n_trades": cell["n_trades"],
                "expectancy": cell["expectancy"],
                "profit_factor": cell["profit_factor"],
                "win_rate": cell["win_rate"],
                # SEL-MIX: sem IC/R1/WF/drawdown próprios da
                # célula — None explícito, nunca o global herdado.
                "max_drawdown": None,
                "r1_pvalue": None,
                "bootstrap_ci_low": None,
                "bootstrap_ci_high": None,
                # M-26: o IC de Wilson também é do global — a
                # célula não herda.
                "win_rate_ci": None,
                "family_m": None,
                "wf_windows": None,
                "wf_windows_pf_gt_1": None,
                "r1_scope": "n/a por célula",
                "bootstrap_scope": "sem IC próprio da célula",
                "wf_scope": "global — não aplicável à célula",
                "drawdown_scope": "global — não aplicável à célula",
            })
            if forward:
                # A linha de regime forward não carrega os campos
                # globais forward (blocos/A6/A10 são da combinação).
                row.update({
                    "n_months": None,
                    "months_span": None,
                    "profit_factor_stress": None,
                    "blocks_pf_gt_1": None,
                    "blocks_evaluated": None,
                    "regime_cells": None,
                    "outperformance_diluted": None,
                })
            table.append(row)
    return table


# Sentinela (I-39): distingue "biblioteca não consultada" do
# default antigo None. ``check_criteria`` sem ``library_state``
# avalia só os critérios (caminho dos testes unitários); None
# EXPLÍCITO significa "a biblioteca foi consultada e não devolveu
# estado" — e veta (falha fechada).
_STATE_NOT_PROVIDED = object()


def check_criteria(cell, library_state=_STATE_NOT_PROVIDED,
                   evaluation_set=None):
    """Avalia os 8 critérios conjuntivos da §7.2 sobre uma célula.

    ``cell`` é uma linha de ``evidence_table``. ``library_state`` é
    o estado atual da estratégia na biblioteca (``current_state``);
    a biblioteca tem precedência sobre os números: uma estratégia
    ``REPROVADA`` nunca é aprovada, por melhores que sejam os
    números. I-39 (Wave 4): ``None`` EXPLÍCITO — a biblioteca foi
    consultada e não devolveu estado — também veta (estado
    desconhecido não é aprovado); omitir o parâmetro avalia só os
    critérios. ``evaluation_set`` é o conjunto de avaliações sobre o
    qual se decide (linhas com ``r1_n_sims`` e ``family_m``): com
    ele, o gate E11 (P-23, ``validate_evaluation_set``) valida
    ANTES de qualquer critério — mistura de Ns de R1 ou de
    ``family_m`` levanta ``ValueError`` e o seletor recusa decidir
    (fail-closed). Sem ele, não há conjunto a validar.

    M-11 (Wave 4): a célula de regime ``"indefinido"`` nunca é
    aprovada — sem afirmação sobre regime indefinido.

    Devolve ``{"veredicto", "criterios", "motivos"}``. O veredicto
    é ``"aprovada"`` somente se TODOS os critérios aplicáveis
    forem ``True``. O critério 8 (amostra por regime) só se aplica
    quando ``cell["regime"]`` não é ``None``; nesse caso o valor é
    ``None`` (não aplicável).
    """
    if evaluation_set is not None:
        validate_evaluation_set(evaluation_set)
    _guard_no_binomial(cell)
    criterios = {}
    motivos = []

    expectancy = cell.get("expectancy")
    ci_low = cell.get("bootstrap_ci_low")
    criterios["expectancia"] = (
        expectancy is not None and expectancy > 0
        and ci_low is not None and ci_low > 0)
    if not criterios["expectancia"]:
        # M-10 (Wave 3): o motivo distingue as causas — "bootstrap
        # ausente" não é "IC <= 0", nem "expectancia <= 0".
        if expectancy is None:
            motivos.append(
                "expectancia desconhecida (sem expectancia registrada)")
        elif expectancy <= 0:
            motivos.append(
                f"expectancia <= 0 (valor: {expectancy})")
        elif ci_low is None:
            motivos.append(
                "bootstrap ausente (sem limite inferior do IC)")
        else:
            motivos.append(
                "limite inferior do bootstrap <= 0 "
                f"(valor: {ci_low})")

    profit_factor = cell.get("profit_factor")
    n_trades = cell.get("n_trades")
    criterios["profit_factor"] = pf_passes(
        profit_factor, n_trades, MIN_PROFIT_FACTOR)
    if not criterios["profit_factor"]:
        if profit_factor == math.inf:
            motivos.append(
                "PF infinito por ausência de perdas — sem informação "
                "sobre perdas "
                f"(n={n_trades} < {MIN_TRADES_PF_INF}); sem perdas "
                "observadas não é evidência")
        else:
            motivos.append(
                f"profit_factor <= {MIN_PROFIT_FACTOR} "
                f"(valor: {profit_factor})")
    elif profit_factor == math.inf:
        # Registro explícito exigido pela regra PF-inf (P-19).
        motivos.append(
            "PF infinito por ausência de perdas (sem perdas "
            f"observadas em {n_trades} trades)")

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
        and wf_windows >= WF_MIN_WINDOWS
        and wf_pf >= wf_min_approvals(wf_windows))
    if not criterios["walk_forward"]:
        if wf_windows is None or wf_pf is None:
            motivos.append(
                "walk-forward ausente (sem janelas registradas)")
        elif wf_windows < WF_MIN_WINDOWS:
            motivos.append(
                "walk-forward sem amostra suficiente "
                f"({wf_windows} janelas < {WF_MIN_WINDOWS} mínimas)")
        else:
            motivos.append(
                "walk-forward inconsistente (PF > 1 em menos de "
                f"{wf_min_approvals(wf_windows)} das {wf_windows} "
                "janelas)")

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
    if library_state is None:
        # I-39 (Wave 4): estado desconhecido veta — a biblioteca
        # foi consultada e não devolveu estado; aprovar seria
        # decidir sem saber se a estratégia existe na biblioteca.
        veredicto = "sem_evidencia"
        motivos.insert(
            0, "estado desconhecido na biblioteca "
               "(sem estado registrado) — sem aprovação")
    if regime == "indefinido":
        # M-11 (Wave 4): sem afirmação sobre regime indefinido —
        # a célula nunca aprova, por melhores que sejam os números.
        veredicto = "sem_evidencia"
        motivos.insert(
            0, "regime indefinido (ADX ausente) — sem afirmação "
               "sobre regime indefinido")
    return {"veredicto": veredicto, "criterios": criterios,
            "motivos": motivos}


def _criterios_aprovacao_forward(cell, milestone="12m"):
    """Critérios de aprovação forward A1–A12 (extraído, I-51).

    Devolve ``(criterios, motivos)``. Lógica idêntica à que vivia em
    ``check_criteria_forward`` — só o lugar mudou (ver golden em
    ``tests/test_wave2c_higiene.py``).
    """
    criterios = {}
    motivos = []
    n = cell.get("n_trades")
    n_months = cell.get("n_months")
    expectancy = cell.get("expectancy")
    ci_low = cell.get("bootstrap_ci_low")
    ci_high = cell.get("bootstrap_ci_high")
    profit_factor = cell.get("profit_factor")
    drawdown = cell.get("max_drawdown")
    blocks_gt_1 = cell.get("blocks_pf_gt_1")
    blocks_eval = cell.get("blocks_evaluated")

    def _has_sample():
        return n is not None and n >= FWD_MIN_TRADES

    def _has_months():
        return n_months is not None and n_months >= FWD_MIN_MONTHS

    # A1 — amostra global forward.
    criterios["A1"] = (None if n is None else _has_sample())
    if criterios["A1"] is False:
        motivos.append(f"A1: amostra global < {FWD_MIN_TRADES} trades")

    # A2 — cobertura temporal (E9): 12 meses distintos E span <= 15.
    if n_months is None:
        criterios["A2"] = None
    else:
        span = cell.get("months_span")
        if span is None:
            criterios["A2"] = None
            motivos.append("A2: cobertura temporal desconhecida "
                           "(months_span ausente)")
        else:
            criterios["A2"] = (
                n_months >= FWD_MIN_MONTHS
                and span <= FWD_MAX_MONTHS_SPAN)
            if not criterios["A2"]:
                motivos.append(
                    "A2: meses esparsos ou insuficientes "
                    f"(n_months={n_months}, span={span} meses)")

    # A3 — expectância + IC.
    if expectancy is None or ci_low is None:
        criterios["A3"] = None
    else:
        criterios["A3"] = expectancy > 0 and ci_low > 0
        if not criterios["A3"]:
            motivos.append("A3: expectância <= 0 ou IC inclui zero")

    # A4 — relevância econômica (P-29: 0,2%/trade).
    if expectancy is None:
        criterios["A4"] = None
    else:
        criterios["A4"] = expectancy >= FWD_MIN_EXPECTANCY
        if not criterios["A4"]:
            motivos.append(
                "A4: expectância < 0,2%/trade "
                f"(valor: {expectancy:.4f})")

    # A5 — Profit Factor (regra PF-inf: inf só com n >= 30).
    if profit_factor is None:
        criterios["A5"] = None
    else:
        criterios["A5"] = pf_passes(
            profit_factor, n, FWD_MIN_PROFIT_FACTOR)
        if not criterios["A5"]:
            if profit_factor == math.inf:
                motivos.append(
                    "A5: PF infinito por ausência de perdas — sem "
                    "informação sobre perdas")
            else:
                motivos.append(
                    f"A5: PF <= {FWD_MIN_PROFIT_FACTOR} "
                    f"(valor: {profit_factor})")

    # A6 — robustez a custos (E5: PF estressado por mercado).
    # Sem linha de sensibilidade, A6 é None (fail-closed).
    pf_stress = cell.get("profit_factor_stress")
    if pf_stress is None:
        criterios["A6"] = None
        motivos.append("A6: sem linha de sensibilidade a custos "
                       "(profit_factor_stress ausente)")
    else:
        if pf_stress == math.inf:
            criterios["A6"] = (
                n is not None and n >= MIN_TRADES_PF_INF)
        else:
            criterios["A6"] = pf_stress > 1.0
        if not criterios["A6"]:
            motivos.append(
                "A6: PF <= 1 com custos ×1,5 "
                f"(valor: {pf_stress})")

    # A7 — R1 corrigido (p * 2m < alfa do marco).
    pvalue = cell.get("r1_pvalue")
    family_m = cell.get("family_m")
    if pvalue is None or family_m is None:
        criterios["A7"] = None
        motivos.append("A7: R1 sem p-valor ou sem family_m declarado")
    else:
        alpha = FWD_R1_ALPHA.get(milestone, FWD_R1_ALPHA["12m"])
        p_corr = min(1.0, pvalue * 2 * family_m)
        criterios["A7"] = p_corr < alpha
        if not criterios["A7"]:
            motivos.append(
                "A7: R1 sem significância após correção "
                f"(p corrigido {p_corr:.4f} >= {alpha}, marco "
                f"{milestone})")

    # A8 — estabilidade entre blocos (E7: denominador = blocos
    # avaliados; < 3 avaliados = inconclusivo).
    if blocks_gt_1 is None or blocks_eval is None:
        criterios["A8"] = None
    elif blocks_eval < FWD_MIN_BLOCKS_EVALUATED:
        criterios["A8"] = None
        motivos.append(
            "A8: blocos avaliados insuficientes "
            f"({blocks_eval} < {FWD_MIN_BLOCKS_EVALUATED})")
    else:
        criterios["A8"] = blocks_gt_1 >= FWD_MIN_BLOCKS_PF_GT_1
        if not criterios["A8"]:
            motivos.append(
                "A8: PF > 1 em menos de "
                f"{FWD_MIN_BLOCKS_PF_GT_1} blocos avaliados "
                f"({blocks_gt_1}/{blocks_eval})")

    # A9 — drawdown.
    if drawdown is None:
        criterios["A9"] = None
    else:
        criterios["A9"] = drawdown < FWD_MAX_DRAWDOWN
        if not criterios["A9"]:
            motivos.append(f"A9: drawdown >= {FWD_MAX_DRAWDOWN:.0%}")

    # A10 — referência de mercado (E17: benchmark BRUTO de custos,
    # Fase 4 §4.5.5; a assimetria é intencional e conservadora —
    # a estratégia líquida precisa bater o B&H diluído bruto).
    outperf = cell.get("outperformance_diluted")
    if outperf is None:
        criterios["A10"] = None
    else:
        criterios["A10"] = outperf > 0
        if not criterios["A10"]:
            motivos.append(
                "A10: não bate o B&H diluído (benchmark bruto de "
                "custos)")

    # A11 — estabilidade entre regimes (E6: conjuntivo, sem
    # aprovação restrita — um regime só não aprova).
    regime_cells = cell.get("regime_cells")
    if regime_cells is None:
        criterios["A11"] = None
    else:
        # M-11 (Wave 4): só o regime "indefinido" NÃO conta — uma
        # célula sem rótulo de regime (legado/golden) conta como
        # antes; só o "indefinido" explícito é excluído (não é
        # evidência de estabilidade entre regimes: é a ausência de
        # classificação).
        positivos = sum(
            1 for rc in regime_cells
            if rc.get("regime") != "indefinido"
            and rc.get("n_trades") is not None
            and rc["n_trades"] >= FWD_MIN_REGIME_TRADES
            and rc.get("expectancy") is not None
            and rc["expectancy"] > 0)
        criterios["A11"] = positivos >= 2
        if not criterios["A11"]:
            motivos.append(
                "A11: expectância > 0 em menos de 2 regimes com "
                f">= {FWD_MIN_REGIME_TRADES} trades cada "
                f"({positivos} regime(s))")

    # A12 — custos incluídos (números líquidos).
    fee_pct = cell.get("fee_pct")
    if fee_pct is None:
        criterios["A12"] = None
    else:
        criterios["A12"] = fee_pct > 0
        if not criterios["A12"]:
            motivos.append("A12: custos ausentes ou zero")

    return criterios, motivos


def _criterios_reprovacao_forward(cell):
    """Critérios de reprovação forward R1–R4 (extraído, I-51).

    Devolve ``(criterios, motivos)``. Lógica idêntica à que vivia em
    ``check_criteria_forward`` — só o lugar mudou.
    """
    criterios = {}
    motivos = []
    n = cell.get("n_trades")
    n_months = cell.get("n_months")
    expectancy = cell.get("expectancy")
    ci_high = cell.get("bootstrap_ci_high")
    profit_factor = cell.get("profit_factor")
    drawdown = cell.get("max_drawdown")
    blocks_gt_1 = cell.get("blocks_pf_gt_1")
    blocks_eval = cell.get("blocks_evaluated")

    def _has_sample():
        return n is not None and n >= FWD_MIN_TRADES

    def _has_months():
        return n_months is not None and n_months >= FWD_MIN_MONTHS

    # R1 — IC todo negativo.
    if ci_high is None or n is None or n_months is None:
        criterios["R1"] = None
    elif not (_has_sample() and _has_months()):
        criterios["R1"] = False
    else:
        criterios["R1"] = ci_high < 0
        if criterios["R1"]:
            motivos.append(f"R1: IC todo negativo (ci_high={ci_high})")

    # R2 — PF claramente negativo (inf nunca é < 0,8).
    if profit_factor is None or n is None or n_months is None:
        criterios["R2"] = None
    elif not (_has_sample() and _has_months()):
        criterios["R2"] = False
    else:
        criterios["R2"] = profit_factor < FWD_R2_MAX_PF
        if criterios["R2"]:
            motivos.append(f"R2: PF < {FWD_R2_MAX_PF} "
                           f"(valor: {profit_factor})")

    # R3 — drawdown catastrófico (E7: exige n_months >= 12).
    if drawdown is None or n is None or n_months is None:
        criterios["R3"] = None
    elif not (_has_sample() and _has_months()):
        criterios["R3"] = False
    else:
        criterios["R3"] = drawdown >= FWD_R3_MIN_DRAWDOWN
        if criterios["R3"]:
            motivos.append(
                f"R3: drawdown >= {FWD_R3_MIN_DRAWDOWN:.0%} "
                f"(valor: {drawdown:.0%})")

    # R4 — falha consistente no tempo (E7: sobre blocos avaliados,
    # N >= 3; N <= 2 = inconclusivo).
    if (blocks_gt_1 is None or blocks_eval is None
            or expectancy is None or n is None or n_months is None):
        criterios["R4"] = None
    elif blocks_eval < FWD_MIN_BLOCKS_EVALUATED:
        criterios["R4"] = None
    elif not (_has_sample() and _has_months()):
        criterios["R4"] = False
    else:
        criterios["R4"] = (blocks_gt_1 == 0 and expectancy < 0)
        if criterios["R4"]:
            motivos.append(
                "R4: 0 blocos avaliados com PF > 1 e "
                "expectância < 0")

    return criterios, motivos


def check_criteria_forward(cell, stage, milestone="12m",
                           evaluation_set=None):
    """Avalia os critérios forward A1–A12/R1–R4 (Fase 4 §4.6).

    ``cell`` é uma linha da tabela de evidências forward (estende
    a célula da Fase 3 com ``n_months``/``months_span``,
    ``profit_factor_stress``, ``blocks_pf_gt_1``/
    ``blocks_evaluated``, ``regime_cells`` e
    ``outperformance_diluted``). ``stage`` é ``F0`` | ``F1`` |
    ``F2`` | ``F3``; ``milestone`` é ``12m`` (alfa 0,01) ou ``24m``
    (alfa 0,04) para o A7. ``evaluation_set`` é o conjunto de
    avaliações sobre o qual se decide: com ele, o gate E11 (P-23)
    valida ANTES de qualquer critério — mistura de Ns de R1 ou de
    ``family_m`` levanta ``ValueError`` (fail-closed).

    Veredito: ``aprovar`` exige TODOS os A1–A12; ``reprovar``
    exige ao menos um R1–R4 preenchido integralmente E
    ``stage == "F3"``; todo o resto é ``inconclusivo``.
    Valores ``None`` em ``criterios`` significam "não aplicável /
    sem dado para avaliar" — e ``None`` nunca conta nem a favor
    nem contra (fail-closed nos dois sentidos). Em dúvida entre
    inconclusivo e reprovar, fica inconclusivo; em dúvida entre
    inconclusivo e aprovar, fica inconclusivo.

    Correções da revisão aplicadas (P-19): A6 por mercado (E5 —
    o PF estressado vem de `profit_factor_stress`, calculado pela
    sensibilidade de custos por mercado); A11 conjuntivo, sem
    aprovação restrita (E6); R3 com `n_months >= 12` e R4 sobre
    blocos avaliados, com N >= 3 (E7); A2 com dois portões —
    12 meses distintos E span <= 15 meses (E9); A10 com benchmark
    bruto de custos declarado (E17 — assimetria intencional e
    conservadora: a estratégia líquida precisa bater o B&H
    diluído bruto). PF `inf` segue a regra PF-inf (P-19) em A5 e
    A6. O binomial nunca é lido aqui (guarda BIN-1).

    Devolve ``{"veredicto", "criterios", "motivos"}``.
    """
    if evaluation_set is not None:
        validate_evaluation_set(evaluation_set)
    _guard_no_binomial(cell)
    criterios, motivos = _criterios_aprovacao_forward(cell, milestone)
    criterios_r, motivos_r = _criterios_reprovacao_forward(cell)
    criterios.update(criterios_r)
    motivos.extend(motivos_r)
    aprovacao = all(v is True for v in
                    (criterios[f"A{i}"] for i in range(1, 13)))
    reprovacao = [f"R{i}" for i in range(1, 5)
                  if criterios[f"R{i}"] is True]
    if stage != "F3":
        veredicto = "inconclusivo"
        if reprovacao:
            motivos.append(
                "reprovação exige estágio F3 "
                f"(estágio atual: {stage})")
    elif reprovacao:
        veredicto = "reprovar"
    elif aprovacao:
        veredicto = "aprovar"
    else:
        veredicto = "inconclusivo"
    return {"veredicto": veredicto, "criterios": criterios,
            "motivos": motivos}


# Vocabulário fechado do marcador de veredito forward (P-18).
DECISION_CODES = ("APROVAR", "REPROVAR", "INCONCLUSIVO")


def forward_decision_summary(forward_result):
    """Mapeamento C6 + marcador legível por máquina (P-18).

    O enum de `action` NÃO é ampliado: aprovar ->
    ``recomendar``; reprovar e inconclusivo -> ``ficar_de_fora``.
    A distinção entre reprovar e inconclusivo vive no marcador
    ``decision_code`` (vocabulário fechado) + ``rejection_criteria``
    (lista dos R preenchidos) dentro do `evidence_summary` — sem
    ele, uma reprovação sumiria como "ficar de fora comum" para
    qualquer consumidor que lesse só `action`.
    """
    veredicto = forward_result["veredicto"]
    criterios = forward_result.get("criterios", {})
    code = {"aprovar": "APROVAR", "reprovar": "REPROVAR"}.get(
        veredicto, "INCONCLUSIVO")
    # Só o veredito reprovar carrega critérios de rejeição: um R
    # preenchido fora de F3 não reprova (fica inconclusivo) e não
    # pode aparecer como rejeição.
    rejected = ([f"R{i}" for i in range(1, 5)
                 if criterios.get(f"R{i}") is True]
                if veredicto == "reprovar" else [])
    return {
        "action": ("recomendar" if veredicto == "aprovar"
                   else "ficar_de_fora"),
        "decision": veredicto,
        "decision_code": code,
        "rejection_criteria": rejected,
        "motivos": list(forward_result.get("motivos", [])),
    }


def verdict_of(recommendation):
    """Acessor único do veredito forward (P-18).

    Aceita um `RecommendationRecord`, um dict de
    `evidence_summary` ou o próprio resumo de
    `forward_decision_summary`. Lê `decision_code`; sem marcador
    válido, devolve "INCONCLUSIVO" (fail-closed — um registro
    legado sem marcador nunca é tratado como reprovação por
    acidente).
    """
    summary = recommendation
    if hasattr(recommendation, "evidence_summary"):
        summary = recommendation.evidence_summary
    elif isinstance(recommendation, dict):
        nested = recommendation.get("evidence_summary")
        if isinstance(nested, dict):
            summary = nested
    if isinstance(summary, dict):
        code = summary.get("decision_code")
        if code in DECISION_CODES:
            return code
    return "INCONCLUSIVO"


def recommend_sort_key(row):
    """Chave de ordenação EXPLÍCITA dos candidatos em ``recommend``
    (M12, I-41).

    Critério declarado, nesta ordem: maior limite inferior do
    bootstrap (``bootstrap_ci_low``) primeiro; desempate por maior
    profit factor; desempate final por (estratégia, versão, símbolo,
    timeframe) em ordem léxica — determinístico, sem depender de
    invariante implícita. ``None`` em CI ou PF vale ``-inf``
    (último, nunca primeiro): a ordenação nunca levanta
    ``TypeError`` comparando ``None`` com número. A tupla é
    negada nos dois primeiros campos para ordenar de forma
    ascendente com a mesma semântica (maior primeiro, léxico
    depois).
    """
    ci_low = row.get("bootstrap_ci_low")
    pf = row.get("profit_factor")
    ci = ci_low if ci_low is not None else float("-inf")
    pf_value = pf if pf is not None else float("-inf")
    return (-ci, -pf_value, row["strategy_name"],
            row["strategy_version"], row["symbol"], row["timeframe"])


def _recommend_forward(memory, symbol, timeframe, context_id, as_of,
                       stage, milestone):
    """Caminho forward de ``recommend`` (SEL-2, P-18).

    Decide sobre as avaliações do segmento ``"forward"`` com
    ``check_criteria_forward`` (A1–A12/R1–R4). O ``stage`` (F0–F3)
    é parâmetro — a janela forward não existe no banco nesta fase,
    e nenhum estágio é inferido de dado ausente. O gate E11 valida
    o conjunto de avaliações forward antes de decidir; em
    inconsistência, o veredito é ``ficar_de_fora`` com motivo
    explícito (D-X29), nunca exceção. Vereditos:

    - ao menos um ``aprovar`` -> vence o melhor por
      ``recommend_sort_key``; ``recomendar`` se VALIDADA, senão
      ``simular`` (estratégia REPROVADA na biblioteca nunca vence:
      é excluída dos candidatos a aprovar);
    - nenhum ``aprovar`` e ao menos um ``reprovar`` ->
      ``ficar_de_fora`` com ``decision_code`` REPROVAR e a união
      dos critérios R preenchidos;
    - resto -> ``ficar_de_fora`` com ``decision_code``
      INCONCLUSIVO.

    O ``evidence_summary`` sempre carrega o marcador
    (``decision``/``decision_code``/``rejection_criteria``) — ver
    ``forward_decision_summary`` e ``verdict_of``.
    """
    table = evidence_table(memory, symbol, timeframe, forward=True)
    global_rows = [row for row in table if row["regime"] is None]
    evaluation_set = list(_latest_evaluations(
        memory, symbol, timeframe, "forward").values())
    # E11: o gate vale para o conjunto mesmo quando todas as
    # estratégias estão REPROVADA (o `continue` abaixo pularia a
    # validação dentro de `check_criteria_forward`). D-X29: em
    # inconsistência, o veredito é ficar_de_fora com motivo
    # explícito (INCONCLUSIVO — não é reprovação) — nunca exceção
    # no meio da decisão.
    if evaluation_set:
        try:
            validate_evaluation_set(evaluation_set)
        except ValueError as exc:
            ctx = memory.get_row("contexts", "context_id", context_id)
            if ctx is None:
                raise ValueError(
                    f"contexto não encontrado: {context_id!r}")
            summary = {
                "decision": "inconclusivo",
                "decision_code": "INCONCLUSIVO",
                "rejection_criteria": [],
                "motivos": [
                    "conjunto de avaliações inconsistente (E11): "
                    f"{exc} — nenhuma aprovação sobre conjunto "
                    "misto"],
                "avaliacoes": len(global_rows),
                "stage": stage,
                "milestone": milestone,
            }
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
                risk_note=("Esta recomendação é um registro de "
                           "análise — não é uma ordem de compra ou "
                           "venda e não executa operações."),
                approved_by=None,
            )
            memory.append_recommendation(rec)
            return rec

    ctx = memory.get_row("contexts", "context_id", context_id)
    if ctx is None:
        raise ValueError(f"contexto não encontrado: {context_id!r}")
    regime_atual = ctx["regime"]

    aprovadas = []
    reprovadas = []
    motivos_todos = []
    for row in global_rows:
        state = current_state(memory, row["strategy_name"],
                              row["strategy_version"])
        if state == "REPROVADA":
            motivos_todos.append(
                "estratégia REPROVADA na biblioteca "
                f"({row['strategy_name']} {row['strategy_version']})")
            continue
        if state is None:
            # I-39 (Wave 4): estado desconhecido veta no caminho
            # forward, com motivo distinto da REPROVADA.
            motivos_todos.append(
                "estado desconhecido na biblioteca "
                f"({row['strategy_name']} {row['strategy_version']}) "
                "— sem aprovação")
            continue
        resultado = check_criteria_forward(
            row, stage, milestone, evaluation_set=evaluation_set)
        motivos_todos.extend(resultado["motivos"])
        if resultado["veredicto"] == "aprovar":
            aprovadas.append((row, state, resultado))
        elif resultado["veredicto"] == "reprovar":
            reprovadas.append((row, resultado))

    risk_note_base = (
        "Esta recomendação é um registro de análise — não é uma "
        "ordem de compra ou venda e não executa operações.")

    if aprovadas:
        aprovadas.sort(key=lambda item: recommend_sort_key(item[0]))
        winner, winner_state, resultado = aprovadas[0]
        action = ("recomendar" if winner_state == "VALIDADA"
                  else "simular")
        summary = forward_decision_summary(resultado)
        summary.update({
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
            # M-26 (D-X13): IC de Wilson — informação, não critério.
            "win_rate_ci": winner.get("win_rate_ci"),
            "family_m": winner["family_m"],
            "stage": stage,
            "milestone": milestone,
        })
        drawdown = winner["max_drawdown"]
        risk_note = (
            f"Drawdown máximo da avaliação: {drawdown * 100:.1f}%. "
            + risk_note_base)
        regime_cell = next(
            (rc for rc in (winner.get("regime_cells") or [])
             if rc["regime"] == regime_atual), None)
        if (regime_cell is None
                or regime_cell["n_trades"] < FWD_MIN_REGIME_TRADES):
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

    if reprovadas:
        rejected = sorted({code
                           for _, res in reprovadas
                           for code in res["criterios"]
                           if code.startswith("R")
                           and res["criterios"][code] is True})
        summary = {
            "decision": "reprovar",
            "decision_code": "REPROVAR",
            "rejection_criteria": rejected,
            "motivos": motivos_todos,
            "avaliacoes": len(global_rows),
            "stage": stage,
            "milestone": milestone,
        }
    else:
        summary = {
            "decision": "inconclusivo",
            "decision_code": "INCONCLUSIVO",
            "rejection_criteria": [],
            "motivos": motivos_todos,
            "avaliacoes": len(global_rows),
            "stage": stage,
            "milestone": milestone,
        }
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
        risk_note=risk_note_base,
        approved_by=None,
    )
    memory.append_recommendation(rec)
    return rec


def _ficar_de_fora_conjunto_inconsistente(
        memory, symbol, timeframe, context_id, as_of, n_avaliacoes,
        exc):
    """D-X29: conjunto inconsistente -> veredito, não exceção.

    O gate E11 recusa decidir sobre conjuntos mistos (N do R1 ou
    ``family_m``) — mas o ``recommend`` expressa a recusa como
    ``ficar_de_fora`` com o motivo explícito no
    ``evidence_summary``, em vez de levantar no meio da decisão.
    A recusa permanece: nenhuma aprovação sobre conjunto misto.
    O contexto inexistente continua levantando (erro do chamador,
    não veredito).
    """
    ctx = memory.get_row("contexts", "context_id", context_id)
    if ctx is None:
        raise ValueError(f"contexto não encontrado: {context_id!r}")
    motivo = (f"conjunto de avaliações inconsistente (E11): {exc} — "
              "nenhuma aprovação sobre conjunto misto")
    summary = {"motivo": motivo, "avaliacoes": n_avaliacoes}
    risk_note = (
        "Conjunto de avaliações inconsistente (N do R1 ou family_m "
        "mistos): o seletor recusa decidir sobre conjunto misto. "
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


def recommend(memory, symbol, timeframe, context_id, as_of,
              forward=False, stage=None, milestone="12m"):
    """Emite a recomendação do seletor para (símbolo, timeframe).

    Considera as linhas globais da tabela de evidências, aplica os
    critérios da §7.2 com o estado atual da biblioteca e, entre as
    aprovadas, escolhe pela chave explícita ``recommend_sort_key``
    (maior limite inferior do bootstrap; desempate por maior profit
    factor e, por fim, ordem léxica — M12). Estratégia ``VALIDADA``
    -> ``recomendar``; ``EM INVESTIGACAO`` / ``NOVA`` /
    ``EM MONITORAMENTO`` -> ``simular``. Sem aprovada ->
    ``ficar_de_fora``. O conjunto de avaliações candidatas passa
    pelo gate E11 (P-23) antes de decidir: mistura de Ns de R1 ou
    de ``family_m`` NÃO levanta — devolve ``ficar_de_fora`` com o
    motivo explícito no ``evidence_summary`` (D-X29). A recusa
    permanece (nenhuma aprovação sobre conjunto misto); só a
    expressão muda, de exceção para veredito.

    Com ``forward=True`` (SEL-2), decide pelo caminho forward
    (``_recommend_forward``): critérios A1–A12/R1–R4 com o
    ``stage`` informado (F0–F3, obrigatório) e o ``milestone``
    (``12m`` ou ``24m``). O ``evidence_summary`` carrega o
    marcador ``decision_code``/``rejection_criteria`` (P-18).

    A recomendação é qualificada pelo regime do contexto atual:
    se a célula (estratégia × regime atual) tiver menos de 30
    trades, o resumo registra ``regime_evidence: "sem evidencia"``
    e o ``risk_note`` avisa que não há afirmação sobre o regime.

    Grava o ``RecommendationRecord`` na memória e o devolve. Nunca
    devolve ação fora de ``simular`` | ``recomendar`` |
    ``ficar_de_fora``.
    """
    if forward:
        if stage is None:
            raise ValueError(
                "recommend(forward=True) exige stage (F0–F3)")
        return _recommend_forward(memory, symbol, timeframe,
                                  context_id, as_of, stage, milestone)
    table = evidence_table(memory, symbol, timeframe)
    global_rows = [row for row in table if row["regime"] is None]
    evaluation_set = list(_latest_evaluations(
        memory, symbol, timeframe).values())

    # D-X29: o gate E11 valida o conjunto ANTES de qualquer
    # critério; em inconsistência, o veredito é ficar_de_fora com
    # motivo explícito — nunca exceção no meio da decisão.
    if evaluation_set:
        try:
            validate_evaluation_set(evaluation_set)
        except ValueError as exc:
            return _ficar_de_fora_conjunto_inconsistente(
                memory, symbol, timeframe, context_id, as_of,
                len(global_rows), exc)

    aprovadas = []
    for row in global_rows:
        state = current_state(memory, row["strategy_name"],
                              row["strategy_version"])
        resultado = check_criteria(row, state,
                                   evaluation_set=evaluation_set)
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

    aprovadas.sort(key=lambda item: recommend_sort_key(item[0]))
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
        # M-26 (D-X13): IC de Wilson da taxa de acerto — informação,
        # não critério de aprovação.
        "win_rate_ci": winner.get("win_rate_ci"),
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
