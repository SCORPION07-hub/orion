"""Testes R1 (marcadores reservados) — missão de conclusão da Fase 2.

Problema (Luffy): os marcadores "action:"/"phase:" dentro de
``evidence_refs_json`` podiam colidir com evidências legítimas —
``evidence_refs=("action: relatório de teste",)`` seria interpretado
como vínculo de ação e sumiria do round-trip.

Correção: os prefixos são RESERVADOS. A construção de um
``ApprovalRecord`` rejeita evidências que os usem (com erro
explícito) e rejeita vínculos vazios. A leitura rejeita marcadores
malformados (valor vazio) e conflitantes (dois valores distintos).
Marcadores idênticos repetidos são idempotentes.

Nota de nome: este "R1" é o item R1 da missão de conclusão
(namespace dos marcadores), NÃO o R1 de entradas aleatórias
(``strategies/r1.py``) usado nos experimentos.
"""
import shutil
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from core.contracts import ApprovalRecord  # noqa: E402
from core.governance import authorize  # noqa: E402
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


class TestReservedPrefixes(unittest.TestCase):
    def setUp(self):
        self.mem, self.tmp = make_memory(self)

    def test_collision_action_prefix_rejected(self):
        """A evidência do Luffy: "action: relatório de teste"."""
        with self.assertRaises(ValueError) as ctx:
            authorize(self.mem, "fase", "Kaua", "Atlas",
                      evidence_refs=("action: relatório de teste",),
                      decided_at=NOW)
        self.assertIn("reservado", str(ctx.exception))
        self.assertEqual(self.mem.count("approvals"), 0)

    def test_collision_phase_prefix_rejected(self):
        with self.assertRaises(ValueError) as ctx:
            authorize(self.mem, "fase", "Kaua", "Atlas",
                      evidence_refs=("phase: Fase 2",),
                      decided_at=NOW)
        self.assertIn("reservado", str(ctx.exception))
        self.assertEqual(self.mem.count("approvals"), 0)

    def test_direct_construction_rejects_reserved_evidence(self):
        with self.assertRaises(ValueError):
            ApprovalRecord(
                approval_id="ap-1", scope="fase", requested_by="Kaua",
                decided_by="Atlas", decision="aprovado",
                decided_at=NOW,
                evidence_refs=("phase: qualquer coisa",))

    def test_empty_action_id_rejected(self):
        with self.assertRaises(ValueError):
            authorize(self.mem, "nova_versao", "Kaua", "Atlas",
                      decided_at=NOW, action_id="")
        with self.assertRaises(ValueError):
            authorize(self.mem, "nova_versao", "Kaua", "Atlas",
                      decided_at=NOW, action_id="   ")

    def test_empty_phase_id_rejected(self):
        with self.assertRaises(ValueError):
            authorize(self.mem, "fase", "Kaua", "Atlas",
                      decided_at=NOW, phase_id="")
        with self.assertRaises(ValueError):
            authorize(self.mem, "fase", "Kaua", "Atlas",
                      decided_at=NOW, phase_id="  ")

    def test_legitimate_evidence_preserved_exactly(self):
        """Evidências parecidas, mas sem o prefixo reservado, passam
        intactas pelo round-trip — inclusive as da semente real."""
        refs = ("action", "Action: x", "phase2", "minha action: x",
                "EXP-1: dev -53,64%, PF 0,79",
                "docs/FASE1_DESENHO_TECNICO.md")
        aid = authorize(self.mem, "fase", "Kaua", "Atlas",
                        evidence_refs=refs, decided_at=NOW,
                        phase_id="Fase 2")
        stored = self.mem.get_approval(aid)
        self.assertEqual(stored.evidence_refs, refs)
        self.assertEqual(stored.phase_id, "Fase 2")
        self.assertIsNone(stored.action_id)

    def test_historical_approval_without_markers_round_trips(self):
        """Aprovação legada (sem vínculo) lê exatamente como foi
        escrita: os 3 registros da semente no banco real."""
        aid = authorize(self.mem, "nova_versao", "Kaua", "Atlas",
                        evidence_refs=(
                            "docs/FASE1_DESENHO_TECNICO.md",
                            "EXP-1: dev -53,64%, PF 0,79, 379 trades"),
                        decided_at=NOW)
        stored = self.mem.get_approval(aid)
        self.assertEqual(stored.evidence_refs, (
            "docs/FASE1_DESENHO_TECNICO.md",
            "EXP-1: dev -53,64%, PF 0,79, 379 trades"))
        self.assertIsNone(stored.action_id)
        self.assertIsNone(stored.phase_id)


class TestMalformedStoredMarkers(unittest.TestCase):
    """Marcadores corrompidos numa linha já persistida (escrita
    direta, contornando a validação): a leitura falha fechado."""

    def setUp(self):
        self.mem, self.tmp = make_memory(self)

    def _raw_approval(self, refs):
        self.mem._append("approvals", {
            "approval_id": "ap-raw",
            "scope": "nova_versao",
            "requested_by": "Kaua",
            "decided_by": "Atlas",
            "decision": "aprovado",
            "decided_at": NOW,
            "evidence_refs_json": tuple(refs),
        })

    def test_conflicting_action_markers_rejected_on_read(self):
        self._raw_approval(("action:nova_versao:a:v1.0.0",
                            "action:nova_versao:b:v1.0.0", "doc"))
        with self.assertRaises(ValueError) as ctx:
            self.mem.get_approval("ap-raw")
        self.assertIn("conflitantes", str(ctx.exception))

    def test_conflicting_phase_markers_rejected_on_read(self):
        self._raw_approval(("phase:Fase 2", "phase:Fase 3"))
        with self.assertRaises(ValueError) as ctx:
            self.mem.get_approval("ap-raw")
        self.assertIn("conflitantes", str(ctx.exception))

    def test_empty_marker_rejected_on_read(self):
        self._raw_approval(("action:", "doc"))
        with self.assertRaises(ValueError) as ctx:
            self.mem.get_approval("ap-raw")
        self.assertIn("malformado", str(ctx.exception))
        # Mesmo caso para phase:, com outro approval_id (PK).
        self.mem._append("approvals", {
            "approval_id": "ap-raw-2",
            "scope": "fase",
            "requested_by": "Kaua",
            "decided_by": "Atlas",
            "decision": "aprovado",
            "decided_at": NOW,
            "evidence_refs_json": ("phase:",),
        })
        with self.assertRaises(ValueError):
            self.mem.get_approval("ap-raw-2")

    def test_duplicate_identical_markers_are_idempotent(self):
        self._raw_approval(("action:nova_versao:a:v1.0.0",
                            "action:nova_versao:a:v1.0.0", "doc"))
        stored = self.mem.get_approval("ap-raw")
        self.assertEqual(stored.action_id, "nova_versao:a:v1.0.0")
        self.assertEqual(stored.evidence_refs, ("doc",))


if __name__ == "__main__":
    unittest.main()
