"""Estratégia 2 — Cruzamento de MACD (Etapa 4).

Regra (só análise):
- BUY: MACD cruza de baixo para cima do sinal E MACD > 0.
- SELL: MACD cruza de cima para baixo do sinal E MACD < 0.
- Caso contrário: WAIT.
Cruzamento usa a linha anterior — sem lookahead.
"""
import pandas as pd

from .base import Signal, _wait_series, require_indicators

REQUIRED = ["macd", "macd_signal"]


def generate_signals(df):
    """Retorna Series de Signal, uma por linha do DataFrame."""
    require_indicators(df, REQUIRED)
    out = _wait_series(df)
    macd = pd.to_numeric(df["macd"], errors="coerce")
    sig = pd.to_numeric(df["macd_signal"], errors="coerce")
    prev_macd = macd.shift(1)
    prev_sig = sig.shift(1)
    cross_up = (prev_macd <= prev_sig) & (macd > sig) & (macd > 0)
    cross_down = (prev_macd >= prev_sig) & (macd < sig) & (macd < 0)
    out = out.mask(cross_up, Signal.BUY.value)
    out = out.mask(cross_down & ~cross_up, Signal.SELL.value)
    invalid = macd.isna() | sig.isna() | prev_macd.isna() | prev_sig.isna()
    out = out.mask(invalid, Signal.WAIT.value)
    return out
