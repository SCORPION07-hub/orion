"""Módulo E — combinação de sinais sem dupla contagem de evidência.

Donchian, EMA/RSI e momentum leem basicamente o mesmo fenômeno
(tendência/momentum): contá-los como três votos independentes infla a
confiança. Aqui os sinais são agrupados por família de evidência;
dentro do grupo vale a MÉDIA dos escores com sinal (direção × força,
incluindo neutros — que diluem, honestamente), e entre grupos vale a
média dos grupos. Reversão à média é evidência separada.

Conflito forte entre grupos (sinais opostos relevantes) é declarado
como divergência, reduz a força e, se equilibrado, neutraliza a
direção agregada: divergência não é detalhe, é informação.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from .strategies import FAMILIES


@dataclass(frozen=True)
class AggregatedSignal:
    direction: int  # -1, 0, +1
    strength: float  # 0..1
    score: float  # -1..1 (média entre grupos, antes da penalidade)
    reasons: tuple = ()
    divergences: tuple = ()
    group_scores: dict = field(default_factory=dict)
    signals: tuple = ()


def _family_of(signal) -> str:
    return (signal.features.get("family")
            or FAMILIES.get(signal.strategy)
            or signal.strategy)


def combine_signals(signals, conflict_threshold: float = 0.20) -> AggregatedSignal:
    signals = tuple(signals or ())
    if not signals:
        return AggregatedSignal(0, 0.0, 0.0, reasons=("sem sinais",),
                                signals=signals)

    grupos: dict[str, list[float]] = {}
    for s in signals:
        grupos.setdefault(_family_of(s), []).append(s.direction * s.strength)
    group_scores = {g: sum(v) / len(v) for g, v in grupos.items()}
    score = sum(group_scores.values()) / len(group_scores)

    reasons: list[str] = []
    for s in signals:
        if s.direction != 0:
            reasons.append(f"{s.strategy}: {'CALL' if s.direction > 0 else 'PUT'} "
                           f"força {s.strength:.2f}")
    for g, v in sorted(group_scores.items()):
        reasons.append(f"grupo {g}: escore {v:+.3f}")

    divergences: list[str] = []
    # Divergência dentro do grupo (ex.: Donchian CALL, momentum PUT).
    for g, valores in grupos.items():
        if (any(v >= conflict_threshold for v in valores)
                and any(v <= -conflict_threshold for v in valores)):
            divergences.append(f"divergência interna no grupo {g}")
    # Conflito entre grupos.
    positivos = {g: v for g, v in group_scores.items() if v >= conflict_threshold}
    negativos = {g: v for g, v in group_scores.items() if v <= -conflict_threshold}
    conflito = bool(positivos and negativos)
    if conflito:
        divergences.append(
            "conflito entre grupos: "
            + ", ".join(f"{g} {v:+.2f}" for g, v in sorted(group_scores.items())))

    strength = abs(score)
    if conflito:
        menor = min(max(positivos.values()), -min(negativos.values()))
        maior = max(max(positivos.values()), -min(negativos.values()))
        # Penalidade proporcional ao equilíbrio do conflito.
        strength *= max(0.0, 1.0 - menor / maior) if maior else 0.0
        if menor >= 0.5 * maior:
            # Conflito equilibrado: sem direção defensável.
            return AggregatedSignal(0, strength, score, tuple(reasons),
                                    tuple(divergences), group_scores, signals)

    direction = 1 if score > 0 else (-1 if score < 0 else 0)
    if direction == 0:
        strength = 0.0
    return AggregatedSignal(direction, strength, score, tuple(reasons),
                            tuple(divergences), group_scores, signals)
