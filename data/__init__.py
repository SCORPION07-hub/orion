"""Coleta e armazenamento de dados — Etapa 2, com histórico (Etapa 4).

Exporta só a coleta. Indicadores e estratégias continuam fora.
"""
from .collector import collect
from .errors import (InvalidSymbol, OrionDataError, RateLimited,
                     SourceUnavailable, TimeframeMismatch)
from .history import (
    check_manifests_comparable,
    clean_history,
    fetch_b3_history,
    fetch_coinbase_history,
    load_history,
    manifest_fingerprint,
    require_walkforward_windows,
    save_history,
    validate_history,
    walkforward_rows_needed,
    walkforward_windows_available,
)

__all__ = ["collect", "OrionDataError", "RateLimited", "SourceUnavailable",
           "InvalidSymbol", "TimeframeMismatch", "fetch_coinbase_history",
           "fetch_b3_history", "validate_history", "clean_history",
           "save_history", "load_history", "manifest_fingerprint",
           "check_manifests_comparable", "walkforward_rows_needed",
           "walkforward_windows_available", "require_walkforward_windows"]
