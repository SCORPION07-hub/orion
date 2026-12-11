"""Testes do livro-razão da família (FAM-1/U17) e do gate de
atomicidade da reexecução (E11) — Fase 3 Etapa 2 (W1-B1).

Cobertura (plano §3.1 FAM-1 + revisão §3.5 + P-15/P-16/P-23/P-24/P-25):
- family_m único por janela (o da janela; divergente é recusado
  antes de gravar);
- recorrigição com revogação append-only (nunca UPDATE);
- p bruto nunca decisório;
- E11: mistura de Ns no R1 recusa decisão (falha fechada);
- Holm reportado no result_summary (Bonferroni continua decisivo).

Bancos temporários (tempfile). NUNCA toca em
storage/memory/orion_memory.sqlite nem em storage/history_4y/.
"""
import math
import shutil
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from core.contracts import StrategyVersion  # noqa: E402
from core.governance import authorize  # noqa: E402
from core.memory import Memory  # noqa: E402
from learning.adapters import validate_family_m_unique  # noqa: E402
from learning.lab import (  # noqa: E402
    LabConfig,
    declare_family_window,
    family_m_vigente,
    holm_adjusted_pvalues,
    r1_passou,
    record_family_growth,
    register_hypothesis,
    run_experiment,
    validate_evaluation_set,
)
from strategies.metrics import holm_adjust  # noqa: E402

NOW = datetime(2026, 12, 6, 12, 0, tzinfo=timezone.utc)
GIT_COMMIT = "teste-commit-fixo-familia"


def make_memory(testcase):
    """Memory temporária, com git falso (nunca toca no repositório)."""
    tmp = Path(tempfile.mkdtemp())
    testcase.addCleanup(lambda: shutil.rmtree(tmp, ignore_errors=True))
    mem = Memory(tmp / "mem.sqlite", project_root=tmp,
                 manifest_path=tmp / "manifest.json",
                 mirror_path=tmp / "mirror.json",
                 git_commit_fn=lambda r, m, c: "commit-" + c[:8])
    testcase.addCleanup(mem.close)
    return mem, tmp


def seed_version(memory, name="trend_rsi", version="v1.0.0"):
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
    """Sinal sintético determinístico: BUY a cada 20 linhas, SELL
    10 linhas depois. Garante trades no trecho avaliado."""
    out = []
    for j in range(len(df)):
        if j % 20 == 0:
            out.append("BUY")
        elif j % 20 == 10:
            out.append("SELL")
        else:
            out.append("WAIT")
    return out


def make_manifest(df):
    return {
        "symbol": "BTC",
        "timeframe": "1h",
        "rows": len(df),
        "period_start": df["timestamp"].iloc[0].isoformat(),
        "period_end": df["timestamp"].iloc[-1].isoformat(),
    }


def authorize_experiment(memory, hypothesis_id):
    """Aprovação vinculada exigida pelo gate G1 (P-11, D-X7).

    Sem ela, ``run_experiment`` recusa com ``PermissionError``
    antes de qualquer cálculo ou escrita. O teste cumpre a
    governança — o gate não é afrouxado.
    """
    authorize(memory, "experimento", "Kaua", "Atlas",
              evidence_refs=("pre-registro",),
              action_id=f"experimento:{hypothesis_id}")


class FamilyTestBase(unittest.TestCase):
    """Base: memória temporária + versão + hipótese registradas."""

    def setUp(self):
        self.memory, self.tmp = make_memory(self)
        seed_version(self.memory)
        self.hypothesis = register_hypothesis(
            self.memory, "H sintética",
            "A estratégia sintética tem expectância positiva.",
            ("expectância > 0",))
        self.df = make_df()
        self.manifest = make_manifest(self.df)

    def run_lab(self, hypothesis=None, window_id=None, **overrides):
        kwargs = {
            "memory": self.memory,
            "hypothesis": hypothesis or self.hypothesis,
            "df": self.df,
            "signal_fn": alternating_signals,
            "strategy_name": "trend_rsi",
            "strategy_version": "v1.0.0",
            "symbol": "BTC",
            "timeframe": "1h",
            "segment": "desenvolvimento",
            "config": LabConfig(git_commit=GIT_COMMIT),
            "data_manifest": self.manifest,
        }
        kwargs.update(overrides)
        if window_id is not None:
            kwargs["window_id"] = window_id
        # Gate G1 (P-11, D-X7): a hipótese executada precisa da
        # aprovação vinculada antes de qualquer experimento.
        authorize_experiment(kwargs["memory"],
                             kwargs["hypothesis"].hypothesis_id)
        return run_experiment(**kwargs)

    def counts(self):
        return (self.memory.count("experiments"),
                self.memory.count("evaluations"),
                self.memory.count("trades"))


class TestFamilyLedger(FamilyTestBase):
    """U17: livro-razão append-only (P-15) + tetos de m (P-24)."""

    def test_declaracao_registra_tetos(self):
        seq = declare_family_window(
            self.memory, "JANELA-TESTE", family_m=14, n_r1_sims=100000,
            git_commit=GIT_COMMIT)
        self.assertEqual(seq, 1)
        row = self.memory.latest_family_ledger("JANELA-TESTE")
        self.assertEqual(row["event"], "declaracao")
        self.assertEqual(row["family_m"], 14)
        self.assertEqual(row["n_r1_sims"], 100000)
        self.assertEqual(row["m_max_12m"], 500)
        self.assertEqual(row["m_max_24m"], 2000)
        self.assertEqual(row["factor"], 28)
        self.assertIsNone(row["supersedes_seq"])
        # Tetos de referência com N=10.000 (decisão rejeitada P-13).
        declare_family_window(
            self.memory, "JANELA-N10K", family_m=14, n_r1_sims=10000,
            git_commit=GIT_COMMIT)
        row10k = self.memory.latest_family_ledger("JANELA-N10K")
        self.assertEqual(row10k["m_max_12m"], 50)
        self.assertEqual(row10k["m_max_24m"], 200)
        report = self.memory.verify_integrity()
        self.assertEqual(report.verdict, "ok")

    def test_segunda_declaracao_recusada(self):
        declare_family_window(
            self.memory, "JANELA-TESTE", family_m=14, n_r1_sims=100000,
            git_commit=GIT_COMMIT)
        with self.assertRaises(ValueError):
            declare_family_window(
                self.memory, "JANELA-TESTE", family_m=15,
                n_r1_sims=100000, git_commit=GIT_COMMIT)
        # Crescer m é evento novo, não segunda declaração.
        self.assertEqual(self.memory.count("family_ledger"), 1)

    def test_crescimento_acima_do_teto_recusado(self):
        declare_family_window(
            self.memory, "JANELA-TESTE", family_m=14, n_r1_sims=100000,
            git_commit=GIT_COMMIT)
        with self.assertRaises(ValueError):
            record_family_growth(
                self.memory, "JANELA-TESTE", 501,
                git_commit=GIT_COMMIT)
        self.assertEqual(self.memory.count("family_ledger"), 1)

    def test_ledger_append_only(self):
        declare_family_window(
            self.memory, "JANELA-TESTE", family_m=14, n_r1_sims=100000,
            git_commit=GIT_COMMIT)
        with self.assertRaises(Exception):
            self.memory._conn.execute(
                "UPDATE family_ledger SET family_m = 15 WHERE seq = 1")
        with self.assertRaises(Exception):
            self.memory._conn.execute(
                "DELETE FROM family_ledger WHERE seq = 1")


class TestFamilyMUnicoPorJanela(FamilyTestBase):
    """Plano §3.1 FAM-1: family_m único por janela."""

    def test_family_m_unico_por_janela(self):
        declare_family_window(
            self.memory, "JANELA-TESTE", family_m=14, n_r1_sims=100,
            git_commit=GIT_COMMIT)
        config = LabConfig(git_commit=GIT_COMMIT, family_m=14,
                           r1_n_sims=100)
        out1 = self.run_lab(window_id="JANELA-TESTE", config=config)
        hip2 = register_hypothesis(
            self.memory, "H sintética 2",
            "Segunda hipótese da mesma janela.",
            ("expectância > 0",))
        out2 = self.run_lab(hypothesis=hip2, window_id="JANELA-TESTE",
                            config=config)
        self.assertNotEqual(out1["experiment_id"],
                            out2["experiment_id"])
        rows = self.memory.fetch_all("evaluations")
        self.assertEqual(len(rows), 2)
        for row in rows:
            self.assertEqual(row["family_m"], 14)
        self.assertEqual(family_m_vigente(self.memory, "JANELA-TESTE"),
                         14)

    def test_family_m_divergente_recusado_antes_de_gravar(self):
        declare_family_window(
            self.memory, "JANELA-TESTE", family_m=14, n_r1_sims=100,
            git_commit=GIT_COMMIT)
        config = LabConfig(git_commit=GIT_COMMIT, family_m=15,
                           r1_n_sims=100)
        with self.assertRaises(ValueError):
            self.run_lab(window_id="JANELA-TESTE", config=config)
        self.assertEqual(self.counts(), (0, 0, 0))

    def test_janela_sem_declaracao_recusa(self):
        config = LabConfig(git_commit=GIT_COMMIT, family_m=14,
                           r1_n_sims=100)
        with self.assertRaises(ValueError):
            self.run_lab(window_id="JANELA-INEXISTENTE", config=config)
        self.assertEqual(self.counts(), (0, 0, 0))

    def test_validate_family_m_unique(self):
        rows = [{"family_m": 14}, {"family_m": 14}]
        self.assertEqual(validate_family_m_unique(rows), 14)
        with self.assertRaises(ValueError):
            validate_family_m_unique(
                [{"family_m": 14}, {"family_m": 1}])
        with self.assertRaises(ValueError):
            validate_family_m_unique([{"family_m": None}])
        with self.assertRaises(ValueError):
            validate_family_m_unique([])


class TestRecorrecaoRevogaSignificancia(FamilyTestBase):
    """Plano §3.1 FAM-1: recorrigição com revogação append-only."""

    def test_recorrecao_revoga_significancia(self):
        declare_family_window(
            self.memory, "JANELA-TESTE", family_m=14, n_r1_sims=100000,
            git_commit=GIT_COMMIT)
        antes = self.memory.fetch_all("family_ledger")
        self.assertEqual(len(antes), 1)
        hash_antes = antes[0]["record_hash"]
        # p bruto 0,0017: ×28 = 0,0476 (< 0,05, significativo);
        # ×30 = 0,0510 (≥ 0,05, significância perdida).
        res = record_family_growth(
            self.memory, "JANELA-TESTE", 15, p_bruto=0.0017, alfa=0.05,
            git_commit=GIT_COMMIT)
        self.assertTrue(res["revogou"])
        self.assertAlmostEqual(res["p_corr_antes"], 0.0476)
        self.assertAlmostEqual(res["p_corr_depois"], 0.051)
        eventos = self.memory.family_ledger_events("JANELA-TESTE")
        self.assertEqual(
            [e["event"] for e in eventos],
            ["declaracao", "crescimento_m", "recorrigicao",
             "revogacao"])
        # A declaração original NÃO foi reescrita (nunca UPDATE).
        depois = self.memory.fetch_all("family_ledger")
        self.assertEqual(depois[0]["record_hash"], hash_antes)
        self.assertEqual(depois[0]["family_m"], 14)
        # Cadeia de supersedes_seq liga os eventos novos.
        self.assertEqual(eventos[1]["supersedes_seq"], 1)
        self.assertEqual(eventos[2]["supersedes_seq"], 2)
        self.assertEqual(eventos[3]["supersedes_seq"], 3)
        self.assertEqual(family_m_vigente(self.memory, "JANELA-TESTE"),
                         15)
        report = self.memory.verify_integrity()
        self.assertEqual(report.verdict, "ok")

    def test_recorrecao_sem_perda_nao_revoga(self):
        declare_family_window(
            self.memory, "JANELA-TESTE", family_m=14, n_r1_sims=100000,
            git_commit=GIT_COMMIT)
        # p bruto 0,15: corrigido 1,0 nos dois m — nada a revogar.
        res = record_family_growth(
            self.memory, "JANELA-TESTE", 15, p_bruto=0.15, alfa=0.05,
            git_commit=GIT_COMMIT)
        self.assertFalse(res["revogou"])
        eventos = self.memory.family_ledger_events("JANELA-TESTE")
        self.assertEqual(
            [e["event"] for e in eventos],
            ["declaracao", "crescimento_m", "recorrigicao"])


class TestR1BrutoNuncaDecide(FamilyTestBase):
    """Plano §3.1 FAM-1 (F-R1-1): p bruto nunca decide."""

    def test_r1_bruto_nunca_decide(self):
        # Bruto 0,04 < 0,05; corrigido ×28 = 1,0: REPROVA.
        self.assertFalse(r1_passou(0.04, 14))
        self.assertFalse(r1_passou(0.04, 14, alfa=0.05))
        # Corrigido 0,028 < 0,05: passa — decide o corrigido.
        self.assertTrue(r1_passou(0.001, 14))
        # Sem p ou sem família: falha fechada.
        self.assertFalse(r1_passou(None, 14))
        self.assertFalse(r1_passou(0.001, None))

    def test_summary_traz_corrigido_e_holm(self):
        config = LabConfig(git_commit=GIT_COMMIT, family_m=14,
                           r1_n_sims=100)
        out = self.run_lab(config=config)
        row = self.memory.get_row("experiments", "experiment_id",
                                  out["experiment_id"])
        import json
        summary = json.loads(row["result_summary_json"])
        self.assertIn("r1_pvalue", summary)
        self.assertIn("r1_pvalue_corrigido", summary)
        self.assertIn("r1_pvalue_holm", summary)
        bruto = summary["r1_pvalue"]
        if bruto is not None:
            self.assertAlmostEqual(
                summary["r1_pvalue_corrigido"],
                min(1.0, bruto * 28))


class TestAtomicidadeE11(FamilyTestBase):
    """E11 (P-23): reexecução tudo-ou-nada por conjunto; mistura
    de Ns recusa decisão (falha fechada)."""

    def test_mistura_de_n_recusa_decisao(self):
        rows = [{"r1_n_sims": 100000, "family_m": 14,
                 "evaluation_id": "a"},
                {"r1_n_sims": 1000, "family_m": 14,
                 "evaluation_id": "b"}]
        with self.assertRaises(ValueError) as ctx:
            validate_evaluation_set(rows)
        self.assertIn("100000", str(ctx.exception))
        self.assertIn("1000", str(ctx.exception))

    def test_conjunto_homogeneo_devolve_n(self):
        rows = [{"r1_n_sims": 100000, "family_m": 14},
                {"r1_n_sims": 100000, "family_m": 14}]
        self.assertEqual(validate_evaluation_set(rows), 100000)

    def test_conjunto_vazio_ou_sem_n_recusa(self):
        with self.assertRaises(ValueError):
            validate_evaluation_set([])
        with self.assertRaises(ValueError):
            validate_evaluation_set([{"r1_n_sims": None}])
        with self.assertRaises(ValueError):
            validate_evaluation_set([{"r1_n_sims": 100000},
                                     {"family_m": 14},
                                     {"r1_n_sims": 100000}])

    def test_run_com_n_divergente_do_livro_recusado(self):
        declare_family_window(
            self.memory, "JANELA-TESTE", family_m=14, n_r1_sims=100,
            git_commit=GIT_COMMIT)
        config = LabConfig(git_commit=GIT_COMMIT, family_m=14,
                           r1_n_sims=1000)
        with self.assertRaises(ValueError):
            self.run_lab(window_id="JANELA-TESTE", config=config)
        self.assertEqual(self.counts(), (0, 0, 0))


class TestHolmReportado(FamilyTestBase):
    """Holm (P-25): reportado no result_summary; Bonferroni
    continua decisivo."""

    def test_holm_helper_confere_com_metrics(self):
        ps = [0.01, 0.04, 0.03]
        self.assertEqual(holm_adjusted_pvalues(ps),
                         holm_adjust(ps))
        self.assertEqual(holm_adjusted_pvalues([]), [])
        with self.assertRaises(ValueError):
            holm_adjusted_pvalues([0.01, None])

    def test_holm_no_summary_cobre_a_janela(self):
        config = LabConfig(git_commit=GIT_COMMIT, family_m=14,
                           r1_n_sims=100)
        out1 = self.run_lab(config=config)
        hip2 = register_hypothesis(
            self.memory, "H sintética 2",
            "Segunda hipótese da mesma janela.",
            ("expectância > 0",))
        out2 = self.run_lab(hypothesis=hip2, config=config)
        import json
        summaries = []
        for out in (out1, out2):
            row = self.memory.get_row("experiments", "experiment_id",
                                      out["experiment_id"])
            summaries.append(json.loads(row["result_summary_json"]))
        p1 = summaries[0]["r1_pvalue"]
        p2 = summaries[1]["r1_pvalue"]
        # Primeiro registro: família de 1 → Holm == bruto.
        self.assertEqual(summaries[0]["r1_pvalue_holm"], p1)
        # Segundo registro: Holm sobre [p1, p2], na ordem.
        esperado = holm_adjust([p1, p2])
        self.assertAlmostEqual(summaries[1]["r1_pvalue_holm"],
                               esperado[1])
        # Holm nunca decide: o decisivo continua sendo o
        # Bonferroni (r1_pvalue_corrigido).
        for summary in summaries:
            self.assertAlmostEqual(
                summary["r1_pvalue_corrigido"],
                min(1.0, summary["r1_pvalue"] * 28))


if __name__ == "__main__":
    unittest.main()
