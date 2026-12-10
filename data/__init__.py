"""Coleta e armazenamento de dados — Etapa 2, com histórico (Etapa 4).

Exporta só a coleta. Indicadores e estratégias continuam fora.
"""
from .collector import collect
from .errors import InvalidSymbol, OrionDataError, RateLimited, SourceUnavailable
from .history import (
    clean_history,
    fetch_b3_history,
    fetch_coinbase_history,
    load_history,
    save_history,
    validate_history,
)

__all__ = ["collect", "OrionDataError", "RateLimited", "SourceUnavailable",
           "InvalidSymbol", "fetch_coinbase_history", "fetch_b3_history",
           "validate_history", "clean_history", "save_history", "load_history"]
