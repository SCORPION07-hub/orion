"""Fontes de candles M1 do sistema (Fase 6).

Contrato único: ``fetch_candles(symbol, limit) -> list[Candle]`` em
ordem cronológica e ``health() -> dict``. Toda candle carrega
``source`` identificável (``coinbase``, ``fixture:<arquivo>``,
``sintetico:seed=<n>``) para que origem nunca seja confundida — dado
sintético ou de fixture jamais se passa por mercado atual.

``CoinbaseM1Source`` usa a API pública da Coinbase (sem chave, sem
Binance, sem CCXT) e aplica as lições da Fase 5:
- cache-bust em toda requisição (CDN com max-age=300 servia candles
  jovens incompletos/placeholder);
- só devolve candles FECHADOS e ASSENTADOS
  (``ts + 60 + settle_seconds <= agora``);
- retry com backoff exponencial em 429/5xx/timeout; falha definitiva
  levanta ``SourceError`` tipado — nunca devolve dado fabricado nem
  lista vazia disfarçada de sucesso quando a API falhou.

O transporte HTTP é injetável (``transport(url, params, timeout)`` ->
objeto com ``status_code`` e ``json()``) para testes com mock rotulado,
sem rede. O padrão usa ``requests.Session`` (keep-alive).
"""
from __future__ import annotations

import csv
import json
import math
import random
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Protocol, runtime_checkable

from binary.types import Candle

COINBASE_BASE_URL = "https://api.exchange.coinbase.com"
_MAX_POR_REQUISICAO = 300  # limite da API pública da Coinbase
_BASES_CRIPTO = {"BTC", "ETH"}


class SourceError(Exception):
    """Falha tipada de fonte de dados (rede, formato, símbolo)."""


@runtime_checkable
class CandleSource(Protocol):
    """Protocolo de fonte de candles M1."""

    def fetch_candles(self, symbol: str, limit: int) -> list[Candle]:
        ...

    def health(self) -> dict:
        ...


def normalize_symbol(symbol: str) -> str:
    """Normaliza símbolo: ``ETH`` <-> ``ETH-USD``, ``eth/usd`` idem.

    Só bases cripto conhecidas ganham o sufixo ``-USD``; símbolos de
    outro mercado (ex.: ``PETR4``) passam intactos em maiúsculas —
    inventar sufixo misturaria mercados.
    """
    simbolo = str(symbol or "").strip().upper().replace("/", "-")
    if not simbolo:
        raise SourceError("símbolo vazio")
    if "-" not in simbolo and simbolo in _BASES_CRIPTO:
        simbolo = f"{simbolo}-USD"
    return simbolo


def _validar_limit(limit) -> int:
    if isinstance(limit, bool) or not isinstance(limit, int) or limit < 1:
        raise SourceError(f"limit deve ser inteiro >= 1: {limit!r}")
    return limit


# ------------------------------------------------------------------ Coinbase
class CoinbaseM1Source:
    """Candles M1 da Coinbase (API pública, sem chave), só assentados."""

    nome = "coinbase"

    def __init__(self, settle_seconds: int = 180, transport=None,
                 now_fn=None, max_retries: int = 3,
                 backoff_base_seconds: float = 0.5, sleep_fn=None,
                 timeout_seconds: float = 10.0,
                 base_url: str = COINBASE_BASE_URL):
        if settle_seconds < 0:
            raise ValueError("settle_seconds deve ser >= 0")
        self.settle_seconds = int(settle_seconds)
        self._transport = transport
        self._session = None
        self._now_fn = now_fn or time.time
        self.max_retries = int(max_retries)
        self.backoff_base_seconds = float(backoff_base_seconds)
        self._sleep = sleep_fn or time.sleep
        self.timeout_seconds = float(timeout_seconds)
        self.base_url = base_url.rstrip("/")
        self._ultimo_erro = None
        self._ultima_busca_ts = None
        self._ultimo_sucesso_ts = None
        self._n_ultima_busca = None
        self._ultimo_simbolo = None

    # -------------------------------------------------------------- transporte
    def _get(self, url, params):
        if self._transport is not None:
            return self._transport(url, params, self.timeout_seconds)
        if self._session is None:
            import requests
            self._session = requests.Session()
        return self._session.get(url, params=params,
                                 timeout=self.timeout_seconds)

    def _get_com_retry(self, url, params):
        """GET com retry/backoff em 429, 5xx e timeout/conexão."""
        ultimo_erro = None
        for tentativa in range(self.max_retries + 1):
            try:
                resp = self._get(url, params)
            except Exception as exc:  # timeout/conexão do transporte
                nome = type(exc).__name__
                if nome not in ("Timeout", "ConnectTimeout", "ReadTimeout",
                                "ConnectionError", "TimeoutError",
                                "ConnectionResetError"):
                    raise SourceError(
                        f"falha de transporte Coinbase: {nome}: {exc}"
                    ) from exc
                ultimo_erro = f"{nome}: {exc}"
                resp = None
            if resp is not None:
                status = int(getattr(resp, "status_code", 0) or 0)
                if status == 200:
                    return resp
                if status == 404:
                    raise SourceError(
                        f"produto não encontrado na Coinbase: {url}")
                if status != 429 and status < 500:
                    raise SourceError(
                        f"Coinbase respondeu HTTP {status} (sem retry)")
                ultimo_erro = f"HTTP {status}"
                espera = self._retry_after(resp)
            else:
                espera = None
            if tentativa < self.max_retries:
                atraso = espera if espera is not None else \
                    self.backoff_base_seconds * (2 ** tentativa)
                self._sleep(min(atraso, 30.0))
        raise SourceError(
            f"Coinbase indisponível após {self.max_retries + 1} "
            f"tentativas: {ultimo_erro}")

    @staticmethod
    def _retry_after(resp):
        headers = getattr(resp, "headers", None) or {}
        try:
            valor = headers.get("Retry-After") or headers.get("retry-after")
            return float(valor) if valor is not None else None
        except (TypeError, ValueError):
            return None

    # -------------------------------------------------------------- busca
    def fetch_candles(self, symbol: str, limit: int) -> list[Candle]:
        limit = _validar_limit(limit)
        produto = normalize_symbol(symbol)
        agora = float(self._now_fn())
        self._ultima_busca_ts = agora
        self._ultimo_simbolo = produto
        try:
            candles = self._buscar(produto, limit, agora)
        except SourceError as exc:
            self._ultimo_erro = str(exc)
            raise
        self._ultimo_erro = None
        self._ultimo_sucesso_ts = agora
        self._n_ultima_busca = len(candles)
        return candles

    def _buscar(self, produto, limit, agora):
        # Janelas de até 300 candles, da mais recente para trás, até
        # juntar `limit` candles assentados (a API devolve no máx. 300
        # por requisição). Pedimos folga p/ os jovens descartados.
        por_ts: dict[int, Candle] = {}
        fim = int(agora)
        # Teto de janelas: evita laço infinito se a API devolver lixo.
        max_janelas = limit // _MAX_POR_REQUISICAO + 3
        for _ in range(max_janelas):
            inicio = fim - _MAX_POR_REQUISICAO * 60
            params = {
                "granularity": 60,
                "start": _iso(inicio),
                "end": _iso(fim),
                # Cache-bust: sem ele a CDN devolve candles jovens
                # incompletos (max-age=300), lição da Fase 5.
                "_cb": int(agora * 1000),
            }
            resp = self._get_com_retry(
                f"{self.base_url}/products/{produto}/candles", params)
            linhas = self._parse_resposta(resp, produto)
            if not linhas:
                break
            antes = len(por_ts)
            for candle in linhas:
                por_ts[candle.ts] = candle
            assentados = [c for c in por_ts.values()
                          if c.ts + 60 + self.settle_seconds <= agora]
            if len(assentados) >= limit:
                break
            if len(por_ts) == antes:
                break  # janela não trouxe nada novo; não insistir
            # Próxima janela termina no candle mais antigo já visto
            # (a janela pedida é desalinhada do minuto; ancorar no
            # início pedido pularia candles entre janelas).
            fim = min(por_ts)
        assentados = sorted(
            (c for c in por_ts.values()
             if c.ts + 60 + self.settle_seconds <= agora),
            key=lambda c: c.ts)
        if not assentados:
            raise SourceError(
                f"Coinbase não devolveu candles assentados de {produto} "
                f"(settle={self.settle_seconds}s)")
        return assentados[-limit:]

    @staticmethod
    def _parse_resposta(resp, produto):
        try:
            dados = resp.json()
        except Exception as exc:
            raise SourceError(
                f"resposta da Coinbase não é JSON: {exc}") from exc
        if not isinstance(dados, list):
            raise SourceError(
                f"resposta da Coinbase inesperada: {type(dados).__name__}")
        candles = []
        for linha in dados:
            # Coinbase: [time, low, high, open, close, volume]
            try:
                ts, low, high, open_, close, volume = linha
                candle = Candle(
                    symbol=produto, ts=int(ts), open=float(open_),
                    high=float(high), low=float(low), close=float(close),
                    volume=float(volume), source="coinbase")
            except (TypeError, ValueError) as exc:
                raise SourceError(
                    f"candle malformado da Coinbase: {linha!r}") from exc
            if not all(math.isfinite(v) for v in (
                    candle.open, candle.high, candle.low, candle.close,
                    candle.volume)):
                raise SourceError(
                    f"candle não finito da Coinbase em ts={candle.ts}")
            candles.append(candle)
        return candles

    def health(self) -> dict:
        return {
            "fonte": self.nome,
            "ok": self._ultimo_erro is None,
            "ultimo_erro": self._ultimo_erro,
            "ultima_busca_ts": self._ultima_busca_ts,
            "ultimo_sucesso_ts": self._ultimo_sucesso_ts,
            "n_candles_ultima_busca": self._n_ultima_busca,
            "simbolo": self._ultimo_simbolo,
            "settle_seconds": self.settle_seconds,
        }


def _iso(epoch: int) -> str:
    return datetime.fromtimestamp(epoch, tz=timezone.utc).strftime(
        "%Y-%m-%dT%H:%M:%SZ")


# ------------------------------------------------------------------ Fixture
class FixtureSource:
    """Candles rotulados de arquivo CSV/JSON (histórico/fixture).

    CSV: cabeçalho com ``ts`` (epoch) ou ``timestamp`` (epoch ou ISO),
    ``open,high,low,close,volume`` e opcionalmente ``symbol``.
    JSON: lista de objetos com essas chaves, ou ``{"candles": [...]}``.
    A origem é sempre re-rotulada ``fixture:<arquivo>`` — arquivo nunca
    se passa por mercado atual, mesmo que traga coluna ``source``.
    """

    nome = "fixture"

    def __init__(self, path, symbol: str | None = None):
        self.path = Path(path)
        self.symbol = normalize_symbol(symbol) if symbol else None
        self._candles = None
        self._ultimo_erro = None

    def _carregar(self):
        if self._candles is not None:
            return self._candles
        if not self.path.exists():
            raise SourceError(f"fixture não encontrada: {self.path}")
        rotulo = f"fixture:{self.path.name}"
        try:
            if self.path.suffix.lower() == ".json":
                dados = json.loads(self.path.read_text(encoding="utf-8"))
                linhas = dados.get("candles", []) if isinstance(dados, dict) \
                    else dados
            else:
                with self.path.open(newline="", encoding="utf-8") as fh:
                    linhas = list(csv.DictReader(fh))
        except (OSError, ValueError, csv.Error) as exc:
            raise SourceError(f"fixture ilegível {self.path}: {exc}") from exc
        candles = []
        for i, linha in enumerate(linhas or []):
            try:
                candles.append(self._parse_linha(linha, rotulo))
            except (KeyError, TypeError, ValueError) as exc:
                raise SourceError(
                    f"fixture {self.path} linha {i} malformada: {exc}"
                ) from exc
        if not candles:
            raise SourceError(f"fixture vazia: {self.path}")
        candles.sort(key=lambda c: c.ts)
        self._candles = candles
        return candles

    def _parse_linha(self, linha, rotulo):
        bruto_ts = linha.get("ts", linha.get("timestamp"))
        if bruto_ts is None:
            raise KeyError("ts/timestamp ausente")
        ts = _parse_ts(bruto_ts)
        simbolo_linha = linha.get("symbol") or self.symbol or "ETH-USD"
        return Candle(
            symbol=normalize_symbol(str(simbolo_linha)), ts=ts,
            open=float(linha["open"]), high=float(linha["high"]),
            low=float(linha["low"]), close=float(linha["close"]),
            volume=float(linha.get("volume") or 0.0), source=rotulo)

    def fetch_candles(self, symbol: str, limit: int) -> list[Candle]:
        limit = _validar_limit(limit)
        try:
            candles = self._carregar()
        except SourceError as exc:
            self._ultimo_erro = str(exc)
            raise
        pedido = normalize_symbol(symbol) if symbol else None
        simbolos = {c.symbol for c in candles}
        if pedido and simbolos != {pedido}:
            erro = (f"fixture {self.path.name} é de {sorted(simbolos)}, "
                    f"não de {pedido}: recusado p/ não misturar símbolos")
            self._ultimo_erro = erro
            raise SourceError(erro)
        self._ultimo_erro = None
        return list(candles[-limit:])

    def health(self) -> dict:
        n = None
        if self._candles is not None:
            n = len(self._candles)
        return {
            "fonte": self.nome,
            "ok": self._ultimo_erro is None and self.path.exists(),
            "ultimo_erro": self._ultimo_erro,
            "arquivo": str(self.path),
            "n_candles": n,
            "simbolo": self.symbol,
        }


def _parse_ts(valor) -> int:
    if isinstance(valor, (int, float)) and not isinstance(valor, bool):
        return int(valor)
    texto = str(valor).strip()
    try:
        return int(float(texto))
    except ValueError:
        pass
    dt = datetime.fromisoformat(texto.replace("Z", "+00:00"))
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return int(dt.timestamp())


# ------------------------------------------------------------------ Sintética
class SyntheticSource:
    """Série sintética determinística (passeio aleatório com seed).

    Rotulada ``sintetico:seed=<n>`` em toda candle. Serve para testes,
    demonstração do painel e simulação de encanamento — NUNCA é
    evidência de mercado nem de rentabilidade.
    """

    nome = "sintetico"

    def __init__(self, seed: int = 42, n: int = 1000,
                 start_ts: int = 1700000100, start_price: float = 100.0,
                 symbol: str = "ETH-USD", volatilidade: float = 0.001,
                 drift: float = 0.0):
        if n < 1:
            raise ValueError("n deve ser >= 1")
        if start_price <= 0:
            raise ValueError("start_price deve ser > 0")
        self.seed = int(seed)
        self.n = int(n)
        self.start_ts = int(start_ts)
        self.start_price = float(start_price)
        self.symbol = normalize_symbol(symbol)
        self.volatilidade = float(volatilidade)
        self.drift = float(drift)
        self._candles = None

    def _gerar(self):
        if self._candles is not None:
            return self._candles
        rng = random.Random(self.seed)
        rotulo = f"sintetico:seed={self.seed}"
        candles = []
        preco = self.start_price
        for i in range(self.n):
            open_ = preco
            retorno = rng.gauss(self.drift, self.volatilidade)
            close = open_ * math.exp(retorno)
            amplitude = abs(rng.gauss(0.0, self.volatilidade / 2))
            high = max(open_, close) * (1.0 + amplitude)
            low = min(open_, close) * (1.0 - amplitude)
            volume = 10.0 + rng.random() * 90.0
            candles.append(Candle(
                symbol=self.symbol, ts=self.start_ts + i * 60,
                open=open_, high=high, low=low, close=close,
                volume=volume, source=rotulo))
            preco = close
        self._candles = candles
        return candles

    def fetch_candles(self, symbol: str, limit: int) -> list[Candle]:
        limit = _validar_limit(limit)
        if symbol and normalize_symbol(symbol) != self.symbol:
            raise SourceError(
                f"fonte sintética é de {self.symbol}, não de {symbol}")
        return list(self._gerar()[-limit:])

    def health(self) -> dict:
        return {
            "fonte": self.nome,
            "ok": True,
            "ultimo_erro": None,
            "seed": self.seed,
            "n_candles": self.n,
            "simbolo": self.symbol,
            "sintetico": True,
        }
