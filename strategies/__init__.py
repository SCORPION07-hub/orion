"""Estratégias e backtesting — Etapa 4, com métricas e walk-forward (Etapa 3).

EXP-0: Calmar, benchmark R1 e bootstrap em blocos (especificação).
Só análise. Sinais não executam operações reais.
"""
from .backtest import LAB_MIN_WARM_UP, evaluate_strategy, run_backtest
from .base import Signal
from .bootstrap import block_bootstrap_expectancy
from .holdout import holdout_split, prepare_segment, split_development
from .macd import generate_signals as macd_signals
from .metrics import (
    binomial_pvalue,
    bonferroni_adjust,
    bonferroni_confidence,
    calmar_ratio,
    cagr,
    compute_metrics,
    diluted_buy_and_hold,
    holm_adjust,
    time_in_market,
)
from .r1 import generate_random_entries, r1_pvalue
from .trend_rsi import generate_signals as trend_rsi_signals
from .walkforward import walk_forward, walk_forward_lab

__all__ = [
    "Signal", "trend_rsi_signals", "macd_signals",
    "run_backtest", "evaluate_strategy",
    "compute_metrics", "walk_forward", "walk_forward_lab",
    "holdout_split", "prepare_segment", "split_development",
    "cagr", "calmar_ratio",
    "diluted_buy_and_hold", "time_in_market",
    "binomial_pvalue", "bonferroni_adjust", "holm_adjust",
    "bonferroni_confidence",
    "generate_random_entries", "r1_pvalue",
    "block_bootstrap_expectancy",
    "LAB_MIN_WARM_UP",
]
