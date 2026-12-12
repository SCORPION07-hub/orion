"""Fase 6 frente 1: config e fontes do sistema.

Transporte HTTP aqui é MOCK rotulado (sem rede): simula respostas da
Coinbase p/ testar assentamento, cache-bust, retry e erro tipado.
"""
import csv
import json
import tempfile
import unittest
from dataclasses import FrozenInstanceError
from pathlib import Path

from sistema.config import SystemConfig
from sistema.fontes import (CoinbaseM1Source, FixtureSource, SourceError,
                            SyntheticSource, normalize_symbol)

AGORA = 1700001000  # epoch fixo p/ determinismo


class RespostaMock:
    """MOCK de resposta HTTP (não é rede real)."""

    def __init__(self, status_code=200, dados=None, headers=None):
        self.status_code = status_code
        self._dados = dados
        self.headers = headers or {}

    def json(self):
        return self._dados


def linhas_coinbase(n=400, fim_ts=AGORA - 60):
    """MOCK: linhas [ts, low, high, open, close, volume] da Coinbase."""
    return [[fim_ts - i * 60, 99.0, 101.0, 100.0, 100.5, 10.0]
            for i in range(n)]


class TestConfig(unittest.TestCase):
    def test_padroes_do_contrato(self):
        cfg = SystemConfig()
        self.assertEqual(cfg.symbol, "ETH-USD")
        self.assertEqual(cfg.payout, 0.80)
        self.assertEqual(cfg.expiry_minutes, 15)
        self.assertEqual(cfg.grade_minutes, 5)
        self.assertEqual(cfg.settle_seconds, 180)
        self.assertTrue(cfg.data_dir.is_absolute())
        self.assertEqual(cfg.data_dir.parts[-2:], ("storage", "sistema"))
        self.assertEqual(cfg.trailing_candles, 300)
        self.assertEqual(cfg.clock_limit_seconds, 1.0)
        self.assertEqual(cfg.stale_limit_seconds, 180)

    def test_frozen_e_validacao(self):
        cfg = SystemConfig()
        with self.assertRaises(FrozenInstanceError):
            cfg.payout = 0.9
        for kwargs in ({"payout": 0}, {"payout": 3}, {"expiry_minutes": 0},
                       {"grade_minutes": 0}, {"settle_seconds": -1},
                       {"trailing_candles": 10}, {"symbol": "  "},
                       {"clock_limit_seconds": 0},
                       {"custo_por_operacao": 1.0}):
            with self.assertRaises(ValueError, msg=str(kwargs)):
                SystemConfig(**kwargs)

    def test_from_env_sem_segredos(self):
        cfg = SystemConfig.from_env({
            "ORION_SYMBOL": "btc", "ORION_PAYOUT": "0.75",
            "ORION_DATA_DIR": "/tmp/x", "ORION_API_KEY": "nao-deve-entrar"})
        self.assertEqual(cfg.symbol, "BTC")
        self.assertEqual(cfg.payout, 0.75)
        self.assertEqual(cfg.data_dir, Path("/tmp/x"))
        self.assertNotIn("nao-deve-entrar", json.dumps(cfg.to_dict()))
        with self.assertRaises(ValueError):
            SystemConfig.from_env({"ORION_PAYOUT": "oitenta"})


class TestNormalizeSymbol(unittest.TestCase):
    def test_eth_vira_eth_usd_e_petr4_intacto(self):
        self.assertEqual(normalize_symbol("ETH"), "ETH-USD")
        self.assertEqual(normalize_symbol("eth-usd"), "ETH-USD")
        self.assertEqual(normalize_symbol("eth/usd"), "ETH-USD")
        self.assertEqual(normalize_symbol("PETR4"), "PETR4")
        with self.assertRaises(SourceError):
            normalize_symbol("")


class TestCoinbaseMock(unittest.TestCase):
    def fonte(self, transport, **kwargs):
        kwargs.setdefault("now_fn", lambda: AGORA)
        kwargs.setdefault("sleep_fn", lambda s: None)
        return CoinbaseM1Source(transport=transport, **kwargs)

    def test_so_candles_fechados_e_assentados_com_cache_bust(self):
        chamadas = []

        def transport_mock(url, params, timeout):
            chamadas.append((url, dict(params)))
            return RespostaMock(200, linhas_coinbase())

        candles = self.fonte(transport_mock).fetch_candles("ETH", 300)
        self.assertEqual(len(candles), 300)
        # Último candle: fechamento pelo menos settle (180s) atrás.
        self.assertLessEqual(candles[-1].ts + 60 + 180, AGORA)
        self.assertTrue(all(c.source == "coinbase" for c in candles))
        self.assertTrue(all(c.symbol == "ETH-USD" for c in candles))
        self.assertEqual([c.ts for c in candles],
                         sorted(c.ts for c in candles))
        url, params = chamadas[0]
        self.assertIn("/products/ETH-USD/candles", url)
        self.assertIn("_cb", params)  # cache-bust anti-CDN
        self.assertEqual(params["granularity"], 60)

    def test_paginacao_alem_de_300_assentados(self):
        # MOCK que honra start/end como a API real (máx. 300/janela).
        from datetime import datetime, timezone
        chamadas = []

        def transport_mock(url, params, timeout):
            chamadas.append(params)
            inicio = int(datetime.strptime(
                params["start"], "%Y-%m-%dT%H:%M:%SZ").replace(
                tzinfo=timezone.utc).timestamp())
            fim = int(datetime.strptime(
                params["end"], "%Y-%m-%dT%H:%M:%SZ").replace(
                tzinfo=timezone.utc).timestamp())
            ts = fim - (fim % 60)
            linhas = []
            while ts > inicio and len(linhas) < 300:
                linhas.append([ts, 99.0, 101.0, 100.0, 100.5, 10.0])
                ts -= 60
            return RespostaMock(200, linhas)

        candles = self.fonte(transport_mock).fetch_candles("ETH-USD", 350)
        self.assertEqual(len(candles), 350)
        self.assertGreaterEqual(len(chamadas), 2)
        self.assertEqual([c.ts for c in candles],
                         sorted(c.ts for c in candles))
        self.assertEqual(len({c.ts for c in candles}), 350)

    def test_retry_429_e_5xx_depois_sucesso(self):
        respostas = [RespostaMock(429, headers={"Retry-After": "0"}),
                     RespostaMock(503),
                     RespostaMock(200, linhas_coinbase())]
        fonte = self.fonte(lambda u, p, t: respostas.pop(0))
        self.assertEqual(len(fonte.fetch_candles("ETH-USD", 10)), 10)
        self.assertTrue(fonte.health()["ok"])

    def test_falha_definitiva_erro_tipado_e_health(self):
        fonte = self.fonte(lambda u, p, t: RespostaMock(500),
                           max_retries=1)
        with self.assertRaises(SourceError):
            fonte.fetch_candles("ETH-USD", 10)
        self.assertFalse(fonte.health()["ok"])
        self.assertIn("500", fonte.health()["ultimo_erro"])

    def test_timeout_retry_e_404_sem_retry(self):
        tentativas = []

        def timeout_mock(url, params, timeout):
            tentativas.append(1)
            raise TimeoutError("mock timeout")

        fonte = self.fonte(timeout_mock, max_retries=2)
        with self.assertRaises(SourceError):
            fonte.fetch_candles("ETH-USD", 10)
        self.assertEqual(len(tentativas), 3)

        fonte404 = self.fonte(lambda u, p, t: RespostaMock(404))
        with self.assertRaises(SourceError):
            fonte404.fetch_candles("XXX-USD", 10)

    def test_resposta_malformada_erro_tipado(self):
        fonte = self.fonte(lambda u, p, t: RespostaMock(200, {"erro": 1}))
        with self.assertRaises(SourceError):
            fonte.fetch_candles("ETH-USD", 10)
        fonte2 = self.fonte(
            lambda u, p, t: RespostaMock(200, [["x", 1, 2, 3, 4, 5]]))
        with self.assertRaises(SourceError):
            fonte2.fetch_candles("ETH-USD", 10)


class TestFixtureESintetica(unittest.TestCase):
    def test_fixture_csv_rotulada_e_simbolo_recusado(self):
        with tempfile.TemporaryDirectory() as tmp:
            caminho = Path(tmp) / "candles.csv"
            with caminho.open("w", newline="") as fh:
                w = csv.writer(fh)
                w.writerow(["ts", "open", "high", "low", "close",
                            "volume", "symbol", "source"])
                for i in range(100):
                    w.writerow([1700000100 + i * 60, 100, 101, 99, 100.5,
                                10, "ETH", "coinbase"])
            fonte = FixtureSource(caminho)
            candles = fonte.fetch_candles("ETH-USD", 50)
            self.assertEqual(len(candles), 50)
            # Rótulo honesto: fixture, nunca "coinbase" do arquivo.
            self.assertTrue(all(c.source == "fixture:candles.csv"
                                for c in candles))
            with self.assertRaises(SourceError):
                fonte.fetch_candles("BTC-USD", 10)
            self.assertFalse(fonte.health()["ok"])  # erro registrado
            fonte.fetch_candles("ETH-USD", 10)
            self.assertTrue(fonte.health()["ok"])

    def test_fixture_json_e_ausente(self):
        with tempfile.TemporaryDirectory() as tmp:
            caminho = Path(tmp) / "c.json"
            caminho.write_text(json.dumps({"candles": [
                {"timestamp": "2023-11-14T22:15:00Z", "open": 1,
                 "high": 2, "low": 0.5, "close": 1.5, "volume": 3}]}))
            candles = FixtureSource(caminho).fetch_candles("ETH-USD", 10)
            self.assertEqual(candles[0].ts, 1700000100)
            with self.assertRaises(SourceError):
                FixtureSource(Path(tmp) / "nada.csv").fetch_candles(
                    "ETH-USD", 10)

    def test_sintetica_deterministica_e_rotulada(self):
        a = SyntheticSource(seed=3, n=500).fetch_candles("ETH", 500)
        b = SyntheticSource(seed=3, n=500).fetch_candles("ETH-USD", 500)
        c = SyntheticSource(seed=4, n=500).fetch_candles("ETH-USD", 500)
        self.assertEqual([(x.ts, x.close) for x in a],
                         [(x.ts, x.close) for x in b])
        self.assertNotEqual([x.close for x in a], [x.close for x in c])
        self.assertTrue(all(x.source == "sintetico:seed=3" for x in a))
        self.assertTrue(all(x.low <= min(x.open, x.close)
                            <= max(x.open, x.close) <= x.high for x in a))
        with self.assertRaises(SourceError):
            SyntheticSource(seed=3).fetch_candles("BTC-USD", 10)


if __name__ == "__main__":
    unittest.main()
