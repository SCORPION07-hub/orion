"""Testes da simulação contínua (Fase 3, sub-etapa 3.7).

Cobre: rodada completa do ciclo sobre série sintética (contextos,
experimento, avaliação, trades, aprendizados, propostas,
recomendações, snapshots e relatório), recusa de holdout antes
de qualquer trabalho e idempotência da reexecução da rodada.

Bancos e diretórios temporários; nunca toca no banco real.
"""
import json
import shutil
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from core.contracts import StrategyVersion  # noqa: E402
from core.memory import Memory  # noqa: E402
from learning import lab as lab_mod  # noqa: E402
from learning.simulation import run_cycle  # noqa: E402

NOW = datetime(2026, 12, 7, 12, 0, tzinfo=timezone.utc)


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
    return mem, tmp


def _synthetic_df(n=500, seed=11):
    """Série sintética com tendência de alta e ruído (sempre há sinal)."""
    rng = np.random.default_rng(seed)
    close = 100.0 * np.exp(np.cumsum(
        rng.normal(0.002, 0.01, size=n)))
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
    """BUY quando EMA9 > EMA21, senão SELL (usa compute_all)."""
    import numpy as np
    out = np.where(df["ema9"] > df["ema21"], "BUY", "SELL")
    return pd.Series(out, index=df.index)


def _job(mem, df, segment="desenvolvimento"):
    hip = lab_mod.register_hypothesis(
        mem, "Rodada sintética",
        "A reexecução sintética registra o ciclo completo.",
        ("n_trades >= 0",), origin="humano")
    return {
        "hypothesis": hip, "df": df, "signal_fn": _signal_fn,
        "strategy_name": "trend_rsi", "strategy_version": "v1.0.0",
        "symbol": "BTC", "timeframe": "1h", "source": "sintetico",
        "segment": segment, "train": 100, "test": 50, "family_m": 1,
        "r1_seed_offset": 0,
        "data_manifest": {"symbol": "BTC", "timeframe": "1h",
                          "source": "sintetico", "segment": segment,
                          "rows": len(df),
                          "period_start": str(df["timestamp"].iloc[0]),
                          "period_end": str(df["timestamp"].iloc[-1])},
    }


def _small_config():
    return lab_mod.LabConfig(
        warm_up=50, min_warm_up=10, wf_train_size=100, wf_test_size=50,
        r1_n_sims=50, bootstrap_n_resamples=100, family_m=1,
        git_commit="abc")


class TestCycle(unittest.TestCase):
    def test_full_cycle_on_synthetic_series(self):
        """Uma rodada registra o ciclo inteiro e gera relatório."""
        mem, tmp = make_memory(self)
        df = _synthetic_df()
        resumo = run_cycle(mem, [_job(mem, df)],
                           lab_config=_small_config(),
                           report_dir=str(tmp / "reports"))
        self.assertEqual(len(resumo["experimentos"]), 1)
        exp = resumo["experimentos"][0]
        self.assertFalse(exp["ja_existia"])
        self.assertGreater(mem.count("contexts"), 0)
        self.assertEqual(mem.count("experiments"), 1)
        self.assertEqual(mem.count("evaluations"), 1)
        self.assertGreaterEqual(mem.count("trades"), 0)
        self.assertGreaterEqual(resumo["aprendizados"], 1)
        self.assertEqual(len(resumo["recomendacoes"]), 1)
        self.assertEqual(resumo["recomendacoes"][0]["action"],
                         "ficar_de_fora")
        self.assertEqual(resumo["snapshots"], 1)
        report = Path(resumo["relatorio_monitoramento"])
        self.assertTrue(report.exists())
        data = json.loads(report.read_text(encoding="utf-8"))
        self.assertEqual(data["title"], "ORION — Relatório de monitoramento")
        self.assertEqual(mem.verify_integrity(persist=False).verdict, "ok")

    def test_holdout_refused_before_any_work(self):
        """Segmento holdout: ValueError e nada é gravado."""
        mem, tmp = make_memory(self)
        df = _synthetic_df()
        job = _job(mem, df, segment="holdout")
        with self.assertRaises(ValueError):
            run_cycle(mem, [job], lab_config=_small_config(),
                      report_dir=str(tmp / "reports"))
        for table in ("contexts", "experiments", "evaluations",
                      "trades", "learnings", "recommendations",
                      "performance"):
            self.assertEqual(mem.count(table), 0)

    def test_second_round_is_idempotent(self):
        """Segunda rodada: experimento recusado como duplicata."""
        mem, tmp = make_memory(self)
        df = _synthetic_df()
        job = _job(mem, df)
        first = run_cycle(mem, [job], lab_config=_small_config(),
                          report_dir=str(tmp / "reports"))
        self.assertFalse(first["experimentos"][0]["ja_existia"])
        second = run_cycle(mem, [job], lab_config=_small_config(),
                           report_dir=str(tmp / "reports"))
        self.assertTrue(second["experimentos"][0]["ja_existia"])
        self.assertEqual(mem.count("experiments"), 1)
        self.assertEqual(mem.count("evaluations"), 1)
        self.assertEqual(second["aprendizados"], 0)
        self.assertEqual(second["hipoteses_motor"], 0)
        self.assertEqual(mem.verify_integrity(persist=False).verdict,
                         "ok")


if __name__ == "__main__":
    unittest.main()
