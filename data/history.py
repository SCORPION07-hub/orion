"""Histórico ampliado do ORION (Etapa 4).

Objetivo: pelo menos 2 anos de dados por ativo, quando disponíveis,
com fonte, timeframe e período registrados por ativo.

Fontes:
- Cripto: Coinbase com paginação (máx. 300 candles por requisição).
- B3/FIIs: Brapi (range longo) com fallback para Yahoo quando a Brapi
  não libera o ativo (FIIs sem token, por exemplo). A fonte usada
  fica registrada no manifesto de cada ativo.

Timeframe: nunca substituído silenciosamente. Cada arquivo carrega
o timeframe no nome e no manifesto (ex.: BTC_1h, PETR4_1d).

Proventos (FIIs e ações) — decisão registrada:
- Yahoo com `adjusted=True`: usa o preço ajustado (adjclose), que
  ajusta por dividendos e desdobramentos. É o tratamento padrão
  para FIIs: o backtest mede retorno total.
- Brapi: não devolve preço ajustado. O histórico via Brapi é
  "price_only": o backtest mede só o preço e ignora os dividendos.
  Para FIIs isso subestima o retorno total — fica registrado no
  manifesto e no relatório de qualidade.
- Cripto: sem proventos ("n/a").

Qualidade: candles incompletos são descartados (o candle em
formação, ex.: a hora atual ou o dia atual), duplicados, closes
NaN, OHLC inconsistentes e volumes negativos são removidos e
contados. Gaps são reportados, não preenchidos — nunca inventar dado.

Quarentena de volume zero (Q1/I-20, P-39, Wave 2a): candles com
volume 0 não têm descoberta de preço — são EXCLUÍDOS da série
limpa (nunca geram sinal nem entram em backtest) e a exclusão fica
registrada no manifesto (`quarantine`), com os timestamps. Volume
ausente (NaN) é contado à parte e também posto em quarentena pelo
backtest (última linha de defesa). Volume negativo continua sendo
removido como dado inválido.
"""
import hashlib
import json
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pandas as pd

from config.settings import HISTORY_4Y_DIR, HISTORY_DIR
from . import brapi, coinbase, yahoo
from .errors import OrionDataError

MAX_CHUNK_CANDLES = 300
PROVENTOS_NA = "n/a"
PROVENTOS_ADJUSTED = "adjusted"
PROVENTOS_PRICE_ONLY = "price_only"
_ALL_PROVENTOS = (PROVENTOS_NA, PROVENTOS_ADJUSTED, PROVENTOS_PRICE_ONLY)

# Versão do esquema do manifesto persistido por save_history (T1/I-21).
MANIFEST_SCHEMA_VERSION = 2

# Mínimo de janelas walk-forward para decidir (SEL-1, P-17) e o
# warm-up da aritmética E4 (I-54): 4 janelas 1d (250/125) com
# warm-up 250 exigem 1.000 linhas. Nunca afrouxado.
WF_MIN_WINDOWS = 4
WF_WARM_UP_E4 = 250

# Teto da lista de timestamps em quarentena no relatório (a contagem
# é autoritativa; a lista é evidência).
_MAX_QUARANTINE_TIMESTAMPS = 1000

_TIMEFRAME_NAMES = {3600: "1h", 86400: "1d"}

# H1 (P-38, opção A — 10/12/2026): o diretório real do holdout, capturado
# na importação. A guarda de load_history() protege ESTE diretório; um
# diretório mockado (testes do loader, com dados sintéticos em /tmp) não
# é o holdout e não exige sessão (ver docs/FASE3_ETAPA1_H1_ANALISE.md
# §2.2 — TestHistory4YLoader é falso positivo do grep, não leitor).
_HISTORY_4Y_DIR_REAL = Path(HISTORY_4Y_DIR).resolve()


def timeframe_name(granularity_seconds):
    """3600 -> '1h', 86400 -> '1d', outros -> '3600s'."""
    return _TIMEFRAME_NAMES.get(granularity_seconds, f"{granularity_seconds}s")


def fetch_coinbase_history(symbol="BTC", granularity=3600, days=730,
                           end=None, sleep_s=0.2):
    """Histórico cripto via Coinbase, paginado em blocos de 300 candles."""
    end = end or datetime.now(timezone.utc)
    end = pd.to_datetime(end, utc=True).to_pydatetime()
    start = end - timedelta(days=days)
    chunk = timedelta(seconds=MAX_CHUNK_CANDLES * granularity)
    frames = []
    cursor = start
    while cursor < end:
        chunk_end = min(cursor + chunk, end)
        frames.append(coinbase.fetch_ohlcv(
            symbol, granularity=granularity, limit=MAX_CHUNK_CANDLES,
            start=cursor, end=chunk_end))
        cursor = chunk_end
        if cursor < end:
            time.sleep(sleep_s)
    df = pd.concat(frames, ignore_index=True)
    df = df.sort_values("timestamp").drop_duplicates(
        subset=["timestamp"], keep="last").reset_index(drop=True)
    return df


def fetch_b3_history(symbol, range_="2y", interval="1d"):
    """Histórico B3/FII: Brapi primeiro, Yahoo (ajustado) como fallback.

    Retorna (df, fonte_usada, tratamento_proventos).
    """
    symbol = str(symbol).upper()
    try:
        return brapi.fetch_ohlcv(symbol, range_=range_, interval=interval), \
            "brapi", PROVENTOS_PRICE_ONLY
    except OrionDataError:
        # Yahoo exige o sufixo .SA para B3/FIIs.
        yahoo_symbol = symbol if "." in symbol else symbol + ".SA"
        df = yahoo.fetch_ohlcv(yahoo_symbol, range_=range_,
                               interval=interval, adjusted=True)
        return df, "yahoo", PROVENTOS_ADJUSTED


def detect_incomplete_candles(df, granularity_seconds, now=None):
    """Separa o candle em formação (último, se ainda não fechou).

    Retorna (df_completo, n_descartados).
    """
    if df is None or df.empty:
        return df, 0
    now = now or datetime.now(timezone.utc)
    now = pd.to_datetime(now, utc=True)
    last = pd.to_datetime(df["timestamp"].max(), utc=True)
    if last + pd.Timedelta(seconds=granularity_seconds) > now:
        return df[df["timestamp"] < last].reset_index(drop=True), 1
    return df, 0


def _gap_threshold_seconds(granularity_seconds, market):
    # Diário de B3/FII: sexta -> segunda são 3 dias, normal.
    if granularity_seconds == 86400 and market in ("stock", "fii"):
        return int(3.5 * 86400)
    return int(1.5 * granularity_seconds)


def _missing_in_gap(gap_start, gap_end, granularity_seconds, market):
    if granularity_seconds == 86400 and market in ("stock", "fii"):
        days = pd.bdate_range(gap_start + pd.Timedelta(days=1),
                              gap_end - pd.Timedelta(days=1))
        return len(days)
    diff = (gap_end - gap_start).total_seconds()
    return max(0, round(diff / granularity_seconds) - 1)


def validate_history(df, granularity_seconds, market="crypto"):
    """Relatório de qualidade dos dados (não altera o DataFrame)."""
    quality = {
        "rows_raw": int(len(df)) if df is not None else 0,
        "dropped_duplicates": 0,
        "dropped_nan_close": 0,
        "dropped_invalid_ohlc": 0,
        "dropped_negative_volume": 0,
        "dropped_zero_volume": 0,
        "zero_volume_timestamps": [],
        "missing_volume": 0,
        "dropped_incomplete": 0,
        "n_gaps": 0,
        "missing_periods": 0,
        "gaps": [],
        "period_start": None,
        "period_end": None,
    }
    if df is None or df.empty:
        return quality
    ts = pd.to_datetime(df["timestamp"], utc=True)
    quality["dropped_duplicates"] = int(ts.duplicated().sum())
    closes = pd.to_numeric(df["close"], errors="coerce")
    quality["dropped_nan_close"] = int(closes.isna().sum())
    ohlc = df[["open", "high", "low", "close"]].apply(
        pd.to_numeric, errors="coerce")
    has_close = ~closes.isna()
    bad_ohlc = has_close & (
        ohlc[["open", "high", "low", "close"]].isna().any(axis=1)
        | (ohlc["high"] < ohlc[["open", "close"]].max(axis=1))
        | (ohlc["low"] > ohlc[["open", "close"]].min(axis=1))
        | (ohlc["high"] < ohlc["low"])
    )
    quality["dropped_invalid_ohlc"] = int(bad_ohlc.sum())
    volumes = pd.to_numeric(df["volume"], errors="coerce")
    quality["dropped_negative_volume"] = int((volumes < 0).sum())
    quality["dropped_zero_volume"] = int((volumes == 0).sum())
    quality["zero_volume_timestamps"] = [
        pd.to_datetime(t, utc=True).isoformat()
        for t in df.loc[volumes == 0, "timestamp"]
    ][:_MAX_QUARANTINE_TIMESTAMPS]
    quality["missing_volume"] = int(volumes.isna().sum())
    quality["period_start"] = ts.min().isoformat()
    quality["period_end"] = ts.max().isoformat()

    clean_ts = ts.sort_values().drop_duplicates()
    threshold = _gap_threshold_seconds(granularity_seconds, market)
    gaps = []
    prev = None
    for current in clean_ts:
        if prev is not None:
            diff = (current - prev).total_seconds()
            if diff > threshold:
                missing = _missing_in_gap(prev, current,
                                          granularity_seconds, market)
                gaps.append({
                    "start": prev.isoformat(), "end": current.isoformat(),
                    "missing": int(missing),
                })
        prev = current
    quality["n_gaps"] = len(gaps)
    quality["missing_periods"] = sum(g["missing"] for g in gaps)
    quality["gaps"] = gaps[:10]
    return quality


def clean_history(df, granularity_seconds, market="crypto", now=None):
    """Limpa o histórico e devolve (df_limpo, relatório_de_qualidade)."""
    quality = validate_history(df, granularity_seconds, market)
    if df is None or df.empty:
        return df, quality
    out = df.copy()
    out["timestamp"] = pd.to_datetime(out["timestamp"], utc=True)
    out = out.sort_values("timestamp").drop_duplicates(
        subset=["timestamp"], keep="last")
    out = out.dropna(subset=["close"])
    ohlc = out[["open", "high", "low", "close"]].apply(
        pd.to_numeric, errors="coerce")
    bad_ohlc = (
        ohlc.isna().any(axis=1)
        | (ohlc["high"] < ohlc[["open", "close"]].max(axis=1))
        | (ohlc["low"] > ohlc[["open", "close"]].min(axis=1))
        | (ohlc["high"] < ohlc["low"])
    )
    out = out[~bad_ohlc]
    volumes = pd.to_numeric(out["volume"], errors="coerce")
    out = out[~(volumes < 0)]
    # Q1/P-39 — quarentena: volume 0 é excluído da série limpa e a
    # exclusão fica registrada (timestamps) no relatório e no
    # manifesto. Volume ausente (NaN) é contado à parte e fica na
    # série — o backtest o põe em quarentena na execução.
    volumes = pd.to_numeric(out["volume"], errors="coerce")
    zero_mask = volumes == 0
    quality["quarantine"] = {
        "zero_volume": {
            "n": int(zero_mask.sum()),
            "timestamps": [
                pd.to_datetime(t, utc=True).isoformat()
                for t in out.loc[zero_mask, "timestamp"]
            ][:_MAX_QUARANTINE_TIMESTAMPS],
        },
        "missing_volume": {"n": int(volumes.isna().sum())},
    }
    out = out[~zero_mask]
    out, n_incomplete = detect_incomplete_candles(
        out, granularity_seconds, now=now)
    quality["dropped_incomplete"] = int(n_incomplete)
    out = out.reset_index(drop=True)
    quality["rows_clean"] = int(len(out))
    if len(out):
        quality["period_start"] = pd.to_datetime(
            out["timestamp"].min(), utc=True).isoformat()
        quality["period_end"] = pd.to_datetime(
            out["timestamp"].max(), utc=True).isoformat()
    return out, quality


def _history_dir(period):
    """Diretório do período: '2y' (padrão, existente) ou '4y' (EXP-1)."""
    if period == "2y":
        return HISTORY_DIR
    if period == "4y":
        return HISTORY_4Y_DIR
    raise ValueError("period deve ser '2y' ou '4y'")


def save_history(df, source, symbol, timeframe, quality, proventos,
                 granularity_seconds=None, period="2y"):
    """Salva CSV + manifesto JSON em storage/history/<fonte>/.

    period='4y' salva em storage/history_4y/<fonte>/ (EXP-1) — os
    arquivos de 2 anos nunca são apagados nem sobrescritos.
    """
    if df is None or df.empty:
        raise ValueError("DataFrame vazio — nada para salvar")
    dest_dir = _history_dir(period) / str(source).lower()
    dest_dir.mkdir(parents=True, exist_ok=True)
    safe = str(symbol).upper().replace("-", "_").replace(".", "_")
    base = f"{safe}_{timeframe}"
    csv_path = dest_dir / f"{base}.csv"
    manifest_path = dest_dir / f"{base}.json"
    df.to_csv(csv_path, index=False)
    quarantine = quality.get("quarantine") or {
        "zero_volume": {"n": 0, "timestamps": []},
        "missing_volume": {"n": 0},
    }
    manifest = {
        "manifest_schema_version": MANIFEST_SCHEMA_VERSION,
        "symbol": str(symbol).upper(),
        "source": str(source),
        "timeframe": str(timeframe),
        "granularity_seconds": granularity_seconds,
        "period_start": quality.get("period_start"),
        "period_end": quality.get("period_end"),
        "rows": int(len(df)),
        "collected_at": datetime.now(timezone.utc).isoformat(),
        "proventos": proventos,
        "proventos_note": {
            PROVENTOS_NA: "Cripto: sem proventos.",
            PROVENTOS_ADJUSTED: "Preço ajustado por dividendos e "
                                "desdobramentos (Yahoo adjclose). "
                                "Backtest mede retorno total.",
            PROVENTOS_PRICE_ONLY: "Preço bruto, sem ajuste por "
                                  "proventos (Brapi não devolve "
                                  "ajustado). Backtest mede só o preço; "
                                  "dividendos de FIIs/ações excluídos.",
        }[proventos],
        # T1/I-21 — proveniência: origem única por arquivo + horário
        # (timestamp UTC) em cada linha do CSV + hash do arquivo, para
        # reconstruir exatamente quais dados geraram uma avaliação.
        "quotes": {
            "origin_source": str(source),
            "timestamp_column": "timestamp",
            "count": int(len(df)),
            "note": "origem única por arquivo; cada linha do CSV "
                    "carrega o horário UTC da cotação (timestamp).",
        },
        "data_sha256": hashlib.sha256(csv_path.read_bytes()).hexdigest(),
        # Q1/P-39 — quarentena de volume zero registrada no manifesto.
        "quarantine": quarantine,
        # P-40 — séries com tratamentos de proventos diferentes são
        # incomparáveis; o lab recusa a comparação (ver
        # check_manifests_comparable).
        "comparability": {
            "proventos": proventos,
            "incomparable_with_proventos": [
                p for p in _ALL_PROVENTOS if p != proventos],
        },
        # I-54/E4 — quantas janelas walk-forward a série suporta.
        "walkforward": _walkforward_block(str(timeframe), int(len(df))),
        "quality": quality,
        "file": f"{base}.csv",
    }
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return csv_path, manifest_path


def manifest_fingerprint(manifest):
    """Impressão canônica do manifesto: sha256 do JSON ordenado.

    Dois manifestos com o mesmo conteúdo têm a mesma impressão; mudar
    qualquer campo (fonte, linhas, proventos, quarentena) muda a
    impressão. É o que o backtest ecoa no resultado (T1/I-21).
    """
    canonical = json.dumps(manifest, sort_keys=True,
                           separators=(",", ":"), default=str)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def check_manifests_comparable(manifest_a, manifest_b):
    """Recusa (P-40) comparar séries com tratamentos diferentes.

    Levanta ValueError quando símbolo, timeframe ou tratamento de
    proventos divergem — séries assim são incomparáveis e o lab
    recusa a comparação. Devolve True quando comparáveis. A
    divergência entre FONTES é outro cheque (U05/P-41), não este.
    """
    a, b = dict(manifest_a or {}), dict(manifest_b or {})
    if a.get("symbol") != b.get("symbol"):
        raise ValueError(
            "manifestos de símbolos diferentes não são comparáveis: "
            f"{a.get('symbol')!r} x {b.get('symbol')!r}")
    if a.get("timeframe") != b.get("timeframe"):
        raise ValueError(
            "manifestos de timeframes diferentes não são comparáveis: "
            f"{a.get('timeframe')!r} x {b.get('timeframe')!r}")
    if a.get("proventos") != b.get("proventos"):
        raise ValueError(
            "manifestos com tratamentos de proventos diferentes não são "
            f"comparáveis: {a.get('proventos')!r} x {b.get('proventos')!r} "
            "(P-40: ajustado x preço bruto medem retornos diferentes)")
    return True


def _wf_sizes(timeframe):
    """Tamanhos congelados de WF (fonte única: strategies.walkforward,
    P-22). Import tardio: data/ não importa strategies no carregamento.
    """
    from strategies.walkforward import rows_needed_for_windows, wf_sizes_for
    return rows_needed_for_windows, wf_sizes_for


def walkforward_rows_needed(n_windows, timeframe, warm_up=WF_WARM_UP_E4):
    """Linhas para n janelas walk-forward completas (E4/I-54)."""
    rows_needed_for_windows, wf_sizes_for = _wf_sizes(timeframe)
    train_size, test_size = wf_sizes_for(timeframe)
    return rows_needed_for_windows(n_windows, train_size, test_size,
                                   warm_up=warm_up)


def walkforward_windows_available(n_rows, timeframe,
                                  warm_up=WF_WARM_UP_E4):
    """Quantas janelas walk-forward completas a série suporta."""
    rows_needed_for_windows, wf_sizes_for = _wf_sizes(timeframe)
    train_size, test_size = wf_sizes_for(timeframe)
    n = int(n_rows) - int(warm_up)
    if n < train_size + test_size:
        return 0
    windows = 0
    while rows_needed_for_windows(windows + 1, train_size, test_size,
                                  warm_up=warm_up) <= int(n_rows):
        windows += 1
    return windows


def require_walkforward_windows(n_rows, timeframe, min_windows=WF_MIN_WINDOWS,
                                warm_up=WF_WARM_UP_E4, symbol=None):
    """Fail-closed (I-54/E4): recusa quando a série não dá o mínimo.

    Devolve o nº de janelas quando >= min_windows; senão levanta
    ValueError explícito com os números medidos. O mínimo NUNCA é
    afrouxado — uma série curta não vira "avaliável" por mudar o
    critério (regra anti-mascaramento).
    """
    available = walkforward_windows_available(n_rows, timeframe,
                                              warm_up=warm_up)
    if available < min_windows:
        needed = walkforward_rows_needed(min_windows, timeframe,
                                         warm_up=warm_up)
        label = f"{symbol} " if symbol else ""
        raise ValueError(
            f"walk-forward recusado: {label}{timeframe} tem {int(n_rows)} "
            f"linhas e suporta {available} janela(s), mas o mínimo é "
            f"{min_windows} janelas (SEL-1/P-17) — precisaria de "
            f"{needed} linhas (warm-up {warm_up}). Série curta demais "
            "para decidir; o mínimo não é afrouxado (I-54/E4)")
    return available


def _walkforward_block(timeframe, n_rows):
    """Bloco 'walkforward' do manifesto (I-54): viabilidade medida."""
    try:
        _, wf_sizes_for = _wf_sizes(timeframe)
        train_size, test_size = wf_sizes_for(timeframe)
    except ValueError:
        return {"timeframe": str(timeframe), "windows_available": None,
                "meets_min_windows": False,
                "reason": "sem tamanhos de walk-forward congelados "
                          f"para o timeframe {timeframe!r}"}
    available = walkforward_windows_available(n_rows, timeframe)
    return {
        "timeframe": str(timeframe),
        "train_size": train_size,
        "test_size": test_size,
        "warm_up": WF_WARM_UP_E4,
        "rows_needed_for_4_windows": walkforward_rows_needed(
            WF_MIN_WINDOWS, timeframe),
        "windows_available": available,
        "meets_min_windows": available >= WF_MIN_WINDOWS,
    }


def _require_holdout_session(session, symbol, timeframe, dest_dir):
    """Guarda H1 (P-38): leitura de ``period="4y"`` só no caminho guardado.

    - Sessão fornecida: sempre validada (mesmo em diretório mockado) —
      precisa ser uma ``HoldoutSession`` de ``open_holdout`` para a
      série pedida (símbolo/timeframe).
    - Sem sessão: recusada (``ValueError``) quando o destino é o
      diretório real do holdout (``storage/history_4y/``). Diretório
      mockado (testes do loader, dados sintéticos) não é o holdout e
      não exige sessão.
    """
    if session is not None:
        from core.governance import session_covers
        if not session_covers(session, symbol, timeframe):
            raise ValueError(
                "sessão do holdout não cobre a série pedida: "
                f"{symbol}/{timeframe} — a sessão vale só para o "
                "candidato declarado em open_holdout (H1/P-38)")
        return
    try:
        sob_holdout_real = Path(dest_dir).resolve().is_relative_to(
            _HISTORY_4Y_DIR_REAL)
    except ValueError:
        sob_holdout_real = False
    if sob_holdout_real:
        raise ValueError(
            "leitura do holdout recusada sem sessão: "
            "load_history(period='4y') exige uma HoldoutSession "
            "emitida por core.governance.open_holdout (H1/P-38, "
            "cargas passadas validadas como fato consumado, "
            "repetição proibida)")


def load_history(source, symbol, timeframe, period="2y", session=None):
    """Carrega CSV + manifesto do histórico. Retorna (df, manifesto).

    period='4y' lê de storage/history_4y/<fonte>/ (EXP-1) — e, desde
    H1/P-38, SÓ com ``session`` (HoldoutSession de open_holdout); sem
    sessão, levanta ValueError antes de tocar nos arquivos.

    I-23 (Wave 3/4): a carga VERIFICA o ``data_sha256`` do manifesto
    contra os bytes do CSV — falha fechada em divergência
    (``ValueError``). Manifesto sem o hash também é recusado (não
    verificável). Sem arquivo de manifesto, a carga segue como antes
    (manifesto ``{}``) — compatibilidade legada, sem hash a verificar.
    """
    safe = str(symbol).upper().replace("-", "_").replace(".", "_")
    base = f"{safe}_{timeframe}"
    dest_dir = _history_dir(period) / str(source).lower()
    if period == "4y":
        _require_holdout_session(session, symbol, timeframe, dest_dir)
    csv_path = dest_dir / f"{base}.csv"
    manifest_path = dest_dir / f"{base}.json"
    if not csv_path.exists():
        raise FileNotFoundError(f"Histórico não encontrado: {csv_path}")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) \
        if manifest_path.exists() else {}
    if manifest:
        expected = manifest.get("data_sha256")
        if not expected:
            raise ValueError(
                "manifesto sem data_sha256 — carga recusada: "
                f"{manifest_path} não permite verificar a "
                f"integridade de {csv_path} (I-23)")
        actual = hashlib.sha256(csv_path.read_bytes()).hexdigest()
        if actual != expected:
            raise ValueError(
                "hash do histórico divergente — carga recusada: "
                f"{csv_path} tem sha256 {actual[:16]}…, mas o "
                f"manifesto {manifest_path} registra "
                f"{str(expected)[:16]}… (I-23: CSV adulterado ou "
                "manifesto desatualizado)")
    df = pd.read_csv(csv_path, parse_dates=["timestamp"])
    df["timestamp"] = pd.to_datetime(df["timestamp"], utc=True)
    return df, manifest
