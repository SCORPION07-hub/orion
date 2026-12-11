"""Contextualizador de mercado (Fase 3, sub-etapa 3.1).

Classifica o regime de cada instante e calcula as características
descritivas do contexto, exatamente conforme a especificação
congelada ``ctx-v1`` (docs/FASE3_PROPOSTA_TECNICA.md, Anexo A):

- regime: só pelo ADX(14) — ``> 25,0`` tendência, ``<= 25,0``
  consolidação, ``NaN`` indefinido;
- realized_vol_20: desvio-padrão amostral (ddof=1) dos últimos 20
  log-retornos, ``None`` com menos de 20 valores;
- volume_ratio: volume / SMA(volume, 20), ``None`` quando a SMA é 0
  ou indefinida — nunca infinito.

Volatilidade e volume NÃO participam da classificação: são
características registradas, não portas de decisão. Nenhuma
mediana in-sample é usada (rejeitada no Anexo A, §A.6).

Função pura: nenhum acesso a banco de dados aqui. A persistência
é feita por ``record_contexts`` via ``core/memory.py``.
"""
import math
import uuid
from datetime import datetime, timezone

import numpy as np
import pandas as pd

from core.contracts import MarketContext
from indicators.trend import adx
from indicators.volume import volume_ratio

__all__ = [
    "FEATURES_VERSION",
    "ADX_PERIOD",
    "ADX_TREND",
    "VOL_WINDOW",
    "classify_regime",
    "compute_context_frame",
    "build_contexts",
    "record_contexts",
]

FEATURES_VERSION = "ctx-v1"
ADX_PERIOD = 14
ADX_TREND = 25.0
VOL_WINDOW = 20

_REQUIRED_COLUMNS = ("open", "high", "low", "close", "volume",
                     "timestamp")


def classify_regime(adx14) -> str:
    """Classifica o regime a partir do ADX(14) (Anexo A, §A.3).

    ``None`` ou ``NaN`` -> ``"indefinido"``; ``> 25,0`` ->
    ``"tendencia"``; ``<= 25,0`` -> ``"consolidacao"``.
    """
    if adx14 is None:
        return "indefinido"
    try:
        value = float(adx14)
    except (TypeError, ValueError):
        return "indefinido"
    if math.isnan(value):
        return "indefinido"
    return "tendencia" if value > ADX_TREND else "consolidacao"


def _as_float_or_none(value) -> float | None:
    """Converte um escalar para float Python, ou ``None`` se ausente.

    ``NaN`` e infinito viram ``None``: a memória rejeita ``NaN`` e
    o Anexo A, §A.5, proíbe infinito no ``volume_ratio``.
    """
    if value is None:
        return None
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    if math.isnan(number) or math.isinf(number):
        return None
    return number


def _as_utc_datetime(value):
    """Normaliza um instante para ``datetime`` tz-aware em UTC."""
    ts = pd.to_datetime(value)
    if isinstance(ts, pd.Timestamp):
        dt = ts.to_pydatetime()
    else:  # pragma: no cover - pd.to_datetime escalar devolve Timestamp
        dt = ts
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def _parse_stored_asof(value):
    """Converte um ``as_of`` armazenado para ``datetime`` UTC (I-49).

    ``existing_context_asofs()`` devolve as strings ISO gravadas
    (``...Z``); ``datetime.fromisoformat`` é ~1000× mais rápido que
    ``pd.to_datetime`` por valor — o caminho antigo gastava ~17 s
    só convertendo 20 mil instantes na 2ª chamada de
    ``record_contexts``. A comparação continua no domínio
    datetime, robusta a variações de formato (``Z`` vs ``+00:00``,
    com ou sem microssegundos). Valores que o caminho rápido não
    entende caem no ``_as_utc_datetime`` original; nunca há falha
    silenciosa nem falso "já existe".
    """
    if isinstance(value, datetime):
        dt = value
    elif isinstance(value, str):
        try:
            dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError:
            return _as_utc_datetime(value)
    else:
        return _as_utc_datetime(value)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def _floats_or_none(values) -> list:
    """Converte uma coluna numérica para ``float | None`` (I-49).

    Idêntico a aplicar ``_as_float_or_none`` a cada elemento: após
    ``compute_context_frame`` as colunas são float64 (``NaN``/inf
    viram ``None``). ``float(v)`` sobre ``np.float64`` devolve o
    mesmo valor Python; ``math.isfinite`` cobre ``NaN`` e infinito.
    """
    arr = np.asarray(values, dtype=float)
    return [float(v) if math.isfinite(v) else None for v in arr]


def _as_utc_datetimes(values) -> list:
    """Vetoriza ``_as_utc_datetime`` sobre uma coluna de instantes.

    Mesmo resultado, linha a linha: naive -> UTC, tz-aware ->
    convertido para UTC. ``NaT`` levanta ``ValueError`` (como o
    caminho por linha). Séries sem dtype datetime (objetos
    heterogêneos) caem no caminho por linha original.
    """
    series = pd.to_datetime(values)
    if not pd.api.types.is_datetime64_any_dtype(series.dtype):
        return [_as_utc_datetime(v) for v in values]
    if series.isna().any():
        raise ValueError(
            "timestamp NaT não pode ser convertido para datetime UTC")
    if series.dt.tz is None:
        series = series.dt.tz_localize("UTC")
    else:
        series = series.dt.tz_convert("UTC")
    return list(series.array.to_pydatetime())


def compute_context_frame(df: pd.DataFrame) -> pd.DataFrame:
    """Devolve uma cópia do DataFrame com as colunas de contexto.

    Colunas adicionadas (Anexo A):

    - ``adx14``: ADX(14) via ``indicators.trend.adx``;
    - ``realized_vol_20``: desvio-padrão amostral (ddof=1) dos
      log-retornos ``ln(C_t / C_{t-1})``, janela móvel de 20
      períodos; ``NaN`` com menos de 20 log-retornos;
    - ``volume_ratio``: volume / SMA(volume, 20) via
      ``indicators.volume.volume_ratio``; ``NaN`` quando a SMA é 0
      ou indefinida (nunca infinito);
    - ``regime``: via ``classify_regime`` sobre ``adx14``.

    Função pura: não modifica o DataFrame recebido nem toca em
    banco de dados.
    """
    missing = [c for c in _REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(
            f"colunas obrigatórias ausentes: {', '.join(missing)}")
    frame = df.copy()
    close = pd.to_numeric(frame["close"], errors="coerce")
    logret = np.log(close / close.shift(1))
    frame["adx14"] = adx(frame["high"], frame["low"], close,
                         period=ADX_PERIOD)["adx"]
    frame["realized_vol_20"] = logret.rolling(
        window=VOL_WINDOW).std(ddof=1)
    ratio = volume_ratio(frame["volume"], period=VOL_WINDOW)
    # SMA 0 ou indefinida -> divisão por zero vira infinito ou NaN;
    # o Anexo A, §A.5, exige None (aqui, NaN no frame) e nunca
    # infinito. Volume zero com SMA válida dá razão 0.
    frame["volume_ratio"] = pd.to_numeric(ratio, errors="coerce").where(
        lambda s: np.isfinite(s.to_numpy(dtype=float)))
    frame["regime"] = frame["adx14"].map(classify_regime)
    return frame


def build_contexts(df: pd.DataFrame, symbol: str, timeframe: str,
                   warm_up: int = 250) -> list[MarketContext]:
    """Constrói um ``MarketContext`` por linha após o warm-up.

    Uma linha por linha de ``iloc[warm_up:]``; ``as_of`` é o
    ``timestamp`` da linha (tz-aware UTC), ``warm_up_rows`` é o
    ``warm_up`` informado e ``features_version`` é ``"ctx-v1"``.
    Se ``len(df) <= warm_up``, devolve lista vazia. Levanta
    ``ValueError`` se faltarem colunas obrigatórias.

    Implementação (I-49): o laço por linha com ``iterrows`` +
    ``row[...]`` + ``classify_regime`` + ``_as_float_or_none`` por
    valor foi substituído por extração vetorizada das colunas
    (``to_numpy``/``to_pydatetime``) e um ``zip`` sobre listas
    Python. O ``regime`` é reutilizado da coluna já calculada por
    ``compute_context_frame`` (mesma função, mesmos valores — não
    reclassificado). Os contextos produzidos são IDÊNTICOS aos do
    caminho antigo (teste golden em
    ``tests/test_wave2b_i49_context.py``); só a construção do
    ``MarketContext`` por linha permanece, por ser o contrato.
    """
    if warm_up < 0:
        raise ValueError("warm_up não pode ser negativo")
    frame = compute_context_frame(df)
    sliced = frame.iloc[warm_up:]
    if len(sliced) == 0:
        return []
    as_ofs = _as_utc_datetimes(sliced["timestamp"])
    regimes = sliced["regime"].to_numpy()
    adx14s = _floats_or_none(sliced["adx14"])
    vols = _floats_or_none(sliced["realized_vol_20"])
    ratios = _floats_or_none(sliced["volume_ratio"])
    contexts = []
    append = contexts.append
    for as_of, regime, adx14, vol, ratio in zip(
            as_ofs, regimes, adx14s, vols, ratios):
        append(MarketContext(
            context_id=str(uuid.uuid4()),
            symbol=symbol,
            timeframe=timeframe,
            as_of=as_of,
            regime=regime,
            adx14=adx14,
            realized_vol_20=vol,
            volume_ratio=ratio,
            warm_up_rows=int(warm_up),
            features_version=FEATURES_VERSION,
        ))
    return contexts


def record_contexts(memory, df: pd.DataFrame, symbol: str,
                    timeframe: str,
                    warm_up: int = 250) -> list[str]:
    """Calcula os contextos e grava os novos em ``memory``.

    Instantes já presentes para ``(symbol, timeframe,
    features_version)`` são pulados — a deduplicação é por
    ``(symbol, timeframe, as_of)``, consultando o lookup indexado
    ``memory.existing_context_asofs()`` (I-49; antes, um
    ``fetch_all("contexts")`` varria e materializava a tabela
    inteira, e cada ``as_of`` era convertido com ``pd.to_datetime``
    — ~17 s só de dedup na 2ª chamada com 20 mil linhas).
    Reexecutar com os mesmos dados não duplica nada. Devolve os
    ``context_id`` gravados.
    """
    existing = {_parse_stored_asof(s) for s in
                memory.existing_context_asofs(
                    symbol, timeframe, FEATURES_VERSION)}
    recorded = []
    # Uma só transação para o lote: sem ela, cada append é uma
    # transação com fsync (synchronous=FULL) e 17 mil contextos
    # levariam minutos; com o lote, é um único commit. A transação
    # aninhada é suportada por memory.transaction().
    with memory.transaction():
        for ctx in build_contexts(df, symbol, timeframe, warm_up=warm_up):
            if ctx.as_of in existing:
                continue
            memory.append_context(ctx)
            existing.add(ctx.as_of)
            recorded.append(ctx.context_id)
    return recorded
