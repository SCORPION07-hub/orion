"""Estratégia 2 — Cruzamento de MACD (Etapa 4).

Regra (só análise):
- BUY: MACD cruza de baixo para cima do sinal E MACD > 0 E
  volume válido.
- SELL: MACD cruza de cima para baixo do sinal E MACD < 0 E
  volume válido.
- Caso contrário: WAIT.
Cruzamento usa a linha anterior — sem lookahead.
Volume 0 ou ausente -> WAIT, nunca BUY nem SELL (P-39, Wave 2c:
mesmo endurecimento do TrendRSI v1 — antes, o MACD cruzava sobre
candles sem volume sem checar nada; candle sem volume não tem
descoberta de preço). Detecção idêntica à do TrendRSI v1: coluna
'volume' quando presente (0 ou NaN -> WAIT); sem ela,
'volume_zero' quando presente; sem nenhuma das duas,
'volume_ratio' quando presente (== 0); sem nenhuma informação de
volume, não há o que checar na origem — o backtest só quarentena
linhas quando a coluna 'volume' existe.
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
    # P-39 (Wave 2c): sem volume válido não há sinal — nem BUY
    # nem SELL. O backtest já neutralizava essas linhas na
    # execução (quarentena); o endurecimento aqui é na origem.
    if "volume" in df.columns:
        vol = pd.to_numeric(df["volume"], errors="coerce")
        no_volume = (vol == 0) | vol.isna()
    elif "volume_zero" in df.columns:
        no_volume = df["volume_zero"].fillna(False).astype(bool)
    elif "volume_ratio" in df.columns:
        vr = pd.to_numeric(df["volume_ratio"], errors="coerce")
        no_volume = vr == 0
    else:
        no_volume = pd.Series(False, index=df.index)
    cross_up = (prev_macd <= prev_sig) & (macd > sig) & (macd > 0) \
        & ~no_volume
    cross_down = (prev_macd >= prev_sig) & (macd < sig) & (macd < 0) \
        & ~no_volume
    out = out.mask(cross_up, Signal.BUY.value)
    out = out.mask(cross_down & ~cross_up, Signal.SELL.value)
    invalid = macd.isna() | sig.isna() | prev_macd.isna() | prev_sig.isna()
    out = out.mask(invalid, Signal.WAIT.value)
    out = out.mask(no_volume, Signal.WAIT.value)
    return out
