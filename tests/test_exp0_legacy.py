"""Teste do modo legacy — EXP-0.

Re-executa a reavaliação no histórico de 2 anos e compara com o
snapshot registrado. Não altera arquivos originais.
"""
import sys
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))
sys.path.insert(0, str(PROJECT_ROOT / "scripts"))

import legacy_check


class TestLegacy(unittest.TestCase):
    def test_reproduces_snapshot_within_tolerance(self):
        """G0 legacy: resultados antigos reproduzidos na tolerância."""
        results = legacy_check.compare_all()
        self.assertEqual(len(results), 14)
        failed = [r for r in results if not r["passed"]]
        self.assertEqual(failed, [])


if __name__ == "__main__":
    unittest.main()
