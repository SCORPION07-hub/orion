"""Momentum: RSI 14 (Etapa 3).

Método de Wilder (suavização alpha=1/14).
- Série só de altas -> RSI 100; só de quedas -> 0; plana -> 50.
Só cálculo. Sem sinais.
"""
import numpy as np
import pandas as pd


def rsi(close, period=14):
    """RSI de Wilder. Retorna Series 0–100 (NaN nas primeiras period linhas)."""
    close = pd.to_numeric(close, errors="coerce")
    delta = close.diff()
    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)
    # Wilder: primeira média é SMA, depois suavização exponencial.
    # ewm(alpha=1/period, adjust=False) reproduz a suavização de Wilder.
    avg_gain = gain.ewm(alpha=1 / period, min_periods=period, adjust=False).mean()
    avg_loss = loss.ewm(alpha=1 / period, min_periods=period, adjust=False).mean()
    rs = avg_gain / avg_loss
    out = 100 - (100 / (1 + rs))
    # Casos-limite: sem perda -> 100; sem ganho e sem perda -> 50.
    out = out.where(~((avg_loss == 0) & (avg_gain > 0)), 100.0)
    out = out.where(~((avg_loss == 0) & (avg_gain == 0)), 50.0)
    return out


def rsi14(close):
    return rsi(close, 14)
