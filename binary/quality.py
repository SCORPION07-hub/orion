"""Módulo B — qualidade dos dados no instante da decisão.

``now`` é sempre injetado pelo chamador (reprodutibilidade: backtest e
operação ao vivo usam o mesmo código, sem relógio escondido).

Bloqueios (impedem CALL/PUT, forçam AGUARDAR):
- candles insuficientes para o warmup exigido;
- candle incompleto (``ts + 60 > now``) — usar candle aberto é
  vazamento do futuro dentro do próprio minuto;
- atraso: último candle fechado velho demais (feed parado);
- lacuna recente (dentro da janela de observação);
- duplicado conflitante detectado na normalização;
- candle inválido que tenha escapado da normalização.

Volume zero NÃO bloqueia por regra universal (decisão P-39 reaberta na
revisão da Fase 3: depende de fonte/mercado) — vira aviso.
"""
from __future__ import annotations

import math
import re
from dataclasses import dataclass

from .normalize import CANDLE_SECONDS, find_gaps


@dataclass(frozen=True)
class QualityConfig:
    min_candles: int = 60  # warmup mínimo
    max_stale_seconds: int = 120  # atraso máximo após o fechamento
    recent_gap_lookback_seconds: int = 3600  # lacuna "recente"

    def __post_init__(self):
        for nome in ("min_candles", "max_stale_seconds",
                     "recent_gap_lookback_seconds"):
            valor = getattr(self, nome)
            if isinstance(valor, bool) or not isinstance(valor, (int, float)) \
                    or not math.isfinite(float(valor)) or valor < 0:
                raise ValueError(f"{nome} deve ser finito e >= 0: {valor!r}")
        if self.min_candles < 1:
            raise ValueError("min_candles deve ser >= 1")


@dataclass(frozen=True)
class QualityReport:
    ok: bool
    blocks: tuple = ()
    warnings: tuple = ()
    n_candles: int = 0
    gaps: tuple = ()
    last_ts: int | None = None
    stale_seconds: float | None = None

    @property
    def label(self) -> str:
        """Rótulo curto para ``DecisionResult.data_quality``."""
        if self.blocks:
            return "bloqueada"
        return "alerta" if self.warnings else "ok"


def assess_quality(candles, now: int, config: QualityConfig | None = None,
                   conflicts: tuple = (), rejected: tuple = ()) -> QualityReport:
    """Avalia candles JÁ normalizados (ordenados) no instante ``now``."""
    cfg = config or QualityConfig()
    now = int(now)
    candles = tuple(candles or ())
    blocks: list[str] = []
    warnings: list[str] = []

    if conflicts:
        blocks.append(f"duplicado(s) conflitante(s): {len(conflicts)}")
    if rejected:
        # Rejeitado RECENTE (candle que fecharia dentro da janela de
        # staleness) bloqueia: é o dado mais novo que está ruim — ex.:
        # último candle NaN não pode virar só aviso com a série "ok"
        # terminando no candle anterior. Rejeitado antigo só avisa.
        # Sem ts legível não dá p/ provar que é antigo: bloqueia também.
        limite_recente = now - cfg.max_stale_seconds - CANDLE_SECONDS
        recentes, antigos = [], 0
        for motivo in rejected:
            m = re.search(r"ts=(-?\d+)", str(motivo))
            if m is None or int(m.group(1)) >= limite_recente:
                recentes.append(str(motivo))
            else:
                antigos += 1
        if recentes:
            blocks.append(
                f"{len(recentes)} registro(s) rejeitado(s) recente(s) na "
                f"normalização (janela de staleness): {recentes[0]}")
        if antigos:
            warnings.append(
                f"{antigos} registro(s) rejeitado(s) antigo(s) na normalização")

    if not candles:
        blocks.append("sem candles")
        return QualityReport(ok=False, blocks=tuple(blocks),
                             warnings=tuple(warnings), n_candles=0)

    if len(candles) < cfg.min_candles:
        blocks.append(
            f"candles insuficientes para warmup: {len(candles)} < {cfg.min_candles}")

    # Integridade estrutural (defesa em profundidade, caso o chamador
    # tenha pulado a normalização).
    simbolos = {c.symbol for c in candles}
    if len(simbolos) > 1:
        blocks.append(f"símbolos misturados: {sorted(simbolos)}")
    fontes = {c.source for c in candles if c.source}
    if len(fontes) > 1:
        warnings.append(f"fontes misturadas na série: {sorted(fontes)}")
    for anterior, atual in zip(candles, candles[1:]):
        if atual.ts <= anterior.ts:
            blocks.append("candles fora de ordem ou duplicados por ts")
            break
    for c in candles:
        if not all(math.isfinite(float(v)) for v in
                   (c.open, c.high, c.low, c.close, c.volume)):
            blocks.append(f"candle inválido (não finito) em ts={c.ts}")
            break
        if min(c.open, c.high, c.low, c.close) <= 0:
            blocks.append(f"candle com preço <= 0 em ts={c.ts}")
            break
    if any(c.volume == 0 for c in candles[-10:]):
        warnings.append("volume zero em candle(s) recente(s)")

    last = candles[-1]
    if last.ts + CANDLE_SECONDS > now:
        blocks.append(
            f"candle incompleto: ts={last.ts} fecha em {last.ts + CANDLE_SECONDS} > now={now}")
    stale = max(0.0, float(now - (last.ts + CANDLE_SECONDS)))
    if stale > cfg.max_stale_seconds:
        blocks.append(
            f"dados atrasados: último fechamento há {stale:.0f}s "
            f"(limite {cfg.max_stale_seconds}s)")

    gaps = find_gaps(candles)
    recentes = [g for g in gaps
                if g.end_ts > now - cfg.recent_gap_lookback_seconds]
    if recentes:
        total = sum(g.missing_minutes for g in recentes)
        blocks.append(
            f"lacuna recente: {len(recentes)} lacuna(s), {total} minuto(s) "
            f"ausente(s) na última janela de {cfg.recent_gap_lookback_seconds}s")
    elif gaps:
        warnings.append(f"{len(gaps)} lacuna(s) antiga(s) na série")

    return QualityReport(ok=not blocks, blocks=tuple(blocks),
                         warnings=tuple(warnings), n_candles=len(candles),
                         gaps=gaps, last_ts=int(last.ts), stale_seconds=stale)
