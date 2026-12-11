"""Testes da memória central (Fase 2, §3).

Critérios do Atlas cobertos aqui:
1. Integridade: encadeamento, adulteração, exclusão e reordenação.
2. Atomicidade: falhas durante gravação não deixam estados
   inconsistentes (rollback).
4. Imutabilidade: registros anteriores não podem ser sobrescritos
   ou apagados (triggers + correct_*).
"""
import shutil
import sqlite3
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from core.contracts import (  # noqa: E402
    ApprovalRecord,
    Costs,
    EvaluationRecord,
    Metrics,
    StrategyVersion,
    TradeRecord,
)
from core.memory import (  # noqa: E402
    APPEND_TABLES,
    EXPECTED_COLUMNS,
    Memory,
    MemoryReadOnlyError,
)

NOW = datetime(2026, 12, 6, 12, 0, tzinfo=timezone.utc)


def make_memory(testcase):
    """Memory temporária, com git falso (nunca toca no repositório)."""
    tmp = Path(tempfile.mkdtemp())
    testcase.addCleanup(lambda: shutil.rmtree(tmp, ignore_errors=True))
    git_calls = []

    def fake_git(root, manifest, checkpoint_id):
        git_calls.append(checkpoint_id)
        return "commit-" + checkpoint_id[:8]

    mem = Memory(tmp / "mem.sqlite", project_root=tmp,
                 manifest_path=tmp / "manifest.json",
                 mirror_path=tmp / "mirror.json",
                 git_commit_fn=fake_git)
    testcase.addCleanup(mem.close)
    return mem, tmp, git_calls


def _approval(scope="fase", decision="aprovado", aid="ap-1"):
    return ApprovalRecord(
        approval_id=aid, scope=scope, requested_by="Kaua",
        decided_by="Atlas", decision=decision, decided_at=NOW,
        evidence_refs=("doc",))


def _version(name="trend_rsi", version="v1.0.0"):
    return StrategyVersion(
        strategy_name=name, version=version, rule_text="r",
        parameters={"ema_fast": 9}, required_indicators=("ema9",),
        signal_fn="strategies.trend_rsi.generate_signals",
        warm_up_lookback=21, git_commit="abc", created_at=NOW)


def _trade(trade_id="t-1", return_net=0.09):
    return TradeRecord(
        trade_id=trade_id, strategy_name="trend_rsi",
        strategy_version="v1.0.0", symbol="BTC", timeframe="1h",
        entry_time=NOW, exit_time=NOW, entry_price=100.0,
        exit_price=110.0, entry_idx=0, exit_idx=10,
        return_net=return_net, return_gross=0.1, fees=10.0,
        entry_capital=10000.0, exit_capital=10900.0, origin="simulada",
        costs=Costs(fee_pct=0.001, slippage_bps=5.0),
        context_id=None, experiment_id=None, git_commit="abc",
        created_at=NOW)


def _drop_triggers(mem):
    for table in APPEND_TABLES:
        mem._conn.execute(f"DROP TRIGGER IF EXISTS trg_{table}_no_update")
        mem._conn.execute(f"DROP TRIGGER IF EXISTS trg_{table}_no_delete")


class TestSchema(unittest.TestCase):
    def setUp(self):
        self.mem, self.tmp, self.git_calls = make_memory(self)

    def test_schema_matches_design(self):
        """§3.5: esquema real == mapeamento tabelas ↔ contratos."""
        for table in APPEND_TABLES:
            with self.subTest(table=table):
                cols = [r[1] for r in self.mem._conn.execute(
                    f"PRAGMA table_info({table})").fetchall()]
                self.assertEqual(cols, EXPECTED_COLUMNS[table])

    def test_no_status_column(self):
        """§3.4 (correção 1): sem campo mutável de estado."""
        for table in ("strategy_versions", "hypotheses"):
            cols = [r[1] for r in self.mem._conn.execute(
                f"PRAGMA table_info({table})").fetchall()]
            self.assertNotIn("status", cols)

    def test_envelope_columns_everywhere(self):
        for table in APPEND_TABLES:
            cols = [r[1] for r in self.mem._conn.execute(
                f"PRAGMA table_info({table})").fetchall()]
            for col in ("seq", "record_hash", "prev_hash", "created_at"):
                self.assertIn(col, cols, f"{table} sem {col}")

    def test_triggers_exist(self):
        rows = self.mem._conn.execute(
            "SELECT name FROM sqlite_master WHERE type='trigger'"
        ).fetchall()
        names = {r[0] for r in rows}
        for table in APPEND_TABLES:
            self.assertIn(f"trg_{table}_no_update", names)
            self.assertIn(f"trg_{table}_no_delete", names)

    def test_schema_version_and_wal(self):
        version = self.mem._conn.execute("PRAGMA user_version").fetchone()[0]
        self.assertEqual(version, 1)
        mode = self.mem._conn.execute("PRAGMA journal_mode").fetchone()[0]
        self.assertEqual(mode, "wal")
        sync = self.mem._conn.execute("PRAGMA synchronous").fetchone()[0]
        self.assertEqual(sync, 2)  # FULL


class TestAppendAndChain(unittest.TestCase):
    def setUp(self):
        self.mem, self.tmp, self.git_calls = make_memory(self)

    def test_seq_starts_at_one_and_is_consecutive(self):
        for i in range(3):
            self.mem.append_approval(_approval(aid=f"ap-{i}"))
        seqs = [r["seq"] for r in self.mem.fetch_all("approvals")]
        self.assertEqual(seqs, [1, 2, 3])

    def test_first_row_prev_hash_is_genesis(self):
        self.mem.append_approval(_approval())
        row = self.mem.fetch_all("approvals")[0]
        self.assertEqual(row["prev_hash"], "0" * 64)

    def test_chain_links_rows(self):
        self.mem.append_approval(_approval(aid="ap-1"))
        self.mem.append_approval(_approval(aid="ap-2"))
        rows = self.mem.fetch_all("approvals")
        self.assertEqual(rows[1]["prev_hash"], rows[0]["record_hash"])

    def test_created_at_generated_by_memory(self):
        before = datetime.now(timezone.utc)
        self.mem.append_approval(_approval())
        row = self.mem.fetch_all("approvals")[0]
        stored = datetime.fromisoformat(row["created_at"].replace("Z", "+00:00"))
        self.assertGreaterEqual(stored, before)
        self.assertTrue(row["created_at"].endswith("Z"))

    def test_verify_ok_on_fresh_db(self):
        report = self.mem.verify_integrity()
        self.assertEqual(report.verdict, "ok")
        self.assertTrue(report.chain_ok)
        self.assertTrue(report.checkpoint_ok)
        self.assertEqual(report.mismatches, ())

    def test_verify_persists_report(self):
        """M-24 (D-X22): por padrão a verificação NÃO persiste o
        relatório; só persiste com ``persist=True`` explícito —
        exceto com veredito ``"falha"``, que persiste mesmo sem
        ``persist=True`` (trilha de auditoria do travamento em
        somente-leitura)."""
        self.mem.append_approval(_approval())
        # Default: não persiste.
        report = self.mem.verify_integrity()
        self.assertEqual(report.verdict, "ok")
        self.assertEqual(self.mem.fetch_all("integrity_reports"), [])
        # Explícito: persiste.
        report = self.mem.verify_integrity(persist=True)
        rows = self.mem.fetch_all("integrity_reports")
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["report_id"], report.report_id)
        self.assertEqual(rows[0]["verdict"], "ok")
        # Veredito "falha" persiste mesmo sem persist=True.
        _drop_triggers(self.mem)
        self.mem._conn.execute(
            "UPDATE approvals SET scope='operacao_real' WHERE seq=1")
        report = self.mem.verify_integrity()
        self.assertEqual(report.verdict, "falha")
        rows = self.mem.fetch_all("integrity_reports")
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[1]["report_id"], report.report_id)
        self.assertEqual(rows[1]["verdict"], "falha")


class TestIntegrityAtlas1(unittest.TestCase):
    """Critério 1 do Atlas: adulteração, exclusão e reordenação."""

    def setUp(self):
        self.mem, self.tmp, self.git_calls = make_memory(self)
        self.mem.append_approval(_approval(aid="ap-1"))
        self.mem.append_approval(_approval(aid="ap-2"))
        self.mem.append_strategy_version(_version())
        self.mem.append_trade(_trade())

    def test_tamper_value_breaks_chain(self):
        _drop_triggers(self.mem)
        self.mem._conn.execute(
            "UPDATE approvals SET scope='operacao_real' WHERE seq=1")
        report = self.mem.verify_integrity()
        self.assertEqual(report.verdict, "falha")
        self.assertFalse(report.chain_ok)
        self.assertTrue(any("record_hash divergente" in m
                            for m in report.mismatches))

    def test_tamper_created_at_only_breaks_chain(self):
        """Segunda revisão, pendência 1: created_at entra no hash."""
        _drop_triggers(self.mem)
        self.mem._conn.execute(
            "UPDATE approvals SET created_at='2020-01-01T00:00:00Z' "
            "WHERE seq=1")
        report = self.mem.verify_integrity()
        self.assertEqual(report.verdict, "falha")
        self.assertTrue(any("record_hash divergente" in m
                            for m in report.mismatches))

    def test_tamper_prev_hash_breaks_chain(self):
        _drop_triggers(self.mem)
        current = self.mem._conn.execute(
            "SELECT prev_hash FROM approvals WHERE seq=2").fetchone()[0]
        tampered_first = "0" if current.startswith("f") else "f"
        tampered = tampered_first + current[1:]
        self.assertNotEqual(tampered, current)
        self.mem._conn.execute(
            "UPDATE approvals SET prev_hash=? WHERE seq=2", (tampered,))
        changed = self.mem._conn.execute(
            "SELECT prev_hash FROM approvals WHERE seq=2").fetchone()[0]
        self.assertEqual(changed, tampered)
        report = self.mem.verify_integrity()
        self.assertEqual(report.verdict, "falha")

    def test_delete_row_breaks_chain(self):
        _drop_triggers(self.mem)
        self.mem._conn.execute("DELETE FROM approvals WHERE seq=1")
        report = self.mem.verify_integrity()
        self.assertEqual(report.verdict, "falha")
        self.assertTrue(any("seq fora de sequência" in m
                            for m in report.mismatches))

    def test_reorder_seq_breaks_chain(self):
        _drop_triggers(self.mem)
        self.mem._conn.execute(
            "UPDATE approvals SET seq=99 WHERE seq=1")
        self.mem._conn.execute(
            "UPDATE approvals SET seq=1 WHERE seq=2")
        self.mem._conn.execute(
            "UPDATE approvals SET seq=2 WHERE seq=99")
        report = self.mem.verify_integrity()
        self.assertEqual(report.verdict, "falha")

    def test_derived_copy_divergence(self):
        metrics = Metrics(
            total_return=0.1, total_return_gross=0.15, total_fees=0.05,
            n_trades=10, win_rate=0.4, win_rate_ci=(0.2, 0.6),
            win_rate_pvalue=0.9, sharpe_ratio=0.5, sortino_ratio=0.7,
            profit_factor=1.3, expectancy=0.01, expectancy_value=100.0,
            max_drawdown=0.2, calmar_ratio=0.5, buy_and_hold_return=0.3,
            buy_and_hold_diluted=0.1, time_in_market=0.5,
            outperformance=-0.2, outperformance_diluted=0.0)
        ev = EvaluationRecord(
            evaluation_id="ev-1", strategy_name="trend_rsi",
            strategy_version="v1.0.0", symbol="BTC", timeframe="1h",
            segment="desenvolvimento", method="backtest", warm_up=250,
            min_warm_up=200, costs=Costs(fee_pct=0.001, slippage_bps=5.0),
            periods_per_year=8760, metrics=metrics, r1_pvalue=0.5,
            r1_n_sims=1000, r1_seed=42, bootstrap=None, family_m=14,
            experiment_id=None, git_commit="abc", pandas_version="3.1.2",
            python_version="3.12.3", created_at=NOW)
        self.mem.append_evaluation(ev)
        _drop_triggers(self.mem)
        self.mem._conn.execute(
            "UPDATE evaluations SET total_return=0.99 WHERE seq=1")
        report = self.mem.verify_integrity()
        self.assertEqual(report.verdict, "falha")
        self.assertTrue(any("cópia derivada total_return divergente" in m
                            for m in report.mismatches))

    def test_failure_sets_read_only(self):
        _drop_triggers(self.mem)
        self.mem._conn.execute(
            "UPDATE approvals SET scope='x' WHERE seq=1")
        self.mem.verify_integrity()
        self.assertTrue(self.mem.read_only)
        with self.assertRaises(MemoryReadOnlyError):
            self.mem.append_approval(_approval(aid="ap-3"))
        # Decisão humana libera.
        self.mem.clear_read_only()
        self.assertFalse(self.mem.read_only)
        self.mem.append_approval(_approval(aid="ap-3"))
        self.assertEqual(self.mem.count("approvals"), 3)

    def test_next_verification_covers_previous_report(self):
        """Observação do Atlas: a linha do relatório é conferida na
        verificação SEGUINTE, não na que o persistiu."""
        self.mem.verify_integrity(persist=True)  # persiste o relatório nº 1
        _drop_triggers(self.mem)
        self.mem._conn.execute(
            "UPDATE integrity_reports SET rows_checked=999 WHERE seq=1")
        report = self.mem.verify_integrity()
        self.assertEqual(report.verdict, "falha")
        self.assertTrue(any("integrity_reports" in m
                            for m in report.mismatches))


class TestImmutabilityAtlas4(unittest.TestCase):
    """Critério 4 do Atlas: nada sobrescreve ou apaga registros."""

    def setUp(self):
        self.mem, self.tmp, self.git_calls = make_memory(self)
        self.mem.append_approval(_approval(aid="ap-1"))
        self.mem.append_strategy_version(_version())
        self.mem.append_trade(_trade())

    def test_update_blocked_by_trigger(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.mem._conn.execute(
                "UPDATE approvals SET scope='x' WHERE seq=1")

    def test_delete_blocked_by_trigger(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.mem._conn.execute("DELETE FROM approvals WHERE seq=1")

    def test_correct_trade_keeps_original(self):
        corrected = _trade(trade_id="t-2", return_net=0.05)
        new_id = self.mem.correct_trade("t-1", corrected)
        self.assertEqual(new_id, "t-2")
        rows = self.mem.fetch_all("trades")
        self.assertEqual(len(rows), 2)
        original = [r for r in rows if r["trade_id"] == "t-1"][0]
        self.assertEqual(original["return_net"], 0.09)
        self.assertIsNone(original["correction_of"])
        fixed = [r for r in rows if r["trade_id"] == "t-2"][0]
        self.assertEqual(fixed["correction_of"], "t-1")
        self.assertEqual(fixed["return_net"], 0.05)
        report = self.mem.verify_integrity()
        self.assertEqual(report.verdict, "ok")

    def test_correct_unknown_trade_raises(self):
        with self.assertRaises(ValueError):
            self.mem.correct_trade("inexistente", _trade(trade_id="t-9"))


class TestAtomicityAtlas2(unittest.TestCase):
    """Critério 2 do Atlas: falha não deixa estado inconsistente."""

    def setUp(self):
        self.mem, self.tmp, self.git_calls = make_memory(self)

    def test_fk_violation_rolls_back(self):
        # Trade sem versão registrada: FK falha, nada é persistido.
        with self.assertRaises(sqlite3.IntegrityError):
            self.mem.append_trade(_trade())
        self.assertEqual(self.mem.count("trades"), 0)
        self.assertEqual(self.mem.max_seq("trades"), 0)

    def test_transaction_rollback_on_error(self):
        with self.assertRaises(ValueError):
            with self.mem.transaction():
                self.mem.append_approval(_approval(aid="ap-1"))
                raise ValueError("falha simulada")
        self.assertEqual(self.mem.count("approvals"), 0)
        self.assertEqual(self.mem.max_seq("approvals"), 0)

    def test_nan_rejected(self):
        metrics = Metrics(
            total_return=float("nan"), total_return_gross=0.15,
            total_fees=0.05, n_trades=10, win_rate=0.4,
            win_rate_ci=(0.2, 0.6), win_rate_pvalue=0.9,
            sharpe_ratio=0.5, sortino_ratio=0.7, profit_factor=1.3,
            expectancy=0.01, expectancy_value=100.0, max_drawdown=0.2,
            calmar_ratio=0.5, buy_and_hold_return=0.3,
            buy_and_hold_diluted=0.1, time_in_market=0.5,
            outperformance=-0.2, outperformance_diluted=0.0)
        self.mem.append_strategy_version(_version())
        ev = EvaluationRecord(
            evaluation_id="ev-1", strategy_name="trend_rsi",
            strategy_version="v1.0.0", symbol="BTC", timeframe="1h",
            segment="desenvolvimento", method="backtest", warm_up=250,
            min_warm_up=200, costs=Costs(fee_pct=0.001, slippage_bps=5.0),
            periods_per_year=8760, metrics=metrics, r1_pvalue=0.5,
            r1_n_sims=1000, r1_seed=42, bootstrap=None, family_m=14,
            experiment_id=None, git_commit="abc", pandas_version="3.1.2",
            python_version="3.12.3", created_at=NOW)
        with self.assertRaises(ValueError):
            self.mem.append_evaluation(ev)
        self.assertEqual(self.mem.count("evaluations"), 0)


if __name__ == "__main__":
    unittest.main()
