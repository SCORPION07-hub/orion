# ARQUIVADO (Wave 2a, 10/12/2026) — NÃO EXECUTAR.
# Ver scripts/arquivo/README.md. Este script lê o holdout sem
# HoldoutSession (H1/P-38) e é recusado pela guarda atual.
# Preservado como registro histórico (git log --follow).
"""Diagnóstico de frequência de sinais e regime (pré-registrado).

Uso: .venv/bin/python scripts/diagnose_regime.py
Executa o pré-registro em docs/DIAGNOSTICO_REGIME_PRE_REGISTRO.md
e nada além dele. Somente dados de desenvolvimento (24 meses).
Holdout fechado. Não altera código ou parâmetros das v1 (o ADX é
uma medida nova, só para o diagnóstico). Não cria estratégias,
não otimiza, não declara vantagem nem reclassifica o MACD.

Saída: imprime a análise e salva
storage/reports/diagnostico_regime_2026-12-06.json.
"""
import json
import math
import statistics
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np

from data.history import load_history
from indicators.compute import compute_all
from indicators.trend import adx as adx_fn
from strategies import (
    macd_signals,
    prepare_segment,
    run_backtest,
    split_development,
    trend_rsi_signals,
)

FEE = 0.001
SLIP_BPS = 5
WARM_UP = 250
ADX_PERIOD = 14
VOL_WINDOW = 20
ADX_TREND = 25.0

ASSETS = [
    ("BTC", "coinbase", "1h", 8760),
    ("BTC", "coinbase", "1d", 365),
    ("ETH", "coinbase", "1d", 365),
    ("PETR4", "brapi", "1d", 252),
    ("VALE3", "brapi", "1d", 252),
    ("HGLG11", "yahoo", "1d", 252),
    ("MXRF11", "yahoo", "1d", 252),
]


def _fmt(x, digits=4):
    if x is None:
        return "None"
    if isinstance(x, float) and math.isinf(x):
        return "inf"
    return f"{x:.{digits}f}"


def _pnl(trade):
    return trade["exit_capital"] - trade["entry_capital"]


def _signal_frequency(symbol, source, timeframe, ppy):
    """Parte A: frequência de sinais nas 14 combinações."""
    df, _ = load_history(source, symbol, timeframe, period="4y")
    dev_start, dev_end = split_development(
        df, warm_up=WARM_UP, dev_months=24, holdout_months=12)
    seg = prepare_segment(df, dev_start, dev_end, WARM_UP)
    seg = compute_all(seg)
    evaluated = seg.iloc[WARM_UP:]
    months = evaluated["timestamp"].dt.strftime("%Y-%m").nunique()
    out = {"asset": symbol, "timeframe": timeframe, "months": int(months),
           "evaluated_rows": len(evaluated), "strategies": {}}
    for name, fn in (("TrendRSI", trend_rsi_signals),
                     ("MACD", macd_signals)):
        sig = fn(seg)
        ev = sig.iloc[WARM_UP:]
        n_buy = int((ev == "BUY").sum())
        n_sell = int((ev == "SELL").sum())
        n_wait = int((ev == "WAIT").sum())
        seg2 = seg.copy()
        seg2["signal"] = sig
        res = run_backtest(seg2, 10000.0, fee_pct=FEE,
                           slippage_bps=SLIP_BPS, warm_up=WARM_UP)
        n_trades = len(res["trades"])
        out["strategies"][name] = {
            "buy_signals": n_buy,
            "sell_signals": n_sell,
            "wait_signals": n_wait,
            "buy_per_month": n_buy / months,
            "sell_per_month": n_sell / months,
            "pct_buy": n_buy / len(ev),
            "pct_sell": n_sell / len(ev),
            "pct_wait": n_wait / len(ev),
            "trades": n_trades,
            "trades_per_buy_signal": n_trades / n_buy if n_buy else None,
            "classification": (
                "praticamente sem sinal" if n_buy / months < 1 else
                "frequência baixa" if n_buy / months < 2 else
                "frequência suficiente"),
        }
    return out


def _bucket_stats(trades, key_fn):
    """Estatísticas por balde de regime. key_fn(trade) -> rótulo."""
    buckets = {}
    for t in trades:
        buckets.setdefault(key_fn(t), []).append(t)
    out = {}
    for label, ts in buckets.items():
        pnls = [_pnl(t) for t in ts]
        out[label] = {
            "n_trades": len(ts),
            "mean_return": statistics.mean([t["return"] for t in ts]),
            "win_rate": sum(1 for t in ts if t["return"] > 0) / len(ts),
            "total_pnl": sum(pnls),
        }
    return out


def _regime_analysis():
    """Parte B: dependência de regime do P&L (BTC 1h)."""
    df, _ = load_history("coinbase", "BTC", "1h", period="4y")
    dev_start, dev_end = split_development(
        df, warm_up=WARM_UP, dev_months=24, holdout_months=12)
    seg = prepare_segment(df, dev_start, dev_end, WARM_UP)
    seg = compute_all(seg)
    adx_out = adx_fn(seg["high"], seg["low"], seg["close"],
                     period=ADX_PERIOD)
    seg["adx"] = adx_out["adx"]
    logret = np.log(seg["close"] / seg["close"].shift(1))
    seg["realized_vol"] = logret.rolling(VOL_WINDOW).std()
    evaluated = seg.iloc[WARM_UP:]
    vol_median = float(evaluated["realized_vol"].median())
    out = {"asset": "BTC", "timeframe": "1h",
           "vol_median": vol_median, "strategies": {}}
    for name, fn in (("MACD", macd_signals),
                     ("TrendRSI", trend_rsi_signals)):
        seg2 = seg.copy()
        seg2["signal"] = fn(seg2)
        res = run_backtest(seg2, 10000.0, fee_pct=FEE,
                           slippage_bps=SLIP_BPS, warm_up=WARM_UP)
        trades = res["trades"]
        # Os índices dos trades são posições no segmento (com
        # warm-up); ADX e volatilidade estão alinhados a ele.
        adx_at = seg["adx"].to_numpy()
        vol_at = seg["realized_vol"].to_numpy()

        def entry_trend(t):
            return ("tendência" if adx_at[t["entry_idx"]] > ADX_TREND
                    else "consolidação")

        def entry_vol(t):
            return ("alta" if vol_at[t["entry_idx"]] > vol_median
                    else "baixa")

        def mean_adx_trend(t):
            m = float(np.nanmean(
                adx_at[t["entry_idx"]:t["exit_idx"] + 1]))
            return "tendência" if m > ADX_TREND else "consolidação"

        buckets = {
            "entry_adx": _bucket_stats(trades, entry_trend),
            "entry_vol": _bucket_stats(trades, entry_vol),
            "mean_adx_during_trade": _bucket_stats(trades, mean_adx_trend),
        }
        gross_profit = sum(_pnl(t) for t in trades if t["return"] > 0)
        gross_loss = sum(_pnl(t) for t in trades if t["return"] <= 0)
        trend = buckets["entry_adx"].get("tendência", {})
        flat = buckets["entry_adx"].get("consolidação", {})
        if (trend.get("n_trades", 0) >= 10
                and flat.get("n_trades", 0) >= 10):
            if (trend["mean_return"] > 0 and flat["mean_return"] < 0):
                verdict = ("consistente com dependência de regime")
            elif flat["mean_return"] > trend["mean_return"]:
                verdict = "não apoiado"
            else:
                verdict = "inconclusivo"
        else:
            verdict = ("inconclusivo (balde com menos de 10 trades)")
        out["strategies"][name] = {
            "n_trades": len(trades),
            "gross_profit": gross_profit,
            "gross_loss": gross_loss,
            "buckets": buckets,
            "verdict": verdict,
        }
    return out


def main():
    freq = [_signal_frequency(s, src, tf, ppy)
            for s, src, tf, ppy in ASSETS]
    regime = _regime_analysis()
    out = {"part_a_signal_frequency": freq,
           "part_b_regime": regime,
           "warm_up": WARM_UP, "adx_period": ADX_PERIOD,
           "vol_window": VOL_WINDOW, "adx_trend_threshold": ADX_TREND,
           "holdout": "FECHADO — não avaliado"}
    out_path = Path("storage/reports") / (
        f"diagnostico_regime_{date.today().isoformat()}.json")
    out_path.write_text(json.dumps(out, indent=2, default=str),
                        encoding="utf-8")
    print(f"Resultado salvo em {out_path}")
    print("\n===== PARTE A — frequência de sinais =====")
    for r in freq:
        for name, s in r["strategies"].items():
            print(f"  {r['asset']} {r['timeframe']} {name}: BUY "
                  f"{s['buy_signals']} ({_fmt(s['buy_per_month'], 2)}/mês, "
                  f"{_fmt(s['pct_buy'], 2)} das linhas) | SELL "
                  f"{s['sell_signals']} | WAIT "
                  f"{s['wait_signals']} | trades {s['trades']} | "
                  f"trades/BUY {_fmt(s['trades_per_buy_signal'], 2)} | "
                  f"{s['classification']}")
    print("\n===== PARTE B — regime (BTC 1h) =====")
    print(f"  mediana da volatilidade realizada (20 períodos): "
          f"{_fmt(regime['vol_median'], 4)}")
    for name, s in regime["strategies"].items():
        print(f"\n  {name} ({s['n_trades']} trades): veredito "
              f"{s['verdict']}")
        for bname, buckets in s["buckets"].items():
            for label, b in buckets.items():
                print(f"    {bname} = {label}: {b['n_trades']} trades | "
                      f"retorno médio {_fmt(b['mean_return'])} | acerto "
                      f"{_fmt(b['win_rate'], 2)} | P&L "
                      f"{_fmt(b['total_pnl'], 2)}")


if __name__ == "__main__":
    main()
