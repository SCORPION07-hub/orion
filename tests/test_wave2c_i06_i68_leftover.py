"""Leftover da higiene Wave 2c — I-06 (DUP nos 2 scripts proibidos) e I-68.

Red-green: escrito ANTES da unificação (RED: os scripts ainda têm as
cópias locais; o desenho técnico ainda cita ``append_integrity_report``).

Prova, sem holdout e sem banco real (só fixtures sintéticas):
- ``verdict``/``_fmt``/``_jsonable`` dos 2 scripts SÃO os canônicos de
  ``reports/format.py`` (identidade, não só equivalência);
- ``_simulated_trade_return`` dos 2 scripts delega ao canônico de
  ``learning/adapters.py`` (``.func is canon`` + mesmas saídas; o
  canônico não tem defaults, por isso os defaults do script — FEE /
  SLIP_BPS — são ligados via ``functools.partial``);
- ``docs/FASE1_DESENHO_TECNICO.md`` não cita mais o símbolo removido
  ``append_integrity_report`` e cita o caminho atual.
"""
import importlib.util
import sys
import unittest
from datetime import datetime, timezone
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

_FMT_CASES = [None, float("inf"), float("-inf"), 0.0, 1.23456789, -2.5, 3]
_VERDICT_CASES = [
    {"test_total_trades": 0, "test_pooled_profit_factor": None,
     "test_mean_return": 0.0, "test_profitable_windows": 0, "n_windows": 6},
    {"test_total_trades": 5, "test_pooled_profit_factor": 9.9,
     "test_mean_return": 0.05, "test_profitable_windows": 6, "n_windows": 6},
    {"test_total_trades": 40, "test_pooled_profit_factor": 1.8,
     "test_mean_return": 0.01, "test_profitable_windows": 5, "n_windows": 6},
    {"test_total_trades": 40, "test_pooled_profit_factor": 0.7,
     "test_mean_return": -0.01, "test_profitable_windows": 1,
     "n_windows": 6},
    {"test_total_trades": 40, "test_pooled_profit_factor": None,
     "test_mean_return": 0.0, "test_profitable_windows": 3, "n_windows": 6},
]
_JSONABLE_CASES = [
    float("inf"), float("-inf"), float("nan"), 1.5, "x", None,
    {"a": float("inf"), "b": [1, float("nan")]},
    (1, float("-inf")),
    datetime(2026, 12, 10, 12, 0, tzinfo=timezone.utc),
]


_CANON_SIM = None  # canônico de learning.adapters (função; não
# guardar função como atributo de classe de TestCase — viraria método)


def _load_script(name):
    """Carrega um script (fora de pacote) como módulo, sem executar main."""
    spec = importlib.util.spec_from_file_location(
        name, PROJECT_ROOT / "scripts" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class TestI06ScriptsImportamCanonicos(unittest.TestCase):
    """I-06: os 2 scripts proibidos importam os canônicos (sem cópia)."""

    @classmethod
    def setUpClass(cls):
        global _CANON_SIM
        cls.lab = _load_script("reevaluate_lab")
        cls.exp2 = _load_script("run_exp2")
        from reports import format as shared
        cls.shared = shared
        from learning.adapters import (
            _simulated_trade_return as canon)
        _CANON_SIM = canon

    def test_verdict_fmt_jsonable_sao_os_canonicos(self):
        for mod in (self.lab, self.exp2):
            self.assertIs(mod.verdict,
                          self.shared.verdict_walkforward)
            self.assertIs(mod._fmt, self.shared.fmt_number)
            self.assertIs(mod._jsonable, self.shared.jsonable)

    def test_verdict_fmt_jsonable_equivalencia(self):
        for summary in _VERDICT_CASES:
            esperado = self.shared.verdict_walkforward(summary)
            self.assertEqual(self.lab.verdict(summary), esperado)
            self.assertEqual(self.exp2.verdict(summary), esperado)
        for x in _FMT_CASES:
            for digits in (4, 2):
                esperado = self.shared.fmt_number(x, digits)
                self.assertEqual(self.lab._fmt(x, digits), esperado)
                self.assertEqual(self.exp2._fmt(x, digits), esperado)
        for obj in _JSONABLE_CASES:
            esperado = self.shared.jsonable(obj)
            self.assertEqual(self.lab._jsonable(obj), esperado)
            self.assertEqual(self.exp2._jsonable(obj), esperado)

    def test_simulated_trade_return_delega_ao_canonico(self):
        # Unificação de verdade: a fórmula vive só no canônico; o
        # atributo do script é um partial dele (defaults FEE/SLIP_BPS).
        for mod in (self.lab, self.exp2):
            self.assertIs(mod._simulated_trade_return.func, _CANON_SIM)

    def test_simulated_trade_return_mesmas_saidas(self):
        closes = [100.0, 101.0, 99.5, 105.0, 103.0]
        for entry, exit_ in ((0, 1), (0, 3), (2, 3), (1, 4)):
            esperado = _CANON_SIM(closes, entry, exit_, 0.001, 5)
            self.assertAlmostEqual(
                self.lab._simulated_trade_return(closes, entry, exit_),
                esperado)
            self.assertAlmostEqual(
                self.exp2._simulated_trade_return(closes, entry, exit_),
                esperado)
            # Overrides explícitos também delegam (sem default preso).
            esperado2 = _CANON_SIM(closes, entry, exit_, 0.002, 10)
            self.assertAlmostEqual(
                self.lab._simulated_trade_return(
                    closes, entry, exit_, fee=0.002, slip_bps=10),
                esperado2)
            self.assertAlmostEqual(
                self.exp2._simulated_trade_return(
                    closes, entry, exit_, fee=0.002, slip_bps=10),
                esperado2)

    def test_nenhuma_copia_local_nos_scripts(self):
        for name in ("reevaluate_lab", "run_exp2"):
            src = (PROJECT_ROOT / "scripts" / f"{name}.py").read_text(
                encoding="utf-8")
            for defe in ("def verdict(", "def _fmt(", "def _jsonable(",
                         "def _simulated_trade_return("):
                self.assertNotIn(defe, src, f"{name}: {defe}")
            for morto in ("fetch_price", "empty_df", "list_stored",
                          "append_integrity_report"):
                self.assertNotIn(morto, src, f"{name}: {morto}")


class TestI68DesenhoTecnicoAtualizado(unittest.TestCase):
    """I-68: FASE1_DESENHO_TECNICO.md cita o caminho atual, não o removido."""

    @classmethod
    def setUpClass(cls):
        cls.texto = (PROJECT_ROOT / "docs" / "FASE1_DESENHO_TECNICO.md"
                     ).read_text(encoding="utf-8")

    def test_append_integrity_report_nao_citado(self):
        self.assertNotIn("append_integrity_report", self.texto)

    def test_caminho_atual_citado(self):
        self.assertIn("_persist_integrity_report", self.texto)
        self.assertIn("verify_integrity", self.texto)

    def test_sem_outros_simbolos_removidos(self):
        for morto in ("fetch_price", "empty_df", "list_stored"):
            self.assertNotIn(morto, self.texto)


if __name__ == "__main__":
    unittest.main()
