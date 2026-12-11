"""Testes de regressão do B5 — Fase 3, Etapa 1 (Especialista 2).

Cobre o pacote B5 (plano §3.3; revisão integrada §2; Fase 4 §4.1.3):

- ``bootstrap_eval_detailed`` distingue as 4 causas de ``None`` (I13):
  sem trades, poucos meses, listas com tamanhos diferentes e ``ci``
  inválido — as duas últimas levantam ``BootstrapEntradaInvalida``,
  nunca viram ``None`` silencioso;
- ``_verdict`` só devolve "com evidência de vantagem" com expectância
  > 0, PF > 1 (ou PF indefinido por ausência de perdas), bootstrap
  ``ok`` com ``ci_low > 0`` E R1 corrigido (Bonferroni) < 0,05;
  vocabulário fechado de 3 veredictos;
- ``_global_confidence`` sem o ``or 0``: ``media`` exige bootstrap
  ``ok`` com ``ci_low > 0``; ``alta`` exige ainda validação (I15).
  P-35 (Wave 2b): a função legada foi removida; a confiança deriva
  da classe de evidência (``confidence_for_evidence_class``) e as
  mesmas propriedades são fixadas por essa via, com a perna do R1
  explícita;
- ``learn()`` fim a fim: nenhum aprendizado afirma vantagem sem IC;
  célula de regime declara "IC global da combinação; sem IC próprio
  da célula";
- B5b: ``propose_hypotheses`` cita o IC no texto da hipótese;
- replay dos 14 aprendizados afetados (§5 do diagnóstico): com o
  motor corrigido, todos passam a produzir "sem evidência de
  vantagem" e nenhuma hipótese motora nasce deles.

Bancos temporários; nunca toca em storage/memory/orion_memory.sqlite.
"""
import shutil
import subprocess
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
from core.governance import authorize  # noqa: E402
from core.memory import Memory  # noqa: E402
from learning.adapters import (  # noqa: E402
    BootstrapEntradaInvalida,
    bootstrap_eval,
    bootstrap_eval_detailed,
)
from learning.engine import (  # noqa: E402
    _verdict,
    learn,
    propose_hypotheses,
)
from learning.lab import (  # noqa: E402
    classify_evidence,
    confidence_for_evidence_class,
)

NOW = datetime(2026, 12, 7, 12, 0, tzinfo=timezone.utc)
# Hipótese declarada das rodadas de learn() nestes testes
# (G1/P-11: learn() exige aprovação vinculada a ela).
HYP_LEARN = "b1b91b0a-95af-445f-9b27-e1b5af426758"


def _aprovar_learn(mem):
    """Aprovação vinculada experimento:<HYP_LEARN> (G1)."""
    authorize(mem, "experimento", "Kaua", "Atlas",
              evidence_refs=("pre-registro",), decided_at=NOW,
              action_id=f"experimento:{HYP_LEARN}")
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
    _aprovar_learn(mem)
    mem.append_strategy_version(StrategyVersion(
        strategy_name="trend_rsi", version="v1.0.0", rule_text="r",
        parameters={"ema_fast": 9}, required_indicators=("ema9",),
        signal_fn="strategies.trend_rsi.generate_signals",
        warm_up_lookback=21, git_commit="abc", created_at=NOW))
    mem.append_strategy_version(StrategyVersion(
        strategy_name="macd", version="v1.0.0", rule_text="r",
        parameters={}, required_indicators=("macd",),
        signal_fn="strategies.macd.generate_signals",
        warm_up_lookback=21, git_commit="abc", created_at=NOW))
    return mem


def _context(context_id, regime, symbol="BTC", timeframe="1h"):
    return MarketContext(
        context_id=context_id, symbol=symbol, timeframe=timeframe,
        as_of=NOW, regime=regime, adx14=30.0 if regime == "tendencia"
        else 10.0, realized_vol_20=0.01, volume_ratio=1.0,
        warm_up_rows=250, features_version="ctx-v1")


def _trade(trade_id, return_net, context_id=None, entry_time=None,
           strategy="trend_rsi", symbol="BTC", timeframe="1h"):
    entry_time = entry_time or NOW
    return TradeRecord(
        trade_id=trade_id, strategy_name=strategy,
        strategy_version="v1.0.0", symbol=symbol, timeframe=timeframe,
        entry_time=entry_time, exit_time=entry_time,
        entry_price=100.0,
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


def _evaluation(evaluation_id, strategy="trend_rsi", symbol="BTC",
                timeframe="1h", segment="desenvolvimento", n_trades=0,
                expectancy=None, profit_factor=None, r1_pvalue=0.5,
                bootstrap=None, family_m=14):
    return EvaluationRecord(
        evaluation_id=evaluation_id, strategy_name=strategy,
        strategy_version="v1.0.0", symbol=symbol, timeframe=timeframe,
        segment=segment, method="backtest", warm_up=250,
        min_warm_up=200, costs=COSTS, periods_per_year=8760,
        metrics=_metrics(n_trades, expectancy, profit_factor),
        r1_pvalue=r1_pvalue, r1_n_sims=1000, r1_seed=42,
        bootstrap=bootstrap, family_m=family_m, experiment_id=None,
        git_commit="abc", pandas_version="3.1.2",
        python_version="3.12.3", created_at=NOW)


def _bootstrap(ci_low, ci_high=0.01, observed=0.005, n_months=12):
    return BootstrapResult(observed_expectancy=observed, ci_low=ci_low,
                           ci_high=ci_high, ci=0.90, n_months=n_months,
                           n_resamples=10000, seed=42)


def _months_returns(n_months, per_month=5):
    """Retornos e meses: n_months distintos, 5 trades por mês."""
    returns, months = [], []
    for m in range(n_months):
        month = f"2025-{m + 1:02d}"
        returns.extend([0.01, -0.005, 0.02, -0.01, 0.015] * 1)
        months.extend([month] * 5)
    return returns[:n_months * per_month], months


class TestBootstrapDetailed(unittest.TestCase):
    def test_sem_trades(self):
        """Listas vazias → sem_trades, n_months=0, result None."""
        out = bootstrap_eval_detailed([], [])
        self.assertEqual(out.status, "sem_trades")
        self.assertEqual(out.n_months, 0)
        self.assertIsNone(out.result)
        self.assertIn("sem_trades", out.reason)

    def test_poucos_meses(self):
        """4 meses distintos → poucos_meses, n_months=4, result None."""
        returns, months = _months_returns(4)
        out = bootstrap_eval_detailed(returns, months)
        self.assertEqual(out.status, "poucos_meses")
        self.assertEqual(out.n_months, 4)
        self.assertIsNone(out.result)
        self.assertIn("n_months=4", out.reason)

    def test_ok_com_12_meses(self):
        """12 meses → ok, com result preenchido e IC coerente."""
        returns, months = _months_returns(12)
        out = bootstrap_eval_detailed(returns, months)
        self.assertEqual(out.status, "ok")
        self.assertEqual(out.n_months, 12)
        self.assertIsNotNone(out.result)
        self.assertLessEqual(out.result.ci_low, out.result.ci_high)
        self.assertAlmostEqual(
            out.result.observed_expectancy,
            sum(returns) / len(returns))

    def test_listas_tamanhos_diferentes_levanta(self):
        """Tamanhos diferentes → BootstrapEntradaInvalida (não None)."""
        with self.assertRaises(BootstrapEntradaInvalida):
            bootstrap_eval_detailed([0.01, 0.02], ["2025-01"])
        with self.assertRaises(ValueError):
            bootstrap_eval_detailed([0.01, 0.02], ["2025-01"])

    def test_ci_invalido_levanta(self):
        """ci fora de (0, 1) → BootstrapEntradaInvalida (não None)."""
        returns, months = _months_returns(12)
        with self.assertRaises(BootstrapEntradaInvalida):
            bootstrap_eval_detailed(returns, months, ci=1.5)
        with self.assertRaises(BootstrapEntradaInvalida):
            bootstrap_eval_detailed(returns, months, ci=0.0)

    def test_wrapper_mantem_none_para_ausencia(self):
        """Wrapper bootstrap_eval continua compatível: None sem IC."""
        returns, months = _months_returns(4)
        self.assertIsNone(bootstrap_eval(returns, months))
        self.assertIsNone(bootstrap_eval([], []))
        returns12, months12 = _months_returns(12)
        self.assertIsNotNone(bootstrap_eval(returns12, months12))

    def test_wrapper_nao_engole_entrada_invalida(self):
        """Wrapper também não converte erro de entrada em None."""
        with self.assertRaises(BootstrapEntradaInvalida):
            bootstrap_eval([0.01, 0.02], ["2025-01"])

    def test_determinismo_em_processos_separados(self):
        """Seed 7, 10.000 resamples: mesmo IC em dois processos."""
        lines = [
            "import sys; sys.path.insert(0, %r)" % str(PROJECT_ROOT),
            "from learning.adapters import bootstrap_eval_detailed",
            "returns = []",
            "months = []",
            "for m in range(12):",
            "    returns.extend([0.02 - 0.003 * m, -0.01 + 0.001 * m,"
            "                    0.015, -0.005, 0.01])",
            "    months.extend([f'2025-{m + 1:02d}'] * 5)",
            "out = bootstrap_eval_detailed(returns, months)",
            "print(repr(out.result.ci_low), repr(out.result.ci_high))",
        ]
        snippet = "\n".join(lines)
        outs = []
        for _ in range(2):
            proc = subprocess.run(
                [sys.executable, "-c", snippet],
                capture_output=True, text=True, timeout=120)
            self.assertEqual(proc.returncode, 0, proc.stderr)
            outs.append(proc.stdout.strip())
        self.assertEqual(outs[0], outs[1])
        # Valores golden (fixados nesta execução; determinismo bit a bit).
        self.assertEqual(
            outs[0],
            "0.0031333333333333335 0.004433333333333333")


class TestVerdict(unittest.TestCase):
    def test_matriz_exaustiva(self):
        """Invariante: verdict 1 SÓ com ponto positivo + ok + IC > 0.

        Matriz exaustiva sobre (expectancy × PF × status × ci_low)
        com R1 significativo fixo (p=0,001, m=14 → corrigido 0,028).
        """
        for expectancy in (None, -0.01, 0.01):
            for pf in (None, 0.9, 1.5):
                for status in ("ok", "sem_trades", "poucos_meses",
                               "entrada_invalida", None):
                    for ci_low in (None, -0.001, 0.001):
                        verdict = _verdict(
                            expectancy, pf, status, ci_low,
                            r1_pvalue=0.001, family_m=14)
                        point_positive = (
                            expectancy is not None and expectancy > 0
                            and (pf is None or pf > 1))
                        if (point_positive and status == "ok"
                                and ci_low is not None and ci_low > 0):
                            self.assertEqual(
                                verdict, "com evidência de vantagem",
                                (expectancy, pf, status, ci_low))
                        elif point_positive and status != "ok":
                            self.assertEqual(
                                verdict, "sem intervalo de confiança",
                                (expectancy, pf, status, ci_low))
                        else:
                            self.assertEqual(
                                verdict, "sem evidência de vantagem",
                                (expectancy, pf, status, ci_low))
                        self.assertIn(verdict, (
                            "com evidência de vantagem",
                            "sem intervalo de confiança",
                            "sem evidência de vantagem"))

    def test_r1_falha_impede_vantagem(self):
        """IC positivo sem R1 significativo → sem evidência."""
        base = dict(expectancy=0.01, profit_factor=1.5,
                    bootstrap_status="ok", ci_low=0.001)
        self.assertEqual(_verdict(r1_pvalue=0.25, family_m=14, **base),
                         "sem evidência de vantagem")
        self.assertEqual(_verdict(r1_pvalue=None, family_m=14, **base),
                         "sem evidência de vantagem")
        self.assertEqual(_verdict(r1_pvalue=0.001, family_m=None, **base),
                         "sem evidência de vantagem")
        # p=0,001, m=14 → corrigido 0,028 < 0,05: vantagem afirmável.
        self.assertEqual(_verdict(r1_pvalue=0.001, family_m=14, **base),
                         "com evidência de vantagem")

    def test_pf_none_exige_ic_positivo(self):
        """PF None (sem perdas) só conta com IC positivo + R1 (PF-None)."""
        self.assertEqual(
            _verdict(0.01, None, "poucos_meses", None,
                     r1_pvalue=0.001, family_m=14),
            "sem intervalo de confiança")
        self.assertEqual(
            _verdict(0.01, None, "ok", 0.001,
                     r1_pvalue=0.001, family_m=14),
            "com evidência de vantagem")
        self.assertEqual(
            _verdict(0.01, None, "ok", -0.001,
                     r1_pvalue=0.001, family_m=14),
            "sem evidência de vantagem")

    def test_ic_negativo_e_evidencia_contra_nao_ausencia(self):
        """status ok com ci_low <= 0 → sem evidência (não 'sem IC')."""
        self.assertEqual(
            _verdict(0.0073, 1.31, "ok", -0.0059,
                     r1_pvalue=0.25, family_m=14),
            "sem evidência de vantagem")


class TestGlobalConfidence(unittest.TestCase):
    """B5/I15 através da P-35 (Wave 2b): a confiança deriva da
    classe (``confidence_for_evidence_class``).

    A função legada ``_global_confidence`` foi removida com a P-35;
    as propriedades que ela fixava — "media" exige IC positivo,
    "alta" exige ainda validação, sem IC positivo é "baixa" —
    continuam fixadas aqui, agora com a perna do R1 explícita (a
    classe "positiva" exige R1 corrigido < 0,05; sem ela, o caso é
    "sem_poder" -> "baixa").
    """

    def test_sem_bootstrap_e_baixa(self):
        """Sem bootstrap (sem IC): classe sem_evidencia -> baixa."""
        classe = classify_evidence(
            72, ci_low=None, ci_high=None, r1_corr=1.0,
            expectancy=0.0073, profit_factor=1.31, has_own_ic=True)
        self.assertEqual(classe, "sem_evidencia")
        self.assertEqual(confidence_for_evidence_class(classe),
                         "baixa")

    def test_ci_negativo_e_baixa(self):
        """n=72, ci_low=-0,0059 -> baixa (caso MACD BTC 1h)."""
        classe = classify_evidence(
            72, ci_low=-0.0059, ci_high=0.01, r1_corr=1.0,
            expectancy=0.0073, profit_factor=1.31, has_own_ic=True)
        self.assertEqual(classe, "sem_poder")
        self.assertEqual(confidence_for_evidence_class(classe),
                         "baixa")

    def test_ic_positivo_sem_validacao_e_media(self):
        """n>=30 + IC positivo + R1 significativo, sem validação
        -> positiva -> media."""
        classe = classify_evidence(
            40, ci_low=0.001, ci_high=0.01, r1_corr=0.028,
            expectancy=0.0073, profit_factor=1.31, has_own_ic=True)
        self.assertEqual(classe, "positiva")
        self.assertEqual(confidence_for_evidence_class(
            classe, has_validation=False), "media")

    def test_ic_positivo_com_validacao_e_alta(self):
        """n>=30 + IC positivo + R1 significativo + validação
        -> positiva -> alta."""
        classe = classify_evidence(
            40, ci_low=0.001, ci_high=0.01, r1_corr=0.028,
            expectancy=0.0073, profit_factor=1.31, has_own_ic=True)
        self.assertEqual(classe, "positiva")
        self.assertEqual(confidence_for_evidence_class(
            classe, has_validation=True), "alta")

    def test_validacao_sem_ic_positivo_nao_e_alta(self):
        """Validação sem IC positivo -> baixa (não alta nem media)."""
        classe = classify_evidence(
            40, ci_low=-0.001, ci_high=0.01, r1_corr=0.028,
            expectancy=0.0073, profit_factor=1.31, has_own_ic=True)
        self.assertEqual(classe, "sem_poder")
        self.assertEqual(confidence_for_evidence_class(
            classe, has_validation=True), "baixa")

    def test_ic_positivo_sem_r1_significativo_nao_e_media(self):
        """P-35: IC positivo com R1 corrigido >= 0,05 é "sem_poder"
        -> baixa. A regra legada dava "media" aqui (ignorava o R1)."""
        classe = classify_evidence(
            40, ci_low=0.001, ci_high=0.01, r1_corr=1.0,
            expectancy=0.0073, profit_factor=1.31, has_own_ic=True)
        self.assertEqual(classe, "sem_poder")
        self.assertEqual(confidence_for_evidence_class(classe),
                         "baixa")

    def test_sem_or_zero_no_engine(self):
        """Nenhum 'or 0' em caminho de evidência (I15)."""
        import re
        text = (PROJECT_ROOT / "learning" / "engine.py").read_text()
        self.assertIsNone(re.search(r"\bor 0\)", text))


class TestLearnEndToEnd(unittest.TestCase):
    def test_aprendizado_sem_bootstrap_nao_afirma_vantagem(self):
        """< 12 meses, expectância/PF positivos → sem IC, sem vantagem.

        5 trades / 5 meses (o piso SAMP-1 é 5; com 4, o aprendizado
        nem seria gravado — "insuficiente")."""
        mem = make_memory(self)
        for i in range(5):
            mem.append_trade(_trade(
                f"t-{i}", 0.02,
                entry_time=datetime(2025, i + 1, 15, tzinfo=timezone.utc)))
        mem.append_evaluation(_evaluation(
            "ev-1", n_trades=5, expectancy=0.1312, profit_factor=2.68,
            r1_pvalue=0.73, bootstrap=None))
        written = learn(mem, as_of=NOW, hypothesis_id=HYP_LEARN)
        self.assertEqual(len(written), 1)
        stmt = written[0].statement
        self.assertIn("sem intervalo de confiança", stmt)
        self.assertIn("poucos_meses", stmt)
        self.assertIn("n_months=5", stmt)
        self.assertIn("sem evidência de vantagem", stmt)
        self.assertNotIn("com evidência de vantagem", stmt)
        self.assertEqual(written[0].confidence, "baixa")

    def test_ic_negativo_nao_afirma_vantagem(self):
        """IC 90% com ci_low negativo → sem evidência, com o IC citado."""
        mem = make_memory(self)
        mem.append_evaluation(_evaluation(
            "ev-1", n_trades=72, expectancy=0.0073, profit_factor=1.31,
            r1_pvalue=0.25, bootstrap=_bootstrap(-0.0059, 0.0214,
                                                 n_months=24)))
        written = learn(mem, as_of=NOW, hypothesis_id=HYP_LEARN)
        self.assertEqual(len(written), 1)
        stmt = written[0].statement
        self.assertIn("sem evidência de vantagem", stmt)
        self.assertIn("IC 90% inclui zero", stmt)
        self.assertIn("-0,0059", stmt)
        self.assertNotIn("com evidência de vantagem", stmt)
        self.assertEqual(written[0].confidence, "baixa")

    def test_celula_regime_declara_ic_global(self):
        """Célula sem IC próprio declara o IC global herdado."""
        mem = make_memory(self)
        mem.append_context(_context("ctx-t", "tendencia"))
        for i in range(30):
            mem.append_trade(_trade(f"t-{i}", 0.02, "ctx-t"))
        mem.append_evaluation(_evaluation(
            "ev-1", n_trades=72, expectancy=0.0073, profit_factor=1.31,
            r1_pvalue=0.25, bootstrap=_bootstrap(-0.0059, 0.0214,
                                                 n_months=24)))
        written = learn(mem, as_of=NOW, hypothesis_id=HYP_LEARN)
        cell = [w for w in written if w.title.endswith("(tendencia)")]
        self.assertEqual(len(cell), 1)
        self.assertIn("IC global da combinação; sem IC próprio da célula",
                      cell[0].statement)
        self.assertIn("sem evidência de vantagem", cell[0].statement)
        self.assertNotIn("com evidência de vantagem", cell[0].statement)
        self.assertEqual(cell[0].confidence, "baixa")


class TestHipotesesCitamIC(unittest.TestCase):
    def _learning_media_com_evidencia(self, mem, title, statement):
        mem.append_learning(LearningRecord(
            learning_id="lr-" + title.split("(")[-1].strip(")"),
            title=title, statement=statement,
            evidence_refs=("ev-1",), confidence="media",
            created_at=NOW))

    def test_hipotese_cita_ic_negativo(self):
        """IC -0,0059: hipótese cita o IC e não afirma vantagem."""
        mem = make_memory(self)
        for i in range(72):
            mem.append_trade(_trade(f"t-{i}", 0.01))
        mem.append_evaluation(_evaluation(
            "ev-1", n_trades=72, expectancy=0.0073, profit_factor=1.31,
            r1_pvalue=0.25, bootstrap=_bootstrap(-0.0059, 0.0214,
                                                 n_months=24)))
        self._learning_media_com_evidencia(
            mem, "trend_rsi v1.0.0 BTC 1h (global)",
            "trend_rsi v1.0.0 em BTC 1h (desenvolvimento): 72 trades, "
            "expectância 0,73%, PF 1,31, R1 p=0,25 — "
            "com evidência de vantagem")
        hyps = propose_hypotheses(mem, as_of=NOW)
        self.assertEqual(len(hyps), 1)
        stmt = hyps[0].statement
        self.assertIn("-0,0059", stmt)
        self.assertIn("IC 90% inclui zero", stmt)
        self.assertNotIn("com evidência de vantagem", stmt)

    def test_hipotese_cita_ic_positivo(self):
        """IC positivo: hipótese cita o intervalo [ci_low; ci_high]."""
        mem = make_memory(self)
        for i in range(40):
            mem.append_trade(_trade(f"t-{i}", 0.01))
        mem.append_evaluation(_evaluation(
            "ev-1", n_trades=40, expectancy=0.005, profit_factor=2.0,
            r1_pvalue=0.001, bootstrap=_bootstrap(0.0012, 0.0087)))
        self._learning_media_com_evidencia(
            mem, "trend_rsi v1.0.0 BTC 1h (global)",
            "trend_rsi v1.0.0 em BTC 1h (desenvolvimento): 40 trades, "
            "expectância 0,50%, PF 2,00, R1 p=0,00 — "
            "com evidência de vantagem")
        hyps = propose_hypotheses(mem, as_of=NOW)
        self.assertEqual(len(hyps), 1)
        self.assertIn("0,0012", hyps[0].statement)
        self.assertIn("0,0087", hyps[0].statement)
        self.assertNotIn("com evidência de vantagem", hyps[0].statement)

    def test_hipotese_cita_motivo_sem_bootstrap(self):
        """Sem bootstrap: hipótese cita poucos_meses e n_months."""
        mem = make_memory(self)
        for i in range(40):
            mem.append_trade(_trade(
                f"t-{i}", 0.01,
                entry_time=datetime(2025, (i % 4) + 1, 15,
                                    tzinfo=timezone.utc)))
        mem.append_evaluation(_evaluation(
            "ev-1", n_trades=40, expectancy=0.005, profit_factor=2.0,
            r1_pvalue=0.001, bootstrap=None))
        self._learning_media_com_evidencia(
            mem, "trend_rsi v1.0.0 BTC 1h (global)",
            "trend_rsi v1.0.0 em BTC 1h (desenvolvimento): 40 trades, "
            "expectância 0,50%, PF 2,00, R1 p=0,00 — "
            "com evidência de vantagem")
        hyps = propose_hypotheses(mem, as_of=NOW)
        self.assertEqual(len(hyps), 1)
        self.assertIn("poucos_meses", hyps[0].statement)
        self.assertIn("n_months=4", hyps[0].statement)

    def test_hipotese_regime_cita_ic_global(self):
        """Hipótese de regime cita o IC global herdado."""
        mem = make_memory(self)
        mem.append_context(_context("ctx-t", "tendencia"))
        for i in range(40):
            mem.append_trade(_trade(f"t-{i}", 0.01, "ctx-t"))
        mem.append_evaluation(_evaluation(
            "ev-1", n_trades=40, expectancy=0.005, profit_factor=2.0,
            r1_pvalue=0.001, bootstrap=_bootstrap(0.0012, 0.0087)))
        self._learning_media_com_evidencia(
            mem, "trend_rsi v1.0.0 BTC 1h (tendencia)",
            "trend_rsi v1.0.0 em BTC 1h (tendencia): 40 trades, "
            "expectância 0,50%, PF 2,00 — com evidência de vantagem")
        hyps = propose_hypotheses(mem, as_of=NOW)
        regime = [h for h in hyps if "tendencia" in h.title]
        self.assertEqual(len(regime), 1)
        self.assertIn("IC global", regime[0].statement)
        self.assertIn("0,0012", regime[0].statement)


# --- Replay dos 14 aprendizados afetados (diagnóstico §5) ----------
# (seq, estratégia, símbolo, timeframe, escopo, n, expectância, PF,
#  R1 p bruto, ci_low do bootstrap ou None, n_months dos trades)
CASOS_14 = [
    (4, "macd", "BTC", "1h", "global", 72, 0.0073, 1.31, 0.25, -0.0059, 24),
    (5, "macd", "BTC", "1h", "consolidacao", 55, 0.0047, 1.12, 0.25,
     -0.0059, 24),
    (6, "macd", "BTC", "1h", "tendencia", 17, 0.0159, 2.07, 0.25,
     -0.0059, 24),
    (10, "trend_rsi", "BTC", "1d", "global", 16, 0.058, 2.05, 0.15,
     -0.0171, 14),
    (11, "trend_rsi", "BTC", "1d", "consolidacao", 14, 0.0704, 2.41,
     0.15, -0.0171, 14),
    (12, "macd", "BTC", "1d", "global", 4, 0.1312, 2.68, 0.73, None, 4),
    (13, "trend_rsi", "ETH", "1d", "global", 16, 0.0381, 1.32, 0.35,
     -0.0455, 14),
    (14, "trend_rsi", "ETH", "1d", "tendencia", 5, 0.0391, 2.14, 0.35,
     -0.0455, 14),
    (15, "trend_rsi", "ETH", "1d", "consolidacao", 11, 0.0376, 1.21,
     0.35, -0.0455, 14),
    (16, "macd", "ETH", "1d", "global", 4, 0.1124, 2.77, 0.42, None, 4),
    (23, "trend_rsi", "HGLG11", "1d", "global", 13, 0.0039, 1.39, 0.56,
     None, 11),
    (25, "macd", "HGLG11", "1d", "global", 4, 0.0125, 3.21, 0.56, None, 4),
    (26, "trend_rsi", "MXRF11", "1d", "global", 13, 0.0035, 1.45, 0.64,
     None, 11),
    (28, "macd", "MXRF11", "1d", "global", 2, 0.048, 3.15, 0.78, None, 2),
]


class TestReplay14(unittest.TestCase):
    def test_os_14_passam_a_sem_evidencia(self):
        """Cada um dos 14, reprocessado pelo motor corrigido, não
        gera hipótese motora: os 10 com n >= 5 viram "sem evidência
        de vantagem"; os 4 com n < 5 (seq 12, 16, 25, 28) são
        "insuficiente" (SAMP-1, P-28) e nem aprendizado geram."""
        for (seq, strategy, symbol, timeframe, scope, n, expectancy,
             pf, r1p, ci_low, n_months) in CASOS_14:
            with self.subTest(seq=seq):
                mem = make_memory(self)
                bootstrap = (None if ci_low is None
                             else _bootstrap(ci_low, 0.02,
                                             n_months=n_months))
                mem.append_evaluation(_evaluation(
                    "ev-1", strategy=strategy, symbol=symbol,
                    timeframe=timeframe, n_trades=n,
                    expectancy=expectancy, profit_factor=pf,
                    r1_pvalue=r1p, bootstrap=bootstrap))
                if scope == "global":
                    # Trades sem contexto, espalhados nos n_months
                    # (só contam para o motivo de ausência de IC).
                    for i in range(n):
                        mem.append_trade(_trade(
                            f"t-{i}", 0.01, strategy=strategy,
                            symbol=symbol, timeframe=timeframe,
                            entry_time=datetime(
                                2024 + (i % n_months) // 12,
                                (i % n_months) % 12 + 1, 15,
                                tzinfo=timezone.utc)))
                    title = (f"{strategy} v1.0.0 {symbol} {timeframe} "
                             "(global)")
                else:
                    mem.append_context(_context(
                        "ctx-1", scope, symbol=symbol,
                        timeframe=timeframe))
                    gains = n - n // 3
                    for i in range(n):
                        mem.append_trade(_trade(
                            f"t-{i}", 0.02 if i < gains else -0.01,
                            "ctx-1", strategy=strategy, symbol=symbol,
                            timeframe=timeframe))
                    title = (f"{strategy} v1.0.0 {symbol} {timeframe} "
                             f"({scope})")
                written = learn(mem, as_of=NOW, hypothesis_id=HYP_LEARN)
                if n < 5:
                    # SAMP-1 (P-28): insuficiente — nenhum
                    # aprendizado é gravado (e nenhuma hipótese nasce).
                    self.assertEqual(written, [],
                                     f"seq {seq} deveria ser insuficiente")
                    self.assertEqual(mem.count("learnings"), 0)
                    self.assertEqual(
                        propose_hypotheses(mem, as_of=NOW), [],
                        f"seq {seq} gerou hipótese")
                    continue
                target = [w for w in written if w.title == title]
                self.assertEqual(len(target), 1, title)
                stmt = target[0].statement
                self.assertIn("sem evidência de vantagem", stmt, stmt)
                self.assertNotIn("com evidência de vantagem", stmt, stmt)
                if ci_low is None:
                    self.assertIn("sem intervalo de confiança", stmt, stmt)
                if scope != "global":
                    self.assertIn(
                        "IC global da combinação; sem IC próprio da célula",
                        stmt, stmt)
                self.assertEqual(propose_hypotheses(mem, as_of=NOW), [],
                                 f"seq {seq} gerou hipótese")


if __name__ == "__main__":
    unittest.main()
