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
- SELL: EMA9 < EMA21 (inalterado).
- Caso contrário: WAIT. NaN em qualquer indicador -> WAIT.
  Volume 0 ou sem volume válido -> WAIT, nunca BUY.
Parâmetros fixos (pré-registrados, sem otimização): Donchian 20.
"""
import pandas as pd

from .base import Signal, _wait_series, require_indicators

REQUIRED = ["ema9", "ema21", "rsi14", "volume_ratio", "close", "high"]
DONCHIAN_PERIOD = 20


def generate_signals(df, donchian_period=DONCHIAN_PERIOD):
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
        window=int(donchian_period), min_periods=int(donchian_period)
    ).max()
    breakout = close > prev_high_max
    buy = (ema9 > ema21) & (rsi > 30) & (rsi < 70) & (vr >= 0.5) & breakout
    sell = (ema9 < ema21)
    out = out.mask(buy, Signal.BUY.value)
    out = out.mask(sell & ~buy, Signal.SELL.value)
    invalid = (ema9.isna() | ema21.isna() | rsi.isna() | vr.isna()
               | close.isna())
    # prev_high_max NaN (primeiras 20 linhas) não força WAIT: a
    # comparação close > NaN já é False, então não há BUY; o SELL
    # segue idêntico ao v1.
    out = out.mask(invalid, Signal.WAIT.value)
    return out
