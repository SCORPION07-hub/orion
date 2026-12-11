"""Instantes canônicos do ORION (Wave 2c, I-06/DUP).

Antes, ``_now()`` e ``_now_iso()`` existiam copiados em
``learning/engine.py``, ``learning/lab.py``, ``learning/monitor.py``,
``learning/simulation.py``, ``core/memory.py``, ``reports/cycle.py`` e
``scripts/arquivo/primeira_carga_fase3.py`` — todos com a mesma
semântica (UTC tz-aware; ISO-8601 com ``Z``). Um só lugar agora; os
demais módulos importam daqui.

Exceções documentadas (não unificadas aqui): ``learning/simulation.py``
e ``scripts/arquivo/primeira_carga_fase3.py`` — arquivo proibido
(outro especialista) e script de arquivo, respectivamente; o
comportamento é o mesmo (ver ``tests/test_wave2c_higiene.py``).

Sem dependências do pacote ``core`` (só stdlib) para não criar
import circular: ``core/memory.py`` importa daqui.
"""
from datetime import datetime, timezone


def now_utc(as_of=None):
    """Instante de referência (``as_of`` ou agora), sempre em UTC.

    Sem ``as_of``, devolve o instante atual. Com ``as_of`` ingênuo,
    trata como UTC; com ``as_of`` tz-aware, devolve o próprio objeto.
    """
    if as_of is None:
        return datetime.now(timezone.utc)
    if as_of.tzinfo is None:
        return as_of.replace(tzinfo=timezone.utc)
    return as_of


def now_iso() -> str:
    """Instante atual em ISO-8601 UTC com ``Z``."""
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
