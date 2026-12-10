"""Testes de validação (Etapa 3)."""
import sys
import unittest
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from indicators.validation import require_valid, validate


def _df(n=40, source="yahoo", symbol="PETR4.SA", zero_vol_rows=0):
    ts = pd.date_range("2026-11-01", periods=n, freq="1h", tz="UTC")
    vol = [100.0] * n
    for i in range(zero_vol_rows):
        vol[i] = 0.0
    return pd.DataFrame({
        "timestamp": ts, "symbol": [symbol] * n,
        "open": [10.0] * n, "high": [11.0] * n, "low": [9.0] * n,
        "close": [10.0 + i * 0.1 for i in range(n)],
        "volume": vol, "source": [source] * n,
    })


class TestValidation(unittest.TestCase):
    def test_valid_df(self):
        r = validate(_df())
        self.assertTrue(r["valid"])
        self.assertEqual(r["errors"], [])

    def test_insufficient_rows(self):
        r = validate(_df(n=10))
        self.assertFalse(r["valid"])
        self.assertTrue(any("insuficientes" in e for e in r["errors"]))

    def test_missing_column(self):
        df = _df().drop(columns=["close"])
        r = validate(df)
        self.assertFalse(r["valid"])

    def test_mixed_sources_rejected(self):
        df = _df()
        df.loc[0, "source"] = "coinbase"
        r = validate(df)
        self.assertFalse(r["valid"])
        self.assertTrue(any("Fontes misturadas" in e for e in r["errors"]))

    def test_mixed_symbols_rejected(self):
        df = _df()
        df.loc[0, "symbol"] = "VALE3.SA"
        r = validate(df)
        self.assertFalse(r["valid"])

    def test_duplicate_timestamp_rejected(self):
        df = _df()
        df.loc[1, "timestamp"] = df.loc[0, "timestamp"]
        r = validate(df)
        self.assertFalse(r["valid"])

    def test_nan_close_rejected(self):
        df = _df()
        df.loc[0, "close"] = None
        r = validate(df)
        self.assertFalse(r["valid"])

    def test_zero_volume_is_warning_not_error(self):
        r = validate(_df(zero_vol_rows=2))
        self.assertTrue(r["valid"])
        self.assertTrue(any("volume_zero" in w for w in r["warnings"]))

    def test_require_valid_raises(self):
        with self.assertRaises(ValueError):
            require_valid(_df(n=5))


if __name__ == "__main__":
    unittest.main()
