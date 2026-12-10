"""Motor de aprendizado do ORION (Fase 3, sub-etapa 3.3).

Agrega avaliações, trades e contextos em aprendizados registrados
(``LearningRecord``) e propõe hipóteses motoras falsificáveis
(``HypothesisRecord``, origem ``motor``) a partir dos aprendizados
com evidência positiva.

Regras (docs/FASE3_PROPOSTA_TECNICA.md §7.2 item 8 e §7.3):

- afirmação sobre um regime específico exige ao menos 30 trades
  NAQUELA célula (estratégia × regime); hipótese global exige ao
  menos 30 trades no total;
- confiança "alta" nunca aparece sem validação independente
  (segmento "validacao") e sem bootstrap com limite inferior > 0;
- o motor não propõe investigar vantagem onde não há evidência
  positiva (expectância > 0 e PF > 1, ou nenhuma perda);
- tudo é gravado numa única transação e nunca duplica o que já
  existe (mesmo título e mesmo statement).
"""
import json
import re
import uuid
from datetime import datetime, timezone

from core.contracts import (
    HypothesisRecord,
    HypothesisState,
    LearningRecord,
)

__all__ = [
    "aggregate_by_regime",
    "learn",
    "propose_hypotheses",
]

# Critérios de aprovação/descarte declarados junto de cada hipótese
# do motor (§7.3): falsificáveis e verificáveis em validação.
APPROVAL_CRITERIA = (
    "expectância líquida > 0 com IC 90% do bootstrap com limite "
    "inferior > 0 em segmento de validação",
    "R1 p-valor corrigido < 0,05",
    "ao menos 30 trades",
)

_MIN_TRADES_GLOBAL = 30
_MIN_TRADES_REGIME_HYPOTHESIS = 30
_MIN_TRADES_REGIME_LEARNING = 5

_TITLE_RE = re.compile(
    r"^(.*) \((global|tendencia|consolidacao|indefinido)\)$")


def _now(as_of=None):
    """Instante de referência (``as_of`` ou agora), sempre em UTC."""
    if as_of is None:
        return datetime.now(timezone.utc)
    if as_of.tzinfo is None:
        return as_of.replace(tzinfo=timezone.utc)
    return as_of


def _cell(returns, pnls=None):
    """Estatísticas de uma célula: n, expectância, PF e win_rate.

    Profit factor: soma dos PnLs positivos / soma dos módulos dos
    negativos, em MOEDA (``exit_capital - entry_capital``) — a
    mesma definição de ``strategies/metrics.profit_factor``. Sem
    PnLs, usa os retornos (que coincidem quando o capital é
    constante). ``None`` quando não há perdas (convenção do
    contrato ``Metrics``: PF sem perdas não é um número finito).
    """
    n = len(returns)
    if n == 0:
        return {"n_trades": 0, "expectancy": None,
                "profit_factor": None, "win_rate": None}
    if pnls is None:
        pnls = list(returns)
    gains = sum(p for p in pnls if p > 0)
    losses = sum(-p for p in pnls if p < 0)
    profit_factor = None if losses == 0 else gains / losses
    return {
        "n_trades": n,
        "expectancy": sum(returns) / n,
        "profit_factor": profit_factor,
        "win_rate": sum(1 for r in returns if r > 0) / n,
    }


def aggregate_by_regime(memory, strategy_name, strategy_version,
                        symbol, timeframe):
    """Agrega os trades de uma combinação por regime (``ctx-v1``).

    Trades sem ``context_id`` (ou com contexto desconhecido) são
    contados à parte em ``sem_contexto`` e NÃO entram em nenhuma
    célula de regime. Células sem trades não aparecem em
    ``por_regime``. O agregado ``global`` cobre todos os trades da
    combinação, com e sem contexto.
    """
    contexts = {row["context_id"]: row["regime"]
                for row in memory.fetch_all("contexts")}
    by_regime = {}
    by_regime_pnl = {}
    all_returns = []
    all_pnls = []
    sem_contexto = 0
    for row in memory.fetch_all("trades"):
        if (row["strategy_name"] != strategy_name
                or row["strategy_version"] != strategy_version
                or row["symbol"] != symbol
                or row["timeframe"] != timeframe):
            continue
        pnl = float(row["exit_capital"]) - float(row["entry_capital"])
        all_returns.append(row["return_net"])
        all_pnls.append(pnl)
        regime = contexts.get(row["context_id"])
        if regime is None:
            sem_contexto += 1
        else:
            by_regime.setdefault(regime, []).append(row["return_net"])
            by_regime_pnl.setdefault(regime, []).append(pnl)
    return {
        "global": _cell(all_returns, all_pnls),
        "por_regime": {regime: _cell(returns, by_regime_pnl[regime])
                       for regime, returns in by_regime.items()},
        "sem_contexto": sem_contexto,
    }


def _fmt_pct(value):
    """Expectância em percentagem, no formato pt-BR ("-0,17%")."""
    if value is None:
        return "n/d"
    return f"{value * 100:.2f}%".replace(".", ",")


def _fmt_pf(value):
    """Profit factor no formato pt-BR ("0,79"); "n/d" sem perdas."""
    if value is None:
        return "n/d"
    if value == float("inf"):
        return "∞"
    return f"{value:.2f}".replace(".", ",")


def _fmt_p(value):
    """p-valor no formato pt-BR ("0,51"); "n/d" sem valor."""
    if value is None:
        return "n/d"
    return f"{value:.2f}".replace(".", ",")


def _verdict(expectancy, profit_factor):
    """Veredicto factual: há evidência positiva de vantagem?

    Positiva quando a expectância é > 0 e o PF é > 1 — ou quando não
    há perdas (PF indefinido porque não houve o que dividir).
    Qualquer outro caso é "sem evidência de vantagem".
    """
    if (expectancy is not None and expectancy > 0
            and (profit_factor is None or profit_factor > 1)):
        return "com evidência de vantagem"
    return "sem evidência de vantagem"


def _choose_evaluation(evaluations):
    """Avaliação de referência da combinação: maior amostra.

    Desempate determinístico pelo ``evaluation_id``.
    """
    return max(evaluations,
               key=lambda ev: (json.loads(ev["metrics_json"])["n_trades"],
                               ev["evaluation_id"]))


def _bootstrap_ci_low(evaluation):
    """Limite inferior do IC do bootstrap, ou None sem bootstrap."""
    raw = evaluation.get("bootstrap_json")
    if raw is None:
        return None
    return json.loads(raw)["ci_low"]


def _metrics_numbers(evaluation):
    """Números do aprendizado global: as métricas da avaliação.

    A avaliação é a fonte autoritativa dos números globais
    (expectância, PF em moeda, win rate, n_trades): o PF da
    avaliação usa PnL em moeda (composto), enquanto a agregação
    dos trades usaria soma de retornos — valores diferentes. A
    agregação dos trades só vale para as células de regime, onde
    não existe avaliação própria.
    """
    metrics = json.loads(evaluation["metrics_json"])
    return {
        "n_trades": metrics["n_trades"],
        "expectancy": metrics["expectancy"],
        "profit_factor": metrics["profit_factor"],
        "win_rate": metrics["win_rate"],
    }


def _global_numbers(aggregate, evaluation):
    """Números do aprendizado global (sempre da avaliação)."""
    return _metrics_numbers(evaluation)


def _global_confidence(n_trades, evaluations):
    """Confiança do aprendizado global (§9 3.3).

    "alta" SOMENTE com amostra >= 30, bootstrap com limite inferior
    > 0 E uma avaliação no segmento "validacao" para a mesma
    combinação; sem validação, o teto é "media".
    """
    if n_trades < _MIN_TRADES_GLOBAL:
        return "baixa"
    has_validation = any(ev["segment"] == "validacao"
                         for ev in evaluations)
    has_positive_bootstrap = any(
        (_bootstrap_ci_low(ev) or 0) > 0 for ev in evaluations)
    if has_validation and has_positive_bootstrap:
        return "alta"
    return "media"


def learn(memory, as_of=None):
    """Agrega avaliações em aprendizados e os grava na memória.

    Para cada combinação (estratégia, versão, símbolo, timeframe)
    com ao menos uma avaliação: um aprendizado global e um por
    regime para cada célula com ao menos 5 trades. Cada aprendizado
    cita como evidência os ``evaluation_id`` da combinação. Grava
    tudo numa única transação, pulando os aprendizados que já
    existem (mesmo título e mesmo statement). Devolve os
    ``LearningRecord`` efetivamente gravados.
    """
    now = _now(as_of)
    evaluations = memory.fetch_all("evaluations")
    combos = {}
    for ev in evaluations:
        key = (ev["strategy_name"], ev["strategy_version"],
               ev["symbol"], ev["timeframe"])
        combos.setdefault(key, []).append(ev)
    existing = {(row["title"], row["statement"])
                for row in memory.fetch_all("learnings")}
    written = []
    with memory.transaction():
        for key, evs in combos.items():
            name, version, symbol, timeframe = key
            ev_ids = tuple(ev["evaluation_id"] for ev in evs)
            aggregate = aggregate_by_regime(memory, name, version,
                                            symbol, timeframe)
            chosen = _choose_evaluation(evs)
            numbers = _global_numbers(aggregate, chosen)
            candidates = [(
                f"{name} {version} {symbol} {timeframe} (global)",
                f"{name} {version} em {symbol} {timeframe} "
                f"({chosen['segment']}): {numbers['n_trades']} trades, "
                f"expectância {_fmt_pct(numbers['expectancy'])}, "
                f"PF {_fmt_pf(numbers['profit_factor'])}, "
                f"R1 p={_fmt_p(chosen['r1_pvalue'])} — "
                f"{_verdict(numbers['expectancy'], numbers['profit_factor'])}",
                _global_confidence(numbers["n_trades"], evs),
            )]
            for regime, cell in aggregate["por_regime"].items():
                if cell["n_trades"] < _MIN_TRADES_REGIME_LEARNING:
                    continue
                candidates.append((
                    f"{name} {version} {symbol} {timeframe} ({regime})",
                    f"{name} {version} em {symbol} {timeframe} "
                    f"({regime}): {cell['n_trades']} trades, "
                    f"expectância {_fmt_pct(cell['expectancy'])}, "
                    f"PF {_fmt_pf(cell['profit_factor'])} — "
                    f"{_verdict(cell['expectancy'], cell['profit_factor'])}",
                    "media" if cell["n_trades"] >= _MIN_TRADES_GLOBAL
                    else "baixa",
                ))
            for title, statement, confidence in candidates:
                if (title, statement) in existing:
                    continue
                record = LearningRecord(
                    learning_id=str(uuid.uuid4()),
                    title=title,
                    statement=statement,
                    evidence_refs=ev_ids,
                    confidence=confidence,
                    created_at=now,
                )
                memory.append_learning(record)
                existing.add((title, statement))
                written.append(record)
    return written


def _parse_learning_title(title):
    """Extrai (estratégia, versão, símbolo, timeframe, escopo).

    Devolve None quando o título não segue o formato do ``learn``.
    """
    match = _TITLE_RE.match(title)
    if match is None:
        return None
    parts = match.group(1).rsplit(" ", 3)
    if len(parts) != 4:
        return None
    name, version, symbol, timeframe = parts
    return name, version, symbol, timeframe, match.group(2)


def _has_positive_evidence(statement):
    """O aprendizado afirma evidência positiva de vantagem?"""
    if "sem evidência de vantagem" in statement:
        return False
    return "com evidência de vantagem" in statement


def _hypothesis_text(name, version, symbol, timeframe, scope, cell):
    """Título e statement da hipótese motora de vantagem."""
    expectancy = _fmt_pct(cell["expectancy"])
    pf = _fmt_pf(cell["profit_factor"])
    if scope == "global":
        title = (f"{name} {version} {symbol} {timeframe} "
                 "(global): vantagem a validar")
        statement = (
            f"{name} {version} em {symbol} {timeframe} (global): "
            f"{cell['n_trades']} trades, expectância {expectancy}, "
            f"PF {pf} — hipótese: a estratégia mantém expectância "
            f"líquida positiva; validar em segmento de validação com "
            f"ao menos 30 trades.")
    else:
        title = (f"{name} {version} {symbol} {timeframe} "
                 f"({scope}): vantagem em {scope} a validar")
        statement = (
            f"{name} {version} em {symbol} {timeframe} ({scope}): "
            f"{cell['n_trades']} trades em {scope}, expectância "
            f"{expectancy}, PF {pf} — hipótese: a vantagem se mantém "
            f"no regime {scope}; validar em segmento de validação com "
            f"ao menos 30 trades na célula.")
    return title, statement


def propose_hypotheses(memory, as_of=None):
    """Propõe hipóteses motoras a partir dos aprendizados.

    Para cada aprendizado com confiança "media" ou "alta" e com
    evidência positiva de vantagem, gera UMA hipótese falsificável
    (origem "motor", pré-registrada agora, com critérios de
    aprovação declarados). Regra dos 30 por regime (§7.2 item 8):
    hipótese sobre um regime específico SÓ com >= 30 trades na
    célula; hipótese global SÓ com >= 30 trades no total — a
    verificação usa ``aggregate_by_regime``. Hipóteses cujo
    statement já existe são puladas. Cada hipótese é gravada junto
    com seu evento inicial ("proposta") numa única transação.
    Devolve as hipóteses efetivamente gravadas.
    """
    now = _now(as_of)
    existing = {row["statement"]
                for row in memory.fetch_all("hypotheses")}
    written = []
    with memory.transaction():
        for row in memory.fetch_all("learnings"):
            if row["confidence"] not in ("media", "alta"):
                continue
            if not _has_positive_evidence(row["statement"]):
                continue
            parsed = _parse_learning_title(row["title"])
            if parsed is None:
                continue
            name, version, symbol, timeframe, scope = parsed
            aggregate = aggregate_by_regime(memory, name, version,
                                            symbol, timeframe)
            if scope == "global":
                # Números da avaliação de referência (métricas
                # autoritativas, PF em moeda), não da agregação.
                evs = [ev for ev in memory.fetch_all("evaluations")
                       if (ev["strategy_name"] == name
                           and ev["strategy_version"] == version
                           and ev["symbol"] == symbol
                           and ev["timeframe"] == timeframe)]
                if not evs:
                    continue
                cell = _metrics_numbers(_choose_evaluation(evs))
            else:
                cell = aggregate["por_regime"].get(scope)
                if cell is None:
                    continue
            if cell["n_trades"] < _MIN_TRADES_REGIME_HYPOTHESIS:
                continue
            title, statement = _hypothesis_text(
                name, version, symbol, timeframe, scope, cell)
            if statement in existing:
                continue
            record = HypothesisRecord(
                hypothesis_id=str(uuid.uuid4()),
                title=title,
                statement=statement,
                origin="motor",
                preregistered_at=now,
                approval_criteria=APPROVAL_CRITERIA,
                experiment_ids=(),
            )
            memory.append_hypothesis(record)
            memory.append_hypothesis_state(HypothesisState(
                state_id=0,
                hypothesis_id=record.hypothesis_id,
                old_state=None,
                new_state="proposta",
                approval_id=None,
                decided_at=now,
                created_at=now,
            ))
            existing.add(statement)
            written.append(record)
    return written
