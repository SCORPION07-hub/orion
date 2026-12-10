"""Testes do seletor inteligente (Fase 3, sub-etapa 3.4).

Cobertura:
- ``check_criteria``: os 8 critérios conjuntivos da §7.2, um por
  um, mais a precedência da biblioteca (REPROVADA nunca aprova);
- ``evidence_table``: linha global + linhas por regime, e a
  avaliação mais recente prevalecendo;
- ``recommend``: ficar_de_fora com os números reais de EXP-1,
  simular/recomendar nos dois sentidos com dados sintéticos, e a
  qualificação por regime (sem afirmação com < 30 trades).

Bancos temporários (``tempfile``); nunca toca no banco real.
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
    MarketContext,
    Metrics,
    StrategyState,
    StrategyVersion,
    TradeRecord,
)
from core.governance import authorize  # noqa: E402
from core.library import change_state, current_state, register_version  # noqa: E402
from core.memory import Memory  # noqa: E402
from learning.selector import check_criteria, evidence_table, recommend  # noqa: E402

NOW = datetime(2026, 12, 7, 12, 0, tzinfo=timezone.utc)
COSTS = Costs(fee_pct=0.001, slippage_bps=5.0)
COSTS_ZERO = Costs(fee_pct=0.0, slippage_bps=0.0)


def make_memory(testcase):
    tmp = Path(tempfile.mkdtemp())
    testcase.addCleanup(lambda: shutil.rmtree(tmp, ignore_errors=True))
    mem = Memory(tmp / "mem.sqlite", project_root=tmp,
                 manifest_path=tmp / "manifest.json",
                 mirror_path=tmp / "mirror.json",
                 git_commit_fn=lambda r, m, c: "commit-" + c[:8])
    testcase.addCleanup(mem.close)
    return mem


def _approve(mem, scope, action_id):
    return authorize(mem, scope, "Kaua", "Atlas",
                     evidence_refs=("doc",), decided_at=NOW,
                     action_id=action_id)


def register(mem, name, version, state):
    """Registra uma versão e a deixa no estado pedido.

    Segue as transições permitidas (§4.2): NOVA -> EM INVESTIGACAO
    -> VALIDADA -> EM MONITORAMENTO; qualquer estado -> REPROVADA.
    """
    approval = _approve(mem, "nova_versao",
                        f"nova_versao:{name}:{version}")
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
        approval = _approve(
            mem, "mudanca_estado_estrategia",
            f"mudanca_estado_estrategia:{name}:{version}:{step}")
        change_state(mem, name, version, step, approval, decided_at=NOW)


def _metrics(**overrides):
    fields = {
        "total_return": 0.10,
        "total_return_gross": 0.12,
        "total_fees": 0.02,
        "n_trades": 40,
        "win_rate": 0.55,
        "win_rate_ci": (0.40, 0.69),
        "win_rate_pvalue": 0.30,
        "sharpe_ratio": 1.0,
        "sortino_ratio": 1.2,
        "profit_factor": 1.50,
        "expectancy": 0.005,
        "expectancy_value": 5.0,
        "max_drawdown": 0.10,
        "calmar_ratio": 1.0,
        "buy_and_hold_return": 0.05,
        "buy_and_hold_diluted": 0.05,
        "time_in_market": 0.8,
        "outperformance": 0.05,
        "outperformance_diluted": 0.05,
    }
    fields.update(overrides)
    return Metrics(**fields)


def _bootstrap(**overrides):
    fields = {"observed_expectancy": 0.005, "ci_low": 0.001,
              "ci_high": 0.009, "ci": 0.90, "n_months": 12,
              "n_resamples": 10000, "seed": 7}
    fields.update(overrides)
    return BootstrapResult(**fields)


def _experiment(mem, wf_windows=6, wf_pf_gt_1=5, family_m=14):
    exp = ExperimentRecord(
        experiment_id=str(uuid.uuid4()), hypothesis_id=None,
        method="walk_forward_lab", segment="desenvolvimento",
        costs=COSTS, family_m=family_m, git_commit="abc",
        status="executado",
        result_summary={"n_trades": 40, "wf_windows": wf_windows,
                        "wf_windows_pf_gt_1": wf_pf_gt_1},
        created_at=NOW)
    mem.append_experiment(exp)
    return exp.experiment_id


def _evaluation(mem, name="ficticia", version="v1.0.0", symbol="BTC",
                timeframe="1h", experiment_id=None, costs=COSTS,
                family_m=14, r1_pvalue=0.001, metrics=None,
                bootstrap=None):
    ev = EvaluationRecord(
        evaluation_id=str(uuid.uuid4()), strategy_name=name,
        strategy_version=version, symbol=symbol, timeframe=timeframe,
        segment="desenvolvimento", method="walk_forward_lab",
        warm_up=250, min_warm_up=250, costs=costs,
        periods_per_year=8760, metrics=metrics or _metrics(),
        r1_pvalue=r1_pvalue, r1_n_sims=1000, r1_seed=7,
        bootstrap=_bootstrap() if bootstrap is None else bootstrap,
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
           timeframe="1h", return_net=0.01, context_id=None):
    trade = TradeRecord(
        trade_id=str(uuid.uuid4()), strategy_name=name,
        strategy_version=version, symbol=symbol, timeframe=timeframe,
        entry_time=NOW, exit_time=NOW, entry_price=100.0,
        exit_price=100.0 * (1 + return_net), entry_idx=0, exit_idx=1,
        return_net=return_net, return_gross=return_net, fees=0.001,
        entry_capital=100.0, exit_capital=100.0 * (1 + return_net),
        origin="simulada", costs=COSTS, context_id=context_id,
        experiment_id=None, git_commit="abc", created_at=NOW)
    mem.append_trade(trade)
    return trade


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


class TestCheckCriteria(unittest.TestCase):
    def test_celula_boa_aprovada(self):
        result = check_criteria(_good_cell())
        self.assertEqual(result["veredicto"], "aprovada")
        self.assertTrue(all(v is not False
                            for v in result["criterios"].values()))
        self.assertIsNone(result["criterios"]["amostra_regime"])
        self.assertEqual(result["motivos"], [])

    def test_expectancia_negativa_reprova(self):
        result = check_criteria(_good_cell(expectancy=-0.001))
        self.assertEqual(result["veredicto"], "sem_evidencia")
        self.assertFalse(result["criterios"]["expectancia"])
        self.assertTrue(any("expectancia" in m.lower()
                            for m in result["motivos"]))

    def test_bootstrap_sem_limite_inferior_positivo_reprova(self):
        result = check_criteria(_good_cell(bootstrap_ci_low=-0.001))
        self.assertEqual(result["veredicto"], "sem_evidencia")
        self.assertFalse(result["criterios"]["expectancia"])

    def test_bootstrap_ausente_reprova(self):
        result = check_criteria(_good_cell(bootstrap_ci_low=None))
        self.assertEqual(result["veredicto"], "sem_evidencia")
        self.assertFalse(result["criterios"]["expectancia"])

    def test_profit_factor_baixo_reprova(self):
        result = check_criteria(_good_cell(profit_factor=1.10))
        self.assertEqual(result["veredicto"], "sem_evidencia")
        self.assertFalse(result["criterios"]["profit_factor"])

    def test_r1_sem_correcao_de_familia_nao_aprova(self):
        # p bruto 0,04 parece significativo — mas com família 2m
        # (m=14) o p corrigido é min(1, 0,04*28) = 1,0: reprovado.
        result = check_criteria(_good_cell(r1_pvalue=0.04, family_m=14))
        self.assertEqual(result["veredicto"], "sem_evidencia")
        self.assertFalse(result["criterios"]["r1"])
        self.assertTrue(any("Bonferroni" in m for m in result["motivos"]))

    def test_r1_corrigido_aprova_quando_significativo(self):
        # p bruto 0,001 * 28 = 0,028 < 0,05: passa.
        result = check_criteria(_good_cell(r1_pvalue=0.001, family_m=14))
        self.assertEqual(result["veredicto"], "aprovada")

    def test_r1_sem_family_m_reprova(self):
        result = check_criteria(_good_cell(family_m=None))
        self.assertEqual(result["veredicto"], "sem_evidencia")
        self.assertFalse(result["criterios"]["r1"])

    def test_walk_forward_inconsistente_reprova(self):
        result = check_criteria(_good_cell(wf_windows_pf_gt_1=3))
        self.assertEqual(result["veredicto"], "sem_evidencia")
        self.assertFalse(result["criterios"]["walk_forward"])

    def test_walk_forward_ausente_reprova(self):
        result = check_criteria(_good_cell(wf_windows=None,
                                           wf_windows_pf_gt_1=None))
        self.assertEqual(result["veredicto"], "sem_evidencia")
        self.assertFalse(result["criterios"]["walk_forward"])

    def test_drawdown_alto_reprova(self):
        result = check_criteria(_good_cell(max_drawdown=0.57))
        self.assertEqual(result["veredicto"], "sem_evidencia")
        self.assertFalse(result["criterios"]["drawdown"])

    def test_amostra_global_pequena_reprova(self):
        result = check_criteria(_good_cell(n_trades=29))
        self.assertEqual(result["veredicto"], "sem_evidencia")
        self.assertFalse(result["criterios"]["amostra_global"])

    def test_custos_zero_reprova(self):
        result = check_criteria(_good_cell(fee_pct=0.0))
        self.assertEqual(result["veredicto"], "sem_evidencia")
        self.assertFalse(result["criterios"]["custos"])
        self.assertIn("custos ausentes", result["motivos"])

    def test_amostra_regime_so_aplica_com_regime(self):
        cell = _good_cell(regime="tendencia", n_trades=10)
        result = check_criteria(cell)
        self.assertEqual(result["veredicto"], "sem_evidencia")
        self.assertFalse(result["criterios"]["amostra_regime"])
        self.assertFalse(result["criterios"]["amostra_global"])

    def test_amostra_regime_nao_bloqueia_aprovacao_global(self):
        # §7.2 item 8: o mínimo por regime só vale para afirmações
        # sobre o regime — a linha global (regime None) não o exige.
        cell = _good_cell(regime=None, n_trades=40)
        result = check_criteria(cell)
        self.assertIsNone(result["criterios"]["amostra_regime"])
        self.assertEqual(result["veredicto"], "aprovada")

    def test_reprovada_na_biblioteca_nunca_aprova(self):
        result = check_criteria(_good_cell(), library_state="REPROVADA")
        self.assertEqual(result["veredicto"], "sem_evidencia")
        self.assertIn("estratégia REPROVADA na biblioteca",
                      result["motivos"])

    def test_outros_estados_nao_bloqueiam(self):
        for state in ("NOVA", "EM INVESTIGACAO", "VALIDADA",
                      "EM MONITORAMENTO"):
            result = check_criteria(_good_cell(), library_state=state)
            self.assertEqual(result["veredicto"], "aprovada",
                             f"estado {state} não deveria bloquear")


class TestEvidenceTable(unittest.TestCase):
    def setUp(self):
        self.mem = make_memory(self)
        register(self.mem, "ficticia", "v1.0.0", "EM INVESTIGACAO")
        self.ctx_tend = _context(self.mem, "tendencia")
        self.ctx_cons = _context(self.mem, "consolidacao")
        exp_id = _experiment(self.mem)
        self.ev = _evaluation(self.mem, experiment_id=exp_id)
        # 3 trades em tendência (+0,02 / +0,02 / -0,01) e
        # 2 em consolidação (-0,01 / -0,01).
        _trade(self.mem, return_net=0.02, context_id=self.ctx_tend)
        _trade(self.mem, return_net=0.02, context_id=self.ctx_tend)
        _trade(self.mem, return_net=-0.01, context_id=self.ctx_tend)
        _trade(self.mem, return_net=-0.01, context_id=self.ctx_cons)
        _trade(self.mem, return_net=-0.01, context_id=self.ctx_cons)

    def test_linha_global_com_dados_da_avaliacao(self):
        table = evidence_table(self.mem, "BTC", "1h")
        globais = [r for r in table if r["regime"] is None]
        self.assertEqual(len(globais), 1)
        row = globais[0]
        self.assertEqual(row["strategy_name"], "ficticia")
        self.assertEqual(row["n_trades"], 40)
        self.assertEqual(row["expectancy"], 0.005)
        self.assertEqual(row["profit_factor"], 1.50)
        self.assertEqual(row["max_drawdown"], 0.10)
        self.assertEqual(row["r1_pvalue"], 0.001)  # bruto, como gravado
        self.assertEqual(row["bootstrap_ci_low"], 0.001)
        self.assertEqual(row["bootstrap_ci_high"], 0.009)
        self.assertEqual(row["family_m"], 14)
        self.assertEqual(row["wf_windows"], 6)
        self.assertEqual(row["wf_windows_pf_gt_1"], 5)
        self.assertEqual(row["evaluation_id"], self.ev.evaluation_id)

    def test_linhas_por_regime_com_numeros_dos_trades(self):
        table = evidence_table(self.mem, "BTC", "1h")
        by_regime = {r["regime"]: r for r in table
                     if r["regime"] is not None}
        self.assertEqual(set(by_regime), {"tendencia", "consolidacao",
                                          "indefinido"})
        tend = by_regime["tendencia"]
        self.assertEqual(tend["n_trades"], 3)
        self.assertAlmostEqual(tend["expectancy"], 0.01)  # (0,02+0,02-0,01)/3
        self.assertAlmostEqual(tend["profit_factor"], 4.0)  # 0,04/0,01
        self.assertAlmostEqual(tend["win_rate"], 2 / 3)
        cons = by_regime["consolidacao"]
        self.assertEqual(cons["n_trades"], 2)
        self.assertAlmostEqual(cons["expectancy"], -0.01)
        self.assertAlmostEqual(cons["profit_factor"], 0.0)
        self.assertAlmostEqual(cons["win_rate"], 0.0)
        indef = by_regime["indefinido"]
        self.assertEqual(indef["n_trades"], 0)
        self.assertIsNone(indef["expectancy"])
        self.assertIsNone(indef["profit_factor"])
        self.assertIsNone(indef["win_rate"])

    def test_linhas_de_regime_herdam_evidencia_global(self):
        table = evidence_table(self.mem, "BTC", "1h")
        tend = next(r for r in table if r["regime"] == "tendencia")
        self.assertEqual(tend["r1_pvalue"], 0.001)
        self.assertEqual(tend["bootstrap_ci_low"], 0.001)
        self.assertEqual(tend["family_m"], 14)
        self.assertEqual(tend["wf_windows"], 6)
        self.assertEqual(tend["wf_windows_pf_gt_1"], 5)
        self.assertEqual(tend["evaluation_id"], self.ev.evaluation_id)

    def test_latest_wins(self):
        # Segunda avaliação, mais recente, com números diferentes:
        # é ela que aparece na linha global.
        exp_id = _experiment(self.mem, wf_pf_gt_1=4)
        ev2 = _evaluation(
            self.mem, experiment_id=exp_id, r1_pvalue=0.002,
            metrics=_metrics(n_trades=55, expectancy=0.009,
                             profit_factor=1.80, max_drawdown=0.12))
        table = evidence_table(self.mem, "BTC", "1h")
        globais = [r for r in table if r["regime"] is None]
        self.assertEqual(len(globais), 1)
        self.assertEqual(globais[0]["evaluation_id"],
                         ev2.evaluation_id)
        self.assertEqual(globais[0]["n_trades"], 55)
        self.assertEqual(globais[0]["profit_factor"], 1.80)
        self.assertEqual(globais[0]["r1_pvalue"], 0.002)

    def test_filtro_por_symbol_e_timeframe(self):
        _evaluation(self.mem, symbol="ETH", timeframe="1h")
        table = evidence_table(self.mem, symbol="ETH")
        self.assertEqual({r["symbol"] for r in table}, {"ETH"})
        table = evidence_table(self.mem, symbol="BTC", timeframe="1d")
        self.assertEqual(table, [])

    def test_sem_experimento_wf_none(self):
        register(self.mem, "outra", "v2.0.0", "NOVA")
        _evaluation(self.mem, name="outra", version="v2.0.0",
                    experiment_id=None)
        table = evidence_table(self.mem, "BTC", "1h")
        row = next(r for r in table
                   if r["strategy_name"] == "outra"
                   and r["regime"] is None)
        self.assertIsNone(row["wf_windows"])
        self.assertIsNone(row["wf_windows_pf_gt_1"])


class TestRecommendExp1(unittest.TestCase):
    """Com os números reais de EXP-1, o seletor fica de fora."""

    def setUp(self):
        self.mem = make_memory(self)
        register(self.mem, "trend_rsi", "v1.0.0", "REPROVADA")
        register(self.mem, "macd", "v1.0.0", "EM INVESTIGACAO")
        self.ctx_id = _context(self.mem, "tendencia")
        # EXP-1 (desenvolvimento): TrendRSI 379 trades, exp. -0,0017,
        # PF 0,79, R1 p=0,5055; MACD 72 trades, exp. 0,0073, PF 1,31,
        # R1 p=0,2517. Família m=14 (2m = 28 tentativas).
        exp_tr = _experiment(self.mem, wf_windows=6, wf_pf_gt_1=1)
        _evaluation(
            self.mem, name="trend_rsi", version="v1.0.0",
            experiment_id=exp_tr, r1_pvalue=0.5055,
            metrics=_metrics(n_trades=379, expectancy=-0.0017,
                             profit_factor=0.79, max_drawdown=0.60,
                             win_rate=0.40),
            bootstrap=_bootstrap(observed_expectancy=-0.0017,
                                 ci_low=-0.004, ci_high=0.001))
        exp_macd = _experiment(self.mem, wf_windows=6, wf_pf_gt_1=2)
        _evaluation(
            self.mem, name="macd", version="v1.0.0",
            experiment_id=exp_macd, r1_pvalue=0.2517,
            metrics=_metrics(n_trades=72, expectancy=0.0073,
                             profit_factor=1.31, max_drawdown=0.35,
                             win_rate=0.50),
            bootstrap=_bootstrap(observed_expectancy=0.0073,
                                 ci_low=0.002, ci_high=0.012))

    def test_ficar_de_fora_para_tudo(self):
        rec = recommend(self.mem, "BTC", "1h", self.ctx_id, NOW)
        self.assertEqual(rec.action, "ficar_de_fora")
        self.assertIsNone(rec.strategy_name)
        self.assertIsNone(rec.strategy_version)
        self.assertEqual(rec.evidence_summary["motivo"], "sem evidencia")
        self.assertEqual(rec.evidence_summary["avaliacoes"], 2)
        self.assertIsNone(rec.approved_by)
        self.assertIn("não é uma ordem", rec.risk_note)
        self.assertEqual(self.mem.count("recommendations"), 1)

    def test_ficar_de_fora_sem_avaliacoes(self):
        mem2 = make_memory(self)
        ctx_id = _context(mem2, "tendencia")
        rec = recommend(mem2, "BTC", "1h", ctx_id, NOW)
        self.assertEqual(rec.action, "ficar_de_fora")
        self.assertEqual(rec.evidence_summary["avaliacoes"], 0)


class TestRecommendSintetico(unittest.TestCase):
    """Nos dois sentidos: a mesma estratégia fictícia que passa em
    tudo vira 'simular' em investigação e 'recomendar' validada."""

    def _setup_passing(self, state):
        mem = make_memory(self)
        register(mem, "ficticia", "v1.0.0", state)
        ctx_id = _context(mem, "tendencia")
        exp_id = _experiment(mem, wf_windows=6, wf_pf_gt_1=5)
        _evaluation(mem, experiment_id=exp_id)
        return mem, ctx_id

    def test_em_investigacao_simular(self):
        mem, ctx_id = self._setup_passing("EM INVESTIGACAO")
        rec = recommend(mem, "BTC", "1h", ctx_id, NOW)
        self.assertEqual(rec.action, "simular")
        self.assertEqual(rec.strategy_name, "ficticia")
        self.assertEqual(rec.strategy_version, "v1.0.0")
        self.assertEqual(rec.evidence_summary["n_trades"], 40)
        self.assertEqual(rec.evidence_summary["profit_factor"], 1.50)
        self.assertEqual(rec.evidence_summary["bootstrap_ci_low"], 0.001)
        self.assertIn("Drawdown máximo", rec.risk_note)
        self.assertIn("não é uma ordem", rec.risk_note)

    def test_validada_recomendar(self):
        mem, ctx_id = self._setup_passing("VALIDADA")
        rec = recommend(mem, "BTC", "1h", ctx_id, NOW)
        self.assertEqual(rec.action, "recomendar")
        self.assertEqual(rec.strategy_name, "ficticia")

    def test_nova_e_em_monitoramento_simulam(self):
        for state in ("NOVA", "EM MONITORAMENTO"):
            mem, ctx_id = self._setup_passing(state)
            rec = recommend(mem, "BTC", "1h", ctx_id, NOW)
            self.assertEqual(rec.action, "simular",
                             f"estado {state} deveria simular")

    def test_melhor_bootstrap_vence(self):
        mem = make_memory(self)
        register(mem, "ficticia", "v1.0.0", "EM INVESTIGACAO")
        register(mem, "outra", "v2.0.0", "EM INVESTIGACAO")
        ctx_id = _context(mem, "tendencia")
        exp1 = _experiment(mem)
        _evaluation(mem, experiment_id=exp1,
                    bootstrap=_bootstrap(ci_low=0.001))
        exp2 = _experiment(mem)
        _evaluation(mem, name="outra", version="v2.0.0",
                    experiment_id=exp2,
                    bootstrap=_bootstrap(ci_low=0.005))
        rec = recommend(mem, "BTC", "1h", ctx_id, NOW)
        self.assertEqual(rec.strategy_name, "outra")
        self.assertEqual(rec.action, "simular")


class TestRecommendRegime(unittest.TestCase):
    def test_aprovada_global_sem_amostra_no_regime_atual(self):
        mem = make_memory(self)
        register(mem, "ficticia", "v1.0.0", "EM INVESTIGACAO")
        ctx_tend = _context(mem, "tendencia")
        exp_id = _experiment(mem)
        _evaluation(mem, experiment_id=exp_id)
        # Só 10 trades no regime atual (tendência): insuficiente
        # para qualquer afirmação sobre o regime (§7.2, item 8).
        for _ in range(10):
            _trade(mem, return_net=0.02, context_id=ctx_tend)
        rec = recommend(mem, "BTC", "1h", ctx_tend, NOW)
        self.assertEqual(rec.action, "simular")
        self.assertEqual(rec.evidence_summary["regime_evidence"],
                         "sem evidencia")
        self.assertIn("Sem afirmação sobre o regime atual por amostra "
                      "insuficiente", rec.risk_note)

    def test_aprovada_global_com_amostra_no_regime_atual(self):
        mem = make_memory(self)
        register(mem, "ficticia", "v1.0.0", "EM INVESTIGACAO")
        ctx_tend = _context(mem, "tendencia")
        exp_id = _experiment(mem)
        _evaluation(mem, experiment_id=exp_id)
        for _ in range(30):
            _trade(mem, return_net=0.02, context_id=ctx_tend)
        rec = recommend(mem, "BTC", "1h", ctx_tend, NOW)
        self.assertEqual(rec.action, "simular")
        self.assertEqual(rec.evidence_summary["regime_evidence"],
                         "com evidencia")
        self.assertNotIn("amostra insuficiente", rec.risk_note)

    def test_contexto_inexistente_erro(self):
        mem = make_memory(self)
        register(mem, "ficticia", "v1.0.0", "EM INVESTIGACAO")
        exp_id = _experiment(mem)
        _evaluation(mem, experiment_id=exp_id)
        with self.assertRaises(ValueError):
            recommend(mem, "BTC", "1h", "contexto-que-nao-existe", NOW)


if __name__ == "__main__":
    unittest.main()
