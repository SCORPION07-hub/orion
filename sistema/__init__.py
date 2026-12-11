"""ORION — sistema integrado (Fase 6, frente 1: núcleo/backend).

Integra fonte de candles assentados, monitor de saúde, motor binário
(``binary/``, reusado como está), registro append-only próprio e
simulação causal, com snapshot somente leitura p/ o painel.

Somente simulação: sem dinheiro real, sem ordens, sem corretora.
Rentabilidade não comprovada (Fase 5 encerrada INCONCLUSIVA).
"""
from .config import SystemConfig
from .estado import snapshot_estado
from .fontes import CandleSource, CoinbaseM1Source, FixtureSource, \
    SourceError, SyntheticSource, normalize_symbol
from .monitor import Alert, HealthMonitor, log_evento, redact, \
    sondar_relogio_coinbase
from .pipeline import OrionSystem, input_hash_candles
from .registro import RegistryError, SystemRegistry
from .simulacao import run_simulation

__all__ = [
    "Alert",
    "CandleSource",
    "CoinbaseM1Source",
    "FixtureSource",
    "HealthMonitor",
    "OrionSystem",
    "RegistryError",
    "SourceError",
    "SyntheticSource",
    "SystemConfig",
    "SystemRegistry",
    "input_hash_candles",
    "log_evento",
    "normalize_symbol",
    "redact",
    "run_simulation",
    "snapshot_estado",
    "sondar_relogio_coinbase",
]
