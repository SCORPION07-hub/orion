"""Motor Binário do ORION (Fase 4) — núcleo de decisão A–J.

Somente análise/decisão registrada: nenhuma execução de ordens.
Validação/backtest/estatística vivem em módulos próprios
(``binary.validation``, ``binary.backtest``, ``binary.stats``) e não
são importados aqui para não acoplar o núcleo a eles.
"""
from .adapter import adapt_backtest_outcome, adapt_backtest_outcomes
from .context import MarketContext, classify_context, efficiency_ratio
from .engine import BinaryEngine, EngineConfig
from .ev import (EVAssessment, breakeven_p, evaluate_ev, expected_value,
                 payout_block)
from .normalize import Gap, NormalizeResult, find_gaps, gap_report, normalize_candles
from .probability import (LabeledOutcome, ProbabilityEstimator,
                          strength_bucket, wilson_interval)
from .quality import QualityConfig, QualityReport, assess_quality
from .registry import DecisionRegistry, VerifyResult, decision_payload
from .risk import (BinaryRiskLimits, BinaryRiskState, RiskAssessment,
                   check_risk)
from .signals import AggregatedSignal, combine_signals
from .strategies import (DonchianBreakout, MeanReversionBollingerRsi,
                         MomentumRoc, TrendEmaRsi, atr_wilder,
                         bollinger, default_strategies, ema_series, roc,
                         rsi_wilder)
from .types import (Candle, Decision, DecisionResult, Direction,
                    EVEstimate, PriceKind, PriceObservation,
                    ProbabilityEstimate, StrategySignal)

__all__ = [
    "AggregatedSignal", "BinaryEngine", "BinaryRiskLimits",
    "BinaryRiskState", "Candle", "Decision", "DecisionRegistry",
    "DecisionResult", "Direction", "DonchianBreakout", "EVAssessment",
    "EVEstimate", "EngineConfig", "Gap", "LabeledOutcome",
    "MarketContext", "MeanReversionBollingerRsi", "MomentumRoc",
    "NormalizeResult", "PriceKind", "PriceObservation",
    "ProbabilityEstimate", "ProbabilityEstimator", "QualityConfig",
    "QualityReport", "RiskAssessment", "StrategySignal", "TrendEmaRsi",
    "VerifyResult", "adapt_backtest_outcome", "adapt_backtest_outcomes",
    "assess_quality", "atr_wilder", "bollinger",
    "breakeven_p", "check_risk", "classify_context", "combine_signals",
    "decision_payload", "default_strategies", "efficiency_ratio",
    "ema_series", "evaluate_ev", "expected_value", "find_gaps",
    "gap_report", "normalize_candles", "payout_block", "roc",
    "rsi_wilder", "strength_bucket", "wilson_interval",
]
