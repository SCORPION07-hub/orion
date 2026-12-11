"""COST-1/U03 — sensibilidade a custos (Fase 3, Etapa 1, W1-B2).

Cenários (P-19/P-20, E5): base (por mercado), estresse ×1,5
(aplicado separadamente a `fee_pct` e `slippage_bps` da versão de
custos vigente) e zero (congelado/zero). A rodada de sensibilidade
roda o lab (sem modificar `learning/lab.py`) e NUNCA muta o
experimento base: cada cenário tem seu próprio `experiment_id`
(identidade determinística); o cenário base mantém o mesmo id de
uma execução isolada com a mesma configuração.

Bancos temporários (tempfile); nunca toca no banco real.
"""
import json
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

from core.contracts import HypothesisState, StrategyVersion  # noqa: E402
from core.governance import authorize  # noqa: E402
from core.memory import Memory  # noqa: E402
from learning.lab import LabConfig, register_hypothesis, run_experiment  # noqa: E402
from learning.sensitivity import (  # noqa: E402
    a6_verdict,
    base_costs_for,
    run_cost_sensitivity,
    stressed_costs,
    verdict_depends_on_costs,
    zero_costs,
)

NOW = datetime(2026, 12, 6, 12, 0, tzinfo=timezone.utc)
GIT_COMMIT = "teste-commit-fixo-3.2"


def make_memory(testcase):
    tmp = Path(tempfile.mkdtemp())
    testcase.addCleanup(lambda: shutil.rmtree(tmp, ignore_errors=True))
    mem = Memory(tmp / "mem.sqlite", project_root=tmp,
                 manifest_path=tmp / "manifest.json",
                 mirror_path=tmp / "mirror.json",
                 git_commit_fn=lambda r, m, c: "commit-" + c[:8])
    testcase.addCleanup(mem.close)
    return mem


def seed_version(memory):
    memory.append_strategy_version(StrategyVersion(
        strategy_name="trend_rsi", version="v1.0.0",
        rule_text="regra sintética de teste",
        parameters={"teste": True},
        required_indicators=("ema9", "ema21"),
        signal_fn="teste.generate_signals",
        warm_up_lookback=21, git_commit=GIT_COMMIT, created_at=NOW))


def make_df(n=600, start="2026-01-01"):
    stamps = pd.date_range(start=start, periods=n, freq="h", tz="UTC")
    close = [100.0 + 5.0 * math.sin(i / 5.0) + 0.01 * i
             for i in range(n)]
    return pd.DataFrame({
        "timestamp": stamps, "symbol": "BTC", "source": "coinbase",
        "open": close, "high": [c * 1.01 for c in close],
        "low": [c * 0.99 for c in close], "close": close,
        "volume": [1000.0] * n})


def alternating_signals(df):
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
        "symbol": "BTC", "timeframe": "1h", "rows": len(df),
        "period_start": df["timestamp"].iloc[0].isoformat(),
        "period_end": df["timestamp"].iloc[-1].isoformat(),
    }


class TestSensibilidadeCustosA6(unittest.TestCase):
    def setUp(self):
        self.mem = make_memory(self)
        seed_version(self.mem)
        self.hypothesis = register_hypothesis(
            self.mem, "H sintética",
            "A estratégia sintética tem expectância positiva.",
            ("expectância > 0",))
        self.df = make_df()
        self.manifest = make_manifest(self.df)
        self.config = LabConfig(
            git_commit=GIT_COMMIT, r1_n_sims=100,
            bootstrap_n_resamples=200)
        # Gate G1 (P-11, D-X7): a hipótese executada precisa da
        # aprovação vinculada — o teste cumpre a governança.
        authorize(self.mem, "experimento", "Kaua", "Atlas",
                  evidence_refs=("pre-registro",),
                  action_id=f"experimento:{self.hypothesis.hypothesis_id}")

    def _run_kwargs(self, memory):
        return {
            "memory": memory, "hypothesis": self.hypothesis,
            "df": self.df, "signal_fn": alternating_signals,
            "strategy_name": "trend_rsi", "strategy_version": "v1.0.0",
            "symbol": "BTC", "timeframe": "1h",
            "segment": "desenvolvimento", "config": self.config,
            "data_manifest": self.manifest,
        }

    def test_sensibilidade_custos_a6(self):
        """A rodada traz base/estresse/zero; o experimento base mantém
        o mesmo `experiment_id` de uma execução isolada."""
        base_alone = run_experiment(**self._run_kwargs(self.mem))
        mem2 = make_memory(self)
        seed_version(mem2)
        # Mesma hipótese (mesmo id) nas duas memórias: a identidade
        # do experimento cobre o hypothesis_id, então a comparação
        # de ids só vale com a hipótese idêntica.
        hyp2 = self.hypothesis
        with mem2.transaction():
            mem2.append_hypothesis(hyp2)
            mem2.append_hypothesis_state(HypothesisState(
                state_id=0, hypothesis_id=hyp2.hypothesis_id,
                old_state=None, new_state="proposta", approval_id=None,
                decided_at=hyp2.preregistered_at,
                created_at=hyp2.preregistered_at))
        result = run_cost_sensitivity(
            memory=mem2, hypothesis=hyp2, df=self.df,
            signal_fn=alternating_signals, strategy_name="trend_rsi",
            strategy_version="v1.0.0", symbol="BTC", timeframe="1h",
            segment="desenvolvimento", base_config=self.config,
            data_manifest=self.manifest, market="cripto")
        self.assertEqual(set(result["cenarios"]),
                         {"base", "estresse_x1_5", "zero"})
        # Identidade do base preservada.
        self.assertEqual(result["cenarios"]["base"]["experiment_id"],
                         base_alone["experiment_id"])
        # Cenários distintos têm ids distintos (nunca mutação).
        ids = {s["experiment_id"]
               for s in result["cenarios"].values()}
        self.assertEqual(len(ids), 3)
        # Custos maiores -> PF menor ou igual; zero -> PF maior ou igual.
        pf_base = result["cenarios"]["base"]["profit_factor"]
        pf_stress = result["cenarios"]["estresse_x1_5"]["profit_factor"]
        pf_zero = result["cenarios"]["zero"]["profit_factor"]
        for pf in (pf_base, pf_stress, pf_zero):
            self.assertTrue(pf is None or pf == math.inf or pf >= 0)
        if pf_base is not None and pf_stress is not None:
            self.assertLessEqual(pf_stress, pf_base)
        if pf_base is not None and pf_zero is not None:
            self.assertGreaterEqual(pf_zero, pf_base)
        # A6 é True só se PF > 1 com custos ×1,5.
        self.assertEqual(result["a6"],
                         a6_verdict(pf_stress,
                                    result["cenarios"]["estresse_x1_5"]
                                    ["n_trades"]))
        self.assertEqual(result["base"]["experiment_id"],
                         base_alone["experiment_id"])

    def test_run_cost_sensitivity_autoriza_hipotese(self):
        """D-X7 (Wave 2b): ``run_cost_sensitivity`` autoriza a
        hipótese que executa — funciona SEM aprovação pré-semeada
        pelo teste, e a aprovação vinculada fica registrada."""
        mem2 = make_memory(self)
        seed_version(mem2)
        hyp2 = self.hypothesis
        with mem2.transaction():
            mem2.append_hypothesis(hyp2)
            mem2.append_hypothesis_state(HypothesisState(
                state_id=0, hypothesis_id=hyp2.hypothesis_id,
                old_state=None, new_state="proposta", approval_id=None,
                decided_at=hyp2.preregistered_at,
                created_at=hyp2.preregistered_at))
        result = run_cost_sensitivity(
            memory=mem2, hypothesis=hyp2, df=self.df,
            signal_fn=alternating_signals, strategy_name="trend_rsi",
            strategy_version="v1.0.0", symbol="BTC", timeframe="1h",
            segment="desenvolvimento", base_config=self.config,
            data_manifest=self.manifest, market="cripto")
        self.assertEqual(set(result["cenarios"]),
                         {"base", "estresse_x1_5", "zero"})
        approvals = [row for row in mem2.fetch_all("approvals")
                     if row["scope"] == "experimento"
                     and row["decision"] == "aprovado"
                     and f"action:experimento:{hyp2.hypothesis_id}"
                     in json.loads(row["evidence_refs_json"])]
        self.assertEqual(len(approvals), 1)

    def test_autorizacao_registra_proveniencia_dx7_e_nao_kaua(self):
        """Proveniência D-X7 (Wave 2c, item 1): a autorização
        registrada pela produção é decidida pelo COORDENADOR sob a
        decisão D-X7 (autorização geral do Kauã de 10/12/2026,
        19:09) — não é uma decisão direta do Kauã em cada execução.
        ``decided_by`` indica a D-X7; ``requested_by`` é a rodada."""
        mem2 = make_memory(self)
        seed_version(mem2)
        hyp2 = self.hypothesis
        with mem2.transaction():
            mem2.append_hypothesis(hyp2)
            mem2.append_hypothesis_state(HypothesisState(
                state_id=0, hypothesis_id=hyp2.hypothesis_id,
                old_state=None, new_state="proposta", approval_id=None,
                decided_at=hyp2.preregistered_at,
                created_at=hyp2.preregistered_at))
        run_cost_sensitivity(
            memory=mem2, hypothesis=hyp2, df=self.df,
            signal_fn=alternating_signals, strategy_name="trend_rsi",
            strategy_version="v1.0.0", symbol="BTC", timeframe="1h",
            segment="desenvolvimento", base_config=self.config,
            data_manifest=self.manifest, market="cripto")
        approvals = [row for row in mem2.fetch_all("approvals")
                     if row["scope"] == "experimento"
                     and row["decision"] == "aprovado"
                     and f"action:experimento:{hyp2.hypothesis_id}"
                     in json.loads(row["evidence_refs_json"])]
        self.assertEqual(len(approvals), 1)
        row = approvals[0]
        self.assertEqual(row["decided_by"], "coordenador (D-X7)")
        self.assertEqual(row["requested_by"], "sensibilidade_custos")
        refs = json.loads(row["evidence_refs_json"])
        self.assertIn("docs/DECISOES_FASE3_EXECUCAO.md (D-X7)", refs)

    def test_custos_por_mercado_e5(self):
        """E5: ×1,5 por mercado, separado por taxa e slippage."""
        cripto = stressed_costs(base_costs_for("cripto"))
        self.assertAlmostEqual(cripto.fee_pct, 0.0015)
        self.assertAlmostEqual(cripto.slippage_bps, 7.5)
        b3 = stressed_costs(base_costs_for("b3"))
        self.assertAlmostEqual(b3.fee_pct, 0.00075)
        self.assertAlmostEqual(b3.slippage_bps, 15.0)
        self.assertAlmostEqual(zero_costs().fee_pct, 0.0)
        self.assertAlmostEqual(zero_costs().slippage_bps, 0.0)

    def test_veredito_dependente(self):
        """A dependência do veredito é detectada quando base e
        estresse discordam."""
        self.assertTrue(verdict_depends_on_costs(
            {"base": 1.5, "estresse_x1_5": 0.9}, 40))
        self.assertFalse(verdict_depends_on_costs(
            {"base": 1.5, "estresse_x1_5": 1.3}, 40))
        self.assertFalse(verdict_depends_on_costs(
            {"base": 0.8, "estresse_x1_5": 0.7}, 40))


if __name__ == "__main__":
    unittest.main()
