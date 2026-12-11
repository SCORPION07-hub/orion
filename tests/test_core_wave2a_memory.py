"""Testes Wave 2a — core/memory.py (B-10, I-24, I-26, I-50, I-49, B-12).

Red-green: cada teste aqui foi escrito ANTES da correcao e deve
falhar no codigo original (B-10 destroi o banco vivo; I-24 da "ok"
com mismatches; I-50 nao tem indices; B-12 nao tem mecanismo).

Regras: tudo em /tmp, nunca no banco real; backup/restore so sobre
copias; nenhum acesso a storage/history_4y/ (holdout).
"""
import hashlib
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

from core.contracts import ApprovalRecord, LearningRecord  # noqa: E402
from core.memory import Memory, RestoreError  # noqa: E402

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


def _learning(lid, statement="afirmacao original", confidence="media"):
    return LearningRecord(
        learning_id=lid, title="Aprendizado ficticio",
        statement=statement, evidence_refs=("ev-1",),
        confidence=confidence, created_at=NOW)


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _seed(mem, n=3):
    for i in range(n):
        mem.append_approval(_approval(aid=f"ap-{i}"))
    mem.checkpoint()


# ---------------------------------------------------------------------------
# B-10 — restore verifica o backup ANTES de copia-lo sobre o banco vivo
# ---------------------------------------------------------------------------

class TestRestoreVerifyBeforeCopy(unittest.TestCase):
    def setUp(self):
        self.mem, self.tmp = make_memory(self)

    def test_tampered_backup_refused_and_live_db_intact(self):
        """B-10: backup corrompido -> recusa SEM tocar no banco vivo."""
        _seed(self.mem)
        backup = self.mem.backup()
        live_hash_before = _sha256(self.tmp / "mem.sqlite")
        # Adultera a COPIA do backup (nunca o banco vivo).
        conn = sqlite3.connect(str(backup))
        conn.execute("DROP TRIGGER trg_approvals_no_update")
        conn.execute("UPDATE approvals SET scope='x' WHERE seq=1")
        conn.commit()
        conn.close()
        with self.assertRaises(RestoreError):
            self.mem.restore(backup, reason="backup adulterado")
        # O banco vivo fica intacto: hash, contagem, integridade e uso.
        self.assertEqual(_sha256(self.tmp / "mem.sqlite"),
                         live_hash_before)
        self.assertEqual(self.mem.count("approvals"), 3)
        self.assertEqual(
            self.mem.verify_integrity(persist=False).verdict, "ok")
        self.assertFalse(self.mem.read_only)
        self.mem.append_approval(_approval(aid="ap-9"))
        self.assertEqual(self.mem.count("approvals"), 4)

    def test_garbage_backup_file_refused_and_live_db_intact(self):
        """B-10: arquivo que nem e SQLite -> recusa sem tocar no vivo."""
        _seed(self.mem)
        fake = self.tmp / "orion_memory_fake.sqlite"
        fake.write_bytes(b"isto nao e um banco sqlite")
        fake.with_suffix(".checkpoint.json").write_text(json.dumps({
            "backup_id": fake.name, "created_at": "2026-12-10T00:00:00Z",
            "phase_snapshot": False, "checkpoint_id": None,
            "integrity_report_id": None, "tables": {}}), encoding="utf-8")
        live_hash_before = _sha256(self.tmp / "mem.sqlite")
        with self.assertRaises(RestoreError):
            self.mem.restore(fake, reason="arquivo lixo")
        self.assertEqual(_sha256(self.tmp / "mem.sqlite"),
                         live_hash_before)
        self.assertEqual(self.mem.count("approvals"), 3)
        self.assertEqual(
            self.mem.verify_integrity(persist=False).verdict, "ok")

    def test_valid_restore_still_works(self):
        """B-10 nao quebra o caminho feliz: restore valido funciona."""
        _seed(self.mem)
        backup = self.mem.backup()
        self.mem._conn.execute("DROP TRIGGER trg_approvals_no_update")
        self.mem._conn.execute(
            "UPDATE approvals SET scope='x' WHERE seq=1")
        self.assertEqual(self.mem.verify_integrity().verdict, "falha")
        result = self.mem.restore(backup, reason="teste de restauracao")
        self.assertTrue(result["ok"])
        self.assertEqual(self.mem.count("approvals"), 3)
        self.assertEqual(self.mem.verify_integrity().verdict, "ok")
        self.assertFalse(self.mem.read_only)


# ---------------------------------------------------------------------------
# I-24 — "ok" so com zero divergencias (NOVO-1)
# ---------------------------------------------------------------------------

class TestVerifyIntegrityVerdict(unittest.TestCase):
    def setUp(self):
        self.mem, self.tmp = make_memory(self)

    def test_clean_db_is_ok(self):
        _seed(self.mem)
        report = self.mem.verify_integrity(persist=False)
        self.assertEqual(report.verdict, "ok")
        self.assertEqual(report.mismatches, ())

    def test_mirror_ahead_of_manifest_is_divergente_not_ok(self):
        """NOVO-1: espelho adiante do manifesto -> 'divergente', nao 'ok'.

        A cadeia esta integra (nao e falha, nao trava a memoria), mas
        o veredito nao pode ser 'ok' com 16 mismatches.
        """
        _seed(self.mem)
        # Manifesto "perdido"/desatualizado: espelho tem entradas que
        # o manifesto nao tem (reproducao do cenario do NOVO-1).
        (self.tmp / "manifest.json").write_text(
            json.dumps({"entries": []}), encoding="utf-8")
        report = self.mem.verify_integrity(persist=False)
        self.assertTrue(len(report.mismatches) > 0)
        self.assertEqual(report.verdict, "divergente")
        self.assertTrue(report.chain_ok)
        self.assertFalse(self.mem.read_only)

    def test_manifest_ahead_of_mirror_is_falha(self):
        """Manifesto com entrada que o espelho nao tem: adulteracao."""
        _seed(self.mem)
        manifest = json.loads(
            (self.tmp / "manifest.json").read_text(encoding="utf-8"))
        ghost = dict(manifest["entries"][0])
        ghost["table"] = "approvals"
        ghost["last_record_hash"] = "f" * 64
        ghost["rows"] = 99
        manifest["entries"].append(ghost)
        (self.tmp / "manifest.json").write_text(
            json.dumps(manifest), encoding="utf-8")
        report = self.mem.verify_integrity(persist=False)
        self.assertEqual(report.verdict, "falha")
        self.assertTrue(self.mem.read_only)

    def test_chain_break_is_falha(self):
        _seed(self.mem)
        self.mem._conn.execute("DROP TRIGGER trg_approvals_no_update")
        self.mem._conn.execute(
            "UPDATE approvals SET scope='x' WHERE seq=1")
        report = self.mem.verify_integrity(persist=False)
        self.assertEqual(report.verdict, "falha")
        self.assertFalse(report.chain_ok)

    def test_repair_manifest_from_mirror_restores_ok(self):
        """A divergencia recuperavel tem saida explicita e auditavel."""
        _seed(self.mem)
        (self.tmp / "manifest.json").write_text(
            json.dumps({"entries": []}), encoding="utf-8")
        self.assertEqual(
            self.mem.verify_integrity(persist=False).verdict,
            "divergente")
        repaired = self.mem.repair_manifest_from_mirror()
        self.assertTrue(repaired)
        report = self.mem.verify_integrity(persist=False)
        self.assertEqual(report.verdict, "ok")
        self.assertEqual(report.mismatches, ())

    def test_checkpoint_refuses_divergente(self):
        """Checkpoint exige 'ok': nao se checkpointa sobre divergencia."""
        from core.memory import CheckpointError
        _seed(self.mem)
        (self.tmp / "manifest.json").write_text(
            json.dumps({"entries": []}), encoding="utf-8")
        with self.assertRaises(CheckpointError):
            self.mem.checkpoint()


# ---------------------------------------------------------------------------
# I-26 — backup + restore reais, exercidos de verdade (A3/A4)
# ---------------------------------------------------------------------------

class TestBackupRestoreRoundTrip(unittest.TestCase):
    def test_backup_restore_round_trip_on_tmp_copies(self):
        """I-26: backup via API + restore numa copia /tmp + contagens."""
        mem, tmp = make_memory(self)
        _seed(mem)
        mem.append_learning(_learning("l-1"))
        mem.append_learning(_learning("l-2", confidence="alta"))
        before = {t: mem.count(t) for t in
                  ("approvals", "learnings", "contexts")}
        self.assertEqual(before["approvals"], 3)
        self.assertEqual(before["learnings"], 2)
        backup = mem.backup()
        self.assertTrue(backup.exists())
        self.assertTrue(
            backup.with_suffix(".checkpoint.json").exists())
        report = mem._verify_backup_copy(backup)
        self.assertEqual(report.verdict, "ok")
        # Restaura sobre uma COPIA do banco vivo, nunca sobre o vivo.
        live_copy = tmp / "live_copy.sqlite"
        shutil.copy2(tmp / "mem.sqlite", live_copy)
        for suffix in ("-wal", "-shm"):
            src = Path(str(tmp / "mem.sqlite") + suffix)
            if src.exists():
                shutil.copy2(src, Path(str(live_copy) + suffix))
        mem2 = Memory(live_copy, project_root=tmp,
                      manifest_path=tmp / "manifest.json",
                      mirror_path=tmp / "mirror.json",
                      git_commit_fn=lambda r, m, c: "commit-" + c[:8])
        self.addCleanup(mem2.close)
        result = mem2.restore(backup, reason="exercicio I-26")
        self.assertTrue(result["ok"])
        after = {t: mem2.count(t) for t in
                 ("approvals", "learnings", "contexts")}
        self.assertEqual(after, before)
        self.assertEqual(mem2.verify_integrity().verdict, "ok")
        # Conteudo de negocio identico ao backup (linha a linha).
        backup_conn = sqlite3.connect(f"file:{backup}?mode=ro", uri=True)
        backup_conn.row_factory = sqlite3.Row
        try:
            for table in ("approvals", "learnings"):
                orig = [dict(r) for r in backup_conn.execute(
                    f"SELECT * FROM {table} ORDER BY seq ASC")]
                rest = mem2.fetch_all(table)
                self.assertEqual(rest, orig)
        finally:
            backup_conn.close()


# ---------------------------------------------------------------------------
# I-50 — indices para as consultas sem indice alem de PK/seq
# ---------------------------------------------------------------------------

EXPECTED_INDEXES = {
    "contexts": "idx_contexts_symbol_timeframe_version_asof",
    "approvals": "idx_approvals_scope_decision",
    "strategy_states": "idx_strategy_states_name_version_seq",
    "hypothesis_states": "idx_hypothesis_states_hypothesis_seq",
    "family_ledger": "idx_family_ledger_window_seq",
}


class TestIndexes(unittest.TestCase):
    def setUp(self):
        self.mem, self.tmp = make_memory(self)

    def test_indexes_exist(self):
        for table, index in EXPECTED_INDEXES.items():
            indexes = [r["name"] for r in self.mem._conn.execute(
                f"PRAGMA index_list({table})")]
            self.assertIn(index, indexes,
                          f"indice {index} ausente em {table}")

    def test_lookups_use_index_search_not_scan(self):
        """Os lookups passam a SEARCH (indice) em vez de SCAN."""
        queries = [
            ("SELECT as_of FROM contexts WHERE symbol='BTC' AND "
             "timeframe='1h' AND features_version='ctx-v1'"),
            ("SELECT evidence_refs_json FROM approvals WHERE scope='s' "
             "AND decision='aprovado'"),
            ("SELECT * FROM strategy_states WHERE strategy_name='x' AND "
             "version='v' ORDER BY seq ASC"),
            ("SELECT new_state FROM strategy_states WHERE "
             "strategy_name='x' AND version='v' ORDER BY seq DESC LIMIT 1"),
            ("SELECT * FROM hypothesis_states WHERE hypothesis_id='h' "
             "ORDER BY seq ASC"),
            ("SELECT * FROM family_ledger WHERE window_id='w' "
             "ORDER BY seq DESC LIMIT 1"),
        ]
        for query in queries:
            plan = " ".join(
                " ".join(str(v) for v in tuple(r))
                for r in self.mem._conn.execute(
                    "EXPLAIN QUERY PLAN " + query))
            self.assertIn("SEARCH", plan, f"sem SEARCH: {query} -> {plan}")
            self.assertNotIn("SCAN", plan,
                             f"ainda SCAN: {query} -> {plan}")


# ---------------------------------------------------------------------------
# I-49 — gargalo em _append: cache de ponta por transacao
# ---------------------------------------------------------------------------

class TestAppendTipCache(unittest.TestCase):
    def test_batched_appends_keep_chain_valid(self):
        """Lote em 1 transacao: seq/hash encadeados, cadeia integra."""
        from core.contracts import MarketContext
        mem, tmp = make_memory(self)
        base = datetime(2026, 1, 1, tzinfo=timezone.utc)
        from datetime import timedelta
        with mem.transaction():
            for i in range(300):
                mem.append_context(MarketContext(
                    context_id=f"ctx-{i:04d}", symbol="BTC",
                    timeframe="1h", as_of=base + timedelta(hours=i),
                    regime="tendencia", adx14=30.0, realized_vol_20=0.02,
                    volume_ratio=1.1, warm_up_rows=250,
                    features_version="ctx-v1"))
        self.assertEqual(mem.count("contexts"), 300)
        report = mem.verify_integrity(persist=False)
        self.assertEqual(report.verdict, "ok")
        self.assertEqual(report.mismatches, ())
        # seq consecutiva 1..300 e prev_hash encadeado.
        rows = mem.fetch_all("contexts")
        self.assertEqual([r["seq"] for r in rows], list(range(1, 301)))
        for prev, cur in zip(rows, rows[1:]):
            self.assertEqual(cur["prev_hash"], prev["record_hash"])

    def test_tip_cache_invalidated_on_commit(self):
        """Apos o COMMIT o cache esvazia: proximo append rele a ponta."""
        mem, tmp = make_memory(self)
        mem.append_approval(_approval())
        self.assertEqual(getattr(mem, "_tip_cache", {}), {})

    def test_append_after_restore_chains_correctly(self):
        """Cache invalidado no restore: appends pos-restore encadeiam."""
        mem, tmp = make_memory(self)
        _seed(mem)
        backup = mem.backup()
        mem.append_approval(_approval(aid="ap-9"))
        result = mem.restore(backup, reason="teste cache pos-restore")
        self.assertTrue(result["ok"])
        mem.append_approval(_approval(aid="ap-10"))
        report = mem.verify_integrity(persist=False)
        self.assertEqual(report.verdict, "ok")
        self.assertEqual(mem.count("approvals"), 4)


# ---------------------------------------------------------------------------
# B-12 — mecanismo generico de correcao de aprendizados
# ---------------------------------------------------------------------------

class TestCorrectLearning(unittest.TestCase):
    def setUp(self):
        self.mem, self.tmp = make_memory(self)
        self.mem.append_learning(_learning(
            "l-orig", statement="BTC sempre sobe as 11h", confidence="alta"))

    def test_correct_learning_appends_new_record_with_link(self):
        """B-12: correcao e append-only, com vinculo errata_de:."""
        corrected = _learning(
            "l-errata-1",
            statement="Errata: BTC nem sempre sobe as 11h (sem evidencia)",
            confidence="baixa")
        new_id = self.mem.correct_learning("l-orig", corrected)
        self.assertEqual(new_id, "l-errata-1")
        # Original intacto (nunca reescrito).
        original = self.mem.get_row("learnings", "learning_id", "l-orig")
        self.assertEqual(original["statement"], "BTC sempre sobe as 11h")
        self.assertEqual(original["confidence"], "alta")
        # Correcao gravada, com o vinculo.
        row = self.mem.get_row("learnings", "learning_id", "l-errata-1")
        self.assertIsNotNone(row)
        self.assertIn("errata_de:l-orig", row["evidence_refs_json"])
        self.assertEqual(self.mem.count("learnings"), 2)
        self.assertEqual(
            self.mem.verify_integrity(persist=False).verdict, "ok")

    def test_second_correction_is_refused(self):
        """B-12: idempotente — a 2a execucao e recusada."""
        self.mem.correct_learning(
            "l-orig", _learning("l-errata-1", statement="Errata 1"))
        with self.assertRaises(ValueError):
            self.mem.correct_learning(
                "l-orig", _learning("l-errata-2", statement="Errata 2"))
        self.assertEqual(self.mem.count("learnings"), 2)

    def test_correct_unknown_learning_is_refused(self):
        with self.assertRaises(ValueError):
            self.mem.correct_learning(
                "l-inexistente", _learning("l-errata-1"))
        self.assertEqual(self.mem.count("learnings"), 1)

    def test_correct_with_same_id_is_refused(self):
        """O id da correcao nao pode ser o do original (colisao de PK)."""
        with self.assertRaises(ValueError):
            self.mem.correct_learning(
                "l-orig", _learning("l-orig", statement="Errata"))
        self.assertEqual(self.mem.count("learnings"), 1)

    def test_errata_of_lists_corrections(self):
        self.mem.correct_learning(
            "l-orig", _learning("l-errata-1", statement="Errata 1"))
        erratas = self.mem.errata_of("l-orig")
        self.assertEqual(len(erratas), 1)
        self.assertEqual(erratas[0]["learning_id"], "l-errata-1")
        self.assertEqual(self.mem.errata_of("l-inexistente"), [])


# ---------------------------------------------------------------------------
# P-30 — evidence_class persistido em learnings (migracao sem reescrita)
# ---------------------------------------------------------------------------

class TestEvidenceClassPersistence(unittest.TestCase):
    def test_append_learning_persists_evidence_class(self):
        """P-30: gravar com evidence_class e ler de volta."""
        mem, tmp = make_memory(self)
        mem.append_learning(_learning(
            "l-1", confidence="media"))
        mem.append_learning(LearningRecord(
            learning_id="l-2", title="Aprendizado ficticio",
            statement="hipotese refutada pelo IC",
            evidence_refs=("ev-1",), confidence="baixa",
            created_at=NOW, evidence_class="negativa"))
        row = mem.get_row("learnings", "learning_id", "l-2")
        self.assertEqual(row["evidence_class"], "negativa")
        self.assertEqual(
            mem.verify_integrity(persist=False).verdict, "ok")

    def test_append_learning_without_class_stores_null(self):
        """Legado sem o campo continua valido (NULL = nao classificado)."""
        mem, tmp = make_memory(self)
        mem.append_learning(_learning("l-1"))
        row = mem.get_row("learnings", "learning_id", "l-1")
        self.assertIsNone(row["evidence_class"])
        self.assertEqual(
            mem.verify_integrity(persist=False).verdict, "ok")

    def test_legacy_row_still_verifies_after_migration(self):
        """Linha escrita ANTES da coluna existir continua integra.

        Simula o banco legado: tabela learnings sem a coluna e hash
        calculado sem ela. Ao abrir, a migracao adiciona a coluna
        (NULL) sem reescrever a linha — a cadeia tem de continuar ok.
        """
        from core.contracts import canonical_json
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(lambda: shutil.rmtree(tmp, ignore_errors=True))
        db_path = tmp / "legacy.sqlite"
        conn = sqlite3.connect(str(db_path))
        conn.execute("""
            CREATE TABLE learnings (
                seq INTEGER NOT NULL UNIQUE,
                learning_id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                statement TEXT NOT NULL,
                evidence_refs_json TEXT NOT NULL,
                confidence TEXT NOT NULL,
                record_hash TEXT NOT NULL,
                prev_hash TEXT NOT NULL,
                created_at TEXT NOT NULL
            )""")
        fields = {
            "learning_id": "l-legado",
            "title": "Aprendizado ficticio",
            "statement": "afirmacao antiga",
            "evidence_refs_json": canonical_json(("ev-1",)),
            "confidence": "media",
            "seq": 1,
            "prev_hash": "0" * 64,
            "created_at": "2026-12-06T12:00:00Z",
        }
        record_hash = hashlib.sha256(
            canonical_json(fields).encode("utf-8")).hexdigest()
        conn.execute(
            "INSERT INTO learnings "
            "(seq, learning_id, title, statement, evidence_refs_json, "
            "confidence, record_hash, prev_hash, created_at) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (fields["seq"], fields["learning_id"], fields["title"],
             fields["statement"], fields["evidence_refs_json"],
             fields["confidence"], record_hash, fields["prev_hash"],
             fields["created_at"]))
        conn.commit()
        conn.close()
        # Abrir com o codigo novo: migracao adiciona a coluna.
        mem = Memory(db_path, project_root=tmp,
                     manifest_path=tmp / "manifest.json",
                     mirror_path=tmp / "mirror.json",
                     git_commit_fn=lambda r, m, c: "commit-" + c[:8])
        self.addCleanup(mem.close)
        cols = [r["name"] for r in mem._conn.execute(
            "PRAGMA table_info(learnings)")]
        self.assertIn("evidence_class", cols)
        row = mem.get_row("learnings", "learning_id", "l-legado")
        self.assertIsNone(row["evidence_class"])
        self.assertEqual(row["statement"], "afirmacao antiga")
        report = mem.verify_integrity(persist=False)
        self.assertEqual(report.verdict, "ok")
        self.assertEqual(report.mismatches, ())
        # Novos appends depois da migracao continuam encadeando.
        mem.append_learning(_learning("l-novo"))
        self.assertEqual(
            mem.verify_integrity(persist=False).verdict, "ok")

    def test_evidence_class_is_hash_covered_when_set(self):
        """Com classe definida, adulterar a classe quebra a cadeia.

        A classe entra no hash quando nao e NULL (so o NULL legado /
        nao classificado fica fora do hash — e a unica forma de a
        migracao nao reescrever o passado).
        """
        mem, tmp = make_memory(self)
        mem.append_learning(LearningRecord(
            learning_id="l-1", title="Aprendizado ficticio",
            statement="s", evidence_refs=("ev-1",), confidence="baixa",
            created_at=NOW, evidence_class="negativa"))
        mem._conn.execute("DROP TRIGGER trg_learnings_no_update")
        mem._conn.execute(
            "UPDATE learnings SET evidence_class='positiva' "
            "WHERE learning_id='l-1'")
        report = mem.verify_integrity(persist=False)
        self.assertEqual(report.verdict, "falha")

    def test_correct_learning_keeps_evidence_class(self):
        """B-12 + P-30: a correcao carrega a classe do registro novo."""
        mem, tmp = make_memory(self)
        mem.append_learning(_learning("l-orig"))
        mem.correct_learning("l-orig", LearningRecord(
            learning_id="l-errata-1", title="Aprendizado ficticio",
            statement="Errata", evidence_refs=("ev-1",),
            confidence="baixa", created_at=NOW,
            evidence_class="negativa"))
        row = mem.get_row("learnings", "learning_id", "l-errata-1")
        self.assertEqual(row["evidence_class"], "negativa")
        self.assertEqual(
            mem.verify_integrity(persist=False).verdict, "ok")


if __name__ == "__main__":
    unittest.main()
