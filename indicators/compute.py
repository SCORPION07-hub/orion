"""Orquestrador de indicadores (Etapa 3).

compute_all(df): valida, calcula EMA9, EMA21, RSI14, MACD,
volume_sma20, volume_ratio, OBV e VWAP, e devolve o DataFrame original
+ colunas de indicadores, preservando timestamp, symbol e source.
Não gera sinal de compra/venda — isso é estratégia (Etapa futura).
Não mistura fontes: validation rejeita DataFrame com mais de uma source.
"""
import pandas as pd

from .momentum import rsi14
from .trend import ema21, ema9, macd
from .validation import MIN_ROWS_DEFAULT, require_valid
from .volume import obv, volume_ratio, volume_sma, vwap

INDICATOR_COLUMNS = [
    "ema9", "ema21", "rsi14",
    "macd", "macd_signal", "macd_hist",
    "volume_sma20", "volume_ratio", "obv", "vwap", "volume_zero",
]


def compute_all(df, min_rows=MIN_ROWS_DEFAULT):
    """Calcula todos os indicadores da Etapa 3. Levanta ValueError se inválido."""
    warnings = require_valid(df, min_rows=min_rows)
    out = df.copy().reset_index(drop=True)
    close = pd.to_numeric(out["close"], errors="coerce")
    volume = pd.to_numeric(out["volume"], errors="coerce")
    out["ema9"] = ema9(close)
    out["ema21"] = ema21(close)
    out["rsi14"] = rsi14(close)
    macd_df = macd(close)
    out["macd"] = macd_df["macd"]
    out["macd_signal"] = macd_df["macd_signal"]
    out["macd_hist"] = macd_df["macd_hist"]
    out["volume_sma20"] = volume_sma(volume, 20)
    out["volume_ratio"] = volume_ratio(volume, 20)
    out["obv"] = obv(close, volume)
    out["vwap"] = vwap(out)
    out["volume_zero"] = (volume == 0)
    # Preserva origem e avisos nos metadados, sem criar coluna de sinal.
    out.attrs["warnings"] = warnings
    out.attrs["source"] = str(out["source"].iloc[0])
    out.attrs["symbol"] = str(out["symbol"].iloc[0])
    return out
