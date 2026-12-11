"""Fixture sintética compartilhada (H1/P-38, opção ii).

A suíte não lê mais o holdout: os 2 testes de regressão que liam
``storage/history_4y/`` usam esta série sintética determinística.
Os valores reais de EXP-1/EXP-2 ficam congelados com hash em
``docs/FASE3_ETAPA1_H1_ANALISE.md`` §8 — não são mais verificados
por teste vivo.

A série é BTC 1h horária, 2022-01-01 a 2025-12-29 (~35 mil linhas),
com preço LIMITADO (soma de senos + ruído com seed fixo, sem deriva
exponencial): mistura de regimes para que TrendRSI e MACD gerem BUY
e SELL, e o filtro Donchian do V2 remova BUYs sem criar nenhum.
``split_development`` (24 dev + 12 holdout, warm-up 250) funciona
sobre ela como sobre a série real — os testes preservam os caminhos
de código (divisão, aquecimento, lab, sinais).
"""
import numpy as np
import pandas as pd


def serie_sintetica_btc_1h(n=35_000, seed=7):
    """Série OHLCV horária sintética determinística (BTC 1h)."""
    rng = np.random.default_rng(seed)
    ts = pd.date_range("2022-01-01", periods=n, freq="h", tz="UTC")
    i = np.arange(n)
    logclose = (0.25 * np.sin(i / 1500.0)
                + 0.12 * np.sin(i / 173.0)
                + 0.05 * np.sin(i / 31.0)
                + 0.02 * np.sin(i / 7.0))
    close = 100.0 * np.exp(logclose)
    open_ = np.empty(n)
    open_[0] = close[0] * 0.999
    open_[1:] = close[:-1]
    high = np.maximum(open_, close) * (1 + np.abs(rng.normal(0, 0.0015, n)))
    low = np.minimum(open_, close) * (1 - np.abs(rng.normal(0, 0.0015, n)))
    return pd.DataFrame({
        "timestamp": ts, "symbol": "BTC", "source": "coinbase",
        "open": open_, "high": high, "low": low, "close": close,
        "volume": [1000.0] * n,
    })


def serie_sintetica_btc_1d(n=1461, seed=7):
    """Série OHLCV diária sintética determinística (BTC 1d).

    Mesmo gerador da 1h (soma de senos + ruído com seed fixo, sem
    deriva exponencial), com frequência diária de 2022-01-01 a
    2025-12-31 (~4 anos, 1461 linhas): cobre o desenvolvimento
    de 24 meses + holdout de 12 meses do ``split_development`` e
    as janelas WF 1d congeladas (250, 125) — 3 janelas completas
    no desenvolvimento. Só para a regressão 1d (I-64); nunca lê
    o holdout real.
    """
    rng = np.random.default_rng(seed)
    ts = pd.date_range("2022-01-01", periods=n, freq="D", tz="UTC")
    i = np.arange(n)
    logclose = (0.25 * np.sin(i / 150.0)
                + 0.12 * np.sin(i / 17.3)
                + 0.05 * np.sin(i / 3.1)
                + 0.02 * np.sin(i / 0.7))
    close = 100.0 * np.exp(logclose)
    open_ = np.empty(n)
    open_[0] = close[0] * 0.999
    open_[1:] = close[:-1]
    high = np.maximum(open_, close) * (1 + np.abs(rng.normal(0, 0.0015, n)))
    low = np.minimum(open_, close) * (1 - np.abs(rng.normal(0, 0.0015, n)))
    return pd.DataFrame({
        "timestamp": ts, "symbol": "BTC", "source": "coinbase",
        "open": open_, "high": high, "low": low, "close": close,
        "volume": [1000.0] * n,
    })
