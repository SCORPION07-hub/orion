"""Testes do walk-forward (Etapa 3)."""
import sys
import unittest
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from strategies.base import Signal
from strategies.walkforward import walk_forward


def _df(n, signals=None, start=100.0):
    if signals is None:
        signals = [Signal.WAIT] * n
    return pd.DataFrame({
        "timestamp": pd.date_range("2026-11-01", periods=n, freq="1h", tz="UTC"),
        "close": [start + i for i in range(n)],
        "signal": signals,
    })


class TestWalkForwardWindows(unittest.TestCase):
    def test_window_count_and_bounds(self):
        df = _df(100)
        wf = walk_forward(df, train_size=40, test_size=20, step=20)
        self.assertEqual(wf["summary"]["n_windows"], 3)
        self.assertEqual(len(wf["windows"]), 3)
        first = wf["windows"][0]
        self.assertEqual(first["train_start"], df["timestamp"].iloc[0])
        self.assertEqual(first["test_start"], df["timestamp"].iloc[40])
        self.assertEqual(first["test_end"], df["timestamp"].iloc[59])
        last = wf["windows"][2]
        self.assertEqual(last["test_end"], df["timestamp"].iloc[99])

    def test_step_defaults_to_test_size(self):
        df = _df(100)
        a = walk_forward(df, train_size=40, test_size=20)
        b = walk_forward(df, train_size=40, test_size=20, step=20)
        self.assertEqual(a, b)

    def test_smaller_step_more_windows(self):
        df = _df(100)
        wf = walk_forward(df, train_size=40, test_size=20, step=10)
        self.assertEqual(wf["summary"]["n_windows"], 5)

    def test_insufficient_data_raises(self):
        df = _df(50)
        with self.assertRaises(ValueError):
            walk_forward(df, train_size=40, test_size=20)

    def test_invalid_params_raise(self):
        df = _df(100)
        for kwargs in ({"train_size": 9, "test_size": 20},
                       {"train_size": 40, "test_size": 4},
                       {"train_size": 40, "test_size": 20, "step": 0}):
            with self.assertRaises(ValueError):
                walk_forward(df, **kwargs)


class TestWalkForwardNoLeakage(unittest.TestCase):
    def test_signal_at_last_train_row_not_in_test(self):
        # BUY só na última linha do treino da janela 0 (índice 39).
        # Se houvesse vazamento, o teste compraria a 140 e lucraria.
        signals = [Signal.WAIT] * 60
        signals[39] = Signal.BUY
        df = _df(60, signals)
        wf = walk_forward(df, train_size=40, test_size=10, step=10)
        first_test = wf["windows"][0]["test"]
        self.assertEqual(first_test["n_trades"], 0)
        self.assertEqual(first_test["total_return"], 0.0)

    def test_signal_in_test_window_is_used(self):
        # BUY na primeira linha do teste (índice 40) executa a 141
        # e liquida a 149: retorno 149/141 - 1.
        signals = [Signal.WAIT] * 60
        signals[40] = Signal.BUY
        df = _df(60, signals)
        wf = walk_forward(df, train_size=40, test_size=10, step=10)
        first_test = wf["windows"][0]["test"]
        self.assertEqual(first_test["n_trades"], 1)
        self.assertAlmostEqual(first_test["total_return"], 149 / 141 - 1, places=4)


class TestWalkForwardResults(unittest.TestCase):
    def test_reproducible(self):
        signals = [Signal.BUY] + [Signal.WAIT] * 98 + [Signal.SELL]
        df = _df(100, signals)
        a = walk_forward(df, train_size=40, test_size=20, step=20)
        b = walk_forward(df, train_size=40, test_size=20, step=20)
        self.assertEqual(a, b)

    def test_summary_keys(self):
        signals = [Signal.BUY] + [Signal.WAIT] * 98 + [Signal.SELL]
        df = _df(100, signals)
        wf = walk_forward(df, train_size=40, test_size=20, step=20)
        s = wf["summary"]
        for key in ("n_windows", "test_total_trades", "test_mean_return",
                    "test_median_return", "test_profitable_windows",
                    "test_mean_sharpe", "test_pooled_win_rate",
                    "test_pooled_win_rate_ci", "test_pooled_profit_factor"):
            self.assertIn(key, s)
        # O trade do exemplo cai na janela 0 (treino), não no teste.
        self.assertEqual(s["test_total_trades"], 0)
        self.assertIsNone(s["test_pooled_win_rate"])

    def test_costs_pass_through(self):
        signals = [Signal.BUY] + [Signal.WAIT] * 58 + [Signal.SELL]
        df = _df(60, signals)
        wf = walk_forward(df, train_size=40, test_size=10, step=10,
                          fee_pct=0.01)
        # O trade está no treino da janela 0; o teste da janela 1
        # (linhas 50-59) não tem trades, mas o treino paga taxa.
        self.assertGreater(wf["windows"][0]["train"]["total_fees"], 0.0)
        self.assertLess(wf["windows"][0]["train"]["total_return"],
                        wf["windows"][0]["train"]["total_return_gross"])

    def test_metrics_per_window(self):
        signals = [Signal.BUY] + [Signal.WAIT] * 98 + [Signal.SELL]
        df = _df(100, signals)
        wf = walk_forward(df, train_size=40, test_size=20, step=20)
        for w in wf["windows"]:
            for part in ("train", "test"):
                m = w[part]
                self.assertIn("sharpe_ratio", m)
                self.assertIn("sortino_ratio", m)
                self.assertIn("profit_factor", m)
                self.assertIn("expectancy", m)
                self.assertIn("max_drawdown", m)
                self.assertIn("win_rate_ci", m)
                self.assertIn("outperformance", m)


if __name__ == "__main__":
    unittest.main()
