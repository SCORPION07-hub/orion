"""Indicadores técnicos — Etapa 3.

Exporta só indicadores. Sem estratégias e sem sinais de compra/venda.
"""
from .compute import INDICATOR_COLUMNS, compute_all
from .momentum import rsi, rsi14
from .trend import ema, ema9, ema21, macd
from .validation import MIN_ROWS_DEFAULT, require_valid, validate
from .volume import obv, volume_ratio, volume_sma, vwap
from .warmup import (
    STRATEGY_MAX_LOOKBACK,
    required_warm_up,
    required_warm_up_for,
    verify_warmup,
    warmup_error,
)

__all__ = [
    "compute_all", "INDICATOR_COLUMNS",
    "ema", "ema9", "ema21", "macd",
    "rsi", "rsi14",
    "obv", "volume_ratio", "volume_sma", "vwap",
    "validate", "require_valid", "MIN_ROWS_DEFAULT",
    "verify_warmup", "warmup_error",
    "required_warm_up", "required_warm_up_for", "STRATEGY_MAX_LOOKBACK",
]
