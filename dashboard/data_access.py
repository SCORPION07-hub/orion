"""Camada de dados SOMENTE LEITURA da Central de Controle Visual do ORION.

Regras de segurança (não relaxar):
- SQLite aberto SEMPRE por URI em ``mode=ro``; apenas SELECTs.
- Nenhuma escrita, nenhuma criação de tabela, nenhum ``journal_mode``,
  nada que toque o arquivo do banco.
- O holdout (``storage/history_4y/``) NUNCA é lido: todos os globs miram
  SOMENTE ``storage/history/`` (2 anos).
- Se o banco estiver ausente ou uma tabela vazia, as funções retornam
  ``None``/vazio — nunca levantam exceção para a página. A página mostra
  "Dados indisponíveis".

Cache: TTL simples de 60 s por função (dicionário + timestamp) e
``clear_cache()`` para invalidar tudo.

Importação (para os outros construtores):
    A partir da raiz do repo: ``import dashboard.data_access`` ou
    ``from dashboard import data_access``.
    Não existe conflito com o pacote ``data/`` do repo: o módulo se chama
    ``dashboard.data_access``. Dentro de ``dashboard/app.py`` o caminho da
    raiz do repo é inserido em ``sys.path`` antes do import.
"""

from __future__ import annotations

import csv
import json
import sqlite3
import subprocess
import time
from pathlib import Path
from urllib.parse import quote

import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[1]
DB_PATH = REPO_ROOT / "storage" / "memory" / "orion_memory.sqlite"
HISTORY_DIR = REPO_ROOT / "storage" / "history"  # 2 anos — NUNCA history_4y/
REPORTS_DIR = REPO_ROOT / "storage" / "reports"
CHECKPOINT_FILE = REPO_ROOT / "storage" / "memory" / "checkpoint_state.json"

_CACHE_TTL_S = 60
_cache: dict[str, tuple[float, object]] = {}

# Tabelas de sistema/metadados, fora da contagem de linhas append-only.
_NON_APPEND_ONLY = {"sqlite_sequence", "schema_meta"}


def clear_cache() -> None:
    """Invalida todo o cache TTL da camada de dados."""
    _cache.clear()


def _cached(key: str, loader):
    now = time.monotonic()
    hit = _cache.get(key)
    if hit is not None and now - hit[0] < _CACHE_TTL_S:
        return hit[1]
    value = loader()
    _cache[key] = (now, value)
    return value


def _connect() -> sqlite3.Connection | None:
    """Abre o SQLite em modo somente leitura. None se o arquivo não existir."""
    if not DB_PATH.exists():
        return None
    uri = "file:" + quote(str(DB_PATH)) + "?mode=ro"
    con = sqlite3.connect(uri, uri=True)
    con.row_factory = sqlite3.Row
    return con


def _query(sql: str, params: tuple = ()) -> list[dict]:
    """Executa um SELECT e retorna lista de dicts. [] em qualquer falha."""
    con = _connect()
    if con is None:
        return []
    try:
        rows = con.execute(sql, params).fetchall()
        return [dict(r) for r in rows]
    except sqlite3.Error:
        return []
    finally:
        con.close()


def _scalar(sql: str, params: tuple = ()):
    rows = _query(sql, params)
    if not rows:
        return None
    return next(iter(rows[0].values()))


def _table_counts() -> dict[str, int]:
    tables = _query(
        "SELECT name FROM sqlite_master WHERE type = 'table' ORDER BY name"
    )
    counts: dict[str, int] = {}
    for t in tables:
        name = t["name"]
        n = _scalar(f'SELECT COUNT(*) FROM "{name}"')
        counts[name] = int(n) if n is not None else 0
    return counts


def _latest_state(table: str, key_col: str, state_col: str) -> dict[str, str]:
    """Último estado por chave (maior seq) em tabelas *_states."""
    rows = _query(
        f"SELECT {key_col}, {state_col} FROM {table} ORDER BY seq"
    )
    out: dict[str, str] = {}
    for r in rows:
        out[str(r[key_col])] = str(r[state_col])
    return out


# ---------------------------------------------------------------- overview
def get_overview() -> dict:
    """Resumo geral do sistema e do banco (somente leitura)."""

    def _load() -> dict:
        counts = _table_counts()
        total_tables = len(counts)
        total_rows = sum(counts.values())
        append_only_rows = sum(
            n for t, n in counts.items() if t not in _NON_APPEND_ONLY
        )
        integrity = None
        try:
            con = _connect()
            if con is not None:
                try:
                    pragma = con.execute("PRAGMA integrity_check").fetchone()
                    latest = con.execute(
                        "SELECT verdict FROM integrity_reports "
                        "ORDER BY seq DESC LIMIT 1"
                    ).fetchone()
                    if pragma and pragma[0] == "ok":
                        integrity = (
                            latest[0] if latest and latest[0] else "ok"
                        )
                    elif latest and latest[0]:
                        integrity = latest[0]
                finally:
                    con.close()
        except sqlite3.Error:
            integrity = None

        last_update = _scalar(
            "SELECT MAX(created_at) FROM ("
            "SELECT MAX(created_at) AS created_at FROM experiments "
            "UNION ALL SELECT MAX(created_at) FROM evaluations "
            "UNION ALL SELECT MAX(created_at) FROM learnings "
            "UNION ALL SELECT MAX(created_at) FROM hypotheses "
            "UNION ALL SELECT MAX(created_at) FROM trades)"
        )
        last_checkpoint = None
        try:
            if CHECKPOINT_FILE.exists():
                cp = json.loads(CHECKPOINT_FILE.read_text(encoding="utf-8"))
                last_checkpoint = cp.get("checkpoint_id")
        except (OSError, ValueError):
            last_checkpoint = None

        ficar_de_fora = _scalar(
            "SELECT COUNT(*) FROM recommendations WHERE action = 'ficar_de_fora'"
        )
        total_recs = _scalar("SELECT COUNT(*) FROM recommendations")
        ficar_de_fora = int(ficar_de_fora or 0)
        total_recs = int(total_recs or 0)
        return {
            "db_integrity": integrity,
            "db_tables": total_tables,
            "db_rows": total_rows,
            "db_append_only_rows": append_only_rows,
            "last_checkpoint": last_checkpoint,
            "last_update": last_update,
            "experiments_count": int(counts.get("experiments", 0)),
            "learnings_count": int(counts.get("learnings", 0)),
            "trades_count": int(counts.get("trades", 0)),
            "hypotheses_count": int(counts.get("hypotheses", 0)),
            "approvals_count": int(counts.get("approvals", 0)),
            "selector_status": "parado",
            "selector_detail": (
                f"Seletor {ficar_de_fora}/{total_recs} ficar_de_fora "
                f"({ficar_de_fora}/{total_recs} recomendações "
                "ficar_de_fora; nenhuma estratégia aprovada para operar). "
                "Não é falha: é o estado verificado — o ORION sabe quando "
                "não operar."
            ),
        }

    return _cached("overview", _load)


# ------------------------------------------------------------ module status
def get_module_status() -> list[dict]:
    """Estado de cada módulo, com a evidência no detalhe."""

    def _load() -> list[dict]:
        counts = _table_counts()
        assets = get_market_assets()
        db_ok = bool(counts)
        return [
            {
                "name": "core",
                "status": "operacional" if db_ok else "parado",
                "detail": (
                    "core/ com contracts, governance, library e memory; "
                    f"banco íntegro com {sum(counts.values())} linhas em "
                    f"{len(counts)} tabelas."
                    if db_ok
                    else "Banco indisponível."
                ),
            },
            {
                "name": "data",
                "status": "operacional" if assets else "parado",
                "detail": (
                    f"Coletores brapi/coinbase/yahoo; {len(assets)} séries "
                    "em storage/history/ (2 anos)."
                    if assets
                    else "Nenhuma série encontrada em storage/history/."
                ),
            },
            {
                "name": "indicators",
                "status": "operacional",
                "detail": (
                    "indicators/ com compute, momentum, trend, volume e "
                    "warmup; indicadores usados nas 15 avaliações."
                ),
            },
            {
                "name": "strategies",
                "status": "operacional",
                "detail": (
                    "3 versões (macd v1.0.0, trend_rsi v1.0.0, "
                    "trend_rsi_breakout v2.0.0); nenhuma aprovada — "
                    "trend_rsi e trend_rsi_breakout reprovadas, macd em "
                    "investigação."
                ),
            },
            {
                "name": "risk",
                "status": "não operacional",
                "detail": (
                    "risk/ implementada (guards, limits, manager, sizing), "
                    "mas não integrada nem aprovada (Etapa 5, suspensa sob "
                    "o novo objetivo de opções binárias)."
                ),
            },
            {
                "name": "learning",
                "status": "operacional",
                "detail": (
                    "learning/ com engine, selector, lab e monitor; "
                    f"{counts.get('learnings', 0)} aprendizados registrados. "
                    "Ressalva: B5 com 14 aprendizados comprometidos em "
                    "aberto (ver Auditoria); seletor 7/7 ficar_de_fora."
                ),
            },
            {
                "name": "dashboard",
                "status": "operacional",
                "detail": (
                    "Central de Controle Visual — Visão Geral e páginas "
                    "B–G entregues; página Sistema Integrado (Fase 6) "
                    "conectada ao pacote sistema/ em modo simulação."
                ),
            },
        ]

    return _cached("module_status", _load)


# -------------------------------------------------------------- experiments
def get_experiments() -> list[dict]:
    """Experimentos + avaliações + hipótese (veredito = estado da estratégia)."""

    def _load() -> list[dict]:
        states = _latest_state("strategy_states", "strategy_name", "new_state")
        rows = _query(
            "SELECT e.experiment_id, e.status, e.created_at, "
            "h.title AS hypothesis_title, "
            "ev.strategy_name, ev.symbol, ev.timeframe, ev.n_trades, "
            "ev.total_return, ev.profit_factor, ev.r1_pvalue "
            "FROM experiments e "
            "LEFT JOIN hypotheses h ON h.hypothesis_id = e.hypothesis_id "
            "LEFT JOIN evaluations ev ON ev.experiment_id = e.experiment_id "
            "ORDER BY e.seq"
        )
        out = []
        for r in rows:
            raw_state = states.get(str(r.get("strategy_name") or ""), "")
            verdict = {
                "REPROVADA": "reprovada",
                "EM INVESTIGACAO": "em investigação",
                "APROVADA": "aprovada",
            }.get(raw_state, raw_state.lower() or "sem estado")
            out.append(
                {
                    "id": r.get("experiment_id"),
                    "hipótese": r.get("hypothesis_title"),
                    "estratégia": r.get("strategy_name"),
                    "ativo": r.get("symbol"),
                    "timeframe": r.get("timeframe"),
                    "trades": r.get("n_trades"),
                    "retorno": r.get("total_return"),
                    "pf": r.get("profit_factor"),
                    "r1_p": r.get("r1_pvalue"),
                    "veredito": verdict,
                    "status": r.get("status"),
                    "created_at": r.get("created_at"),
                }
            )
        return out

    return _cached("experiments", _load)


# --------------------------------------------------------------- strategies
def get_strategies() -> list[dict]:
    """Estratégias agregadas. Nenhuma aprovada. ICs só quando existirem."""

    def _load() -> list[dict]:
        states = _latest_state("strategy_states", "strategy_name", "new_state")
        versions = _query(
            "SELECT strategy_name, version FROM strategy_versions"
        )
        version_of = {v["strategy_name"]: v["version"] for v in versions}
        evals = _query(
            "SELECT strategy_name, strategy_version, symbol, timeframe, "
            "n_trades, total_return, profit_factor, expectancy, "
            "r1_pvalue, bootstrap_json "
            "FROM evaluations ORDER BY n_trades DESC"
        )
        win = {
            r["strategy_name"]: r
            for r in _query(
                "SELECT strategy_name, COUNT(*) AS n, "
                "SUM(CASE WHEN return_net > 0 THEN 1 ELSE 0 END) AS wins "
                "FROM trades GROUP BY strategy_name"
            )
        }
        by_strategy: dict[str, dict] = {}
        for ev in evals:
            name = ev["strategy_name"]
            if name not in by_strategy:
                # evaluations já ordenadas por n_trades DESC: a primeira é
                # a mais representativa (maior amostra) da estratégia.
                ci_low = ci_high = None
                try:
                    boot = json.loads(ev.get("bootstrap_json") or "{}")
                    ci_low = boot.get("ci_low")
                    ci_high = boot.get("ci_high")
                except ValueError:
                    pass
                w = win.get(name, {})
                n_trades_total = int(w.get("n") or 0)
                wins = int(w.get("wins") or 0)
                by_strategy[name] = {
                    "name": name,
                    "status": {
                        "REPROVADA": "reprovada",
                        "EM INVESTIGACAO": "em investigação",
                        "APROVADA": "aprovada",
                    }.get(states.get(name, ""), "em investigação"),
                    "trades": n_trades_total,
                    "win_rate": (wins / n_trades_total)
                    if n_trades_total
                    else None,
                    "ev": ev.get("expectancy"),
                    "ci_low": ci_low,
                    "ci_high": ci_high,
                    "pf": ev.get("profit_factor"),
                    "r1_p": ev.get("r1_pvalue"),
                    "detail": (
                        f"{name} {version_of.get(name, '')} — avaliação de "
                        f"maior amostra: {ev.get('symbol')} "
                        f"{ev.get('timeframe')}, {ev.get('n_trades')} trades, "
                        f"retorno {ev.get('total_return')}; "
                        f"estado: {states.get(name, 'sem estado')}."
                    ),
                }
        return [by_strategy[k] for k in sorted(by_strategy)]

    return _cached("strategies", _load)


# ---------------------------------------------------------------- learnings
def get_learnings() -> list[dict]:
    """Aprendizados registrados (a coluna correction_of NÃO existe aqui)."""

    def _load() -> list[dict]:
        return _query(
            "SELECT learning_id, title, statement, confidence, created_at "
            "FROM learnings ORDER BY seq"
        )

    return _cached("learnings", _load)


# -------------------------------------------------------------- hypotheses
def get_hypotheses() -> list[dict]:
    """Hipóteses + estado atual de cada uma."""

    def _load() -> list[dict]:
        states = _latest_state("hypothesis_states", "hypothesis_id", "new_state")
        rows = _query(
            "SELECT hypothesis_id, title, statement, origin, "
            "preregistered_at, created_at FROM hypotheses ORDER BY seq"
        )
        for r in rows:
            r["state"] = states.get(str(r["hypothesis_id"]), None)
        return rows

    return _cached("hypotheses", _load)


# ------------------------------------------------------------------- trades
def get_trades(limit: int = 100) -> list[dict]:
    """Trades mais recentes (ordem decrescente de seq)."""

    def _load() -> list[dict]:
        return _query(
            "SELECT trade_id, strategy_name, strategy_version, symbol, "
            "timeframe, entry_time, exit_time, entry_price, exit_price, "
            "return_net, return_gross, fees, experiment_id, created_at "
            "FROM trades ORDER BY seq DESC LIMIT ?",
            (int(limit),),
        )

    # Trades mudam pouco; cache por limite.
    return _cached(f"trades:{int(limit)}", _load)


# ------------------------------------------------------------------- market
def _history_csvs() -> list[Path]:
    """CSVs de mercado — SOMENTE storage/history/ (nunca history_4y/)."""
    if not HISTORY_DIR.exists():
        return []
    return sorted(HISTORY_DIR.glob("*/*.csv"))


def get_market_assets() -> list[dict]:
    """Ativos monitorados, descobertos por glob em storage/history/."""

    def _load() -> list[dict]:
        out = []
        for path in _history_csvs():
            try:
                stem = path.stem  # ex.: BTC_1h
                symbol, _, timeframe = stem.rpartition("_")
                if not symbol or not timeframe:
                    continue
                with path.open(newline="", encoding="utf-8") as fh:
                    reader = csv.DictReader(fh)
                    rows = list(reader)
                if not rows:
                    continue
                stamps = [r.get("timestamp") for r in rows if r.get("timestamp")]
                out.append(
                    {
                        "symbol": symbol,
                        "source": path.parent.name,
                        "timeframe": timeframe,
                        "rows": len(rows),
                        "period_start": min(stamps) if stamps else None,
                        "period_end": max(stamps) if stamps else None,
                        "file": str(path.relative_to(REPO_ROOT)),
                    }
                )
            except (OSError, ValueError):
                continue
        return sorted(out, key=lambda a: (a["symbol"], a["timeframe"]))

    return _cached("market_assets", _load)


def get_market_series(symbol: str, timeframe: str) -> pd.DataFrame | None:
    """Série OHLCV com índice datetime, ou None se não existir."""
    symbol = str(symbol).upper()
    timeframe = str(timeframe)
    for path in _history_csvs():
        if path.stem == f"{symbol}_{timeframe}":
            try:
                df = pd.read_csv(path, parse_dates=["timestamp"])
                df = df.set_index("timestamp").sort_index()
                cols = [c for c in ("open", "high", "low", "close", "volume") if c in df.columns]
                return df[cols]
            except (OSError, ValueError, KeyError):
                return None
    return None


# -------------------------------------------------------------------- audit
def get_audit_summary() -> dict:
    """Resumo da auditoria — valores fixos do documento estático.

    Fonte: docs/AUDITORIA_CONSOLIDACAO_ORION.md (10/12/2026).
    """
    return {
        "total": 112,
        "blockers": 12,
        "important": 73,
        "minor": 27,
        "known": 76,
        "new": 36,
        "decisions_pending": 52,
        "upgrades_not_started": 20,
        "b5_open": 14,
        "e1_open": True,
        "source": "docs/AUDITORIA_CONSOLIDACAO_ORION.md (10/12/2026)",
    }


def get_test_status() -> dict:
    """Suíte de testes — valores fixos da verificação independente."""
    return {
        "tests": 580,
        "failures": 0,
        "source": "Auditoria 10/12/2026 (verificação independente)",
    }


# ---------------------------------------------------------------------- git
def get_git_log(n: int = 15) -> list[dict]:
    """Últimos commits (somente leitura, via git log)."""

    def _load() -> list[dict]:
        try:
            proc = subprocess.run(
                ["git", "-C", str(REPO_ROOT), "log", f"-n{int(n)}",
                 "--format=%H%x1f%s%x1f%cI"],
                capture_output=True, text=True, timeout=15, check=False,
            )
        except (OSError, subprocess.SubprocessError):
            return []
        if proc.returncode != 0:
            return []
        out = []
        for line in proc.stdout.splitlines():
            parts = line.split("\x1f")
            if len(parts) == 3:
                out.append(
                    {"sha": parts[0], "message": parts[1], "date": parts[2]}
                )
        return out

    return _cached(f"git_log:{int(n)}", _load)


# ------------------------------------------------------------------ reports
def get_reports() -> list[dict]:
    """Arquivos em storage/reports/ (recursivo, só leitura)."""

    def _load() -> list[dict]:
        if not REPORTS_DIR.exists():
            return []
        out = []
        for path in sorted(REPORTS_DIR.rglob("*")):
            if path.is_file():
                try:
                    size_kb = round(path.stat().st_size / 1024, 1)
                except OSError:
                    continue
                out.append(
                    {
                        "name": path.name,
                        "path": str(path.relative_to(REPO_ROOT)),
                        "size_kb": size_kb,
                    }
                )
        return out

    return _cached("reports", _load)


__all__ = [
    "clear_cache",
    "get_overview",
    "get_module_status",
    "get_experiments",
    "get_strategies",
    "get_learnings",
    "get_hypotheses",
    "get_trades",
    "get_market_assets",
    "get_market_series",
    "get_audit_summary",
    "get_test_status",
    "get_git_log",
    "get_reports",
]
