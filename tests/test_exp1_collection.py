"""Testes da coleta de 4 anos (EXP-1, passo 3).

- parse_ohlcv da Brapi (mesma função usada pela coleta via conector).
- Corte da janela de 4 anos (2022-12-06 em diante).
"""
import importlib.util
import sys
import unittest
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from data import brapi
from data.errors import SourceUnavailable

# Wave 2a (H1, 10/12/2026): o coletor foi arquivado em
# scripts/arquivo/ (one-shot já executado; não deve ser executado).
# O teste importa o módulo SÓ para as funções puras (_trim_to_window
# e, via data.brapi, parse_ohlcv) — sem executar carga nem leitura.
SCRIPT = PROJECT_ROOT / "scripts" / "arquivo" / "collect_history_4y.py"
_spec = importlib.util.spec_from_file_location("collect_history_4y", SCRIPT)
collect_4y = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(collect_4y)


def _payload():
    return {"results": [{"symbol": "PETR4", "historicalDataPrice": [
        {"date": 1670292000, "open": 40.0, "high": 41.0, "low": 39.5,
         "close": 40.5, "volume": 1000},
        {"date": 1670378400, "open": 40.5, "high": 42.0, "low": 40.0,
         "close": 41.5, "volume": 1200},
    ]}]}


class TestBrapiParse(unittest.TestCase):
    def test_parse_ohlcv(self):
        df = brapi.parse_ohlcv(_payload(), "PETR4")
        self.assertEqual(list(df.columns),
                         ["timestamp", "symbol", "open", "high", "low",
                          "close", "volume", "source"])
        self.assertEqual(len(df), 2)
        self.assertEqual(df["close"].iloc[-1], 41.5)
        self.assertEqual(df["source"].iloc[0], "brapi")
        self.assertTrue(pd.api.types.is_datetime64_any_dtype(df["timestamp"]))

    def test_parse_error_payload(self):
        with self.assertRaises(SourceUnavailable):
            brapi.parse_ohlcv({"error": True, "message": "Token inválido"},
                              "PETR4")

    def test_parse_empty_history(self):
        with self.assertRaises(SourceUnavailable):
            brapi.parse_ohlcv({"results": [{"historicalDataPrice": []}]},
                              "PETR4")


class TestTrimWindow(unittest.TestCase):
    def test_trim_to_window(self):
        ts = pd.date_range("2022-12-01", periods=10, freq="D", tz="UTC")
        df = pd.DataFrame({
            "timestamp": ts, "symbol": "PETR4",
            "open": [1.0] * 10, "high": [1.0] * 10, "low": [1.0] * 10,
            "close": [1.0] * 10, "volume": [1] * 10, "source": "brapi",
        })
        out = collect_4y._trim_to_window(df)
        self.assertEqual(len(out), 5)  # 2022-12-06 em diante
        self.assertEqual(out["timestamp"].iloc[0],
                         pd.Timestamp("2022-12-06", tz="UTC"))


if __name__ == "__main__":
    unittest.main()
