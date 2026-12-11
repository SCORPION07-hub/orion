"""Indicadores de volume (Etapa 3).

- volume_sma20: média simples do volume em 20 períodos.
- volume_ratio: volume / volume_sma20 (1,0 = volume normal).
- obv: On-Balance Volume acumulado.
- vwap: preço médio ponderado por volume (acumulado na janela do DataFrame).
Volume zero não altera o OBV e é sinalizado por volume_zero (ver validation).
Só cálculo. Sem sinais.

I-32 (Wave 3/4): os volumes zero são EXCLUÍDOS do cálculo da
SMA (e, portanto, do ratio) — um candle sem nenhum trade não tem
descoberta de preço e não pode puxar a média para baixo. A média é
sobre os volumes não-zero da janela; janela sem nenhum volume
não-zero é indefinida (NaN). O warm-up é preservado: as primeiras
``period - 1`` linhas são NaN, como antes — sem zeros, o resultado
é bit a bit idêntico à fórmula antiga.
"""
import pandas as pd


def volume_sma(volume, period=20):
    """Média móvel do volume EXCLUINDO os volumes zero (I-32).

    Volumes zero viram NaN antes da média (``mean`` ignora NaN):
    a SMA é a média dos volumes não-zero da janela. Sem nenhum
    volume não-zero na janela, a SMA é NaN (indefinida — nunca 0).
    As primeiras ``period - 1`` linhas seguem NaN (warm-up).
    """
    period = int(period)
    vol = pd.to_numeric(volume, errors="coerce")
    nonzero = vol.mask(vol == 0)
    sma = nonzero.rolling(window=period, min_periods=1).mean()
    if period > 1:
        sma.iloc[:period - 1] = float("nan")
    return sma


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
