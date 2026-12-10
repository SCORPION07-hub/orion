"""Adaptadores finos do laboratório (Fase 3, sub-etapa 3.2).

Estes adaptadores chamam as funções existentes (backtest,
walk-forward, R1, bootstrap, métricas) e traduzem o resultado para
os contratos da memória, SEM mudar as funções originais.

Só stdlib + pandas/numpy. Sem prints em código de biblioteca.
"""
import statistics
import uuid
from datetime import datetime, timezone

from core.contracts import BootstrapResult, Costs, Metrics, TradeRecord
from strategies.bootstrap import block_bootstrap_expectancy
from strategies.r1 import generate_random_entries, r1_pvalue

__all__ = [
    "periods_per_year_for",
    "metrics_from_result",
    "trades_to_records",
    "r1_eval",
    "bootstrap_eval",
]

# Períodos por ano (§5.6 do desenho da Fase 1): BTC 1h 8760;
# BTC/ETH 1d 365; B3/FIIs 1d 252.
_B3_FIIS_1D = ("PETR4", "VALE3", "HGLG11", "MXRF11")


def periods_per_year_for(symbol: str, timeframe: str) -> int:
    """Períodos por ano para (símbolo, timeframe).

    BTC 1h -> 8760; BTC/ETH 1d -> 365; B3/FIIs 1d (PETR4, VALE3,
    HGLG11, MXRF11) -> 252. Qualquer outro par levanta ValueError.
    """
    symbol = str(symbol).upper()
    timeframe = str(timeframe)
    if timeframe == "1h":
        if symbol == "BTC":
            return 8760
    elif timeframe == "1d":
        if symbol in ("BTC", "ETH"):
            return 365
        if symbol in _B3_FIIS_1D:
            return 252
    raise ValueError(
        f"sem períodos por ano definidos para {symbol} {timeframe}")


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


def bootstrap_eval(trade_returns, entry_months, seed=7,
                   n_resamples=10000, ci=0.90) -> BootstrapResult | None:
    """Envolve ``block_bootstrap_expectancy``.

    Devolve None quando há menos de 12 meses de entradas (a função
    levanta ValueError nesse caso — capturado aqui). Sem trades,
    também None.
    """
    returns = list(trade_returns or [])
    months = list(entry_months or [])
    if not returns:
        return None
    try:
        result = block_bootstrap_expectancy(
            returns, months, n_resamples=n_resamples, seed=seed, ci=ci)
    except ValueError:
        return None
    return BootstrapResult(
        observed_expectancy=result["observed_expectancy"],
        ci_low=result["ci_low"],
        ci_high=result["ci_high"],
        ci=result["ci"],
        n_months=result["n_months"],
        n_resamples=result["n_resamples"],
        seed=result["seed"],
    )
