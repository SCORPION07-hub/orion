"""Núcleo inteligente do ORION (Fase 2 — memória central).

Módulos implementados nesta fase: ``contracts`` (C1–C15),
``memory`` (memória central SQLite append-only), ``governance``
(aprovações por escopo) e ``library`` (biblioteca de estratégias).

Os demais módulos do desenho (coletor, contextualizador, registro
de operações, analisador, motor de aprendizado, laboratório,
seletor) e os adaptadores A1–A7 são Fases 3+ e não existem ainda.
O módulo ``risk`` NÃO é integrado (D6).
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
