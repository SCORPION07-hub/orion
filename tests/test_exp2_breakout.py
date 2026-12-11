"""Testes da variante TrendRSI-Breakout V2 (EXP-2).

A variante é o TrendRSI v1 com UM filtro adicional na entrada:
close > max(high dos 20 períodos anteriores). Parâmetros fixos
e pré-registrados (Donchian 20). Nenhum teste aqui ajusta
parâmetros.
"""
import sys
import unittest
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))  # fixture_sintetica

from indicators.compute import compute_all
from strategies.base import Signal, _wait_series
from strategies.trend_rsi import generate_signals as v1_signals
from strategies.trend_rsi_breakout import (
    DONCHIAN_PERIOD,
    generate_signals as v2_signals,
)


def _df(n=60, close=100.0, high=100.0, volume=1000.0):
    """DataFrame com indicadores constantes favoráveis ao BUY v1."""
    idx = pd.RangeIndex(n)
    return pd.DataFrame({
        "timestamp": pd.date_range("2024-01-01", periods=n, freq="h",
                                   tz="UTC"),
        "symbol": "BTC", "source": "coinbase",
        "open": [close] * n, "high": [high] * n, "low": [close] * n,
        "close": [close] * n, "volume": [volume] * n,
        "ema9": [101.0] * n, "ema21": [100.0] * n,
        "rsi14": [50.0] * n, "volume_ratio": [1.0] * n,
    }, index=idx)


class TestBreakoutRule(unittest.TestCase):
    def test_donchian_period_is_20(self):
        self.assertEqual(DONCHIAN_PERIOD, 20)

    def test_no_breakout_blocks_buy(self):
        # Preço constante: close nunca rompe a máxima anterior.
        df = _df()
        out = v2_signals(df)
        self.assertTrue((out == "WAIT").all())
        # O v1 compraria nas mesmas condições.
        self.assertTrue((v1_signals(df) == "BUY").all())

    def test_breakout_allows_buy(self):
        df = _df()
        # Última linha rompe a máxima das 20 anteriores.
        df.loc[59, "close"] = 110.0
        out = v2_signals(df)
        self.assertEqual(out.iloc[59], "BUY")
        self.assertTrue((out.iloc[:59] == "WAIT").all())

    def test_breakout_uses_previous_rows_only(self):
        # A linha atual com high alto não cria breakout nela mesma:
        # o máximo exclui a linha atual.
        df = _df()
        df.loc[59, "high"] = 200.0
        df.loc[59, "close"] = 100.0
        out = v2_signals(df)
        self.assertEqual(out.iloc[59], "WAIT")

    def test_sell_unchanged(self):
        df = _df()
        df["ema9"] = 99.0  # EMA9 < EMA21 -> SELL no v1 e no V2.
        out = v2_signals(df)
        self.assertTrue((out.iloc[20:] == "SELL").all())

    def test_first_20_rows_wait(self):
        df = _df(n=30)
        df.loc[29, "close"] = 200.0
        out = v2_signals(df)
        # Sem 20 períodos anteriores completos, não há breakout.
        self.assertTrue((out.iloc[:20] == "WAIT").all())
        self.assertEqual(out.iloc[29], "BUY")

    def test_nan_is_wait(self):
        df = _df()
        df.loc[59, "close"] = 110.0
        df.loc[59, "rsi14"] = float("nan")
        out = v2_signals(df)
        self.assertEqual(out.iloc[59], "WAIT")


class TestBreakoutVolumeZero(unittest.TestCase):
    """P-39 (Wave 2c, item 2): mesmo endurecimento do TrendRSI v1 —
    candle sem volume não tem descoberta de preço: nem BUY nem
    SELL. Antes desta correção o SELL (só EMA) operava sobre
    volume zero, e o BUY só era barrado quando o volume_ratio
    caía (não quando a coluna 'volume' dizia 0 com ratio válido)."""

    def test_sell_blocked_on_zero_volume(self):
        df = _df()
        df["ema9"] = 99.0  # EMA9 < EMA21 -> SELL.
        df.loc[[5, 6], "volume"] = 0.0
        out = v2_signals(df)
        self.assertEqual(out.iloc[5], "WAIT")
        self.assertEqual(out.iloc[6], "WAIT")
        self.assertEqual(out.iloc[4], "SELL")
        self.assertEqual(out.iloc[7], "SELL")

    def test_buy_blocked_on_zero_volume(self):
        df = _df()
        df.loc[59, "close"] = 110.0  # Rompe a máxima: BUY.
        df.loc[59, "volume"] = 0.0
        out = v2_signals(df)
        self.assertEqual(out.iloc[59], "WAIT")

    def test_sell_blocked_on_zero_volume_without_volume_column(self):
        # Sem coluna 'volume': o fallback é volume_ratio == 0.
        df = _df().drop(columns=["volume"])
        df["ema9"] = 99.0
        df.loc[[5, 6], "volume_ratio"] = 0.0
        out = v2_signals(df)
        self.assertEqual(out.iloc[5], "WAIT")
        self.assertEqual(out.iloc[6], "WAIT")
        self.assertEqual(out.iloc[4], "SELL")

    def test_volume_nan_is_wait(self):
        df = _df()
        df["ema9"] = 99.0
        df.loc[5, "volume"] = float("nan")
        out = v2_signals(df)
        self.assertEqual(out.iloc[5], "WAIT")
        self.assertEqual(out.iloc[4], "SELL")

    def test_normal_sell_still_fires(self):
        """Guarda contra bloqueio excessivo: volume válido e
        downtrend continuam gerando SELL."""
        df = _df()
        df["ema9"] = 99.0
        out = v2_signals(df)
        self.assertTrue((out == "SELL").all())

    def test_backtest_result_unchanged_by_hardening(self):
        """Prova diferencial: sinais antigos (SELL sem checar
        volume) vs novos, pelo backtest — o resultado NÃO muda,
        porque a quarentena do backtest já neutraliza as linhas
        sem volume. Se mudar, o endurecimento alterou vereditos
        históricos e precisa ser reportado antes de commitar."""
        df = _df()
        # BUY com breakout na linha 25 (volume válido) abre a
        # posição; SELL a partir da linha 40 fecha. Volume zero
        # nas linhas 30 (outro breakout: BUY antigo), 45 e 50
        # (SELL antigo) — o novo emite WAIT nas três.
        # I-31: high acompanha close (high >= max(open, close));
        # close[30]=111 rompe a máxima anterior (110, da linha 25),
        # como 110 rompia 100 antes da correção.
        df.loc[25, "close"] = 110.0
        df.loc[25, "high"] = 110.0
        df.loc[30, "close"] = 111.0
        df.loc[30, "high"] = 111.0
        df.loc[40:, "ema9"] = 99.0
        df.loc[[30, 45, 50], "volume"] = 0.0
        novos = v2_signals(df)
        antigos = _sinais_antigos_v2(df)
        # Não-vacuidade: os sinais diferem nas linhas de vol0, nos
        # dois lados; e o backtest tem trade nos dois lados.
        self.assertTrue(((novos == "WAIT")
                         & (antigos == "SELL")).any())
        self.assertTrue(((novos == "WAIT")
                         & (antigos == "BUY")).any())
        from strategies import run_backtest
        df_novo = df.assign(signal=novos)
        df_antigo = df.assign(signal=antigos)
        # D-X20: custos zero declarados + warm_up=0 (o teste
        # compara novo x antigo no mesmo df; os custos não afetam
        # a igualdade).
        res_novo = run_backtest(df_novo, fee_pct=0.0, slippage_bps=0,
                                warm_up=0)
        res_antigo = run_backtest(df_antigo, fee_pct=0.0,
                                  slippage_bps=0, warm_up=0)
        self.assertGreaterEqual(res_novo["n_trades"], 1)
        self.assertGreaterEqual(res_antigo["n_trades"], 1)
        for chave in ("n_trades", "total_return", "final_capital",
                      "total_return_gross", "max_drawdown",
                      "buy_and_hold_return"):
            self.assertEqual(res_novo[chave], res_antigo[chave],
                             f"backtest divergiu em {chave}")
        self.assertEqual(res_novo["trades"], res_antigo["trades"])


def _sinais_antigos_v2(df, donchian_period=DONCHIAN_PERIOD):
    """Réplica da lógica PRÉ-correção do breakout (Wave 2c, item 2):
    SELL sem checar volume; BUY barrado só pelo volume_ratio.
    Referência da prova diferencial — não é código de produção."""
    ema9 = pd.to_numeric(df["ema9"], errors="coerce")
    ema21 = pd.to_numeric(df["ema21"], errors="coerce")
    rsi = pd.to_numeric(df["rsi14"], errors="coerce")
    vr = pd.to_numeric(df["volume_ratio"], errors="coerce")
    close = pd.to_numeric(df["close"], errors="coerce")
    high = pd.to_numeric(df["high"], errors="coerce")
    prev_high_max = high.shift(1).rolling(
        window=int(donchian_period), min_periods=int(donchian_period)
    ).max()
    breakout = close > prev_high_max
    buy = (ema9 > ema21) & (rsi > 30) & (rsi < 70) & (vr >= 0.5) & breakout
    sell = (ema9 < ema21)
    out = _wait_series(df)
    out = out.mask(buy, Signal.BUY.value)
    out = out.mask(sell & ~buy, Signal.SELL.value)
    invalid = (ema9.isna() | ema21.isna() | rsi.isna() | vr.isna()
               | close.isna())
    out = out.mask(invalid, Signal.WAIT.value)
    return out


class TestBreakoutOnRealData(unittest.TestCase):
    """Propriedade estrutural do filtro Donchian, sobre fixture
    sintética (H1/P-38): a suíte não lê mais o holdout. Todo BUY do
    V2 também é BUY do v1 (o filtro só remove), V2 tem menos BUYs e
    o SELL é idêntico. As contagens exatas são as da fixture
    determinística (seed 7) — qualquer divergência é falha."""

    def test_v2_buy_subset_of_v1_buy(self):
        from fixture_sintetica import serie_sintetica_btc_1h
        from strategies import prepare_segment, split_development
        df = serie_sintetica_btc_1h()
        dev_start, dev_end = split_development(
            df, warm_up=250, dev_months=24, holdout_months=12)
        seg = prepare_segment(df, dev_start, dev_end, 250)
        seg = compute_all(seg)
        v1 = v1_signals(seg)
        v2 = v2_signals(seg)
        n_v1_buy = int((v1 == "BUY").sum())
        n_v2_buy = int((v2 == "BUY").sum())
        # Não-vacuidade: a propriedade é testada com BUYs reais.
        self.assertGreater(n_v1_buy, 0)
        self.assertGreater(n_v2_buy, 0)
        self.assertEqual(n_v1_buy, 2865)
        self.assertEqual(n_v2_buy, 321)
        # Todo BUY do V2 também é BUY do v1 (o filtro só remove).
        self.assertTrue(
            ((v2 == "BUY") <= (v1 == "BUY")).all())
        self.assertLess(n_v2_buy, n_v1_buy)
        # O SELL é idêntico ao v1.
        self.assertTrue(((v2 == "SELL") == (v1 == "SELL")).all())


if __name__ == "__main__":
    unittest.main()
