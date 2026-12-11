"""Módulo I — risco do Motor Binário, integrado e obrigatório.

Lição do defeito I-09 da Fase 3 (RiskManager existia mas o motor não o
consultava): aqui o risco não é opcional nem contornável — o
``BinaryEngine`` chama ``check_risk`` em todo caminho que poderia
resultar em CALL/PUT, e não existe parâmetro para desligá-lo.

Limites cobertos: payout mínimo, atraso máximo dos dados,
volatilidade extrema, máximo de decisões operativas/dia, cooldown
após decisão operativa, perdas consecutivas em simulação e
divergência forte contra o contexto (operar contra tendência forte).
Sem execução de ordens em nenhum lugar: isto só autoriza/bloqueia a
decisão analítica.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import datetime, timezone


@dataclass(frozen=True)
class BinaryRiskLimits:
    min_payout: float = 0.70
    max_stale_seconds: float = 120.0
    block_extreme_volatility: bool = True
    max_decisions_per_day: int = 20
    cooldown_seconds: int = 900  # = expiração padrão de 15 min
    max_consecutive_losses: int = 3
    context_divergence_er: float = 0.50  # ER mínimo p/ "tendência forte"

    def __post_init__(self):
        # Limite inválido é erro de configuração, detectado na construção —
        # nunca um gate silenciosamente desligado (ex.: cooldown negativo
        # ou max_decisions absurdo liberaria operação sem proteção).
        def _finito(nome, valor):
            if isinstance(valor, bool) or not isinstance(valor, (int, float)) \
                    or not math.isfinite(float(valor)):
                raise ValueError(f"{nome} deve ser número finito: {valor!r}")
            return float(valor)
        if not 0.0 < _finito("min_payout", self.min_payout) <= 2.0:
            raise ValueError(f"min_payout fora de (0, 2]: {self.min_payout!r}")
        if not 0.0 <= _finito("max_stale_seconds",
                              self.max_stale_seconds) <= 86400.0:
            raise ValueError(
                f"max_stale_seconds fora de [0, 86400]: {self.max_stale_seconds!r}")
        for nome, valor, teto in (
                ("max_decisions_per_day", self.max_decisions_per_day, 10000),
                ("cooldown_seconds", self.cooldown_seconds, 86400),
                ("max_consecutive_losses", self.max_consecutive_losses, 1000)):
            _finito(nome, valor)
            if int(valor) != valor or not 0 <= valor <= teto:
                raise ValueError(f"{nome} fora de [0, {teto}]: {valor!r}")
        if self.max_decisions_per_day < 1 or self.max_consecutive_losses < 1:
            raise ValueError("max_decisions_per_day e max_consecutive_losses "
                             "devem ser >= 1")
        if not 0.0 <= _finito("context_divergence_er",
                              self.context_divergence_er) <= 1.0:
            raise ValueError("context_divergence_er fora de [0, 1]: "
                             f"{self.context_divergence_er!r}")


@dataclass
class BinaryRiskState:
    """Estado mutável de risco (simulação/forward), por dia."""

    decisions_today: int = 0
    last_decision_ts: int | None = None
    consecutive_losses: int = 0
    day: str | None = None
    halted: bool = False
    halt_reason: str = ""

    def ensure_day(self, ts: int) -> None:
        """Reset diário automático por data UTC do instante ``ts``.

        Na primeira observação (``day is None``) só carimba o dia, sem
        apagar contadores que o chamador tenha semeado. Ao virar o dia
        UTC, zera decisões/perdas/cooldown/halt do dia anterior.
        """
        dia = datetime.fromtimestamp(int(ts), tz=timezone.utc).date().isoformat()
        if self.day is None:
            self.day = dia
        elif self.day != dia:
            self.reset_day(dia)

    def register_decision(self, ts: int) -> None:
        """Registra decisão OPERATIVA (CALL/PUT); AGUARDAR não conta."""
        self.ensure_day(ts)
        self.decisions_today += 1
        self.last_decision_ts = int(ts)

    def register_result(self, win: bool, tie: bool = False) -> None:
        if tie:
            return  # empate não é perda nem quebra a sequência
        self.consecutive_losses = 0 if win else self.consecutive_losses + 1

    def reset_day(self, day: str | None = None) -> None:
        self.decisions_today = 0
        self.consecutive_losses = 0
        self.last_decision_ts = None
        self.day = day
        self.halted = False
        self.halt_reason = ""


@dataclass(frozen=True)
class RiskAssessment:
    allowed: bool
    blocks: tuple = ()
    warnings: tuple = ()


def check_risk(limits: BinaryRiskLimits, state: BinaryRiskState, *,
               payout: float, now: int, stale_seconds: float | None = None,
               context=None, direction: int = 0) -> RiskAssessment:
    """Consulta obrigatória antes de qualquer CALL/PUT."""
    blocks: list[str] = []
    warnings: list[str] = []
    state.ensure_day(now)

    if state.halted:
        blocks.append(f"risco interrompido (halt): {state.halt_reason or 'manual'}")
    try:
        payout_num = float(payout)
    except (TypeError, ValueError):
        payout_num = None
    if payout_num is None or not math.isfinite(payout_num) \
            or payout_num < limits.min_payout:
        blocks.append(
            f"payout {payout!r} abaixo do mínimo {limits.min_payout} "
            "ou ilegível")
    if stale_seconds is not None and stale_seconds > limits.max_stale_seconds:
        blocks.append(
            f"dados atrasados p/ risco: {stale_seconds:.0f}s > "
            f"{limits.max_stale_seconds:.0f}s")
    if context is not None and limits.block_extreme_volatility \
            and context.volatility == "extrema":
        blocks.append("volatilidade extrema (ATR% >= percentil 95 causal)")
    if state.decisions_today >= limits.max_decisions_per_day:
        blocks.append(
            f"máximo de decisões/dia atingido: {state.decisions_today} "
            f">= {limits.max_decisions_per_day}")
    if state.last_decision_ts is not None:
        decorrido = int(now) - int(state.last_decision_ts)
        if decorrido < limits.cooldown_seconds:
            blocks.append(
                f"cooldown: {decorrido}s desde a última decisão "
                f"< {limits.cooldown_seconds}s")
    if state.consecutive_losses >= limits.max_consecutive_losses:
        blocks.append(
            f"perdas consecutivas em simulação: {state.consecutive_losses} "
            f">= {limits.max_consecutive_losses}")
    if context is not None and direction != 0:
        er = (context.metrics or {}).get("efficiency_ratio") or 0.0
        contra = (direction > 0 and context.trend == "baixa") or \
                 (direction < 0 and context.trend == "alta")
        if contra and er >= limits.context_divergence_er:
            blocks.append(
                f"divergência de contexto: direção contra tendência "
                f"{context.trend} forte (ER={er:.2f})")
        elif contra:
            warnings.append(f"direção contra tendência {context.trend} fraca")

    return RiskAssessment(allowed=not blocks, blocks=tuple(blocks),
                          warnings=tuple(warnings))
