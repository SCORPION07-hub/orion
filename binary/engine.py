"""Módulo H — motor de decisão binária (CALL / PUT / AGUARDAR).

Pipeline, nesta ordem, sem atalhos:
qualidade → contexto → estratégias → sinais → probabilidade → EV →
risco → decisão.

AGUARDAR é o padrão. Qualquer bloqueio (dado ruim, sinal fraco ou
divergente, probabilidade não calibrada, gate de EV, risco) resulta em
AGUARDAR com o motivo registrado. O risco (módulo I) é consultado em
todo caminho que poderia gerar CALL/PUT — não há parâmetro para
desligá-lo (lição do I-09). O motor NUNCA executa ordens: ele decide
e registra; execução, se um dia existir, é outra camada isolada.

Sem estimador treinado, o motor sempre aguarda: probabilidade nominal
0,5 não é vantagem. Isso é comportamento correto, não defeito.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field, replace

from .context import classify_context
from .ev import evaluate_ev, payout_block
from .normalize import normalize_candles
from .probability import ProbabilityEstimator
from .quality import QualityConfig, assess_quality
from .risk import BinaryRiskLimits, BinaryRiskState, check_risk
from .signals import combine_signals
from .strategies import default_strategies
from .types import Decision, DecisionResult, PriceKind, PriceObservation


def _payout_num(payout) -> float:
    """Payout numérico p/ o registro; ilegível vira 0.0 (e já bloqueou)."""
    try:
        valor = float(payout)
    except (TypeError, ValueError):
        return 0.0
    return valor if math.isfinite(valor) else 0.0


@dataclass(frozen=True)
class EngineConfig:
    expiry_minutes: int = 15  # hipótese inicial, a validar (não verdade)
    warmup_candles: int = 60
    min_strength: float = 0.15  # força agregada mínima p/ considerar operar
    margin_base: float = 0.03  # margem do gate de EV sobre p*
    divergence_margin: float = 0.02  # margem extra se houver divergência
    tie_is_loss: bool = False  # regra da corretora, configurável
    quality: QualityConfig = field(default_factory=QualityConfig)
    risk_limits: BinaryRiskLimits = field(default_factory=BinaryRiskLimits)
    register_risk_decision: bool = True  # CALL/PUT conta p/ cooldown/dia

    def __post_init__(self):
        # Configuração inválida falha na construção: margem negativa
        # afrouxaria o gate de EV abaixo do breakeven sem ninguém notar.
        def _finito(nome, valor):
            if isinstance(valor, bool) or not isinstance(valor, (int, float)) \
                    or not math.isfinite(float(valor)):
                raise ValueError(f"{nome} deve ser número finito: {valor!r}")
            return float(valor)
        _finito("expiry_minutes", self.expiry_minutes)
        if int(self.expiry_minutes) != self.expiry_minutes \
                or not 1 <= self.expiry_minutes <= 1440:
            raise ValueError(
                f"expiry_minutes fora de [1, 1440]: {self.expiry_minutes!r}")
        _finito("warmup_candles", self.warmup_candles)
        if int(self.warmup_candles) != self.warmup_candles \
                or not 1 <= self.warmup_candles <= 100000:
            raise ValueError(
                f"warmup_candles fora de [1, 100000]: {self.warmup_candles!r}")
        if not 0.0 <= _finito("min_strength", self.min_strength) <= 1.0:
            raise ValueError(f"min_strength fora de [0, 1]: {self.min_strength!r}")
        for nome in ("margin_base", "divergence_margin"):
            if not 0.0 <= _finito(nome, getattr(self, nome)) <= 1.0:
                raise ValueError(f"{nome} fora de [0, 1]: {getattr(self, nome)!r}")


class BinaryEngine:
    def __init__(self, config: EngineConfig | None = None, strategies=None,
                 probability_estimator: ProbabilityEstimator | None = None,
                 registry=None):
        self.config = config or EngineConfig()
        self.strategies = tuple(strategies) if strategies is not None \
            else default_strategies()
        self.estimator = probability_estimator or ProbabilityEstimator()
        self.registry = registry  # binary.registry.DecisionRegistry | None
        # Estado de risco PRÓPRIO e persistente entre decide(): sem ele,
        # cooldown/máximo-dia/perdas consecutivas nunca acumulariam para
        # quem não passa risk_state (risco efêmero = risco desligado).
        self._risk_state = BinaryRiskState()

    @property
    def risk_state(self) -> BinaryRiskState:
        """Estado de risco persistente do motor (usado sem risk_state)."""
        return self._risk_state

    def register_result(self, win: bool, tie: bool = False) -> None:
        """Registra desfecho simulado no estado persistente do motor."""
        self._risk_state.register_result(win, tie=tie)

    # ------------------------------------------------------------------
    def decide(self, candles, payout: float, now: int,
               risk_state: BinaryRiskState | None = None,
               symbol: str | None = None) -> DecisionResult:
        cfg = self.config
        now = int(now)
        state = risk_state if risk_state is not None else self._risk_state
        state.ensure_day(now)  # reset diário automático (data UTC)
        blocks: list[str] = []
        reasons: list[str] = []

        norm = normalize_candles(candles, symbol=symbol)
        serie = norm.candles
        simbolo = (str(symbol).strip().upper() if symbol
                   else (serie[0].symbol if serie else ""))
        quality_cfg = replace(cfg.quality,
                              min_candles=max(cfg.quality.min_candles,
                                              cfg.warmup_candles))
        quality = assess_quality(serie, now, quality_cfg,
                                 conflicts=norm.conflicts,
                                 rejected=norm.rejected)
        blocks.extend(quality.blocks)
        reasons.extend(f"qualidade: {w}" for w in quality.warnings)

        bloqueio_payout = payout_block(payout)
        if bloqueio_payout:
            blocks.append(bloqueio_payout)

        context = aggregated = probability = ev = None
        signals: tuple = ()

        if quality.ok and serie:
            context = classify_context(serie)
            reasons.append(f"contexto: tendência {context.trend}, "
                           f"volatilidade {context.volatility}")
            signals = tuple(s.evaluate(serie) for s in self.strategies)
            aggregated = combine_signals(signals)
            reasons.extend(aggregated.reasons)
            reasons.extend(f"divergência: {d}" for d in aggregated.divergences)

            if aggregated.direction == 0:
                blocks.append("sem direção agregada (neutro ou conflito)")
            elif aggregated.strength < cfg.min_strength:
                blocks.append(
                    f"força agregada {aggregated.strength:.3f} < "
                    f"mínimo {cfg.min_strength}")

            probability = self.estimator.estimate(
                aggregated.direction, aggregated.strength)
            reasons.append(f"probabilidade: {probability.method}")

            if aggregated.direction != 0:
                margem_div = cfg.divergence_margin if aggregated.divergences else 0.0
                avaliacao = evaluate_ev(
                    probability, aggregated.direction, payout,
                    margin_base=cfg.margin_base,
                    divergence_margin=margem_div,
                    tie_is_loss=cfg.tie_is_loss)
                ev = avaliacao.ev
                blocks.extend(avaliacao.blocks)

            # Risco: consulta obrigatória, sem caminho que contorne.
            risco = check_risk(
                cfg.risk_limits, state, payout=payout, now=now,
                stale_seconds=quality.stale_seconds, context=context,
                direction=aggregated.direction)
            blocks.extend(f"risco: {b}" for b in risco.blocks)
            reasons.extend(f"risco: {w}" for w in risco.warnings)
        elif not serie:
            blocks.append("sem candles válidos após normalização")

        if blocks or aggregated is None or aggregated.direction == 0:
            decision = Decision.AGUARDAR
        else:
            decision = Decision.from_sign(aggregated.direction)

        if decision is not Decision.AGUARDAR and cfg.register_risk_decision:
            state.register_decision(now)

        # Quatro preços separados. ATENÇÃO à semântica (alinhada com
        # binary.backtest): aqui reference_entry é o CLOSE do candle t,
        # a referência conhecida no instante da decisão — NÃO é o preço
        # executável de entrada. A entrada executável de referência é o
        # OPEN de t+1 (ainda desconhecido na decisão), que é o
        # reference_entry do rotulador do backtest. Corretora/expiração
        # são None até serem observados.
        reasons.append("referência da decisão = close de t; entrada "
                       "executável de referência = open de t+1 (backtest)")
        observacoes = (
            PriceObservation(
                kind=PriceKind.REFERENCE_ENTRY.value,
                price=serie[-1].close if serie else None,
                ts=serie[-1].close_ts if serie else None,
                source=serie[-1].source if serie else ""),
            PriceObservation(kind=PriceKind.BROKER_ENTRY.value,
                             price=None, ts=None, source=""),
            PriceObservation(kind=PriceKind.REFERENCE_EXPIRY.value,
                             price=None, ts=None, source=""),
            PriceObservation(kind=PriceKind.BROKER_SETTLEMENT.value,
                             price=None, ts=None, source=""),
        )

        result = DecisionResult(
            decision=decision, symbol=simbolo, decision_ts=now,
            expiry_minutes=cfg.expiry_minutes,
            payout=_payout_num(payout),
            probability=probability, ev=ev, reasons=tuple(reasons),
            blocks=tuple(blocks), data_quality=quality.label,
            strategy_signals=signals, context=context,
            aggregated=aggregated, price_observations=observacoes)

        if self.registry is not None:
            registro = self.registry.record_decision(result)
            result = replace(result, decision_id=registro["decision_id"])
        return result
