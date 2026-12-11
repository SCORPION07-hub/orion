"""Testes A4 (restauração com escritor externo aberto) — missão de
conclusão da Fase 2.

Antes de A4, ``restore()`` não verificava se outro processo mantinha
o banco aberto: ele renomeava o arquivo vivo e copiava o backup por
cima, enquanto um escritor concorrente continuava escrevendo no
inode antigo (perda/divergência silenciosa).

A correção é um bloqueio de arquivo (flock) no lockfile
``<banco>.lock``: cada Memory detém LOCK_SH durante toda a sua vida;
a restauração exige LOCK_EX e é RECUSADA sem tocar em nada se outro
processo (ou outra Memory) mantém o banco aberto. O comportamento
esperado é falhar de forma segura, nunca corromper ou sobrescrever
silenciosamente.
"""
import multiprocessing as mp
import shutil
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from core.contracts import ApprovalRecord  # noqa: E402
from core.memory import Memory, RestoreError  # noqa: E402

NOW = datetime(2026, 12, 6, 12, 0, tzinfo=timezone.utc)
TEST_TMP_BASE = Path.home() / "workspace" / ".orion-test-tmp"
TEST_TMP_BASE.mkdir(parents=True, exist_ok=True)


def _approval(aid="ap-1"):
    return ApprovalRecord(
        approval_id=aid, scope="fase", requested_by="Kaua",
        decided_by="Atlas", decision="aprovado", decided_at=NOW,
        evidence_refs=("doc",))


def _external_writer(db, manifest, mirror, ready, stop, write_rows,
                     wrote=None, progress=None):
    """Processo externo: abre o banco, fica com ele aberto e, se
    pedido, escreve linhas periodicamente até `stop`. O progresso
    é publicado em `wrote` e sinalizado em `progress` (Condition):
    o pai espera pela condição, nunca por `sleep`."""
    mem = Memory(db, project_root=Path(db).parent,
                 manifest_path=manifest, mirror_path=mirror,
                 git_commit_fn=lambda r, m, c: "commit-" + c[:8])
    n = 0
    try:
        ready.set()
        while not stop.is_set():
            if write_rows:
                mem.append_approval(_approval(aid=f"ext-{n}"))
                n += 1
                if wrote is not None:
                    wrote.value = n
                if progress is not None:
                    with progress:
                        progress.notify_all()
            # Ritmo + parada pronta: espera no evento `stop`
            # (acorda na hora quando o pai pede parada).
            stop.wait(0.05)
    finally:
        mem.close()


def _external_writer_in_transaction(db, manifest, mirror, ready, stop,
                                    in_tx=None):
    """Processo externo: abre o banco e segura uma transação de
    escrita aberta por alguns segundos. Sinaliza `in_tx` quando a
    transação está aberta (o pai espera pelo evento)."""
    mem = Memory(db, project_root=Path(db).parent,
                 manifest_path=manifest, mirror_path=mirror,
                 git_commit_fn=lambda r, m, c: "commit-" + c[:8])
    try:
        ready.set()
        with mem.transaction():
            mem.append_approval(_approval(aid="ext-tx"))
            if in_tx is not None:
                in_tx.set()
            # Segura a transação aberta enquanto o principal tenta
            # restaurar (a recusa vem pelo lockfile, não pelo SQLite).
            stop.wait(timeout=10)
    finally:
        mem.close()


def _make_memory(tmp):
    return Memory(str(tmp / "mem.sqlite"), project_root=tmp,
                  manifest_path=tmp / "manifest.json",
                  mirror_path=tmp / "mirror.json",
                  git_commit_fn=lambda r, m, c: "commit-" + c[:8])


class TestRestoreConcurrent(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(dir=TEST_TMP_BASE))
        self.addCleanup(lambda: shutil.rmtree(self.tmp, ignore_errors=True))
        self.mem = _make_memory(self.tmp)
        self.addCleanup(self.mem.close)
        for i in range(3):
            self.mem.append_approval(_approval(aid=f"ap-{i}"))
        self.mem.checkpoint()
        self.backup = self.mem.backup()

    def _assert_live_intact(self, n_approvals=3):
        self.assertEqual(
            self.mem.verify_integrity(persist=False).verdict, "ok")
        self.assertEqual(self.mem.count("approvals"), n_approvals)
        self.assertEqual(list(self.tmp.glob("*.suspect-*.sqlite")), [])
        restores = self.tmp / "docs" / "memory_restores.md"
        if restores.exists():
            self.assertNotIn(self.backup.name,
                             restores.read_text(encoding="utf-8"))

    def test_restore_refused_with_external_writer_open(self):
        ready, stop = mp.Event(), mp.Event()
        proc = mp.Process(
            target=_external_writer,
            args=(str(self.tmp / "mem.sqlite"),
                  str(self.tmp / "manifest.json"),
                  str(self.tmp / "mirror.json"),
                  ready, stop, False))
        proc.start()
        self.addCleanup(lambda: (stop.set(), proc.join(timeout=20)))
        self.assertTrue(ready.wait(timeout=10), "escritor não abriu")
        # Recusada, sem tocar em nada.
        with self.assertRaises(RestoreError) as ctx:
            self.mem.restore(self.backup, reason="com escritor aberto")
        self.assertIn("outro processo", str(ctx.exception))
        self._assert_live_intact()
        # A Memory recusada continua utilizável (a conexão não foi
        # fechada pela tentativa recusada).
        self.mem.append_approval(_approval(aid="ap-depois"))
        self.assertEqual(self.mem.count("approvals"), 4)
        # Recuperação: escritor fecha, a restauração funciona.
        stop.set()
        proc.join(timeout=20)
        result = self.mem.restore(self.backup, reason="após fechar")
        self.assertTrue(result["ok"])
        self.assertEqual(self.mem.count("approvals"), 3)

    def test_restore_refused_with_external_writer_writing(self):
        ready, stop = mp.Event(), mp.Event()
        wrote = mp.Value("i", 0)
        progress = mp.Condition()
        proc = mp.Process(
            target=_external_writer,
            args=(str(self.tmp / "mem.sqlite"),
                  str(self.tmp / "manifest.json"),
                  str(self.tmp / "mirror.json"),
                  ready, stop, True, wrote, progress))
        proc.start()
        self.addCleanup(lambda: (stop.set(), proc.join(timeout=20)))
        self.assertTrue(ready.wait(timeout=10))
        # Espera o escritor escrever algumas linhas (Condition,
        # com prazo que falha o teste — nunca `sleep` fixo).
        with progress:
            wrote_some = progress.wait_for(lambda: wrote.value >= 3,
                                           timeout=10)
        self.assertTrue(wrote_some, "o escritor não escreveu")
        with self.assertRaises(RestoreError):
            self.mem.restore(self.backup, reason="escritor escrevendo")
        # O banco vivo não foi tocado pela tentativa recusada — mas
        # o escritor pode ter acrescentado linhas depois; o que vale
        # é que a integridade continua ok e nenhum suspeito surgiu.
        self.assertEqual(
            self.mem.verify_integrity(persist=False).verdict, "ok")
        self.assertEqual(list(self.tmp.glob("*.suspect-*.sqlite")), [])
        stop.set()
        proc.join(timeout=20)

    def test_restore_refused_with_writer_in_open_transaction(self):
        ready, stop = mp.Event(), mp.Event()
        in_tx = mp.Event()
        proc = mp.Process(
            target=_external_writer_in_transaction,
            args=(str(self.tmp / "mem.sqlite"),
                  str(self.tmp / "manifest.json"),
                  str(self.tmp / "mirror.json"),
                  ready, stop, in_tx))
        proc.start()
        self.addCleanup(lambda: (stop.set(), proc.join(timeout=20)))
        self.assertTrue(ready.wait(timeout=10))
        # Espera a transação estar aberta (evento sinalizado de
        # dentro da transação — nunca `sleep` fixo).
        self.assertTrue(in_tx.wait(timeout=10),
                        "a transação não abriu")
        with self.assertRaises(RestoreError):
            self.mem.restore(self.backup, reason="transação aberta")
        self._assert_live_intact()
        stop.set()
        proc.join(timeout=20)

    def test_restore_refused_with_second_memory_same_process(self):
        other = _make_memory(self.tmp)
        self.addCleanup(other.close)
        with self.assertRaises(RestoreError):
            self.mem.restore(self.backup, reason="segunda Memory aberta")
        self._assert_live_intact()
        other.close()
        result = self.mem.restore(self.backup, reason="após fechar")
        self.assertTrue(result["ok"])


if __name__ == "__main__":
    unittest.main()
