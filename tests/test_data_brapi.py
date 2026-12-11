"""Testes do fallback Brapi (Etapa 2) — com mock, sem rede."""
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from data import brapi
from data.errors import SourceUnavailable


class FakeResp:
    def __init__(self, status_code=200, payload=None):
        self.status_code = status_code
        self._payload = payload

    def json(self):
        return self._payload


class TestBrapi(unittest.TestCase):
    @patch("data.brapi.http.get")
    def test_fetch_parses_history(self, mock_get):
        mock_get.return_value = FakeResp(200, {
            "results": [{"historicalDataPrice": [
                {"date": 1700000000, "open": 10.0, "high": 11.0,
                 "low": 9.5, "close": 10.5, "volume": 100},
                {"date": 1700086400, "open": 10.5, "high": 11.0,
                 "low": 10.0, "close": 10.8, "volume": 120},
            ]}],
        })
        df = brapi.fetch_ohlcv("PETR4.SA")
        self.assertEqual(len(df), 2)
        self.assertEqual(df["close"].iloc[-1], 10.8)
        self.assertEqual(df["source"].iloc[0], "brapi")

    @patch("data.brapi.http.get")
    def test_error_payload_raises(self, mock_get):
        mock_get.return_value = FakeResp(200, {
            "error": True, "message": "Token não fornecido",
        })
        with self.assertRaises(SourceUnavailable):
            brapi.fetch_ohlcv("HGLG11.SA")

    def test_parse_ohlcv_direto(self):
        df = brapi.parse_ohlcv({"results": [{"historicalDataPrice": [
            {"date": 1700000000, "open": 10.0, "high": 11.0,
             "low": 9.5, "close": 10.5, "volume": 100},
        ]}]}, "PETR4")
        self.assertEqual(len(df), 1)
        self.assertEqual(df["close"].iloc[0], 10.5)
        self.assertEqual(df["source"].iloc[0], "brapi")

    def test_parse_ohlcv_sem_historico(self):
        with self.assertRaises(SourceUnavailable):
            brapi.parse_ohlcv({"results": [{"historicalDataPrice": []}]},
                              "PETR4")
        with self.assertRaises(SourceUnavailable):
            brapi.parse_ohlcv({"results": []}, "PETR4")
        with self.assertRaises(SourceUnavailable):
            brapi.parse_ohlcv({"error": True, "message": "x"}, "PETR4")

    @patch("data.brapi.http.get")
    def test_404_e_erro_http(self, mock_get):
        from data.errors import InvalidSymbol
        mock_get.return_value = FakeResp(404, {})
        with self.assertRaises(InvalidSymbol):
            brapi.fetch_ohlcv("XXXX11")
        mock_get.return_value = FakeResp(500, {})
        with self.assertRaises(SourceUnavailable):
            brapi.fetch_ohlcv("PETR4")

    @patch("data.brapi.http.get")
    def test_simbolo_normalizado_na_url(self, mock_get):
        mock_get.return_value = FakeResp(200, {
            "results": [{"historicalDataPrice": [
                {"date": 1700000000, "open": 10.0, "high": 11.0,
                 "low": 9.5, "close": 10.5, "volume": 100},
            ]}],
        })
        brapi.fetch_ohlcv("petr4.sa")
        url = mock_get.call_args.args[0]
        self.assertTrue(url.endswith("/PETR4"), url)

    @patch("data.brapi.http.get")
    def test_token_vai_para_header_quando_presente(self, mock_get):
        """M-15 (D-X15): o token vai no header Authorization, nunca
        nos params."""
        import os
        from unittest.mock import patch as mock_patch
        mock_get.return_value = FakeResp(200, {
            "results": [{"historicalDataPrice": [
                {"date": 1700000000, "open": 10.0, "high": 11.0,
                 "low": 9.5, "close": 10.5, "volume": 100},
            ]}],
        })
        with mock_patch.dict(os.environ, {"BRAPI_TOKEN": "tok-teste"}):
            brapi.fetch_ohlcv("PETR4")
        kwargs = mock_get.call_args.kwargs
        self.assertEqual(kwargs["headers"],
                         {"Authorization": "Bearer tok-teste"})
        self.assertNotIn("token", kwargs["params"])
        with mock_patch.dict(os.environ, {}, clear=False):
            os.environ.pop("BRAPI_TOKEN", None)
            brapi.fetch_ohlcv("PETR4")
        kwargs = mock_get.call_args.kwargs
        self.assertNotIn("token", kwargs["params"])
        self.assertIsNone(kwargs["headers"])


if __name__ == "__main__":
    unittest.main()
