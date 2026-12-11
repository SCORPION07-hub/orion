"""Testes da guarda H1 (P-38, opção A) — caminho guardado do holdout.

``load_history(period="4y")`` exige uma ``HoldoutSession`` emitida
por ``core.governance.open_holdout``; sem ela, a leitura do
diretório real do holdout é recusada antes de tocar nos arquivos.
Nenhum teste aqui lê ``storage/history_4y/`` — a recusa é testada
pela guarda, e o caminho com sessão é testado em diretório mockado
com dados sintéticos.
"""
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from core.governance import HoldoutSession  # noqa: E402
from data import history  # noqa: E402
from strategies.holdout import (  # noqa: E402
    dev_segment_from_session,
    prepare_segment,
)

NOW = datetime(2026, 12, 6, 12, 0, tzinfo=timezone.utc)


def _sessao(symbol="BTC", timeframe="1h", dev_start=250, dev_end=1000):
    """Sessão fabricada (só dados — sem aprovação; os testes aqui
    não abrem o holdout de verdade, só exercitam a guarda)."""
    return HoldoutSession(
        session_id="sessao-teste-h1",
        approval_id="aprovacao-teste-h1",
        candidate=f"trend_rsi:{symbol}:{timeframe}",
        strategy_name="trend_rsi",
        symbol=symbol, timeframe=timeframe,
        dev_start_idx=dev_start, dev_end_idx=dev_end,
        n_rows=2000, opened_at=NOW, requested_by="teste")


def _ohlc(n=10):
    ts = pd.date_range("2025-01-01", periods=n, freq="h", tz="UTC")
    return pd.DataFrame({
        "timestamp": ts, "symbol": "BTC", "source": "coinbase",
        "open": [100.0] * n, "high": [101.0] * n, "low": [99.0] * n,
        "close": [100.0] * n, "volume": [1000.0] * n,
    })


class TestGuardaH1(unittest.TestCase):
    def test_load_4y_sem_sessao_recusado(self):
        """Gate da fase D: sem sessão, a leitura do holdout é
        recusada (ValueError) antes de qualquer acesso a arquivo."""
        with self.assertRaises(ValueError):
            history.load_history("coinbase", "BTC", "1h", period="4y")

    def test_load_4y_sessao_de_outra_serie_recusado(self):
        """Sessão de outra série não abre esta série — mesmo em
        diretório mockado (a sessão é sempre validada)."""
        with tempfile.TemporaryDirectory() as tmp:
            with patch.object(history, "HISTORY_4Y_DIR", Path(tmp)):
                history.save_history(
                    _ohlc(), "coinbase", "BTC", "1h",
                    {"period_start": "2025-01-01",
                     "period_end": "2025-01-02", "gaps": 0},
                    "n/a", period="4y")
                with self.assertRaises(ValueError):
                    history.load_history(
                        "coinbase", "BTC", "1h", period="4y",
                        session=_sessao(symbol="ETH", timeframe="1d"))

    def test_load_4y_com_sessao_valida_em_dir_mockado(self):
        """Com sessão válida para a série, o loader funciona (em
        diretório mockado com dados sintéticos — nunca o holdout)."""
        with tempfile.TemporaryDirectory() as tmp:
            with patch.object(history, "HISTORY_4Y_DIR", Path(tmp)):
                history.save_history(
                    _ohlc(), "coinbase", "BTC", "1h",
                    {"period_start": "2025-01-01",
                     "period_end": "2025-01-02", "gaps": 0},
                    "n/a", period="4y")
                df, manifest = history.load_history(
                    "coinbase", "BTC", "1h", period="4y",
                    session=_sessao())
                self.assertEqual(len(df), 10)
                self.assertEqual(manifest["symbol"], "BTC")

    def test_load_2y_sem_sessao_permitido(self):
        """O período 2y não muda: continua sem exigir sessão."""
        with tempfile.TemporaryDirectory() as tmp:
            with patch.object(history, "HISTORY_DIR", Path(tmp)):
                history.save_history(
                    _ohlc(), "coinbase", "BTC", "1h",
                    {"period_start": "2025-01-01",
                     "period_end": "2025-01-02", "gaps": 0},
                    "n/a", period="2y")
                df, _ = history.load_history("coinbase", "BTC", "1h",
                                             period="2y")
                self.assertEqual(len(df), 10)

    def test_segmento_vem_da_sessao(self):
        """O segmento de desenvolvimento vem dos índices da sessão,
        não de uma divisão feita pelo chamador."""
        df = _ohlc(1200)
        session = _sessao(dev_start=300, dev_end=900)
        seg = dev_segment_from_session(df, session, warm_up=250)
        esperado = prepare_segment(df, 300, 900, 250)
        pd.testing.assert_frame_equal(seg, esperado)
        with self.assertRaises(ValueError):
            dev_segment_from_session(df, object(), warm_up=250)


if __name__ == "__main__":
    unittest.main()
