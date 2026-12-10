"""Testes do sistema de evolução — Nível 2 (Fase 3, sub-etapa 3.6).

Critérios da proposta técnica (§9, 3.6; §10, linha 3.6):
- a proposta cita as evidências que a geraram;
- nada é alterado (zero efeitos colaterais fora de ``hypotheses``
  e ``hypothesis_states``);
- a rejeição humana não deixa resíduo (a evolução só propõe:
  nenhuma proposta muda estado de estratégia, cria versão ou
  altera parâmetro).

Bancos temporários com ``tempfile``; as fixtures são
``LearningRecord`` construídos à mão. NUNCA toca em
``storage/memory/orion_memory.sqlite``.
"""
import shutil
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from core.contracts import (  # noqa: E402
    ApprovalRecord,
    LearningRecord,
    StrategyState,
    StrategyVersion,
)
from core.memory import APPEND_TABLES, Memory  # noqa: E402
from learning.evolution import (  # noqa: E402
    describe_proposal,
    propose_from_learnings,
)

NOW = datetime(2026, 12, 7, 12, 0, tzinfo=timezone.utc)


def make_memory(testcase):
    """Memory temporária, com git falso (nunca toca no repositório)."""
    tmp = Path(tempfile.mkdtemp())
    testcase.addCleanup(lambda: shutil.rmtree(tmp, ignore_errors=True))

    def fake_git(root, manifest, checkpoint_id):
        return "commit-" + checkpoint_id[:8]

    mem = Memory(tmp / "mem.sqlite", project_root=tmp,
                 manifest_path=tmp / "manifest.json",
                 mirror_path=tmp / "mirror.json",
                 git_commit_fn=fake_git)
    testcase.addCleanup(mem.close)
    return mem


def _learning(learning_id, title, statement, confidence,
              evidence_refs=("ev-1", "ev-2")):
    return LearningRecord(
        learning_id=learning_id,
        title=title,
        statement=statement,
        evidence_refs=evidence_refs,
        confidence=confidence,
        created_at=NOW,
    )


class TestProposeFromLearnings(unittest.TestCase):
    def setUp(self):
        self.mem = make_memory(self)

    def test_baixa_nao_gera_proposta(self):
        self.mem.append_learning(_learning(
            "l-baixa", "Padrão fraco", "algo acontece às vezes", "baixa"))
        result = propose_from_learnings(self.mem, as_of=NOW)
        self.assertEqual(result, [])
        self.assertEqual(self.mem.count("hypotheses"), 0)
        self.assertEqual(self.mem.count("hypothesis_states"), 0)

    def test_media_e_alta_geram_proposta(self):
        self.mem.append_learning(_learning(
            "l-media", "TrendRSI em consolidação",
            "TrendRSI perde em consolidação", "media"))
        self.mem.append_learning(_learning(
            "l-alta", "MACD em tendência",
            "MACD ganha em tendência", "alta"))
        result = propose_from_learnings(self.mem, as_of=NOW)
        self.assertEqual(len(result), 2)
        self.assertEqual(self.mem.count("hypotheses"), 2)
        self.assertEqual(self.mem.count("hypothesis_states"), 2)
        for hypothesis in result:
            self.assertEqual(hypothesis.origin, "motor")
            self.assertEqual(hypothesis.preregistered_at, NOW)
            self.assertTrue(hypothesis.title.startswith("Investigar: "))
            self.assertEqual(self.mem.current_hypothesis_state(
                hypothesis.hypothesis_id), "proposta")

    def test_priorizacao_alta_antes_de_media(self):
        self.mem.append_learning(_learning(
            "l-media", "Padrão médio", "padrão médio observado", "media"))
        self.mem.append_learning(_learning(
            "l-alta", "Padrão forte", "padrão forte observado", "alta"))
        result = propose_from_learnings(
            self.mem, as_of=NOW, max_proposals=1)
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0].title, "Investigar: Padrão forte")

    def test_max_proposals_respeitado(self):
        for i in range(3):
            self.mem.append_learning(_learning(
                f"l-{i}", f"Padrão {i}", f"padrão {i} observado", "media"))
        result = propose_from_learnings(
            self.mem, as_of=NOW, max_proposals=2)
        self.assertEqual(len(result), 2)
        self.assertEqual(self.mem.count("hypotheses"), 2)

    def test_idempotencia_segunda_chamada_nao_duplica(self):
        self.mem.append_learning(_learning(
            "l-1", "TrendRSI em consolidação",
            "TrendRSI perde em consolidação", "media"))
        first = propose_from_learnings(self.mem, as_of=NOW)
        second = propose_from_learnings(self.mem, as_of=NOW)
        self.assertEqual(len(first), 1)
        self.assertEqual(second, [])
        self.assertEqual(self.mem.count("hypotheses"), 1)
        self.assertEqual(self.mem.count("hypothesis_states"), 1)

    def test_zero_efeitos_colaterais(self):
        # Semeia outras tabelas para provar que nada nelas muda.
        self.mem.append_approval(ApprovalRecord(
            approval_id="ap-1", scope="fase", requested_by="Kaua",
            decided_by="Atlas", decision="aprovado", decided_at=NOW,
            evidence_refs=("doc",)))
        self.mem.append_strategy_version(StrategyVersion(
            strategy_name="trend_rsi", version="v1.0.0", rule_text="r",
            parameters={"ema_fast": 9}, required_indicators=("ema9",),
            signal_fn="strategies.trend_rsi.generate_signals",
            warm_up_lookback=21, git_commit="abc", created_at=NOW))
        self.mem.append_strategy_state(StrategyState(
            state_id=0, strategy_name="trend_rsi", version="v1.0.0",
            old_state=None, new_state="NOVA", approval_id="ap-1",
            decided_at=NOW, created_at=NOW))
        self.mem.append_learning(_learning(
            "l-1", "TrendRSI em consolidação",
            "TrendRSI perde em consolidação", "alta"))
        before = {table: self.mem.count(table) for table in APPEND_TABLES}
        propose_from_learnings(self.mem, as_of=NOW)
        after = {table: self.mem.count(table) for table in APPEND_TABLES}
        for table in APPEND_TABLES:
            if table in ("hypotheses", "hypothesis_states"):
                self.assertEqual(after[table], before[table] + 1, table)
            else:
                self.assertEqual(after[table], before[table], table)
        # Nem o estado da estratégia semeada mudou.
        self.assertEqual(
            self.mem.current_strategy_state("trend_rsi", "v1.0.0"), "NOVA")

    def test_statement_formato_e_criterios(self):
        self.mem.append_learning(_learning(
            "l-1", "TrendRSI em consolidação",
            "TrendRSI perde em consolidação", "media"))
        result = propose_from_learnings(self.mem, as_of=NOW)
        hypothesis = result[0]
        self.assertTrue(
            hypothesis.statement.startswith(
                "Em regime de consolidação, "),
            hypothesis.statement)
        self.assertIn("quando testado em dados não usados", hypothesis.statement)
        self.assertIn("medido por expectância líquida", hypothesis.statement)
        self.assertIn(
            "expectância líquida > 0 com IC 90% do bootstrap com limite "
            "inferior > 0 em segmento de validação",
            hypothesis.approval_criteria)
        self.assertIn("R1 p-valor corrigido (família 2m) < 0,05",
                      hypothesis.approval_criteria)
        self.assertIn("ao menos 30 trades no conjunto avaliado",
                      hypothesis.approval_criteria)
        # Afirmação sobre regime específico: critério por célula.
        self.assertIn(
            "ao menos 30 trades por célula, quando a afirmação for sobre "
            "um regime específico",
            hypothesis.approval_criteria)

    def test_escopo_generico_sem_criterio_por_celula(self):
        self.mem.append_learning(_learning(
            "l-1", "Padrão geral", "padrão geral observado", "media"))
        result = propose_from_learnings(self.mem, as_of=NOW)
        hypothesis = result[0]
        self.assertTrue(
            hypothesis.statement.startswith(
                "Em todo o conjunto avaliado, "),
            hypothesis.statement)
        self.assertNotIn(
            "ao menos 30 trades por célula, quando a afirmação for sobre "
            "um regime específico",
            hypothesis.approval_criteria)

    def test_integridade_e_estado_inicial_recuperavel(self):
        self.mem.append_learning(_learning(
            "l-1", "MACD em tendência",
            "MACD ganha em tendência", "alta"))
        result = propose_from_learnings(self.mem, as_of=NOW)
        hypothesis = result[0]
        report = self.mem.verify_integrity()
        self.assertEqual(report.verdict, "ok")
        self.assertTrue(report.chain_ok)
        events = self.mem.hypothesis_state_events(hypothesis.hypothesis_id)
        self.assertEqual(len(events), 1)
        event = self.mem.get_hypothesis_state_by_id(events[0].state_id)
        self.assertIsNotNone(event)
        self.assertIsNone(event.old_state)
        self.assertEqual(event.new_state, "proposta")
        self.assertIsNone(event.approval_id)
        self.assertEqual(event.decided_at, NOW)

    def test_sem_aprendizados_nao_grava_nada(self):
        result = propose_from_learnings(self.mem, as_of=NOW)
        self.assertEqual(result, [])
        for table in APPEND_TABLES:
            self.assertEqual(self.mem.count(table), 0, table)


class TestDescribeProposal(unittest.TestCase):
    def test_cita_learning_id_confianca_e_evidencias(self):
        learning = _learning(
            "l-42", "TrendRSI em consolidação",
            "TrendRSI perde em consolidação", "alta",
            evidence_refs=("ev-10", "ev-11"))
        # Monta a hipótese à mão: describe_proposal é pura.
        from core.contracts import HypothesisRecord
        hypothesis = HypothesisRecord(
            hypothesis_id="h-1",
            title="Investigar: TrendRSI em consolidação",
            statement="Em regime de consolidação, o padrão observado "
                      "(TrendRSI perde em consolidação) se reproduz "
                      "quando testado em dados não usados na formulação "
                      "do aprendizado, medido por expectância líquida",
            origin="motor",
            preregistered_at=NOW,
            approval_criteria=("ao menos 30 trades no conjunto avaliado",),
            experiment_ids=(),
        )
        text = describe_proposal(hypothesis, learning)
        self.assertIn("l-42", text)
        self.assertIn("alta", text)
        self.assertIn("ev-10", text)
        self.assertIn("ev-11", text)
        self.assertIn("Investigar: TrendRSI em consolidação", text)

    def test_sem_evidencias_nao_quebra(self):
        learning = _learning(
            "l-43", "Padrão sem evidência", "padrão observado", "media",
            evidence_refs=())
        from core.contracts import HypothesisRecord
        hypothesis = HypothesisRecord(
            hypothesis_id="h-2",
            title="Investigar: Padrão sem evidência",
            statement="Em todo o conjunto avaliado, o padrão observado "
                      "(padrão observado) se reproduz quando testado em "
                      "dados não usados na formulação do aprendizado, "
                      "medido por expectância líquida",
            origin="motor",
            preregistered_at=NOW,
            approval_criteria=(),
            experiment_ids=(),
        )
        text = describe_proposal(hypothesis, learning)
        self.assertIn("l-43", text)
        self.assertIn("media", text)
        self.assertIn("nenhuma evidência registrada", text)


if __name__ == "__main__":
    unittest.main()
