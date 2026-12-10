"""Testes R4 (np.datetime64) — missão de conclusão da Fase 2.

O caminho genérico (``.item()``) é perigoso para datas: ``[ns]``
devolve um inteiro (nanossegundos desde a época), ``[D]``/``[Y]``/
``[M]``/``[W]`` devolvem ``date`` (o JSON falha) e NaT devolve
``None`` (ausência silenciosa). A conversão é explícita por unidade
(``datetime64_to_iso``): nada é convertido silenciosamente para um
valor incorreto.

Unidades aceitas: D (meia-noite UTC), h/m/s/ms/us (o instante, em
UTC), ns só se exato em microssegundos. Rejeitadas: NaT, Y/M/W
(sem dia exato), ps/fs/as (sub-nanosegundo), ns com precisão
sub-microssegundo.
"""
import shutil
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

import numpy as np  # noqa: E402

from core.contracts import (  # noqa: E402
    MarketContext,
    StrategyVersion,
    canonical_json,
)
from core.memory import Memory  # noqa: E402

NOW = datetime(2026, 12, 6, 12, 0, tzinfo=timezone.utc)


def make_memory(testcase):
    tmp = Path(tempfile.mkdtemp())
    testcase.addCleanup(lambda: shutil.rmtree(tmp, ignore_errors=True))
    mem = Memory(tmp / "mem.sqlite", project_root=tmp,
                 manifest_path=tmp / "manifest.json",
                 mirror_path=tmp / "mirror.json",
                 git_commit_fn=lambda r, m, c: "commit-" + c[:8])
    testcase.addCleanup(mem.close)
    return mem, tmp


def _context(as_of):
    return MarketContext(
        context_id="ctx-1", symbol="BTC", timeframe="1h",
        as_of=as_of, regime="tendencia", adx14=30.0,
        realized_vol_20=0.01, volume_ratio=1.2, warm_up_rows=250,
        features_version="ctx-v1")


def _stored_as_of(mem):
    return mem._conn.execute(
        "SELECT as_of FROM contexts").fetchone()[0]


class TestDatetime64Units(unittest.TestCase):
    def setUp(self):
        self.mem, self.tmp = make_memory(self)

    def test_unit_D_is_midnight_utc(self):
        self.mem.append_context(
            _context(np.datetime64("2026-12-07", "D")))
        # O valor armazenado é a string ISO canônica — a mesma usada
        # no cálculo do hash; a leitura devolve exatamente ela.
        self.assertEqual(_stored_as_of(self.mem), "2026-12-07T00:00:00Z")
        self.assertEqual(
            self.mem.verify_integrity(persist=False).verdict, "ok")

    def test_unit_s(self):
        self.mem.append_context(
            _context(np.datetime64("2026-12-07T12:34:56", "s")))
        self.assertEqual(_stored_as_of(self.mem),
                         "2026-12-07T12:34:56Z")

    def test_unit_ns_exact_to_microseconds(self):
        # 2026-12-07T12:00:00Z em nanossegundos, exato em micros.
        value = np.datetime64(1796644800000000000, "ns")
        self.mem.append_context(_context(value))
        self.assertEqual(_stored_as_of(self.mem),
                         "2026-12-07T12:00:00Z")

    def test_unit_ns_with_microseconds(self):
        value = np.datetime64("2026-12-07T12:00:00.123456", "ns")
        self.mem.append_context(_context(value))
        self.assertEqual(_stored_as_of(self.mem),
                         "2026-12-07T12:00:00.123456Z")

    def test_canonical_form_is_deterministic(self):
        out1 = canonical_json(
            {"when": np.datetime64("2026-12-07T12:00:00", "s")})
        out2 = canonical_json(
            {"when": np.datetime64("2026-12-07T12:00:00", "s")})
        self.assertEqual(out1, '{"when":"2026-12-07T12:00:00Z"}')
        self.assertEqual(out1, out2)

    def test_nested_in_frozen_structures(self):
        """datetime64 aninhado em parameters (FrozenDict) de uma
        versão de estratégia: a forma canônica é a mesma usada no
        hash, e a leitura devolve a mesma string."""
        version = StrategyVersion(
            strategy_name="trend_rsi", version="v1.0.0",
            rule_text="EMA9 > EMA21 e 30 < RSI14 < 70",
            parameters={"since": np.datetime64("2026-12-07", "D"),
                        "threshold": np.int64(5)},
            required_indicators=("ema_9", "ema_21", "rsi_14"),
            signal_fn="strategies.trend_rsi.generate_signals",
            warm_up_lookback=250, git_commit="abc", created_at=NOW)
        self.mem.append_strategy_version(version)
        stored = self.mem.get_row("strategy_versions", "strategy_name",
                                  "trend_rsi")
        import json
        params = json.loads(stored["parameters_json"])
        self.assertEqual(params["since"], "2026-12-07T00:00:00Z")
        self.assertEqual(params["threshold"], 5)
        self.assertEqual(
            self.mem.verify_integrity(persist=False).verdict, "ok")


class TestDatetime64Rejected(unittest.TestCase):
    def setUp(self):
        self.mem, self.tmp = make_memory(self)

    def test_nat_rejected(self):
        with self.assertRaises(ValueError) as ctx:
            self.mem.append_context(_context(np.datetime64("NaT")))
        self.assertIn("NaT", str(ctx.exception))
        self.assertEqual(self.mem.count("contexts"), 0)

    def test_ns_sub_microsecond_rejected(self):
        # 1 nanossegundo a mais que a meia-noite: precisão perdida.
        value = np.datetime64(1796644800000000001, "ns")
        with self.assertRaises(ValueError) as ctx:
            self.mem.append_context(_context(value))
        self.assertIn("sub-microssegundo", str(ctx.exception))
        self.assertEqual(self.mem.count("contexts"), 0)

    def test_units_without_exact_day_rejected(self):
        for unit, value in (
                ("Y", np.datetime64("2026", "Y")),
                ("M", np.datetime64("2026-12", "M")),
                ("W", np.datetime64("2026-12-07", "W"))):
            with self.subTest(unit=unit):
                with self.assertRaises(ValueError):
                    self.mem.append_context(_context(value))
        self.assertEqual(self.mem.count("contexts"), 0)

    def test_sub_nanosecond_units_rejected(self):
        for unit in ("ps", "fs", "as"):
            value = np.datetime64("2026-12-07T12:00:00", unit)
            with self.subTest(unit=unit):
                with self.assertRaises(ValueError):
                    canonical_json({"when": value})

    def test_ns_not_silently_stored_as_int(self):
        """O bug que a conversão genérica causava: [ns] virava um
        inteiro gigante, não uma data."""
        value = np.datetime64("2026-12-07T12:00:00.000000001", "ns")
        with self.assertRaises(ValueError):
            canonical_json({"when": value})
        # E o valor exato NÃO vira inteiro:
        out = canonical_json(
            {"when": np.datetime64("2026-12-07T12:00:00", "ns")})
        self.assertEqual(out, '{"when":"2026-12-07T12:00:00Z"}')


if __name__ == "__main__":
    unittest.main()
