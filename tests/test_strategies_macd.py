"""Testes da estratégia MACD (Etapa 4)."""
import sys
import unittest
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from strategies.base import Signal, _wait_series
from strategies.macd import generate_signals


def _df_com_volume(n=4, macd=None, macd_signal=None, volume=100.0):
    return pd.DataFrame({
        "timestamp": pd.date_range("2024-01-01", periods=n, freq="h",
                                   tz="UTC"),
        "symbol": "BTC", "source": "coinbase",
        "close": [100.0] * n,
        "volume": [volume] * n if not isinstance(volume, list)
                  else volume,
        "macd": macd if macd is not None else [0.0] * n,
        "macd_signal": macd_signal if macd_signal is not None
                       else [0.0] * n,
    })


class TestMACD(unittest.TestCase):
    def test_cross_up_buy(self):
        df = pd.DataFrame({
            "close": [100.0] * 4,
            "macd": [-1.0, -0.5, 0.5, 1.0],
            "macd_signal": [0.0, 0.0, 0.0, 0.0],
        })
        out = generate_signals(df)
        # Linha 2: cruza para cima e macd>0 -> BUY. Linha 0/1: WAIT.
        self.assertEqual(out.iloc[2], Signal.BUY)

    def test_cross_down_sell(self):
        df = pd.DataFrame({
            "close": [100.0] * 4,
            "macd": [1.0, 0.5, -0.5, -1.0],
            "macd_signal": [0.0, 0.0, 0.0, 0.0],
        })
        out = generate_signals(df)
        self.assertEqual(out.iloc[2], Signal.SELL)

    def test_no_cross_wait(self):
        df = pd.DataFrame({
            "close": [100.0] * 4,
            "macd": [1.0, 1.0, 1.0, 1.0],
            "macd_signal": [0.0, 0.0, 0.0, 0.0],
        })
        out = generate_signals(df)
        self.assertTrue((out == Signal.WAIT).all())

    def test_missing_column_raises(self):
        df = pd.DataFrame({"close": [100.0], "macd": [1.0]})
        with self.assertRaises(ValueError):
            generate_signals(df)


class TestMACDVolumeZero(unittest.TestCase):
    """P-39 (Wave 2c, item 2): mesmo endurecimento do TrendRSI v1 —
    candle sem volume não tem descoberta de preço: nem BUY nem
    SELL. Antes desta correção o MACD cruzava sobre volume zero
    sem checar nada (nem 'volume', nem 'volume_zero', nem ratio)."""

    def test_cross_down_sell_blocked_on_zero_volume(self):
        df = _df_com_volume(
            macd=[1.0, 0.5, -0.5, -1.0],
            macd_signal=[0.0, 0.0, 0.0, 0.0],
            volume=[100.0, 100.0, 0.0, 100.0])
        out = generate_signals(df)
        self.assertEqual(out.iloc[2], Signal.WAIT)

    def test_cross_up_buy_blocked_on_zero_volume(self):
        df = _df_com_volume(
            macd=[-1.0, -0.5, 0.5, 1.0],
            macd_signal=[0.0, 0.0, 0.0, 0.0],
            volume=[100.0, 100.0, 0.0, 100.0])
        out = generate_signals(df)
        self.assertEqual(out.iloc[2], Signal.WAIT)

    def test_sell_blocked_via_volume_zero_column(self):
        # Sem coluna 'volume': o fallback é 'volume_zero'.
        df = _df_com_volume(
            macd=[1.0, 0.5, -0.5, -1.0],
            macd_signal=[0.0, 0.0, 0.0, 0.0]).drop(columns=["volume"])
        df["volume_zero"] = [False, False, True, False]
        out = generate_signals(df)
        self.assertEqual(out.iloc[2], Signal.WAIT)

    def test_volume_nan_is_wait(self):
        df = _df_com_volume(
            macd=[1.0, 0.5, -0.5, -1.0],
            macd_signal=[0.0, 0.0, 0.0, 0.0],
            volume=[100.0, 100.0, float("nan"), 100.0])
        out = generate_signals(df)
        self.assertEqual(out.iloc[2], Signal.WAIT)

    def test_normal_signals_still_fire(self):
        """Guarda contra bloqueio excessivo: volume válido mantém
        BUY e SELL."""
        df = _df_com_volume(
            n=7,
            macd=[-1.0, -0.5, 0.5, 1.0, 0.5, -0.5, -1.0],
            macd_signal=[0.0] * 7)
        out = generate_signals(df)
        self.assertEqual(out.iloc[2], Signal.BUY)
        self.assertEqual(out.iloc[5], Signal.SELL)

    def test_backtest_result_unchanged_by_hardening(self):
        """Prova diferencial: sinais antigos (sem checar volume) vs
        novos, pelo backtest — o resultado NÃO muda, porque a
        quarentena do backtest já neutraliza as linhas sem volume.
        Se mudar, o endurecimento alterou vereditos históricos e
        precisa ser reportado antes de commitar."""
        df = _df_com_volume(
            n=10,
            macd=[-1.0, -0.5, 0.5, 1.0, 0.5, -0.5, -1.0, -0.5, 0.5,
                  1.0],
            macd_signal=[0.0] * 10,
            volume=[100.0, 100.0, 100.0, 100.0, 100.0, 0.0, 100.0,
                    100.0, 0.0, 100.0])
        df["close"] = [100.0 + i for i in range(10)]
        novos = generate_signals(df)
        antigos = _sinais_antigos_macd(df)
        # Não-vacuidade: os sinais diferem nas linhas de vol0, nos
        # dois lados; e o backtest tem trade nos dois lados.
        self.assertTrue(((novos == "WAIT")
                         & (antigos == "SELL")).any())
        self.assertTrue(((novos == "WAIT")
                         & (antigos == "BUY")).any())
        from strategies import run_backtest
        # D-X20: custos zero declarados + warm_up=0 (o teste
        # compara novo x antigo no mesmo df).
        res_novo = run_backtest(df.assign(signal=novos), fee_pct=0.0,
                                slippage_bps=0, warm_up=0)
        res_antigo = run_backtest(df.assign(signal=antigos),
                                  fee_pct=0.0, slippage_bps=0, warm_up=0)
        self.assertGreaterEqual(res_novo["n_trades"], 1)
        self.assertGreaterEqual(res_antigo["n_trades"], 1)
        for chave in ("n_trades", "total_return", "final_capital",
                      "total_return_gross", "max_drawdown",
                      "buy_and_hold_return"):
            self.assertEqual(res_novo[chave], res_antigo[chave],
                             f"backtest divergiu em {chave}")
        self.assertEqual(res_novo["trades"], res_antigo["trades"])


def _sinais_antigos_macd(df):
    """Réplica da lógica PRÉ-correção do MACD (Wave 2c, item 2):
    cruzamentos sem checar volume. Referência da prova
    diferencial — não é código de produção."""
    macd = pd.to_numeric(df["macd"], errors="coerce")
    sig = pd.to_numeric(df["macd_signal"], errors="coerce")
    prev_macd = macd.shift(1)
    prev_sig = sig.shift(1)
    cross_up = (prev_macd <= prev_sig) & (macd > sig) & (macd > 0)
    cross_down = (prev_macd >= prev_sig) & (macd < sig) & (macd < 0)
    out = _wait_series(df)
    out = out.mask(cross_up, Signal.BUY.value)
    out = out.mask(cross_down & ~cross_up, Signal.SELL.value)
    invalid = macd.isna() | sig.isna() | prev_macd.isna() | prev_sig.isna()
    out = out.mask(invalid, Signal.WAIT.value)
    return out


if __name__ == "__main__":
    unittest.main()
