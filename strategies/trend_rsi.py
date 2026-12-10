"""Estratégia 1 — Tendência + RSI (Etapa 4).

Regra (só análise):
- BUY: EMA9 > EMA21 e 30 < RSI14 < 70 e volume_ratio >= 0,5
  (volume 0 ou sem volume válido -> WAIT, nunca BUY).
- SELL: EMA9 < EMA21 (reversão de tendência).
- Caso contrário: WAIT.
NaN em qualquer indicador -> WAIT.
"""
import pandas as pd

from .base import Signal, _wait_series, require_indicators

REQUIRED = ["ema9", "ema21", "rsi14", "volume_ratio"]


def generate_signals(df):
    """Retorna Series de Signal, uma por linha do DataFrame."""
    require_indicators(df, REQUIRED)
    out = _wait_series(df)
    ema9 = pd.to_numeric(df["ema9"], errors="coerce")
    ema21 = pd.to_numeric(df["ema21"], errors="coerce")
    rsi = pd.to_numeric(df["rsi14"], errors="coerce")
    vr = pd.to_numeric(df["volume_ratio"], errors="coerce")
    buy = (ema9 > ema21) & (rsi > 30) & (rsi < 70) & (vr >= 0.5)
    sell = (ema9 < ema21)
    out = out.mask(buy, Signal.BUY.value)
    out = out.mask(sell & ~buy, Signal.SELL.value)
    # NaN em qualquer indicador -> WAIT (mask já deixa WAIT, mas garante).
    invalid = ema9.isna() | ema21.isna() | rsi.isna() | vr.isna()
    out = out.mask(invalid, Signal.WAIT.value)
    return out
