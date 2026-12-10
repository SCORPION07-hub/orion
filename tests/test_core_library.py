"""Testes da biblioteca de estratégias (Fase 2, §4).

Critério 5 do Atlas (parte): nenhuma alteração automática de
estratégia — toda mudança de estado exige ApprovalRecord com o
escopo exato; o registro inicial é um ato atômico (versão +
primeiro evento) coberto por um único ApprovalRecord
``nova_versao``.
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
from core.governance import authorize  # noqa: E402
from core.library import (  # noqa: E402
    change_state,
    current_state,
    get_version,
    list_versions,
    register_version,
)
from core.memory import Memory  # noqa: E402
from scripts.seed_library import seed  # noqa: E402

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


def _approve(mem, scope, action_id=None):
    return authorize(mem, scope, "Kaua", "Atlas",
                     evidence_refs=("doc",), decided_at=NOW,
                     action_id=action_id)


class TestRegisterVersion(unittest.TestCase):
    def setUp(self):
        self.mem, self.tmp = make_memory(self)

    def test_register_creates_version_and_first_event_atomically(self):
        approval = _approve(self.mem, "nova_versao",
                            "nova_versao:trend_rsi:v1.0.0")
        event = register_version(self.mem, _version(), "NOVA", approval,
                                 decided_at=NOW)
        self.assertEqual(event.old_state, None)
        self.assertEqual(event.new_state, "NOVA")
        self.assertEqual(event.approval_id, approval)
        self.assertEqual(event.state_id, 1)
        self.assertEqual(current_state(self.mem, "trend_rsi", "v1.0.0"),
                         "NOVA")
        self.assertEqual(self.mem.count("strategy_versions"), 1)
        self.assertEqual(self.mem.count("strategy_states"), 1)

    def test_register_duplicate_refused(self):
        approval = _approve(self.mem, "nova_versao",
                            "nova_versao:trend_rsi:v1.0.0")
        register_version(self.mem, _version(), "NOVA", approval,
                         decided_at=NOW)
        approval2 = _approve(self.mem, "nova_versao",
                             "nova_versao:trend_rsi:v1.0.0")
        with self.assertRaises(ValueError):
            register_version(self.mem, _version(), "NOVA", approval2,
                             decided_at=NOW)
        self.assertEqual(self.mem.count("strategy_versions"), 1)

    def test_register_requires_nova_versao_scope(self):
        approval = _approve(self.mem, "mudanca_estado_estrategia",
                            "nova_versao:trend_rsi:v1.0.0")
        with self.assertRaises(ValueError):
            register_version(self.mem, _version(), "NOVA", approval,
                             decided_at=NOW)
        self.assertEqual(self.mem.count("strategy_versions"), 0)
        self.assertEqual(self.mem.count("strategy_states"), 0)

    def test_register_requires_approved_approval(self):
        approval = authorize(self.mem, "nova_versao", "Kaua", "Atlas",
                             decision="rejeitado", decided_at=NOW,
                             action_id="nova_versao:trend_rsi:v1.0.0")
        with self.assertRaises(ValueError):
            register_version(self.mem, _version(), "NOVA", approval,
                             decided_at=NOW)

    def test_register_atomic_on_failure(self):
        """Se o evento falhar, a versão também não persiste (§4.4)."""
        approval = _approve(self.mem, "nova_versao",
                            "nova_versao:trend_rsi:v1.0.0")
        # Estado inicial inválido: nada é persistido.
        with self.assertRaises(ValueError):
            register_version(self.mem, _version(), "ESTADO_INVALIDO",
                             approval, decided_at=NOW)
        self.assertEqual(self.mem.count("strategy_versions"), 0)
        self.assertEqual(self.mem.count("strategy_states"), 0)
        # I2: a falha aconteceu ANTES do consumo — a aprovação não
        # foi gasta.
        self.assertFalse(self.mem.is_approval_consumed(approval))
        self.assertEqual(self.mem.count("approval_consumptions"), 0)


class TestChangeState(unittest.TestCase):
    def setUp(self):
        self.mem, self.tmp = make_memory(self)
        approval = _approve(self.mem, "nova_versao",
                            "nova_versao:trend_rsi:v1.0.0")
        register_version(self.mem, _version(), "EM INVESTIGACAO",
                         approval, decided_at=NOW)

    def _approve_change(self, new_state):
        return _approve(
            self.mem, "mudanca_estado_estrategia",
            f"mudanca_estado_estrategia:trend_rsi:v1.0.0:{new_state}")

    def test_valid_transition(self):
        event = change_state(self.mem, "trend_rsi", "v1.0.0", "VALIDADA",
                             self._approve_change("VALIDADA"),
                             decided_at=NOW)
        self.assertEqual(event.old_state, "EM INVESTIGACAO")
        self.assertEqual(event.new_state, "VALIDADA")
        self.assertEqual(current_state(self.mem, "trend_rsi", "v1.0.0"),
                         "VALIDADA")

    def test_invalid_transition_refused(self):
        with self.assertRaises(ValueError):
            change_state(self.mem, "trend_rsi", "v1.0.0", "NOVA",
                         self._approve_change("NOVA"), decided_at=NOW)
        self.assertEqual(current_state(self.mem, "trend_rsi", "v1.0.0"),
                         "EM INVESTIGACAO")

    def test_reprovada_is_final(self):
        change_state(self.mem, "trend_rsi", "v1.0.0", "REPROVADA",
                     self._approve_change("REPROVADA"), decided_at=NOW)
        with self.assertRaises(ValueError):
            change_state(self.mem, "trend_rsi", "v1.0.0", "VALIDADA",
                         self._approve_change("VALIDADA"), decided_at=NOW)

    def test_change_requires_mudanca_estado_scope(self):
        approval = _approve(
            self.mem, "nova_versao",
            "mudanca_estado_estrategia:trend_rsi:v1.0.0:VALIDADA")
        with self.assertRaises(ValueError):
            change_state(self.mem, "trend_rsi", "v1.0.0", "VALIDADA",
                         approval, decided_at=NOW)

    def test_change_unknown_version_refused(self):
        with self.assertRaises(ValueError):
            change_state(self.mem, "inexistente", "v1.0.0", "VALIDADA",
                         self._approve_change("VALIDADA"), decided_at=NOW)

    def test_state_derived_from_max_seq_not_max_id(self):
        """§3.4 (4ª revisão): o estado é o new_state do evento de
        MAIOR seq — nunca de maior id."""
        change_state(self.mem, "trend_rsi", "v1.0.0", "VALIDADA",
                     self._approve_change("VALIDADA"), decided_at=NOW)
        # Embaralha os ids por SQL direto (a cadeia quebra, mas a
        # consulta de estado não depende dela): o evento de seq=2
        # fica com id=2 e o de seq=1 fica com id=9.
        self.mem._conn.execute("DROP TRIGGER trg_strategy_states_no_update")
        self.mem._conn.execute(
            "UPDATE strategy_states SET id=9 WHERE seq=1")
        self.assertEqual(current_state(self.mem, "trend_rsi", "v1.0.0"),
                         "VALIDADA")

    def test_list_versions_filters_by_derived_state(self):
        approval = _approve(self.mem, "nova_versao",
                            "nova_versao:macd:v1.0.0")
        register_version(self.mem, _version("macd"), "REPROVADA",
                         approval, decided_at=NOW)
        self.assertEqual(
            [v.strategy_name for v in
             list_versions(self.mem, state="REPROVADA")],
            ["macd"])
        self.assertEqual(
            [v.strategy_name for v in
             list_versions(self.mem, state="EM INVESTIGACAO")],
            ["trend_rsi"])
        self.assertIsNotNone(get_version(self.mem, "macd", "v1.0.0"))
        self.assertIsNone(get_version(self.mem, "macd", "v9.9.9"))


class TestSeed(unittest.TestCase):
    def setUp(self):
        self.mem, self.tmp = make_memory(self)

    def test_seed_registers_three_strategies(self):
        created, report = seed(self.mem, git_commit="abc123")
        self.assertEqual(len(created), 3)
        self.assertEqual(report.verdict, "ok")
        self.assertEqual(
            current_state(self.mem, "trend_rsi", "v1.0.0"), "REPROVADA")
        self.assertEqual(
            current_state(self.mem, "macd", "v1.0.0"), "EM INVESTIGACAO")
        self.assertEqual(
            current_state(self.mem, "trend_rsi_breakout", "v2.0.0"),
            "REPROVADA")
        trend = get_version(self.mem, "trend_rsi", "v1.0.0")
        self.assertEqual(trend.signal_fn,
                         "strategies.trend_rsi.generate_signals")
        self.assertEqual(trend.parameters["ema_fast"], 9)
        self.assertEqual(trend.git_commit, "abc123")
        breakout = get_version(self.mem, "trend_rsi_breakout", "v2.0.0")
        self.assertEqual(breakout.parameters["donchian_period"], 20)
        macd = get_version(self.mem, "macd", "v1.0.0")
        self.assertEqual(macd.warm_up_lookback, 26)

    def test_seed_is_idempotent(self):
        seed(self.mem, git_commit="abc123")
        created, _ = seed(self.mem, git_commit="abc123")
        self.assertEqual(created, [])
        self.assertEqual(self.mem.count("strategy_versions"), 3)
        self.assertEqual(self.mem.count("strategy_states"), 3)


if __name__ == "__main__":
    unittest.main()
