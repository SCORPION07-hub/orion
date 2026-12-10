"""Testes das proteções de risco (Etapa 5)."""
import sys
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from risk.guards import (
    check_daily_loss,
    check_drawdown,
    check_exposure,
    check_open_positions,
    check_stop_take,
    check_stop_take_ohlc,
)


class TestStopTake(unittest.TestCase):
    def test_stop_triggered(self):
        self.assertEqual(check_stop_take(100.0, 98.0, 0.02, 0.04), "STOP")
        self.assertEqual(check_stop_take(100.0, 97.0, 0.02, 0.04), "STOP")

    def test_take_triggered(self):
        self.assertEqual(check_stop_take(100.0, 104.0, 0.02, 0.04), "TAKE")
        self.assertEqual(check_stop_take(100.0, 110.0, 0.02, 0.04), "TAKE")

    def test_hold_between_limits(self):
        self.assertIsNone(check_stop_take(100.0, 98.01, 0.02, 0.04))
        self.assertIsNone(check_stop_take(100.0, 103.99, 0.02, 0.04))
        self.assertIsNone(check_stop_take(100.0, 100.0, 0.02, 0.04))

    def test_ohlc_stop_and_take(self):
        self.assertEqual(
            check_stop_take_ohlc(100.0, 97.0, 103.0, 0.02, 0.04),
            ("STOP", 98.0))
        self.assertEqual(
            check_stop_take_ohlc(100.0, 99.0, 105.0, 0.02, 0.04),
            ("TAKE", 104.0))
        self.assertEqual(
            check_stop_take_ohlc(100.0, 99.0, 103.0, 0.02, 0.04),
            (None, None))

    def test_ohlc_stop_has_priority(self):
        # Mínima e máxima atingem os dois limites: sai no stop.
        self.assertEqual(
            check_stop_take_ohlc(100.0, 97.0, 105.0, 0.02, 0.04),
            ("STOP", 98.0))

    def test_ohlc_gap_below_stop_executes_at_open(self):
        # Correção da EXP-0: abertura abaixo do stop é o primeiro
        # preço disponível — sai na abertura, não no preço do stop.
        self.assertEqual(
            check_stop_take_ohlc(100.0, 90.0, 96.0, 0.02, 0.04,
                                 open_price=95.0),
            ("STOP", 95.0))

    def test_ohlc_gap_above_take_executes_at_open(self):
        # Mesma regra, por simetria: abertura acima do take sai na abertura.
        self.assertEqual(
            check_stop_take_ohlc(100.0, 103.0, 108.0, 0.02, 0.04,
                                 open_price=106.0),
            ("TAKE", 106.0))

    def test_ohlc_no_open_keeps_old_behavior(self):
        # Sem open_price, o comportamento antigo é preservado.
        self.assertEqual(
            check_stop_take_ohlc(100.0, 90.0, 96.0, 0.02, 0.04),
            ("STOP", 98.0))

    def test_nan_raises_explicitly(self):
        # Correção pós-auditoria do Loide: NaN nunca é "sem saída"
        # silencioso — é erro explícito (um stop perdido sem aviso).
        nan = float("nan")
        with self.assertRaises(ValueError):
            check_stop_take_ohlc(100.0, nan, 103.0, 0.02, 0.04)
        with self.assertRaises(ValueError):
            check_stop_take_ohlc(100.0, 97.0, nan, 0.02, 0.04)
        with self.assertRaises(ValueError):
            check_stop_take_ohlc(100.0, 90.0, 96.0, 0.02, 0.04,
                                 open_price=nan)
        with self.assertRaises(ValueError):
            check_stop_take_ohlc(nan, 97.0, 103.0, 0.02, 0.04)
        with self.assertRaises(ValueError):
            check_stop_take(100.0, nan, 0.02, 0.04)
        with self.assertRaises(ValueError):
            check_stop_take(nan, 97.0, 0.02, 0.04)

    def test_none_still_means_no_price(self):
        # None continua sendo "sem preço" (sem checagem), não erro.
        self.assertEqual(
            check_stop_take_ohlc(100.0, None, 105.0, 0.02, 0.04),
            ("TAKE", 104.0))
        self.assertIsNone(check_stop_take(100.0, None, 0.02, 0.04))


class TestDailyLoss(unittest.TestCase):
    def test_within_limit_ok(self):
        self.assertTrue(check_daily_loss(-100.0, 10000.0, 0.02))
        self.assertTrue(check_daily_loss(-199.99, 10000.0, 0.02))
        self.assertTrue(check_daily_loss(500.0, 10000.0, 0.02))

    def test_at_or_beyond_limit_blocked(self):
        self.assertFalse(check_daily_loss(-200.0, 10000.0, 0.02))
        self.assertFalse(check_daily_loss(-250.0, 10000.0, 0.02))

    def test_invalid_capital_blocked(self):
        self.assertFalse(check_daily_loss(0.0, 0.0, 0.02))


class TestDrawdown(unittest.TestCase):
    def test_within_limit_ok(self):
        self.assertTrue(check_drawdown(9001.0, 10000.0, 0.10))
        self.assertTrue(check_drawdown(10000.0, 10000.0, 0.10))

    def test_at_or_beyond_limit_blocked(self):
        self.assertFalse(check_drawdown(9000.0, 10000.0, 0.10))
        self.assertFalse(check_drawdown(8000.0, 10000.0, 0.10))

    def test_invalid_peak_blocked(self):
        self.assertFalse(check_drawdown(9000.0, 0.0, 0.10))


class TestExposureAndPositions(unittest.TestCase):
    def test_exposure_within_limit(self):
        self.assertTrue(check_exposure(4000.0, 1000.0, 10000.0, 0.5))
        self.assertTrue(check_exposure(4000.0, 1000.0, 10000.0, 0.5))

    def test_exposure_beyond_limit(self):
        self.assertFalse(check_exposure(4000.0, 1500.0, 10000.0, 0.5))

    def test_open_positions(self):
        self.assertTrue(check_open_positions(2, 3))
        self.assertFalse(check_open_positions(3, 3))
        self.assertFalse(check_open_positions(5, 3))


if __name__ == "__main__":
    unittest.main()
