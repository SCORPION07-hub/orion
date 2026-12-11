"""Testes dos leftovers da Wave 3/4 (L2-CÓDIGO): B3, B4/D-X27 e D-X29.

- B3 (defeito novo de atomicidade): ``run_cycle`` pré-valida o
  conjunto de avaliações armazenado (N único E ``family_m`` único,
  via o validador E11 existente) ANTES de qualquer escrita; em
  inconsistência, recusa fail-closed sem alterar nenhuma contagem.
- B4 / D-X27: ``run_cycle`` aceita o segmento ``forward``.
- D-X29: ``recommend()`` (e o caminho forward) sobre conjunto
  inconsistente devolve ``ficar_de_fora`` com motivo explícito no
  ``evidence_summary`` — nunca levanta no meio da decisão. A
  recusa permanece (nenhuma aprovação sobre conjunto misto); só a
  expressão muda, de exceção para veredito. O validador E11 em si
  (``validate_evaluation_set``) continua levantando — é o gate.

Bancos e diretórios temporários; nunca toca no banco real nem no
holdout (fixtures sintéticas).
"""
import json
import shutil
import sys
import tempfile
import unittest
import uuid
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from core.contracts import (  # noqa: E402
    BootstrapResult,
    Costs,
    EvaluationRecord,
    ExperimentRecord,
    MarketContext,
    Metrics,
    StrategyVersion,
)
from core.governance import authorize  # noqa: E402
from core.library import change_state, register_version  # noqa: E402
from core.memory import Memory  # noqa: E402
from learning import lab as lab_mod  # noqa: E402
from learning.lab import validate_evaluation_set  # noqa: E402
from learning.selector import recommend  # noqa: E402
from learning.simulation import run_cycle  # noqa: E402

NOW = datetime(2026, 12, 7, 12, 0, tzinfo=timezone.utc)
COSTS = Costs(fee_pct=0.001, slippage_bps=5.0)

TABLES_CONTADAS = (
    "approvals", "contexts", "experiments", "evaluations", "trades",
    "learnings", "recommendations", "performance", "hypotheses",
    "hypothesis_states", "family_ledger",
)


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
    for version in ("v1.0.0", "v2.0.0"):
        mem.append_strategy_version(StrategyVersion(
            strategy_name="trend_rsi", version=version, rule_text="r",
            parameters={"ema_fast": 9},
            required_indicators=("ema9",),
            signal_fn="strategies.trend_rsi.generate_signals",
            warm_up_lookback=21, git_commit="abc", created_at=NOW))
    return mem, tmp


def _synthetic_df(n=500, seed=11):
    rng = np.random.default_rng(seed)
    close = 100.0 * np.exp(np.cumsum(
        rng.normal(0.002, 0.02, size=n)))
    timestamps = pd.date_range("2024-01-01", periods=n, freq="h",
                               tz="UTC")
    return pd.DataFrame({
        "timestamp": timestamps,
        "symbol": "BTC",
        "source": "sintetico",
        "open": close * (1 + rng.normal(0, 0.001, size=n)),
        "high": close * 1.005,
        "low": close * 0.995,
        "close": close,
        "volume": rng.uniform(90, 110, size=n),
    })


def _signal_fn(df):
    out = np.where(df["ema9"] > df["ema21"], "BUY", "SELL")
    return pd.Series(out, index=df.index)


def _job(mem, df, segment="desenvolvimento", version="v1.0.0",
         family_m=1):
    # Sem aprovação pré-semeada: a produção (run_cycle, D-X7)
    # autoriza a hipótese que executa.
    hip = lab_mod.register_hypothesis(
        mem, "Rodada sintética leftover",
        "Job sintético dos leftovers da Wave 3/4.",
        ("n_trades >= 0",), origin="humano")
    return {
        "hypothesis": hip, "df": df, "signal_fn": _signal_fn,
        "strategy_name": "trend_rsi", "strategy_version": version,
        "symbol": "BTC", "timeframe": "1h", "source": "sintetico",
        "segment": segment, "train": 100, "test": 50,
        "family_m": family_m,
        "wf_override_synthetic": True,
        "r1_seed_offset": 0,
        "data_manifest": {"symbol": "BTC", "timeframe": "1h",
                          "source": "sintetico", "segment": segment,
                          "rows": len(df),
                          "period_start": str(df["timestamp"].iloc[0]),
                          "period_end": str(df["timestamp"].iloc[-1])},
    }


def _small_config():
    # warm_up 200 (não 50): a prova de warm-up (I-70/D-X20) exige
    # que os indicadores tenham convergido — com warm_up 50 o EMA21
    # ainda não convergiu (erro ~2e-2 > tol 1e-6) e a prova reprova
    # a série sintética. 200 passa. É escolha do fixture sintético,
    # não mudança de critério de produção (o LabConfig padrão segue
    # com warm_up 250). Mesmo valor do teste sintético do BankOps.
    return lab_mod.LabConfig(
        warm_up=200, min_warm_up=10, wf_train_size=100, wf_test_size=50,
        r1_n_sims=50, bootstrap_n_resamples=100, family_m=1,
        git_commit="abc")


def _contagens(mem):
    return {tabela: mem.count(tabela) for tabela in TABLES_CONTADAS}


def _register(mem, name, version, state):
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
            "REPROVADA": ["REPROVADA"]}[state]
    for step in path:
        approval = authorize(
            mem, "mudanca_estado_estrategia", "Kaua", "Atlas",
            evidence_refs=("doc",), decided_at=NOW,
            action_id=f"mudanca_estado_estrategia:{name}:{version}:{step}")
        change_state(mem, name, version, step, approval,
                     decided_at=NOW)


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


def _experiment(mem, family_m=14, segment="desenvolvimento"):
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
                timeframe="1h", experiment_id=None, family_m=14,
                r1_n_sims=1000, r1_pvalue=0.001,
                segment="desenvolvimento", metrics=None,
                bootstrap=None):
    ev = EvaluationRecord(
        evaluation_id=str(uuid.uuid4()), strategy_name=name,
        strategy_version=version, symbol=symbol, timeframe=timeframe,
        segment=segment, method="walk_forward_lab",
        warm_up=250, min_warm_up=250, costs=COSTS,
        periods_per_year=8760, metrics=metrics or _metrics(),
        r1_pvalue=r1_pvalue, r1_n_sims=r1_n_sims, r1_seed=7,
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


class TestB3PreVoo(unittest.TestCase):
    """B3: pré-voo E11 no ``run_cycle`` — recusa ANTES de escrever."""

    def test_conjunto_misto_recusa_sem_escrever_nada(self):
        """Conjunto armazenado misto (V2 m=1 × demais m=14, como o
        banco real): o ciclo recusa e nenhuma contagem muda."""
        mem, tmp = make_memory(self)
        df = _synthetic_df()
        # Semeia o conjunto misto com dois ciclos uniformes.
        run_cycle(mem, [_job(mem, df, version="v1.0.0", family_m=1)],
                  lab_config=_small_config(),
                  report_dir=str(tmp / "reports"))
        run_cycle(mem, [_job(mem, df, version="v2.0.0", family_m=14)],
                  lab_config=_small_config(),
                  report_dir=str(tmp / "reports"))
        self.assertEqual(mem.count("evaluations"), 2)
        # O terceiro ciclo (job novo) é recusado pelo pré-voo.
        job = _job(mem, df, version="v1.0.0", family_m=1)
        antes = _contagens(mem)
        relatorios_antes = sorted(
            p.name for p in (tmp / "reports").glob("*")
            if p.is_file()) if (tmp / "reports").exists() else []
        with self.assertRaises(ValueError) as ctx:
            run_cycle(mem, [job], lab_config=_small_config(),
                      report_dir=str(tmp / "reports"))
        self.assertIn("family_m", str(ctx.exception))
        self.assertEqual(_contagens(mem), antes)
        relatorios_depois = sorted(
            p.name for p in (tmp / "reports").glob("*")
            if p.is_file()) if (tmp / "reports").exists() else []
        self.assertEqual(relatorios_depois, relatorios_antes)

    def test_conjunto_uniforme_prossegue(self):
        """Conjunto armazenado uniforme: o ciclo prossegue e registra
        o experimento novo."""
        mem, tmp = make_memory(self)
        df = _synthetic_df()
        run_cycle(mem, [_job(mem, df, version="v1.0.0", family_m=1)],
                  lab_config=_small_config(),
                  report_dir=str(tmp / "reports"))
        resumo = run_cycle(
            mem, [_job(mem, df, version="v1.0.0", family_m=1)],
            lab_config=_small_config(),
            report_dir=str(tmp / "reports"))
        self.assertEqual(len(resumo["experimentos"]), 1)
        self.assertEqual(mem.count("experiments"), 2)
        self.assertEqual(mem.count("evaluations"), 2)
        self.assertEqual(len(resumo["recomendacoes"]), 1)

    def test_sem_avaliacoes_prossegue(self):
        """Sem avaliação armazenada não há conjunto a validar: o
        ciclo prossegue (o pré-voo não veta o primeiro ciclo)."""
        mem, tmp = make_memory(self)
        df = _synthetic_df()
        resumo = run_cycle(mem, [_job(mem, df)],
                           lab_config=_small_config(),
                           report_dir=str(tmp / "reports"))
        self.assertEqual(len(resumo["experimentos"]), 1)


class TestB4Forward(unittest.TestCase):
    """B4 / D-X27: ``run_cycle`` aceita o segmento ``forward``."""

    def test_ciclo_forward_roda_a_mecanica(self):
        """Um ciclo com segmento forward é aceito e roda a mecânica
        completa (experimento, avaliação, recomendação, snapshot,
        relatório) — sem inventar dado forward: a série é sintética."""
        mem, tmp = make_memory(self)
        df = _synthetic_df()
        resumo = run_cycle(mem, [_job(mem, df, segment="forward")],
                           lab_config=_small_config(),
                           report_dir=str(tmp / "reports"))
        self.assertEqual(len(resumo["experimentos"]), 1)
        self.assertFalse(resumo["experimentos"][0]["ja_existia"])
        self.assertEqual(mem.count("experiments"), 1)
        self.assertEqual(mem.count("evaluations"), 1)
        ev = mem.fetch_all("evaluations")[0]
        self.assertEqual(ev["segment"], "forward")
        self.assertEqual(len(resumo["recomendacoes"]), 1)
        self.assertEqual(resumo["snapshots"], 1)
        self.assertTrue(Path(resumo["relatorio_monitoramento"]).exists())
        self.assertEqual(mem.verify_integrity(persist=False).verdict,
                         "ok")


class TestDX29RecommendVeredito(unittest.TestCase):
    """D-X29: conjunto inconsistente -> ``ficar_de_fora`` com
    motivo, nunca exceção."""

    def test_conjunto_misto_family_m_devolve_ficar_de_fora(self):
        """O caso do banco real (V2 m=1 × demais m=14): o seletor
        decide ``ficar_de_fora`` e registra o motivo."""
        mem = make_memory(self)[0]
        _register(mem, "ficticia", "v1.0.0", "EM INVESTIGACAO")
        _register(mem, "outra", "v2.0.0", "EM INVESTIGACAO")
        ctx_id = _context(mem, "tendencia")
        exp1 = _experiment(mem, family_m=14)
        _evaluation(mem, experiment_id=exp1, family_m=14)
        exp2 = _experiment(mem, family_m=1)
        _evaluation(mem, name="outra", version="v2.0.0",
                    experiment_id=exp2, family_m=1)
        rec = recommend(mem, "BTC", "1h", ctx_id, NOW)
        self.assertEqual(rec.action, "ficar_de_fora")
        self.assertIsNone(rec.strategy_name)
        motivo = json.dumps(rec.evidence_summary, default=str)
        self.assertIn("family_m", motivo)
        self.assertEqual(mem.count("recommendations"), 1)
        gravada = mem.fetch_all("recommendations")[0]
        self.assertEqual(gravada["action"], "ficar_de_fora")

    def test_conjunto_misto_n_devolve_ficar_de_fora(self):
        """Mistura de Ns do R1: mesmo veredito, motivo menciona N."""
        mem = make_memory(self)[0]
        _register(mem, "ficticia", "v1.0.0", "EM INVESTIGACAO")
        _register(mem, "outra", "v2.0.0", "EM INVESTIGACAO")
        ctx_id = _context(mem, "tendencia")
        exp1 = _experiment(mem, family_m=14)
        _evaluation(mem, experiment_id=exp1, family_m=14,
                    r1_n_sims=100000)
        exp2 = _experiment(mem, family_m=14)
        _evaluation(mem, name="outra", version="v2.0.0",
                    experiment_id=exp2, family_m=14, r1_n_sims=1000)
        rec = recommend(mem, "BTC", "1h", ctx_id, NOW)
        self.assertEqual(rec.action, "ficar_de_fora")
        motivo = json.dumps(rec.evidence_summary, default=str)
        self.assertIn("100000", motivo)
        self.assertIn("1000", motivo)

    def test_conjunto_uniforme_caminho_normal_inalterado(self):
        """Conjunto uniforme que passa em tudo: o caminho normal não
        muda (EM INVESTIGACAO -> simular)."""
        mem = make_memory(self)[0]
        _register(mem, "ficticia", "v1.0.0", "EM INVESTIGACAO")
        ctx_id = _context(mem, "tendencia")
        exp_id = _experiment(mem, family_m=14)
        _evaluation(mem, experiment_id=exp_id, family_m=14)
        rec = recommend(mem, "BTC", "1h", ctx_id, NOW)
        self.assertEqual(rec.action, "simular")
        self.assertEqual(rec.strategy_name, "ficticia")

    def test_forward_misto_devolve_ficar_de_fora(self):
        """Caminho forward sobre conjunto forward misto: ficar de
        fora com marcador INCONCLUSIVO e motivo explícito."""
        mem = make_memory(self)[0]
        _register(mem, "ficticia", "v1.0.0", "EM INVESTIGACAO")
        _register(mem, "outra", "v2.0.0", "EM INVESTIGACAO")
        ctx_id = _context(mem, "tendencia")
        exp1 = _experiment(mem, family_m=14, segment="forward")
        _evaluation(mem, experiment_id=exp1, family_m=14,
                    segment="forward")
        exp2 = _experiment(mem, family_m=1, segment="forward")
        _evaluation(mem, name="outra", version="v2.0.0",
                    experiment_id=exp2, family_m=1,
                    segment="forward")
        rec = recommend(mem, "BTC", "1h", ctx_id, NOW,
                        forward=True, stage="F3")
        self.assertEqual(rec.action, "ficar_de_fora")
        self.assertEqual(
            rec.evidence_summary["decision_code"], "INCONCLUSIVO")
        motivo = json.dumps(rec.evidence_summary, default=str)
        self.assertIn("family_m", motivo)
        self.assertEqual(mem.count("recommendations"), 1)

    def test_validador_e11_continua_levantando(self):
        """D-X29 não afrouxa o gate: o validador em si continua
        recusando conjunto misto com ValueError (só a expressão do
        ``recommend`` muda)."""
        rows = [{"r1_n_sims": 1000, "family_m": 14,
                 "evaluation_id": "a"},
                {"r1_n_sims": 1000, "family_m": 1,
                 "evaluation_id": "b"}]
        with self.assertRaises(ValueError) as ctx:
            validate_evaluation_set(rows)
        self.assertIn("family_m", str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
