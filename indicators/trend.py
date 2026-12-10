"""Tendência: EMA 9, EMA 21 e MACD (Etapa 3).

Só cálculo. Sem sinais de compra/venda.
EMA usa pandas ewm(span=period, adjust=False) — padrão de mercado.
"""
import pandas as pd


def ema(series, period):
    """Média móvel exponencial."""
    s = pd.to_numeric(series, errors="coerce")
    return s.ewm(span=int(period), adjust=False).mean()


def ema9(close):
    return ema(close, 9)


def ema21(close):
    return ema(close, 21)


def macd(close, fast=12, slow=26, signal=9):
    """MACD. Retorna DataFrame com macd, macd_signal, macd_hist."""
    close = pd.to_numeric(close, errors="coerce")
    fast_ema = ema(close, fast)
    slow_ema = ema(close, slow)
    line = fast_ema - slow_ema
    sig = line.ewm(span=int(signal), adjust=False).mean()
    return pd.DataFrame({
        "macd": line,
        "macd_signal": sig,
        "macd_hist": line - sig,
    })


def adx(high, low, close, period=14):
    """ADX de Wilder. Retorna DataFrame com adx, plus_di, minus_di.

    Medida de força de tendência (não de direção): ADX > 25 indica
    tendência; ADX <= 25 indica consolidação. Suavização de Wilder
    via ewm(alpha=1/period, adjust=False), mesmo padrão das EMAs
    do módulo. Adicionado para o diagnóstico de regime (pós-EXP-1);
    as estratégias v1 não usam ADX.
    """
    high = pd.to_numeric(high, errors="coerce")
    low = pd.to_numeric(low, errors="coerce")
    close = pd.to_numeric(close, errors="coerce")
    period = int(period)
    prev_close = close.shift(1)
    prev_high = high.shift(1)
    prev_low = low.shift(1)
    tr = pd.concat([
        high - low,
        (high - prev_close).abs(),
        (low - prev_close).abs(),
    ], axis=1).max(axis=1)
    up = high - prev_high
    down = prev_low - low
    plus_dm = up.where((up > down) & (up > 0), 0.0)
    minus_dm = down.where((down > up) & (down > 0), 0.0)
    alpha = 1.0 / period
    tr_s = tr.ewm(alpha=alpha, adjust=False,
                  min_periods=period).mean()
    plus_s = plus_dm.ewm(alpha=alpha, adjust=False,
                         min_periods=period).mean()
    minus_s = minus_dm.ewm(alpha=alpha, adjust=False,
                           min_periods=period).mean()
    plus_di = 100 * plus_s / tr_s
    minus_di = 100 * minus_s / tr_s
    dx = 100 * (plus_di - minus_di).abs() / (plus_di + minus_di)
    adx_s = dx.ewm(alpha=alpha, adjust=False,
                   min_periods=period).mean()
    return pd.DataFrame({
        "adx": adx_s,
        "plus_di": plus_di,
        "minus_di": minus_di,
    })
