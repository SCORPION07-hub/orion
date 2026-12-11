"""Testes A3 (backup com escrita concorrente) — missão de conclusão
da Fase 2.

A cópia por arquivo (``shutil.copy2``) podia produzir cópia rasgada
se um checkpoint ocorresse durante a leitura — reproduzido antes da
correção: 4 de 8 backups descartados sob escrita concorrente com
WAL grande (``integrity_check`` falhou). A correção usa a API de
backup online do SQLite, que copia de forma consistente mesmo com
escritores concorrentes.

Estes testes usam um processo escritor REAL (multiprocessing), não
um banco parado: o escritor grava sem parar enquanto o processo
principal tira backups. Cada backup precisa: (1) ser criado sem
erro; (2) verificar ``ok`` (cadeia intacta); (3) ser um prefixo
consistente do log (linhas <= total final, sem divergência).
Repetido em 3 condições (carga pequena, carga grande que força
auto-checkpoint do WAL, e lotes em transação).
"""
import json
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
from core.memory import Memory  # noqa: E402

NOW = datetime(2026, 12, 6, 12, 0, tzinfo=timezone.utc)

# /tmp é um tmpfs de 512 MB neste ambiente — os bancos deste teste
# (carga grande + vários backups) não cabem nele. Os diretórios
# temporários vão para o workspace (149 GB livres) e são removidos
# ao fim de cada teste.
TEST_TMP_BASE = Path.home() / "workspace" / ".orion-test-tmp"
TEST_TMP_BASE.mkdir(parents=True, exist_ok=True)


def _writer(db, manifest, mirror, stop, done, payload, batch, target,
            progress=None):
    """Processo escritor: grava aprovações até `stop` ou `target`.

    A escrita é ritmada (1 ms por append) para que os backups do
    processo principal aconteçam DURANTE a escrita, sem deixar o
    banco crescer sem limite (o `target` limita o tamanho final).
    O progresso é publicado em `done` e sinalizado em `progress`
    (Condition): o pai espera pela condição, nunca por `sleep`.
    """
    mem = Memory(db, project_root=Path(db).parent,
                 manifest_path=manifest, mirror_path=mirror,
                 git_commit_fn=lambda r, m, c: "commit-" + c[:8])
    n = 0

    def _publish():
        done.value = n  # publica o progresso (o pai lê em vida)
        if progress is not None:
            with progress:
                progress.notify_all()

    try:
        while not stop.is_set() and n < target:
            if batch > 1:
                with mem.transaction():
                    for _ in range(batch):
                        mem.append_approval(ApprovalRecord(
                            approval_id=f"w-{n}", scope="fase",
                            requested_by="Kaua", decided_by="Atlas",
                            decision="aprovado", decided_at=NOW,
                            evidence_refs=(payload,)))
                        n += 1
                _publish()
                # Ritmo + parada pronta: espera no evento `stop`
                # (acorda na hora quando o pai pede parada), não
                # dorme um tempo fixo.
                stop.wait(0.02)
            else:
                mem.append_approval(ApprovalRecord(
                    approval_id=f"w-{n}", scope="fase",
                    requested_by="Kaua", decided_by="Atlas",
                    decision="aprovado", decided_at=NOW,
                    evidence_refs=(payload,)))
                n += 1
                _publish()
                stop.wait(0.001)
    finally:
        _publish()
        mem.close()


def _make_memory(tmp):
    return Memory(str(tmp / "mem.sqlite"), project_root=tmp,
                  manifest_path=tmp / "manifest.json",
                  mirror_path=tmp / "mirror.json",
                  git_commit_fn=lambda r, m, c: "commit-" + c[:8])


class TestBackupConcurrent(unittest.TestCase):
    def _run_condition(self, payload, batch, n_backups=4, target=2500):
        tmp = Path(tempfile.mkdtemp(dir=TEST_TMP_BASE))
        self.addCleanup(lambda: shutil.rmtree(tmp, ignore_errors=True))
        mem = _make_memory(tmp)
        self.addCleanup(mem.close)
        mem.checkpoint()
        stop, done = mp.Event(), mp.Value("i", 0)
        progress = mp.Condition()
        proc = mp.Process(
            target=_writer,
            args=(str(tmp / "mem.sqlite"), str(tmp / "manifest.json"),
                  str(tmp / "mirror.json"), stop, done, payload, batch,
                  target, progress))
        proc.start()
        self.addCleanup(lambda: (stop.set(), proc.join(timeout=20)))
        # Garante a sobreposição: espera o escritor gravar algumas
        # linhas ANTES do primeiro backup (senão o teste não prova
        # concorrência). O limiar final é baixo de propósito: a
        # contagem exata depende do agendamento, e o que importa é
        # que houve escrita concorrente real. A espera é pela
        # Condition (o escritor sinaliza a cada lote), com prazo
        # que falha o teste — nunca por `sleep` fixo.
        with progress:
            started = progress.wait_for(lambda: done.value >= 5,
                                        timeout=10)
        self.assertTrue(started, "o escritor não começou a escrever")
        paths = []
        try:
            for _ in range(n_backups):
                # Deixa o escritor avançar entre backups, para que
                # os backups capturem estados distintos: espera o
                # progresso avançar pelo menos 25 linhas (ou o
                # escritor terminar). Antes era `sleep(0.1)` — o
                # mesmo avanço, mas medido em linhas escritas, não
                # em tempo de relógio.
                before = done.value
                with progress:
                    progress.wait_for(
                        lambda: done.value >= before + 25
                        or done.value >= target, timeout=10)
                paths.append(mem.backup())
        finally:
            stop.set()
            proc.join(timeout=20)
        self.assertTrue(proc.exitcode == 0, f"escritor falhou: {proc.exitcode}")
        final_total = mem.count("approvals")
        self.assertGreater(done.value, 20,
                           "o escritor quase não escreveu — teste inválido")
        # Cada backup: criado, verificado ok, prefixo consistente.
        seen = set()
        for path in paths:
            self.assertTrue(path.exists())
            seen.add(path.name)
            report = mem._verify_backup_copy(path)
            self.assertEqual(report.verdict, "ok", f"backup {path.name}")
            self.assertEqual(report.mismatches, ())
            sidecar = json.loads(path.with_suffix(
                ".checkpoint.json").read_text(encoding="utf-8"))
            self.assertLessEqual(
                sidecar["tables"]["approvals"]["rows"], final_total,
                "backup com MAIS linhas que o total final — incoerente")
        self.assertEqual(len(seen), n_backups,
                         "backups com o mesmo nome se sobrescreveram")
        # O backup final é restaurável: abre numa Memory nova e verifica.
        reopened = Memory(str(paths[-1]), project_root=tmp,
                          manifest_path=tmp / "manifest2.json",
                          mirror_path=tmp / "mirror2.json",
                          git_commit_fn=lambda r, m, c: "commit-" + c[:8])
        try:
            self.assertEqual(
                reopened.verify_integrity(persist=False).verdict, "ok")
        finally:
            reopened.close()
        return done.value, final_total

    def test_backup_during_small_writes(self):
        self._run_condition(payload="doc", batch=1)

    def test_backup_during_large_writes(self):
        """Carga grande (2 KB por linha): o WAL passa do
        auto-checkpoint — era o caso que rasgava 4/8 backups."""
        self._run_condition(payload="x" * 2000, batch=1)

    def test_backup_during_batched_writes(self):
        self._run_condition(payload="lote-" + "y" * 500, batch=50)


if __name__ == "__main__":
    unittest.main()
