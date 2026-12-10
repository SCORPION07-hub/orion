"""Gerenciamento de risco do ORION — Etapa 5.

Só análise e proteção. Não executa operações reais, não conecta
corretoras. A regra fundamental: saber quando NÃO operar.
"""
from .guards import (
    check_daily_loss,
    check_drawdown,
    check_exposure,
    check_open_positions,
    check_stop_take,
    check_stop_take_ohlc,
)
from .limits import RiskLimits
from .manager import RiskManager
from .sizing import (
    position_size,
    position_size_by_pct,
    risk_amount,
    stop_price_for,
    take_price_for,
)

__all__ = [
    "RiskLimits", "RiskManager",
    "position_size", "position_size_by_pct", "risk_amount",
    "stop_price_for", "take_price_for",
    "check_stop_take", "check_stop_take_ohlc", "check_daily_loss",
    "check_drawdown", "check_exposure", "check_open_positions",
]
