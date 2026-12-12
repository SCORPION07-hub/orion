"""Camada de dados SOMENTE LEITURA da Central de Controle Visual do ORION.

Regras de segurança (não relaxar):
- SQLite aberto SEMPRE por URI em ``mode=ro``; apenas SELECTs.
- Nenhuma escrita, nenhuma criação de tabela, nenhum ``journal_mode``,
  nada que toque o arquivo do banco.
- O holdout (``storage/history_4y/``) NUNCA é lido: todos os globs miram
  SOMENTE ``storage/history/`` (2 anos).
- Se o banco estiver ausente ou uma tabela vazia, as funções retornam
  ``None``/vazio — nunca levantam exceção para a página. A página mostra
  a explicação de ausência de ``get_data_source_status()`` (clone sem
  dados locais não é defeito nem banco corrompido).
- Modo DEMONSTRAÇÃO SINTÉTICA (``set_demo_mode(True)`` ou variável
  ``ORION_DASHBOARD_DEMO=1``): as leituras passam para o pacote
  sintético de ``dashboard.demo_data`` (diretório temporário fora de
  ``storage/``), sempre rotulado. Nunca escreve por cima de dados
  reais nem se apresenta como banco oficial.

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
import os
import sqlite3
import subprocess
import time
from pathlib import Path
from urllib.parse import quote

import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[1]
# Caminhos REAIS (dados locais; fora do Git por desenho de segurança).
DB_PATH = REPO_ROOT / "storage" / "memory" / "orion_memory.sqlite"
HISTORY_DIR = REPO_ROOT / "storage" / "history"  # 2 anos — NUNCA history_4y/
REPORTS_DIR = REPO_ROOT / "storage" / "reports"
CHECKPOINT_FILE = REPO_ROOT / "storage" / "memory" / "checkpoint_state.json"

_DEMO_ENV = os.environ.get("ORION_DASHBOARD_DEMO", "").strip().lower()
_demo_mode = _DEMO_ENV in {"1", "true", "sim", "yes"}


def demo_mode() -> bool:
    """True se o modo demonstração sintética está ligado."""
    return _demo_mode


def set_demo_mode(enabled: bool) -> None:
    """Liga/desliga a demonstração sintética (invalida o cache)."""
    global _demo_mode
    _demo_mode = bool(enabled)
    clear_cache()


def _demo_root() -> Path:
    from dashboard.demo_data import demo_root

    return demo_root()


def _db_path() -> Path:
    return (_demo_root() / "memory" / "orion_memory.sqlite"
            if _demo_mode else DB_PATH)


def _history_dir() -> Path:
    return _demo_root() / "history" if _demo_mode else HISTORY_DIR


def _reports_dir() -> Path:
    return _demo_root() / "reports" if _demo_mode else REPORTS_DIR


def _checkpoint_file() -> Path:
    return (_demo_root() / "memory" / "checkpoint_state.json"
            if _demo_mode else CHECKPOINT_FILE)


def get_data_source_status() -> dict:
    """Fonte efetiva das páginas clássicas, sem ambiguidade.

    ``mode``: ``real`` (banco local presente), ``ausente`` (clone sem
    dados locais — esperado, não é corrupção) ou ``demonstracao``
    (pacote sintético rotulado). Inclui a orientação exibida ao
    proprietário em cada caso.
    """
    real_db = DB_PATH.exists()
    real_history = HISTORY_DIR.exists() and any(HISTORY_DIR.glob("*/*.csv"))
    if _demo_mode:
        mode = "demonstracao"
        titulo = "DEMONSTRAÇÃO SINTÉTICA ligada"
        explicacao = (
            "Você está vendo dados fictícios gerados em código, só para "
            "conhecer as telas. Não são dados reais do ORION, não são "
            "evidência de mercado nem de rentabilidade. Desligue a "
            "demonstração na barra lateral para voltar à fonte real."
        )
    elif real_db or real_history:
        mode = "real"
        titulo = "Dados locais reais"
        explicacao = (
            "Lendo o banco e o histórico locais desta instalação "
            "(somente leitura). A página Sistema Integrado mostra o "
            "sistema de simulação da Fase 6."
        )
    else:
        mode = "ausente"
        titulo = "Dados locais ausentes neste clone (esperado)"
        explicacao = (
            "O banco de memória e o histórico de séries vivem só na "
            "máquina onde o ORION foi desenvolvido e não são publicados "
            "no GitHub, por segurança. Por isso as páginas clássicas "
            "nascem sem contadores neste computador — não é defeito, "
            "não é banco corrompido e nenhum dado foi perdido. Para "
            "conhecer as telas, ligue a demonstração sintética na barra "
            "lateral. Para ver os dados reais, copie manualmente a "
            "pasta storage/ da máquina de origem para a raiz deste "
            "clone (nunca o holdout storage/history_4y/). A página "
            "Sistema Integrado funciona sem esses dados, em simulação."
        )
    return {
        "mode": mode,
        "demo": _demo_mode,
        "titulo": titulo,
        "explicacao": explicacao,
        "db_present": real_db,
        "history_present": bool(real_history),
        "db_path": "storage/memory/orion_memory.sqlite",
        "history_path": "storage/history/",
        "source_label": {
            "real": "dados locais reais (somente leitura)",
            "ausente": "dados locais ausentes neste clone",
            "demonstracao": "DEMONSTRAÇÃO SINTÉTICA (dados fictícios)",
        }[mode],
    }


def get_project_state() -> dict:
    """Estado verdadeiro atual das fases (fonte: relatórios do repo)."""
    return {
        "atualizado_em": "11/12/2026",
        "fases": [
            {"fase": "Fase 3", "estado": "encerrada",
             "detalhe": "correção total dos defeitos e encerramento "
                        "documental (docs/RELATORIO_ENCERRAMENTO_FASE3.md)"},
            {"fase": "Fase 4", "estado": "concluída (engenharia)",
             "detalhe": "motor binário construído (binary/); "
                        "rentabilidade não demonstrada"},
            {"fase": "Fase 5", "estado": "encerrada INCONCLUSIVA",
             "detalhe": "validação prospectiva encerrada "
                        "administrativamente; vantagem não comprovada"},
            {"fase": "Fase 6", "estado": "concluída (engenharia/simulação)",
             "detalhe": "sistema integrado (sistema/) + página Sistema "
                        "Integrado; pronto para simulação, sem operação real"},
        ],
        "veredito": (
            "Nenhuma estratégia com vantagem estatística demonstrada; "
            "rentabilidade não comprovada. O sistema aguarda/fica de "
            "fora quando não há evidência — comportamento correto, "
            "não defeito."
        ),
        "operacao_real": "nenhuma — sem ordens, sem corretora, "
                         "sem dinheiro real",
    }

_CACHE_TTL_S = 60
_cache: dict[str, tuple[float, object]] = {}

# Tabelas de sistema/metadados, fora da contagem de linhas append-only.
_NON_APPEND_ONLY = {"sqlite_sequence", "schema_meta"}


def clear_cache() -> None:
    """Invalida todo o cache TTL da camada de dados."""
    _cache.clear()


def _cached(key: str, loader):
    key = f"{'demo' if _demo_mode else 'real'}:{key}"
    now = time.monotonic()
    hit = _cache.get(key)
    if hit is not None and now - hit[0] < _CACHE_TTL_S:
        return hit[1]
    value = loader()
    _cache[key] = (now, value)
    return value


def _connect() -> sqlite3.Connection | None:
    """Abre o SQLite em modo somente leitura. None se o arquivo não existir."""
    path = _db_path()
    if not path.exists():
        return None
    uri = "file:" + quote(str(path)) + "?mode=ro"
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
            if _checkpoint_file().exists():
                cp = json.loads(_checkpoint_file().read_text(encoding="utf-8"))
                last_checkpoint = cp.get("checkpoint_id")
        except (OSError, ValueError):
            last_checkpoint = None

        ficar_de_fora = _scalar(
            "SELECT COUNT(*) FROM recommendations WHERE action = 'ficar_de_fora'"
        )
        total_recs = _scalar("SELECT COUNT(*) FROM recommendations")
        ficar_de_fora = int(ficar_de_fora or 0)
        total_recs = int(total_recs or 0)
        fonte = get_data_source_status()
        if total_recs == 0:
            selector_status = ("demonstração sintética" if _demo_mode
                               else "indisponível neste clone")
            selector_detail = (
                "Sem recomendações na fonte atual "
                f"({fonte['source_label']}); nenhum contador é "
                "inventado. No banco real, o seletor manda ficar de "
                "fora por ausência de evidência — resultado científico, "
                "não defeito."
            )
        elif ficar_de_fora == total_recs:
            selector_status = "ficar de fora"
            selector_detail = (
                f"Seletor {ficar_de_fora}/{total_recs} ficar_de_fora "
                f"({fonte['source_label']}): nenhuma estratégia "
                "aprovada para operar. " + (
                    "Contadores fictícios da demonstração."
                    if _demo_mode else
                    "Não é falha: é o estado verificado — o ORION sabe "
                    "quando não operar.")
            )
        else:
            selector_status = "recomendações mistas"
            selector_detail = (
                f"Seletor {ficar_de_fora}/{total_recs} ficar_de_fora "
                f"({fonte['source_label']})."
            )
        return {
            "data_mode": fonte["mode"],
            "data_source_label": fonte["source_label"],
            "db_present": fonte["db_present"],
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
            "selector_status": selector_status,
            "selector_subtitle": (
                f"{ficar_de_fora}/{total_recs} ficar_de_fora"
                if total_recs else "sem recomendações nesta fonte"
            ),
            "selector_detail": selector_detail,
        }

    return _cached("overview", _load)


# ------------------------------------------------------------ module status
def _pacote_presente(nome: str) -> bool:
    """Medição simples e honesta: o pacote existe neste clone?"""
    return (REPO_ROOT / nome).is_dir()


def get_module_status() -> list[dict]:
    """Estado de cada módulo, com a base da afirmação no detalhe.

    Nada aqui finge medir processo: ``basis`` diz se o estado vem de
    presença da fonte de dados, presença do código neste clone ou
    contagem viva. Ausência de dado local é rotulada como tal — nunca
    como módulo "parado"/quebrado.
    """

    def _load() -> list[dict]:
        counts = _table_counts()
        assets = get_market_assets()
        fonte = get_data_source_status()
        db_ok = bool(counts)
        sem_dados = "sem dados locais neste clone"
        return [
            {
                "name": "core",
                "status": "operacional" if db_ok else sem_dados,
                "basis": "presença da fonte (banco de memória)",
                "detail": (
                    "core/ presente; banco "
                    f"({fonte['source_label']}) com "
                    f"{sum(counts.values())} linhas em {len(counts)} tabelas."
                    if db_ok else
                    "core/ presente neste clone; o banco de memória "
                    "não foi publicado no GitHub (segurança). Ligue a "
                    "demonstração sintética ou copie storage/ da "
                    "máquina de origem."
                ),
            },
            {
                "name": "data",
                "status": "operacional" if assets else sem_dados,
                "basis": "presença da fonte (séries históricas)",
                "detail": (
                    f"{len(assets)} séries em {fonte['history_path']} "
                    f"({fonte['source_label']}). Cotação atual real: "
                    "página Sistema Integrado (Coinbase, simulação)."
                    if assets else
                    "Nenhuma série em storage/history/ neste clone "
                    "(histórico não publicado). Cotação atual real: "
                    "página Sistema Integrado (Coinbase, simulação)."
                ),
            },
            {
                "name": "indicators",
                "status": "código presente" if _pacote_presente("indicators")
                          else "ausente neste clone",
                "basis": "presença do código (não é medição de processo)",
                "detail": "indicators/ com compute, momentum, trend, "
                          "volume e warmup.",
            },
            {
                "name": "strategies",
                "status": "código presente" if _pacote_presente("strategies")
                          else "ausente neste clone",
                "basis": "presença do código + contagem viva quando há banco",
                "detail": (
                    "Estratégias spot avaliadas no banco; nenhuma "
                    "aprovada — seletor ficar de fora é resultado "
                    "científico, não defeito."
                    if db_ok else
                    "Código presente; avaliações vivem no banco local "
                    "ausente neste clone. Nenhuma estratégia aprovada "
                    "foi registrada nas fases encerradas."
                ),
            },
            {
                "name": "binary (motor binário, Fase 4)",
                "status": "código presente" if _pacote_presente("binary")
                          else "ausente neste clone",
                "basis": "presença do código",
                "detail": "Motor CALL/PUT/AGUARDAR construído na Fase 4 "
                          "e integrado na Fase 6. Fase 5 encerrada "
                          "INCONCLUSIVA: vantagem não comprovada.",
            },
            {
                "name": "sistema integrado (Fase 6)",
                "status": "operacional (simulação)"
                          if _pacote_presente("sistema")
                          else "ausente neste clone",
                "basis": "presença do código; estado vivo na página "
                         "Sistema Integrado",
                "detail": "Pipeline fonte → validação → contexto → "
                          "estratégias → probabilidade → expectativa → "
                          "risco → decisão registrada. Só simulação.",
            },
            {
                "name": "risk",
                "status": "proteção ativa em simulação; sem operação real",
                "basis": "código + desenho do pipeline (Fase 6)",
                "detail": (
                    "Dois fatos: (1) no sistema integrado, o controle "
                    "de risco é obrigatório e pode bloquear a decisão "
                    "de simulação; (2) não existe operação real "
                    "autorizada, logo nenhuma proteção de operação "
                    "real está ativa — porque não há operação. O "
                    "módulo spot risk/ segue fora do motor spot "
                    "(limitação histórica I-09)."
                ),
            },
            {
                "name": "learning",
                "status": "código presente" if _pacote_presente("learning")
                          else "ausente neste clone",
                "basis": "presença do código + contagem viva quando há banco",
                "detail": (
                    f"{counts.get('learnings', 0)} aprendizados na fonte "
                    f"atual ({fonte['source_label']}). Achado histórico "
                    "B5 (auditoria de consolidação, 10/12/2026): 14 "
                    "aprendizados comprometidos em aberto — número "
                    "histórico datado, não contador vivo."
                    if db_ok else
                    "Código presente; aprendizados vivem no banco "
                    "local ausente neste clone. Achado histórico B5 "
                    "(10/12/2026): 14 comprometidos em aberto — "
                    "número histórico datado, não contador vivo."
                ),
            },
            {
                "name": "dashboard",
                "status": "operacional",
                "basis": "esta página está executando",
                "detail": "Central de Controle: páginas clássicas "
                          "(somente leitura) + Sistema Integrado "
                          "(Fase 6, simulação).",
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
    """CSVs de mercado — SOMENTE storage/history/ (nunca history_4y/).

    No modo demonstração, lê as séries sintéticas rotuladas do pacote
    de demonstração (fora de storage/).
    """
    directory = _history_dir()
    if not directory.exists():
        return []
    return sorted(directory.glob("*/*.csv"))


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
                        "file": (
                            str(path.relative_to(REPO_ROOT))
                            if path.is_relative_to(REPO_ROOT)
                            else f"DEMONSTRAÇÃO SINTÉTICA/{path.parent.name}/"
                                 f"{path.name}"
                        ),
                        "demo": _demo_mode,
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
    """Retrato HISTÓRICO da auditoria de consolidação (10/12/2026).

    Os números são o registro daquela data — NÃO são o estado atual:
    depois dela houve a correção total da Fase 3 e as Fases 4, 5 e 6.
    Quem exibe deve rotular fonte e data (``historical=True``).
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
        "historical": True,
        "date": "10/12/2026",
        "source": "docs/AUDITORIA_CONSOLIDACAO_ORION.md (10/12/2026) — "
                  "retrato histórico, superado pela correção da Fase 3 "
                  "e pelas Fases 4–6",
        "current_note": "Estado atual: Fase 3 encerrada após correção "
                        "total; Fase 4 motor construído; Fase 5 "
                        "INCONCLUSIVA; Fase 6 sistema integrado em "
                        "simulação. Ver get_project_state().",
    }


def get_test_status() -> dict:
    """Testes: contagem medida no código + última execução documentada.

    ``tests`` é a contagem automática de funções ``test_*`` em
    ``tests/`` neste clone (medição, não promessa de aprovação).
    A última execução completa documentada é a da Fase 6
    (1.306 testes, 0 falhas, 11/12/2026).
    """

    def _load() -> dict:
        total = 0
        tests_dir = REPO_ROOT / "tests"
        if tests_dir.is_dir():
            for path in tests_dir.glob("test_*.py"):
                try:
                    total += path.read_text(
                        encoding="utf-8", errors="replace"
                    ).count("\n    def test_") + path.read_text(
                        encoding="utf-8", errors="replace"
                    ).count("\ndef test_")
                except OSError:
                    continue
        return {
            "tests": total,
            "failures": None,
            "source": "contagem automática de funções test_* em tests/ "
                      "neste clone; última execução completa "
                      "documentada: 1.306 testes, 0 falhas "
                      "(Fase 6, 11/12/2026)",
        }

    return _cached("test_status", _load)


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
        directory = _reports_dir()
        if not directory.exists():
            return []
        out = []
        for path in sorted(directory.rglob("*")):
            if path.is_file():
                try:
                    size_kb = round(path.stat().st_size / 1024, 1)
                except OSError:
                    continue
                out.append(
                    {
                        "name": path.name,
                        "path": (
                            str(path.relative_to(REPO_ROOT))
                            if path.is_relative_to(REPO_ROOT)
                            else f"DEMONSTRAÇÃO SINTÉTICA/{path.name}"
                        ),
                        "size_kb": size_kb,
                    }
                )
        return out

    return _cached("reports", _load)


__all__ = [
    "clear_cache",
    "demo_mode",
    "set_demo_mode",
    "get_data_source_status",
    "get_project_state",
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
