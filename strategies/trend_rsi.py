"""Estratégia 1 — Tendência + RSI (Etapa 4).

Regra (só análise):
- BUY: EMA9 > EMA21 e 30 < RSI14 < 70 e volume_ratio >= 0,5
  (volume 0 ou sem volume válido -> WAIT, nunca BUY).
- SELL: EMA9 < EMA21 e volume válido (volume 0 ou ausente ->
  WAIT, nunca SELL — P-39, Wave 2b: candle sem volume não tem
  descoberta de preço; antes, o SELL operava sobre volume zero
  porque só olhava a EMA).
- Caso contrário: WAIT.
NaN em qualquer indicador -> WAIT.
Volume zero/ausente é detectado pela coluna 'volume' quando
presente (0 ou NaN -> WAIT); sem ela, por 'volume_zero' quando
presente; sem nenhuma das duas, por volume_ratio == 0 (só ocorre
com volume 0 quando a SMA20 > 0; NaN no ratio já cai em WAIT).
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
    # P-39 (Wave 2b): sem volume válido não há sinal — nem BUY
    # nem SELL. O backtest já neutralizava essas linhas na
    # execução (quarentena); o endurecimento aqui é na origem.
    if "volume" in df.columns:
        vol = pd.to_numeric(df["volume"], errors="coerce")
        no_volume = (vol == 0) | vol.isna()
    elif "volume_zero" in df.columns:
        no_volume = df["volume_zero"].fillna(False).astype(bool)
    else:
        no_volume = vr == 0
    buy = ((ema9 > ema21) & (rsi > 30) & (rsi < 70) & (vr >= 0.5)
           & ~no_volume)
    sell = (ema9 < ema21) & ~no_volume
    out = out.mask(buy, Signal.BUY.value)
    out = out.mask(sell & ~buy, Signal.SELL.value)
    # NaN em qualquer indicador -> WAIT (mask já deixa WAIT, mas garante).
    invalid = ema9.isna() | ema21.isna() | rsi.isna() | vr.isna()
    out = out.mask(invalid, Signal.WAIT.value)
    out = out.mask(no_volume, Signal.WAIT.value)
    return out
