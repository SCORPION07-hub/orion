"""Testes da Wave 2a — Fase 3, correção total (Especialista 2a).

Cobre, por item do escopo Wave 2a:

- G1 (fiação do gate em ``learn``): ``learn()`` recusa fail-closed
  sem aprovação vinculada ``experimento:<hypothesis_id>`` (P-11,
  sem exceção) — gate de ``core/governance.py`` (W2-E), fiado aqui;
- EVO-ERRATA, E11, SEL-2 forward, SEL-PF, SEL-MIX, M12, EVO-2,
  I-53 e I-62 (ver cada classe abaixo).

Bancos temporários; nunca toca em storage/memory/orion_memory.sqlite.
"""
import shutil
import sys
import tempfile
import unittest
import uuid
from datetime import datetime, timezone
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from core.contracts import (  # noqa: E402
    BootstrapResult,
    Costs,
    EvaluationRecord,
    ExperimentRecord,
    LearningRecord,
    MarketContext,
    Metrics,
    StrategyVersion,
    TradeRecord,
)
from core.governance import authorize  # noqa: E402
from core.library import change_state, register_version  # noqa: E402
from core.memory import Memory  # noqa: E402
from learning.engine import (  # noqa: E402
    aggregate_by_regime,
    learn,
    propose_hypotheses,
    superseded_learning_ids,
)
from learning.evolution import propose_from_learnings  # noqa: E402
from learning.selector import (  # noqa: E402
    check_criteria,
    check_criteria_forward,
    evidence_table,
    quarterly_blocks,
    recommend,
    recommend_sort_key,
    wf_min_approvals,
)
from learning.sensitivity import pf_from_gross_returns  # noqa: E402
from strategies.metrics import (  # noqa: E402
    profit_factor,
    profit_factor_from_pnls,
    profit_factor_stressed,
)

NOW = datetime(2026, 12, 7, 12, 0, tzinfo=timezone.utc)
COSTS = Costs(fee_pct=0.001, slippage_bps=5.0)
HYP = "b1b91b0a-95af-445f-9b27-e1b5af426758"
OUTRA_HYP = "00000000-0000-0000-0000-000000000000"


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


def _aprovar_experimento(mem, hypothesis_id):
    """Aprovação vinculada experimento:<hypothesis_id> (P-11)."""
    return authorize(mem, "experimento", "Kaua", "Atlas",
                     evidence_refs=("pre-registro",), decided_at=NOW,
                     action_id=f"experimento:{hypothesis_id}")


def _register(mem, name, version, state):
    """Registra uma versão e a deixa no estado pedido."""
    approval = authorize(mem, "nova_versao", "Kaua", "Atlas",
                         evidence_refs=("doc",), decided_at=NOW,
                         action_id=f"nova_versao:{name}:{version}")
    register_version(mem, StrategyVersion(
        strategy_name=name, version=version, rule_text="r",
        parameters={}, required_indicators=(),
        signal_fn="strategies.trend_rsi.generate_signals",
        warm_up_lookback=21, git_commit="abc", created_at=NOW),
        "NOVA", approval, decided_at=NOW)
    path = {"NOVA": [],
            "EM INVESTIGACAO": ["EM INVESTIGACAO"],
            "VALIDADA": ["EM INVESTIGACAO", "VALIDADA"],
            "EM MONITORAMENTO": ["EM INVESTIGACAO", "VALIDADA",
                                 "EM MONITORAMENTO"],
            "REPROVADA": ["REPROVADA"]}[state]
    for step in path:
        approval = authorize(
            mem, "mudanca_estado_estrategia", "Kaua", "Atlas",
            evidence_refs=("doc",), decided_at=NOW,
            action_id=f"mudanca_estado_estrategia:{name}:{version}:{step}")
        change_state(mem, name, version, step, approval, decided_at=NOW)


def _metrics(**overrides):
    fields = {
        "total_return": 0.10, "total_return_gross": 0.12,
        "total_fees": 0.02, "n_trades": 40, "win_rate": 0.55,
        "win_rate_ci": (0.40, 0.69), "win_rate_pvalue": 0.30,
        "sharpe_ratio": 1.0, "sortino_ratio": 1.2,
        "profit_factor": 1.50, "expectancy": 0.005,
        "expectancy_value": 5.0, "max_drawdown": 0.10,
        "calmar_ratio": 1.0, "buy_and_hold_return": 0.05,
        "buy_and_hold_diluted": 0.05, "time_in_market": 0.8,
        "outperformance": 0.05, "outperformance_diluted": 0.05,
    }
    fields.update(overrides)
    return Metrics(**fields)


def _bootstrap(**overrides):
    fields = {"observed_expectancy": 0.005, "ci_low": 0.001,
              "ci_high": 0.009, "ci": 0.90, "n_months": 12,
              "n_resamples": 10000, "seed": 7}
    fields.update(overrides)
    return BootstrapResult(**fields)


def _experiment(mem, segment="desenvolvimento", family_m=14):
    exp = ExperimentRecord(
        experiment_id=str(uuid.uuid4()), hypothesis_id=None,
        method="walk_forward_lab", segment=segment,
        costs=COSTS, family_m=family_m, git_commit="abc",
        status="executado",
        result_summary={"n_trades": 40, "wf_windows": 6,
                        "wf_windows_pf_gt_1": 5},
        created_at=NOW)
    mem.append_experiment(exp)
    return exp.experiment_id


def _evaluation(mem, name="ficticia", version="v1.0.0", symbol="BTC",
                timeframe="1h", experiment_id=None, costs=COSTS,
                family_m=14, r1_pvalue=0.001, r1_n_sims=1000,
                segment="desenvolvimento", metrics=None, bootstrap=None,
                no_bootstrap=False):
    ev = EvaluationRecord(
        evaluation_id=str(uuid.uuid4()), strategy_name=name,
        strategy_version=version, symbol=symbol, timeframe=timeframe,
        segment=segment, method="walk_forward_lab",
        warm_up=250, min_warm_up=250, costs=costs,
        periods_per_year=8760, metrics=metrics or _metrics(),
        r1_pvalue=r1_pvalue, r1_n_sims=r1_n_sims, r1_seed=7,
        bootstrap=(None if no_bootstrap else
                   (_bootstrap() if bootstrap is None else bootstrap)),
        family_m=family_m, experiment_id=experiment_id,
        git_commit="abc", pandas_version="2.0", python_version="3.12",
        created_at=NOW)
    mem.append_evaluation(ev)
    return ev


def _context(mem, regime, symbol="BTC", timeframe="1h"):
    ctx = MarketContext(
        context_id=str(uuid.uuid4()), symbol=symbol,
        timeframe=timeframe, as_of=NOW, regime=regime, adx14=30.0,
        realized_vol_20=0.02, volume_ratio=1.0, warm_up_rows=250,
        features_version="ctx-v1")
    mem.append_context(ctx)
    return ctx.context_id


def _trade(mem, name="ficticia", version="v1.0.0", symbol="BTC",
           timeframe="1h", return_net=0.01, context_id=None,
           experiment_id=None, entry_time=None, entry_capital=100.0):
    trade = TradeRecord(
        trade_id=str(uuid.uuid4()), strategy_name=name,
        strategy_version=version, symbol=symbol, timeframe=timeframe,
        entry_time=entry_time or NOW, exit_time=entry_time or NOW,
        entry_price=100.0,
        exit_price=100.0 * (1 + return_net), entry_idx=0, exit_idx=1,
        return_net=return_net, return_gross=return_net, fees=0.001,
        entry_capital=entry_capital,
        exit_capital=entry_capital * (1 + return_net),
        origin="simulada", costs=COSTS, context_id=context_id,
        experiment_id=experiment_id, git_commit="abc", created_at=NOW)
    mem.append_trade(trade)
    return trade


def _learning(learning_id, title, statement, confidence,
              evidence_refs=("ev-1",)):
    return LearningRecord(
        learning_id=learning_id, title=title, statement=statement,
        evidence_refs=evidence_refs, confidence=confidence,
        created_at=NOW)


class TestLearnGateG1(unittest.TestCase):
    """G1 (P-11): ``learn()`` só grava com aprovação vinculada.

    O gate (``guard_experimento``) é do W2-E e não é alterado aqui;
    estes testes provam a FIAÇÃO em ``learn()`` — sem ela, todos
    os testes de recusa falhariam (``learn`` gravaria sem pedir
    nada).
    """

    def setUp(self):
        self.mem = make_memory(self)

    def test_learn_sem_hypothesis_id_recusado(self):
        """Sem hipótese declarada não há vínculo a verificar:
        fail-closed (ValueError), antes de qualquer escrita."""
        with self.assertRaises(ValueError):
            learn(self.mem, as_of=NOW)
        self.assertEqual(self.mem.count("learnings"), 0)

    def test_learn_sem_aprovacao_recusado_e_negacao_registrada(self):
        with self.assertRaises(PermissionError) as ctx:
            learn(self.mem, as_of=NOW, hypothesis_id=HYP)
        self.assertIn("experimento", str(ctx.exception))
        self.assertEqual(self.mem.count("learnings"), 0)
        rows = self.mem.fetch_all("approvals")
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["scope"], "experimento")
        self.assertEqual(rows[0]["decision"], "rejeitado")

    def test_learn_com_aprovacao_vinculada_permite(self):
        _aprovar_experimento(self.mem, HYP)
        written = learn(self.mem, as_of=NOW, hypothesis_id=HYP)
        self.assertEqual(written, [])

    def test_learn_aprovacao_de_outra_hipotese_nao_autoriza(self):
        _aprovar_experimento(self.mem, OUTRA_HYP)
        with self.assertRaises(PermissionError):
            learn(self.mem, as_of=NOW, hypothesis_id=HYP)
        self.assertEqual(self.mem.count("learnings"), 0)

    def test_learn_aprovacao_generica_sem_vinculo_nao_autoriza(self):
        authorize(self.mem, "experimento", "Kaua", "Atlas",
                  evidence_refs=("pre-registro",), decided_at=NOW)
        with self.assertRaises(PermissionError):
            learn(self.mem, as_of=NOW, hypothesis_id=HYP)
        self.assertEqual(self.mem.count("learnings"), 0)

    def test_learn_com_aprovacao_grava_aprendizados(self):
        """Fim a fim: com aprovação vinculada, learn() grava."""
        _register(self.mem, "trend_rsi", "v1.0.0", "EM INVESTIGACAO")
        for i in range(40):
            _trade(self.mem, name="trend_rsi", return_net=0.01)
        _evaluation(self.mem, name="trend_rsi",
                    metrics=_metrics(n_trades=40, expectancy=0.01,
                                     profit_factor=2.0))
        _aprovar_experimento(self.mem, HYP)
        written = learn(self.mem, as_of=NOW, hypothesis_id=HYP)
        self.assertEqual(len(written), 1)
        self.assertTrue(written[0].title.endswith("(global)"))
        self.assertEqual(self.mem.count("learnings"), 1)


class TestEvoErrata(unittest.TestCase):
    """EVO-ERRATA: originais corrigidos por errata não geram proposta.

    Espelha o banco real (seq 4 e 5 corrigidos pelas erratas seq 29
    e 30, ``errata_de:`` em ``evidence_refs_json``): sem a correção,
    ``propose_from_learnings`` geraria 2 propostas sem fundamento
    (reproduzido em /tmp antes da correção); com ela, zero — e a
    proposta legítima permanece.
    """

    def setUp(self):
        self.mem = make_memory(self)
        _register(self.mem, "macd", "v1.0.0", "EM INVESTIGACAO")
        _register(self.mem, "trend_rsi", "v1.0.0", "EM INVESTIGACAO")
        ctx_cons = _context(self.mem, "consolidacao")
        for _ in range(72):
            _trade(self.mem, name="macd", return_net=0.01)
        for _ in range(55):
            _trade(self.mem, name="macd", return_net=0.01,
                   context_id=ctx_cons)
        for _ in range(40):
            _trade(self.mem, name="trend_rsi", return_net=0.01)
        # Avaliações das combinações (o motor exige avaliação
        # para a hipótese global; a evolução usa os trades).
        _evaluation(self.mem, name="macd",
                    metrics=_metrics(n_trades=72, expectancy=0.0073,
                                     profit_factor=1.31))
        _evaluation(self.mem, name="trend_rsi",
                    metrics=_metrics(n_trades=40, expectancy=0.005,
                                     profit_factor=1.50))
        self.mem.append_learning(_learning(
            "orig-1", "macd v1.0.0 BTC 1h (global)",
            "macd v1.0.0 em BTC 1h (global): 72 trades, expectância "
            "0,73%, PF 1,31 — com evidência de vantagem", "media"))
        self.mem.append_learning(_learning(
            "orig-2", "macd v1.0.0 BTC 1h (consolidacao)",
            "macd v1.0.0 em BTC 1h (consolidacao): 55 trades, "
            "expectância 0,47%, PF 1,12 — com evidência de vantagem",
            "media"))
        self.mem.append_learning(_learning(
            "errata-1", "Errata B5 (E-B5-01) — macd v1.0.0 BTC 1h (global)",
            "Errata B5 (errata_de `orig-1`): o aprendizado macd "
            "v1.0.0 em BTC 1h (global) não tem evidência de vantagem "
            "— sem evidência de vantagem", "baixa",
            evidence_refs=("errata_de:orig-1", "ev-1")))
        self.mem.append_learning(_learning(
            "errata-2",
            "Errata B5 (E-B5-02) — macd v1.0.0 BTC 1h (consolidacao)",
            "Errata B5 (errata_de `orig-2`): o aprendizado macd "
            "v1.0.0 em BTC 1h (consolidacao) não tem evidência de "
            "vantagem — sem evidência de vantagem", "baixa",
            evidence_refs=("errata_de:orig-2", "ev-1")))
        self.mem.append_learning(_learning(
            "legit-1", "trend_rsi v1.0.0 BTC 1h (global)",
            "trend_rsi v1.0.0 em BTC 1h (global): 40 trades, "
            "expectância 0,50%, PF 1,50 — com evidência de vantagem",
            "media"))

    def test_originais_corrigidos_nao_geram_proposta(self):
        result = propose_from_learnings(self.mem, as_of=NOW)
        self.assertEqual(len(result), 1)
        self.assertIn("trend_rsi v1.0.0 BTC 1h (global)",
                      result[0].title)
        self.assertNotIn("macd", result[0].title)

    def test_superseded_learning_ids_le_refs(self):
        self.assertEqual(superseded_learning_ids(self.mem),
                         {"orig-1", "orig-2"})

    def test_motor_tambem_pula_corrigidos(self):
        """A mesma causa raiz no motor: ``propose_hypotheses``
        também não propõe a partir dos originais corrigidos."""
        result = propose_hypotheses(self.mem, as_of=NOW)
        titles = [h.title for h in result]
        self.assertEqual(len(result), 1)
        self.assertTrue(any("trend_rsi" in t for t in titles))
        self.assertFalse(any("macd" in t for t in titles))


class TestEvo2AmostraEIC(unittest.TestCase):
    """EVO-2: evolução com checagem de amostra por regime e IC.

    A amostra é verificada nos trades reais; o IC é citado
    descritivamente na proposta (P-33) — nunca como critério.
    """

    def setUp(self):
        self.mem = make_memory(self)
        _register(self.mem, "macd", "v1.0.0", "EM INVESTIGACAO")

    def test_regime_com_menos_de_30_nao_propoe(self):
        ctx_cons = _context(self.mem, "consolidacao")
        for _ in range(29):
            _trade(self.mem, name="macd", return_net=0.01,
                   context_id=ctx_cons)
        self.mem.append_learning(_learning(
            "l-1", "macd v1.0.0 BTC 1h (consolidacao)",
            "macd v1.0.0 em BTC 1h (consolidacao): 29 trades, "
            "expectância 0,47%, PF 1,12 — com evidência de vantagem",
            "media"))
        result = propose_from_learnings(self.mem, as_of=NOW)
        self.assertEqual(result, [])

    def test_regime_com_30_propoe(self):
        ctx_cons = _context(self.mem, "consolidacao")
        for _ in range(30):
            _trade(self.mem, name="macd", return_net=0.01,
                   context_id=ctx_cons)
        self.mem.append_learning(_learning(
            "l-1", "macd v1.0.0 BTC 1h (consolidacao)",
            "macd v1.0.0 em BTC 1h (consolidacao): 30 trades, "
            "expectância 0,47%, PF 1,12 — com evidência de vantagem",
            "media"))
        result = propose_from_learnings(self.mem, as_of=NOW)
        self.assertEqual(len(result), 1)

    def test_global_com_menos_de_30_nao_propoe(self):
        for _ in range(29):
            _trade(self.mem, name="macd", return_net=0.01)
        self.mem.append_learning(_learning(
            "l-1", "macd v1.0.0 BTC 1h (global)",
            "macd v1.0.0 em BTC 1h (global): 29 trades, expectância "
            "0,73%, PF 1,31 — com evidência de vantagem", "media"))
        result = propose_from_learnings(self.mem, as_of=NOW)
        self.assertEqual(result, [])

    def test_titulo_sem_formato_nao_propoe_fail_closed(self):
        """Sem título no formato do ``learn``, não há combinação a
        verificar — sem proposta (fail-closed)."""
        for _ in range(40):
            _trade(self.mem, name="macd", return_net=0.01)
        self.mem.append_learning(_learning(
            "l-1", "Padrão qualquer",
            "padrão qualquer observado — com evidência de vantagem",
            "media"))
        result = propose_from_learnings(self.mem, as_of=NOW)
        self.assertEqual(result, [])

    def test_proposta_cita_ic_descritivo_p33(self):
        """Com avaliação e bootstrap, a proposta cita o IC — e o
        marca como descritivo (P-33: não é critério)."""
        for _ in range(40):
            _trade(self.mem, name="macd", return_net=0.01)
        _evaluation(self.mem, name="macd",
                    metrics=_metrics(n_trades=40, expectancy=0.005,
                                     profit_factor=1.50),
                    bootstrap=_bootstrap(ci_low=0.001, ci_high=0.009))
        self.mem.append_learning(_learning(
            "l-1", "macd v1.0.0 BTC 1h (global)",
            "macd v1.0.0 em BTC 1h (global): 40 trades, expectância "
            "0,50%, PF 1,50 — com evidência de vantagem", "media"))
        result = propose_from_learnings(self.mem, as_of=NOW)
        self.assertEqual(len(result), 1)
        self.assertIn("IC 90% do bootstrap [0,0010; 0,0090]",
                      result[0].statement)
        self.assertIn("P-33", result[0].statement)

    def test_proposta_sem_avaliacao_registra_ausencia_de_ic(self):
        """Sem avaliação, a proposta registra a ausência de IC —
        descritivamente, sem barrar (P-33: IC não é critério)."""
        for _ in range(40):
            _trade(self.mem, name="macd", return_net=0.01)
        self.mem.append_learning(_learning(
            "l-1", "macd v1.0.0 BTC 1h (global)",
            "macd v1.0.0 em BTC 1h (global): 40 trades, expectância "
            "0,50%, PF 1,50 — com evidência de vantagem", "media"))
        result = propose_from_learnings(self.mem, as_of=NOW)
        self.assertEqual(len(result), 1)
        self.assertIn("sem intervalo de confiança",
                      result[0].statement)


def _good_cell(**overrides):
    """Célula que passa em todos os 8 critérios (regime None)."""
    cell = {
        "strategy_name": "ficticia", "strategy_version": "v1.0.0",
        "symbol": "BTC", "timeframe": "1h", "regime": None,
        "n_trades": 40, "expectancy": 0.005, "profit_factor": 1.50,
        "win_rate": 0.55, "max_drawdown": 0.10, "r1_pvalue": 0.001,
        "bootstrap_ci_low": 0.001, "bootstrap_ci_high": 0.009,
        "family_m": 14, "wf_windows": 6, "wf_windows_pf_gt_1": 5,
        "fee_pct": 0.001, "evaluation_id": "ev-1",
    }
    cell.update(overrides)
    return cell


def _forward_cell(**overrides):
    """Célula forward que passa em todos os A1–A12 (F3, 12m)."""
    cell = {
        "strategy_name": "ficticia", "strategy_version": "v1.0.0",
        "symbol": "BTC", "timeframe": "1h", "regime": None,
        "n_trades": 40, "expectancy": 0.005, "profit_factor": 1.50,
        "profit_factor_stress": 1.30, "win_rate": 0.55,
        "max_drawdown": 0.10, "r1_pvalue": 0.0001, "family_m": 15,
        "bootstrap_ci_low": 0.001, "bootstrap_ci_high": 0.009,
        "n_months": 12, "months_span": 12,
        "blocks_pf_gt_1": 4, "blocks_evaluated": 4,
        "regime_cells": [
            {"regime": "tendencia", "n_trades": 20,
             "expectancy": 0.006},
            {"regime": "consolidacao", "n_trades": 15,
             "expectancy": 0.004},
        ],
        "outperformance_diluted": 0.02, "fee_pct": 0.001,
        "evaluation_id": "ev-1",
    }
    cell.update(overrides)
    return cell


class TestE11Gate(unittest.TestCase):
    """E11 (P-23): o seletor recusa decidir com mistura de N ou m."""

    def test_check_criteria_mistura_de_n_recusa(self):
        with self.assertRaises(ValueError) as ctx:
            check_criteria(_good_cell(), evaluation_set=[
                {"r1_n_sims": 1000, "family_m": 14},
                {"r1_n_sims": 100000, "family_m": 14}])
        self.assertIn("1000", str(ctx.exception))

    def test_check_criteria_mistura_de_family_m_recusa(self):
        with self.assertRaises(ValueError):
            check_criteria(_good_cell(), evaluation_set=[
                {"r1_n_sims": 1000, "family_m": 14},
                {"r1_n_sims": 1000, "family_m": 1}])

    def test_check_criteria_conjunto_homogeneo_decide(self):
        result = check_criteria(_good_cell(), evaluation_set=[
            {"r1_n_sims": 1000, "family_m": 14},
            {"r1_n_sims": 1000, "family_m": 14}])
        self.assertEqual(result["veredicto"], "aprovada")

    def test_check_criteria_forward_mistura_recusa(self):
        with self.assertRaises(ValueError):
            check_criteria_forward(_forward_cell(), "F3",
                                   evaluation_set=[
                                       {"r1_n_sims": 100000,
                                        "family_m": 15},
                                       {"r1_n_sims": 1000,
                                        "family_m": 15}])

    def test_check_criteria_forward_conjunto_homogeneo_decide(self):
        result = check_criteria_forward(
            _forward_cell(), "F3", evaluation_set=[
                {"r1_n_sims": 100000, "family_m": 15}])
        self.assertEqual(result["veredicto"], "aprovar")

    def test_check_criteria_sem_conjunto_decide_como_antes(self):
        """Sem conjunto não há o que validar — o comportamento
        direto (célula isolada) é preservado."""
        self.assertEqual(check_criteria(_good_cell())["veredicto"],
                         "aprovada")

    def test_recommend_mistura_de_family_m_recusa(self):
        """Espelha o banco real (BTC 1h: m=14 e m=1): o seletor
        recusa escolher entre famílias diferentes. D-X29 (Wave 3/4):
        a recusa é expressa como veredito — ``ficar_de_fora`` com
        motivo explícito no ``evidence_summary`` — nunca exceção no
        meio da decisão; nenhuma aprovação sobre conjunto misto."""
        mem = make_memory(self)
        _register(mem, "ficticia", "v1.0.0", "EM INVESTIGACAO")
        _register(mem, "outra", "v2.0.0", "EM INVESTIGACAO")
        ctx_id = _context(mem, "tendencia")
        _evaluation(mem, family_m=14)
        _evaluation(mem, name="outra", version="v2.0.0", family_m=1)
        rec = recommend(mem, "BTC", "1h", ctx_id, NOW)
        self.assertEqual(rec.action, "ficar_de_fora")
        self.assertIsNone(rec.strategy_name)
        self.assertIn("family_m", rec.evidence_summary["motivo"])
        self.assertEqual(mem.count("recommendations"), 1)


class TestSelPfUnificado(unittest.TestCase):
    """SEL-PF: uma única definição de PF por regime (PnL em moeda)."""

    def test_profit_factor_from_pnls_casos(self):
        self.assertIsNone(profit_factor_from_pnls([]))
        self.assertIsNone(profit_factor_from_pnls([0.0, 0.0]))
        self.assertEqual(profit_factor_from_pnls([10.0, 5.0]),
                         float("inf"))
        self.assertAlmostEqual(
            profit_factor_from_pnls([10.0, -5.0, -5.0]), 1.0)

    def test_seletor_motor_e_metrica_concordam_capital_variavel(self):
        """Capital variável: PF por retorno daria 2,0; por PnL dá
        0,2 — seletor, motor e ``strategies/metrics`` concordam."""
        mem = make_memory(self)
        _register(mem, "ficticia", "v1.0.0", "EM INVESTIGACAO")
        ctx_tend = _context(mem, "tendencia")
        # +10% sobre 100 (+10), -10% sobre 1000 (-100),
        # +10% sobre 100 (+10): retornos +0,10/-0,10/+0,10.
        _trade(mem, return_net=0.10, context_id=ctx_tend,
               entry_capital=100.0)
        _trade(mem, return_net=-0.10, context_id=ctx_tend,
               entry_capital=1000.0)
        _trade(mem, return_net=0.10, context_id=ctx_tend,
               entry_capital=100.0)
        _evaluation(mem)
        table = evidence_table(mem, "BTC", "1h")
        tend = next(r for r in table if r["regime"] == "tendencia")
        agg = aggregate_by_regime(mem, "ficticia", "v1.0.0",
                                  "BTC", "1h")
        pf_metrica = profit_factor([
            {"entry_capital": 100.0, "exit_capital": 110.0},
            {"entry_capital": 1000.0, "exit_capital": 900.0},
            {"entry_capital": 100.0, "exit_capital": 110.0}])
        self.assertAlmostEqual(tend["profit_factor"], 0.2)
        self.assertAlmostEqual(
            agg["por_regime"]["tendencia"]["profit_factor"], 0.2)
        self.assertAlmostEqual(pf_metrica, 0.2)

    def test_pf_estressado_igual_nos_dois_calculos(self):
        """O recompute estressado do seletor é o mesmo da
        sensibilidade (uma definição, dois call sites)."""
        trades = [{"return_gross": 0.01, "entry_capital": 100.0},
                  {"return_gross": -0.02, "entry_capital": 100.0},
                  {"return_gross": 0.03, "entry_capital": 200.0}]
        self.assertEqual(
            profit_factor_stressed(trades, 0.0015, 7.5),
            pf_from_gross_returns(trades, 0.0015, 7.5))


class TestSelMix(unittest.TestCase):
    """SEL-MIX (I-40): a linha de regime usa os próprios números."""

    def test_linha_de_regime_nao_aprova_com_numeros_globais(self):
        """Mesmo com a global aprovada, a célula de regime não
        herda R1/WF/IC — ``check_criteria`` nela é sem_evidencia."""
        mem = make_memory(self)
        _register(mem, "ficticia", "v1.0.0", "EM INVESTIGACAO")
        ctx_tend = _context(mem, "tendencia")
        exp_id = _experiment(mem)
        _evaluation(mem, experiment_id=exp_id)
        for _ in range(40):
            _trade(mem, return_net=0.02, context_id=ctx_tend)
        table = evidence_table(mem, "BTC", "1h")
        globais = [r for r in table if r["regime"] is None]
        self.assertEqual(check_criteria(globais[0])["veredicto"],
                         "aprovada")
        tend = next(r for r in table if r["regime"] == "tendencia")
        self.assertEqual(tend["n_trades"], 40)
        self.assertEqual(check_criteria(tend)["veredicto"],
                         "sem_evidencia")
        self.assertTrue(any("R1 sem p-valor" in m
                            for m in check_criteria(tend)["motivos"]))


class TestM12Ordenacao(unittest.TestCase):
    """M12 (I-41): ordenação explícita e testada em ``recommend``."""

    def test_sort_key_none_nunca_primeiro_e_nao_quebra(self):
        base = {"strategy_name": "b", "strategy_version": "v1.0.0",
                "symbol": "BTC", "timeframe": "1h",
                "bootstrap_ci_low": 0.001, "profit_factor": 1.5}
        sem_ci = dict(base, bootstrap_ci_low=None)
        sem_pf = dict(base, profit_factor=None)
        self.assertLess(recommend_sort_key(base),
                        recommend_sort_key(sem_ci))
        self.assertLess(recommend_sort_key(base),
                        recommend_sort_key(sem_pf))
        self.assertLess(recommend_sort_key(
            dict(base, profit_factor=float("inf"))),
            recommend_sort_key(base))

    def test_sort_key_desempate_lexico_deterministico(self):
        a = {"strategy_name": "aaa", "strategy_version": "v1.0.0",
             "symbol": "BTC", "timeframe": "1h",
             "bootstrap_ci_low": 0.001, "profit_factor": 1.5}
        b = dict(a, strategy_name="bbb")
        self.assertLess(recommend_sort_key(a), recommend_sort_key(b))
        self.assertEqual(sorted([b, a], key=recommend_sort_key)[0], a)

    def test_recommend_empate_vence_primeiro_lexico(self):
        mem = make_memory(self)
        _register(mem, "aaa", "v1.0.0", "EM INVESTIGACAO")
        _register(mem, "bbb", "v1.0.0", "EM INVESTIGACAO")
        ctx_id = _context(mem, "tendencia")
        exp_id = _experiment(mem)
        _evaluation(mem, name="aaa", experiment_id=exp_id)
        _evaluation(mem, name="bbb", experiment_id=exp_id)
        rec = recommend(mem, "BTC", "1h", ctx_id, NOW)
        self.assertEqual(rec.strategy_name, "aaa")


class TestSel1ArredondamentoCeil(unittest.TestCase):
    """I-53: ``wf_min_approvals`` usa ``ceil(2W/3)`` (P-17 b2)."""

    def test_valores_ceil_w1_a_14(self):
        esperado = {1: 1, 2: 2, 3: 2, 4: 3, 5: 4, 6: 4, 7: 5,
                    8: 6, 9: 6, 10: 7, 11: 8, 12: 8, 13: 9, 14: 10}
        for w, minimo in esperado.items():
            self.assertEqual(wf_min_approvals(w), minimo,
                             f"W={w}")

    def test_fronteira_ceil_vs_floor(self):
        """O floor passaria 3/5, 4/7 e 9/14 — o ceil não passa."""
        for windows, aprovadas in ((5, 3), (7, 4), (14, 9)):
            cell = _good_cell(wf_windows=windows,
                              wf_windows_pf_gt_1=aprovadas)
            self.assertFalse(
                check_criteria(cell)["criterios"]["walk_forward"],
                f"W={windows} A={aprovadas} não deveria passar")
        for windows, aprovadas in ((5, 4), (7, 5), (14, 10)):
            cell = _good_cell(wf_windows=windows,
                              wf_windows_pf_gt_1=aprovadas)
            self.assertTrue(
                check_criteria(cell)["criterios"]["walk_forward"],
                f"W={windows} A={aprovadas} deveria passar")


class TestSel1IgualdadeVsLimiar(unittest.TestCase):
    """I-62: os testes distinguem ``== 6`` de ``>= 6``.

    Com ``== 6``, só A=6 passaria em W=6; com o limiar
    ``ceil(2W/3)``, A=4 e A=5 também passam — e A=3 não passa.
    """

    def test_w6_aprovacoes_4_5_6_passam_3_nao_passa(self):
        for aprovadas in (4, 5, 6):
            cell = _good_cell(wf_windows=6,
                              wf_windows_pf_gt_1=aprovadas)
            self.assertTrue(
                check_criteria(cell)["criterios"]["walk_forward"],
                f"W=6 A={aprovadas} deveria passar")
        cell = _good_cell(wf_windows=6, wf_windows_pf_gt_1=3)
        self.assertFalse(
            check_criteria(cell)["criterios"]["walk_forward"])

    def test_w14_aprovacao_10_nao_e_6(self):
        """10/14 passa — impossível sob ``== 6``."""
        cell = _good_cell(wf_windows=14, wf_windows_pf_gt_1=10)
        self.assertTrue(
            check_criteria(cell)["criterios"]["walk_forward"])


def _setup_forward(mem, state="EM INVESTIGACAO", return_net=0.01,
                   metrics_over=None, bootstrap_over=None):
    """Avaliação forward sintética: 40 trades em 12 meses de 2025.

    10 trades por trimestre (4/3/3 por mês), 20 em tendência e 20
    em consolidação, todos com ``return_net`` — 12 meses distintos,
    span 12, 4 blocos avaliados. Devolve o ``context_id`` atual.
    """
    _register(mem, "ficticia", "v1.0.0", state)
    ctx_tend = _context(mem, "tendencia")
    ctx_cons = _context(mem, "consolidacao")
    exp_id = _experiment(mem, segment="forward", family_m=15)
    for i in range(40):
        quarter = i // 10
        month_in_quarter = (i % 10) // 4  # 4/3/3 por mês
        month = quarter * 3 + month_in_quarter + 1
        entry = datetime(2025, month, 15, tzinfo=timezone.utc)
        ctx = ctx_tend if i < 20 else ctx_cons
        _trade(mem, return_net=return_net, context_id=ctx,
               experiment_id=exp_id, entry_time=entry)
    metrics = _metrics(n_trades=40, expectancy=0.005,
                       profit_factor=1.50)
    if metrics_over:
        fields = {"n_trades": 40, "expectancy": 0.005,
                  "profit_factor": 1.50}
        fields.update(metrics_over)
        metrics = _metrics(**fields)
    bootstrap = _bootstrap()
    if bootstrap_over:
        bootstrap = _bootstrap(**bootstrap_over)
    _evaluation(mem, experiment_id=exp_id, segment="forward",
                family_m=15, r1_n_sims=100000, r1_pvalue=0.0001,
                metrics=metrics, bootstrap=bootstrap)
    return ctx_tend


class TestQuarterlyBlocks(unittest.TestCase):
    """A8/R4: cálculo dos blocos trimestrais (SEL-2)."""

    def _trade_dict(self, year, month, pnl):
        return {"entry_time": f"{year}-{month:02d}-15T00:00:00+00:00",
                "entry_capital": 100.0,
                "exit_capital": 100.0 + pnl,
                "return_net": pnl / 100.0}

    def test_quatro_trimestres_todos_avaliados(self):
        trades = []
        for quarter in range(4):
            for _ in range(10):
                trades.append(self._trade_dict(
                    2025, quarter * 3 + 1, 1.0))
        result = quarterly_blocks(trades)
        self.assertEqual(result["blocks_evaluated"], 4)
        self.assertEqual(result["blocks_pf_gt_1"], 4)

    def test_bloco_com_menos_de_5_sem_avaliacao(self):
        trades = []
        for quarter in range(3):
            for _ in range(10):
                trades.append(self._trade_dict(
                    2025, quarter * 3 + 1, 1.0))
        for _ in range(3):
            trades.append(self._trade_dict(2025, 10, 1.0))
        result = quarterly_blocks(trades)
        self.assertEqual(result["blocks_evaluated"], 3)
        self.assertEqual(result["blocks_pf_gt_1"], 3)
        self.assertEqual(result["blocks"][3]["n_trades"], 3)
        self.assertFalse(result["blocks"][3]["evaluated"])

    def test_sem_trades_nenhum_bloco_avaliado(self):
        result = quarterly_blocks([])
        self.assertEqual(result["blocks_evaluated"], 0)
        self.assertEqual(result["blocks_pf_gt_1"], 0)

    def test_pf_do_bloco_em_moeda(self):
        """Bloco com +10% sobre 100 e -10% sobre 1000: PF 0,2,
        não 2,0 (SEL-PF vale dentro do bloco)."""
        trades = [self._trade_dict(2025, 1, 10.0),
                  self._trade_dict(2025, 1, -100.0),
                  self._trade_dict(2025, 1, 10.0),
                  self._trade_dict(2025, 1, 10.0),
                  self._trade_dict(2025, 1, 10.0)]
        result = quarterly_blocks(trades)
        self.assertEqual(result["blocks_evaluated"], 1)
        self.assertAlmostEqual(result["blocks"][3]["profit_factor"],
                               0.4)
        self.assertEqual(result["blocks_pf_gt_1"], 0)


class TestForwardEvidenceTable(unittest.TestCase):
    """SEL-2: extensão forward da ``evidence_table``."""

    def test_linha_global_forward_completa(self):
        mem = make_memory(self)
        _setup_forward(mem)
        table = evidence_table(mem, "BTC", "1h", forward=True)
        globais = [r for r in table if r["regime"] is None]
        self.assertEqual(len(globais), 1)
        row = globais[0]
        self.assertEqual(row["segment"], "forward")
        self.assertEqual(row["n_months"], 12)
        self.assertEqual(row["months_span"], 12)
        self.assertEqual(row["blocks_evaluated"], 4)
        self.assertEqual(row["blocks_pf_gt_1"], 4)
        self.assertEqual(row["r1_n_sims"], 100000)
        self.assertEqual(row["outperformance_diluted"], 0.05)
        self.assertIsNotNone(row["profit_factor_stress"])
        self.assertGreater(row["profit_factor_stress"], 1.0)
        regimes = {c["regime"]: c for c in row["regime_cells"]}
        self.assertEqual(regimes["tendencia"]["n_trades"], 20)
        self.assertEqual(regimes["consolidacao"]["n_trades"], 20)
        self.assertAlmostEqual(regimes["tendencia"]["expectancy"],
                               0.01)

    def test_tabela_forward_ignora_desenvolvimento(self):
        mem = make_memory(self)
        _setup_forward(mem)
        _register(mem, "outra", "v2.0.0", "EM INVESTIGACAO")
        _evaluation(mem, name="outra", version="v2.0.0",
                    segment="desenvolvimento")
        table = evidence_table(mem, "BTC", "1h", forward=True)
        self.assertEqual({r["strategy_name"] for r in table},
                         {"ficticia"})
        table_dev = evidence_table(mem, "BTC", "1h")
        self.assertEqual({r["strategy_name"] for r in table_dev},
                         {"ficticia", "outra"})

    def test_linha_de_regime_forward_sem_campos_globais(self):
        mem = make_memory(self)
        _setup_forward(mem)
        table = evidence_table(mem, "BTC", "1h", forward=True)
        tend = next(r for r in table if r["regime"] == "tendencia")
        self.assertEqual(tend["n_trades"], 20)
        self.assertIsNone(tend["blocks_pf_gt_1"])
        self.assertIsNone(tend["blocks_evaluated"])
        self.assertIsNone(tend["profit_factor_stress"])
        self.assertIsNone(tend["r1_pvalue"])


class TestRecommendForward(unittest.TestCase):
    """SEL-2: ``recommend(forward=True)`` — aprovar, reprovar,
    inconclusivo, com o marcador P-18 no ``evidence_summary``."""

    def test_forward_aprova_validada_recomendar(self):
        mem = make_memory(self)
        ctx_id = _setup_forward(mem, state="VALIDADA")
        rec = recommend(mem, "BTC", "1h", ctx_id, NOW,
                        forward=True, stage="F3")
        self.assertEqual(rec.action, "recomendar")
        self.assertEqual(rec.strategy_name, "ficticia")
        self.assertEqual(
            rec.evidence_summary["decision_code"], "APROVAR")
        # FrozenDict congela a lista em tupla no registro gravado.
        self.assertEqual(
            list(rec.evidence_summary["rejection_criteria"]), [])
        self.assertEqual(rec.evidence_summary["stage"], "F3")

    def test_forward_aprova_em_investigacao_simular(self):
        mem = make_memory(self)
        ctx_id = _setup_forward(mem, state="EM INVESTIGACAO")
        rec = recommend(mem, "BTC", "1h", ctx_id, NOW,
                        forward=True, stage="F3")
        self.assertEqual(rec.action, "simular")
        self.assertEqual(
            rec.evidence_summary["decision_code"], "APROVAR")

    def test_forward_reprova_r2_com_marcador(self):
        mem = make_memory(self)
        ctx_id = _setup_forward(
            mem, return_net=-0.01,
            metrics_over={"expectancy": -0.01, "profit_factor": 0.5,
                          "n_trades": 40},
            bootstrap_over={"observed_expectancy": -0.01,
                            "ci_low": -0.02, "ci_high": -0.001})
        rec = recommend(mem, "BTC", "1h", ctx_id, NOW,
                        forward=True, stage="F3")
        self.assertEqual(rec.action, "ficar_de_fora")
        self.assertIsNone(rec.strategy_name)
        self.assertEqual(
            rec.evidence_summary["decision_code"], "REPROVAR")
        self.assertIn("R2",
                      rec.evidence_summary["rejection_criteria"])
        self.assertEqual(rec.evidence_summary["decision"], "reprovar")

    def test_forward_reprova_r1_ic_negativo(self):
        mem = make_memory(self)
        ctx_id = _setup_forward(
            mem, metrics_over={"expectancy": -0.005},
            bootstrap_over={"observed_expectancy": -0.005,
                            "ci_low": -0.009, "ci_high": -0.001})
        rec = recommend(mem, "BTC", "1h", ctx_id, NOW,
                        forward=True, stage="F3")
        self.assertEqual(
            rec.evidence_summary["decision_code"], "REPROVAR")
        self.assertIn("R1",
                      rec.evidence_summary["rejection_criteria"])

    def test_forward_f2_com_r1_inconclusivo(self):
        """R1 preenchido em F2 não reprova (fail-closed)."""
        mem = make_memory(self)
        ctx_id = _setup_forward(
            mem, metrics_over={"expectancy": -0.005},
            bootstrap_over={"observed_expectancy": -0.005,
                            "ci_low": -0.009, "ci_high": -0.001})
        rec = recommend(mem, "BTC", "1h", ctx_id, NOW,
                        forward=True, stage="F2")
        self.assertEqual(rec.action, "ficar_de_fora")
        self.assertEqual(
            rec.evidence_summary["decision_code"], "INCONCLUSIVO")
        self.assertEqual(
            list(rec.evidence_summary["rejection_criteria"]), [])

    def test_forward_sem_avaliacao_inconclusivo(self):
        mem = make_memory(self)
        _register(mem, "ficticia", "v1.0.0", "EM INVESTIGACAO")
        ctx_id = _context(mem, "tendencia")
        rec = recommend(mem, "BTC", "1h", ctx_id, NOW,
                        forward=True, stage="F3")
        self.assertEqual(rec.action, "ficar_de_fora")
        self.assertEqual(
            rec.evidence_summary["decision_code"], "INCONCLUSIVO")
        self.assertEqual(rec.evidence_summary["avaliacoes"], 0)

    def test_forward_sem_stage_recusado(self):
        mem = make_memory(self)
        ctx_id = _setup_forward(mem)
        with self.assertRaises(ValueError):
            recommend(mem, "BTC", "1h", ctx_id, NOW, forward=True)

    def test_forward_reprovada_na_biblioteca_nao_vence(self):
        mem = make_memory(self)
        ctx_id = _setup_forward(mem, state="REPROVADA")
        rec = recommend(mem, "BTC", "1h", ctx_id, NOW,
                        forward=True, stage="F3")
        self.assertEqual(rec.action, "ficar_de_fora")
        self.assertIsNone(rec.strategy_name)

    def test_forward_regime_sem_amostra_registrado(self):
        """A11 passa (2 regimes com 20 trades), mas o regime
        atual sem trades não é afirmado."""
        mem = make_memory(self)
        ctx_id = _setup_forward(mem, state="VALIDADA")
        # Contexto atual em regime sem trades: cria outro contexto.
        ctx_indef = _context(mem, "indefinido")
        rec = recommend(mem, "BTC", "1h", ctx_indef, NOW,
                        forward=True, stage="F3")
        self.assertEqual(rec.action, "recomendar")
        self.assertEqual(rec.evidence_summary["regime_evidence"],
                         "sem evidencia")


class TestLearnSamp1(unittest.TestCase):
    """SAMP-1 (P-28/P-30): ``learn()`` classifica a evidência.

    O classificador (``learning/lab.py``, W2-C) não é alterado
    aqui; estes testes provam a FIAÇÃO em ``learn()``: global
    com n < 5 é ``insuficiente`` e NÃO é gravado (fail-closed,
    sem global não há célula); todo aprendizado gravado carrega
    ``evidence_class`` no ``LearningRecord`` retornado.
    """

    def _learn(self, mem):
        _aprovar_experimento(mem, HYP)
        return learn(mem, as_of=NOW, hypothesis_id=HYP)

    def test_global_n_menor_que_5_nao_grava_nada(self):
        mem = make_memory(self)
        _register(mem, "trend_rsi", "v1.0.0", "EM INVESTIGACAO")
        for _ in range(4):
            _trade(mem, name="trend_rsi", return_net=0.01)
        _evaluation(mem, name="trend_rsi",
                    metrics=_metrics(n_trades=4, expectancy=0.01,
                                     profit_factor=2.0))
        written = self._learn(mem)
        self.assertEqual(written, [])
        self.assertEqual(mem.count("learnings"), 0)

    def test_global_n_5_ic_positivo_sem_pernas_e_sem_poder(self):
        """n=5 atinge o piso; IC positivo mas sem as pernas da
        positiva (n < 30) é ``sem_poder`` (discordância) — nunca
        ``positiva`` nem ``negativa``."""
        mem = make_memory(self)
        _register(mem, "trend_rsi", "v1.0.0", "EM INVESTIGACAO")
        for _ in range(5):
            _trade(mem, name="trend_rsi", return_net=0.01)
        _evaluation(mem, name="trend_rsi",
                    metrics=_metrics(n_trades=5, expectancy=0.01,
                                     profit_factor=2.0))
        written = self._learn(mem)
        self.assertEqual(len(written), 1)
        self.assertEqual(written[0].evidence_class, "sem_poder")

    def test_global_sem_bootstrap_e_sem_evidencia(self):
        """Sem bootstrap (sem IC), a classe é ``sem_evidencia``."""
        mem = make_memory(self)
        _register(mem, "trend_rsi", "v1.0.0", "EM INVESTIGACAO")
        for _ in range(5):
            _trade(mem, name="trend_rsi", return_net=0.01)
        _evaluation(mem, name="trend_rsi",
                    metrics=_metrics(n_trades=5, expectancy=0.01,
                                     profit_factor=2.0),
                    no_bootstrap=True)
        written = self._learn(mem)
        self.assertEqual(len(written), 1)
        self.assertEqual(written[0].evidence_class, "sem_evidencia")

    def test_global_positiva_tem_classe_positiva(self):
        mem = make_memory(self)
        _register(mem, "trend_rsi", "v1.0.0", "EM INVESTIGACAO")
        for _ in range(40):
            _trade(mem, name="trend_rsi", return_net=0.01)
        _evaluation(mem, name="trend_rsi",
                    metrics=_metrics(n_trades=40, expectancy=0.005,
                                     profit_factor=1.50),
                    r1_pvalue=0.001,
                    bootstrap=_bootstrap(ci_low=0.001,
                                         ci_high=0.009))
        written = self._learn(mem)
        self.assertEqual(len(written), 1)
        self.assertEqual(written[0].evidence_class, "positiva")
        self.assertEqual(written[0].confidence, "media")

    def test_global_negativa_tem_classe_negativa(self):
        """IC todo abaixo do efeito mínimo (δ=0,2%) é ``negativa``
        — sem exigir n >= 30 (P-31)."""
        mem = make_memory(self)
        _register(mem, "trend_rsi", "v1.0.0", "EM INVESTIGACAO")
        for _ in range(14):
            _trade(mem, name="trend_rsi", return_net=-0.01)
        _evaluation(mem, name="trend_rsi",
                    metrics=_metrics(n_trades=14, expectancy=-0.01,
                                     profit_factor=0.5),
                    r1_pvalue=0.99,
                    bootstrap=_bootstrap(ci_low=-0.005,
                                         ci_high=-0.001))
        written = self._learn(mem)
        self.assertEqual(len(written), 1)
        self.assertEqual(written[0].evidence_class, "negativa")
        self.assertEqual(written[0].confidence, "baixa")

    def test_celula_regime_sem_ic_proprio_e_sem_evidencia(self):
        """A célula herda o IC global — que NÃO conta para
        classificá-la (§4.4.3): com global positiva, a célula é
        ``sem_evidencia`` (e a global, ``positiva``)."""
        mem = make_memory(self)
        _register(mem, "trend_rsi", "v1.0.0", "EM INVESTIGACAO")
        ctx_tend = _context(mem, "tendencia")
        for _ in range(40):
            _trade(mem, name="trend_rsi", return_net=0.01,
                   context_id=ctx_tend)
        _evaluation(mem, name="trend_rsi",
                    metrics=_metrics(n_trades=40, expectancy=0.005,
                                     profit_factor=1.50),
                    r1_pvalue=0.001,
                    bootstrap=_bootstrap(ci_low=0.001,
                                         ci_high=0.009))
        written = self._learn(mem)
        by_scope = {w.title.split("(")[-1].strip(")"): w
                    for w in written}
        self.assertEqual(by_scope["global"].evidence_class,
                         "positiva")
        self.assertEqual(by_scope["tendencia"].evidence_class,
                         "sem_evidencia")


if __name__ == "__main__":
    unittest.main()
