"""Módulo G — valor esperado e gate de entrada.

Matemática (payout ``q`` = lucro por unidade em caso de vitória,
ex.: q=0,8 paga 80%):
- equilíbrio sem empate: ``p* = 1/(1+q)`` (q=0,8 → p* ≈ 0,5556);
- com taxa de empate ``e`` e empate reembolsado: ``p* = (1-e)/(1+q)``;
- EV/unidade = ``p_win*q - p_loss`` (empate reembolsado contribui 0);
  se a corretora conta empate como derrota (configurável), o empate
  entra em ``p_loss``.

Gate: só passa se o LIMITE INFERIOR do IC da probabilidade superar
``p* + margem`` — ponto estimado acima do equilíbrio não basta, porque
a incerteza da estimativa é real. A margem total é
``margin_base + divergence_margin`` (ambos parâmetros explícitos e
declarados no resultado, nunca escondidos).
"""
from __future__ import annotations

import math
from dataclasses import dataclass

from .types import EVEstimate

# Payout acima disso é tratado como erro de dado/cotação, não oportunidade.
MAX_PAYOUT = 2.0


@dataclass(frozen=True)
class EVAssessment:
    ev: EVEstimate | None
    passed: bool
    blocks: tuple = ()
    required_p: float | None = None  # p* + margem
    margin: float = 0.0


def payout_block(payout, max_payout: float = MAX_PAYOUT) -> str | None:
    """Motivo de bloqueio se o payout é inválido/absurdo, senão None."""
    try:
        q = float(payout)
    except (TypeError, ValueError):
        return f"payout ilegível: {payout!r}"
    if not math.isfinite(q) or q <= 0:
        return f"payout inválido: {q}"
    if q > max_payout:
        return f"payout absurdo: {q} > {max_payout} (provável erro de dado)"
    return None


def breakeven_p(payout: float, tie_rate: float = 0.0,
                tie_is_loss: bool = False) -> float:
    """Probabilidade de vitória mínima para EV = 0.

    Payout/tie_rate não finitos ou fora do domínio levantam ValueError:
    NaN silencioso viraria gate que nunca bloqueia nem libera direito.
    """
    try:
        q = float(payout)
        e = float(tie_rate)
    except (TypeError, ValueError):
        raise ValueError(f"payout/tie_rate ilegíveis: {payout!r}/{tie_rate!r}")
    if not math.isfinite(q) or q <= 0:
        raise ValueError(f"payout deve ser finito e > 0: {payout!r}")
    if not math.isfinite(e) or not 0.0 <= e <= 1.0:
        raise ValueError(f"tie_rate fora de [0, 1]: {tie_rate!r}")
    if tie_is_loss:
        return 1.0 / (1.0 + q)
    return (1.0 - e) / (1.0 + q)


def expected_value(p_win: float, p_loss: float, p_tie: float,
                   payout: float, tie_is_loss: bool = False) -> EVEstimate:
    perda = p_loss + (p_tie if tie_is_loss else 0.0)
    ev = p_win * float(payout) - perda
    return EVEstimate(ev_per_unit=ev,
                      breakeven_p=breakeven_p(payout, p_tie, tie_is_loss),
                      payout=float(payout))


def evaluate_ev(probability, direction: int, payout: float,
                margin_base: float = 0.02, divergence_margin: float = 0.0,
                tie_is_loss: bool = False,
                max_payout: float = MAX_PAYOUT) -> EVAssessment:
    """Aplica o gate ci_low > p* + margem sobre a direção avaliada."""
    for nome, valor in (("margin_base", margin_base),
                        ("divergence_margin", divergence_margin)):
        if not math.isfinite(float(valor)) or float(valor) < 0:
            raise ValueError(f"{nome} deve ser finito e >= 0: {valor!r}")
    margin = float(margin_base) + float(divergence_margin)
    bloqueio = payout_block(payout, max_payout)
    if bloqueio:
        return EVAssessment(None, False, (bloqueio,), None, margin)
    if probability is None:
        return EVAssessment(None, False, ("sem estimativa de probabilidade",),
                            None, margin)
    if direction == 0:
        return EVAssessment(None, False, ("direção neutra: sem EV a avaliar",),
                            None, margin)
    p_win = probability.p_call if direction > 0 else probability.p_put
    p_loss = probability.p_put if direction > 0 else probability.p_call
    ev = expected_value(p_win, p_loss, probability.p_tie, payout, tie_is_loss)
    required = ev.breakeven_p + margin
    blocks: list[str] = []
    if not probability.calibrated:
        blocks.append("probabilidade não calibrada (treino insuficiente)")
    if probability.ci_low <= required:
        blocks.append(
            f"gate EV: ci_low {probability.ci_low:.4f} <= p*+margem "
            f"{required:.4f} (p*={ev.breakeven_p:.4f}, margem={margin:.4f})")
    return EVAssessment(ev, not blocks, tuple(blocks), required, margin)
