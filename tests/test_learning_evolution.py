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
    Costs,
    LearningRecord,
    MarketContext,
    StrategyState,
    StrategyVersion,
    TradeRecord,
)
from core.library import current_state  # noqa: E402
from core.memory import APPEND_TABLES, Memory  # noqa: E402
from learning.evolution import (  # noqa: E402
    describe_proposal,
    propose_from_learnings,
)

NOW = datetime(2026, 12, 7, 12, 0, tzinfo=timezone.utc)
COSTS = Costs(fee_pct=0.001, slippage_bps=5.0)


def _seed_trades(mem, name, version, symbol, timeframe, n_trades,
                 regime=None, return_net=0.02):
    """Semeia ``n_trades`` trades de uma combinação (EVO-2).

    A checagem de amostra de ``propose_from_learnings`` lê os
    trades reais (``aggregate_by_regime``) — nunca o número citado
    no texto do aprendizado. Com ``regime``, os trades vão para
    uma célula daquele regime (via contexto); sem ele, ficam sem
    contexto (só o global conta). Registra a versão na biblioteca
    quando ainda não existe (FK de trades).
    """
    if current_state(mem, name, version) is None:
        mem.append_strategy_version(StrategyVersion(
            strategy_name=name, version=version, rule_text="r",
            parameters={}, required_indicators=(),
            signal_fn="strategies.trend_rsi.generate_signals",
            warm_up_lookback=21, git_commit="abc", created_at=NOW))
    context_id = None
    if regime is not None:
        context_id = f"ctx-{regime}"
        mem.append_context(MarketContext(
            context_id=context_id, symbol=symbol, timeframe=timeframe,
            as_of=NOW, regime=regime, adx14=30.0, realized_vol_20=0.02,
            volume_ratio=1.0, warm_up_rows=250,
            features_version="ctx-v1"))
    for i in range(n_trades):
        mem.append_trade(TradeRecord(
            trade_id=f"t-{name}-{regime or 'global'}-{i}",
            strategy_name=name, strategy_version=version,
            symbol=symbol, timeframe=timeframe,
            entry_time=NOW, exit_time=NOW, entry_price=100.0,
            exit_price=100.0 * (1 + return_net), entry_idx=i,
            exit_idx=i + 1, return_net=return_net,
            return_gross=return_net, fees=0.001,
            entry_capital=100.0,
            exit_capital=100.0 * (1 + return_net),
            origin="simulada", costs=COSTS, context_id=context_id,
            experiment_id=None, git_commit="abc", created_at=NOW))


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

    def test_evolucao_recusa_sem_evidencia(self):
        """EVO-1: aprendizado media/alta SEM evidência positiva não
        gera proposta — mesmo com confiança media/alta.

        Espelha o banco real: 6 aprendizados "media" com statement
        "sem evidência de vantagem" (diagnóstico §5) não podem gerar
        as 6 propostas sem fundamento que a evolução geraria antes
        da correção. Controles: "alta" sem evidência também não gera
        (a confiança sozinha não basta) e "baixa" com evidência
        também não gera (a evidência sozinha não basta).
        """
        sem_evidencia = [
            ("l-sem-1", "trend_rsi v1.0.0 BTC 1h (global)",
             "trend_rsi v1.0.0 em BTC 1h (global): 379 trades, "
             "expectância 0,10%, PF 0,79 — sem evidência de vantagem",
             "media"),
            ("l-sem-2", "macd v1.0.0 BTC 1h (global)",
             "macd v1.0.0 em BTC 1h (global): 72 trades, "
             "expectância 0,73%, PF 1,31 — sem evidência de vantagem",
             "media"),
            ("l-sem-3", "trend_rsi v1.0.0 BTC 1d (global)",
             "trend_rsi v1.0.0 em BTC 1d (global): 16 trades, "
             "expectância 5,80%, PF 2,05 — sem evidência de vantagem",
             "media"),
            ("l-sem-4", "trend_rsi v1.0.0 ETH 1d (global)",
             "trend_rsi v1.0.0 em ETH 1d (global): 16 trades, "
             "expectância 3,81%, PF 1,32 — sem evidência de vantagem",
             "media"),
            ("l-sem-5", "macd v1.0.0 HGLG11 1d (global)",
             "macd v1.0.0 em HGLG11 1d (global): 4 trades, "
             "expectância 1,25%, PF 3,21 — sem evidência de vantagem",
             "media"),
            ("l-sem-6", "macd v1.0.0 MXRF11 1d (global)",
             "macd v1.0.0 em MXRF11 1d (global): 2 trades, "
             "expectância 4,80%, PF 3,15 — sem evidência de vantagem",
             "media"),
            ("l-sem-alta", "trend_rsi v1.0.0 PETR4 1d (global)",
             "trend_rsi v1.0.0 em PETR4 1d (global): 14 trades, "
             "expectância 2,00%, PF 1,40 — sem evidência de vantagem",
             "alta"),
        ]
        for learning_id, title, statement, confidence in sem_evidencia:
            self.mem.append_learning(_learning(
                learning_id, title, statement, confidence))
        # Controle: evidência positiva, mas confiança baixa.
        self.mem.append_learning(_learning(
            "l-baixa-com-evidencia", "macd v1.0.0 VALE3 1d (global)",
            "macd v1.0.0 em VALE3 1d (global): 4 trades, "
            "expectância 3,00%, PF 1,50 — com evidência de vantagem",
            "baixa"))
        result = propose_from_learnings(self.mem, as_of=NOW)
        self.assertEqual(result, [])
        self.assertEqual(self.mem.count("hypotheses"), 0)
        self.assertEqual(self.mem.count("hypothesis_states"), 0)

    def test_media_com_evidencia_gera_proposta(self):
        # EVO-2: o título identifica a combinação e os trades
        # semeados dão a amostra (>= 30 na célula / no global).
        _seed_trades(self.mem, "trend_rsi", "v1.0.0", "BTC", "1h",
                     55, regime="consolidacao")
        _seed_trades(self.mem, "macd", "v1.0.0", "BTC", "1h",
                     30, regime="tendencia")
        self.mem.append_learning(_learning(
            "l-media", "trend_rsi v1.0.0 BTC 1h (consolidacao)",
            "trend_rsi v1.0.0 em BTC 1h (consolidacao): 55 trades, expectância 0,47%, PF 1,12 — com evidência de vantagem", "media"))
        self.mem.append_learning(_learning(
            "l-alta", "macd v1.0.0 BTC 1h (tendencia)",
            "macd v1.0.0 em BTC 1h (tendencia): 30 trades, expectância 1,59%, PF 2,07 — com evidência de vantagem", "alta"))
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
        _seed_trades(self.mem, "macd", "v1.0.0", "BTC", "1h", 30)
        self.mem.append_learning(_learning(
            "l-media", "macd v1.0.0 BTC 1h (global)", "padrão médio observado — com evidência de vantagem", "media"))
        self.mem.append_learning(_learning(
            "l-alta", "macd v1.0.0 BTC 1h (global)", "padrão forte observado — com evidência de vantagem", "alta"))
        result = propose_from_learnings(
            self.mem, as_of=NOW, max_proposals=1)
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0].title,
                         "Investigar: macd v1.0.0 BTC 1h (global)")
        self.assertIn("padrão forte observado", result[0].statement)

    def test_max_proposals_respeitado(self):
        _seed_trades(self.mem, "macd", "v1.0.0", "BTC", "1h", 30)
        for i in range(3):
            self.mem.append_learning(_learning(
                f"l-{i}", "macd v1.0.0 BTC 1h (global)", f"padrão {i} observado — com evidência de vantagem", "media"))
        result = propose_from_learnings(
            self.mem, as_of=NOW, max_proposals=2)
        self.assertEqual(len(result), 2)
        self.assertEqual(self.mem.count("hypotheses"), 2)

    def test_idempotencia_segunda_chamada_nao_duplica(self):
        _seed_trades(self.mem, "trend_rsi", "v1.0.0", "BTC", "1h",
                     55, regime="consolidacao")
        self.mem.append_learning(_learning(
            "l-1", "trend_rsi v1.0.0 BTC 1h (consolidacao)",
            "trend_rsi v1.0.0 em BTC 1h (consolidacao): 55 trades, expectância 0,47%, PF 1,12 — com evidência de vantagem", "media"))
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
            "l-1", "trend_rsi v1.0.0 BTC 1h (consolidacao)",
            "trend_rsi v1.0.0 em BTC 1h (consolidacao): 55 trades, expectância 0,47%, PF 1,12 — com evidência de vantagem", "alta"))
        _seed_trades(self.mem, "trend_rsi", "v1.0.0", "BTC", "1h",
                     55, regime="consolidacao")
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
        _seed_trades(self.mem, "trend_rsi", "v1.0.0", "BTC", "1h",
                     55, regime="consolidacao")
        self.mem.append_learning(_learning(
            "l-1", "trend_rsi v1.0.0 BTC 1h (consolidacao)",
            "trend_rsi v1.0.0 em BTC 1h (consolidacao): 55 trades, expectância 0,47%, PF 1,12 — com evidência de vantagem", "media"))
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
        _seed_trades(self.mem, "macd", "v1.0.0", "BTC", "1h", 30)
        self.mem.append_learning(_learning(
            "l-1", "macd v1.0.0 BTC 1h (global)", "padrão geral observado — com evidência de vantagem", "media"))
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
        _seed_trades(self.mem, "macd", "v1.0.0", "BTC", "1h",
                     30, regime="tendencia")
        self.mem.append_learning(_learning(
            "l-1", "macd v1.0.0 BTC 1h (tendencia)",
            "macd v1.0.0 em BTC 1h (tendencia): 30 trades, expectância 1,59%, PF 2,07 — com evidência de vantagem", "alta"))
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
