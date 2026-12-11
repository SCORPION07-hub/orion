"""Testes Wave 3/4 — infra/docs/higiene (W34-INFRA).

Cada classe cobre um item do inventário, com o teste escrito antes
do fix (red-green). Todos usam bancos sintéticos em /tmp — nunca o
banco real e nunca o holdout.
"""
import ast
import json
import os
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest import mock

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from core.contracts import (  # noqa: E402
    ApprovalRecord,
    _FrozenContract,
    _freeze_value,
    canonical_json,
)
from core.memory import APPEND_TABLES, Memory  # noqa: E402

NOW = datetime(2026, 12, 6, 12, 0, tzinfo=timezone.utc)


def make_memory(testcase, git_fn=None):
    """Memory temporária, com git falso (nunca toca no repositório)."""
    tmp = Path(tempfile.mkdtemp())
    testcase.addCleanup(lambda: shutil.rmtree(tmp, ignore_errors=True))

    def fake_git(root, manifest, checkpoint_id):
        return "commit-" + checkpoint_id[:8]

    mem = Memory(tmp / "mem.sqlite", project_root=tmp,
                 manifest_path=tmp / "manifest.json",
                 mirror_path=tmp / "mirror.json",
                 git_commit_fn=git_fn or fake_git)
    testcase.addCleanup(mem.close)
    return mem, tmp


def _approval(aid="ap-1"):
    return ApprovalRecord(
        approval_id=aid, scope="fase", requested_by="Kaua",
        decided_by="Atlas", decision="aprovado", decided_at=NOW,
        evidence_refs=("doc",))


class TestM02FailClosedSemFcntl(unittest.TestCase):
    """M-02: sem fcntl, a guarda A4 falha fechado (levanta erro)
    em vez de retornar em silêncio sem guarda."""

    def test_abrir_memoria_sem_fcntl_levanta_erro(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(lambda: shutil.rmtree(tmp, ignore_errors=True))
        with mock.patch("core.memory._HAS_FCNTL", False):
            with self.assertRaises(RuntimeError):
                Memory(tmp / "mem.sqlite", project_root=tmp,
                       manifest_path=tmp / "manifest.json",
                       mirror_path=tmp / "mirror.json",
                       git_commit_fn=lambda r, m, c: "commit-x")

    def test_try_exclusive_lock_sem_fcntl_levanta_erro(self):
        mem, _ = make_memory(self)
        with mock.patch("core.memory._HAS_FCNTL", False):
            with self.assertRaises(RuntimeError):
                mem._try_exclusive_lock()


class TestM03TriggersEModeloDeAmeaca(unittest.TestCase):
    """M-03: triggers bloqueiam UPDATE/DELETE; modelo de ameaça:
    a barreira vale contra SQL — acesso direto ao arquivo não tem
    barreira em processo (o authorizer é removível pelo próprio
    processo e invisível a outras conexões)."""

    def test_triggers_bloqueiam_update_e_delete_em_todas_as_tabelas(self):
        mem, _ = make_memory(self)
        mem.append_approval(_approval())
        conn = mem._conn
        for table in APPEND_TABLES:
            for trigger in (f"trg_{table}_no_update",
                            f"trg_{table}_no_delete"):
                row = conn.execute(
                    "SELECT COUNT(*) FROM sqlite_master "
                    "WHERE type='trigger' AND name=?", (trigger,)).fetchone()
                self.assertEqual(row[0], 1, f"falta {trigger}")
        with self.assertRaises(sqlite3.IntegrityError):
            conn.execute("UPDATE approvals SET scope='x' WHERE seq=1")
        with self.assertRaises(sqlite3.IntegrityError):
            conn.execute("DELETE FROM approvals WHERE seq=1")
        self.assertEqual(mem.count("approvals"), 1)

    def test_permissoes_restritivas_0600_no_banco_criado(self):
        mem, tmp = make_memory(self)
        mem.append_approval(_approval())
        db = tmp / "mem.sqlite"
        self.assertEqual(oct(db.stat().st_mode & 0o777), "0o600")
        for suffix in ("-wal", "-shm"):
            path = Path(str(db) + suffix)
            if path.exists():
                self.assertEqual(oct(path.stat().st_mode & 0o777), "0o600")

    def test_authorizer_nao_e_barreira_em_processo(self):
        """Prova da inviabilidade (D-X18): o authorizer bloqueia
        via uma conexão, mas o próprio processo o remove e outra
        conexão nem o vê — não protege contra acesso ao arquivo."""
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(lambda: shutil.rmtree(tmp, ignore_errors=True))
        db = tmp / "t.sqlite"
        con = sqlite3.connect(str(db))
        con.execute("CREATE TABLE t (id INTEGER PRIMARY KEY, v TEXT)")
        con.execute("INSERT INTO t VALUES (1, 'a')")
        con.commit()

        def deny_write(action, _p1, _p2, _db, _trig):
            if action in (sqlite3.SQLITE_UPDATE, sqlite3.SQLITE_DELETE):
                return sqlite3.SQLITE_DENY
            return sqlite3.SQLITE_OK

        con.set_authorizer(deny_write)
        with self.assertRaises(sqlite3.DatabaseError):
            con.execute("UPDATE t SET v='b' WHERE id=1")
        # O próprio processo remove a barreira.
        con.set_authorizer(None)
        con.execute("UPDATE t SET v='b' WHERE id=1")
        con.commit()
        self.assertEqual(con.execute("SELECT v FROM t").fetchone()[0], "b")
        # Outra conexão nunca a viu.
        con2 = sqlite3.connect(str(db))
        self.addCleanup(con2.close)
        con2.execute("DELETE FROM t WHERE id=1")
        con2.commit()
        self.assertEqual(con2.execute("SELECT COUNT(*) FROM t")
                         .fetchone()[0], 0)
        con.close()


class TestM13PublicationCommitNoManifesto(unittest.TestCase):
    """M-13: `publication_commit` passa a existir no manifesto
    (fonte única de verdade, junto com o espelho)."""

    def test_checkpoint_escreve_publication_commit_nos_dois(self):
        mem, tmp = make_memory(self)
        mem.append_approval(_approval())
        result = mem.checkpoint()
        manifest = json.loads((tmp / "manifest.json").read_text())
        mirror = json.loads((tmp / "mirror.json").read_text())
        self.assertEqual(len(manifest["entries"]), len(APPEND_TABLES))
        for entry in manifest["entries"]:
            self.assertIn("publication_commit", entry)
            self.assertEqual(entry["publication_commit"],
                             result["publication_commit"])
        for entry in mirror["entries"]:
            self.assertEqual(entry["publication_commit"],
                             result["publication_commit"])
        self.assertEqual(mem.verify_integrity().verdict, "ok")

    def test_manifesto_sem_publication_commit_e_divergencia_recuperavel(self):
        mem, tmp = make_memory(self)
        mem.append_approval(_approval())
        mem.checkpoint()
        manifest = json.loads((tmp / "manifest.json").read_text())
        for entry in manifest["entries"]:
            entry["publication_commit"] = None
        (tmp / "manifest.json").write_text(json.dumps(manifest))
        report = mem.verify_integrity(persist=False)
        self.assertEqual(report.verdict, "divergente")
        self.assertTrue(any("publication_commit" in m
                            for m in report.mismatches))
        self.assertTrue(mem.repair_manifest_from_mirror())
        manifest = json.loads((tmp / "manifest.json").read_text())
        self.assertTrue(all(e.get("publication_commit")
                            for e in manifest["entries"]))
        self.assertEqual(mem.verify_integrity(persist=False).verdict, "ok")

    def test_verificar_ancora_exige_publication_commit_nos_dois(self):
        mem, tmp = make_memory(self)
        mem.append_approval(_approval())
        mem.checkpoint()
        script = PROJECT_ROOT / "scripts" / "verificar_ancora.py"
        proc = subprocess.run(
            [sys.executable, str(script), str(tmp / "manifest.json"),
             str(tmp / "mirror.json")],
            capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stdout)
        # Manifesto sem o campo (estado antigo, M-13) é divergência.
        manifest = json.loads((tmp / "manifest.json").read_text())
        for entry in manifest["entries"]:
            entry.pop("publication_commit", None)
        (tmp / "manifest.json").write_text(json.dumps(manifest))
        proc = subprocess.run(
            [sys.executable, str(script), str(tmp / "manifest.json"),
             str(tmp / "mirror.json")],
            capture_output=True, text=True)
        self.assertNotEqual(proc.returncode, 0)

    def test_restore_preenche_publication_commit_no_manifesto(self):
        """M-13 (restore): o checkpoint pós-restauração escreve o
        `publication_commit` no manifesto como no espelho — antes
        do fix, o restore preenchia o campo só no espelho e o
        `verify_integrity()` seguinte dava "divergente"."""
        mem, tmp = make_memory(self)
        mem.append_approval(_approval())
        mem.checkpoint()
        backup = mem.backup()
        mem._conn.execute("DROP TRIGGER trg_approvals_no_update")
        mem._conn.execute("UPDATE approvals SET scope='x' WHERE seq=1")
        self.assertEqual(mem.verify_integrity().verdict, "falha")
        result = mem.restore(backup, reason="teste M-13")
        self.assertTrue(result["ok"])
        manifest = json.loads((tmp / "manifest.json").read_text())
        mirror = json.loads((tmp / "mirror.json").read_text())
        man_by_key = {(e["table"], e["last_record_hash"]): e
                      for e in manifest["entries"]}
        for entry in mirror["entries"]:
            key = (entry["table"], entry["last_record_hash"])
            self.assertIn(key, man_by_key)
            self.assertEqual(man_by_key[key].get("publication_commit"),
                             entry.get("publication_commit"))
        self.assertEqual(mem.verify_integrity().verdict, "ok")


class TestM14ClearReadOnlyRegistrado(unittest.TestCase):
    """M-14: `clear_read_only` registra a ação dentro do banco
    (log em `schema_meta`, legível por `read_only_clear_log`)."""

    def test_limpeza_registrada_e_idempotente_quando_ja_liberado(self):
        mem, _ = make_memory(self)
        mem.append_approval(_approval())
        self.assertEqual(mem.read_only_clear_log(), ())
        # Trava o banco por falha de integridade.
        mem._conn.execute("DROP TRIGGER trg_approvals_no_update")
        mem._conn.execute("UPDATE approvals SET scope='x' WHERE seq=1")
        self.assertEqual(mem.verify_integrity(persist=False).verdict,
                         "falha")
        self.assertTrue(mem.read_only)
        mem.clear_read_only()
        self.assertFalse(mem.read_only)
        log = mem.read_only_clear_log()
        self.assertEqual(len(log), 1)
        # Segunda chamada sem trava não registra nada novo.
        mem.clear_read_only()
        self.assertEqual(len(mem.read_only_clear_log()), 1)


class TestM15TokenNoHeader(unittest.TestCase):
    """M-15: o token Brapi vai no header Authorization, nunca na
    query string."""

    def test_token_vai_para_header_e_nao_para_params(self):
        from data import brapi
        fake = mock.Mock()
        fake.status_code = 200
        fake.json.return_value = {"results": [{"historicalDataPrice": [
            {"date": 1700000000, "open": 10.0, "high": 11.0,
             "low": 9.5, "close": 10.5, "volume": 100}]}]}
        with mock.patch.dict(os.environ, {"BRAPI_TOKEN": "tok-teste"}):
            with mock.patch("data.brapi.http.get",
                            return_value=fake) as mock_get:
                brapi.fetch_ohlcv("PETR4")
        kwargs = mock_get.call_args.kwargs
        self.assertNotIn("token", kwargs["params"])
        self.assertEqual(kwargs["headers"]["Authorization"],
                         "Bearer tok-teste")

    def test_sem_token_nao_envia_authorization(self):
        from data import brapi
        fake = mock.Mock()
        fake.status_code = 200
        fake.json.return_value = {"results": [{"historicalDataPrice": [
            {"date": 1700000000, "open": 10.0, "high": 11.0,
             "low": 9.5, "close": 10.5, "volume": 100}]}]}
        with mock.patch.dict(os.environ, {}, clear=True):
            with mock.patch("data.brapi.http.get",
                            return_value=fake) as mock_get:
                brapi.fetch_ohlcv("PETR4")
        headers = mock_get.call_args.kwargs.get("headers") or {}
        self.assertNotIn("Authorization", headers)


class TestM16SetCongelado(unittest.TestCase):
    """M-16: `_freeze_value` congela `set` (vira `frozenset`,
    com elementos congelados) e o JSON canônico o serializa de
    forma determinística."""

    def test_set_vira_frozenset_com_elementos_congelados(self):
        frozen = _freeze_value({1, 2, 3})
        self.assertIsInstance(frozen, frozenset)
        self.assertEqual(frozen, frozenset({1, 2, 3}))
        self.assertEqual(_freeze_value({"a": {1, 2}}),
                         {"a": frozenset({1, 2})})

    def test_json_canonico_de_set_e_deterministico(self):
        self.assertEqual(canonical_json({3, 1, 2}),
                         canonical_json({2, 3, 1}))

    def test_contrato_com_set_congela_e_tem_hash(self):
        from dataclasses import dataclass, field

        @dataclass(frozen=True)
        class ComSet(_FrozenContract):
            nomes: object = field(default_factory=set)

        obj = ComSet(nomes={"b", "a"})
        self.assertIsInstance(obj.nomes, frozenset)
        self.assertEqual(hash(obj), hash(ComSet(nomes={"a", "b"})))
        canonical_json(obj)


class TestM17SemImportsNaoUsados(unittest.TestCase):
    """M-17: checagem AST — nenhum import não usado nos arquivos
    tocados (re-exports de `__init__.py` são intencionais e ficam
    fora desta checagem)."""

    ARQUIVOS = (
        "core/contracts.py",
        "core/library.py",
        "core/memory.py",
        "data/cache.py",
        "data/storage.py",
        "indicators/momentum.py",
        "docs/v2.1/scripts/sim_dependencia.py",
        "scripts/arquivo/collect_history_4y.py",
        "scripts/arquivo/diagnose_macd_1h.py",
        "scripts/arquivo/diagnose_regime.py",
        "scripts/arquivo/primeira_carga_fase3.py",
    )

    def test_nenhum_import_nao_usado_nos_arquivos_tocados(self):
        for rel in self.ARQUIVOS:
            path = PROJECT_ROOT / rel
            tree = ast.parse(path.read_text(encoding="utf-8"))
            imported = {}
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        imported[alias.asname or
                                 alias.name.split(".")[0]] = node.lineno
                elif isinstance(node, ast.ImportFrom):
                    for alias in node.names:
                        imported[alias.asname or alias.name] = node.lineno
            used = {n.id for n in ast.walk(tree)
                    if isinstance(n, ast.Name)}
            used |= {n.value.id for n in ast.walk(tree)
                     if isinstance(n, ast.Attribute)
                     and isinstance(n.value, ast.Name)}
            unused = [(k, v) for k, v in imported.items()
                      if k not in used and k != "annotations"]
            self.assertEqual(unused, [], f"{rel}: imports não usados")


class TestM18CaminhoDoEspelhoConfiguravel(unittest.TestCase):
    """M-18: o caminho do espelho é configurado (env
    `ORION_ANCHOR_MIRROR_PATH`); o default preserva o atual
    (`~/.orion-anchors/memory_checkpoints.json`)."""

    def test_env_var_define_o_espelho(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(lambda: shutil.rmtree(tmp, ignore_errors=True))
        alvo = tmp / "espelho.json"
        with mock.patch.dict(os.environ,
                             {"ORION_ANCHOR_MIRROR_PATH": str(alvo)}):
            mem = Memory(tmp / "mem.sqlite", project_root=tmp,
                         manifest_path=tmp / "manifest.json",
                         git_commit_fn=lambda r, m, c: "commit-x")
            try:
                self.assertEqual(mem.mirror_path, alvo)
            finally:
                mem.close()

    def test_default_preserva_o_caminho_atual(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(lambda: shutil.rmtree(tmp, ignore_errors=True))
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("ORION_ANCHOR_MIRROR_PATH", None)
            mem = Memory(tmp / "mem.sqlite", project_root=tmp,
                         manifest_path=tmp / "manifest.json",
                         git_commit_fn=lambda r, m, c: "commit-x")
            try:
                self.assertEqual(
                    mem.mirror_path,
                    Path.home() / ".orion-anchors"
                    / "memory_checkpoints.json")
            finally:
                mem.close()


class TestM21OneShotsArquivados(unittest.TestCase):
    """M-21: os one-shots executados vivem em `scripts/arquivo/`,
    não em `scripts/`."""

    def test_one_shots_estao_arquivados(self):
        for nome in ("aplicar_erratas_b5.py",
                     "preparar_reclassificacao_exp1_i30.py"):
            self.assertFalse((PROJECT_ROOT / "scripts" / nome).exists(),
                             f"scripts/{nome} ainda existe")
            self.assertTrue(
                (PROJECT_ROOT / "scripts" / "arquivo" / nome).exists(),
                f"scripts/arquivo/{nome} não existe")
        readme = (PROJECT_ROOT / "scripts" / "arquivo"
                  / "README.md").read_text(encoding="utf-8")
        self.assertIn("aplicar_erratas_b5.py", readme)
        self.assertIn("preparar_reclassificacao_exp1_i30.py", readme)


class TestM22SemSleeps(unittest.TestCase):
    """M-22: os testes concorrentes não usam `time.sleep`."""

    def test_nenhum_time_sleep_nos_testes_concorrentes(self):
        for nome in ("test_core_backup_concurrent.py",
                     "test_core_restore_concurrent.py"):
            texto = (PROJECT_ROOT / "tests" / nome).read_text(
                encoding="utf-8")
            self.assertNotIn("time.sleep", texto, nome)


class TestM24VerifyNaoEscrevePorPadrao(unittest.TestCase):
    """M-24: `verify_integrity()` não escreve por padrão
    (`persist=False`); `persist=True` explícito persiste; o
    checkpoint continua persistindo o seu relatório."""

    def test_verify_padrao_nao_persiste(self):
        mem, _ = make_memory(self)
        mem.append_approval(_approval())
        report = mem.verify_integrity()
        self.assertEqual(report.verdict, "ok")
        self.assertEqual(mem.count("integrity_reports"), 0)

    def test_verify_persist_true_persiste(self):
        mem, _ = make_memory(self)
        mem.append_approval(_approval())
        report = mem.verify_integrity(persist=True)
        self.assertEqual(mem.count("integrity_reports"), 1)
        row = mem.fetch_all("integrity_reports")[0]
        self.assertEqual(row["report_id"], report.report_id)

    def test_falha_trava_mesmo_sem_persistir(self):
        mem, _ = make_memory(self)
        mem.append_approval(_approval())
        mem._conn.execute("DROP TRIGGER trg_approvals_no_update")
        mem._conn.execute("UPDATE approvals SET scope='x' WHERE seq=1")
        report = mem.verify_integrity()
        self.assertEqual(report.verdict, "falha")
        self.assertTrue(mem.read_only)

    def test_checkpoint_continua_persistindo_o_relatorio(self):
        mem, _ = make_memory(self)
        mem.append_approval(_approval())
        mem.checkpoint()
        self.assertEqual(mem.count("integrity_reports"), 1)


class TestI72VersoesPinadas(unittest.TestCase):
    """I-72: as versões instaladas conferem com os pins de
    `requirements.txt` (verificação de versões)."""

    def test_versoes_instaladas_conferem_com_os_pins(self):
        import importlib.metadata
        pins = {}
        for line in (PROJECT_ROOT / "requirements.txt").read_text(
                encoding="utf-8").splitlines():
            line = line.strip()
            if "==" in line and not line.startswith("#"):
                nome, versao = line.split("==", 1)
                pins[nome.strip().lower()] = versao.strip()
        for nome in ("numpy", "pandas", "requests"):
            self.assertIn(nome, pins)
            instalada = importlib.metadata.version(nome)
            # A versão instalada pode carregar rótulo local de
            # distribuição (ex.: pandas Debian "2.1.4+dfsg"): compara
            # a versão base (PEP 440), sem o sufixo local.
            base = instalada.split("+", 1)[0]
            self.assertEqual(base, pins[nome],
                             f"{nome}: instalada {instalada} != pin {pins[nome]}")
        # Demais pins: conferem quando instalados neste intérprete.
        # streamlit/plotly são do .venv do painel — só conferem
        # quando o teste roda nele (o python3 do sistema tem um
        # plotly 5.15.0 alheio ao projeto, fora do ambiente
        # canônico do lab).
        extras = ("streamlit", "plotly") if ".venv" in sys.executable else ()
        for nome in extras:
            pin = pins.get(nome)
            if pin is None:
                continue
            try:
                instalada = importlib.metadata.version(nome)
            except importlib.metadata.PackageNotFoundError:
                continue
            self.assertEqual(instalada.split("+", 1)[0], pin,
                             f"{nome}: instalada {instalada} != pin {pin}")


if __name__ == "__main__":
    unittest.main()
