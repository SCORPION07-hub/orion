"""Variante experimental — TrendRSI-Breakout V2 (EXP-2).

Hipótese pré-registrada em
docs/HIPOTESE_VARIANTE_TRENDRSI_BREAKOUT.md (aprovada pelo Atlas
em 06/12/2026). Módulo separado: TrendRSI v1 e MACD v1 intactos.

Regra (só análise) — TrendRSI v1 com UM filtro adicional na
entrada:
- BUY: EMA9 > EMA21 e 30 < RSI14 < 70 e volume_ratio >= 0,5 e
  close > max(high dos 20 períodos anteriores). O máximo é
  calculado sobre as 20 linhas ANTERIORES à linha atual, sem
  incluí-la — causal, sem lookahead.
- SELL: EMA9 < EMA21 e volume válido (volume 0 ou ausente ->
  WAIT, nunca SELL — P-39, Wave 2c: mesmo endurecimento do
  TrendRSI v1; antes, o SELL operava sobre candles sem volume
  porque só olhava a EMA).
- Caso contrário: WAIT. NaN em qualquer indicador -> WAIT.
  Volume 0 ou sem volume válido -> WAIT, nunca BUY nem SELL.
Volume zero/ausente é detectado pela coluna 'volume' quando
presente (0 ou NaN -> WAIT); sem ela, por 'volume_zero' quando
presente; sem nenhuma das duas, por volume_ratio == 0 (só ocorre
com volume 0 quando a SMA20 > 0; NaN no ratio já cai em WAIT).
Parâmetros fixos (pré-registrados, sem otimização): Donchian 20.
"""
import pandas as pd

from .base import Signal, _wait_series, require_indicators

REQUIRED = ["ema9", "ema21", "rsi14", "volume_ratio", "close", "high"]
# Período Donchian pré-registrado (hipótese EXP-2): 20, sem
# otimização. M-07 (Wave 4): o valor é IMUTÁVEL fora da biblioteca
# — a função geradora liga o período na definição (closure), não
# lê o global a cada chamada e não aceita parâmetro: reatribuir
# ``DONCHIAN_PERIOD`` no módulo não muda os sinais, e passar outro
# período levanta TypeError. A constante pública continua existindo
# como documentação do valor pré-registrado.
DONCHIAN_PERIOD = 20


def _make_generate_signals(donchian_period):
    """Fábrica: liga o período Donchian na definição (M-07).

    O período vive na célula da closure — nenhum chamador pode
    alterá-lo por argumento nem por reatribuição do módulo.
    """
    period = int(donchian_period)

    def generate_signals(df):
        """Retorna Series de Signal, uma por linha do DataFrame."""
        require_indicators(df, REQUIRED)
        out = _wait_series(df)
        ema9 = pd.to_numeric(df["ema9"], errors="coerce")
        ema21 = pd.to_numeric(df["ema21"], errors="coerce")
        rsi = pd.to_numeric(df["rsi14"], errors="coerce")
        vr = pd.to_numeric(df["volume_ratio"], errors="coerce")
        close = pd.to_numeric(df["close"], errors="coerce")
        high = pd.to_numeric(df["high"], errors="coerce")
        # Máxima dos N períodos anteriores (exclui a linha atual):
        # shift(1) e depois rolling max — causal, sem lookahead.
        prev_high_max = high.shift(1).rolling(
            window=period, min_periods=period
        ).max()
        breakout = close > prev_high_max
        # P-39 (Wave 2c): sem volume válido não há sinal — nem BUY
        # nem SELL. O backtest já neutralizava essas linhas na
        # execução (quarentena); o endurecimento aqui é na origem.
        # Detecção idêntica à do TrendRSI v1 (trend_rsi.py).
        if "volume" in df.columns:
            vol = pd.to_numeric(df["volume"], errors="coerce")
            no_volume = (vol == 0) | vol.isna()
        elif "volume_zero" in df.columns:
            no_volume = df["volume_zero"].fillna(False).astype(bool)
        else:
            no_volume = vr == 0
        buy = (ema9 > ema21) & (rsi > 30) & (rsi < 70) & (vr >= 0.5) \
            & breakout & ~no_volume
        sell = (ema9 < ema21) & ~no_volume
        out = out.mask(buy, Signal.BUY.value)
        out = out.mask(sell & ~buy, Signal.SELL.value)
        invalid = (ema9.isna() | ema21.isna() | rsi.isna() | vr.isna()
                   | close.isna())
        # prev_high_max NaN (primeiras 20 linhas) não força WAIT: a
        # comparação close > NaN já é False, então não há BUY; o SELL
        # segue idêntico ao v1.
        out = out.mask(invalid, Signal.WAIT.value)
        out = out.mask(no_volume, Signal.WAIT.value)
        return out

    return generate_signals


generate_signals = _make_generate_signals(DONCHIAN_PERIOD)
