"""Testes da governança por escopo (Fase 2, §1.4 e §2.7).

Critério 5 do Atlas: nenhuma alteração automática de estratégia
ou operação real — toda ação sensível exige ApprovalRecord com o
escopo exato; sem ele, a ação é recusada com PermissionError e a
tentativa negada é registrada.
"""
import shutil
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from core.governance import (  # noqa: E402
    SCOPES,
    authorize,
    guard_abertura_holdout,
    guard_ativacao_risco,
    guard_fase,
    guard_operacao_real,
    require,
)
from core.memory import Memory  # noqa: E402

NOW = datetime(2026, 12, 6, 12, 0, tzinfo=timezone.utc)


def make_memory(testcase):
    tmp = Path(tempfile.mkdtemp())
    testcase.addCleanup(lambda: shutil.rmtree(tmp, ignore_errors=True))
    mem = Memory(tmp / "mem.sqlite", project_root=tmp,
                 manifest_path=tmp / "manifest.json",
                 mirror_path=tmp / "mirror.json",
                 git_commit_fn=lambda r, m, c: "commit-" + c[:8])
    testcase.addCleanup(mem.close)
    return mem, tmp


class TestGovernanceAtlas5(unittest.TestCase):
    def setUp(self):
        self.mem, self.tmp = make_memory(self)

    def test_require_without_approval_raises(self):
        with self.assertRaises(PermissionError) as ctx:
            require(self.mem, "operacao_real", "operacao real", "Kaua")
        self.assertIn("operacao_real", str(ctx.exception))

    def test_denied_attempt_is_recorded(self):
        with self.assertRaises(PermissionError):
            require(self.mem, "abertura_holdout",
                    "abertura do holdout", "Kaua")
        rows = self.mem.fetch_all("approvals")
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["scope"], "abertura_holdout")
        self.assertEqual(rows[0]["decision"], "rejeitado")
        self.assertEqual(rows[0]["decided_by"], "governanca")

    def test_require_with_approval_allows(self):
        authorize(self.mem, "operacao_real", "Kaua", "Atlas",
                  evidence_refs=("ordem-1",))
        self.assertTrue(require(self.mem, "operacao_real",
                                "operacao real", "Kaua"))

    def test_non_transitivity(self):
        """Aprovar uma fase NÃO autoriza operar, holdout ou risco."""
        authorize(self.mem, "fase", "Kaua", "Atlas",
                  evidence_refs=("Fase 2",), phase_id="Fase 2")
        self.assertTrue(require(self.mem, "fase", "trabalho da Fase 2",
                                "Kaua", phase_id="Fase 2"))
        for scope, action in (
                ("operacao_real", "operacao real"),
                ("abertura_holdout", "abertura do holdout"),
                ("ativacao_risco", "ativacao do modulo risk")):
            with self.subTest(scope=scope):
                with self.assertRaises(PermissionError):
                    require(self.mem, scope, action, "Kaua")

    def test_fase_approval_needs_matching_phase(self):
        """I3: a fase é casada por igualdade exata do phase_id."""
        authorize(self.mem, "fase", "Kaua", "Atlas",
                  evidence_refs=("Fase 1",), phase_id="Fase 1")
        self.assertFalse(
            self.mem.has_approval("fase", phase_id="Fase 2"))
        self.assertTrue(
            self.mem.has_approval("fase", phase_id="Fase 1"))

    def test_rejected_approval_does_not_authorize(self):
        authorize(self.mem, "experimento", "Kaua", "Atlas",
                  decision="rejeitado")
        with self.assertRaises(PermissionError):
            require(self.mem, "experimento", "experimento", "Kaua")

    def test_unknown_scope_raises(self):
        with self.assertRaises(ValueError):
            authorize(self.mem, "escopo_inventado", "Kaua", "Atlas")
        with self.assertRaises(ValueError):
            require(self.mem, "escopo_inventado", "x", "Kaua")

    def test_guards(self):
        for guard, scope in (
                (guard_operacao_real, "operacao_real"),
                (guard_abertura_holdout, "abertura_holdout"),
                (guard_ativacao_risco, "ativacao_risco")):
            with self.subTest(scope=scope):
                with self.assertRaises(PermissionError):
                    guard(self.mem, "Kaua")
        authorize(self.mem, "ativacao_risco", "Kaua", "Atlas")
        self.assertTrue(guard_ativacao_risco(self.mem, "Kaua"))
        with self.assertRaises(PermissionError):
            guard_operacao_real(self.mem, "Kaua")

    def test_guard_fase(self):
        authorize(self.mem, "fase", "Kaua", "Atlas",
                  evidence_refs=("Fase 2",), phase_id="Fase 2")
        self.assertTrue(guard_fase(self.mem, "Fase 2", "Kaua"))
        with self.assertRaises(PermissionError):
            guard_fase(self.mem, "Fase 3", "Kaua")

    def test_all_scopes_defined(self):
        self.assertEqual(set(SCOPES), {
            "fase", "mudanca_estado_estrategia", "nova_versao",
            "mudanca_estado_hipotese", "experimento", "abertura_holdout",
            "ativacao_risco", "operacao_real"})


if __name__ == "__main__":
    unittest.main()
