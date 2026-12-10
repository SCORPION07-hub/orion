"""Testes do contextualizador (Fase 3, sub-etapa 3.1).

Conformidade com a especificação congelada ``ctx-v1``
(docs/FASE3_PROPOSTA_TECNICA.md, Anexo A): ADX(14) com limiar
25,0, volatilidade realizada de 20 log-retornos (ddof=1) e
volume / SMA(20), com ``None`` (``NaN`` no frame) nos casos de
borda — nunca infinito, nunca valor inventado.

Os bancos de memória usados aqui são temporários (tempfile) e
nunca tocam em ``storage/memory/orion_memory.sqlite``.
"""
import math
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

from core.memory import Memory  # noqa: E402
from indicators.trend import adx  # noqa: E402
from learning.context import (  # noqa: E402
    ADX_PERIOD,
    ADX_TREND,
    FEATURES_VERSION,
    VOL_WINDOW,
    build_contexts,
    classify_regime,
    compute_context_frame,
    record_contexts,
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
    return mem


def make_series(n, closes, volume=1000.0, start="2026-01-01"):
    """Série OHLCV sintética a partir de uma lista de fechamentos."""
    closes = np.asarray(closes, dtype=float)
    timestamps = pd.date_range(start=start, periods=n, freq="1h",
                               tz="UTC")
    return pd.DataFrame({
        "timestamp": timestamps,
        "open": closes,
        "high": closes * 1.001,
        "low": closes * 0.999,
        "close": closes,
        "volume": np.full(n, float(volume)),
    })


def trending_closes(n, seed=42):
    """Fechamentos em tendência forte: alta monotônica + ruído pequeno."""
    rng = np.random.default_rng(seed)
    base = 100.0 * (1.001 ** np.arange(n))
    noise = rng.normal(0.0, 0.05, size=n).cumsum() * 0.01
    return base + noise


def flat_closes(n, seed=7):
    """Fechamentos laterais: ruído branco em torno de 100.

    Sem direção sustentada (um seno, por exemplo, sobe e desce por
    vários candles seguidos e o ADX o lê como tendência local).
    """
    rng = np.random.default_rng(seed)
    return 100.0 + rng.normal(0.0, 0.3, size=n)


class TestClassifyRegime(unittest.TestCase):
    def test_none_e_nan_sao_indefinido(self):
        self.assertEqual(classify_regime(None), "indefinido")
        self.assertEqual(classify_regime(float("nan")), "indefinido")
        self.assertEqual(classify_regime(np.nan), "indefinido")

    def test_limiar_25(self):
        self.assertEqual(classify_regime(ADX_TREND), "consolidacao")
        self.assertEqual(classify_regime(25.0001), "tendencia")
        self.assertEqual(classify_regime(0.0), "consolidacao")
        self.assertEqual(classify_regime(100.0), "tendencia")


class TestComputeContextFrame(unittest.TestCase):
    def test_serie_tendencia_forte(self):
        df = make_series(400, trending_closes(400))
        frame = compute_context_frame(df)
        avaliadas = frame.iloc[100:]
        regimes = avaliadas["regime"].value_counts(normalize=True)
        self.assertGreater(regimes.get("tendencia", 0.0), 0.8)

    def test_serie_lateral(self):
        df = make_series(400, flat_closes(400))
        frame = compute_context_frame(df)
        avaliadas = frame.iloc[100:]
        regimes = avaliadas["regime"].value_counts(normalize=True)
        self.assertGreater(regimes.get("consolidacao", 0.0), 0.8)

    def test_serie_curta(self):
        df = make_series(25, flat_closes(25))
        frame = compute_context_frame(df)
        # Menos de 20 log-retornos: vol realizada ausente no início.
        self.assertTrue(frame["realized_vol_20"].iloc[:19].isna().all())
        # Onde o ADX é NaN, o regime é indefinido (nunca inventado).
        sem_adx = frame["adx14"].isna()
        self.assertTrue(sem_adx.any())
        self.assertTrue(
            (frame.loc[sem_adx, "regime"] == "indefinido").all())

    def test_volume_zero(self):
        df = make_series(400, trending_closes(400), volume=0.0)
        frame = compute_context_frame(df)
        ratio = frame["volume_ratio"]
        self.assertTrue(ratio.isna().all())
        self.assertFalse(np.isinf(ratio.to_numpy(dtype=float)).any())

    def test_volume_zero_com_sma_valida_da_zero(self):
        # Volume zero numa linha com SMA válida -> razão 0, não None.
        df = make_series(400, trending_closes(400))
        df.loc[300, "volume"] = 0.0
        frame = compute_context_frame(df)
        self.assertEqual(frame["volume_ratio"].iloc[300], 0.0)

    def test_reprodutibilidade(self):
        df = make_series(400, trending_closes(400))
        first = compute_context_frame(df)
        second = compute_context_frame(df)
        pd.testing.assert_frame_equal(first, second)

    def test_nao_modifica_o_dataframe_original(self):
        df = make_series(100, flat_closes(100))
        original = df.copy()
        compute_context_frame(df)
        pd.testing.assert_frame_equal(df, original)

    def test_colunas_obrigatorias_ausentes(self):
        df = make_series(100, flat_closes(100)).drop(columns=["volume"])
        with self.assertRaises(ValueError):
            compute_context_frame(df)


class TestConformidadeAnexoA(unittest.TestCase):
    def test_adx_confere_com_indicators_trend_adx(self):
        df = make_series(400, trending_closes(400))
        frame = compute_context_frame(df)
        esperado = adx(df["high"], df["low"], df["close"],
                       period=ADX_PERIOD)["adx"]
        pd.testing.assert_series_equal(frame["adx14"], esperado,
                                       check_names=False)

    def test_realized_vol_confere_com_calculo_manual(self):
        df = make_series(400, trending_closes(400))
        frame = compute_context_frame(df)
        close = pd.to_numeric(df["close"], errors="coerce")
        logret = np.log(close / close.shift(1))
        esperado = logret.rolling(window=VOL_WINDOW).std(ddof=1)
        pd.testing.assert_series_equal(frame["realized_vol_20"],
                                       esperado, check_names=False)

    def test_volume_ratio_confere_com_sma20(self):
        df = make_series(400, trending_closes(400))
        frame = compute_context_frame(df)
        sma20 = df["volume"].rolling(window=VOL_WINDOW).mean()
        esperado = df["volume"] / sma20
        pd.testing.assert_series_equal(frame["volume_ratio"], esperado,
                                       check_names=False)

    def test_constantes_ctx_v1(self):
        self.assertEqual(FEATURES_VERSION, "ctx-v1")
        self.assertEqual(ADX_PERIOD, 14)
        self.assertEqual(ADX_TREND, 25.0)
        self.assertEqual(VOL_WINDOW, 20)


class TestBuildContexts(unittest.TestCase):
    def test_um_contexto_por_linha_apos_warm_up(self):
        df = make_series(400, trending_closes(400))
        contexts = build_contexts(df, "BTC", "1h", warm_up=250)
        self.assertEqual(len(contexts), 150)
        self.assertEqual(contexts[0].as_of,
                         df["timestamp"].iloc[250].to_pydatetime())
        for ctx in contexts:
            self.assertEqual(ctx.symbol, "BTC")
            self.assertEqual(ctx.timeframe, "1h")
            self.assertEqual(ctx.warm_up_rows, 250)
            self.assertEqual(ctx.features_version, "ctx-v1")
            self.assertIsNotNone(ctx.context_id)
            self.assertIsNotNone(ctx.as_of.tzinfo)
            self.assertEqual(ctx.as_of.tzinfo, timezone.utc)
        ids = [ctx.context_id for ctx in contexts]
        self.assertEqual(len(set(ids)), len(ids))

    def test_serie_curta_devolve_lista_vazia(self):
        df = make_series(100, flat_closes(100))
        self.assertEqual(build_contexts(df, "BTC", "1h"), [])

    def test_valores_none_em_vez_de_nan(self):
        df = make_series(300, flat_closes(300))
        contexts = build_contexts(df, "BTC", "1h", warm_up=250)
        for ctx in contexts:
            for value in (ctx.adx14, ctx.realized_vol_20,
                          ctx.volume_ratio):
                self.assertTrue(value is None
                                or not math.isnan(value))
                self.assertTrue(value is None
                                or math.isfinite(value))

    def test_colunas_obrigatorias_ausentes(self):
        df = make_series(300, flat_closes(300)).drop(columns=["close"])
        with self.assertRaises(ValueError):
            build_contexts(df, "BTC", "1h")


class TestRecordContexts(unittest.TestCase):
    def test_grava_e_verifica_integridade(self):
        mem = make_memory(self)
        df = make_series(400, trending_closes(400))
        ids = record_contexts(mem, df, "BTC", "1h", warm_up=250)
        self.assertEqual(len(ids), 150)
        self.assertEqual(mem.count("contexts"), 150)
        report = mem.verify_integrity()
        self.assertTrue(report.chain_ok)
        self.assertEqual(report.verdict, "ok")

    def test_segunda_chamada_nao_duplica(self):
        mem = make_memory(self)
        df = make_series(400, trending_closes(400))
        first = record_contexts(mem, df, "BTC", "1h", warm_up=250)
        second = record_contexts(mem, df, "BTC", "1h", warm_up=250)
        self.assertEqual(len(first), 150)
        self.assertEqual(second, [])
        self.assertEqual(mem.count("contexts"), 150)
        report = mem.verify_integrity()
        self.assertTrue(report.chain_ok)

    def test_simbolos_e_timeframes_distintos_nao_colidem(self):
        mem = make_memory(self)
        df = make_series(400, trending_closes(400))
        record_contexts(mem, df, "BTC", "1h", warm_up=250)
        record_contexts(mem, df, "ETH", "1h", warm_up=250)
        self.assertEqual(mem.count("contexts"), 300)


if __name__ == "__main__":
    unittest.main()
