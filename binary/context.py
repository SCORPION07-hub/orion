"""Módulo C — contexto de mercado causal (tendência e volatilidade).

Tendência: efficiency ratio (deslocamento líquido / caminho total) +
inclinação da EMA, ambos só com candles até a decisão.
Volatilidade: ATR% atual comparado ao percentil causal rolante dos
ATR% passados (o ponto atual não entra na própria referência).
"""
from __future__ import annotations

from dataclasses import dataclass, field

from .strategies import atr_wilder, ema_series


@dataclass(frozen=True)
class MarketContext:
    trend: str  # "alta" | "baixa" | "lateral" | "indefinida"
    volatility: str  # "baixa" | "normal" | "alta" | "extrema" | "desconhecida"
    metrics: dict = field(default_factory=dict)


def efficiency_ratio(closes, window: int) -> float | None:
    """|deslocamento| / soma|variações| na janela; 1 = reta, 0 = ruído."""
    closes = [float(c) for c in closes]
    if len(closes) <= window or window < 1:
        return None
    janela = closes[-window - 1:]
    caminho = sum(abs(b - a) for a, b in zip(janela, janela[1:]))
    if caminho == 0:
        return 0.0
    return abs(janela[-1] - janela[0]) / caminho


def classify_context(candles, window: int = 30, ema_period: int = 21,
                     atr_period: int = 14, er_threshold: float = 0.30,
                     vol_lookback: int = 240) -> MarketContext:
    candles = list(candles or ())
    closes = [c.close for c in candles]
    metrics: dict = {"n_candles": len(candles)}

    # --- tendência ---
    er = efficiency_ratio(closes, window)
    emas = ema_series(closes, ema_period)
    slope_pct = None
    if len(emas) > window and emas[-1] is not None and emas[-1 - window]:
        slope_pct = (emas[-1] / emas[-1 - window] - 1.0) / window
    metrics["efficiency_ratio"] = er
    metrics["ema_slope_pct_per_candle"] = slope_pct
    if er is None or slope_pct is None:
        trend = "indefinida"
    elif er >= er_threshold and slope_pct > 0 and closes[-1] > closes[-1 - window]:
        trend = "alta"
    elif er >= er_threshold and slope_pct < 0 and closes[-1] < closes[-1 - window]:
        trend = "baixa"
    else:
        trend = "lateral"

    # --- volatilidade: ATR% vs percentil causal dos ATR% anteriores ---
    atrs = atr_wilder(candles, atr_period)
    atr_pct_series = [a / c.close for a, c in zip(atrs, candles)
                      if a is not None and c.close > 0]
    volatility = "desconhecida"
    metrics["atr_pct"] = atr_pct_series[-1] if atr_pct_series else None
    metrics["atr_percentile"] = None
    if len(atr_pct_series) >= 20:
        atual = atr_pct_series[-1]
        historico = atr_pct_series[-vol_lookback - 1:-1]  # exclui o atual
        percentil = sum(1 for v in historico if v <= atual) / len(historico)
        metrics["atr_percentile"] = percentil
        if percentil >= 0.95:
            volatility = "extrema"
        elif percentil >= 0.80:
            volatility = "alta"
        elif percentil <= 0.20:
            volatility = "baixa"
        else:
            volatility = "normal"

    return MarketContext(trend=trend, volatility=volatility, metrics=metrics)
