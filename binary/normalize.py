"""Módulo A — validação e normalização de candles M1.

Responsabilidades:
- aceitar ``Candle`` ou mapeamentos (dict com ts/timestamp e OHLCV);
- alinhar ``ts`` ao minuto (piso), ordenar por ``ts``;
- rejeitar OHLC inconsistente, NaN/infinito, preço <= 0, volume < 0;
- deduplicar repetições idênticas e DETECTAR duplicados conflitantes
  (mesmo ``ts``, valores diferentes) sem escondê-los;
- relatar lacunas (minutos faltantes) entre candles consecutivos.

Nada é corrigido silenciosamente: tudo que é descartado ou conflita
aparece em ``NormalizeResult.rejected``/``conflicts`` com motivo.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

from .types import Candle

CANDLE_SECONDS = 60


@dataclass(frozen=True)
class Gap:
    """Lacuna entre dois candles: minutos ausentes no intervalo."""

    start_ts: int  # ts do candle anterior à lacuna
    end_ts: int  # ts do candle posterior à lacuna
    missing_minutes: int


@dataclass(frozen=True)
class NormalizeResult:
    candles: tuple  # tuple[Candle, ...] ordenados, deduplicados
    rejected: tuple = ()  # tuple[str, ...] motivos de rejeição
    conflicts: tuple = ()  # tuple[str, ...] duplicados conflitantes
    duplicates_removed: int = 0
    gaps: tuple = ()  # tuple[Gap, ...]

    @property
    def ok(self) -> bool:
        return bool(self.candles) and not self.conflicts


def _coerce(item) -> Candle | None:
    """Converte Candle/dict em Candle; None se nem a forma é válida."""
    if isinstance(item, Candle):
        return item
    if isinstance(item, dict):
        ts = item.get("ts", item.get("timestamp"))
        try:
            return Candle(
                symbol=str(item.get("symbol", "")),
                ts=int(ts),
                open=float(item["open"]),
                high=float(item["high"]),
                low=float(item["low"]),
                close=float(item["close"]),
                volume=float(item.get("volume", 0.0)),
                source=str(item.get("source", "")),
            )
        except (KeyError, TypeError, ValueError):
            return None
    return None


def _validate(c: Candle) -> str | None:
    """Motivo de rejeição, ou None se o candle é consistente."""
    if not c.symbol:
        return f"ts={c.ts}: símbolo vazio"
    for nome, valor in (("open", c.open), ("high", c.high),
                        ("low", c.low), ("close", c.close),
                        ("volume", c.volume)):
        if valor is None or not math.isfinite(float(valor)):
            return f"ts={c.ts}: {nome} não finito ({valor!r})"
    if min(c.open, c.high, c.low, c.close) <= 0:
        return f"ts={c.ts}: preço <= 0 (O={c.open} H={c.high} L={c.low} C={c.close})"
    if c.volume < 0:
        return f"ts={c.ts}: volume negativo ({c.volume})"
    if c.high < max(c.open, c.close, c.low):
        return f"ts={c.ts}: high {c.high} abaixo de open/close/low"
    if c.low > min(c.open, c.close, c.high):
        return f"ts={c.ts}: low {c.low} acima de open/close/high"
    return None


def find_gaps(candles) -> tuple:
    """Lacunas (> 1 minuto) entre candles ordenados consecutivos."""
    gaps = []
    ordenados = sorted(candles, key=lambda c: c.ts)
    for anterior, atual in zip(ordenados, ordenados[1:]):
        diff = int(atual.ts) - int(anterior.ts)
        if diff > CANDLE_SECONDS:
            gaps.append(Gap(start_ts=int(anterior.ts), end_ts=int(atual.ts),
                            missing_minutes=diff // CANDLE_SECONDS - 1))
    return tuple(gaps)


# Alias descritivo.
gap_report = find_gaps


def normalize_candles(items, symbol: str | None = None) -> NormalizeResult:
    """Normaliza uma coleção de candles de UM símbolo.

    Duplicado idêntico é removido e contado. Duplicado conflitante
    mantém a primeira ocorrência (determinístico) e registra o
    conflito — quem decide bloquear é ``binary.quality``/o motor.
    """
    rejected: list[str] = []
    validos: list[Candle] = []
    for item in items or ():
        c = _coerce(item)
        if c is None:
            rejected.append(f"registro ilegível: {item!r:.120}")
            continue
        # Alinhamento ao minuto: piso do ts de abertura; símbolo em
        # maiúsculas (mesma convenção de data/schemas.standardize).
        ts_alinhado = (int(c.ts) // CANDLE_SECONDS) * CANDLE_SECONDS
        simbolo = str(c.symbol).strip().upper()
        if ts_alinhado != c.ts or simbolo != c.symbol:
            c = Candle(symbol=simbolo, ts=ts_alinhado, open=c.open,
                       high=c.high, low=c.low, close=c.close,
                       volume=c.volume, source=c.source)
        motivo = _validate(c)
        if motivo:
            rejected.append(motivo)
            continue
        validos.append(c)

    # Um símbolo por série: o esperado (ou o do primeiro válido) manda;
    # candles de outro símbolo são rejeitados, nunca misturados.
    esperado = (str(symbol).strip().upper() if symbol
                else (validos[0].symbol if validos else None))
    if esperado:
        filtrados = []
        for c in validos:
            if c.symbol != esperado:
                rejected.append(f"ts={c.ts}: símbolo {c.symbol!r} != {esperado!r}")
            else:
                filtrados.append(c)
        validos = filtrados

    validos.sort(key=lambda c: c.ts)
    unicos: list[Candle] = []
    conflicts: list[str] = []
    duplicates = 0
    for c in validos:
        if unicos and unicos[-1].ts == c.ts:
            anterior = unicos[-1]
            if (anterior.open, anterior.high, anterior.low, anterior.close,
                    anterior.volume) == (c.open, c.high, c.low, c.close, c.volume):
                duplicates += 1
            else:
                conflicts.append(
                    f"ts={c.ts}: duplicado conflitante "
                    f"(close {anterior.close} de {anterior.source or '?'} vs "
                    f"{c.close} de {c.source or '?'})")
            continue
        unicos.append(c)

    candles = tuple(unicos)
    return NormalizeResult(candles=candles, rejected=tuple(rejected),
                           conflicts=tuple(conflicts),
                           duplicates_removed=duplicates,
                           gaps=find_gaps(candles))
