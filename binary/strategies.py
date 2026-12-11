"""Módulo D — hipóteses de estratégia independentes e versionadas.

Cada estratégia é uma HIPÓTESE a ser validada, não uma verdade: nenhuma
recebe favorecimento (inclusive Donchian, cuja variante spot anterior
piorou a expectância — ver auditoria de ampliação da Fase 3).

Protocolo: ``evaluate(candles) -> StrategySignal``, causal por
construção — só usa os candles fechados fornecidos, e o gatilho é o
último candle. O canal de Donchian exclui o candle atual (senão o
rompimento seria impossível por definição). Warmup honesto: sem
candles suficientes, sinal neutro com o motivo, nunca um número
inventado.

Indicadores implementados localmente (stdlib apenas): EMA, RSI de
Wilder, ATR de Wilder, Bandas de Bollinger, ROC.
"""
from __future__ import annotations

import math
import statistics

from .types import StrategySignal

# Família de evidência de cada estratégia (usada por binary.signals
# para não contar evidência correlacionada várias vezes).
FAMILIES = {
    "donchian_breakout": "tendencia",
    "trend_ema_rsi": "tendencia",
    "momentum_roc": "tendencia",
    "mean_reversion_bollinger_rsi": "reversao",
}


# ---------------------------------------------------------------- indicadores
def ema_series(values, period: int) -> list:
    """EMA com semente SMA; ``None`` durante o warmup (period-1 pontos)."""
    values = [float(v) for v in values]
    if period < 1 or len(values) < period:
        return [None] * len(values)
    k = 2.0 / (period + 1)
    out: list = [None] * (period - 1)
    atual = sum(values[:period]) / period
    out.append(atual)
    for v in values[period:]:
        atual = v * k + atual * (1 - k)
        out.append(atual)
    return out


def rsi_wilder(closes, period: int = 14) -> list:
    """RSI de Wilder; ``None`` até haver ``period`` variações."""
    closes = [float(c) for c in closes]
    out: list = [None] * len(closes)
    if len(closes) <= period:
        return out
    ganhos = perdas = 0.0
    for i in range(1, period + 1):
        delta = closes[i] - closes[i - 1]
        ganhos += max(delta, 0.0)
        perdas += max(-delta, 0.0)
    media_g, media_p = ganhos / period, perdas / period
    out[period] = _rsi_de_medias(media_g, media_p)
    for i in range(period + 1, len(closes)):
        delta = closes[i] - closes[i - 1]
        media_g = (media_g * (period - 1) + max(delta, 0.0)) / period
        media_p = (media_p * (period - 1) + max(-delta, 0.0)) / period
        out[i] = _rsi_de_medias(media_g, media_p)
    return out


def _rsi_de_medias(media_g: float, media_p: float) -> float:
    if media_p == 0:
        return 100.0 if media_g > 0 else 50.0
    rs = media_g / media_p
    return 100.0 - 100.0 / (1.0 + rs)


def atr_wilder(candles, period: int = 14) -> list:
    """ATR de Wilder sobre true range; ``None`` durante o warmup."""
    candles = list(candles)
    out: list = [None] * len(candles)
    if len(candles) <= period:
        return out
    trs = []
    for i in range(1, len(candles)):
        c, ant = candles[i], candles[i - 1]
        trs.append(max(c.high - c.low, abs(c.high - ant.close),
                       abs(c.low - ant.close)))
    atual = sum(trs[:period]) / period
    out[period] = atual
    for i in range(period, len(trs)):
        atual = (atual * (period - 1) + trs[i]) / period
        out[i + 1] = atual
    return out


def bollinger(closes, period: int = 20, num_std: float = 2.0):
    """(média, banda_sup, banda_inf) do último ponto, ou None."""
    closes = [float(c) for c in closes]
    if len(closes) < period:
        return None
    janela = closes[-period:]
    media = statistics.fmean(janela)
    desvio = statistics.pstdev(janela)
    return media, media + num_std * desvio, media - num_std * desvio


def roc(closes, period: int = 10) -> float | None:
    """Rate of change fracionário sobre ``period`` candles."""
    closes = [float(c) for c in closes]
    if len(closes) <= period or closes[-period - 1] == 0:
        return None
    return closes[-1] / closes[-period - 1] - 1.0


def _clamp01(x: float) -> float:
    return max(0.0, min(1.0, float(x)))


# ---------------------------------------------------------------- estratégias
class _Base:
    name = "base"
    version = "1.0.0"
    family = "tendencia"

    def params(self) -> dict:
        return {}

    @property
    def min_candles(self) -> int:
        return 1

    def _neutro(self, motivo: str, features: dict | None = None) -> StrategySignal:
        return StrategySignal(strategy=self.name, version=self.version,
                              direction=0, strength=0.0, reasons=(motivo,),
                              features=features or {"family": self.family})

    def _sinal(self, direction: int, strength: float, reasons, features):
        features = dict(features)
        features.setdefault("family", self.family)
        features["params"] = self.params()
        return StrategySignal(strategy=self.name, version=self.version,
                              direction=int(direction),
                              strength=_clamp01(strength),
                              reasons=tuple(reasons), features=features)


class DonchianBreakout(_Base):
    """Rompimento do canal de N candles ANTERIORES (exclui o atual)."""

    name = "donchian_breakout"
    family = "tendencia"

    def __init__(self, period: int = 20):
        if period < 2:
            raise ValueError("period deve ser >= 2")
        self.period = int(period)

    def params(self) -> dict:
        return {"period": self.period}

    @property
    def min_candles(self) -> int:
        return self.period + 1

    def evaluate(self, candles) -> StrategySignal:
        candles = list(candles)
        if len(candles) < self.min_candles:
            return self._neutro(
                f"warmup: {len(candles)} < {self.min_candles} candles")
        atual, canal = candles[-1], candles[-self.period - 1:-1]
        topo = max(c.high for c in canal)
        fundo = min(c.low for c in canal)
        largura = topo - fundo
        feats = {"channel_high": topo, "channel_low": fundo,
                 "close": atual.close}
        if largura <= 0:
            return self._neutro("canal degenerado (largura zero)", feats)
        if atual.close > topo:
            forca = _clamp01(0.4 + (atual.close - topo) / largura)
            return self._sinal(1, forca,
                               (f"fechamento {atual.close} acima do topo "
                                f"{topo} do canal de {self.period}",), feats)
        if atual.close < fundo:
            forca = _clamp01(0.4 + (fundo - atual.close) / largura)
            return self._sinal(-1, forca,
                               (f"fechamento {atual.close} abaixo do fundo "
                                f"{fundo} do canal de {self.period}",), feats)
        return self._neutro("preço dentro do canal", feats)


class TrendEmaRsi(_Base):
    """Tendência por EMA rápida/lenta confirmada pelo RSI (sem perseguir extremo)."""

    name = "trend_ema_rsi"
    family = "tendencia"

    def __init__(self, fast: int = 9, slow: int = 21, rsi_period: int = 14):
        if not (1 <= fast < slow):
            raise ValueError("exige 1 <= fast < slow")
        self.fast, self.slow, self.rsi_period = fast, slow, rsi_period

    def params(self) -> dict:
        return {"fast": self.fast, "slow": self.slow,
                "rsi_period": self.rsi_period}

    @property
    def min_candles(self) -> int:
        return max(self.slow, self.rsi_period + 1)

    def evaluate(self, candles) -> StrategySignal:
        candles = list(candles)
        if len(candles) < self.min_candles:
            return self._neutro(
                f"warmup: {len(candles)} < {self.min_candles} candles")
        closes = [c.close for c in candles]
        ema_f = ema_series(closes, self.fast)[-1]
        ema_s = ema_series(closes, self.slow)[-1]
        rsi = rsi_wilder(closes, self.rsi_period)[-1]
        if ema_f is None or ema_s is None or rsi is None:
            return self._neutro("warmup de indicador")
        sep = (ema_f - ema_s) / closes[-1]  # separação relativa
        feats = {"ema_fast": ema_f, "ema_slow": ema_s, "rsi": rsi,
                 "ema_sep_pct": sep}
        if ema_f > ema_s and rsi >= 50:
            forca = _clamp01(abs(sep) / 0.002 + (rsi - 50) / 100)
            if rsi > 75:
                forca *= 0.5  # não perseguir sobrecompra
            return self._sinal(1, forca,
                               (f"EMA{self.fast} > EMA{self.slow}, RSI {rsi:.1f}",),
                               feats)
        if ema_f < ema_s and rsi <= 50:
            forca = _clamp01(abs(sep) / 0.002 + (50 - rsi) / 100)
            if rsi < 25:
                forca *= 0.5
            return self._sinal(-1, forca,
                               (f"EMA{self.fast} < EMA{self.slow}, RSI {rsi:.1f}",),
                               feats)
        return self._neutro("EMA e RSI não alinhados", feats)


class MeanReversionBollingerRsi(_Base):
    """Reversão à média: fora da banda + RSI extremo, aposta no retorno."""

    name = "mean_reversion_bollinger_rsi"
    family = "reversao"

    def __init__(self, period: int = 20, num_std: float = 2.0,
                 rsi_period: int = 14, rsi_low: float = 30.0,
                 rsi_high: float = 70.0):
        self.period, self.num_std, self.rsi_period = period, num_std, rsi_period
        self.rsi_low, self.rsi_high = rsi_low, rsi_high

    def params(self) -> dict:
        return {"period": self.period, "num_std": self.num_std,
                "rsi_period": self.rsi_period, "rsi_low": self.rsi_low,
                "rsi_high": self.rsi_high}

    @property
    def min_candles(self) -> int:
        return max(self.period, self.rsi_period + 1)

    def evaluate(self, candles) -> StrategySignal:
        candles = list(candles)
        if len(candles) < self.min_candles:
            return self._neutro(
                f"warmup: {len(candles)} < {self.min_candles} candles")
        closes = [c.close for c in candles]
        bandas = bollinger(closes, self.period, self.num_std)
        rsi = rsi_wilder(closes, self.rsi_period)[-1]
        if bandas is None or rsi is None:
            return self._neutro("warmup de indicador")
        media, sup, inf = bandas
        desvio = (sup - media) / self.num_std if self.num_std else 0.0
        feats = {"bb_mid": media, "bb_upper": sup, "bb_lower": inf,
                 "rsi": rsi, "close": closes[-1]}
        if desvio <= 0:
            return self._neutro("volatilidade zero na janela", feats)
        z = (closes[-1] - media) / desvio
        feats["z_score"] = z
        if closes[-1] < inf and rsi < self.rsi_low:
            forca = _clamp01(0.4 + (abs(z) - self.num_std) / 2
                             + (self.rsi_low - rsi) / 60)
            return self._sinal(1, forca,
                               (f"abaixo da banda inferior, RSI {rsi:.1f} "
                                f"(sobre-vendido)",), feats)
        if closes[-1] > sup and rsi > self.rsi_high:
            forca = _clamp01(0.4 + (abs(z) - self.num_std) / 2
                             + (rsi - self.rsi_high) / 60)
            return self._sinal(-1, forca,
                               (f"acima da banda superior, RSI {rsi:.1f} "
                                f"(sobrecomprado)",), feats)
        return self._neutro("sem extremo de banda+RSI", feats)


class MomentumRoc(_Base):
    """Momentum por rate of change sobre N candles."""

    name = "momentum_roc"
    family = "tendencia"

    def __init__(self, period: int = 10, min_roc: float = 0.0005,
                 full_strength_roc: float = 0.005):
        self.period = int(period)
        self.min_roc = float(min_roc)
        self.full_strength_roc = float(full_strength_roc)

    def params(self) -> dict:
        return {"period": self.period, "min_roc": self.min_roc,
                "full_strength_roc": self.full_strength_roc}

    @property
    def min_candles(self) -> int:
        return self.period + 1

    def evaluate(self, candles) -> StrategySignal:
        candles = list(candles)
        if len(candles) < self.min_candles:
            return self._neutro(
                f"warmup: {len(candles)} < {self.min_candles} candles")
        valor = roc([c.close for c in candles], self.period)
        if valor is None or not math.isfinite(valor):
            return self._neutro("ROC indisponível")
        feats = {"roc": valor}
        if abs(valor) < self.min_roc:
            return self._neutro(f"ROC {valor:+.4%} abaixo do mínimo", feats)
        forca = _clamp01(abs(valor) / self.full_strength_roc)
        return self._sinal(1 if valor > 0 else -1, forca,
                           (f"ROC{self.period} {valor:+.4%}",), feats)


def default_strategies() -> tuple:
    """As quatro hipóteses iniciais, parâmetros padrão declarados."""
    return (DonchianBreakout(period=20), TrendEmaRsi(9, 21, 14),
            MeanReversionBollingerRsi(20, 2.0, 14), MomentumRoc(10))
