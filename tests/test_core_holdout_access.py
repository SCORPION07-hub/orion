"""Testes R2 (abertura do holdout com consumo único) — missão de
conclusão da Fase 2.

Antes de R2, NÃO existia ponto de abertura imposto: o holdout são
arquivos em ``storage/history_4y/`` e as funções de divisão podiam
ser chamadas por qualquer um. ``open_holdout()`` é o ato de abertura:
valida a aprovação vinculada à ação exata, verifica os dados,
consome a aprovação (uso único, atômico) e emite uma sessão.

Semântica: ABERTURA = o ato único (consome, emite uma sessão);
SESSÃO = o contexto delimitado de UM candidato; LEITURA = acesso às
linhas do holdout dentro da sessão (``df[dev_end_idx:]``).
"""
import math
import shutil
import sys
import tempfile
import threading
import unittest
from dataclasses import FrozenInstanceError
from datetime import datetime, timezone
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

import pandas as pd  # noqa: E402

from core.governance import (  # noqa: E402
    authorize,
    guard_abertura_holdout,
    open_holdout,
)
from core.memory import Memory  # noqa: E402
from strategies.holdout import split_development  # noqa: E402

NOW = datetime(2026, 12, 6, 12, 0, tzinfo=timezone.utc)
CANDIDATE = "trend_rsi:BTC:1h"


def make_memory(testcase):
    tmp = Path(tempfile.mkdtemp())
    testcase.addCleanup(lambda: shutil.rmtree(tmp, ignore_errors=True))
    mem = Memory(tmp / "mem.sqlite", project_root=tmp,
                 manifest_path=tmp / "manifest.json",
                 mirror_path=tmp / "mirror.json",
                 git_commit_fn=lambda r, m, c: "commit-" + c[:8])
    testcase.addCleanup(mem.close)
    return mem, tmp


def _ohlc(n, start="2022-01-01", freq="D"):
    ts = pd.date_range(start, periods=n, freq=freq, tz="UTC")
    closes = [100 + 10 * math.sin(i / 5.0) + 0.05 * i for i in range(n)]
    return pd.DataFrame({
        "timestamp": ts, "symbol": "BTC",
        "open": [closes[0] * 0.999] + closes[:-1],
        "high": [c * 1.005 for c in closes],
        "low": [c * 0.995 for c in closes],
        "close": closes, "volume": [1000] * n, "source": "coinbase",
    })


def _approve_holdout(mem, candidate=CANDIDATE, decision="aprovado"):
    return authorize(mem, "abertura_holdout", "Kaua", "Atlas",
                     evidence_refs=("avaliacao do candidato",),
                     decided_at=NOW, decision=decision,
                     action_id=f"abertura_holdout:{candidate}")


class TestOpenHoldout(unittest.TestCase):
    def setUp(self):
        self.mem, self.tmp = make_memory(self)
        self.df = _ohlc(1461)  # 4 anos diários: 24 dev + 12 holdout

    def test_open_succeeds_and_consumes(self):
        approval = _approve_holdout(self.mem)
        start, end = split_development(self.df)
        session = open_holdout(self.mem, approval, CANDIDATE, self.df,
                               "Kaua")
        self.assertEqual(session.candidate, CANDIDATE)
        self.assertEqual(session.strategy_name, "trend_rsi")
        self.assertEqual(session.symbol, "BTC")
        self.assertEqual(session.timeframe, "1h")
        self.assertEqual(session.approval_id, approval)
        self.assertEqual(session.dev_start_idx, start)
        self.assertEqual(session.dev_end_idx, end)
        self.assertEqual(session.n_rows, 1461)
        self.assertTrue(session.dev_end_idx < session.n_rows)
        self.assertTrue(self.mem.is_approval_consumed(approval))
        rows = self.mem.fetch_all("approval_consumptions")
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["consumed_by"],
                         f"abertura_holdout:{CANDIDATE}")

    def test_second_open_with_same_approval_refused(self):
        approval = _approve_holdout(self.mem)
        open_holdout(self.mem, approval, CANDIDATE, self.df, "Kaua")
        with self.assertRaises(ValueError) as ctx:
            open_holdout(self.mem, approval, CANDIDATE, self.df, "Kaua")
        self.assertIn("já foi consumido", str(ctx.exception))
        self.assertEqual(self.mem.count("approval_consumptions"), 1)

    def test_approval_bound_to_another_candidate_refused(self):
        approval = _approve_holdout(self.mem, "macd:BTC:1h")
        with self.assertRaises(ValueError) as ctx:
            open_holdout(self.mem, approval, CANDIDATE, self.df, "Kaua")
        self.assertIn("não está vinculado", str(ctx.exception))
        self.assertFalse(self.mem.is_approval_consumed(approval))

    def test_generic_approval_without_binding_refused(self):
        approval = authorize(self.mem, "abertura_holdout", "Kaua",
                             "Atlas", evidence_refs=("doc",),
                             decided_at=NOW)
        with self.assertRaises(ValueError):
            open_holdout(self.mem, approval, CANDIDATE, self.df, "Kaua")
        self.assertFalse(self.mem.is_approval_consumed(approval))

    def test_wrong_scope_refused(self):
        approval = authorize(self.mem, "nova_versao", "Kaua", "Atlas",
                             evidence_refs=("doc",), decided_at=NOW,
                             action_id=f"abertura_holdout:{CANDIDATE}")
        with self.assertRaises(ValueError) as ctx:
            open_holdout(self.mem, approval, CANDIDATE, self.df, "Kaua")
        self.assertIn("abertura_holdout", str(ctx.exception))

    def test_rejected_approval_refused(self):
        approval = _approve_holdout(self.mem, decision="rejeitado")
        with self.assertRaises(ValueError):
            open_holdout(self.mem, approval, CANDIDATE, self.df, "Kaua")

    def test_unknown_approval_refused(self):
        with self.assertRaises(ValueError):
            open_holdout(self.mem, "inexistente", CANDIDATE, self.df,
                         "Kaua")

    def test_invalid_candidate_refused_without_consuming(self):
        approval = _approve_holdout(self.mem)
        for bad in ("BTC", "a:b:c:d", "", "trend_rsi::1h",
                    "trend_rsi:BTC:"):
            with self.subTest(candidate=bad):
                with self.assertRaises(ValueError):
                    open_holdout(self.mem, approval, bad, self.df,
                                 "Kaua")
        self.assertFalse(self.mem.is_approval_consumed(approval))

    def test_short_series_fails_without_consuming(self):
        """Sem holdout legível, a abertura falha e NADA é consumido."""
        approval = _approve_holdout(self.mem)
        short = _ohlc(100, start="2025-01-01", freq="D")
        with self.assertRaises(ValueError):
            open_holdout(self.mem, approval, CANDIDATE, short, "Kaua")
        self.assertFalse(self.mem.is_approval_consumed(approval))
        self.assertEqual(self.mem.count("approval_consumptions"), 0)

    def test_simultaneous_reuse_exactly_one_wins(self):
        """Duas threads abrem ao mesmo tempo: exatamente uma vence.

        Cada thread abre a SUA própria Memory sobre o mesmo arquivo
        (a conexão sqlite3 pertence à thread que a criou); a
        serialização é pelo BEGIN IMMEDIATE + timeout de busy do
        SQLite, e o re-cheque de consumo dentro da transação fecha
        a janela de corrida.
        """
        approval = _approve_holdout(self.mem)
        barrier = threading.Barrier(2)
        results = []

        def attempt():
            mem = Memory(self.tmp / "mem.sqlite", project_root=self.tmp,
                         manifest_path=self.tmp / "manifest.json",
                         mirror_path=self.tmp / "mirror.json",
                         git_commit_fn=lambda r, m, c: "commit-" + c[:8])
            try:
                barrier.wait(timeout=10)
                try:
                    session = open_holdout(mem, approval, CANDIDATE,
                                           self.df, "Kaua")
                    results.append(("ok", session.session_id))
                except ValueError as exc:
                    results.append(("erro", str(exc)))
            finally:
                mem.close()

        threads = [threading.Thread(target=attempt) for _ in range(2)]
        for t in threads:
            t.start()
        for t in threads:
            t.join(timeout=20)
        kinds = sorted(k for k, _ in results)
        self.assertEqual(kinds, ["erro", "ok"])
        self.assertEqual(self.mem.count("approval_consumptions"), 1)

    def test_session_is_frozen(self):
        approval = _approve_holdout(self.mem)
        session = open_holdout(self.mem, approval, CANDIDATE, self.df,
                               "Kaua")
        with self.assertRaises(FrozenInstanceError):
            session.candidate = "outro"


class TestGuardAbreHoldout(unittest.TestCase):
    def setUp(self):
        self.mem, self.tmp = make_memory(self)
        self.df = _ohlc(1461)

    def test_guard_with_candidate_requires_binding(self):
        generic = authorize(self.mem, "abertura_holdout", "Kaua",
                            "Atlas", evidence_refs=("doc",),
                            decided_at=NOW)
        with self.assertRaises(PermissionError):
            guard_abertura_holdout(self.mem, "Kaua", CANDIDATE)
        bound = _approve_holdout(self.mem)
        self.assertTrue(
            guard_abertura_holdout(self.mem, "Kaua", CANDIDATE))
        # O guard NÃO consome: a abertura depois dele funciona.
        session = open_holdout(self.mem, bound, CANDIDATE, self.df,
                               "Kaua")
        self.assertIsNotNone(session.session_id)

    def test_guard_without_candidate_is_scope_only(self):
        """Pré-checagem fraca, preservada: sem candidato, só o escopo
        é verificado. A imposição real é open_holdout()."""
        authorize(self.mem, "abertura_holdout", "Kaua", "Atlas",
                  evidence_refs=("doc",), decided_at=NOW)
        self.assertTrue(guard_abertura_holdout(self.mem, "Kaua"))


if __name__ == "__main__":
    unittest.main()
