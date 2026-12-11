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
    guard_experimento,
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


class TestGuardExperimento(unittest.TestCase):
    """G1 / I-25 (P-11): o gate de experimento, sem exceção.

    ``guard_experimento`` é a imposição do escopo ``experimento``
    no caminho de gravação: sem ApprovalRecord aprovado com o
    escopo exato E o vínculo à hipótese, a gravação é recusada
    (fail-closed) e a tentativa negada é registrada. A fiação
    deste gate em ``learning/lab.py::run_experiment`` e
    ``learning/engine.py::learn()`` é trabalho dos donos desses
    arquivos (W2-C / W2-B) — ver a docstring do gate.
    """

    def setUp(self):
        self.mem, self.tmp = make_memory(self)
        self.hyp = "b1b91b0a-95af-445f-9b27-e1b5af426758"

    def test_sem_aprovacao_recusado_e_negacao_registrada(self):
        with self.assertRaises(PermissionError) as ctx:
            guard_experimento(self.mem, "Kaua",
                              hypothesis_id=self.hyp)
        self.assertIn("experimento", str(ctx.exception))
        rows = self.mem.fetch_all("approvals")
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["scope"], "experimento")
        self.assertEqual(rows[0]["decision"], "rejeitado")
        self.assertEqual(rows[0]["decided_by"], "governanca")

    def test_com_aprovacao_vinculada_permite(self):
        authorize(self.mem, "experimento", "Kaua", "Atlas",
                  evidence_refs=("pre-registro",),
                  action_id=f"experimento:{self.hyp}")
        self.assertTrue(guard_experimento(
            self.mem, "Kaua", hypothesis_id=self.hyp))

    def test_aprovacao_de_outra_hipotese_nao_autoriza(self):
        authorize(self.mem, "experimento", "Kaua", "Atlas",
                  evidence_refs=("pre-registro",),
                  action_id="experimento:outra-hipotese")
        with self.assertRaises(PermissionError):
            guard_experimento(self.mem, "Kaua",
                              hypothesis_id=self.hyp)

    def test_aprovacao_generica_sem_vinculo_nao_autoriza(self):
        # Aprovação de escopo "experimento" sem action_id: não
        # autoriza nenhuma hipótese (fail-closed; o vínculo é
        # obrigatório quando a hipótese é declarada).
        authorize(self.mem, "experimento", "Kaua", "Atlas",
                  evidence_refs=("pre-registro",))
        with self.assertRaises(PermissionError):
            guard_experimento(self.mem, "Kaua",
                              hypothesis_id=self.hyp)

    def test_aprovacao_rejeitada_nao_autoriza(self):
        authorize(self.mem, "experimento", "Kaua", "Atlas",
                  decision="rejeitado",
                  action_id=f"experimento:{self.hyp}")
        with self.assertRaises(PermissionError):
            guard_experimento(self.mem, "Kaua",
                              hypothesis_id=self.hyp)

    def test_aprovacao_de_fase_nao_autoriza_experimento(self):
        # Não-transitividade (P-11): aprovar a fase não autoriza
        # gravar experimento.
        authorize(self.mem, "fase", "Kaua", "Atlas",
                  evidence_refs=("Fase 3",), phase_id="Fase 3")
        with self.assertRaises(PermissionError):
            guard_experimento(self.mem, "Kaua",
                              hypothesis_id=self.hyp)

    def test_sem_hipotese_exige_so_o_escopo(self):
        # Pré-checagem fraca (como guard_abertura_holdout sem
        # candidato): sem hipótese declarada, só o escopo é
        # verificado. O caminho de gravação sempre declara a
        # hipótese — esta forma nunca autoriza uma gravação.
        authorize(self.mem, "experimento", "Kaua", "Atlas",
                  evidence_refs=("pre-registro",))
        self.assertTrue(guard_experimento(self.mem, "Kaua"))
        with self.assertRaises(PermissionError):
            guard_experimento(self.mem, "Kaua",
                              hypothesis_id=self.hyp)


if __name__ == "__main__":
    unittest.main()
