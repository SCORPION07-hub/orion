"""Testes do motor de aprendizado (Fase 3, sub-etapa 3.3).

Cobre: agregação por regime, confiança (teto "media" sem
validação, "alta" só com validação + bootstrap, "baixa" com
amostra pequena), regra dos 30 trades por regime e no global,
limiar de 5 trades para aprendizado por regime, idempotência,
integridade da cadeia e reprodução do fato conhecido de EXP-1
(BTC 1h TrendRSI: 379 trades, expectância -0,17%, PF 0,79).

Bancos temporários; nunca toca em storage/memory/orion_memory.sqlite.
"""
import json
import shutil
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from core.contracts import (  # noqa: E402
    BootstrapResult,
    Costs,
    EvaluationRecord,
    LearningRecord,
    MarketContext,
    Metrics,
    StrategyVersion,
    TradeRecord,
)
from core.memory import Memory  # noqa: E402
from learning.engine import (  # noqa: E402
    aggregate_by_regime,
    learn,
    propose_hypotheses,
)

NOW = datetime(2026, 12, 7, 12, 0, tzinfo=timezone.utc)
COSTS = Costs(fee_pct=0.001, slippage_bps=5.0)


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
    mem.append_strategy_version(StrategyVersion(
        strategy_name="trend_rsi", version="v1.0.0", rule_text="r",
        parameters={"ema_fast": 9}, required_indicators=("ema9",),
        signal_fn="strategies.trend_rsi.generate_signals",
        warm_up_lookback=21, git_commit="abc", created_at=NOW))
    return mem


def _context(context_id, regime):
    return MarketContext(
        context_id=context_id, symbol="BTC", timeframe="1h",
        as_of=NOW, regime=regime, adx14=30.0 if regime == "tendencia"
        else 10.0, realized_vol_20=0.01, volume_ratio=1.0,
        warm_up_rows=250, features_version="ctx-v1")


def _trade(trade_id, return_net, context_id=None):
    return TradeRecord(
        trade_id=trade_id, strategy_name="trend_rsi",
        strategy_version="v1.0.0", symbol="BTC", timeframe="1h",
        entry_time=NOW, exit_time=NOW, entry_price=100.0,
        exit_price=100.0 * (1 + return_net), entry_idx=0, exit_idx=10,
        return_net=return_net, return_gross=return_net + 0.002,
        fees=2.0, entry_capital=10000.0,
        exit_capital=10000.0 * (1 + return_net), origin="simulada",
        costs=COSTS, context_id=context_id, experiment_id=None,
        git_commit="abc", created_at=NOW)


def _metrics(n_trades, expectancy, profit_factor):
    return Metrics(
        total_return=None, total_return_gross=None, total_fees=None,
        n_trades=n_trades, win_rate=None, win_rate_ci=None,
        win_rate_pvalue=None, sharpe_ratio=None, sortino_ratio=None,
        profit_factor=profit_factor, expectancy=expectancy,
        expectancy_value=None, max_drawdown=0.0, calmar_ratio=None,
        buy_and_hold_return=0.0, buy_and_hold_diluted=0.0,
        time_in_market=None, outperformance=0.0,
        outperformance_diluted=0.0)


def _evaluation(evaluation_id, segment="desenvolvimento", n_trades=0,
                expectancy=None, profit_factor=None, r1_pvalue=0.5,
                bootstrap=None):
    return EvaluationRecord(
        evaluation_id=evaluation_id, strategy_name="trend_rsi",
        strategy_version="v1.0.0", symbol="BTC", timeframe="1h",
        segment=segment, method="backtest", warm_up=250,
        min_warm_up=200, costs=COSTS, periods_per_year=8760,
        metrics=_metrics(n_trades, expectancy, profit_factor),
        r1_pvalue=r1_pvalue, r1_n_sims=1000, r1_seed=42,
        bootstrap=bootstrap, family_m=14, experiment_id=None,
        git_commit="abc", pandas_version="3.1.2",
        python_version="3.12.3", created_at=NOW)


def _bootstrap(ci_low, ci_high=0.01, observed=0.005):
    return BootstrapResult(observed_expectancy=observed, ci_low=ci_low,
                           ci_high=ci_high, ci=0.90, n_months=12,
                           n_resamples=10000, seed=42)


def _add_trades(mem, returns, context_id=None, prefix="t"):
    for i, ret in enumerate(returns):
        mem.append_trade(_trade(f"{prefix}-{i}", ret, context_id))


class TestAggregate(unittest.TestCase):
    def setUp(self):
        self.mem = make_memory(self)
        self.mem.append_context(_context("ctx-t", "tendencia"))
        self.mem.append_context(_context("ctx-c", "consolidacao"))

    def test_cells_match_manual_math(self):
        """Expectância, PF e win_rate conferem com o cálculo manual."""
        _add_trades(self.mem, [0.02, 0.01, -0.01], "ctx-t", "tt")
        _add_trades(self.mem, [-0.02, -0.01, 0.005, 0.005], "ctx-c", "tc")
        _add_trades(self.mem, [0.04], None, "tn")
        agg = aggregate_by_regime(self.mem, "trend_rsi", "v1.0.0",
                                  "BTC", "1h")
        self.assertEqual(agg["sem_contexto"], 1)
        trend = agg["por_regime"]["tendencia"]
        self.assertEqual(trend["n_trades"], 3)
        self.assertAlmostEqual(trend["expectancy"], 0.02 / 3)
        self.assertAlmostEqual(trend["profit_factor"], 0.03 / 0.01)
        self.assertAlmostEqual(trend["win_rate"], 2 / 3)
        cons = agg["por_regime"]["consolidacao"]
        self.assertEqual(cons["n_trades"], 4)
        self.assertAlmostEqual(cons["expectancy"], -0.02 / 4)
        self.assertAlmostEqual(cons["profit_factor"], 0.01 / 0.03)
        self.assertAlmostEqual(cons["win_rate"], 0.5)
        glob = agg["global"]
        self.assertEqual(glob["n_trades"], 8)
        self.assertAlmostEqual(glob["expectancy"], 0.04 / 8)
        self.assertAlmostEqual(glob["profit_factor"], 0.08 / 0.04)
        self.assertAlmostEqual(glob["win_rate"], 5 / 8)

    def test_empty_regime_cell_absent(self):
        """Célula sem trades não aparece em por_regime."""
        _add_trades(self.mem, [0.01], "ctx-t", "tt")
        agg = aggregate_by_regime(self.mem, "trend_rsi", "v1.0.0",
                                  "BTC", "1h")
        self.assertNotIn("indefinido", agg["por_regime"])
        self.assertNotIn("consolidacao", agg["por_regime"])
        self.assertEqual(set(agg["por_regime"]), {"tendencia"})

    def test_profit_factor_none_without_losses(self):
        """Sem perdas, o PF é None (convenção do Metrics)."""
        _add_trades(self.mem, [0.01, 0.02, 0.03], "ctx-t", "tt")
        agg = aggregate_by_regime(self.mem, "trend_rsi", "v1.0.0",
                                  "BTC", "1h")
        self.assertIsNone(agg["por_regime"]["tendencia"]["profit_factor"])
        self.assertAlmostEqual(
            agg["por_regime"]["tendencia"]["win_rate"], 1.0)

    def test_empty_combination(self):
        """Sem trades: global zerado com Nones, sem células."""
        agg = aggregate_by_regime(self.mem, "trend_rsi", "v1.0.0",
                                  "BTC", "1h")
        self.assertEqual(agg["global"]["n_trades"], 0)
        self.assertIsNone(agg["global"]["expectancy"])
        self.assertIsNone(agg["global"]["profit_factor"])
        self.assertIsNone(agg["global"]["win_rate"])
        self.assertEqual(agg["por_regime"], {})
        self.assertEqual(agg["sem_contexto"], 0)


class TestLearnConfidence(unittest.TestCase):
    def _fixture(self, n_trades, segment, bootstrap):
        mem = make_memory(self)
        returns = [0.01] * (n_trades - n_trades // 3) + \
            [-0.005] * (n_trades // 3)
        returns = returns[:n_trades]
        _add_trades(mem, returns, None, "t")
        mem.append_evaluation(_evaluation(
            "ev-1", segment=segment, n_trades=n_trades,
            expectancy=sum(returns) / n_trades,
            profit_factor=2.0, r1_pvalue=0.04, bootstrap=bootstrap))
        return mem

    def test_no_validation_caps_at_media(self):
        """40 trades, bootstrap positivo, sem validação: teto media."""
        mem = self._fixture(40, "desenvolvimento", _bootstrap(0.001))
        written = learn(mem, as_of=NOW)
        self.assertEqual(len(written), 1)
        self.assertEqual(written[0].confidence, "media")
        self.assertEqual(written[0].title,
                         "trend_rsi v1.0.0 BTC 1h (global)")

    def test_validation_and_bootstrap_allow_alta(self):
        """40 trades, bootstrap positivo, com validação: alta."""
        mem = self._fixture(40, "validacao", _bootstrap(0.001))
        written = learn(mem, as_of=NOW)
        self.assertEqual(len(written), 1)
        self.assertEqual(written[0].confidence, "alta")

    def test_small_sample_is_baixa(self):
        """10 trades: baixa, mesmo com validação e bootstrap positivo."""
        mem = self._fixture(10, "validacao", _bootstrap(0.001))
        written = learn(mem, as_of=NOW)
        self.assertEqual(len(written), 1)
        self.assertEqual(written[0].confidence, "baixa")

    def test_validation_without_positive_bootstrap_is_media(self):
        """Bootstrap sem limite inferior > 0 não sustenta alta."""
        mem = self._fixture(40, "validacao", _bootstrap(-0.001))
        written = learn(mem, as_of=NOW)
        self.assertEqual(written[0].confidence, "media")


class TestRegimeLearningThreshold(unittest.TestCase):
    def _fixture(self, n_trades):
        mem = make_memory(self)
        mem.append_context(_context("ctx-t", "tendencia"))
        _add_trades(mem, [0.01] * n_trades, "ctx-t", "t")
        mem.append_evaluation(_evaluation(
            "ev-1", n_trades=n_trades, expectancy=0.01,
            profit_factor=None, r1_pvalue=0.5))
        return mem

    def test_four_trades_no_regime_learning(self):
        """Célula com 4 trades não gera aprendizado de regime."""
        mem = self._fixture(4)
        written = learn(mem, as_of=NOW)
        self.assertEqual(len(written), 1)  # só o global
        self.assertTrue(written[0].title.endswith("(global)"))

    def test_five_trades_generates_regime_learning(self):
        """Célula com 5 trades gera aprendizado de regime, baixa."""
        mem = self._fixture(5)
        written = learn(mem, as_of=NOW)
        self.assertEqual(len(written), 2)
        regime = [w for w in written
                  if w.title.endswith("(tendencia)")]
        self.assertEqual(len(regime), 1)
        self.assertEqual(regime[0].confidence, "baixa")
        self.assertIn("5 trades", regime[0].statement)


class TestHypothesisThirtyRule(unittest.TestCase):
    def _positive_returns(self, n_trades):
        """Retornos positivos: expectância > 0 e PF > 1."""
        n_losses = n_trades // 3
        return [0.02] * (n_trades - n_losses) + [-0.01] * n_losses

    def _fixture(self, n_trades, context_id=None):
        mem = make_memory(self)
        if context_id is not None:
            mem.append_context(_context(context_id, "tendencia"))
        returns = self._positive_returns(n_trades)
        _add_trades(mem, returns, context_id, "t")
        mem.append_evaluation(_evaluation(
            "ev-1", n_trades=n_trades,
            expectancy=sum(returns) / n_trades, profit_factor=4.0,
            r1_pvalue=0.01))
        return mem

    def test_regime_29_no_hypothesis(self):
        """Célula com 29 trades NÃO gera hipótese sobre o regime."""
        mem = self._fixture(29, "ctx-t")
        learn(mem, as_of=NOW)
        self.assertEqual(propose_hypotheses(mem, as_of=NOW), [])
        self.assertEqual(mem.count("hypotheses"), 0)

    def test_regime_30_generates_hypothesis(self):
        """Célula com 30 trades gera hipótese sobre o regime."""
        mem = self._fixture(30, "ctx-t")
        learn(mem, as_of=NOW)
        hyps = propose_hypotheses(mem, as_of=NOW)
        self.assertEqual(len(hyps), 2)  # global + regime
        regime = [h for h in hyps if "tendencia" in h.title]
        self.assertEqual(len(regime), 1)
        self.assertEqual(regime[0].origin, "motor")
        self.assertIn("30 trades", regime[0].statement)
        states = mem.hypothesis_state_events(regime[0].hypothesis_id)
        self.assertEqual(len(states), 1)
        self.assertEqual(states[0].new_state, "proposta")
        self.assertIsNone(states[0].old_state)

    def test_global_29_no_hypothesis(self):
        """Global com 29 trades não gera hipótese global."""
        mem = self._fixture(29)
        learn(mem, as_of=NOW)
        self.assertEqual(propose_hypotheses(mem, as_of=NOW), [])
        self.assertEqual(mem.count("hypotheses"), 0)

    def test_media_learning_still_needs_30_in_aggregate(self):
        """Aprendizado 'media' com só 29 trades no agregado: nada.

        Isola a verificação do agregado: mesmo com confiança media
        gravada à mão, a regra dos 30 bloqueia a hipótese.
        """
        mem = make_memory(self)
        _add_trades(mem, self._positive_returns(29), None, "t")
        mem.append_evaluation(_evaluation(
            "ev-1", n_trades=29, expectancy=0.01, profit_factor=4.0,
            r1_pvalue=0.01))
        mem.append_learning(LearningRecord(
            learning_id="lr-media", title="trend_rsi v1.0.0 BTC 1h (global)",
            statement="trend_rsi v1.0.0 em BTC 1h (desenvolvimento): "
                      "29 trades, expectância 1,00%, PF 4,00, R1 p=0,01 — "
                      "com evidência de vantagem",
            evidence_refs=("ev-1",), confidence="media", created_at=NOW))
        self.assertEqual(propose_hypotheses(mem, as_of=NOW), [])
        self.assertEqual(mem.count("hypotheses"), 0)


class TestIdempotency(unittest.TestCase):
    def _fixture(self):
        mem = make_memory(self)
        mem.append_context(_context("ctx-t", "tendencia"))
        returns = [0.02] * 30 + [-0.01] * 10
        _add_trades(mem, returns, "ctx-t", "t")
        mem.append_evaluation(_evaluation(
            "ev-1", n_trades=40, expectancy=sum(returns) / 40,
            profit_factor=6.0, r1_pvalue=0.01))
        return mem

    def test_learn_twice_no_duplicates(self):
        """Segunda chamada de learn() não duplica nada."""
        mem = self._fixture()
        first = learn(mem, as_of=NOW)
        self.assertEqual(len(first), 2)  # global + regime
        self.assertEqual(learn(mem, as_of=NOW), [])
        self.assertEqual(mem.count("learnings"), 2)

    def test_propose_twice_no_duplicates(self):
        """Segunda chamada de propose_hypotheses() não duplica nada."""
        mem = self._fixture()
        learn(mem, as_of=NOW)
        first = propose_hypotheses(mem, as_of=NOW)
        self.assertEqual(len(first), 2)
        self.assertEqual(propose_hypotheses(mem, as_of=NOW), [])
        self.assertEqual(mem.count("hypotheses"), 2)
        self.assertEqual(mem.count("hypothesis_states"), 2)


class TestIntegrity(unittest.TestCase):
    def test_chain_ok_and_evidence_refs_real(self):
        """Após learn()+propose, cadeia íntegra e evidências reais."""
        mem = make_memory(self)
        mem.append_context(_context("ctx-t", "tendencia"))
        returns = [0.02] * 30 + [-0.01] * 10
        _add_trades(mem, returns, "ctx-t", "t")
        mem.append_evaluation(_evaluation(
            "ev-1", n_trades=40, expectancy=sum(returns) / 40,
            profit_factor=6.0, r1_pvalue=0.01))
        learn(mem, as_of=NOW)
        propose_hypotheses(mem, as_of=NOW)
        report = mem.verify_integrity()
        self.assertEqual(report.verdict, "ok")
        self.assertTrue(report.chain_ok)
        ev_ids = {row["evaluation_id"]
                  for row in mem.fetch_all("evaluations")}
        for row in mem.fetch_all("learnings"):
            refs = json.loads(row["evidence_refs_json"])
            self.assertTrue(refs)
            self.assertTrue(set(refs) <= ev_ids)


class TestExp1Reproduction(unittest.TestCase):
    def test_trend_rsi_btc_1h_facts(self):
        """EXP-1: 379 trades, expectância -0,17%, PF 0,79.

        O aprendizado global afirma "sem evidência de vantagem",
        com confiança "media" (n >= 30, sem validação), e NENHUMA
        hipótese motora de vantagem é gerada a partir dele.
        """
        mem = make_memory(self)
        returns = [0.01515] * 160 + [-0.01401] * 219
        _add_trades(mem, returns, None, "t")
        mem.append_evaluation(_evaluation(
            "ev-exp1", n_trades=379, expectancy=-0.0017,
            profit_factor=0.79, r1_pvalue=0.5055))
        written = learn(mem, as_of=NOW)
        self.assertEqual(len(written), 1)
        learning = written[0]
        self.assertEqual(learning.confidence, "media")
        self.assertIn("379 trades", learning.statement)
        self.assertIn("-0,17%", learning.statement)
        self.assertIn("0,79", learning.statement)
        self.assertIn("0,51", learning.statement)
        self.assertIn("sem evidência de vantagem", learning.statement)
        self.assertEqual(learning.evidence_refs, ("ev-exp1",))
        self.assertEqual(propose_hypotheses(mem, as_of=NOW), [])
        self.assertEqual(mem.count("hypotheses"), 0)


class TestPfConsistency(unittest.TestCase):
    def test_global_learning_uses_evaluation_pf_not_return_sum(self):
        """PF global é o da avaliação (PnL em moeda, composto).

        Com capital composto, o PF por soma de retornos (2,00)
        difere do PF em moeda (1,82). O aprendizado global deve
        citar o da avaliação — a fonte autoritativa — e não o da
        agregação dos trades.
        """
        mem = make_memory(self)
        # Trade 1: +10% sobre 10000 -> PnL +1000. Trade 2: -5%
        # sobre 11000 -> PnL -550. Soma de retornos: PF 2,00.
        # PnL em moeda: PF 1000/550 = 1,82.
        mem.append_trade(TradeRecord(
            trade_id="c-0", strategy_name="trend_rsi",
            strategy_version="v1.0.0", symbol="BTC", timeframe="1h",
            entry_time=NOW, exit_time=NOW, entry_price=100.0,
            exit_price=110.0, entry_idx=0, exit_idx=10,
            return_net=0.10, return_gross=0.102, fees=2.0,
            entry_capital=10000.0, exit_capital=11000.0,
            origin="simulada", costs=COSTS, context_id=None,
            experiment_id=None, git_commit="abc", created_at=NOW))
        mem.append_trade(TradeRecord(
            trade_id="c-1", strategy_name="trend_rsi",
            strategy_version="v1.0.0", symbol="BTC", timeframe="1h",
            entry_time=NOW, exit_time=NOW, entry_price=110.0,
            exit_price=104.5, entry_idx=11, exit_idx=20,
            return_net=-0.05, return_gross=-0.048, fees=2.0,
            entry_capital=11000.0, exit_capital=10450.0,
            origin="simulada", costs=COSTS, context_id=None,
            experiment_id=None, git_commit="abc", created_at=NOW))
        mem.append_evaluation(_evaluation(
            "ev-pf", n_trades=2, expectancy=0.025,
            profit_factor=1000.0 / 550.0, r1_pvalue=0.5))
        written = learn(mem, as_of=NOW)
        self.assertEqual(len(written), 1)
        self.assertIn("1,82", written[0].statement)
        self.assertNotIn("2,00", written[0].statement)


if __name__ == "__main__":
    unittest.main()
