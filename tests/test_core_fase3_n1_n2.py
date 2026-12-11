"""Testes N1 (-0.0) e N2 (np.timedelta64) — Fase 3, Etapa 1.

N1 (diagnóstico §2): o SQLite grava ``-0.0`` como ``0.0`` em REAL,
mas o JSON canônico distinguia os dois — o append de um
``PerformanceSnapshot`` com ``total_return=-0.0`` armazenava ``0.0``
e a verificação recalculava o hash com ``0.0`` != hash de ``-0.0``,
quebrando a cadeia (``record_hash`` divergente). A correção normaliza
``-0.0`` -> ``0.0`` na canonização (``core/memory.py::_normalize`` e
``core/contracts.py::_canonical_value``).

N2 (diagnóstico §2): ``np.timedelta64`` caía no ``.item()`` genérico
de ``_canonical_value`` sem ramo próprio e o ``json.dumps`` levantava
``TypeError: Object of type timedelta is not JSON serializable``.
A correção converte para duração ISO 8601 (ex.: ``P0DT0H1M30S``),
exata até microssegundos, rejeitando NaT, unidades sem duração exata
(Y/M) e precisão sub-microssegundo — o mesmo critério explícito do
``datetime64_to_iso`` (R4).

Bancos temporários (tempfile). NUNCA toca em
storage/memory/orion_memory.sqlite nem no holdout.
"""
import math
import shutil
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

import numpy as np  # noqa: E402

from core.contracts import PerformanceSnapshot, canonical_json  # noqa: E402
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


def _snapshot(**overrides):
    values = {
        "snapshot_id": "snap-1", "strategy_name": "trend_rsi",
        "strategy_version": "v1.0.0", "symbol": "BTC", "timeframe": "1h",
        "segment": "desenvolvimento", "n_trades": 40,
        "total_return": 0.10, "profit_factor": 1.5, "expectancy": 0.02,
        "max_drawdown": 0.10, "calmar": 1.0, "as_of": NOW,
        "created_at": NOW,
    }
    values.update(overrides)
    return PerformanceSnapshot(**values)


class TestMinusZeroPreservesChain(unittest.TestCase):
    def setUp(self):
        self.mem, self.tmp = make_memory(self)

    def test_append_minus_zero_preserves_chain(self):
        """N1: append com total_return=-0.0 preserva a cadeia.

        Sem a correção, o hash é calculado sobre -0.0, o SQLite
        armazena 0.0 e verify_integrity falha com record_hash
        divergente (a memória travaria em somente-leitura).
        """
        self.mem.append_performance_snapshot(
            _snapshot(total_return=-0.0))
        stored = self.mem.get_row("performance", "snapshot_id", "snap-1")
        # O SQLite grava -0.0 como 0.0: o valor armazenado é +0.0...
        self.assertEqual(stored["total_return"], 0.0)
        self.assertEqual(math.copysign(1.0, stored["total_return"]), 1.0)
        # ...e a cadeia continua íntegra (o hash foi calculado sobre
        # o valor normalizado, igual ao lido de volta).
        report = self.mem.verify_integrity(persist=False)
        self.assertEqual(report.verdict, "ok")
        self.assertTrue(report.chain_ok)
        self.assertEqual(report.mismatches, ())

    def test_canonical_json_minus_zero(self):
        """N1 (nível canônico): -0.0 e 0.0 têm o mesmo JSON."""
        self.assertEqual(canonical_json({"x": -0.0}), '{"x":0.0}')
        self.assertEqual(canonical_json({"x": -0.0}),
                         canonical_json({"x": 0.0}))
        self.assertEqual(canonical_json({"x": np.float64(-0.0)}),
                         '{"x":0.0}')


class TestCanonicalValueTimedelta64(unittest.TestCase):
    def test_canonical_value_timedelta64(self):
        """N2: np.timedelta64 serializa como duração ISO 8601,
        de forma determinística."""
        out = canonical_json({"dur": np.timedelta64(90, "s")})
        self.assertEqual(out, '{"dur":"P0DT0H1M30S"}')
        out2 = canonical_json({"dur": np.timedelta64(90, "s")})
        self.assertEqual(out, out2)

    def test_timedelta64_days_hours_negative(self):
        self.assertEqual(
            canonical_json(
                {"dur": np.timedelta64(1, "D") + np.timedelta64(2, "h")}),
            '{"dur":"P1DT2H0M0S"}')
        self.assertEqual(
            canonical_json({"dur": np.timedelta64(-90, "s")}),
            '{"dur":"-P0DT0H1M30S"}')

    def test_plain_timedelta(self):
        self.assertEqual(
            canonical_json({"dur": timedelta(days=1, hours=2)}),
            '{"dur":"P1DT2H0M0S"}')
        self.assertEqual(
            canonical_json({"dur": timedelta(microseconds=1500)}),
            '{"dur":"P0DT0H0M0.0015S"}')

    def test_timedelta64_nested_in_dict(self):
        out = canonical_json(
            {"params": {"window": np.timedelta64(15, "m")}})
        self.assertEqual(out, '{"params":{"window":"P0DT0H15M0S"}}')

    def test_timedelta64_nat_rejected(self):
        with self.assertRaises(ValueError):
            canonical_json({"dur": np.timedelta64("NaT")})

    def test_timedelta64_sub_microsecond_rejected(self):
        # 1 nanossegundo: precisão perdida na conversão para
        # microssegundos (mesmo critério do datetime64 [ns]).
        with self.assertRaises(ValueError):
            canonical_json({"dur": np.timedelta64(1, "ns")})
        with self.assertRaises(ValueError):
            canonical_json({"dur": np.timedelta64(1500, "ns")})
        # ns exato em microssegundos é aceito:
        self.assertEqual(
            canonical_json({"dur": np.timedelta64(2000, "ns")}),
            '{"dur":"P0DT0H0M0.000002S"}')


if __name__ == "__main__":
    unittest.main()
