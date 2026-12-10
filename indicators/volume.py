"""Indicadores de volume (Etapa 3).

- volume_sma20: média simples do volume em 20 períodos.
- volume_ratio: volume / volume_sma20 (1,0 = volume normal).
- obv: On-Balance Volume acumulado.
- vwap: preço médio ponderado por volume (acumulado na janela do DataFrame).
Volume zero não altera o OBV e é sinalizado por volume_zero (ver validation).
Só cálculo. Sem sinais.
"""
import pandas as pd


def volume_sma(volume, period=20):
    return pd.to_numeric(volume, errors="coerce").rolling(window=int(period)).mean()


def volume_ratio(volume, period=20):
    vol = pd.to_numeric(volume, errors="coerce")
    sma = volume_sma(vol, period)
    return vol / sma


def obv(close, volume):
    """On-Balance Volume. Volume zero mantém o OBV (sem variação)."""
    close = pd.to_numeric(close, errors="coerce")
    vol = pd.to_numeric(volume, errors="coerce").fillna(0)
    direction = close.diff().apply(lambda x: 1 if x > 0 else (-1 if x < 0 else 0))
    # Na primeira linha, direction é NaN -> 0.
    direction = direction.fillna(0)
    return (direction * vol).cumsum()


def vwap(df):
    """VWAP acumulado: sum(typical_price * volume) / sum(volume)."""
    typical = (pd.to_numeric(df["high"], errors="coerce")
               + pd.to_numeric(df["low"], errors="coerce")
               + pd.to_numeric(df["close"], errors="coerce")) / 3
    vol = pd.to_numeric(df["volume"], errors="coerce").fillna(0)
    cum_pv = (typical * vol).cumsum()
    cum_v = vol.cumsum()
    return cum_pv / cum_v.replace(0, pd.NA)
