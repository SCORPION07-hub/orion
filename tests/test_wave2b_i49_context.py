"""Testes Wave 2b — I-49 resto (PERF): ligação de ``record_contexts``
ao lookup indexado + otimização de ``build_contexts``.

RED-GREEN:
- os testes de fiação (``test_segunda_chamada_nao_usa_fetch_all`` e
  ``test_dedup_com_memoria_stub_strings_iso``) FALHAM antes da
  correção: ``record_contexts`` ainda varre ``fetch_all("contexts")``
  e converte cada ``as_of`` com ``pd.to_datetime`` (~17 s na 2ª
  chamada com 20k linhas).
- os testes de equivalência (golden SHA-256) PASSAM antes e TÊM de
  continuar passando depois: mesma entrada -> mesmos contextos,
  mesmos valores, mesma ordem. Se qualquer hash mudar, a otimização
  é descartada.
- os testes de ``_deep_freeze`` provam que a cadeia existente
  continua verificável se ``core/contracts.py`` mudar: o JSON
  canônico de um contexto fixo é constante, dicts aninhados viram
  ``FrozenDict``, listas viram tuplas, e ``verify_integrity()``
  continua ``ok`` após gravar com o caminho otimizado.

Bancos temporários (tempfile); nunca o banco real.
"""
import contextlib
import hashlib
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

from core.contracts import FrozenDict, MarketContext, canonical_json  # noqa: E402
from core.contracts import AnalysisReport, SeriesManifest  # noqa: E402
from core.memory import Memory  # noqa: E402
from learning.context import build_contexts, record_contexts  # noqa: E402

# Constantes golden capturadas ANTES da otimização
# (/tmp/golden_w2b.py, código original, DF determinístico seed 42).
GOLDEN_600_SHA = (
    "5f4c25cfb41ed16ab726b8b5d9291586aa31be11582e6c7b2d404282cbe559c3")
GOLDEN_20K_SHA = (
    "09a0b8a211d1b1506d8dd338f58245b4cab3c27fcf82a81e73e1ef0ef2c4b0e6")
GOLDEN_FIXED_CTX_JSON = (
    '{"adx14":30.5,"as_of":"2024-01-01T00:00:00Z",'
    '"context_id":"00000000-0000-0000-0000-000000000001",'
    '"features_version":"ctx-v1","realized_vol_20":0.0123,'
    '"regime":"tendencia","symbol":"BTC","timeframe":"1h",'
    '"volume_ratio":1.25,"warm_up_rows":250}')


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


def make_series(n, seed=42):
    """Série OHLCV sintética determinística (mesma de golden_w2b.py)."""
    rng = np.random.default_rng(seed)
    base = 100.0 * (1.001 ** np.arange(n))
    noise = rng.normal(0.0, 0.05, size=n).cumsum() * 0.01
    closes = base + noise
    timestamps = pd.date_range(start="2024-01-01", periods=n, freq="1h",
                               tz="UTC")
    return pd.DataFrame({
        "timestamp": timestamps,
        "open": closes,
        "high": closes * 1.001,
        "low": closes * 0.999,
        "close": closes,
        "volume": np.full(n, 1000.0),
    })


def fields_of(ctxs):
    """Campos de negócio (exceto context_id, UUID aleatório)."""
    return [[c.as_of.isoformat(), c.regime, c.adx14, c.realized_vol_20,
             c.volume_ratio, c.symbol, c.timeframe, c.warm_up_rows,
             c.features_version] for c in ctxs]


def sha_of_fields(ctxs):
    return hashlib.sha256(
        canonical_json(fields_of(ctxs)).encode("utf-8")).hexdigest()


class FakeMemoryDedup:
    """Memória mínima para provar a fiação da dedup.

    ``existing_context_asofs`` devolve strings ISO como armazenadas
    (aqui no formato ``+00:00``, variante do ``Z`` canônico) e
    ``fetch_all`` levanta — se ``record_contexts`` o chamar, o
    teste falha. ``append_context`` só registra o que receberia.
    """

    def __init__(self):
        self.appended = []

    def existing_context_asofs(self, symbol, timeframe,
                               features_version):
        return {c.as_of.isoformat() for c in self.appended
                if c.symbol == symbol and c.timeframe == timeframe
                and c.features_version == features_version}

    def fetch_all(self, table):
        raise AssertionError(
            "record_contexts não deve chamar fetch_all")

    @contextlib.contextmanager
    def transaction(self):
        yield

    def append_context(self, ctx):
        self.appended.append(ctx)
        return ctx.context_id


class TestRecordContextsDedupIndexada(unittest.TestCase):
    def test_segunda_chamada_nao_usa_fetch_all(self):
        mem = make_memory(self)
        df = make_series(400)
        first = record_contexts(mem, df, "BTC", "1h", warm_up=250)
        self.assertEqual(len(first), 150)
        mem.fetch_all = lambda table: (_ for _ in ()).throw(
            AssertionError("record_contexts não deve chamar fetch_all"))
        second = record_contexts(mem, df, "BTC", "1h", warm_up=250)
        self.assertEqual(second, [])
        self.assertEqual(mem.count("contexts"), 150)

    def test_dedup_com_memoria_stub_strings_iso(self):
        mem = FakeMemoryDedup()
        df = make_series(400)
        first = record_contexts(mem, df, "BTC", "1h", warm_up=250)
        self.assertEqual(len(first), 150)
        self.assertEqual(len(mem.appended), 150)
        # 2ª chamada: o stub devolve os as_of como strings ISO com
        # "+00:00" — a dedup tem de reconhecê-los como já gravados.
        second = record_contexts(mem, df, "BTC", "1h", warm_up=250)
        self.assertEqual(second, [])
        self.assertEqual(len(mem.appended), 150)

    def test_dedup_parcial_grava_so_os_novos(self):
        mem = FakeMemoryDedup()
        df = make_series(400)
        record_contexts(mem, df, "BTC", "1h", warm_up=250)
        df2 = make_series(500)
        ids = record_contexts(mem, df2, "BTC", "1h", warm_up=250)
        # 500 linhas - 250 warm-up = 250 contextos; 150 já existem.
        self.assertEqual(len(ids), 100)
        self.assertEqual(len(mem.appended), 250)


class TestBuildContextsEquivalencia(unittest.TestCase):
    def test_golden_600_linhas(self):
        df = make_series(600)
        ctxs = build_contexts(df, "BTC", "1h", warm_up=250)
        self.assertEqual(len(ctxs), 350)
        self.assertEqual(sha_of_fields(ctxs), GOLDEN_600_SHA)

    def test_golden_20k_linhas(self):
        df = make_series(20000)
        ctxs = build_contexts(df, "BTC", "1h", warm_up=250)
        self.assertEqual(len(ctxs), 19750)
        self.assertEqual(sha_of_fields(ctxs), GOLDEN_20K_SHA)

    def test_tz_nao_utc_convertido_para_utc(self):
        df = make_series(300)
        df["timestamp"] = df["timestamp"].dt.tz_convert(
            "America/Sao_Paulo")
        ctxs = build_contexts(df, "BTC", "1h", warm_up=250)
        df_utc = make_series(300)
        esperados = build_contexts(df_utc, "BTC", "1h", warm_up=250)
        self.assertEqual(len(ctxs), len(esperados))
        for got, want in zip(ctxs, esperados):
            self.assertEqual(got.as_of, want.as_of)
            self.assertEqual(got.as_of.tzinfo, timezone.utc)
            self.assertEqual(got.regime, want.regime)
            self.assertEqual(got.adx14, want.adx14)

    def test_timestamp_nat_levanta_valueerror(self):
        df = make_series(300)
        df.loc[260, "timestamp"] = pd.NaT
        with self.assertRaises(ValueError):
            build_contexts(df, "BTC", "1h", warm_up=250)


class TestDeepFreezeContratos(unittest.TestCase):
    def test_canonical_json_contexto_fixo_inalterado(self):
        ctx = MarketContext(
            context_id="00000000-0000-0000-0000-000000000001",
            symbol="BTC", timeframe="1h",
            as_of=pd.Timestamp("2024-01-01T00:00:00Z").to_pydatetime(),
            regime="tendencia", adx14=30.5, realized_vol_20=0.0123,
            volume_ratio=1.25, warm_up_rows=250,
            features_version="ctx-v1")
        self.assertEqual(canonical_json(ctx), GOLDEN_FIXED_CTX_JSON)

    def test_dict_aninhado_vira_frozendict_e_lista_vira_tupla(self):
        manifest = SeriesManifest(
            symbol="BTC", timeframe="1h", source="coinbase",
            proventos="n/a",
            period_start=datetime(2024, 1, 1, tzinfo=timezone.utc),
            period_end=datetime(2024, 1, 2, tzinfo=timezone.utc),
            rows=24,
            collected_at=datetime(2024, 1, 2, tzinfo=timezone.utc),
            quality={"gaps": 0, "detalhe": {"a": [1, 2]}})
        self.assertIsInstance(manifest.quality, FrozenDict)
        self.assertIsInstance(manifest.quality["detalhe"], FrozenDict)
        self.assertEqual(manifest.quality["detalhe"]["a"], (1, 2))
        report = AnalysisReport(
            report_id="r1", strategy_name=None, strategy_version=None,
            symbol="BTC", timeframe="1h", segment="desenvolvimento",
            summary="x", findings=["a", "b"], evaluation_ids=["e1"],
            git_commit="c",
            created_at=datetime(2024, 1, 2, tzinfo=timezone.utc))
        self.assertEqual(report.findings, ("a", "b"))
        self.assertEqual(report.evaluation_ids, ("e1",))
        with self.assertRaises(Exception):  # frozen: sem escrita
            report.summary = "y"

    def test_cadeia_verificavel_apos_gravar_caminho_otimizado(self):
        mem = make_memory(self)
        df = make_series(400)
        ids = record_contexts(mem, df, "BTC", "1h", warm_up=250)
        self.assertEqual(len(ids), 150)
        report = mem.verify_integrity()
        self.assertTrue(report.chain_ok)
        self.assertEqual(report.verdict, "ok")


if __name__ == "__main__":
    unittest.main()
