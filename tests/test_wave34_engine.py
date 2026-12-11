"""Testes Wave 3/4 — agente W34-ENG (motor/backtest/seletor).

Cada teste prova uma correção na causa raiz (regra anti-mascaramento,
Kauã 10/12/2026 19:35). Fixtures sintéticas; nenhum teste lê o holdout
nem escreve no banco real.
"""
import inspect
import math
import sys
import unittest
import uuid
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

import strategies.bootstrap as bootstrap_mod
import strategies.r1 as r1_mod
from learning.selector import check_criteria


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


class TestNmonths(unittest.TestCase):
    """NMONTHS — docstring vs código em strategies/bootstrap.py.

    Decisão (W34-ENG, com evidência): o lado ERRADO é a docstring.
    O critério R3 (E7/P-19) exige ``n_months >= 12`` onde n_months é
    o nº de meses DISTINTOS com ao menos 1 trade
    (``learning/selector.py``: ``FWD_MIN_MONTHS = 12`` e
    ``evidence_table(forward=True)``: ``n_months = len(months)``);
    ``learning/engine._combo_bootstrap`` e ``learning/lab`` usam o
    mesmo ``n_months`` do bootstrap. "Meses completos" no sentido
    de "mês de calendário completo (todos os dias presentes)" não
    é o que nenhum critério exige — e seria inexigível para séries
    que começam no meio do mês. "Completo" na especificação EXP-0
    refere-se à unidade de reamostragem: cada mês sorteado entra
    INTEIRO (com todos os seus trades), nunca fatiado. A correção
    é na docstring (e na mensagem de erro): 12 meses distintos com
    ao menos 1 trade cada, reamostrados inteiros.
    """

    def test_codigo_conta_meses_distintos_com_1_trade(self):
        # 12 meses distintos, 1 trade cada: o código aceita.
        rets = [0.01] * 12
        months = [f"2025-{m:02d}" for m in range(1, 13)]
        out = bootstrap_mod.block_bootstrap_expectancy(
            rets, months, n_resamples=100, seed=0)
        self.assertEqual(out["n_months"], 12)

    def test_docstring_diz_meses_distintos_e_reamostragem_inteira(self):
        doc = (bootstrap_mod.__doc__ or "").lower()
        self.assertIn("distintos", doc)
        self.assertIn("reamostragem", doc)
        # A formulação antiga ("12 meses completos" como exigência
        # de mês de calendário completo) não pode permanecer.
        self.assertNotIn("12 meses completos", doc)

    def test_mensagem_de_erro_diz_meses_distintos(self):
        with self.assertRaises(ValueError) as ctx:
            bootstrap_mod.block_bootstrap_expectancy(
                [0.01], ["2025-01"], n_resamples=10, seed=0)
        self.assertIn("distintos", str(ctx.exception))

    def test_n_months_compativel_com_criterio_r3(self):
        # O mesmo 12 do R3 (E7/P-19): o seletor e o bootstrap
        # contam a mesma coisa.
        from learning.selector import FWD_MIN_MONTHS
        self.assertEqual(bootstrap_mod.MIN_MONTHS, 12)
        self.assertEqual(FWD_MIN_MONTHS, bootstrap_mod.MIN_MONTHS)


class TestR1Unilateral(unittest.TestCase):
    """M-23 — a docstring do R1 deve dizer "unilateral"."""

    def test_docstring_do_modulo_diz_unilateral(self):
        self.assertIn("unilateral", (r1_mod.__doc__ or "").lower())

    def test_docstring_de_r1_pvalue_diz_unilateral(self):
        self.assertIn("unilateral", (r1_mod.r1_pvalue.__doc__ or "").lower())

    def test_pvalue_e_unilateral_na_pratica(self):
        # Observado acima de todas as simulações: p mínimo.
        sims = [0.0] * 99
        self.assertAlmostEqual(r1_mod.r1_pvalue(0.01, sims), 1 / 100)
        # Observado abaixo de todas as simulações: p = 1 (um teste
        # bicaudal daria p pequeno nas duas caudas).
        self.assertAlmostEqual(r1_mod.r1_pvalue(-0.01, sims), 1.0)


class TestMotivoCriterio1(unittest.TestCase):
    """M-10 — o motivo do critério 1 distingue as causas."""

    def test_bootstrap_ausente_tem_motivo_proprio(self):
        result = check_criteria(
            _good_cell(expectancy=0.005, bootstrap_ci_low=None))
        self.assertFalse(result["criterios"]["expectancia"])
        self.assertTrue(any("bootstrap ausente" in m
                            for m in result["motivos"]))
        self.assertFalse(any(
            m == "expectancia <= 0 ou limite inferior do bootstrap <= 0"
            for m in result["motivos"]))

    def test_expectancia_negativa_tem_motivo_proprio(self):
        result = check_criteria(
            _good_cell(expectancy=-0.001, bootstrap_ci_low=0.001))
        self.assertFalse(result["criterios"]["expectancia"])
        self.assertTrue(any("expectancia <= 0" in m
                            for m in result["motivos"]))

    def test_ci_inclui_zero_tem_motivo_proprio(self):
        result = check_criteria(
            _good_cell(expectancy=0.005, bootstrap_ci_low=-0.001))
        self.assertFalse(result["criterios"]["expectancia"])
        self.assertTrue(any("limite inferior do bootstrap <= 0" in m
                            for m in result["motivos"]))

class TestMotivoCriterio1(unittest.TestCase):
    """M-10 — o motivo do critério 1 distingue as causas."""

    def test_bootstrap_ausente_tem_motivo_proprio(self):
        result = check_criteria(
            _good_cell(expectancy=0.005, bootstrap_ci_low=None))
        self.assertFalse(result["criterios"]["expectancia"])
        self.assertTrue(any("bootstrap ausente" in m
                            for m in result["motivos"]))
        self.assertFalse(any(
            m == "expectancia <= 0 ou limite inferior do bootstrap <= 0"
            for m in result["motivos"]))

    def test_expectancia_negativa_tem_motivo_proprio(self):
        result = check_criteria(
            _good_cell(expectancy=-0.001, bootstrap_ci_low=0.001))
        self.assertFalse(result["criterios"]["expectancia"])
        self.assertTrue(any("expectancia <= 0" in m
                            for m in result["motivos"]))

    def test_ci_inclui_zero_tem_motivo_proprio(self):
        result = check_criteria(
            _good_cell(expectancy=0.005, bootstrap_ci_low=-0.001))
        self.assertFalse(result["criterios"]["expectancia"])
        self.assertTrue(any("limite inferior do bootstrap <= 0" in m
                            for m in result["motivos"]))

    def test_expectancia_desconhecida_tem_motivo_proprio(self):
        result = check_criteria(
            _good_cell(expectancy=None, bootstrap_ci_low=0.001))
        self.assertFalse(result["criterios"]["expectancia"])
        self.assertTrue(any("expectancia" in m.lower()
                            for m in result["motivos"]))


# ---------------------------------------------------------------------------
# M-20 / M-26 / M-27
# ---------------------------------------------------------------------------

class _StubMemory:
    """Só fetch_all — o bastante para aggregate_by_regime."""

    def __init__(self, contexts, trades):
        self._contexts = contexts
        self._trades = trades

    def fetch_all(self, table):
        if table == "contexts":
            return self._contexts
        if table == "trades":
            return self._trades
        raise ValueError(table)


class TestEngineFrozen(unittest.TestCase):
    """M-20 — learning/engine.py usa FrozenDict onde importa.

    O agregado do motor é evidência que alimenta aprendizados e
    hipóteses: devolvê-lo mutável permitia alterar os números
    depois de calculados. ``aggregate_by_regime`` (e ``_cell``)
    devolvem ``FrozenDict`` aninhado — imutável, com os mesmos
    valores de antes.
    """

    def test_cell_e_frozen_dict(self):
        from core.contracts import FrozenDict
        from learning.engine import _cell
        cell = _cell([0.01, -0.005, 0.02])
        self.assertIsInstance(cell, FrozenDict)
        self.assertEqual(cell["n_trades"], 3)
        with self.assertRaises(TypeError):
            cell["n_trades"] = 99

    def test_aggregate_by_regime_e_frozen_dict_aninhado(self):
        from core.contracts import FrozenDict
        from learning.engine import aggregate_by_regime
        mem = _StubMemory(
            [{"context_id": "c1", "regime": "tendencia"}],
            [{"strategy_name": "trend_rsi", "strategy_version": "v1.0.0",
              "symbol": "BTC", "timeframe": "1h",
              "return_net": 0.01, "exit_capital": 101.0,
              "entry_capital": 100.0, "context_id": "c1"},
             {"strategy_name": "trend_rsi", "strategy_version": "v1.0.0",
              "symbol": "BTC", "timeframe": "1h",
              "return_net": -0.005, "exit_capital": 99.5,
              "entry_capital": 100.0, "context_id": "c1"}])
        agg = aggregate_by_regime(mem, "trend_rsi", "v1.0.0",
                                  "BTC", "1h")
        self.assertIsInstance(agg, FrozenDict)
        self.assertIsInstance(agg["global"], FrozenDict)
        self.assertIsInstance(agg["por_regime"], FrozenDict)
        self.assertIsInstance(agg["por_regime"]["tendencia"], FrozenDict)
        self.assertEqual(agg["global"]["n_trades"], 2)
        self.assertEqual(agg["por_regime"]["tendencia"]["n_trades"], 2)
        with self.assertRaises(TypeError):
            agg["global"]["n_trades"] = 99
        with self.assertRaises(TypeError):
            agg["por_regime"]["tendencia"] = {}
        with self.assertRaises(TypeError):
            agg["sem_contexto"] = 1


class TestWinRateCiInformacao(unittest.TestCase):
    """M-26 (D-X13) — win_rate_ci (Wilson) vira INFORMAÇÃO no
    evidence_summary: exibido e registrado, sem criar critério
    novo. Nenhum limiar muda, nenhum veredito muda por causa dele.
    """

    def _memoria_com_avaliacao(self):
        import shutil
        import tempfile
        from datetime import datetime, timezone
        from core.contracts import (
            BootstrapResult, Costs, EvaluationRecord, ExperimentRecord,
            MarketContext, Metrics, StrategyVersion,
        )
        from core.governance import authorize
        from core.library import change_state, register_version
        from core.memory import Memory
        now = datetime(2026, 12, 10, 12, 0, tzinfo=timezone.utc)
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(lambda: shutil.rmtree(tmp, ignore_errors=True))
        mem = Memory(tmp / "mem.sqlite", project_root=tmp,
                     manifest_path=tmp / "manifest.json",
                     mirror_path=tmp / "mirror.json",
                     git_commit_fn=lambda r, m, c: "commit-" + c[:8])
        self.addCleanup(mem.close)
        costs = Costs(fee_pct=0.001, slippage_bps=5.0)
        approval = authorize(mem, "nova_versao", "Kaua", "Atlas",
                             evidence_refs=("doc",), decided_at=now,
                             action_id="nova_versao:ficticia:v1.0.0")
        register_version(mem, StrategyVersion(
            strategy_name="ficticia", version="v1.0.0", rule_text="r",
            parameters={}, required_indicators=(),
            signal_fn="strategies.trend_rsi.generate_signals",
            warm_up_lookback=21, git_commit="abc", created_at=now),
            "NOVA", approval, decided_at=now)
        for step in ("EM INVESTIGACAO", "VALIDADA"):
            approval = authorize(
                mem, "mudanca_estado_estrategia", "Kaua", "Atlas",
                evidence_refs=("doc",), decided_at=now,
                action_id=f"mudanca_estado_estrategia:ficticia:v1.0.0:{step}")
            change_state(mem, "ficticia", "v1.0.0", step, approval,
                         decided_at=now)
        exp_id = str(uuid.uuid4())
        mem.append_experiment(ExperimentRecord(
            experiment_id=exp_id, hypothesis_id=None,
            method="walk_forward_lab", segment="desenvolvimento",
            costs=costs, family_m=14, git_commit="abc",
            status="executado",
            result_summary={"n_trades": 40, "wf_windows": 6,
                            "wf_windows_pf_gt_1": 5},
            created_at=now))
        metrics = Metrics(
            total_return=0.10, total_return_gross=0.12, total_fees=0.02,
            n_trades=40, win_rate=0.55, win_rate_ci=(0.40, 0.69),
            win_rate_pvalue=0.30, sharpe_ratio=1.0, sortino_ratio=1.2,
            profit_factor=1.50, expectancy=0.005, expectancy_value=5.0,
            max_drawdown=0.10, calmar_ratio=1.0,
            buy_and_hold_return=0.05, buy_and_hold_diluted=0.05,
            time_in_market=0.8, outperformance=0.05,
            outperformance_diluted=0.05)
        mem.append_evaluation(EvaluationRecord(
            evaluation_id=str(uuid.uuid4()), strategy_name="ficticia",
            strategy_version="v1.0.0", symbol="BTC", timeframe="1h",
            segment="desenvolvimento", method="walk_forward_lab",
            warm_up=250, min_warm_up=250, costs=costs,
            periods_per_year=8760, metrics=metrics,
            r1_pvalue=0.001, r1_n_sims=1000, r1_seed=7,
            bootstrap=BootstrapResult(
                observed_expectancy=0.005, ci_low=0.001, ci_high=0.009,
                ci=0.90, n_months=12, n_resamples=10000, seed=7),
            family_m=14, experiment_id=exp_id, git_commit="abc",
            pandas_version="2.0", python_version="3.12",
            created_at=now))
        ctx = MarketContext(
            context_id=str(uuid.uuid4()), symbol="BTC", timeframe="1h",
            as_of=now, regime="tendencia", adx14=30.0,
            realized_vol_20=0.02, volume_ratio=1.0, warm_up_rows=250,
            features_version="ctx-v1")
        mem.append_context(ctx)
        return mem, ctx.context_id, now

    def test_evidence_table_carrega_win_rate_ci(self):
        from learning.selector import evidence_table
        mem, _, _ = self._memoria_com_avaliacao()
        table = evidence_table(mem, "BTC", "1h")
        glob = next(r for r in table if r["regime"] is None)
        self.assertEqual(list(glob["win_rate_ci"]), [0.40, 0.69])

    def test_recommend_exibe_win_rate_ci_no_summary(self):
        from learning.selector import recommend
        mem, ctx_id, now = self._memoria_com_avaliacao()
        rec = recommend(mem, "BTC", "1h", ctx_id, now)
        self.assertEqual(rec.action, "recomendar")
        self.assertEqual(list(rec.evidence_summary["win_rate_ci"]),
                         [0.40, 0.69])

    def test_win_rate_ci_nao_e_criterio(self):
        # A mesma célula, com win_rate_ci ótimo ou péssimo, tem o
        # mesmo veredito: o Wilson informa, não decide.
        base = check_criteria(_good_cell())
        com_ci_bom = check_criteria(
            _good_cell(win_rate_ci=(0.90, 0.99)))
        com_ci_ruim = check_criteria(
            _good_cell(win_rate_ci=(0.0, 0.10)))
        self.assertEqual(base["veredicto"], com_ci_bom["veredicto"])
        self.assertEqual(base["veredicto"], com_ci_ruim["veredicto"])


class TestCalmarMtm(unittest.TestCase):
    """M-27 (D-X9) — Calmar em base consistente MTM.

    Antes: numerador pós-liquidação (total_return) com denominador
    MTM (drawdown da equity) — mistura. Depois: numerador E
    denominador em MTM (Calmar padrão: CAGR da curva de equity MTM
    / drawdown máximo da mesma curva). O efeito é medido contra o
    valor antigo no próprio teste.
    """

    def _resultado_com_posicao_aberta(self):
        # Posição aberta no fim: MTM +10% (11000/10000), liquidação
        # +5% (o custo de saída come 5 p.p.). Equity com 253 pontos
        # (252 intervalos = 1 ano a 252 períodos/ano).
        equity = [10000.0 + (1000.0 * i / 252) for i in range(253)]
        return {
            "initial_capital": 10000.0,
            "final_capital": 10500.0,
            "final_capital_mark_to_market": 11000.0,
            "liquidation_cost": 500.0,
            "total_return": 0.05,
            "total_return_gross": 0.10,
            "total_fees": 0.0,
            "n_trades": 1,
            "win_rate": 1.0,
            "max_drawdown": 0.20,
            "buy_and_hold_return": 0.0,
            "trades": [{"return": 0.05, "return_gross": 0.10,
                        "entry_capital": 10000.0,
                        "exit_capital": 10500.0}],
            "equity": equity,
            "warm_up": 0,
        }

    def test_calmar_usa_retorno_mtm(self):
        from strategies.metrics import cagr, calmar_ratio
        res = self._resultado_com_posicao_aberta()
        novo = calmar_ratio(res, 252)
        # CAGR MTM: +10% em 1 ano / DD 20% = 0,50.
        self.assertAlmostEqual(novo, cagr(0.10, 253, 252) / 0.20)
        self.assertAlmostEqual(novo, 0.50)
        # Valor ANTIGO (mistura): CAGR pós-liquidação +5% / DD 20%.
        antigo = cagr(0.05, 253, 252) / 0.20
        self.assertAlmostEqual(antigo, 0.25)
        # Efeito medido da correção neste cenário: +0,25 (+100%).
        self.assertAlmostEqual(novo - antigo, 0.25)

    def test_docstring_documenta_base_mtm(self):
        from strategies import metrics as metrics_mod
        doc = (metrics_mod.calmar_ratio.__doc__ or "").lower()
        self.assertIn("mtm", doc)
        self.assertIn("marcado a mercado", doc)

    def test_dict_legado_sem_campos_mtm_mantem_comportamento(self):
        # Dicts antigos (só total_return, sem final_capital_*) não
        # têm como expressar o MTM: o fallback documentado é o
        # total_return — é o que os testes EXP-0 pinam (0,50).
        from strategies.metrics import calmar_ratio
        res = {"total_return": 0.21, "equity": [10000.0] * 505,
               "max_drawdown": 0.20}
        self.assertAlmostEqual(calmar_ratio(res, 252), 0.50)

    def test_compute_metrics_propagam_calmar_mtm(self):
        from strategies.metrics import compute_metrics
        res = self._resultado_com_posicao_aberta()
        out = compute_metrics(res, 252)
        self.assertAlmostEqual(out["calmar_ratio"], 0.50)


# ---------------------------------------------------------------------------
# M-07 / M-08
# ---------------------------------------------------------------------------

def _df_sinais(n, sinais, close=100.0):
    """DataFrame mínimo para run_backtest (close/signal/timestamp)."""
    return pd.DataFrame({
        "close": [close] * n,
        "signal": list(sinais),
        "timestamp": pd.date_range("2026-01-01", periods=n, freq="h",
                                   tz="UTC"),
    })


def _df_breakout(n=30):
    """Série em alta com indicadores que geram BUY por breakout."""
    closes = [100.0 + i for i in range(n)]
    return pd.DataFrame({
        "ema9": [110.0] * n, "ema21": [100.0] * n,
        "rsi14": [50.0] * n, "volume_ratio": [1.0] * n,
        "close": closes, "high": closes,
        "volume": [100.0] * n,
        "timestamp": pd.date_range("2026-01-01", periods=n, freq="h",
                                   tz="UTC"),
    })


class TestDonchianImutavel(unittest.TestCase):
    """M-07 — DONCHIAN_PERIOD=20 imutável fora da biblioteca.

    Pré-registrado (hipótese EXP-2): Donchian 20, sem otimização.
    O período é ligado à função na definição (closure): nenhum
    chamador pode passar outro valor, e reatribuir a constante do
    módulo não muda o comportamento.
    """

    def test_constante_publica_e_20(self):
        import strategies.trend_rsi_breakout as mod
        self.assertEqual(mod.DONCHIAN_PERIOD, 20)

    def test_generate_signals_so_aceita_df(self):
        import strategies.trend_rsi_breakout as mod
        params = list(inspect.signature(mod.generate_signals).parameters)
        self.assertEqual(params, ["df"])

    def test_passar_outro_periodo_e_type_error(self):
        import strategies.trend_rsi_breakout as mod
        with self.assertRaises(TypeError):
            mod.generate_signals(_df_breakout(), donchian_period=99)

    def test_reatribuir_a_constante_nao_muda_os_sinais(self):
        import strategies.trend_rsi_breakout as mod
        df = _df_breakout()
        antes = mod.generate_signals(df).tolist()
        self.assertIn("BUY", antes)
        mod.DONCHIAN_PERIOD = 99
        try:
            depois = mod.generate_signals(df).tolist()
        finally:
            mod.DONCHIAN_PERIOD = 20
        self.assertEqual(antes, depois)

    def test_periodo_efetivo_e_20(self):
        # Com 20 períodos anteriores, o breakout só existe a partir
        # da linha 20; com período 99 não haveria BUY nenhum.
        import strategies.trend_rsi_breakout as mod
        sinais = mod.generate_signals(_df_breakout(30)).tolist()
        self.assertEqual(sinais[:20], ["WAIT"] * 20)
        self.assertIn("BUY", sinais[20:])


class TestBuyUltimaLinha(unittest.TestCase):
    """M-08 — BUY na última linha não abre posição de duração zero.

    O sinal da penúltima linha executa no close da última e a
    liquidação final usa o mesmo close: trade de duração zero.
    A guarda impede abrir posição quando não há linha válida
    posterior para fechá-la; fechar posição antiga na última linha
    continua funcionando.
    """

    def test_buy_penultima_linha_nao_abre_posicao(self):
        from strategies.backtest import run_backtest
        sinais = ["WAIT"] * 10
        sinais[8] = "BUY"  # executa na linha 9 (última)
        res = run_backtest(_df_sinais(10, sinais), 10000.0,
                           fee_pct=0.001, slippage_bps=5, warm_up=0)
        self.assertEqual(res["n_trades"], 0)
        self.assertEqual(res["trades"], [])

    def test_buy_antepenultima_linha_abre_e_liquida(self):
        from strategies.backtest import run_backtest
        sinais = ["WAIT"] * 10
        sinais[7] = "BUY"  # executa na linha 8, liquida na 9
        res = run_backtest(_df_sinais(10, sinais), 10000.0,
                           fee_pct=0.001, slippage_bps=5, warm_up=0)
        self.assertEqual(res["n_trades"], 1)
        trade = res["trades"][0]
        self.assertEqual(trade["entry_idx"], 8)
        self.assertEqual(trade["exit_idx"], 9)
        self.assertGreater(trade["exit_idx"], trade["entry_idx"])

    def test_sell_na_ultima_linha_fecha_posicao_antiga(self):
        from strategies.backtest import run_backtest
        sinais = ["WAIT"] * 10
        sinais[5] = "BUY"   # executa na linha 6
        sinais[8] = "SELL"  # executa na linha 9 (última): fecha
        res = run_backtest(_df_sinais(10, sinais), 10000.0,
                           fee_pct=0.001, slippage_bps=5, warm_up=0)
        self.assertEqual(res["n_trades"], 1)
        trade = res["trades"][0]
        self.assertEqual(trade["entry_idx"], 6)
        self.assertEqual(trade["exit_idx"], 9)


# ---------------------------------------------------------------------------
# M-06 / I-70 (backtest) / I-31
# ---------------------------------------------------------------------------

class TestCustosExplicitos(unittest.TestCase):
    """M-06 + I-70 (D-X20) — o backtest legado exige custos e
    warm-up EXPLÍCITOS; a ausência falha fechado. Nada silencioso:
    nem custo zero, nem warm_up=0 implícito.
    """

    def test_run_backtest_sem_fee_recusa(self):
        from strategies.backtest import run_backtest
        with self.assertRaises(ValueError) as ctx:
            run_backtest(_df_sinais(10, ["WAIT"] * 10), 10000.0)
        self.assertIn("fee_pct", str(ctx.exception))

    def test_run_backtest_sem_slippage_recusa(self):
        from strategies.backtest import run_backtest
        with self.assertRaises(ValueError):
            run_backtest(_df_sinais(10, ["WAIT"] * 10), 10000.0,
                         fee_pct=0.001)

    def test_run_backtest_sem_warm_up_recusa(self):
        from strategies.backtest import run_backtest
        with self.assertRaises(ValueError) as ctx:
            run_backtest(_df_sinais(10, ["WAIT"] * 10), 10000.0,
                         fee_pct=0.001, slippage_bps=5)
        self.assertIn("warm_up", str(ctx.exception))

    def test_run_backtest_com_tudo_explicito_funciona(self):
        from strategies.backtest import run_backtest
        res = run_backtest(_df_sinais(10, ["WAIT"] * 10), 10000.0,
                           fee_pct=0.001, slippage_bps=5, warm_up=0)
        self.assertEqual(res["n_trades"], 0)
        self.assertEqual(res["warm_up"], 0)

    def test_evaluate_strategy_exige_parametros_explicitos(self):
        from strategies.backtest import evaluate_strategy
        df = _df_sinais(50, ["WAIT"] * 50)
        with self.assertRaises(ValueError):
            evaluate_strategy(df, 10000.0)
        out = evaluate_strategy(df, 10000.0, fee_pct=0.001,
                                slippage_bps=5, warm_up=0)
        self.assertEqual(out["full"]["n_trades"], 0)

    def test_walk_forward_exige_parametros_explicitos(self):
        from strategies.walkforward import walk_forward
        df = _df_sinais(100, ["WAIT"] * 100)
        with self.assertRaises(ValueError):
            walk_forward(df, train_size=20, test_size=10)
        out = walk_forward(df, train_size=20, test_size=10,
                           fee_pct=0.001, slippage_bps=5, warm_up=0)
        self.assertGreater(out["summary"]["n_windows"], 0)

    def test_walk_forward_lab_exige_custos_explicitos(self):
        from strategies.walkforward import walk_forward_lab
        df = pd.DataFrame({
            "open": [100.0] * 600, "high": [100.0] * 600,
            "low": [100.0] * 600, "close": [100.0] * 600,
            "volume": [10.0] * 600,
            "symbol": ["BTC"] * 600, "source": ["coinbase"] * 600,
            "timestamp": pd.date_range("2026-01-01", periods=600,
                                       freq="h", tz="UTC"),
        })

        def _sinais(d):
            return pd.Series(["WAIT"] * len(d), index=d.index)

        with self.assertRaises(ValueError):
            walk_forward_lab(df, _sinais, train_size=100, test_size=50)
        out = walk_forward_lab(df, _sinais, train_size=100, test_size=50,
                               fee_pct=0.001, slippage_bps=5)
        self.assertGreater(out["summary"]["n_windows"], 0)


class TestContinuidadeTemporal(unittest.TestCase):
    """I-31 — o backtest verifica continuidade temporal (gaps) e
    candles incompletos. Com manifesto (frequência declarada), o
    gap falha fechado; sem manifesto, a verificação é registrada
    no resultado sem vetar (sem frequência declarada não há o que
    exigir). Limiares: cripto 1,5× a granularidade; B3 1d 7 dias
    (o maior feriado observado na série 2y é 5 dias — feriado é
    calendário, não dado faltante).
    """

    def _df_com_gap(self):
        # 1h com uma hora faltando (linha 5 ausente).
        stamps = list(pd.date_range("2026-01-01", periods=10, freq="h",
                                    tz="UTC"))
        del stamps[5]
        return pd.DataFrame({
            "close": [100.0] * 9, "signal": ["WAIT"] * 9,
            "timestamp": stamps,
        })

    def test_gap_1h_com_manifesto_falha_fechado(self):
        from strategies.backtest import run_backtest
        manifest = {"symbol": "BTC", "source": "coinbase",
                    "timeframe": "1h", "granularity_seconds": 3600}
        with self.assertRaises(ValueError) as ctx:
            run_backtest(self._df_com_gap(), 10000.0, fee_pct=0.001,
                         slippage_bps=5, warm_up=0,
                         data_manifest=manifest)
        self.assertIn("gap", str(ctx.exception).lower())

    def test_gap_sem_manifesto_e_registrado_sem_vetar(self):
        from strategies.backtest import run_backtest
        res = run_backtest(self._df_com_gap(), 10000.0, fee_pct=0.001,
                           slippage_bps=5, warm_up=0)
        cont = res["continuity"]
        self.assertEqual(cont["n_gaps"], 1)
        self.assertEqual(cont["missing_periods"], 1)
        self.assertEqual(res["n_trades"], 0)

    def test_serie_regular_tem_continuidade_zero_gaps(self):
        from strategies.backtest import run_backtest
        res = run_backtest(_df_sinais(10, ["WAIT"] * 10), 10000.0,
                           fee_pct=0.001, slippage_bps=5, warm_up=0)
        self.assertEqual(res["continuity"]["n_gaps"], 0)
        self.assertEqual(res["continuity"]["missing_periods"], 0)
        self.assertEqual(res["continuity"]["median_interval_seconds"],
                         3600.0)

    def test_feriado_b3_1d_nao_e_gap(self):
        # Sex→seg (3 dias) e feriado de 5 dias (sex→qua) são
        # calendário B3, não dado faltante: não vetam.
        from strategies.backtest import run_backtest
        stamps = pd.to_datetime([
            "2025-02-27", "2025-02-28",  # qui, sex (Carnaval)
            "2025-03-05", "2025-03-06",  # qua, qui (5 dias depois)
            "2025-03-07", "2025-03-10",  # sex, seg (3 dias)
        ], utc=True)
        df = pd.DataFrame({
            "close": [100.0] * 6, "signal": ["WAIT"] * 6,
            "timestamp": stamps,
        })
        manifest = {"symbol": "PETR4", "source": "brapi",
                    "timeframe": "1d", "granularity_seconds": 86400}
        res = run_backtest(df, 10000.0, fee_pct=0.001, slippage_bps=5,
                           warm_up=0, data_manifest=manifest)
        self.assertEqual(res["continuity"]["n_gaps"], 0)

    def test_ausencia_de_uma_semana_em_b3_falha_fechado(self):
        from strategies.backtest import run_backtest
        stamps = pd.to_datetime([
            "2025-03-07", "2025-03-17",  # 10 dias sem candle
            "2025-03-18", "2025-03-19",
        ], utc=True)
        df = pd.DataFrame({
            "close": [100.0] * 4, "signal": ["WAIT"] * 4,
            "timestamp": stamps,
        })
        manifest = {"symbol": "PETR4", "source": "brapi",
                    "timeframe": "1d", "granularity_seconds": 86400}
        with self.assertRaises(ValueError):
            run_backtest(df, 10000.0, fee_pct=0.001, slippage_bps=5,
                         warm_up=0, data_manifest=manifest)

    def test_candle_incompleto_high_menor_que_low_recusado(self):
        from strategies.backtest import run_backtest
        df = _df_sinais(10, ["WAIT"] * 10)
        df["open"] = 100.0
        df["high"] = 101.0
        df["low"] = 99.0
        df.loc[5, "high"] = 98.0  # high < low: candle impossível
        with self.assertRaises(ValueError) as ctx:
            run_backtest(df, 10000.0, fee_pct=0.001, slippage_bps=5,
                         warm_up=0)
        self.assertIn("candle", str(ctx.exception).lower())

    def test_candle_com_nan_no_high_recusado(self):
        from strategies.backtest import run_backtest
        import math
        df = _df_sinais(10, ["WAIT"] * 10)
        df["open"] = 100.0
        df["high"] = 101.0
        df["low"] = 99.0
        df.loc[3, "high"] = math.nan
        with self.assertRaises(ValueError):
            run_backtest(df, 10000.0, fee_pct=0.001, slippage_bps=5,
                         warm_up=0)


# ---------------------------------------------------------------------------
# M-09 / M-11 / I-39 / I-70 (lab)
# ---------------------------------------------------------------------------

def _lab_df(n=1000):
    """Série sintética OHLCV horária (mesmo padrão do lab)."""
    import math as _math
    stamps = pd.date_range("2026-01-01", periods=n, freq="h", tz="UTC")
    close = [100.0 + 5.0 * _math.sin(i / 5.0) + 0.01 * i
             for i in range(n)]
    return pd.DataFrame({
        "timestamp": stamps, "symbol": "BTC", "source": "coinbase",
        "open": close, "high": [c * 1.01 for c in close],
        "low": [c * 0.99 for c in close], "close": close,
        "volume": [1000.0] * n,
    })


def _lab_manifest(df):
    return {
        "symbol": "BTC", "timeframe": "1h", "rows": len(df),
        "period_start": df["timestamp"].iloc[0].isoformat(),
        "period_end": df["timestamp"].iloc[-1].isoformat(),
    }


def _sinais_alternados(df):
    out = []
    for j in range(len(df)):
        if j % 20 == 0:
            out.append("BUY")
        elif j % 20 == 10:
            out.append("SELL")
        else:
            out.append("WAIT")
    return out


class _LabFixture(unittest.TestCase):
    """Base: memória temporária + hipótese + versão (lab)."""

    def _memoria_lab(self, warm_up_lookback=21):
        import shutil
        import tempfile
        from datetime import datetime, timezone
        from core.contracts import StrategyVersion
        from core.governance import authorize
        from core.memory import Memory
        from learning.lab import register_hypothesis
        now = datetime(2026, 12, 6, 12, 0, tzinfo=timezone.utc)
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(lambda: shutil.rmtree(tmp, ignore_errors=True))
        mem = Memory(tmp / "mem.sqlite", project_root=tmp,
                     manifest_path=tmp / "manifest.json",
                     mirror_path=tmp / "mirror.json",
                     git_commit_fn=lambda r, m, c: "commit-" + c[:8])
        self.addCleanup(mem.close)
        mem.append_strategy_version(StrategyVersion(
            strategy_name="trend_rsi", version="v1.0.0",
            rule_text="regra sintética de teste",
            parameters={"teste": True},
            required_indicators=("ema9", "ema21"),
            signal_fn="teste.generate_signals",
            warm_up_lookback=warm_up_lookback,
            git_commit="teste-commit", created_at=now))
        hyp = register_hypothesis(
            mem, "H sintética",
            "A estratégia sintética tem expectância positiva.",
            ("expectância > 0",))
        authorize(mem, "experimento", "Kaua", "Atlas",
                  evidence_refs=("pre-registro",),
                  action_id=f"experimento:{hyp.hypothesis_id}")
        return mem, hyp


class TestWarmUpLookbackSemente(_LabFixture):
    """M-09 — warm_up_lookback é o lookback dos indicadores.

    Os valores 21/26/21 NÃO são o warm-up do lab (200/250): são o
    maior lookback dos indicadores de cada estratégia — iguais a
    ``required_warm_up_for``. O campo estava "decorativo" porque
    nada o lia; a correção o torna portão no lab (o warm-up da
    avaliação tem de cobrir o lookback da versão registrada) e
    documenta a semântica na semente. Os valores NÃO mudam (R6: o
    banco real já os tem; mudá-los faria demos divergirem do
    histórico).
    """

    def test_valores_da_semente_sao_os_lookbacks_reais(self):
        from indicators.warmup import STRATEGY_MAX_LOOKBACK
        from scripts.seed_library import SEED_STRATEGIES
        by_name = {s["version"].strategy_name: s["version"]
                   for s in SEED_STRATEGIES}
        self.assertEqual(by_name["trend_rsi"].warm_up_lookback, 21)
        self.assertEqual(by_name["trend_rsi"].warm_up_lookback,
                         STRATEGY_MAX_LOOKBACK["TrendRSI"])
        self.assertEqual(by_name["macd"].warm_up_lookback, 26)
        self.assertEqual(by_name["macd"].warm_up_lookback,
                         STRATEGY_MAX_LOOKBACK["MACD"])
        # Breakout: max(EMA 21, RSI 14, Donchian 20) = 21.
        self.assertEqual(
            by_name["trend_rsi_breakout"].warm_up_lookback, 21)

    def test_semente_documenta_que_nao_e_o_warm_up_do_lab(self):
        import scripts.seed_library as seed_mod
        doc = (seed_mod.__doc__ or "").lower()
        self.assertIn("lookback", doc)
        self.assertIn("labconfig", doc.replace(" ", ""))

    def test_lab_recusa_warm_up_abaixo_do_lookback_da_versao(self):
        from learning.lab import LabConfig, _prepare_experiment
        mem, hyp = self._memoria_lab(warm_up_lookback=300)
        df = _lab_df(1000)
        with self.assertRaises(ValueError) as ctx:
            _prepare_experiment(
                mem, hyp, df, "trend_rsi", "v1.0.0", "BTC", "1h",
                "desenvolvimento",
                config=LabConfig(git_commit="teste", warm_up=250),
                data_manifest=_lab_manifest(df),
                warmup_proof_override_synthetic=True)
        self.assertIn("lookback", str(ctx.exception))


class TestRegimeIndefinido(unittest.TestCase):
    """M-11 — o terceiro regime tem tratamento explícito.

    Evidência (banco real, mode=ro, 11/12/2026): 21.014 contextos,
    0 "indefinido" (10.682 consolidação + 10.332 tendência). O
    regime existe no contrato ctx-v1 (ADX NaN → "indefinido") e
    NÃO pode ser removido sem tocar ``learning/context.py`` e
    ``core/contracts.py`` (fora do escopo deste agente) — e sem
    quebrar o teste que espera a linha na tabela. O tratamento
    explícito: a célula "indefinido" nunca aprova (veto
    fail-closed em ``check_criteria``) e nunca conta como regime
    positivo no A11 (só tendência/consolidação contam).
    """

    def test_celula_indefinido_nunca_aprova(self):
        result = check_criteria(_good_cell(regime="indefinido"))
        self.assertEqual(result["veredicto"], "sem_evidencia")
        self.assertTrue(any("indefinido" in m
                            for m in result["motivos"]))

    def test_indefinido_nao_conta_para_a11(self):
        from learning.selector import check_criteria_forward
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
                {"regime": "indefinido", "n_trades": 20,
                 "expectancy": 0.006},
            ],
            "outperformance_diluted": 0.02, "fee_pct": 0.001,
            "evaluation_id": "ev-1",
        }
        result = check_criteria_forward(cell, "F3")
        self.assertFalse(result["criterios"]["A11"])
        self.assertEqual(result["veredicto"], "inconclusivo")

    def test_dois_regimes_reais_aprovam_a11(self):
        from learning.selector import check_criteria_forward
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
        result = check_criteria_forward(cell, "F3")
        self.assertTrue(result["criterios"]["A11"])


class TestEstadoDesconhecidoVeta(unittest.TestCase):
    """I-39 — estado desconhecido (None) veta, falha fechada.

    Antes: só ``state == "REPROVADA"`` vetava; ``None`` (versão
    sem estado na biblioteca) seguia para os critérios e podia ser
    aprovado. Depois: ``None`` explícito veta em ``check_criteria``
    e no caminho forward. O default do parâmetro (biblioteca não
    consultada — caminho dos testes unitários de critérios) segue
    sem veto, por sentinela explícita.
    """

    def test_check_criteria_veta_none_explicito(self):
        result = check_criteria(_good_cell(), library_state=None)
        self.assertEqual(result["veredicto"], "sem_evidencia")
        self.assertTrue(any("desconhecido" in m
                            for m in result["motivos"]))

    def test_check_criteria_sem_estado_consultado_nao_veta(self):
        # Sem library_state (default): só os critérios decidem.
        result = check_criteria(_good_cell())
        self.assertEqual(result["veredicto"], "aprovada")

    def test_check_criteria_estados_conhecidos_nao_reprovada_passam(self):
        for state in ("NOVA", "EM INVESTIGACAO", "VALIDADA",
                      "EM MONITORAMENTO"):
            result = check_criteria(_good_cell(), library_state=state)
            self.assertEqual(result["veredicto"], "aprovada",
                             f"estado {state} não deveria bloquear")


class TestPortaoWarmupLab(_LabFixture):
    """I-70 (D-X20) — a prova de warm-up é portão no lab.

    ``_prepare_experiment`` comprova o warm-up com ``verify_warmup``
    antes de qualquer cálculo: série curta demais para comprovar
    ou prova reprovada recusam a avaliação (falha fechada). Jobs
    sintéticos passam só por override EXPLÍCITO
    (``warmup_proof_override_synthetic=True``, registrado no
    descritor — mesmo padrão do D-X6 para o WF). A prova fica
    registrada no ``result_summary``.
    """

    def test_serie_curta_demais_para_comprovar_recusa(self):
        from learning.lab import LabConfig, _prepare_experiment
        mem, hyp = self._memoria_lab()
        df = _lab_df(400)  # 400 < 2*250 + 1: incomprovável
        with self.assertRaises(ValueError) as ctx:
            _prepare_experiment(
                mem, hyp, df, "trend_rsi", "v1.0.0", "BTC", "1h",
                "desenvolvimento",
                config=LabConfig(git_commit="teste"),
                data_manifest=_lab_manifest(df))
        self.assertIn("warm-up", str(ctx.exception))

    def test_serie_longa_comprova_e_registra_a_prova(self):
        from learning.lab import LabConfig, _prepare_experiment
        mem, hyp = self._memoria_lab()
        df = _lab_df(1000)
        prep = _prepare_experiment(
            mem, hyp, df, "trend_rsi", "v1.0.0", "BTC", "1h",
            "desenvolvimento", config=LabConfig(git_commit="teste"),
            data_manifest=_lab_manifest(df))
        proof = prep["warmup_proof"]
        self.assertTrue(proof["ok"])
        self.assertEqual(proof["warm_up"], 250)
        self.assertLessEqual(proof["max_error"], 1e-6)

    def test_override_sintetico_explicito_registra_no_descritor(self):
        from learning.lab import LabConfig, _prepare_experiment
        mem, hyp = self._memoria_lab()
        df = _lab_df(400)
        prep = _prepare_experiment(
            mem, hyp, df, "trend_rsi", "v1.0.0", "BTC", "1h",
            "desenvolvimento", config=LabConfig(git_commit="teste"),
            data_manifest=_lab_manifest(df),
            warmup_proof_override_synthetic=True)
        self.assertTrue(
            prep["descriptor"]["warmup_proof_override_synthetic"])
        self.assertIsNone(prep["warmup_proof"])

    def test_run_experiment_registra_prova_no_summary(self):
        import json
        from learning.lab import LabConfig, run_experiment
        mem, hyp = self._memoria_lab()
        df = _lab_df(1000)
        out = run_experiment(
            mem, hyp, df, _sinais_alternados, "trend_rsi", "v1.0.0",
            "BTC", "1h", "desenvolvimento",
            config=LabConfig(git_commit="teste", r1_n_sims=100,
                             wf_train_size=100, wf_test_size=50),
            data_manifest=_lab_manifest(df),
            wf_override_synthetic=True)
        row = mem.get_row("experiments", "experiment_id",
                          out["experiment_id"])
        summary = json.loads(row["result_summary_json"])
        self.assertTrue(summary["warmup_proof"]["ok"])
        self.assertEqual(summary["required_warm_up"], 200)


# ---------------------------------------------------------------------------
# I-27
# ---------------------------------------------------------------------------

class TestReconciliacaoLegadoLab(unittest.TestCase):
    """I-27 — o caminho legado é RECONCILIADO, não arquivado.

    O experimento controlado (11/12/2026, MACD BTC 1h, dados 2y)
    provou que legado e lab concordam no mesmo período
    (DESCARTAR); a divergência vs o relatório do lab 4y é o
    PERÍODO, não o método. Este teste pina os números do legado
    (59 trades, média -5,05%, PF 0,722, DESCARTAR; full -12,7%,
    74 trades) — se o legado divergir do lab de novo, o teste
    quebra. O caminho legado é o pipeline pinado por
    test_exp0_audit (condição do Atlas): arquivá-lo quebraria
    3 arquivos de teste.
    """

    def test_numeros_macd_btc_1h_reproduzem_o_relatorio(self):
        sys.path.insert(0, str(PROJECT_ROOT / "scripts"))
        from reevaluate import evaluate_one
        res = evaluate_one("BTC", "coinbase", "1h", 4320, 2160, 8760,
                           "n/a")
        macd = res["strategies"]["MACD"]
        wf = macd["walk_forward"]["summary"]
        self.assertEqual(wf["test_total_trades"], 59)
        self.assertAlmostEqual(wf["test_mean_return"], -0.0505,
                               places=3)
        self.assertAlmostEqual(wf["test_pooled_profit_factor"], 0.722,
                               places=2)
        self.assertTrue(macd["verdict"].startswith("DESCARTAR"))
        self.assertAlmostEqual(macd["full"]["total_return"], -0.127,
                               places=2)
        self.assertEqual(macd["full"]["n_trades"], 74)

    def test_constante_de_reconciliacao_documenta_a_conclusao(self):
        sys.path.insert(0, str(PROJECT_ROOT / "scripts"))
        from reevaluate import OUT_PATH, RECONCILIACAO_LAB
        self.assertEqual(RECONCILIACAO_LAB["legado_warm_up_0"]["trades"],
                         59)
        self.assertEqual(RECONCILIACAO_LAB["lab_warm_up_0"],
                         "idêntico ao legado")
        self.assertEqual(RECONCILIACAO_LAB["lab_4y"]["profit_factor"],
                         1.70)
        self.assertIn("PERÍODO", RECONCILIACAO_LAB["conclusao"])
        self.assertEqual(OUT_PATH.name,
                         "reevaluation_2026-12-11.json")
        self.assertTrue(
            (PROJECT_ROOT / "storage" / "reports"
             / "reevaluation_2026-12-06.json").exists())


if __name__ == "__main__":
    unittest.main()
