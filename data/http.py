"""HTTP com retry para as fontes do ORION (Etapa 2).

Regras: 429 espera e tenta de novo (até 3 vezes, backoff 1s/2s/4s);
5xx e erro de rede também tentam de novo; depois disso, desiste
com SourceUnavailable / RateLimited. Nada de loop infinito.
"""
import time

import requests

from .errors import RateLimited, SourceUnavailable

HEADERS = {"User-Agent": "ORION/1.0 (+https://muse.ai)"}


def get(url, params=None, headers=None, timeout=15, max_retries=3):
    """GET com retry. Retorna requests.Response ou levanta erro."""
    merged = dict(HEADERS)
    if headers:
        merged.update(headers)
    last_exc = None
    for attempt in range(max_retries):
        try:
            resp = requests.get(url, params=params, headers=merged, timeout=timeout)
        except requests.RequestException as exc:
            last_exc = exc
            if attempt < max_retries - 1:
                time.sleep(2 ** attempt)
                continue
            raise SourceUnavailable(f"Falha de rede em {url}: {exc}") from exc
        if resp.status_code == 429:
            if attempt < max_retries - 1:
                time.sleep(2 ** attempt)
                continue
            raise RateLimited(f"Rate limit (429) em {url}")
        if 500 <= resp.status_code < 600:
            if attempt < max_retries - 1:
                time.sleep(2 ** attempt)
                continue
            raise SourceUnavailable(f"Fonte fora do ar ({resp.status_code}) em {url}")
        return resp
    raise SourceUnavailable(f"Falha em {url}: {last_exc}")
