"""Testes dos contratos C1–C15 (Fase 2, §2).

Critério do Atlas nº 4 (imutabilidade): registros e contratos não
podem ser sobrescritos ou apagados — aqui, no nível dos objetos:
todo contrato é profundamente imutável (listas viram tuplas, dicts
viram FrozenDict, __post_init__ congela recursivamente) e hashable.
"""
import sys
import unittest
from dataclasses import FrozenInstanceError
from datetime import datetime, timezone
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from core.contracts import (  # noqa: E402
    AnalysisReport,
    ApprovalRecord,
    BootstrapResult,
    Costs,
    EvaluationRecord,
    ExperimentRecord,
    FrozenDict,
    HypothesisRecord,
    HypothesisState,
    IntegrityReport,
    LearningRecord,
    MarketBar,
    MarketContext,
    Metrics,
    PerformanceSnapshot,
    RecommendationRecord,
    SeriesManifest,
    Signal,
    StrategyState,
    StrategyVersion,
    TradeRecord,
    canonical_json,
)

NOW = datetime(2026, 12, 6, 12, 0, tzinfo=timezone.utc)


def _metrics():
    return Metrics(
        total_return=0.1, total_return_gross=0.15, total_fees=0.05,
        n_trades=10, win_rate=0.4, win_rate_ci=(0.2, 0.6),
        win_rate_pvalue=0.9, sharpe_ratio=0.5, sortino_ratio=0.7,
        profit_factor=1.3, expectancy=0.01, expectancy_value=100.0,
        max_drawdown=0.2, calmar_ratio=0.5, buy_and_hold_return=0.3,
        buy_and_hold_diluted=0.1, time_in_market=0.5, outperformance=-0.2,
        outperformance_diluted=0.0)


class TestFrozenDict(unittest.TestCase):
    def test_deep_copy_on_init(self):
        source = {"a": [1, 2], "b": {"x": 1}}
        frozen = FrozenDict(source)
        source["a"].append(3)
        source["b"]["x"] = 99
        self.assertEqual(frozen["a"], (1, 2))
        self.assertEqual(frozen["b"]["x"], 1)

    def test_no_mutation_methods(self):
        frozen = FrozenDict({"a": 1})
        with self.assertRaises(TypeError):
            frozen["b"] = 2
        with self.assertRaises(AttributeError):
            frozen.update({"b": 2})
        with self.assertRaises(TypeError):
            del frozen["a"]

    def test_hash_stable_and_equal(self):
        a = FrozenDict({"b": 2, "a": 1})
        b = FrozenDict({"a": 1, "b": 2})
        self.assertEqual(a, b)
        self.assertEqual(hash(a), hash(b))

    def test_nested_frozen(self):
        frozen = FrozenDict({"outer": {"inner": [1]}})
        self.assertIsInstance(frozen["outer"], FrozenDict)
        self.assertIsInstance(frozen["outer"]["inner"], tuple)


class TestCanonicalJson(unittest.TestCase):
    def test_sorted_compact(self):
        self.assertEqual(canonical_json({"b": 1, "a": 2}), '{"a":2,"b":1}')

    def test_datetime_utc_z(self):
        self.assertEqual(
            canonical_json({"t": datetime(2026, 1, 2, 3, 4, 5,
                                          tzinfo=timezone.utc)}),
            '{"t":"2026-01-02T03:04:05Z"}')

    def test_float_repr(self):
        self.assertEqual(canonical_json({"x": 0.1}), '{"x":0.1}')


def _all_contracts():
    """Uma instância de cada contrato, com valores mínimos válidos."""
    costs = Costs(fee_pct=0.001, slippage_bps=5.0)
    metrics = _metrics()
    bootstrap = BootstrapResult(observed_expectancy=0.01, ci_low=-0.01,
                                ci_high=0.03, ci=0.90, n_months=12,
                                n_resamples=10000, seed=0)
    return [
        ("Costs", costs),
        ("MarketBar", MarketBar(symbol="BTC", timeframe="1h", timestamp=NOW,
                                open=1.0, high=2.0, low=0.5, close=1.5,
                                volume=10.0, source="coinbase",
                                proventos="n/a", collected_at=NOW,
                                manifest_ref="m.json")),
        ("SeriesManifest", SeriesManifest(
            symbol="BTC", timeframe="1h", source="coinbase", proventos="n/a",
            period_start=NOW, period_end=NOW, rows=10, collected_at=NOW,
            quality={"gaps": 0})),
        ("MarketContext", MarketContext(
            context_id="ctx-1", symbol="BTC", timeframe="1h", as_of=NOW,
            regime="tendencia", adx14=30.0, realized_vol_20=0.01,
            volume_ratio=1.2, warm_up_rows=250, features_version="ctx-v1")),
        ("TradeRecord", TradeRecord(
            trade_id="t-1", strategy_name="trend_rsi",
            strategy_version="v1.0.0", symbol="BTC", timeframe="1h",
            entry_time=NOW, exit_time=NOW, entry_price=100.0,
            exit_price=110.0, entry_idx=0, exit_idx=10, return_net=0.09,
            return_gross=0.1, fees=10.0, entry_capital=10000.0,
            exit_capital=10900.0, origin="simulada", costs=costs,
            context_id=None, experiment_id=None, git_commit="abc",
            created_at=NOW)),
        ("Metrics", metrics),
        ("BootstrapResult", bootstrap),
        ("EvaluationRecord", EvaluationRecord(
            evaluation_id="ev-1", strategy_name="trend_rsi",
            strategy_version="v1.0.0", symbol="BTC", timeframe="1h",
            segment="desenvolvimento", method="backtest", warm_up=250,
            min_warm_up=200, costs=costs, periods_per_year=8760,
            metrics=metrics, r1_pvalue=0.5, r1_n_sims=1000, r1_seed=42,
            bootstrap=bootstrap, family_m=14, experiment_id=None,
            git_commit="abc", pandas_version="3.1.2",
            python_version="3.12.3", created_at=NOW)),
        ("HypothesisRecord", HypothesisRecord(
            hypothesis_id="h-1", title="t", statement="s", origin="motor",
            preregistered_at=NOW, approval_criteria=["a", "b"],
            experiment_ids=[])),
        ("LearningRecord", LearningRecord(
            learning_id="l-1", title="t", statement="s",
            evidence_refs=["ev-1"], confidence="media", created_at=NOW)),
        ("RecommendationRecord", RecommendationRecord(
            recommendation_id="r-1", as_of=NOW, symbol="BTC",
            timeframe="1h", context_id="ctx-1", action="ficar_de_fora",
            strategy_name=None, strategy_version=None,
            evidence_summary={"motivo": "sem evidencia"},
            risk_note="n/a", approved_by=None)),
        ("ApprovalRecord", ApprovalRecord(
            approval_id="ap-1", scope="fase", requested_by="Kaua",
            decided_by="Atlas", decision="aprovado", decided_at=NOW,
            evidence_refs=["doc"])),
        ("ExperimentRecord", ExperimentRecord(
            experiment_id="ex-1", hypothesis_id="h-1", method="backtest",
            segment="desenvolvimento", costs=costs, family_m=14,
            git_commit="abc", status="executado",
            result_summary={"n_trades": 10}, created_at=NOW)),
        ("AnalysisReport", AnalysisReport(
            report_id="ar-1", strategy_name="trend_rsi",
            strategy_version="v1.0.0", symbol="BTC", timeframe="1h",
            segment="desenvolvimento", summary="ok", findings=["f1"],
            evaluation_ids=["ev-1"], git_commit="abc", created_at=NOW)),
        ("IntegrityReport", IntegrityReport(
            report_id="ir-1", checked_at=NOW, tables=["trades"],
            rows_checked=5, mismatches=[], chain_ok=True,
            checkpoint_ok=True, verdict="ok", created_at=NOW)),
        ("Signal", Signal(symbol="BTC", timeframe="1h", timestamp=NOW,
                          row_idx=3, action="BUY", strategy_name="macd",
                          strategy_version="v1.0.0")),
        ("StrategyVersion", StrategyVersion(
            strategy_name="trend_rsi", version="v1.0.0", rule_text="r",
            parameters={"ema_fast": 9}, required_indicators=["ema9"],
            signal_fn="strategies.trend_rsi.generate_signals",
            warm_up_lookback=21, git_commit="abc", created_at=NOW)),
        ("StrategyState", StrategyState(
            state_id=1, strategy_name="trend_rsi", version="v1.0.0",
            old_state=None, new_state="REPROVADA", approval_id="ap-1",
            decided_at=NOW, created_at=NOW)),
        ("PerformanceSnapshot", PerformanceSnapshot(
            snapshot_id="ps-1", strategy_name="trend_rsi",
            strategy_version="v1.0.0", symbol="BTC", timeframe="1h",
            segment="desenvolvimento", n_trades=10, total_return=0.1,
            profit_factor=1.3, expectancy=0.01, max_drawdown=0.2,
            calmar=0.5, as_of=NOW, created_at=NOW)),
        ("HypothesisState", HypothesisState(
            state_id=1, hypothesis_id="h-1", old_state=None,
            new_state="proposta", approval_id=None, decided_at=NOW,
            created_at=NOW)),
    ]


class TestContractsImmutable(unittest.TestCase):
    def test_all_contracts_frozen_attributes(self):
        for name, contract in _all_contracts():
            with self.subTest(contract=name):
                with self.assertRaises(FrozenInstanceError):
                    setattr(contract, "created_at", NOW)

    def test_all_contracts_hashable(self):
        for name, contract in _all_contracts():
            with self.subTest(contract=name):
                self.assertIsInstance(hash(contract), int)

    def test_lists_become_tuples(self):
        hyp = HypothesisRecord(
            hypothesis_id="h-1", title="t", statement="s", origin="motor",
            preregistered_at=NOW, approval_criteria=["a", "b"],
            experiment_ids=["e1"])
        self.assertIsInstance(hyp.approval_criteria, tuple)
        self.assertIsInstance(hyp.experiment_ids, tuple)
        with self.assertRaises(AttributeError):
            hyp.approval_criteria.append("c")

    def test_dicts_become_frozen_dict(self):
        version = StrategyVersion(
            strategy_name="trend_rsi", version="v1.0.0", rule_text="r",
            parameters={"ema_fast": 9}, required_indicators=["ema9"],
            signal_fn="f", warm_up_lookback=21, git_commit="abc",
            created_at=NOW)
        self.assertIsInstance(version.parameters, FrozenDict)
        with self.assertRaises(TypeError):
            version.parameters["ema_fast"] = 10

    def test_mutating_original_list_does_not_affect_contract(self):
        criteria = ["a", "b"]
        hyp = HypothesisRecord(
            hypothesis_id="h-1", title="t", statement="s", origin="motor",
            preregistered_at=NOW, approval_criteria=criteria,
            experiment_ids=[])
        criteria.append("c")
        self.assertEqual(hyp.approval_criteria, ("a", "b"))

    def test_nested_contract_frozen(self):
        ev = [c for n, c in _all_contracts()
              if n == "EvaluationRecord"][0]
        self.assertIsInstance(ev.metrics, Metrics)
        with self.assertRaises(FrozenInstanceError):
            ev.metrics.n_trades = 99
        with self.assertRaises(FrozenInstanceError):
            ev.costs.fee_pct = 0.5


if __name__ == "__main__":
    unittest.main()
