"""Adaptadores finos do laboratório (Fase 3, sub-etapa 3.2).

Estes adaptadores chamam as funções existentes (backtest,
walk-forward, R1, bootstrap, métricas) e traduzem o resultado para
os contratos da memória, SEM mudar as funções originais.

Só stdlib + pandas/numpy. Sem prints em código de biblioteca.
"""
import json
import re
import statistics
import uuid
from dataclasses import dataclass
from datetime import datetime, timezone

from core.contracts import (
    BootstrapResult,
    Costs,
    FrozenDict,
    Metrics,
    TradeRecord,
)
from strategies.bootstrap import MIN_MONTHS, block_bootstrap_expectancy
from strategies.r1 import generate_random_entries, r1_pvalue

__all__ = [
    "periods_per_year_for",
    "bootstrap_status",
    "metrics_from_result",
    "trades_to_records",
    "r1_eval",
    "bootstrap_eval",
    "bootstrap_eval_detailed",
    "BootstrapOutcome",
    "BootstrapEntradaInvalida",
    "BootstrapMesesInsuficientes",
    "validate_family_m_unique",
]


def validate_family_m_unique(evaluations) -> int:
    """Validação de família (FAM-1/R-FAM): o ``family_m`` é único
    no conjunto de avaliações.

    ``evaluations`` é uma lista de linhas (dicts com ``family_m``,
    ex.: ``memory.fetch_all("evaluations")``, ou EvaluationRecords
    com o atributo). Devolve o ``family_m`` comum. Levanta
    ValueError (falha fechada) quando o conjunto é vazio, quando
    alguma avaliação não tem ``family_m`` declarado, ou quando há
    mais de um valor — uma janela não pode ter duas famílias.
    """
    rows = list(evaluations or [])
    if not rows:
        raise ValueError(
            "conjunto de avaliações vazio: sem family_m a validar")
    values = []
    for row in rows:
        value = (row.get("family_m") if isinstance(row, dict)
                 else getattr(row, "family_m", None))
        if value is None:
            raise ValueError(
                "avaliação sem family_m declarado: a família é "
                "obrigatória (falha fechada)")
        values.append(int(value))
    unique = sorted(set(values))
    if len(unique) != 1:
        raise ValueError(
            "family_m inconsistente no conjunto de avaliações: "
            f"{unique} — uma janela tem uma só família (R-FAM)")
    return unique[0]


class BootstrapEntradaInvalida(ValueError):
    """Entrada inválida para o bootstrap (erro de programação).

    Listas com tamanhos diferentes, ou ``ci`` fora de (0, 1).
    Nunca é convertida em ``None``: quem chama recebe o erro e o
    experimento falha antes de gravar (B5/I13).
    """


class BootstrapMesesInsuficientes(ValueError):
    """Menos de ``MIN_MONTHS`` meses distintos de entrada.

    Erro tipado da causa "poucos meses" (B5/I13). Carrega
    ``n_months`` como atributo. ``bootstrap_eval_detailed`` NÃO o
    levanta: traduz a causa num ``BootstrapOutcome`` com
    ``status == "poucos_meses"``; a classe existe para o contrato
    de erro da camada estatística (``strategies/bootstrap.py`` a
    levantará quando o desenho da Fase 4 §4.1.3 (a) for aplicado
    lá) e para quem chama ``block_bootstrap_expectancy`` direto.
    """

    def __init__(self, message, n_months=None):
        super().__init__(message)
        self.n_months = n_months


@dataclass(frozen=True)
class BootstrapOutcome:
    """Resultado distinguível de uma tentativa de bootstrap (B5/I13).

    ``status`` — um de ``"ok" | "sem_trades" | "poucos_meses" |
    "entrada_invalida"``; ``n_months`` — meses distintos de entrada
    observados (0 sem trades); ``reason`` — texto canônico do
    motivo, ex. ``"poucos_meses: n_months=4 < 12"``; ``result`` —
    preenchido SOMENTE quando ``status == "ok"``.

    Nota de escopo (Etapa 1, Especialista 2): o desenho da Fase 4
    §4.1.3 (f) prevê este tipo em ``core/contracts.py``; por limite
    de escopo desta tarefa (só ``learning/adapters.py``), ele vive
    aqui. Mover para ``core/contracts.py`` depois é só re-exportar.
    """

    status: str
    n_months: int
    reason: str
    result: BootstrapResult | None = None

# Períodos por ano (I-05, Wave 3/4): derivados do TIMEFRAME, não de
# lista hardcoded de símbolos. Regras:
# - Intraday (1m/M1, 5m, 15m, 30m, 1h): mercado 24/7 (cripto) —
#   segundos do ano / granularidade (1h -> 8760; 1m -> 525600).
#   Um ticker B3 em intraday NÃO tem calendário definido no sistema
#   (B3 não opera 24/7) e levanta ValueError — falha fechada, nunca
#   número inventado.
# - Diário (1d): B3/FIIs -> 252 pregões; demais (cripto) -> 365 dias.
#   A classificação B3 é por PADRÃO de ticker (4 letras + 1-2 dígitos:
#   PETR4, VALE3, HGLG11, MXRF11, ITUB4, ...) — generaliza para
#   qualquer ticker novo sem tocar em lista.
# - Semanal/mensal: 52 / 12 (iguais nos dois mercados).
# Comportamento preservado para todos os pares antigos: BTC 1h 8760;
# BTC/ETH 1d 365; PETR4/VALE3/HGLG11/MXRF11 1d 252.
_B3_TICKER_RE = re.compile(r"^[A-Z]{4}\d{1,2}$")
_INTRADAY_SECONDS = {
    "1m": 60, "M1": 60, "5m": 300, "15m": 900, "30m": 1800,
    "1h": 3600,
}
_SECONDS_PER_YEAR = 365 * 24 * 3600


def _is_b3_symbol(symbol: str) -> bool:
    """Ticker no padrão B3 (4 letras + 1-2 dígitos)."""
    return _B3_TICKER_RE.match(str(symbol).upper()) is not None


def periods_per_year_for(symbol: str, timeframe: str) -> int:
    """Períodos por ano para (símbolo, timeframe).

    Derivado do timeframe (I-05): intraday 24/7 e diário por
    mercado (B3 252, cripto 365), semanal 52, mensal 12. Qualquer
    outro par levanta ValueError.
    """
    symbol = str(symbol).upper()
    timeframe = str(timeframe)
    if timeframe in _INTRADAY_SECONDS:
        if _is_b3_symbol(symbol):
            raise ValueError(
                "sem períodos por ano definidos para intraday B3: "
                f"{symbol} {timeframe} — a B3 não opera 24/7 e o "
                "calendário intraday não está definido")
        return _SECONDS_PER_YEAR // _INTRADAY_SECONDS[timeframe]
    if timeframe == "1d":
        return 252 if _is_b3_symbol(symbol) else 365
    if timeframe == "1wk":
        return 52
    if timeframe == "1mo":
        return 12
    raise ValueError(
        f"sem períodos por ano definidos para {symbol} {timeframe}")


def _bootstrap_months(trade_rows, experiment_id):
    """Meses distintos (``YYYY-MM``) dos trades de um experimento.

    Devolve ``(n_trades, meses)``. ``entry_time`` chega como string
    ISO (``fetch_all``) ou datetime — os dois são aceitos.
    """
    months = set()
    n_trades = 0
    for row in trade_rows or []:
        if row.get("experiment_id") != experiment_id:
            continue
        n_trades += 1
        raw = row.get("entry_time")
        if raw is None:
            continue
        if isinstance(raw, datetime):
            moment = raw
        else:
            moment = datetime.fromisoformat(
                str(raw).replace("Z", "+00:00"))
        months.add(moment.strftime("%Y-%m"))
    return n_trades, months


def bootstrap_status(memory, evaluation_id) -> FrozenDict:
    """Resumo do bootstrap de UMA avaliação, para leitores (I14/P-32).

    Acessor mediado (opção (c), revisão §5.5): o monitor e os
    relatórios NÃO leem ``evaluations.bootstrap_json`` direto — o
    conhecimento do esquema vive só aqui, atrás deste contrato de
    retorno fixo. Devolve ``FrozenDict`` com::

        {"evaluation_id", "status": "ok" | "ausente",
         "ci_low", "ci_high", "n_months", "n_resamples", "seed",
         "reason": None | "poucos_meses" | "sem_trades"
                   | "motivo_nao_registrado"}

    - ``ok``: o IC gravado, idêntico ao ``bootstrap_json``.
    - ``ausente`` (``bootstrap_json`` NULL): o motivo é RECOMPOSTO
      a partir de ``trades`` (mesmo ``experiment_id``) — nunca
      recalculado (sem re-simulação: o bootstrap é fato registrado,
      não algo a recomputar em leitura): ``sem_trades`` (nenhum
      trade), ``poucos_meses`` (meses distintos < 12, com o
      ``n_months`` recomposto) ou ``motivo_nao_registrado`` (>= 12
      meses e mesmo assim NULL — causa engolida por I13,
      irrecuperável; não inventar causa).
    - ``evaluation_id`` desconhecido levanta ``ValueError``
      (falha fechada).
    """
    rows = memory.fetch_all("evaluations")
    row = next((r for r in rows
                if r.get("evaluation_id") == evaluation_id), None)
    if row is None:
        raise ValueError(
            "avaliação desconhecida: "
            f"{evaluation_id!r} — bootstrap_status só resume "
            "avaliações existentes (falha fechada, I14/P-32)")
    raw = row.get("bootstrap_json")
    if raw:
        data = json.loads(raw) if isinstance(raw, str) else dict(raw)
        return FrozenDict({
            "evaluation_id": evaluation_id,
            "status": "ok",
            "ci_low": data.get("ci_low"),
            "ci_high": data.get("ci_high"),
            "n_months": data.get("n_months"),
            "n_resamples": data.get("n_resamples"),
            "seed": data.get("seed"),
            "reason": None,
        })
    experiment_id = row.get("experiment_id")
    if experiment_id is None:
        # Sem experiment_id não há como vincular os trades: o motivo
        # é irrecuperável — não afirmar "sem_trades" sem prova.
        return FrozenDict({
            "evaluation_id": evaluation_id,
            "status": "ausente",
            "ci_low": None,
            "ci_high": None,
            "n_months": None,
            "n_resamples": None,
            "seed": None,
            "reason": "motivo_nao_registrado",
        })
    n_trades, months = _bootstrap_months(
        memory.fetch_all("trades"), experiment_id)
    if n_trades == 0:
        reason, n_months = "sem_trades", 0
    elif len(months) < MIN_MONTHS:
        reason, n_months = "poucos_meses", len(months)
    else:
        reason, n_months = "motivo_nao_registrado", len(months)
    return FrozenDict({
        "evaluation_id": evaluation_id,
        "status": "ausente",
        "ci_low": None,
        "ci_high": None,
        "n_months": n_months,
        "n_resamples": None,
        "seed": None,
        "reason": reason,
    })


def metrics_from_result(result: dict, periods_per_year: int) -> Metrics:
    """Constrói o contrato Metrics a partir de compute_metrics.

    ``result`` é o dict devolvido por
    ``strategies.metrics.compute_metrics`` (que já recebeu
    ``periods_per_year``). Mapeia TODOS os campos do contrato;
    chaves extras do dict (ex.: initial_capital) são ignoradas.
    """
    return Metrics(
        total_return=result.get("total_return"),
        total_return_gross=result.get("total_return_gross"),
        total_fees=result.get("total_fees"),
        n_trades=result.get("n_trades", 0),
        win_rate=result.get("win_rate"),
        win_rate_ci=result.get("win_rate_ci"),
        win_rate_pvalue=result.get("win_rate_pvalue"),
        sharpe_ratio=result.get("sharpe_ratio"),
        sortino_ratio=result.get("sortino_ratio"),
        profit_factor=result.get("profit_factor"),
        expectancy=result.get("expectancy"),
        expectancy_value=result.get("expectancy_value"),
        max_drawdown=result.get("max_drawdown", 0.0),
        calmar_ratio=result.get("calmar_ratio"),
        buy_and_hold_return=result.get("buy_and_hold_return", 0.0),
        buy_and_hold_diluted=result.get("buy_and_hold_diluted", 0.0),
        time_in_market=result.get("time_in_market"),
        outperformance=result.get("outperformance", 0.0),
        outperformance_diluted=result.get("outperformance_diluted", 0.0),
    )


def _as_datetime(value) -> datetime:
    """Timestamp do pandas -> datetime Python (preserva o tz)."""
    if hasattr(value, "to_pydatetime"):
        return value.to_pydatetime()
    return value


def trades_to_records(trades, strategy_name, strategy_version, symbol,
                      timeframe, costs, experiment_id, git_commit,
                      context_by_idx=None) -> list:
    """Mapeia os trades do backtest para TradeRecord.

    Cada dict de trade (``entry_time``, ``exit_time``,
    ``entry_price``, ``exit_price``, ``entry_idx``, ``exit_idx``,
    ``return``, ``return_gross``, ``fees``, ``entry_capital``,
    ``exit_capital``) vira um TradeRecord com origin="simulada",
    trade_id novo (uuid4), context_id do mapa ``context_by_idx``
    pela ``entry_idx`` (None sem mapa) e created_at em UTC.
    """
    if not isinstance(costs, Costs):
        costs = Costs(fee_pct=float(costs["fee_pct"]),
                      slippage_bps=float(costs["slippage_bps"]))
    now = datetime.now(timezone.utc)
    records = []
    for trade in trades:
        entry_idx = int(trade["entry_idx"])
        context_id = None
        if context_by_idx is not None:
            context_id = context_by_idx.get(entry_idx)
        records.append(TradeRecord(
            trade_id=str(uuid.uuid4()),
            strategy_name=strategy_name,
            strategy_version=strategy_version,
            symbol=symbol,
            timeframe=timeframe,
            entry_time=_as_datetime(trade["entry_time"]),
            exit_time=_as_datetime(trade["exit_time"]),
            entry_price=float(trade["entry_price"]),
            exit_price=float(trade["exit_price"]),
            entry_idx=entry_idx,
            exit_idx=int(trade["exit_idx"]),
            return_net=float(trade["return"]),
            return_gross=float(trade["return_gross"]),
            fees=float(trade["fees"]),
            entry_capital=float(trade["entry_capital"]),
            exit_capital=float(trade["exit_capital"]),
            origin="simulada",
            costs=costs,
            context_id=context_id,
            experiment_id=experiment_id,
            git_commit=git_commit,
            created_at=now,
        ))
    return records


def _simulated_trade_return(closes, entry, exit_, fee, slip_bps):
    """Retorno líquido de um trade simulado (R1), capital unitário.

    Mesma fórmula de ``scripts/reevaluate_lab.py``:
    ``_simulated_trade_return`` — compra a preço * (1 + slip),
    taxa sobre o nocional de cada lado, venda a preço * (1 - slip).
    """
    slip = slip_bps / 10000.0
    exec_in = closes[entry] * (1 + slip)
    shares = (1 - fee) / exec_in
    exec_out = closes[exit_] * (1 - slip)
    cash = shares * exec_out * (1 - fee)
    return cash - 1.0


def r1_eval(trade_durations, n_rows, seed_base, seed_offset=0,
            n_sims=1000, *, closes=None, observed_expectancy=None,
            fee_pct=0.001, slippage_bps=5.0) -> float | None:
    """Valor-p BRUTO do R1 (sem correção — a correção é do seletor).

    Sorteia entradas com ``generate_random_entries`` (mesmas
    durações da estratégia observada), simula os retornos com a
    mesma fórmula de ``scripts/reevaluate_lab.py``:
    ``_simulated_trade_return`` e devolve o valor-p de
    ``r1_pvalue``. A semente da simulação ``i`` é
    ``seed_base + seed_offset * n_sims + i`` (mesma convenção de
    EXP-1/EXP-2, onde o offset distingue as estratégias).
    Sem trades, devolve None.

    Nota: ``closes`` (closes avaliados, sem warm-up) e
    ``observed_expectancy`` (expectância líquida observada) são
    obrigatórios quando há trades — a assinatura pedida não os
    traz, mas sem eles não há como simular nem comparar; por isso
    entram como keyword-only.
    """
    durations = [int(d) for d in (trade_durations or [])]
    if not durations:
        return None
    if closes is None or observed_expectancy is None:
        raise ValueError(
            "r1_eval com trades exige closes e observed_expectancy")
    if int(n_rows) != len(closes):
        raise ValueError(
            f"n_rows ({n_rows}) difere de len(closes) ({len(closes)})")
    if any(d <= 0 for d in durations):
        raise ValueError("durações devem ser maiores que zero")
    simulated = []
    for i in range(int(n_sims)):
        entries = generate_random_entries(
            int(n_rows), durations,
            int(seed_base) + int(seed_offset) * int(n_sims) + i)
        simulated.append(statistics.mean(
            [_simulated_trade_return(closes, e, x, fee_pct, slippage_bps)
             for e, x in entries]))
    return r1_pvalue(observed_expectancy, simulated)


def bootstrap_eval_detailed(trade_returns, entry_months, seed=7,
                            n_resamples=10000, ci=0.90) -> BootstrapOutcome:
    """Bootstrap com a causa da ausência distinguível (B5/I13).

    Devolve um ``BootstrapOutcome``: ``ok`` (com ``result``), ou
    ``sem_trades`` (sem retornos) ou ``poucos_meses`` (menos de
    ``MIN_MONTHS`` meses distintos) com ``result=None`` e o motivo
    em ``reason``. Erro de entrada — listas com tamanhos
    diferentes, ou ``ci`` fora de (0, 1) — levanta
    ``BootstrapEntradaInvalida`` e NUNCA vira ``None``: é erro de
    programação e o experimento deve falhar antes de gravar.
    """
    returns = list(trade_returns or [])
    months = list(entry_months or [])
    if not returns:
        return BootstrapOutcome(
            status="sem_trades", n_months=0,
            reason="sem_trades: n_trades=0", result=None)
    if len(returns) != len(months):
        raise BootstrapEntradaInvalida(
            "trade_returns e entry_months devem ter o mesmo tamanho "
            f"(recebidos {len(returns)} e {len(months)})")
    if not 0 < ci < 1:
        raise BootstrapEntradaInvalida(
            f"ci deve estar entre 0 e 1 (recebido {ci})")
    n_months = len(set(months))
    if n_months < MIN_MONTHS:
        return BootstrapOutcome(
            status="poucos_meses", n_months=n_months,
            reason=f"poucos_meses: n_months={n_months} < {MIN_MONTHS}",
            result=None)
    result = block_bootstrap_expectancy(
        returns, months, n_resamples=n_resamples, seed=seed, ci=ci)
    return BootstrapOutcome(
        status="ok", n_months=result["n_months"],
        reason=f"ok: n_months={result['n_months']}",
        result=BootstrapResult(
            observed_expectancy=result["observed_expectancy"],
            ci_low=result["ci_low"],
            ci_high=result["ci_high"],
            ci=result["ci"],
            n_months=result["n_months"],
            n_resamples=result["n_resamples"],
            seed=result["seed"],
        ))


def bootstrap_eval(trade_returns, entry_months, seed=7,
                   n_resamples=10000, ci=0.90) -> BootstrapResult | None:
    """Envolve ``block_bootstrap_expectancy`` (wrapper fino).

    Devolve None quando não há IC (sem trades ou poucos meses).
    NÃO usar em código novo: não distingue as causas — prefira
    ``bootstrap_eval_detailed``. Erro de entrada levanta
    ``BootstrapEntradaInvalida`` (não vira None).
    """
    return bootstrap_eval_detailed(
        trade_returns, entry_months, seed=seed,
        n_resamples=n_resamples, ci=ci).result
