"""Contratos de dados do Motor Binário (Fase 4, módulos A–J).

Estes tipos são o contrato fixo entre o núcleo do motor e as frentes de
validação/backtest/estatística. Não carregam lógica de decisão: apenas
descrevem candles, sinais, probabilidades, valor esperado e a decisão.

Convenções:
- ``Candle.ts`` é o epoch (segundos, UTC) da ABERTURA do candle M1.
  Um candle só está fechado quando ``ts + 60 <= now``.
- Direção de sinal é inteiro: ``+1`` alta, ``-1`` baixa, ``0`` neutro.
- Os quatro preços de uma operação binária são observações separadas
  (``PriceObservation``). Preço da corretora desconhecido é ``None`` e
  NUNCA é substituído pelo preço de referência: são fontes distintas,
  com latência e regras de liquidação próprias.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum


class Decision(str, Enum):
    """Decisão do motor. AGUARDAR é o padrão; CALL/PUT exigem evidência."""

    CALL = "CALL"
    PUT = "PUT"
    AGUARDAR = "AGUARDAR"

    @property
    def sign(self) -> int:
        """+1 para CALL, -1 para PUT, 0 para AGUARDAR."""
        return {Decision.CALL: 1, Decision.PUT: -1, Decision.AGUARDAR: 0}[self]

    @classmethod
    def from_sign(cls, sign: int) -> "Decision":
        if sign > 0:
            return cls.CALL
        if sign < 0:
            return cls.PUT
        return cls.AGUARDAR


# Alias exigido pelo contrato: Direction e Decision são o mesmo enum.
Direction = Decision


class PriceKind(str, Enum):
    """Os quatro preços separados de uma operação binária."""

    REFERENCE_ENTRY = "reference_entry"
    BROKER_ENTRY = "broker_entry"
    REFERENCE_EXPIRY = "reference_expiry"
    BROKER_SETTLEMENT = "broker_settlement"


@dataclass(frozen=True)
class Candle:
    """Candle M1. ``ts`` = epoch em segundos da abertura do candle.

    A construção não valida OHLC de propósito: candles inválidos (NaN,
    preço <= 0, OHLC inconsistente) precisam ser representáveis para que
    ``binary.normalize`` os rejeite com motivo registrado, em vez de o
    erro explodir na borda de coleta sem rastreabilidade.
    """

    symbol: str
    ts: int
    open: float
    high: float
    low: float
    close: float
    volume: float = 0.0
    source: str = ""

    @property
    def close_ts(self) -> int:
        """Epoch do fechamento (abertura + 60s para M1)."""
        return int(self.ts) + 60

    def is_closed(self, now: int) -> bool:
        return self.close_ts <= int(now)


@dataclass(frozen=True)
class StrategySignal:
    """Sinal causal de uma hipótese versionada.

    ``direction`` em {-1, 0, +1}; ``strength`` em [0, 1] (0 = sem sinal).
    ``features`` guarda os valores que produziram o sinal, para auditoria.
    """

    strategy: str
    version: str
    direction: int
    strength: float
    reasons: tuple = ()
    features: dict = field(default_factory=dict)


@dataclass(frozen=True)
class ProbabilityEstimate:
    """Probabilidades estimadas (somam 1) com intervalo de confiança.

    ``ci_low``/``ci_high`` delimitam a probabilidade de vitória da
    direção avaliada. ``n_eff`` é o tamanho efetivo de amostra (já
    ajustado por sobreposição de expirações, quando aplicável).
    ``calibrated=False`` significa: sem treino suficiente — a estimativa
    é nominal (~0,5) e não autoriza operar.
    """

    p_call: float
    p_put: float
    p_tie: float
    ci_low: float
    ci_high: float
    n_eff: float
    method: str
    calibrated: bool


@dataclass(frozen=True)
class EVEstimate:
    """Valor esperado por unidade apostada e probabilidade de equilíbrio."""

    ev_per_unit: float
    breakeven_p: float
    payout: float


@dataclass(frozen=True)
class PriceObservation:
    """Uma observação de preço, com origem e instante próprios.

    ``price=None``/``ts=None`` = desconhecido (ex.: preço efetivo da
    corretora antes da liquidação). Nunca preencher com a referência.
    """

    kind: str  # um dos valores de PriceKind
    price: float | None
    ts: int | None
    source: str = ""


@dataclass(frozen=True)
class DecisionResult:
    """Resultado completo e auditável de uma decisão do motor."""

    decision: Decision
    symbol: str
    decision_ts: int
    expiry_minutes: int
    payout: float
    probability: ProbabilityEstimate | None = None
    ev: EVEstimate | None = None
    reasons: tuple = ()
    blocks: tuple = ()
    data_quality: str = "desconhecida"
    strategy_signals: tuple = ()
    # Campos adicionais (com default, não quebram o contrato posicional):
    context: object | None = None  # binary.context.MarketContext
    aggregated: object | None = None  # binary.signals.AggregatedSignal
    price_observations: tuple = ()
    decision_id: str | None = None

    @property
    def is_operative(self) -> bool:
        return self.decision in (Decision.CALL, Decision.PUT)
