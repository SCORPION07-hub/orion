"""Testes do checkpoint (Fase 2, §3.4).

Critérios do Atlas cobertos aqui:
2. Atomicidade: falhas durante o checkpoint não deixam estados
   inconsistentes (espelho antes do manifesto, commit por último;
   commit pendente não bloqueia a memória).
3. Recuperação: validação dos checkpoints (manifesto × espelho).
"""
import json
import shutil
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from core.contracts import ApprovalRecord  # noqa: E402
from core.memory import APPEND_TABLES, CheckpointError, Memory  # noqa: E402

NOW = datetime(2026, 12, 6, 12, 0, tzinfo=timezone.utc)


def make_memory(testcase, git_fn=None):
    tmp = Path(tempfile.mkdtemp())
    testcase.addCleanup(lambda: shutil.rmtree(tmp, ignore_errors=True))
    git_calls = []

    def fake_git(root, manifest, checkpoint_id):
        git_calls.append(checkpoint_id)
        return "commit-" + checkpoint_id[:8]

    mem = Memory(tmp / "mem.sqlite", project_root=tmp,
                 manifest_path=tmp / "manifest.json",
                 mirror_path=tmp / "mirror.json",
                 git_commit_fn=git_fn or fake_git)
    testcase.addCleanup(mem.close)
    return mem, tmp, git_calls


def _approval(aid="ap-1"):
    return ApprovalRecord(
        approval_id=aid, scope="fase", requested_by="Kaua",
        decided_by="Atlas", decision="aprovado", decided_at=NOW,
        evidence_refs=("doc",))


def _load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


class TestCheckpointSuccess(unittest.TestCase):
    def setUp(self):
        self.mem, self.tmp, self.git_calls = make_memory(self)

    def test_checkpoint_writes_mirror_manifest_and_commit(self):
        self.mem.append_approval(_approval())
        result = self.mem.checkpoint()
        self.assertTrue(result["ok"])
        self.assertFalse(result["pending"])
        self.assertTrue(result["publication_commit"].startswith("commit-"))
        manifest = _load(self.tmp / "manifest.json")
        mirror = _load(self.tmp / "mirror.json")
        # Um checkpoint = uma entrada por tabela append-only (15
        # desde I2, com approval_consumptions).
        self.assertEqual(len(manifest["entries"]), len(APPEND_TABLES))
        self.assertEqual(len(mirror["entries"]), len(APPEND_TABLES))
        # Manifesto: carrega publication_commit como o espelho
        # (M-13) — preenchido com o commit após a publicação.
        for entry in manifest["entries"]:
            self.assertEqual(entry["publication_commit"],
                             result["publication_commit"])
            self.assertIn("integrity_report_id", entry)
            self.assertIn("last_record_hash", entry)
        # Espelho: mesmos campos + publication_commit preenchido.
        for entry in mirror["entries"]:
            self.assertEqual(entry["publication_commit"],
                             result["publication_commit"])
        # O commit git foi chamado uma vez, com o checkpoint_id.
        self.assertEqual(self.git_calls, [result["checkpoint_id"]])

    def test_checkpoint_does_not_duplicate_unchanged_entries(self):
        """Idempotência por (table, last_record_hash): reescrever a
        mesma entrada não duplica nada. Um segundo checkpoint sem
        novos registros de negócio só acrescenta a entrada de
        integrity_reports — porque o próprio verify_integrity()
        persiste um relatório novo a cada execução."""
        self.mem.append_approval(_approval())
        first = self.mem.checkpoint()
        second = self.mem.checkpoint()
        self.assertNotEqual(first["checkpoint_id"],
                            second["checkpoint_id"])
        manifest = _load(self.tmp / "manifest.json")
        by_table: dict = {}
        for entry in manifest["entries"]:
            by_table.setdefault(entry["table"], []).append(entry)
        self.assertEqual(len(by_table["approvals"]), 1)
        self.assertEqual(len(by_table["integrity_reports"]), 2)
        self.assertEqual(len(manifest["entries"]), len(APPEND_TABLES) + 1)

    def test_verify_ok_after_checkpoint(self):
        self.mem.append_approval(_approval())
        self.mem.checkpoint()
        report = self.mem.verify_integrity()
        self.assertEqual(report.verdict, "ok")
        self.assertTrue(report.checkpoint_ok)

    def test_checkpoint_state_file_records_stages(self):
        self.mem.append_approval(_approval())
        self.mem.checkpoint()
        state = _load(self.tmp / "checkpoint_state.json")
        self.assertEqual(state["stage"], "commit_feito")
        self.assertEqual(state["pending_commits"], [])


class TestCheckpointAtomicityAtlas2(unittest.TestCase):
    """Critério 2 do Atlas: falha parcial não deixa estado inconsistente."""

    def test_git_failure_keeps_checkpoint_valid(self):
        def failing_git(root, manifest, checkpoint_id):
            raise RuntimeError("git indisponível (simulado)")

        mem, tmp, _ = make_memory(self, git_fn=failing_git)
        mem.append_approval(_approval())
        result = mem.checkpoint()
        self.assertTrue(result["ok"])
        self.assertTrue(result["pending"])
        self.assertIsNone(result["publication_commit"])
        # Manifesto e espelho concordam nos campos de conteúdo.
        manifest = _load(tmp / "manifest.json")
        mirror = _load(tmp / "mirror.json")
        self.assertEqual(len(manifest["entries"]), len(APPEND_TABLES))
        self.assertEqual(len(mirror["entries"]), len(APPEND_TABLES))
        for entry in mirror["entries"]:
            self.assertIsNone(entry["publication_commit"])
        # A memória NÃO é bloqueada: appends continuam.
        self.assertFalse(mem.read_only)
        mem.append_approval(_approval(aid="ap-2"))
        self.assertEqual(mem.count("approvals"), 2)

    def test_pending_commit_retried_on_next_checkpoint(self):
        calls = {"fail_once": True}

        def flaky_git(root, manifest, checkpoint_id):
            if calls["fail_once"]:
                calls["fail_once"] = False
                raise RuntimeError("git indisponível (simulado)")
            return "commit-" + checkpoint_id[:8]

        mem, tmp, _ = make_memory(self, git_fn=flaky_git)
        mem.append_approval(_approval())
        first = mem.checkpoint()
        self.assertTrue(first["pending"])
        mem.append_approval(_approval(aid="ap-2"))
        second = mem.checkpoint()
        self.assertFalse(second["pending"])
        # O commit pendente foi retentado (primeiro da lista).
        mirror = _load(tmp / "mirror.json")
        pubs = {e["checkpoint_id"]: e["publication_commit"]
                for e in mirror["entries"]}
        self.assertIsNotNone(pubs[first["checkpoint_id"]])
        self.assertIsNotNone(pubs[second["checkpoint_id"]])

    def test_mirror_failure_aborts_before_manifest(self):
        mem, tmp, _ = make_memory(self)
        mem.append_approval(_approval())
        # Espelho aponta para um diretório: a escrita falha.
        mem.mirror_path = tmp / "mirror-dir"
        mem.mirror_path.mkdir()
        with self.assertRaises(CheckpointError):
            mem.checkpoint()
        # Nada mudou: manifesto não foi criado.
        self.assertFalse((tmp / "manifest.json").exists())
        self.assertFalse(mem.read_only)

    def test_manifest_failure_rebuilds_from_mirror(self):
        mem, tmp, git_calls = make_memory(self)
        mem.append_approval(_approval())
        original = mem._append_entries
        calls = {"failed": False}

        def flaky_append(path, entries, with_publication):
            # M-13: o passo 4 do checkpoint escreve o manifesto COM
            # publication (with_publication=True) — a falha tem de
            # ser injetada na primeira escrita do manifesto, seja
            # qual for o flag, senão o rebuild nunca é exercitado.
            if (path == mem.manifest_path and not calls["failed"]):
                calls["failed"] = True
                raise OSError("escrita do manifesto falhou (simulado)")
            return original(path, entries, with_publication)

        mem._append_entries = flaky_append
        result = mem.checkpoint()
        # A falha simulada TEM de ter disparado — sem ela o teste
        # passaria sem exercitar o rebuild.
        self.assertTrue(calls["failed"],
                        "a falha simulada não disparou; o rebuild "
                        "não foi exercitado")
        self.assertTrue(result["ok"])
        manifest = _load(tmp / "manifest.json")
        mirror = _load(tmp / "mirror.json")
        self.assertEqual(len(manifest["entries"]), len(APPEND_TABLES))
        self.assertEqual(len(mirror["entries"]), len(APPEND_TABLES))
        for m_entry, r_entry in zip(
                sorted(manifest["entries"], key=lambda e: e["table"]),
                sorted(mirror["entries"], key=lambda e: e["table"])):
            self.assertEqual(m_entry["last_record_hash"],
                             r_entry["last_record_hash"])

    def test_checkpoint_refuses_when_verification_fails(self):
        mem, tmp, _ = make_memory(self)
        mem.append_approval(_approval())
        # Adultera o banco (sem triggers) e tenta checkpointar.
        mem._conn.execute("DROP TRIGGER trg_approvals_no_update")
        mem._conn.execute("UPDATE approvals SET scope='x' WHERE seq=1")
        with self.assertRaises(CheckpointError):
            mem.checkpoint()
        self.assertFalse((tmp / "manifest.json").exists())
        self.assertTrue(mem.read_only)


class TestCheckpointValidationAtlas3(unittest.TestCase):
    """Critério 3 do Atlas (parte): validação dos checkpoints."""

    def test_mirror_ahead_is_recoverable_not_failure(self):
        # I-24 (Wave 2a, NOVO-1): espelho adiante do manifesto continua
        # recuperavel e NAO e falha — mas tambem NAO e mais "ok": o
        # veredito passa a ser "divergente" ("ok" so com zero
        # divergencias). A intencao do teste (recuperavel, nao falha)
        # esta preservada: checkpoint_ok True, memoria nao trava, e
        # repair_manifest_from_mirror() restaura o "ok".
        mem, tmp, _ = make_memory(self)
        mem.append_approval(_approval())
        mem.checkpoint()
        # Manifesto perde uma entrada que o espelho tem.
        manifest = _load(tmp / "manifest.json")
        manifest["entries"] = [e for e in manifest["entries"]
                               if e["table"] != "approvals"]
        (tmp / "manifest.json").write_text(
            json.dumps(manifest), encoding="utf-8")
        report = mem.verify_integrity()
        self.assertEqual(report.verdict, "divergente")
        self.assertTrue(report.checkpoint_ok)
        self.assertTrue(report.chain_ok)
        self.assertFalse(mem.read_only)
        self.assertTrue(any("espelho tem entrada que o manifesto não tem" in m
                            for m in report.mismatches))
        self.assertTrue(mem.repair_manifest_from_mirror())
        self.assertEqual(mem.verify_integrity().verdict, "ok")

    def test_manifest_ahead_is_failure(self):
        mem, tmp, _ = make_memory(self)
        mem.append_approval(_approval())
        mem.checkpoint()
        # Manifesto ganha uma entrada que o espelho não tem.
        manifest = _load(tmp / "manifest.json")
        fake = dict(manifest["entries"][0])
        fake["checkpoint_id"] = "checkpoint-falso"
        fake["last_record_hash"] = "a" * 64
        manifest["entries"].append(fake)
        (tmp / "manifest.json").write_text(
            json.dumps(manifest), encoding="utf-8")
        report = mem.verify_integrity()
        self.assertEqual(report.verdict, "falha")
        self.assertFalse(report.checkpoint_ok)
        self.assertTrue(any("manifesto tem entrada que o espelho não tem" in m
                            for m in report.mismatches))

    def test_checkpoint_point_must_be_in_chain(self):
        mem, tmp, _ = make_memory(self)
        mem.append_approval(_approval(aid="ap-1"))
        mem.checkpoint()
        mem.append_approval(_approval(aid="ap-2"))
        # O ponto do checkpoint (seq=1) continua na cadeia: ok.
        report = mem.verify_integrity()
        self.assertEqual(report.verdict, "ok")
        # Apaga a linha do ponto (sem triggers): o ponto some.
        mem._conn.execute("DROP TRIGGER trg_approvals_no_delete")
        mem._conn.execute("DELETE FROM approvals WHERE seq=1")
        report = mem.verify_integrity()
        self.assertEqual(report.verdict, "falha")


if __name__ == "__main__":
    unittest.main()
