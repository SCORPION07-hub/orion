"""Testes da variante TrendRSI-Breakout V2 (EXP-2).

A variante é o TrendRSI v1 com UM filtro adicional na entrada:
close > max(high dos 20 períodos anteriores). Parâmetros fixos
e pré-registrados (Donchian 20). Nenhum teste aqui ajusta
parâmetros.
"""
import sys
import unittest
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from indicators.compute import compute_all
from strategies.trend_rsi import generate_signals as v1_signals
from strategies.trend_rsi_breakout import (
    DONCHIAN_PERIOD,
    generate_signals as v2_signals,
)


def _df(n=60, close=100.0, high=100.0, volume=1000.0):
    """DataFrame com indicadores constantes favoráveis ao BUY v1."""
    idx = pd.RangeIndex(n)
    return pd.DataFrame({
        "timestamp": pd.date_range("2024-01-01", periods=n, freq="h",
                                   tz="UTC"),
        "symbol": "BTC", "source": "coinbase",
        "open": [close] * n, "high": [high] * n, "low": [close] * n,
        "close": [close] * n, "volume": [volume] * n,
        "ema9": [101.0] * n, "ema21": [100.0] * n,
        "rsi14": [50.0] * n, "volume_ratio": [1.0] * n,
    }, index=idx)


class TestBreakoutRule(unittest.TestCase):
    def test_donchian_period_is_20(self):
        self.assertEqual(DONCHIAN_PERIOD, 20)

    def test_no_breakout_blocks_buy(self):
        # Preço constante: close nunca rompe a máxima anterior.
        df = _df()
        out = v2_signals(df)
        self.assertTrue((out == "WAIT").all())
        # O v1 compraria nas mesmas condições.
        self.assertTrue((v1_signals(df) == "BUY").all())

    def test_breakout_allows_buy(self):
        df = _df()
        # Última linha rompe a máxima das 20 anteriores.
        df.loc[59, "close"] = 110.0
        out = v2_signals(df)
        self.assertEqual(out.iloc[59], "BUY")
        self.assertTrue((out.iloc[:59] == "WAIT").all())

    def test_breakout_uses_previous_rows_only(self):
        # A linha atual com high alto não cria breakout nela mesma:
        # o máximo exclui a linha atual.
        df = _df()
        df.loc[59, "high"] = 200.0
        df.loc[59, "close"] = 100.0
        out = v2_signals(df)
        self.assertEqual(out.iloc[59], "WAIT")

    def test_sell_unchanged(self):
        df = _df()
        df["ema9"] = 99.0  # EMA9 < EMA21 -> SELL no v1 e no V2.
        out = v2_signals(df)
        self.assertTrue((out.iloc[20:] == "SELL").all())

    def test_first_20_rows_wait(self):
        df = _df(n=30)
        df.loc[29, "close"] = 200.0
        out = v2_signals(df)
        # Sem 20 períodos anteriores completos, não há breakout.
        self.assertTrue((out.iloc[:20] == "WAIT").all())
        self.assertEqual(out.iloc[29], "BUY")

    def test_nan_is_wait(self):
        df = _df()
        df.loc[59, "close"] = 110.0
        df.loc[59, "rsi14"] = float("nan")
        out = v2_signals(df)
        self.assertEqual(out.iloc[59], "WAIT")


class TestBreakoutOnRealData(unittest.TestCase):
    def test_v2_buy_subset_of_v1_buy(self):
        from data.history import load_history
        from strategies import prepare_segment, split_development
        df, _ = load_history("coinbase", "BTC", "1h", period="4y")
        dev_start, dev_end = split_development(
            df, warm_up=250, dev_months=24, holdout_months=12)
        seg = prepare_segment(df, dev_start, dev_end, 250)
        seg = compute_all(seg)
        v1 = v1_signals(seg)
        v2 = v2_signals(seg)
        # Todo BUY do V2 também é BUY do v1 (o filtro só remove).
        self.assertTrue(
            ((v2 == "BUY") <= (v1 == "BUY")).all())
        self.assertLess(int((v2 == "BUY").sum()),
                        int((v1 == "BUY").sum()))
        # O SELL é idêntico ao v1.
        self.assertTrue(((v2 == "SELL") == (v1 == "SELL")).all())


if __name__ == "__main__":
    unittest.main()
