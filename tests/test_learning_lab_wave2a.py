"""Testes da Wave 2a — SAMP-1, A4, evidence_class, I-10, regressão 1d
(Fase 3, Etapa 1).

Red-green: cada teste aqui falhava antes da implementação (nome
inexistente, campo inexistente, R1 abortando o experimento, ou
regressão 1d sem oráculo) e passa depois dela.

Bancos temporários (tempfile). NUNCA toca em
storage/memory/orion_memory.sqlite. Nenhum teste aqui lê o holdout
(H1/P-38): a regressão 1d usa a fixture sintética diária
``tests/fixture_sintetica.py::serie_sintetica_btc_1d``.
"""
import math
import shutil
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest import mock

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))  # fixture_sintetica

from core.contracts import LearningRecord  # noqa: E402
from core.governance import authorize  # noqa: E402
from core.memory import Memory  # noqa: E402
from learning import lab as lab_mod  # noqa: E402
from learning.lab import (  # noqa: E402
    LabConfig,
    register_hypothesis,
    run_experiment,
)
from strategies.walkforward import wf_arithmetic_by_market  # noqa: E402

NOW = datetime(2026, 12, 6, 12, 0, tzinfo=timezone.utc)
GIT_COMMIT = "teste-commit-fixo-2a"


def authorize_experiment(memory, hypothesis_id):
    """Aprovação vinculada exigida pelo gate G1 (P-11)."""
    authorize(memory, "experimento", "Kaua", "Atlas",
              evidence_refs=("pre-registro",),
              action_id=f"experimento:{hypothesis_id}")


def make_memory(testcase):
    """Memory temporária (nunca toca no repositório)."""
    tmp = Path(tempfile.mkdtemp())
    testcase.addCleanup(lambda: shutil.rmtree(tmp, ignore_errors=True))
    mem = Memory(tmp / "mem.sqlite", project_root=tmp,
                 manifest_path=tmp / "manifest.json",
                 mirror_path=tmp / "mirror.json",
                 git_commit_fn=lambda r, m, c: "commit-" + c[:8])
    testcase.addCleanup(mem.close)
    return mem, tmp


def seed_version(memory, name="trend_rsi", version="v1.0.0"):
    """Registra uma versão de estratégia (só a versão, sem estado)."""
    from core.contracts import StrategyVersion  # noqa: E402
    memory.append_strategy_version(StrategyVersion(
        strategy_name=name, version=version,
        rule_text="regra sintética de teste",
        parameters={"teste": True},
        required_indicators=("ema9", "ema21"),
        signal_fn="teste.generate_signals",
        warm_up_lookback=21,
        git_commit=GIT_COMMIT,
        created_at=NOW,
    ))


def make_df(n=600, start="2026-01-01"):
    """Série sintética OHLCV horária, com oscilação (gera trades).

    I-70 (D-X20): 600 linhas para que a prova de warm-up passe
    (warm_up 250 exige len >= 2 x warm_up + 1 = 501) — a série
    é sintética e o alongamento não muda nenhum valor esperado
    (as asserções são relativas, não contagens absolutas).
    """
    stamps = pd.date_range(start=start, periods=n, freq="h", tz="UTC")
    close = [100.0 + 5.0 * math.sin(i / 5.0) + 0.01 * i
             for i in range(n)]
    return pd.DataFrame({
        "timestamp": stamps,
        "symbol": "BTC",
        "source": "coinbase",
        "open": close,
        "high": [c * 1.01 for c in close],
        "low": [c * 0.99 for c in close],
        "close": close,
        "volume": [1000.0] * n,
    })


def alternating_signals(df):
    """BUY a cada 20 linhas, SELL 10 depois. Garante trades."""
    out = []
    for j in range(len(df)):
        if j % 20 == 0:
            out.append("BUY")
        elif j % 20 == 10:
            out.append("SELL")
        else:
            out.append("WAIT")
    return out


class TestSamp1Classificacao(unittest.TestCase):
    """SAMP-1 §4.4.2 (revisão): as 4 classes + piso de existência.

    P-28: piso global 5 — sem global registrado, não há célula.
    P-31: a negativa NÃO exige n >= 30. P-35: só a positiva tem
    confiança media/alta; as demais são sempre "baixa".
    """

    def test_piso_global_5_recusa_n_menor(self):
        # I-44: aprendizados globais com 2 trades. Com n < 5 não há
        # classe de evidência — o aprendizado é "insuficiente",
        # fail-closed, sem inventar dado.
        for n in (0, 1, 2, 4):
            self.assertEqual(
                lab_mod.classify_evidence(
                    n, ci_low=0.01, ci_high=0.02, r1_corr=0.01,
                    expectancy=0.01, profit_factor=2.0),
                "insuficiente", f"n={n}")
            self.assertFalse(lab_mod.global_sample_sufficient(n))

    def test_piso_global_5_limite(self):
        self.assertTrue(lab_mod.global_sample_sufficient(5))
        self.assertFalse(lab_mod.global_sample_sufficient(4))

    def test_negativa_sem_exigir_n30(self):
        # P-31: PETR4 (n=14, IC [-5,41%; -1,31%], todo negativo)
        # permanece "negativa" em vez de "sem poder".
        self.assertEqual(
            lab_mod.classify_evidence(
                14, ci_low=-0.0541, ci_high=-0.0131, r1_corr=1.0,
                expectancy=-0.03, profit_factor=0.5),
            "negativa")
        # TrendRSI BTC 1h (n=379, IC [-0,36%; +0,03%], ci_high < δ).
        self.assertEqual(
            lab_mod.classify_evidence(
                379, ci_low=-0.0036, ci_high=0.0003, r1_corr=1.0,
                expectancy=-0.0017, profit_factor=0.79),
            "negativa")

    def test_positiva_exige_todas_as_pernas(self):
        base = dict(ci_low=0.001, ci_high=0.01, r1_corr=0.01,
                    expectancy=0.005, profit_factor=1.5)
        self.assertEqual(
            lab_mod.classify_evidence(30, **base), "positiva")
        # Cada perna ausente derruba a positiva para "sem poder"
        # (discordância), nunca para negativa nem positiva.
        for perna in (dict(r1_corr=0.05), dict(r1_corr=None),
                      dict(expectancy=0.0), dict(profit_factor=1.0),
                      dict(profit_factor=float("inf")),
                      dict(profit_factor=None)):
            caso = dict(base)
            caso.update(perna)
            self.assertEqual(
                lab_mod.classify_evidence(30, **caso), "sem_poder",
                f"perna {perna}")
        # n < 30 com todo o resto positivo: sem poder, não positiva.
        self.assertEqual(
            lab_mod.classify_evidence(29, **base), "sem_poder")

    def test_sem_poder_ic_inclui_zero_sem_descartar_minimo(self):
        # MACD BTC 1h: IC inclui 0, ci_high 2,14% >= δ.
        self.assertEqual(
            lab_mod.classify_evidence(
                72, ci_low=-0.005, ci_high=0.0214, r1_corr=1.0,
                expectancy=0.001, profit_factor=1.1),
            "sem_poder")

    def test_sem_evidencia_sem_ic(self):
        # Bootstrap ausente (qualquer motivo): sem evidência.
        self.assertEqual(
            lab_mod.classify_evidence(
                40, ci_low=None, ci_high=None, r1_corr=0.01,
                expectancy=0.01, profit_factor=2.0),
            "sem_evidencia")
        # Mas o piso vem primeiro: n < 5 sem IC é insuficiente.
        self.assertEqual(
            lab_mod.classify_evidence(
                2, ci_low=None, ci_high=None, r1_corr=None,
                expectancy=0.01, profit_factor=2.0),
            "insuficiente")

    def test_celula_sem_ic_proprio_e_sem_evidencia(self):
        # §4.4.3: célula sem IC próprio nunca é positiva nem
        # negativa — IC herdado não conta para classificar.
        self.assertEqual(
            lab_mod.classify_evidence(
                40, ci_low=None, ci_high=None, r1_corr=0.01,
                expectancy=0.01, profit_factor=2.0, has_own_ic=False),
            "sem_evidencia")
        self.assertEqual(
            lab_mod.classify_evidence(
                40, ci_low=0.001, ci_high=0.01, r1_corr=0.01,
                expectancy=0.01, profit_factor=2.0, has_own_ic=False),
            "sem_evidencia")

    def test_confianca_deriva_da_classe(self):
        # P-35: manter "baixa" para todas as classes não-positivas.
        for classe in ("negativa", "sem_poder", "sem_evidencia",
                       "insuficiente"):
            self.assertEqual(
                lab_mod.confidence_for_evidence_class(classe), "baixa",
                classe)
        self.assertEqual(
            lab_mod.confidence_for_evidence_class(
                "positiva", has_validation=False), "media")
        self.assertEqual(
            lab_mod.confidence_for_evidence_class(
                "positiva", has_validation=True), "alta")


class TestA4(unittest.TestCase):
    """A4 (P-29): efeito mínimo 0,2%/trade em código (I-66)."""

    def test_a4_limiar(self):
        self.assertTrue(lab_mod.a4_passou(0.002))   # no limiar, passa
        self.assertTrue(lab_mod.a4_passou(0.005))
        self.assertFalse(lab_mod.a4_passou(0.0019))
        self.assertFalse(lab_mod.a4_passou(-0.01))
        # Sem expectância não há o que julgar: None, fail-closed.
        self.assertIsNone(lab_mod.a4_passou(None))
        self.assertEqual(lab_mod.A4_MIN_EXPECTANCY, 0.002)

    def test_a4_no_result_summary_do_lab(self):
        memory, _tmp = make_memory(self)
        seed_version(memory)
        hypothesis = register_hypothesis(
            memory, "H sintética",
            "A estratégia sintética tem expectância positiva.",
            ("expectância > 0",))
        df = make_df()
        authorize_experiment(memory, hypothesis.hypothesis_id)
        out = run_experiment(
            memory, hypothesis, df, alternating_signals, "trend_rsi",
            "v1.0.0", "BTC", "1h", "desenvolvimento",
            config=LabConfig(git_commit=GIT_COMMIT, r1_n_sims=100,
                             family_m=14),
            data_manifest={"symbol": "BTC", "timeframe": "1h",
                           "rows": len(df),
                           "period_start": str(df["timestamp"].iloc[0]),
                           "period_end": str(df["timestamp"].iloc[-1])})
        self.assertIn("a4_passou", out)
        self.assertIn("a4_min_expectancy", out)
        self.assertEqual(out["a4_min_expectancy"], 0.002)
        self.assertEqual(out["a4_passou"],
                         out["expectancy"] is not None
                         and out["expectancy"] >= 0.002)
        row = memory.fetch_all("experiments")[0]
        import json as _json
        summary = _json.loads(row["result_summary_json"])
        self.assertEqual(summary["a4_passou"], out["a4_passou"])
        self.assertEqual(summary["a4_min_expectancy"], 0.002)


class TestEvidenceClassContrato(unittest.TestCase):
    """P-30: campo `evidence_class` no contrato LearningRecord."""

    def test_campo_aceita_as_classes_samp1(self):
        for classe in ("positiva", "negativa", "sem_poder",
                       "sem_evidencia", "insuficiente"):
            rec = LearningRecord(
                learning_id="l-1", title="t", statement="s",
                evidence_refs=("ev-1",), confidence="baixa",
                evidence_class=classe, created_at=NOW)
            self.assertEqual(rec.evidence_class, classe)

    def test_campo_default_none_legado(self):
        # Construções antigas (engine/evolution/scripts) sem o campo
        # continuam válidas: None = não classificado (legado).
        rec = LearningRecord(
            learning_id="l-1", title="t", statement="s",
            evidence_refs=("ev-1",), confidence="media", created_at=NOW)
        self.assertIsNone(rec.evidence_class)

    def test_valor_invalido_rejeitado_na_construcao(self):
        with self.assertRaises(ValueError):
            LearningRecord(
                learning_id="l-1", title="t", statement="s",
                evidence_refs=("ev-1",), confidence="baixa",
                evidence_class="forte", created_at=NOW)


class TestR1FalhaRegistrada(unittest.TestCase):
    """I-10: falha no R1 vira resultado registrado com motivo,
    não aborto do experimento — e o motivo não some."""

    def test_falha_r1_nao_aborta_experimento(self):
        memory, _tmp = make_memory(self)
        seed_version(memory)
        hypothesis = register_hypothesis(
            memory, "H sintética",
            "A estratégia sintética tem expectância positiva.",
            ("expectância > 0",))
        df = make_df()
        manifest = {"symbol": "BTC", "timeframe": "1h",
                    "rows": len(df),
                    "period_start": str(df["timestamp"].iloc[0]),
                    "period_end": str(df["timestamp"].iloc[-1])}
        authorize_experiment(memory, hypothesis.hypothesis_id)
        with mock.patch.object(
                lab_mod, "r1_eval",
                side_effect=RuntimeError("falha sintética R1")):
            out = run_experiment(
                memory, hypothesis, df, alternating_signals, "trend_rsi",
                "v1.0.0", "BTC", "1h", "desenvolvimento",
                config=LabConfig(git_commit=GIT_COMMIT, r1_n_sims=100,
                                 family_m=14),
                data_manifest=manifest)
        # O experimento foi registrado (1 experimento, 1 avaliação,
        # trades) — a falha do R1 não abortou nada.
        self.assertEqual(memory.count("experiments"), 1)
        self.assertEqual(memory.count("evaluations"), 1)
        self.assertGreater(memory.count("trades"), 0)
        # O R1 ficou None (fail-closed) E o motivo ficou registrado.
        self.assertIsNone(out["r1_pvalue"])
        self.assertIsNone(out["r1_pvalue_corrigido"])
        self.assertIsNone(out["r1_pvalue_holm"])
        self.assertIn("r1_error", out)
        self.assertIn("falha sintética R1", out["r1_error"])
        import json as _json
        summary = _json.loads(
            memory.fetch_all("experiments")[0]["result_summary_json"])
        self.assertEqual(summary["r1_error"], out["r1_error"])
        self.assertIsNone(summary["r1_pvalue"])


class TestRegressao1d(unittest.TestCase):
    """Regressão 1d com oráculo (I-64): BTC 1d TrendRSI e MACD no
    desenvolvimento (24 meses) da série diária sintética.

    Valores-oráculo congelados da primeira execução determinística
    (fixture seed 7): qualquer divergência é falha, não ajuste.
    O WF 1d congelado (250, 125) dá 3 janelas no desenvolvimento.
    """

    EXPECTED = {
        ("trend_rsi", "v1.0.0"): (12, 0.5283719890044385, 3),
        ("macd", "v1.0.0"): (7, -0.19349834058419746, 3),
    }

    def test_regressao_1d(self):
        from fixture_sintetica import serie_sintetica_btc_1d  # noqa: E402
        from strategies import (  # noqa: E402
            macd_signals,
            prepare_segment,
            split_development,
            trend_rsi_signals,
        )

        memory, _tmp = make_memory(self)
        for name, version in self.EXPECTED:
            seed_version(memory, name, version)
        df = serie_sintetica_btc_1d()
        dev_start, dev_end = split_development(
            df, warm_up=250, dev_months=24, holdout_months=12)
        df_dev = prepare_segment(df, dev_start, dev_end, 250)
        data_manifest = {
            "symbol": "BTC",
            "timeframe": "1d",
            "rows": len(df_dev),
            "period_start": str(df_dev["timestamp"].iloc[0]),
            "period_end": str(df_dev["timestamp"].iloc[-1]),
        }
        cases = [
            ("trend_rsi", "v1.0.0", trend_rsi_signals, 14, 0),
            ("macd", "v1.0.0", macd_signals, 14, 1),
        ]
        for name, version, fn, family_m, seed_offset in cases:
            hypothesis = register_hypothesis(
                memory, f"Regressão 1d {name} {version}",
                f"Re-execução {name} {version} no desenvolvimento "
                "(BTC 1d, 24 meses).",
                ("reproduzir 1d",))
            authorize_experiment(memory, hypothesis.hypothesis_id)
            out = run_experiment(
                memory, hypothesis, df_dev, fn, name, version,
                "BTC", "1d", "desenvolvimento",
                config=LabConfig(git_commit=GIT_COMMIT,
                                 family_m=family_m),
                data_manifest=data_manifest,
                r1_seed_offset=seed_offset)
            exp_trades, exp_return, exp_wf = self.EXPECTED[
                (name, version)]
            self.assertEqual(out["n_trades"], exp_trades,
                             f"{name} {version}: n_trades")
            self.assertTrue(
                math.isclose(out["total_return"], exp_return,
                             rel_tol=1e-9, abs_tol=0.0),
                f"{name} {version}: total_return {out['total_return']} "
                f"!= esperado {exp_return}")
            self.assertEqual(out["wf_windows"], exp_wf,
                             f"{name} {version}: janelas WF")
            # O par congelado 1d é o tamanho efetivo usado.
            self.assertEqual(out["wf_train_size"], 250)
            self.assertEqual(out["wf_test_size"], 125)
        report = memory.verify_integrity()
        self.assertEqual(report.verdict, "ok")


class TestVerificacaoNumerica(unittest.TestCase):
    """Verificações numéricas (não reimplementações): I-43 e I-61."""

    def test_wf_aritmetica_por_mercado_i43(self):
        # 6 janelas (4320, 2160, warm-up 250) exigem 17.530 linhas:
        # 2,00 anos (BTC 1h), 48,0 anos (1d cripto), 69,6 anos
        # (1d B3) — o "≈48 anos para 1d" do doc da Fase 4 só vale
        # a 365 dias/ano.
        out = wf_arithmetic_by_market(6, 4320, 2160, warm_up=250)
        self.assertEqual(out["n_rows"], 17530)
        self.assertAlmostEqual(out["years"]["BTC 1h"], 2.00, places=2)
        self.assertAlmostEqual(out["years"]["1d cripto"], 48.03,
                               places=2)
        self.assertAlmostEqual(out["years"]["1d B3"], 69.56, places=2)

    def test_holm_i61_confere_com_formula(self):
        # Holm-Bonferroni: p ordenados × (m − rank + 1), com
        # monotonicidade, de volta à ordem original. P-25: o Holm
        # é reportado (r1_pvalue_holm); o decisivo continua sendo
        # o Bonferroni (r1_pvalue_corrigido).
        self.assertEqual(
            lab_mod.holm_adjusted_pvalues([0.01, 0.02]),
            [0.02, 0.02])
        self.assertEqual(
            lab_mod.holm_adjusted_pvalues([0.04, 0.01, 0.03]),
            [0.06, 0.03, 0.06])
        with self.assertRaises(ValueError):
            lab_mod.holm_adjusted_pvalues([0.01, None])

    def test_a2_dois_portoes_e9(self):
        # E9: A2 exige 12 meses distintos E span <= 15 meses.
        from learning.selector import check_criteria_forward  # noqa: E402
        base = {
            "n_trades": 40, "n_months": 12, "months_span": 15,
            "expectancy": 0.005, "bootstrap_ci_low": 0.001,
            "bootstrap_ci_high": 0.01, "profit_factor": 1.5,
            "max_drawdown": 0.1, "profit_factor_stress": 1.2,
            "blocks_pf_gt_1": 3, "blocks_evaluated": 4,
            "regime_cells": [{"n_trades": 12, "expectancy": 0.005},
                             {"n_trades": 12, "expectancy": 0.004}],
            "outperformance_diluted": 0.01, "r1_pvalue": 0.001,
            "family_m": 15,
        }
        cell = dict(base)
        self.assertTrue(check_criteria_forward(cell, "F3")
                        ["criterios"]["A2"])
        cell = dict(base, months_span=16)  # 12 meses esparsos
        self.assertFalse(check_criteria_forward(cell, "F3")
                         ["criterios"]["A2"])
        cell = dict(base, n_months=11)
        self.assertFalse(check_criteria_forward(cell, "F3")
                         ["criterios"]["A2"])


if __name__ == "__main__":
    unittest.main()
