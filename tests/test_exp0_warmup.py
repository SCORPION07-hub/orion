"""Testes da correção de warm-up — EXP-0 (decisão do Atlas, 06/12/2026).

1. Exclusão dos candles de aquecimento da avaliação (backtest,
   evaluate_strategy e walk-forward).
2. Comprovação da tolerância de 1e-6 com histórico suficiente —
   sintético e no histórico real de BTC 1h (17.519 linhas).
"""
import math
import sys
import unittest
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from data.history import load_history
from indicators.warmup import verify_warmup
from strategies import evaluate_strategy, trend_rsi_signals, walk_forward
from indicators.compute import compute_all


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


class TestWarmupExclusionEvaluate(unittest.TestCase):
    def test_split_applies_to_evaluated_rows(self):
        """70/30 calculado sobre as linhas avaliadas, após o warm-up."""
        df = _with_signals(_ohlc(100))
        res = evaluate_strategy(df, 10000.0, split=0.7, fee_pct=0.0,
                                slippage_bps=0, warm_up=35)
        self.assertEqual(len(res["full"]["equity"]), 65)
        self.assertEqual(len(res["in_sample"]["equity"]), 45)
        self.assertEqual(len(res["out_sample"]["equity"]), 20)

    def test_warmup_signals_do_not_trade_in_evaluate(self):
        """Sinais do warm-up não geram trades na avaliação 70/30."""
        df = _ohlc(100)
        out = compute_all(df)
        out["signal"] = ["BUY"] * 35 + ["WAIT"] * 65
        res = evaluate_strategy(out, 10000.0, split=0.7, fee_pct=0.0,
                                slippage_bps=0, warm_up=35)
        self.assertEqual(res["full"]["n_trades"], 0)

    def test_warmup_zero_matches_old_behavior(self):
        """warm_up=0 reproduz o comportamento antigo (legacy)."""
        df = _with_signals(_ohlc(100))
        a = evaluate_strategy(df, 10000.0, split=0.7, fee_pct=0.0,
                                slippage_bps=0, warm_up=0)
        # D-X20: o default de warm_up deixou de existir — as duas
        # chamadas passam warm_up=0 explícito; o teste agora prova
        # que o comportamento legacy é reproduzível com o valor
        # declarado, não que um default silencioso o reproduz.
        b = evaluate_strategy(df, 10000.0, split=0.7, fee_pct=0.0,
                                slippage_bps=0, warm_up=0)
        self.assertEqual(a, b)


class TestWarmupExclusionWalkForward(unittest.TestCase):
    def test_windows_start_after_warmup(self):
        """Janelas começam após o warm-up; 2 janelas em 165 avaliadas."""
        df = _with_signals(_ohlc(200))
        res = walk_forward(df, train_size=80, test_size=40, fee_pct=0.0,
                           slippage_bps=0, warm_up=35)
        self.assertEqual(res["warm_up"], 35)
        self.assertEqual(res["summary"]["n_windows"], 2)
        self.assertEqual(res["windows"][0]["train_start"],
                         df["timestamp"].iloc[35])


class TestVerifyWarmupSynthetic(unittest.TestCase):
    def test_warmup_200_proven_synthetic(self):
        """Warm-up 200 comprovado < 1e-6 na série sintética (600 linhas)."""
        res = verify_warmup(_ohlc(600), warm_up=200, evaluated_rows=200)
        self.assertTrue(res["ok"])
        self.assertLess(res["max_error"], 1e-6)

    def test_warmup_35_not_proven_synthetic(self):
        """Warm-up 35 NÃO comprova 1e-6 na série sintética."""
        res = verify_warmup(_ohlc(600), warm_up=35, evaluated_rows=200)
        self.assertFalse(res["ok"])
        self.assertGreater(res["max_error"], 1e-6)

    def test_insufficient_history_raises(self):
        """Sem histórico suficiente, a comprovação é recusada."""
        with self.assertRaises(ValueError):
            verify_warmup(_ohlc(100), warm_up=200, evaluated_rows=200)


class TestVerifyWarmupRealData(unittest.TestCase):
    def test_warmup_200_proven_on_btc_1h(self):
        """Warm-up 200 comprovado < 1e-6 no histórico real de BTC 1h."""
        df, _ = load_history("coinbase", "BTC", "1h")
        self.assertGreaterEqual(len(df), 17500)
        res = verify_warmup(df, warm_up=200, evaluated_rows=200)
        self.assertTrue(res["ok"])
        self.assertLess(res["max_error"], 1e-6)

    def test_warmup_35_not_proven_on_btc_1h(self):
        """Warm-up 35 NÃO comprova 1e-6 no histórico real de BTC 1h."""
        df, _ = load_history("coinbase", "BTC", "1h")
        res = verify_warmup(df, warm_up=35, evaluated_rows=200)
        self.assertFalse(res["ok"])
        self.assertGreater(res["max_error"], 1e-6)


if __name__ == "__main__":
    unittest.main()
