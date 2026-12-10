"""Testes de backup e restauração (Fase 2, §3.6).

Critério 3 do Atlas: testar restauração de backup e validação
dos checkpoints.
"""
import json
import shutil
import sqlite3
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from core.contracts import ApprovalRecord  # noqa: E402
from core.memory import BackupError, Memory, RestoreError  # noqa: E402

NOW = datetime(2026, 12, 6, 12, 0, tzinfo=timezone.utc)


def make_memory(testcase):
    tmp = Path(tempfile.mkdtemp())
    testcase.addCleanup(lambda: shutil.rmtree(tmp, ignore_errors=True))

    def fake_git(root, manifest, checkpoint_id):
        return "commit-" + checkpoint_id[:8]

    mem = Memory(tmp / "mem.sqlite", project_root=tmp,
                 manifest_path=tmp / "manifest.json",
                 mirror_path=tmp / "mirror.json",
                 git_commit_fn=fake_git)
    testcase.addCleanup(mem.close)
    return mem, tmp


def _approval(aid="ap-1"):
    return ApprovalRecord(
        approval_id=aid, scope="fase", requested_by="Kaua",
        decided_by="Atlas", decision="aprovado", decided_at=NOW,
        evidence_refs=("doc",))


def _seed(mem, n=3):
    for i in range(n):
        mem.append_approval(_approval(aid=f"ap-{i}"))
    mem.checkpoint()


class TestBackup(unittest.TestCase):
    def setUp(self):
        self.mem, self.tmp = make_memory(self)

    def test_backup_creates_file_and_sidecar(self):
        _seed(self.mem)
        path = self.mem.backup()
        self.assertTrue(path.exists())
        self.assertTrue(path.name.startswith("orion_memory_"))
        sidecar = json.loads(
            path.with_suffix(".checkpoint.json").read_text(
                encoding="utf-8"))
        self.assertEqual(sidecar["backup_id"], path.name)
        self.assertFalse(sidecar["phase_snapshot"])
        self.assertIn("approvals", sidecar["tables"])
        self.assertEqual(sidecar["tables"]["approvals"]["rows"], 3)

    def test_backup_is_verified_before_declared_good(self):
        _seed(self.mem)
        path = self.mem.backup()
        report = self.mem._verify_backup_copy(path)
        self.assertEqual(report.verdict, "ok")
        self.assertEqual(report.rows_checked, 3 + 1)  # 3 approvals + 1 report

    def test_backup_without_checkpoint_has_empty_sidecar(self):
        self.mem.append_approval(_approval())
        path = self.mem.backup()
        sidecar = json.loads(
            path.with_suffix(".checkpoint.json").read_text(
                encoding="utf-8"))
        self.assertIsNone(sidecar["checkpoint_id"])
        self.assertEqual(sidecar["tables"], {})

    def test_phase_snapshot_kept_indefinitely(self):
        _seed(self.mem)
        phase = self.mem.backup(phase=True)
        # 35 snapshots diários falsos (só arquivos + sidecars).
        for i in range(35):
            fake = self.mem.backup_dir / f"orion_memory_202601{i:02d}-000000.sqlite"
            fake.write_bytes(b"fake")
            fake.with_suffix(".checkpoint.json").write_text(
                json.dumps({"backup_id": fake.name,
                            "phase_snapshot": False}), encoding="utf-8")
        self.mem._prune_backups()
        remaining = sorted(p.name for p in
                           self.mem.backup_dir.glob("orion_memory_*.sqlite"))
        self.assertIn(phase.name, remaining)
        self.assertEqual(len(remaining), 31)  # 30 diários + 1 de fase


class TestRestore(unittest.TestCase):
    def setUp(self):
        self.mem, self.tmp = make_memory(self)

    def test_restore_after_corruption(self):
        _seed(self.mem)
        backup = self.mem.backup()
        # Corrompe o banco vivo (adultera uma linha, sem triggers).
        self.mem._conn.execute("DROP TRIGGER trg_approvals_no_update")
        self.mem._conn.execute(
            "UPDATE approvals SET scope='x' WHERE seq=1")
        self.assertEqual(self.mem.verify_integrity().verdict, "falha")
        self.assertTrue(self.mem.read_only)
        # Restaura: a ponta volta a ser a do sidecar.
        result = self.mem.restore(backup, reason="teste de restauração")
        self.assertTrue(result["ok"])
        self.assertEqual(self.mem.count("approvals"), 3)
        self.assertEqual(self.mem.verify_integrity().verdict, "ok")
        self.assertFalse(self.mem.read_only)
        # Novos appends funcionam depois da restauração.
        self.mem.append_approval(_approval(aid="ap-9"))
        self.assertEqual(self.mem.count("approvals"), 4)
        # O suspeito foi preservado, não apagado.
        suspects = list(self.tmp.glob("*.suspect-*.sqlite"))
        self.assertEqual(len(suspects), 1)
        # A restauração foi registrada fora do banco.
        restores = (self.tmp / "docs" / "memory_restores.md").read_text(
            encoding="utf-8")
        self.assertIn(backup.name, restores)
        self.assertIn("teste de restauração", restores)

    def test_restore_refuses_tampered_backup(self):
        _seed(self.mem)
        backup = self.mem.backup()
        # Adultera a CÓPIA do backup.
        conn = sqlite3.connect(str(backup))
        conn.execute("DROP TRIGGER trg_approvals_no_update")
        conn.execute("UPDATE approvals SET scope='x' WHERE seq=1")
        conn.commit()
        conn.close()
        with self.assertRaises(RestoreError):
            self.mem.restore(backup, reason="backup adulterado")

    def test_restore_refuses_missing_sidecar(self):
        _seed(self.mem)
        backup = self.mem.backup()
        backup.with_suffix(".checkpoint.json").unlink()
        with self.assertRaises(RestoreError):
            self.mem.restore(backup)

    def test_restore_refuses_missing_backup(self):
        with self.assertRaises(RestoreError):
            self.mem.restore(self.tmp / "inexistente.sqlite")


class TestBackupVerification(unittest.TestCase):
    def test_corrupt_backup_is_discarded(self):
        mem, tmp = make_memory(self)
        _seed(mem)
        path = mem.backup()
        # Corrompe o backup depois de criado e tenta verificar.
        conn = sqlite3.connect(str(path))
        conn.execute("DROP TRIGGER trg_approvals_no_update")
        conn.execute("UPDATE approvals SET scope='x' WHERE seq=1")
        conn.commit()
        conn.close()
        report = mem._verify_backup_copy(path)
        self.assertEqual(report.verdict, "falha")


if __name__ == "__main__":
    unittest.main()
