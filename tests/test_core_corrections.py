"""Testes das correções C1 e I1 da Fase 2 (relatório do Luffy).

C1 (crítica): normalização por afinidade de coluna antes do hash —
int em coluna REAL e float integral em coluna INTEGER não podem
quebrar a cadeia de hashes.
I1 (importante): PRAGMA foreign_key_check lê coluna inexistente
(``fkey``) — uma FK órfã persistida deve gerar verdict "falha",
não exceção.
"""
import shutil
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from core.contracts import (  # noqa: E402
    ApprovalRecord,
    Costs,
    EvaluationRecord,
    MarketContext,
    Metrics,
    StrategyVersion,
    TradeRecord,
)
from core.memory import Memory  # noqa: E402

NOW = datetime(2026, 12, 6, 12, 0, tzinfo=timezone.utc)


def make_memory(testcase):
    """Memory temporária, com git falso (nunca toca no repositório)."""
    tmp = Path(tempfile.mkdtemp())
    testcase.addCleanup(lambda: shutil.rmtree(tmp, ignore_errors=True))

    def fake_git(root, manifest, checkpoint_id):
        return "commit-" + checkpoint_id[:8]

    mem = Memory(tmp / "mem.sqlite", project_root=tmp,
                 manifest_path=tmp / "manifest.json",
                 mirror_path=tmp / "mirror.json",
                 git_commit_fn=fake_git)
    testcase.addCleanup(mem.close)
    return mem


def _version(name="trend_rsi", version="v1.0.0"):
    return StrategyVersion(
        strategy_name=name, version=version, rule_text="r",
        parameters={"ema_fast": 9}, required_indicators=("ema9",),
        signal_fn="strategies.trend_rsi.generate_signals",
        warm_up_lookback=21, git_commit="abc", created_at=NOW)


def _trade(trade_id="t-1", entry_price=100.0, exit_price=110.0,
           costs=None):
    return TradeRecord(
        trade_id=trade_id, strategy_name="trend_rsi",
        strategy_version="v1.0.0", symbol="BTC", timeframe="1h",
        entry_time=NOW, exit_time=NOW, entry_price=entry_price,
        exit_price=exit_price, entry_idx=0, exit_idx=10,
        return_net=0.09, return_gross=0.1, fees=10.0,
        entry_capital=10000.0, exit_capital=10900.0, origin="simulada",
        costs=costs or Costs(fee_pct=0.001, slippage_bps=5.0),
        context_id=None, experiment_id=None, git_commit="abc",
        created_at=NOW)


def _metrics(n_trades=10):
    return Metrics(
        total_return=0.1, total_return_gross=0.15, total_fees=0.05,
        n_trades=n_trades, win_rate=0.4, win_rate_ci=(0.2, 0.6),
        win_rate_pvalue=0.9, sharpe_ratio=0.5, sortino_ratio=0.7,
        profit_factor=1.3, expectancy=0.01, expectancy_value=100.0,
        max_drawdown=0.2, calmar_ratio=0.5, buy_and_hold_return=0.3,
        buy_and_hold_diluted=0.1, time_in_market=0.5,
        outperformance=-0.2, outperformance_diluted=0.0)


def _evaluation(evaluation_id="ev-1", n_trades=10):
    return EvaluationRecord(
        evaluation_id=evaluation_id, strategy_name="trend_rsi",
        strategy_version="v1.0.0", symbol="BTC", timeframe="1h",
        segment="desenvolvimento", method="backtest", warm_up=250,
        min_warm_up=200, costs=Costs(fee_pct=0.001, slippage_bps=5.0),
        periods_per_year=8760, metrics=_metrics(n_trades=n_trades),
        r1_pvalue=0.5, r1_n_sims=1000, r1_seed=42, bootstrap=None,
        family_m=14, experiment_id=None, git_commit="abc",
        pandas_version="3.1.2", python_version="3.12.3",
        created_at=NOW)


def _context(context_id="ctx-1", adx14=30.0):
    return MarketContext(
        context_id=context_id, symbol="BTC", timeframe="1h", as_of=NOW,
        regime="tendencia", adx14=adx14, realized_vol_20=0.01,
        volume_ratio=1.2, warm_up_rows=250, features_version="ctx-v1")


class TestC1Normalization(unittest.TestCase):
    """C1: int em REAL e float integral em INTEGER não quebram a cadeia."""

    def setUp(self):
        self.mem = make_memory(self)
        self.mem.append_strategy_version(_version())

    def test_int_in_real_column_trade(self):
        """Luffy: TradeRecord(entry_price=100) -> armazenado 100.0."""
        self.mem.append_trade(_trade(entry_price=100, exit_price=110))
        typeof = self.mem._conn.execute(
            "SELECT typeof(entry_price), typeof(exit_price) FROM trades"
        ).fetchone()
        self.assertEqual(tuple(typeof), ("real", "real"))
        report = self.mem.verify_integrity(persist=False)
        self.assertEqual(report.verdict, "ok")
        self.assertEqual(report.mismatches, ())

    def test_int_in_real_column_context(self):
        """Luffy: MarketContext(adx14=30) -> armazenado 30.0."""
        self.mem.append_context(_context(adx14=30))
        stored = self.mem._conn.execute(
            "SELECT adx14, typeof(adx14) FROM contexts").fetchone()
        self.assertEqual(stored[0], 30.0)
        self.assertEqual(stored[1], "real")
        report = self.mem.verify_integrity(persist=False)
        self.assertEqual(report.verdict, "ok")

    def test_float_integral_in_integer_column(self):
        """Luffy: Metrics(n_trades=10.0) -> armazenado 10."""
        self.mem.append_evaluation(_evaluation(n_trades=10.0))
        stored = self.mem._conn.execute(
            "SELECT n_trades, typeof(n_trades) FROM evaluations"
        ).fetchone()
        self.assertEqual(stored[0], 10)
        self.assertEqual(stored[1], "integer")
        report = self.mem.verify_integrity(persist=False)
        self.assertEqual(report.verdict, "ok")

    def test_float_non_integral_in_integer_column_rejected(self):
        """Float não-integral em INTEGER é rejeitado (ValueError)."""
        with self.assertRaises(ValueError):
            self.mem.append_evaluation(_evaluation(n_trades=10.5))
        self.assertEqual(self.mem.count("evaluations"), 0)

    def test_int_costs_in_real_columns(self):
        """Costs com int (fee_pct=0, slippage_bps=5) em colunas REAL."""
        trade = _trade(costs=Costs(fee_pct=0, slippage_bps=5))
        self.mem.append_trade(trade)
        stored = self.mem._conn.execute(
            "SELECT fee_pct, typeof(fee_pct), slippage_bps, "
            "typeof(slippage_bps) FROM trades").fetchone()
        self.assertEqual(stored[0], 0.0)
        self.assertEqual(stored[1], "real")
        self.assertEqual(stored[2], 5.0)
        self.assertEqual(stored[3], "real")
        report = self.mem.verify_integrity(persist=False)
        self.assertEqual(report.verdict, "ok")


class TestI1OrphanFK(unittest.TestCase):
    """I1: FK órfã persistida -> verdict "falha", sem exceção."""

    def setUp(self):
        self.mem = make_memory(self)
        self.mem.append_strategy_version(_version())
        self.mem.append_trade(_trade())

    def test_orphan_fk_reports_failure_not_exception(self):
        # Cria a FK órfã: remove o trigger de DELETE da tabela pai,
        # desliga a imposição de FK, apaga a versão e religa.
        self.mem._conn.execute(
            "DROP TRIGGER IF EXISTS trg_strategy_versions_no_delete")
        self.mem._conn.execute("PRAGMA foreign_keys=OFF")
        self.mem._conn.execute(
            "DELETE FROM strategy_versions "
            "WHERE strategy_name='trend_rsi'")
        self.mem._conn.execute("PRAGMA foreign_keys=ON")
        fk_rows = self.mem._conn.execute(
            "PRAGMA foreign_key_check").fetchall()
        self.assertEqual(len(fk_rows), 1)
        report = self.mem.verify_integrity()
        self.assertEqual(report.verdict, "falha")
        self.assertFalse(report.chain_ok)
        self.assertTrue(self.mem.read_only)
        self.assertTrue(any(
            m.startswith("FK: trades.") and "strategy_versions" in m
            for m in report.mismatches))


class TestNumpyTypes(unittest.TestCase):
    """NumPy (Atlas, 07/12/2026): escalares numpy viram tipos nativos.

    np.int64/np.int32/np.float32/np.bool_ não são int/float Python e
    o JSON canônico não os serializa — sem conversão, o append falha
    com TypeError. np.float64 já é subclasse de float e funcionava.
    """

    def setUp(self):
        self.mem = make_memory(self)
        self.mem.append_strategy_version(_version())

    def test_np_int64_in_integer_column(self):
        """Metrics(n_trades=np.int64(10)) -> armazenado 10 (integer)."""
        self.mem.append_evaluation(_evaluation(n_trades=np.int64(10)))
        stored = self.mem._conn.execute(
            "SELECT n_trades, typeof(n_trades) FROM evaluations"
        ).fetchone()
        self.assertEqual(stored[0], 10)
        self.assertEqual(stored[1], "integer")
        report = self.mem.verify_integrity(persist=False)
        self.assertEqual(report.verdict, "ok")

    def test_np_int64_in_real_column(self):
        """TradeRecord(entry_price=np.int64(100)) -> 100.0 (real)."""
        self.mem.append_trade(_trade(entry_price=np.int64(100),
                                     exit_price=np.int64(110)))
        stored = self.mem._conn.execute(
            "SELECT entry_price, typeof(entry_price) FROM trades"
        ).fetchone()
        self.assertEqual(stored[0], 100.0)
        self.assertEqual(stored[1], "real")
        report = self.mem.verify_integrity(persist=False)
        self.assertEqual(report.verdict, "ok")

    def test_np_float32_in_real_column(self):
        """MarketContext(adx14=np.float32(30.5)) -> 30.5 (real)."""
        self.mem.append_context(_context(adx14=np.float32(30.5)))
        stored = self.mem._conn.execute(
            "SELECT adx14, typeof(adx14) FROM contexts").fetchone()
        self.assertEqual(stored[0], 30.5)
        self.assertEqual(stored[1], "real")
        report = self.mem.verify_integrity(persist=False)
        self.assertEqual(report.verdict, "ok")

    def test_np_float64_in_real_column_regression(self):
        """np.float64 já funcionava (subclasse de float); continua."""
        self.mem.append_trade(_trade(entry_price=np.float64(100.0)))
        stored = self.mem._conn.execute(
            "SELECT entry_price, typeof(entry_price) FROM trades"
        ).fetchone()
        self.assertEqual(stored[0], 100.0)
        self.assertEqual(stored[1], "real")
        report = self.mem.verify_integrity(persist=False)
        self.assertEqual(report.verdict, "ok")

    def test_np_bool_in_integer_column(self):
        """Metrics(n_trades=np.bool_(True)) -> armazenado 1 (integer)."""
        self.mem.append_evaluation(_evaluation(n_trades=np.bool_(True)))
        stored = self.mem._conn.execute(
            "SELECT n_trades, typeof(n_trades) FROM evaluations"
        ).fetchone()
        self.assertEqual(stored[0], 1)
        self.assertEqual(stored[1], "integer")
        report = self.mem.verify_integrity(persist=False)
        self.assertEqual(report.verdict, "ok")

    def test_np_float64_nan_still_rejected(self):
        """NaN via np.float64 continua rejeitado (ValueError)."""
        with self.assertRaises(ValueError):
            self.mem.append_trade(_trade(entry_price=np.float64("nan")))
        self.assertEqual(self.mem.count("trades"), 0)


if __name__ == "__main__":
    unittest.main()
