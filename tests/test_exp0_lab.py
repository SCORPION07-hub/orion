"""Testes do modo lab — EXP-0 (correções pós-auditoria do Loide).

Autorização do Atlas (06/12/2026): o modo lab exige warm_up mínimo
de 200 linhas, com erro explícito quando insuficiente. O modo legacy
(sem mínimo) preserva warm_up=0 e a reprodução 14/14.
"""
import math
import sys
import unittest
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from indicators.compute import compute_all
from strategies import (
    LAB_MIN_WARM_UP,
    evaluate_strategy,
    run_backtest,
    trend_rsi_signals,
    walk_forward,
)


def _ohlc(n, start="2025-01-01", freq="h"):
    ts = pd.date_range(start, periods=n, freq=freq, tz="UTC")
    closes = [100 + 10 * math.sin(i / 5.0) + 0.05 * i for i in range(n)]
    opens = [closes[0] * 0.999] + closes[:-1]
    return pd.DataFrame({
        "timestamp": ts, "symbol": "BTC",
        # I-31: high/low cobrem open E close (open = close anterior;
        # high = close*1,005 era inconsistente quando a série caía).
        "open": opens,
        "high": [max(o, c) * 1.005 for o, c in zip(opens, closes)],
        "low": [min(o, c) * 0.995 for o, c in zip(opens, closes)],
        "close": closes, "volume": [1000] * n, "source": "coinbase",
    })


def _with_signals(df):
    out = compute_all(df)
    out["signal"] = trend_rsi_signals(out)
    return out


class TestLabMinWarmUp(unittest.TestCase):
    def test_lab_min_is_200(self):
        self.assertEqual(LAB_MIN_WARM_UP, 200)

    def test_run_backtest_below_min_raises(self):
        df = _with_signals(_ohlc(500))
        with self.assertRaises(ValueError):
            run_backtest(df, 10000.0, fee_pct=0.0, slippage_bps=0, warm_up=100,
                         min_warm_up=LAB_MIN_WARM_UP)

    def test_run_backtest_at_min_runs(self):
        df = _with_signals(_ohlc(500))
        res = run_backtest(df, 10000.0, fee_pct=0.0, slippage_bps=0, warm_up=200,
                           min_warm_up=LAB_MIN_WARM_UP)
        self.assertEqual(res["warm_up"], 200)

    def test_run_backtest_no_min_legacy_preserved(self):
        # Sem mínimo, warm_up=0 continua válido (modo legacy).
        df = _with_signals(_ohlc(500))
        res = run_backtest(df, 10000.0, fee_pct=0.0, slippage_bps=0,
                           warm_up=0)
        self.assertEqual(res["warm_up"], 0)

    def test_evaluate_strategy_below_min_raises(self):
        df = _with_signals(_ohlc(500))
        with self.assertRaises(ValueError):
            evaluate_strategy(df, 10000.0, fee_pct=0.0, slippage_bps=0,
                              warm_up=35,
                              min_warm_up=LAB_MIN_WARM_UP)

    def test_evaluate_strategy_at_min_runs(self):
        df = _with_signals(_ohlc(500))
        res = evaluate_strategy(df, 10000.0, fee_pct=0.0, slippage_bps=0,
                                warm_up=200,
                                min_warm_up=LAB_MIN_WARM_UP)
        self.assertEqual(res["full"]["warm_up"], 200)

    def test_walk_forward_below_min_raises(self):
        df = _with_signals(_ohlc(500))
        with self.assertRaises(ValueError):
            walk_forward(df, train_size=100, test_size=50, fee_pct=0.0,
                         slippage_bps=0, warm_up=100,
                         min_warm_up=LAB_MIN_WARM_UP)

    def test_walk_forward_at_min_runs(self):
        df = _with_signals(_ohlc(500))
        res = walk_forward(df, train_size=100, test_size=50, fee_pct=0.0,
                           slippage_bps=0, warm_up=200,
                           min_warm_up=LAB_MIN_WARM_UP)
        self.assertEqual(res["warm_up"], 200)
        self.assertGreater(res["summary"]["n_windows"], 0)


if __name__ == "__main__":
    unittest.main()
