"""Testes de config/ (I-48) — o módulo não tinha nenhum teste.

Cobre: caminhos derivados da raiz do projeto, fusos padrão e
leitura de overrides por variável de ambiente; e a lista de ativos
inicial (config/assets.py). M-04: a janela 11h–17h do Analisador
BTC v1 (projeto separado) foi removida do ORION — nenhum teste
afirma mais essas constantes.
"""
import importlib
import os
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from config import assets, settings


class TestSettings(unittest.TestCase):
    def test_caminhos_derivados_da_raiz(self):
        self.assertEqual(settings.PROJECT_ROOT, PROJECT_ROOT)
        self.assertEqual(settings.DATA_DIR, PROJECT_ROOT / "storage")
        self.assertEqual(settings.RAW_DIR, PROJECT_ROOT / "storage" / "raw")
        self.assertEqual(settings.CACHE_DIR,
                         PROJECT_ROOT / "storage" / "cache")
        self.assertEqual(settings.HISTORY_DIR,
                         PROJECT_ROOT / "storage" / "history")
        self.assertEqual(settings.HISTORY_4Y_DIR,
                         PROJECT_ROOT / "storage" / "history_4y")

    def test_fusos_padrao(self):
        # M-04: a janela do Analisador BTC v1 saiu do ORION; aqui
        # se prova o comportamento do módulo (fusos), não a janela.
        if "TIMEZONE" not in os.environ:
            self.assertEqual(settings.TIMEZONE, "America/Rio_Branco")
        if "MARKET_TIMEZONE" not in os.environ:
            self.assertEqual(settings.MARKET_TIMEZONE, "America/Sao_Paulo")
        self.assertFalse(hasattr(settings, "WINDOW_START_HOUR"))
        self.assertFalse(hasattr(settings, "WINDOW_END_HOUR"))

    def test_overrides_por_ambiente(self):
        # Red-green do comportamento real: env muda o valor lido.
        with patch.dict(os.environ, {
                "CACHE_TTL_SECONDS": "60",
                "TIMEZONE": "America/Sao_Paulo",
        }):
            importlib.reload(settings)
            self.assertEqual(settings.CACHE_TTL_SECONDS, 60)
            self.assertEqual(settings.TIMEZONE, "America/Sao_Paulo")
        # Fora do patch, o reload restaura os valores do ambiente real.
        importlib.reload(settings)
        self.assertEqual(settings.CACHE_TTL_SECONDS,
                         int(os.getenv("CACHE_TTL_SECONDS", "900")))


class TestAssets(unittest.TestCase):
    def test_listas_iniciais(self):
        self.assertEqual(assets.CRYPTO, ["BTC", "ETH"])
        self.assertEqual(assets.STOCKS_B3, ["PETR4.SA", "VALE3.SA"])
        self.assertEqual(assets.FIIS, ["HGLG11.SA", "MXRF11.SA"])

    def test_all_assets_e_concatenacao_sem_duplicata(self):
        self.assertEqual(assets.ALL_ASSETS,
                         assets.CRYPTO + assets.STOCKS_B3 + assets.FIIS)
        self.assertEqual(len(assets.ALL_ASSETS),
                         len(set(assets.ALL_ASSETS)))
        for simbolo in assets.ALL_ASSETS:
            self.assertIsInstance(simbolo, str)
            self.assertEqual(simbolo, simbolo.upper())


if __name__ == "__main__":
    unittest.main()
