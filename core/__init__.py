"""Núcleo inteligente do ORION (Fase 2 — memória central).

Módulos deste pacote: ``contracts`` (C1–C15), ``memory`` (memória
central SQLite append-only), ``governance`` (aprovações por escopo)
e ``library`` (biblioteca de estratégias).

Os demais pacotes do desenho existem no repositório: ``data/``
(coleta e armazenamento), ``indicators/`` (indicadores),
``strategies/`` (estratégias e backtesting), ``learning/``
(laboratório, seletor, motor de aprendizado, monitor e evolução),
``risk/`` (gerenciamento de risco), ``dashboard/`` (painel
Streamlit) e ``reports/`` (relatórios). Este ``__init__`` reexporta
só a superfície do núcleo (`Memory`, `authorize`, `require` e as
funções da biblioteca); os demais pacotes são importados pelos
seus próprios caminhos.
"""
from .contracts import *  # noqa: F401,F403
from .governance import SCOPES, authorize, require  # noqa: F401
from .library import (  # noqa: F401
    change_state,
    current_state,
    get_version,
    list_versions,
    register_version,
)
from .memory import Memory  # noqa: F401

__all__ = [
    "Memory",
    "SCOPES",
    "authorize",
    "require",
    "register_version",
    "change_state",
    "current_state",
    "get_version",
    "list_versions",
]
