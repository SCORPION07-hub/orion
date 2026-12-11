"""Testes da Fase 1 — só estrutura e ambiente.

Sem indicadores, estratégias ou backtesting. Usa só a stdlib (unittest),
para não instalar dependência desnecessária.
"""
import sys
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))


class TestStructure(unittest.TestCase):
    def test_python_version(self):
        self.assertGreaterEqual(sys.version_info, (3, 10))

    def test_directories_exist(self):
        for name in ["config", "core", "data", "indicators",
                     "strategies", "risk", "dashboard", "reports", "tests"]:
            self.assertTrue((PROJECT_ROOT / name).is_dir(), name)

    def test_modules_importable(self):
        import config.assets
        import config.settings
        import core
        import data
        import indicators
        import strategies
        import risk
        import dashboard
        import reports
        self.assertTrue(True)

    def test_config(self):
        from config import assets, settings
        self.assertEqual(settings.TIMEZONE, "America/Rio_Branco")
        # M-04: a janela 11h–17h do Analisador BTC v1 foi removida —
        # nenhum código do ORION a usa; só o fuso permanece aqui.
        self.assertIn("BTC", assets.CRYPTO)
        self.assertIn("PETR4.SA", assets.STOCKS_B3)
        self.assertIn("HGLG11.SA", assets.FIIS)
        self.assertEqual(len(assets.ALL_ASSETS), len(set(assets.ALL_ASSETS)))

    def test_no_real_env_file(self):
        # .env real não pode existir no repo; só o exemplo.
        self.assertFalse((PROJECT_ROOT / ".env").exists())
        self.assertTrue((PROJECT_ROOT / ".env.example").exists())

    def test_gitignore_protects_secrets(self):
        text = (PROJECT_ROOT / ".gitignore").read_text()
        self.assertIn(".env", text)
        self.assertIn(".venv/", text)

    def test_requirements_minimal_and_no_banned_deps(self):
        text = (PROJECT_ROOT / "requirements.txt").read_text().lower()
        active = [l.strip() for l in text.splitlines()
                  if l.strip() and not l.strip().startswith("#")]
        joined = "\n".join(active)
        # Dependências proibidas (execução/corretora e fontes não
        # aprovadas) — a intenção do teste é barrar essas, não o
        # painel somente-leitura aprovado.
        self.assertNotIn("binance", joined)
        self.assertNotIn("ccxt", joined)
        self.assertNotIn("yfinance", joined)
        # D-X1 (10/12/2026): streamlit e plotly são dependências do
        # painel (Central de Controle Visual, aprovada por Kauã,
        # commit 4af852c) — admitidas, não proibidas.
        self.assertIn("streamlit", joined)
        self.assertIn("plotly", joined)


if __name__ == "__main__":
    unittest.main()
