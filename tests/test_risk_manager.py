"""Testes do gerenciador de risco (Etapa 5)."""
import sys
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from risk.limits import RiskLimits
from risk.manager import RiskManager


class TestRiskLimits(unittest.TestCase):
    def test_defaults_valid(self):
        limits = RiskLimits()
        self.assertEqual(limits.max_risk_per_trade, 0.01)
        self.assertEqual(limits.max_open_positions, 3)

    def test_invalid_limits_raise(self):
        for kwargs in ({"max_risk_per_trade": 0.0},
                       {"max_risk_per_trade": 1.5},
                       {"max_daily_loss": -0.01},
                       {"max_exposure": 0.0},
                       {"max_exposure": 1.5},
                       {"max_drawdown": 0.0},
                       {"max_open_positions": 0}):
            with self.assertRaises(ValueError):
                RiskLimits(**kwargs)


class TestRiskManagerPositions(unittest.TestCase):
    def test_open_up_to_limit_then_blocked(self):
        mgr = RiskManager(RiskLimits(max_open_positions=3), capital=10000.0)
        for _ in range(3):
            ok, _ = mgr.open_position(1000.0)
            self.assertTrue(ok)
        ok, reason = mgr.open_position(1000.0)
        self.assertFalse(ok)
        self.assertIn("posições", reason)

    def test_exposure_limit_blocks(self):
        mgr = RiskManager(RiskLimits(max_exposure=0.5), capital=10000.0)
        ok, _ = mgr.open_position(4000.0)
        self.assertTrue(ok)
        ok, reason = mgr.open_position(1500.0)
        self.assertFalse(ok)
        self.assertIn("exposição", reason)

    def test_close_releases_position_and_exposure(self):
        mgr = RiskManager(capital=10000.0)
        mgr.open_position(3000.0)
        mgr.close_position(3000.0, 100.0)
        self.assertEqual(mgr.open_positions, 0)
        self.assertEqual(mgr.exposure_value, 0.0)
        ok, _ = mgr.open_position(3000.0)
        self.assertTrue(ok)


class TestRiskManagerCircuitBreaker(unittest.TestCase):
    def test_daily_loss_blocks_rest_of_day(self):
        mgr = RiskManager(RiskLimits(max_daily_loss=0.02), capital=10000.0)
        mgr.open_position(1000.0)
        mgr.close_position(1000.0, -250.0)
        self.assertEqual(mgr.blocked_reason, "daily_loss")
        self.assertTrue(mgr.blocked)
        ok, _ = mgr.allow_new_trade(1000.0)
        self.assertFalse(ok)

    def test_reset_day_clears_daily_block(self):
        mgr = RiskManager(RiskLimits(max_daily_loss=0.02), capital=10000.0)
        mgr.open_position(1000.0)
        mgr.close_position(1000.0, -250.0)
        self.assertTrue(mgr.blocked)
        mgr.reset_day()
        self.assertFalse(mgr.blocked)
        ok, _ = mgr.allow_new_trade(1000.0)
        self.assertTrue(ok)

    def test_drawdown_blocks_until_recovery(self):
        mgr = RiskManager(RiskLimits(max_drawdown=0.10), capital=10000.0)
        mgr.update_equity(9000.0)
        self.assertEqual(mgr.blocked_reason, "drawdown")
        ok, _ = mgr.allow_new_trade(1000.0)
        self.assertFalse(ok)
        # Recuperação para 9500 (drawdown 5%): libera.
        mgr.update_equity(9500.0)
        self.assertFalse(mgr.blocked)

    def test_drawdown_block_cleared_by_new_base(self):
        mgr = RiskManager(RiskLimits(max_drawdown=0.10), capital=10000.0)
        mgr.update_equity(9000.0)
        self.assertTrue(mgr.blocked)
        # Sem nova base, o bloqueio persiste após o reset do dia.
        mgr.reset_day()
        self.assertTrue(mgr.blocked)
        # Com nova base (aceita a perda), libera e o pico reinicia.
        mgr.reset_day(capital=9000.0)
        self.assertFalse(mgr.blocked)
        mgr.update_equity(9000.0)
        self.assertFalse(mgr.blocked)
        # A partir da nova base, 10% de queda bloqueia de novo.
        mgr.update_equity(8000.0)
        self.assertTrue(mgr.blocked)

    def test_new_peak_raises_drawdown_threshold(self):
        mgr = RiskManager(RiskLimits(max_drawdown=0.10), capital=10000.0)
        mgr.update_equity(12000.0)  # novo pico
        mgr.update_equity(11000.0)  # drawdown 8,3%: dentro do limite
        self.assertFalse(mgr.blocked)
        mgr.update_equity(10700.0)  # drawdown 10,8%: bloqueia
        self.assertTrue(mgr.blocked)


class TestRiskManagerExits(unittest.TestCase):
    def test_should_exit_uses_limits(self):
        mgr = RiskManager(
            RiskLimits(stop_loss_pct=0.02, take_profit_pct=0.04),
            capital=10000.0)
        self.assertEqual(mgr.should_exit(100.0, 97.0), "STOP")
        self.assertEqual(mgr.should_exit(100.0, 105.0), "TAKE")
        self.assertIsNone(mgr.should_exit(100.0, 100.0))

    def test_should_exit_ohlc(self):
        mgr = RiskManager(capital=10000.0)
        self.assertEqual(mgr.should_exit_ohlc(100.0, 97.0, 103.0),
                         ("STOP", 98.0))
        self.assertEqual(mgr.should_exit_ohlc(100.0, 99.0, 105.0),
                         ("TAKE", 104.0))

    def test_should_exit_ohlc_gap_at_open(self):
        # Correção da EXP-0: gap além do stop executa na abertura.
        mgr = RiskManager(capital=10000.0)
        self.assertEqual(
            mgr.should_exit_ohlc(100.0, 90.0, 96.0, open_price=95.0),
            ("STOP", 95.0))

    def test_position_size_via_manager(self):
        mgr = RiskManager(capital=10000.0)
        # Risco 1% (100) / risco por unidade 2 = 50 ações.
        self.assertAlmostEqual(mgr.position_size(10000.0, 100.0), 50.0)

    def test_status(self):
        mgr = RiskManager(capital=10000.0)
        status = mgr.status()
        self.assertFalse(status["blocked"])
        self.assertIsNone(status["blocked_reason"])
        self.assertEqual(status["open_positions"], 0)


if __name__ == "__main__":
    unittest.main()
