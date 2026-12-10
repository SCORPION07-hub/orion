"""Testes do dimensionamento de posição (Etapa 5)."""
import sys
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from risk.sizing import (
    position_size,
    position_size_by_pct,
    risk_amount,
    stop_price_for,
    take_price_for,
)


class TestRiskAmountAndPrices(unittest.TestCase):
    def test_risk_amount(self):
        self.assertEqual(risk_amount(10000.0, 0.01), 100.0)
        self.assertEqual(risk_amount(0.0, 0.01), 0.0)
        self.assertEqual(risk_amount(10000.0, 0.0), 0.0)

    def test_stop_and_take_prices(self):
        self.assertAlmostEqual(stop_price_for(100.0, 0.02), 98.0)
        self.assertAlmostEqual(take_price_for(100.0, 0.04), 104.0)
        self.assertEqual(stop_price_for(0.0, 0.02), 0.0)
        self.assertEqual(take_price_for(-5.0, 0.04), 0.0)


class TestPositionSize(unittest.TestCase):
    def test_fixed_fractional_risk(self):
        # Risco 100 (1% de 10000), risco por unidade 2 -> 50 ações.
        self.assertAlmostEqual(
            position_size(10000.0, 100.0, 98.0, 0.01), 50.0)

    def test_capped_by_exposure(self):
        # Sem teto seriam 50 ações (5000). Com exposição máx. 20%,
        # o valor máximo é 2000 -> 20 ações.
        self.assertAlmostEqual(
            position_size(10000.0, 100.0, 98.0, 0.01,
                          max_exposure_pct=0.2), 20.0)

    def test_no_stop_no_trade(self):
        # Stop >= entrada: sem risco definido, tamanho zero.
        self.assertEqual(position_size(10000.0, 100.0, 100.0, 0.01), 0.0)
        self.assertEqual(position_size(10000.0, 100.0, 105.0, 0.01), 0.0)
        self.assertEqual(position_size(10000.0, 100.0, 0.0, 0.01), 0.0)

    def test_invalid_inputs_zero(self):
        self.assertEqual(position_size(0.0, 100.0, 98.0, 0.01), 0.0)
        self.assertEqual(position_size(10000.0, 0.0, 98.0, 0.01), 0.0)
        self.assertEqual(position_size(10000.0, 100.0, 98.0, 0.0), 0.0)
        self.assertEqual(position_size(-100.0, 100.0, 98.0, 0.01), 0.0)

    def test_position_size_by_pct(self):
        self.assertAlmostEqual(
            position_size_by_pct(10000.0, 100.0, 0.01, 0.02), 50.0)
        # Stop de 1%: risco por unidade 1 -> 100 ações.
        self.assertAlmostEqual(
            position_size_by_pct(10000.0, 100.0, 0.01, 0.01), 100.0)


if __name__ == "__main__":
    unittest.main()
