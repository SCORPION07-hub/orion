"""Testes das correções I2/I3 (Atlas, 07/12/2026).

I2 — aprovação vinculada à ação exata e de uso único:
- ``ApprovalRecord.action_id`` (ex.: "nova_versao:trend_rsi:v1.0.0").
- O consumo é registrado em ``approval_consumptions`` (append-only,
  encadeado por hash), dentro da mesma transação da ação autorizada.

I3 — ``phase_id`` explícito com igualdade exata:
- ``guard_fase`` casa ``phase_id == phase``; "Fase 2" não autoriza
  "Fase 20" nem "pré-Fase 2". O antigo ``evidence_contains``
  (substring) foi removido.

Os 10 testes obrigatórios do documento de autorização estão aqui
(test_01 a test_10), mais testes de apoio do mecanismo.
"""
import shutil
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from core.contracts import StrategyVersion  # noqa: E402
from core.governance import authorize, guard_fase, require  # noqa: E402
from core.library import change_state, register_version  # noqa: E402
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


def _version(name="trend_rsi", version="v1.0.0"):
    return StrategyVersion(
        strategy_name=name, version=version, rule_text="r",
        parameters={"ema_fast": 9}, required_indicators=("ema9",),
        signal_fn="strategies.trend_rsi.generate_signals",
        warm_up_lookback=21, git_commit="abc", created_at=NOW)


def _approve_nova_versao(mem, name="trend_rsi", version="v1.0.0"):
    return authorize(mem, "nova_versao", "Kaua", "Atlas",
                     evidence_refs=("doc",), decided_at=NOW,
                     action_id=f"nova_versao:{name}:{version}")


def _approve_mudanca(mem, name="trend_rsi", version="v1.0.0",
                     new_state="VALIDADA"):
    return authorize(mem, "mudanca_estado_estrategia", "Kaua", "Atlas",
                     evidence_refs=("doc",), decided_at=NOW,
                     action_id=(f"mudanca_estado_estrategia:{name}:"
                                f"{version}:{new_state}"))


class TestI2I3Atlas(unittest.TestCase):
    def setUp(self):
        self.mem, self.tmp = make_memory(self)

    # 1. Aprovação válida autoriza a ação correspondente.
    def test_01_valid_approval_authorizes_matching_action(self):
        approval = _approve_nova_versao(self.mem)
        event = register_version(self.mem, _version(), "NOVA", approval,
                                 decided_at=NOW)
        self.assertEqual(event.new_state, "NOVA")
        self.assertEqual(event.approval_id, approval)
        # O consumo ficou registrado e é auditável.
        self.assertTrue(self.mem.is_approval_consumed(approval))
        rows = self.mem.fetch_all("approval_consumptions")
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["approval_id"], approval)
        self.assertEqual(rows[0]["consumed_by"],
                         "nova_versao:trend_rsi:v1.0.0")

    # 2. A mesma aprovação não autoriza uma segunda ação.
    def test_02_same_approval_does_not_authorize_second_action(self):
        approval = _approve_nova_versao(self.mem)
        register_version(self.mem, _version(), "NOVA", approval,
                         decided_at=NOW)
        with self.assertRaises(ValueError):
            register_version(self.mem, _version("macd"), "NOVA", approval,
                             decided_at=NOW)
        self.assertIsNone(
            self.mem.get_strategy_version("macd", "v1.0.0"))

    # 3. Aprovação de uma ação não autoriza outra ação do mesmo escopo.
    def test_03_approval_for_one_action_does_not_authorize_another(self):
        approval = _approve_nova_versao(self.mem, "trend_rsi", "v1.0.0")
        with self.assertRaises(ValueError) as ctx:
            register_version(self.mem, _version("macd"), "NOVA", approval,
                             decided_at=NOW)
        self.assertIn("não está vinculado à ação", str(ctx.exception))
        self.assertIsNone(
            self.mem.get_strategy_version("macd", "v1.0.0"))
        # A aprovação recusada NÃO foi consumida: a ação que ela
        # autoriza de fato continua possível.
        self.assertFalse(self.mem.is_approval_consumed(approval))
        register_version(self.mem, _version(), "NOVA", approval,
                         decided_at=NOW)
        self.assertIsNotNone(
            self.mem.get_strategy_version("trend_rsi", "v1.0.0"))

    # 4. Aprovação consumida não pode ser reutilizada.
    def test_04_consumed_approval_cannot_be_reused(self):
        approval = _approve_nova_versao(self.mem)
        register_version(self.mem, _version(), "NOVA", approval,
                         decided_at=NOW)
        self.assertTrue(self.mem.is_approval_consumed(approval))
        with self.assertRaises(ValueError) as ctx:
            self.mem.consume_approval(
                approval, consumed_by="nova_versao:trend_rsi:v1.0.0")
        self.assertIn("já foi consumido", str(ctx.exception))
        self.assertEqual(self.mem.count("approval_consumptions"), 1)

    # 5. Fase 2 não corresponde a Fase 20.
    def test_05_fase_2_does_not_match_fase_20(self):
        authorize(self.mem, "fase", "Kaua", "Atlas",
                  evidence_refs=("Fase 2",), decided_at=NOW,
                  phase_id="Fase 2")
        self.assertTrue(guard_fase(self.mem, "Fase 2", "Kaua"))
        with self.assertRaises(PermissionError):
            guard_fase(self.mem, "Fase 20", "Kaua")

    # 6. Fase 2 não corresponde a pré-Fase 2.
    def test_06_fase_2_does_not_match_pre_fase_2(self):
        authorize(self.mem, "fase", "Kaua", "Atlas",
                  evidence_refs=("Fase 2",), decided_at=NOW,
                  phase_id="Fase 2")
        with self.assertRaises(PermissionError):
            guard_fase(self.mem, "pré-Fase 2", "Kaua")

    # 7. Aprovação antiga sem phase_id não autoriza operação nova.
    def test_07_legacy_approval_without_phase_id_does_not_authorize(self):
        # Sem phase_id: o guard recusa (é o caso das 3 aprovações da
        # semente no banco real).
        authorize(self.mem, "fase", "Kaua", "Atlas",
                  evidence_refs=("Fase 2",), decided_at=NOW)
        with self.assertRaises(PermissionError):
            guard_fase(self.mem, "Fase 2", "Kaua")
        # Sem action_id: o registro de versão recusa.
        approval = authorize(self.mem, "nova_versao", "Kaua", "Atlas",
                             evidence_refs=("doc",), decided_at=NOW)
        with self.assertRaises(ValueError):
            register_version(self.mem, _version(), "NOVA", approval,
                             decided_at=NOW)

    # 8. Tentativas negadas ficam registradas sem corromper a memória.
    def test_08_denied_attempts_recorded_without_corruption(self):
        authorize(self.mem, "fase", "Kaua", "Atlas",
                  evidence_refs=("Fase 2",), decided_at=NOW,
                  phase_id="Fase 2")
        with self.assertRaises(PermissionError):
            guard_fase(self.mem, "Fase 20", "Kaua")
        rows = self.mem.fetch_all("approvals")
        denied = [r for r in rows if r["decision"] == "rejeitado"]
        self.assertEqual(len(denied), 1)
        self.assertEqual(denied[0]["scope"], "fase")
        self.assertEqual(denied[0]["decided_by"], "governanca")
        report = self.mem.verify_integrity(persist=False)
        self.assertEqual(report.verdict, "ok")

    # 9. Integridade da cadeia de hashes permanece válida.
    def test_09_hash_chain_stays_valid(self):
        approval = _approve_nova_versao(self.mem)
        register_version(self.mem, _version(), "EM INVESTIGACAO",
                         approval, decided_at=NOW)
        change = _approve_mudanca(self.mem, new_state="VALIDADA")
        change_state(self.mem, "trend_rsi", "v1.0.0", "VALIDADA",
                     change, decided_at=NOW)
        authorize(self.mem, "fase", "Kaua", "Atlas",
                  evidence_refs=("Fase 2",), decided_at=NOW,
                  phase_id="Fase 2")
        report = self.mem.verify_integrity(persist=False)
        self.assertEqual(report.verdict, "ok")
        self.assertEqual(report.chain_ok, True)
        self.assertEqual(report.checkpoint_ok, True)
        self.assertEqual(report.mismatches, ())
        # A tabela de consumo entrou na verificação (não é invisível).
        self.assertIn("approval_consumptions", report.tables)
        self.assertEqual(self.mem.count("approval_consumptions"), 2)

    # 10. Os testes existentes continuam passando: coberto pela
    # suíte completa (389 + novos); aqui, o comportamento antigo de
    # escopo continua valendo — aprovar um escopo não autoriza outro.
    def test_10_scope_non_transitivity_preserved(self):
        authorize(self.mem, "fase", "Kaua", "Atlas",
                  evidence_refs=("Fase 2",), decided_at=NOW,
                  phase_id="Fase 2")
        self.assertTrue(require(self.mem, "fase", "trabalho da Fase 2",
                                "Kaua", phase_id="Fase 2"))
        with self.assertRaises(PermissionError):
            require(self.mem, "operacao_real", "operacao real", "Kaua")


class TestI2I3Mechanics(unittest.TestCase):
    def setUp(self):
        self.mem, self.tmp = make_memory(self)

    def test_consumption_is_atomic_with_failed_action(self):
        """Duplicata não gasta a aprovação (checagem antes do consumo)."""
        approval = _approve_nova_versao(self.mem)
        register_version(self.mem, _version(), "NOVA", approval,
                         decided_at=NOW)
        approval2 = _approve_nova_versao(self.mem)
        with self.assertRaises(ValueError):
            register_version(self.mem, _version(), "NOVA", approval2,
                             decided_at=NOW)
        self.assertFalse(self.mem.is_approval_consumed(approval2))

    def test_invalid_transition_does_not_consume(self):
        approval = _approve_nova_versao(self.mem)
        register_version(self.mem, _version(), "EM INVESTIGACAO",
                         approval, decided_at=NOW)
        change = _approve_mudanca(self.mem, new_state="NOVA")
        with self.assertRaises(ValueError):
            change_state(self.mem, "trend_rsi", "v1.0.0", "NOVA",
                         change, decided_at=NOW)
        self.assertFalse(self.mem.is_approval_consumed(change))

    def test_change_state_consumes_its_approval(self):
        approval = _approve_nova_versao(self.mem)
        register_version(self.mem, _version(), "EM INVESTIGACAO",
                         approval, decided_at=NOW)
        change = _approve_mudanca(self.mem, new_state="VALIDADA")
        change_state(self.mem, "trend_rsi", "v1.0.0", "VALIDADA",
                     change, decided_at=NOW)
        self.assertTrue(self.mem.is_approval_consumed(change))
        # A mesma aprovação não serve para outra transição.
        change2 = _approve_mudanca(self.mem, new_state="EM MONITORAMENTO")
        change_state(self.mem, "trend_rsi", "v1.0.0", "EM MONITORAMENTO",
                     change2, decided_at=NOW)
        with self.assertRaises(ValueError):
            change_state(self.mem, "trend_rsi", "v1.0.0", "VALIDADA",
                         change, decided_at=NOW)

    def test_approval_round_trip_preserves_bindings(self):
        approval = authorize(self.mem, "nova_versao", "Kaua", "Atlas",
                             evidence_refs=("doc",), decided_at=NOW,
                             action_id="nova_versao:trend_rsi:v1.0.0",
                             phase_id="Fase 2")
        stored = self.mem.get_approval(approval)
        self.assertEqual(stored.action_id, "nova_versao:trend_rsi:v1.0.0")
        self.assertEqual(stored.phase_id, "Fase 2")
        self.assertEqual(stored.evidence_refs, ("doc",))

    def test_has_approval_with_action_id(self):
        _approve_nova_versao(self.mem)
        self.assertTrue(
            self.mem.has_approval(
                "nova_versao", action_id="nova_versao:trend_rsi:v1.0.0"))
        self.assertFalse(
            self.mem.has_approval(
                "nova_versao", action_id="nova_versao:macd:v1.0.0"))
        # Sem filtro, o escopo basta (compatibilidade dos guards de
        # escopo único, ex.: ativacao_risco).
        self.assertTrue(self.mem.has_approval("nova_versao"))


if __name__ == "__main__":
    unittest.main()
