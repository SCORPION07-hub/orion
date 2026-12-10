"""Memória central do Núcleo de Inteligência (Fase 2).

Especificação: docs/FASE1_DESENHO_TECNICO.md §3 (decisões D1 e D4).

A memória é o ÚNICO escritor do banco SQLite. Todo append passa por
aqui: uma transação, ``seq = max(seq) + 1``, ``created_at`` gerado
pela memória em UTC ANTES do hash, ``prev_hash`` da linha anterior
da mesma tabela e ``record_hash`` = SHA-256 do JSON canônico de
TODOS os campos persistidos da linha, exceto o próprio
``record_hash`` (inclusive ``created_at``, ``prev_hash``, ``seq`` e
a chave primária).

Regras implementadas aqui:

- Append-only: triggers ``BEFORE UPDATE``/``BEFORE DELETE`` abortam
  em todas as tabelas de fatos. Correção = nova linha com
  ``correction_of`` apontando a original; a original permanece.
- Cadeia por tabela, ordenada por ``seq`` (coluna explícita em
  TODAS as tabelas append-only, inclusive as de log). O ``id``
  AUTOINCREMENT das tabelas de log é só identificador interno e
  nunca ordena a cadeia — mas, como o hash cobre a chave primária,
  o ``id`` é atribuído pela memória como ``max(id) + 1`` dentro da
  mesma transação do append, ANTES do hash (inserir com id explícito
  é o único modo de conhecer o id antes de hashar a linha).
- ``verify_integrity()`` (§3.4, passos 1–5): recomputa a cadeia
  completa por tabela em ordem de ``seq``, confere FKs e cópias
  derivadas, localiza o ponto do checkpoint, compara manifesto ×
  espelho, emite e persiste um ``IntegrityReport`` (C10).
- ``checkpoint()`` (§3.4): espelho externo primeiro, manifesto
  depois, commit por último; ``publication_commit`` SÓ no espelho
  externo, nunca no manifesto versionado (sem referência circular).
- Backup/restauração (§3.6): WAL + ``synchronous = FULL``,
  snapshots com sidecar do checkpoint vigente, retenção 30 diários
  + 1 por fase, restauração em 5 passos.
- Em falha de integridade, a memória entra em modo somente-leitura
  até decisão humana (Kaua/Atlas).

OBSERVAÇÃO DO ATLAS (implementada como especificado):
``verify_integrity()`` persiste o ``IntegrityReport`` DEPOIS de
verificar o banco — a verificação cobre as linhas existentes até
aquele instante; a linha do próprio relatório NÃO foi verificada
naquela execução e será conferida na verificação SEGUINTE. Este
módulo nunca afirma que o relatório verificou a própria linha.

A memória NÃO depende de nenhum outro módulo do núcleo (só de
``core/contracts.py`` e da stdlib ``sqlite3``). Ela NÃO importa
``risk/`` e NÃO conhece estratégias, backtests ou o holdout.
"""
import hashlib
import json
import shutil
import sqlite3
import subprocess
import threading
import uuid
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

try:
    import fcntl
    _HAS_FCNTL = True
except ImportError:  # pragma: no cover - plataformas sem fcntl
    fcntl = None
    _HAS_FCNTL = False

from .contracts import (
    AnalysisReport,
    ApprovalRecord,
    BootstrapResult,
    Costs,
    EvaluationRecord,
    ExperimentRecord,
    HypothesisRecord,
    HypothesisState,
    IntegrityReport,
    LearningRecord,
    MarketContext,
    Metrics,
    PerformanceSnapshot,
    RecommendationRecord,
    StrategyState,
    StrategyVersion,
    TradeRecord,
    canonical_json,
    datetime64_to_iso,
)

__all__ = [
    "Memory",
    "MemoryReadOnlyError",
    "CheckpointError",
    "BackupError",
    "RestoreError",
    "SCHEMA_VERSION",
    "APPEND_TABLES",
    "GENESIS_HASH",
]

SCHEMA_VERSION = 1
GENESIS_HASH = "0" * 64

# Tabelas append-only, na ordem de verificação (§3.4). `schema_meta`
# é infraestrutura, não tabela de fatos, e não entra aqui.
APPEND_TABLES = (
    "approvals",
    "approval_consumptions",
    "strategy_versions",
    "strategy_states",
    "contexts",
    "hypotheses",
    "hypothesis_states",
    "experiments",
    "trades",
    "evaluations",
    "learnings",
    "recommendations",
    "performance",
    "analysis_reports",
    "integrity_reports",
)

# Tabelas que carregam `correction_of` (§3.2, §3.4).
_CORRECTION_TABLES = ("trades", "contexts", "evaluations")


class MemoryReadOnlyError(RuntimeError):
    """Append recusado: a memória está em modo somente-leitura."""


class CheckpointError(RuntimeError):
    """Falha irrecuperável na operação de checkpoint."""


class BackupError(RuntimeError):
    """Falha na criação ou na verificação de um backup."""


class RestoreError(RuntimeError):
    """Falha na restauração de um backup."""


def _now_iso() -> str:
    """Instante atual em ISO-8601 UTC com ``Z`` (gerado pela memória)."""
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def _dt_to_iso(value: datetime) -> str:
    dt = value
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")


def _iso_to_dt(value: str | None) -> datetime | None:
    if value is None:
        return None
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def _sha256_hex(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _atomic_write_json(path: Path, data: dict) -> None:
    """Escreve JSON de forma atômica (temporário + rename)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(data, indent=2, sort_keys=True,
                              ensure_ascii=False), encoding="utf-8")
    tmp.replace(path)


def _load_json_file(path: Path) -> dict:
    if not path.is_file():
        return {"entries": []}
    data = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(data, list):  # tolera formato antigo (lista pura)
        return {"entries": data}
    return data


# ---------------------------------------------------------------------------
# Esquema (DDL) — §3.2
# ---------------------------------------------------------------------------

_DDL = """
CREATE TABLE IF NOT EXISTS schema_meta (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS approvals (
    seq INTEGER NOT NULL UNIQUE,
    approval_id TEXT PRIMARY KEY,
    scope TEXT NOT NULL,
    requested_by TEXT NOT NULL,
    decided_by TEXT NOT NULL,
    decision TEXT NOT NULL,
    decided_at TEXT NOT NULL,
    evidence_refs_json TEXT NOT NULL,
    record_hash TEXT NOT NULL,
    prev_hash TEXT NOT NULL,
    created_at TEXT NOT NULL
);

-- I2 (07/12/2026): consumo de aprovações (uso único). Uma linha por
-- aprovação consumida, append-only e encadeada por hash como as
-- demais tabelas de log. A aprovação em si NÃO é alterada (a
-- história não se reescreve); o consumo é um fato novo.
CREATE TABLE IF NOT EXISTS approval_consumptions (
    seq INTEGER NOT NULL UNIQUE,
    approval_id TEXT NOT NULL REFERENCES approvals(approval_id),
    consumed_by TEXT NOT NULL,
    consumed_at TEXT NOT NULL,
    record_hash TEXT NOT NULL,
    prev_hash TEXT NOT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS strategy_versions (
    seq INTEGER NOT NULL UNIQUE,
    strategy_name TEXT NOT NULL,
    version TEXT NOT NULL,
    rule_text TEXT NOT NULL,
    parameters_json TEXT NOT NULL,
    required_indicators_json TEXT NOT NULL,
    signal_fn TEXT NOT NULL,
    warm_up_lookback INTEGER NOT NULL,
    git_commit TEXT NOT NULL,
    record_hash TEXT NOT NULL,
    prev_hash TEXT NOT NULL,
    created_at TEXT NOT NULL,
    PRIMARY KEY (strategy_name, version)
);

CREATE TABLE IF NOT EXISTS strategy_states (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    seq INTEGER NOT NULL UNIQUE,
    strategy_name TEXT NOT NULL,
    version TEXT NOT NULL,
    old_state TEXT,
    new_state TEXT NOT NULL,
    approval_id TEXT NOT NULL REFERENCES approvals(approval_id),
    decided_at TEXT NOT NULL,
    record_hash TEXT NOT NULL,
    prev_hash TEXT NOT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS contexts (
    seq INTEGER NOT NULL UNIQUE,
    context_id TEXT PRIMARY KEY,
    symbol TEXT NOT NULL,
    timeframe TEXT NOT NULL,
    as_of TEXT NOT NULL,
    regime TEXT NOT NULL,
    adx14 REAL,
    realized_vol_20 REAL,
    volume_ratio REAL,
    warm_up_rows INTEGER NOT NULL,
    features_version TEXT NOT NULL,
    correction_of TEXT REFERENCES contexts(context_id),
    record_hash TEXT NOT NULL,
    prev_hash TEXT NOT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS hypotheses (
    seq INTEGER NOT NULL UNIQUE,
    hypothesis_id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    statement TEXT NOT NULL,
    origin TEXT NOT NULL,
    preregistered_at TEXT NOT NULL,
    approval_criteria_json TEXT NOT NULL,
    record_hash TEXT NOT NULL,
    prev_hash TEXT NOT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS hypothesis_states (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    seq INTEGER NOT NULL UNIQUE,
    hypothesis_id TEXT NOT NULL,
    old_state TEXT,
    new_state TEXT NOT NULL,
    approval_id TEXT REFERENCES approvals(approval_id),
    decided_at TEXT NOT NULL,
    record_hash TEXT NOT NULL,
    prev_hash TEXT NOT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS experiments (
    seq INTEGER NOT NULL UNIQUE,
    experiment_id TEXT PRIMARY KEY,
    hypothesis_id TEXT REFERENCES hypotheses(hypothesis_id),
    method TEXT NOT NULL,
    segment TEXT NOT NULL,
    costs_json TEXT NOT NULL,
    family_m INTEGER,
    git_commit TEXT NOT NULL,
    status TEXT NOT NULL,
    result_summary_json TEXT NOT NULL,
    record_hash TEXT NOT NULL,
    prev_hash TEXT NOT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS trades (
    seq INTEGER NOT NULL UNIQUE,
    trade_id TEXT PRIMARY KEY,
    strategy_name TEXT NOT NULL,
    strategy_version TEXT NOT NULL,
    symbol TEXT NOT NULL,
    timeframe TEXT NOT NULL,
    entry_time TEXT NOT NULL,
    exit_time TEXT NOT NULL,
    entry_price REAL NOT NULL,
    exit_price REAL NOT NULL,
    entry_idx INTEGER NOT NULL,
    exit_idx INTEGER NOT NULL,
    return_net REAL NOT NULL,
    return_gross REAL NOT NULL,
    fees REAL NOT NULL,
    entry_capital REAL NOT NULL,
    exit_capital REAL NOT NULL,
    origin TEXT NOT NULL,
    fee_pct REAL NOT NULL,
    slippage_bps REAL NOT NULL,
    context_id TEXT REFERENCES contexts(context_id),
    experiment_id TEXT REFERENCES experiments(experiment_id),
    git_commit TEXT NOT NULL,
    correction_of TEXT REFERENCES trades(trade_id),
    record_hash TEXT NOT NULL,
    prev_hash TEXT NOT NULL,
    created_at TEXT NOT NULL,
    FOREIGN KEY (strategy_name, strategy_version)
        REFERENCES strategy_versions(strategy_name, version)
);

CREATE TABLE IF NOT EXISTS evaluations (
    seq INTEGER NOT NULL UNIQUE,
    evaluation_id TEXT PRIMARY KEY,
    strategy_name TEXT NOT NULL,
    strategy_version TEXT NOT NULL,
    symbol TEXT NOT NULL,
    timeframe TEXT NOT NULL,
    segment TEXT NOT NULL,
    method TEXT NOT NULL,
    warm_up INTEGER NOT NULL,
    min_warm_up INTEGER,
    fee_pct REAL NOT NULL,
    slippage_bps REAL NOT NULL,
    periods_per_year INTEGER NOT NULL,
    metrics_json TEXT NOT NULL,
    total_return REAL,
    profit_factor REAL,
    expectancy REAL,
    max_drawdown REAL NOT NULL,
    n_trades INTEGER NOT NULL,
    r1_pvalue REAL,
    r1_n_sims INTEGER NOT NULL,
    r1_seed INTEGER NOT NULL,
    bootstrap_json TEXT,
    family_m INTEGER,
    experiment_id TEXT REFERENCES experiments(experiment_id),
    git_commit TEXT NOT NULL,
    pandas_version TEXT NOT NULL,
    python_version TEXT NOT NULL,
    correction_of TEXT REFERENCES evaluations(evaluation_id),
    record_hash TEXT NOT NULL,
    prev_hash TEXT NOT NULL,
    created_at TEXT NOT NULL,
    FOREIGN KEY (strategy_name, strategy_version)
        REFERENCES strategy_versions(strategy_name, version)
);

CREATE TABLE IF NOT EXISTS learnings (
    seq INTEGER NOT NULL UNIQUE,
    learning_id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    statement TEXT NOT NULL,
    evidence_refs_json TEXT NOT NULL,
    confidence TEXT NOT NULL,
    record_hash TEXT NOT NULL,
    prev_hash TEXT NOT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS recommendations (
    seq INTEGER NOT NULL UNIQUE,
    recommendation_id TEXT PRIMARY KEY,
    as_of TEXT NOT NULL,
    symbol TEXT NOT NULL,
    timeframe TEXT NOT NULL,
    context_id TEXT NOT NULL REFERENCES contexts(context_id),
    action TEXT NOT NULL,
    strategy_name TEXT,
    strategy_version TEXT,
    evidence_json TEXT NOT NULL,
    risk_note TEXT NOT NULL,
    approved_by TEXT,
    record_hash TEXT NOT NULL,
    prev_hash TEXT NOT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS performance (
    seq INTEGER NOT NULL UNIQUE,
    snapshot_id TEXT PRIMARY KEY,
    strategy_name TEXT NOT NULL,
    strategy_version TEXT NOT NULL,
    symbol TEXT NOT NULL,
    timeframe TEXT NOT NULL,
    segment TEXT NOT NULL,
    n_trades INTEGER NOT NULL,
    total_return REAL,
    profit_factor REAL,
    expectancy REAL,
    max_drawdown REAL NOT NULL,
    calmar REAL,
    as_of TEXT NOT NULL,
    record_hash TEXT NOT NULL,
    prev_hash TEXT NOT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS analysis_reports (
    seq INTEGER NOT NULL UNIQUE,
    report_id TEXT PRIMARY KEY,
    strategy_name TEXT,
    strategy_version TEXT,
    symbol TEXT NOT NULL,
    timeframe TEXT NOT NULL,
    segment TEXT NOT NULL,
    summary TEXT NOT NULL,
    findings_json TEXT NOT NULL,
    evaluation_ids_json TEXT NOT NULL,
    git_commit TEXT NOT NULL,
    record_hash TEXT NOT NULL,
    prev_hash TEXT NOT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS integrity_reports (
    seq INTEGER NOT NULL UNIQUE,
    report_id TEXT PRIMARY KEY,
    checked_at TEXT NOT NULL,
    tables_json TEXT NOT NULL,
    rows_checked INTEGER NOT NULL,
    mismatches_json TEXT NOT NULL,
    chain_ok INTEGER NOT NULL,
    checkpoint_ok INTEGER NOT NULL,
    verdict TEXT NOT NULL,
    record_hash TEXT NOT NULL,
    prev_hash TEXT NOT NULL,
    created_at TEXT NOT NULL
);
"""

# Colunas de cada tabela, na ordem de criação (para o teste de
# mapeamento esquema ↔ §3.5). `schema_meta` é infraestrutura.
EXPECTED_COLUMNS = {
    "approvals": ["seq", "approval_id", "scope", "requested_by", "decided_by",
                  "decision", "decided_at", "evidence_refs_json", "record_hash",
                  "prev_hash", "created_at"],
    "approval_consumptions": ["seq", "approval_id", "consumed_by",
                              "consumed_at", "record_hash", "prev_hash",
                              "created_at"],
    "strategy_versions": ["seq", "strategy_name", "version", "rule_text",
                          "parameters_json", "required_indicators_json",
                          "signal_fn", "warm_up_lookback", "git_commit",
                          "record_hash", "prev_hash", "created_at"],
    "strategy_states": ["id", "seq", "strategy_name", "version", "old_state",
                        "new_state", "approval_id", "decided_at",
                        "record_hash", "prev_hash", "created_at"],
    "contexts": ["seq", "context_id", "symbol", "timeframe", "as_of",
                 "regime", "adx14", "realized_vol_20", "volume_ratio",
                 "warm_up_rows", "features_version", "correction_of",
                 "record_hash", "prev_hash", "created_at"],
    "hypotheses": ["seq", "hypothesis_id", "title", "statement", "origin",
                   "preregistered_at", "approval_criteria_json", "record_hash",
                   "prev_hash", "created_at"],
    "hypothesis_states": ["id", "seq", "hypothesis_id", "old_state",
                          "new_state", "approval_id", "decided_at",
                          "record_hash", "prev_hash", "created_at"],
    "experiments": ["seq", "experiment_id", "hypothesis_id", "method",
                    "segment", "costs_json", "family_m", "git_commit",
                    "status", "result_summary_json", "record_hash",
                    "prev_hash", "created_at"],
    "trades": ["seq", "trade_id", "strategy_name", "strategy_version",
               "symbol", "timeframe", "entry_time", "exit_time",
               "entry_price", "exit_price", "entry_idx", "exit_idx",
               "return_net", "return_gross", "fees", "entry_capital",
               "exit_capital", "origin", "fee_pct", "slippage_bps",
               "context_id", "experiment_id", "git_commit", "correction_of",
               "record_hash", "prev_hash", "created_at"],
    "evaluations": ["seq", "evaluation_id", "strategy_name",
                    "strategy_version", "symbol", "timeframe", "segment",
                    "method", "warm_up", "min_warm_up", "fee_pct",
                    "slippage_bps", "periods_per_year", "metrics_json",
                    "total_return", "profit_factor", "expectancy",
                    "max_drawdown", "n_trades", "r1_pvalue", "r1_n_sims",
                    "r1_seed", "bootstrap_json", "family_m", "experiment_id",
                    "git_commit", "pandas_version", "python_version",
                    "correction_of", "record_hash", "prev_hash", "created_at"],
    "learnings": ["seq", "learning_id", "title", "statement",
                  "evidence_refs_json", "confidence", "record_hash",
                  "prev_hash", "created_at"],
    "recommendations": ["seq", "recommendation_id", "as_of", "symbol",
                        "timeframe", "context_id", "action", "strategy_name",
                        "strategy_version", "evidence_json", "risk_note",
                        "approved_by", "record_hash", "prev_hash",
                        "created_at"],
    "performance": ["seq", "snapshot_id", "strategy_name",
                    "strategy_version", "symbol", "timeframe", "segment",
                    "n_trades", "total_return", "profit_factor",
                    "expectancy", "max_drawdown", "calmar", "as_of",
                    "record_hash", "prev_hash", "created_at"],
    "analysis_reports": ["seq", "report_id", "strategy_name",
                         "strategy_version", "symbol", "timeframe",
                         "segment", "summary", "findings_json",
                         "evaluation_ids_json", "git_commit", "record_hash",
                         "prev_hash", "created_at"],
    "integrity_reports": ["seq", "report_id", "checked_at", "tables_json",
                          "rows_checked", "mismatches_json", "chain_ok",
                          "checkpoint_ok", "verdict", "record_hash",
                          "prev_hash", "created_at"],
}

# Chave primária de cada tabela append-only (para `last_row_id`).
_PK = {
    "approvals": "approval_id",
    "approval_consumptions": "approval_id",  # uma linha por aprovação
    "strategy_versions": None,  # composta (strategy_name, version)
    "strategy_states": "id",
    "contexts": "context_id",
    "hypotheses": "hypothesis_id",
    "hypothesis_states": "id",
    "experiments": "experiment_id",
    "trades": "trade_id",
    "evaluations": "evaluation_id",
    "learnings": "learning_id",
    "recommendations": "recommendation_id",
    "performance": "snapshot_id",
    "analysis_reports": "report_id",
    "integrity_reports": "report_id",
}


# ---------------------------------------------------------------------------
# Classe principal
# ---------------------------------------------------------------------------

def _default_git_commit(project_root: Path, manifest_path: Path,
                        checkpoint_id: str) -> str:
    """Commit dedicado do manifesto no git; devolve o hash do commit.

    A mensagem contém o ``checkpoint_id`` (nomear o checkpoint não é
    circular: a mensagem não embute o hash no conteúdo versionado).
    Levanta ``subprocess.CalledProcessError`` se o git falhar — o
    chamador trata como commit pendente (o checkpoint continua
    válido; a memória não é bloqueada).
    """
    subprocess.run(["git", "-C", str(project_root), "add", str(manifest_path)],
                   check=True, capture_output=True, text=True)
    subprocess.run(
        ["git", "-C", str(project_root), "commit", "-m",
         f"checkpoint {checkpoint_id}"],
        check=True, capture_output=True, text=True)
    out = subprocess.run(
        ["git", "-C", str(project_root), "rev-parse", "HEAD"],
        check=True, capture_output=True, text=True)
    return out.stdout.strip()


class Memory:
    """Memória central: único dono do SQLite append-only.

    Parâmetros:
    - ``db_path``: caminho do SQLite (ex.:
      ``storage/memory/orion_memory.sqlite``).
    - ``project_root``: raiz do projeto (para o manifesto versionado
      ``docs/memory_checkpoints.json`` e o registro de restaurações).
      Padrão: três níveis acima do banco (``storage/memory/*.sqlite``
      -> raiz do projeto).
    - ``manifest_path`` / ``mirror_path``: caminhos do manifesto e do
      espelho externo. Padrão: ``<project_root>/docs/
      memory_checkpoints.json`` e ``~/.orion-anchors/
      memory_checkpoints.json``.
    - ``git_commit_fn``: função ``(project_root, manifest_path,
      checkpoint_id) -> str`` que faz o commit do manifesto e devolve
      o hash. Padrão: git por subprocesso. Injetável para testes.
    """

    def __init__(self, db_path, project_root=None, manifest_path=None,
                 mirror_path=None, git_commit_fn=None):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        if project_root is None:
            parents = self.db_path.resolve().parents
            project_root = parents[2] if len(parents) > 2 else Path.cwd()
        self.project_root = Path(project_root)
        self.manifest_path = (Path(manifest_path) if manifest_path
                              else self.project_root / "docs"
                              / "memory_checkpoints.json")
        self.mirror_path = (Path(mirror_path) if mirror_path
                            else Path.home() / ".orion-anchors"
                            / "memory_checkpoints.json")
        self._git_commit_fn = git_commit_fn or _default_git_commit
        self._lock = threading.RLock()
        self._tx_depth = 0
        # A4 (07/12/2026): bloqueio de arquivo entre processos. Cada
        # Memory detém um bloqueio COMPARTILHADO (LOCK_SH) no lockfile
        # <banco>.lock durante toda a sua vida; a restauração exige o
        # bloqueio EXCLUSIVO (LOCK_EX) e é recusada se outro processo
        # (ou outra Memory no mesmo processo) mantém o banco aberto —
        # nunca sobrescreve dados com um escritor concorrente. O
        # flock é liberado pelo SO se o processo morrer, então não
        # há bloqueio órfão. Sem fcntl (ex.: Windows), a guarda não
        # existe (limitação documentada no relatório final).
        self._lock_path = self.db_path.with_suffix(
            self.db_path.suffix + ".lock")
        self._lock_fd = None
        self._acquire_shared_lock()
        # C1 (Luffy): cache de afinidade de coluna por tabela, lido de
        # PRAGMA table_info na primeira gravação de cada tabela.
        self._column_affinities: dict = {}
        self._conn = sqlite3.connect(str(self.db_path),
                                     isolation_level=None)
        self._conn.row_factory = sqlite3.Row
        self._conn.execute("PRAGMA journal_mode=WAL")
        self._conn.execute("PRAGMA synchronous=FULL")
        self._conn.execute("PRAGMA foreign_keys=ON")
        self._init_schema()

    # -- esquema -----------------------------------------------------------

    def _init_schema(self) -> None:
        with self._lock:
            self._conn.executescript(_DDL)
            for table in APPEND_TABLES:
                self._conn.execute(
                    f"""CREATE TRIGGER IF NOT EXISTS trg_{table}_no_update
                        BEFORE UPDATE ON {table} BEGIN
                            SELECT RAISE(ABORT,
                                'tabela append-only: UPDATE proibido');
                        END""")
                self._conn.execute(
                    f"""CREATE TRIGGER IF NOT EXISTS trg_{table}_no_delete
                        BEFORE DELETE ON {table} BEGIN
                            SELECT RAISE(ABORT,
                                'tabela append-only: DELETE proibido');
                        END""")
            version = self._conn.execute("PRAGMA user_version").fetchone()[0]
            if version == 0:
                self._conn.execute(f"PRAGMA user_version={SCHEMA_VERSION}")
                self._conn.execute(
                    "INSERT OR IGNORE INTO schema_meta(key, value) "
                    "VALUES ('schema_version', ?), ('created_at', ?)",
                    (str(SCHEMA_VERSION), _now_iso()))

    def close(self) -> None:
        with self._lock:
            try:
                self._conn.close()
            finally:
                self._release_lock()

    # -- bloqueio entre processos (A4) ------------------------------------

    def _acquire_shared_lock(self) -> None:
        """Detém LOCK_SH no lockfile durante a vida da Memory."""
        if not _HAS_FCNTL or self._lock_fd is not None:
            return
        self._lock_fd = open(self._lock_path, "a+")
        try:
            # Bloqueante: se uma restauração estiver em curso (LOCK_EX),
            # a abertura espera ela terminar e abre o banco restaurado.
            fcntl.flock(self._lock_fd.fileno(), fcntl.LOCK_SH)
        except BaseException:
            self._lock_fd.close()
            self._lock_fd = None
            raise

    def _release_lock(self) -> None:
        if self._lock_fd is None:
            return
        fd, self._lock_fd = self._lock_fd, None
        try:
            fcntl.flock(fd.fileno(), fcntl.LOCK_UN)
        finally:
            fd.close()

    def _try_exclusive_lock(self) -> bool:
        """Tenta LOCK_EX sem bloquear (A4).

        True = ninguém mais mantém o banco aberto. False = há um
        leitor/escritor concorrente (ou a restauração de outro
        processo em curso). Sem fcntl, devolve True (sem guarda).
        """
        if not _HAS_FCNTL or self._lock_fd is None:
            return True
        try:
            fcntl.flock(self._lock_fd.fileno(),
                        fcntl.LOCK_EX | fcntl.LOCK_NB)
            return True
        except BlockingIOError:
            return False

    def _downgrade_to_shared_lock(self) -> None:
        if not _HAS_FCNTL or self._lock_fd is None:
            return
        fcntl.flock(self._lock_fd.fileno(), fcntl.LOCK_SH)

    @contextmanager
    def _exclusive_restore_lock(self):
        """Guarda A4: a restauração exige LOCK_EX.

        Se outro processo (ou outra Memory) mantém o banco aberto, a
        restauração é recusada ANTES de tocar em qualquer arquivo —
        nunca sobrescreve dados com um escritor concorrente. Ao fim
        (sucesso ou falha), volta a LOCK_SH.
        """
        self._acquire_shared_lock()
        if not self._try_exclusive_lock():
            raise RestoreError(
                "restauração recusada: outro processo mantém o banco "
                "aberto (escritor concorrente); feche-o e tente de novo")
        try:
            yield
        finally:
            self._downgrade_to_shared_lock()

    # -- modo somente-leitura ----------------------------------------------

    @property
    def read_only(self) -> bool:
        row = self._conn.execute(
            "SELECT value FROM schema_meta WHERE key='read_only'"
        ).fetchone()
        return row is not None and row[0] == "1"

    def _set_read_only(self, value: bool) -> None:
        self._conn.execute(
            "INSERT INTO schema_meta(key, value) VALUES ('read_only', ?) "
            "ON CONFLICT(key) DO UPDATE SET value=excluded.value",
            ("1" if value else "0",))

    def clear_read_only(self) -> None:
        """Libera o modo somente-leitura.

        SOMENTE por decisão humana (Kaua/Atlas), depois de investigar
        a falha que o causou. Não há registro automático desta ação
        dentro do banco — a decisão vive fora dele (a restauração, se
        houve, é registrada em ``docs/memory_restores.md``).
        """
        with self._lock:
            self._set_read_only(False)

    # -- transações ----------------------------------------------------------

    @contextmanager
    def transaction(self):
        """Um append = uma transação; erro faz ROLLBACK (§3.6).

        Anexos podem aninhar: um append chamado dentro de uma
        transação existente usa a transação externa (é assim que o
        registro inicial de uma estratégia — versão + primeiro
        evento — é atômico, §4.4).
        """
        with self._lock:
            if self._tx_depth == 0:
                self._conn.execute("BEGIN IMMEDIATE")
            self._tx_depth += 1
            try:
                yield
            except BaseException:
                self._tx_depth -= 1
                if self._tx_depth == 0:
                    self._conn.execute("ROLLBACK")
                raise
            else:
                self._tx_depth -= 1
                if self._tx_depth == 0:
                    self._conn.execute("COMMIT")

    # -- append interno ------------------------------------------------------

    def _normalize(self, value):
        """Normaliza um valor para armazenamento e hash.

        - bool -> int (0/1): o SQLite devolve INTEGER na leitura, e o
          hash precisa ser idêntico na escrita e na verificação.
        - datetime -> ISO-8601 UTC com ``Z`` (string armazenada).
        - FrozenDict/Mapping/tuple/list/dataclass -> JSON canônico
          (string armazenada; os ``*_json`` já nascem canônicos).
        - float NaN -> ValueError: o SQLite grava NaN como NULL, o
          que quebraria a cadeia na verificação (o valor lido seria
          diferente do hashado). ``inf`` é preservado pelo SQLite
          como REAL e é aceito.
        """
        # Tipos NumPy (Atlas, 07/12/2026): escalares numpy (np.int64,
        # np.float32, np.bool_ ...) não são int/float Python e o JSON
        # canônico não os serializa (TypeError no hash). Converte para
        # o escalar nativo ANTES do hash; NaN continua rejeitado pela
        # regra do float abaixo. Arrays numpy não são escalares e
        # continuam rejeitados.
        if type(value).__module__.startswith("numpy"):
            try:
                import numpy as _numpy
            except ImportError:
                raise ValueError(
                    "valor numpy não pode ser persistido sem numpy "
                    f"instalado: {value!r}")
            # R4: np.datetime64 NÃO passa pelo .item() genérico (ver
            # datetime64_to_iso em contracts.py) — é interceptado
            # antes.
            if isinstance(value, _numpy.datetime64):
                return datetime64_to_iso(value)
            if isinstance(value, _numpy.generic):
                return self._normalize(value.item())
            raise ValueError(
                f"valor numpy não-escalar {value!r} não pode ser "
                "persistido na memória; use escalares Python")
        if isinstance(value, bool):
            return int(value)
        if isinstance(value, float):
            import math as _math
            if _math.isnan(value):
                raise ValueError(
                    "NaN não pode ser persistido na memória: o SQLite o "
                    "grava como NULL e a cadeia de hashes quebraria; use "
                    "None para ausência de valor")
            return value
        if isinstance(value, datetime):
            return _dt_to_iso(value)
        if isinstance(value, (dict, list, tuple)) or hasattr(value, "_data"):
            return canonical_json(value)
        if value is not None and hasattr(value, "__dataclass_fields__"):
            return canonical_json(value)
        return value

    def _column_affinity(self, table: str) -> dict:
        """Afinidade SQLite de cada coluna da tabela (cache por tabela).

        Lida de ``PRAGMA table_info`` e reduzida às regras de
        afinidade do SQLite: tipo declarado contendo ``INT`` ->
        INTEGER; contendo ``REAL``, ``FLOA`` ou ``DOUB`` -> REAL.
        Demais colunas (TEXT e outras) não entram no mapa — não há
        coerção numérica para elas.
        """
        cached = self._column_affinities.get(table)
        if cached is None:
            cached = {}
            for row in self._conn.execute(f"PRAGMA table_info({table})"):
                declared = (row["type"] or "").upper()
                if "INT" in declared:
                    cached[row["name"]] = "INTEGER"
                elif ("REAL" in declared or "FLOA" in declared
                        or "DOUB" in declared):
                    cached[row["name"]] = "REAL"
            self._column_affinities[table] = cached
        return cached

    def _append(self, table: str, fields: dict, correction_of=None,
                force: bool = False) -> dict:
        """Núcleo do append: seq, created_at, prev_hash, record_hash.

        ``fields`` traz TODOS os campos de negócio da linha (já
        normalizados para armazenamento, exceto envelope). O envelope
        (``seq``, ``prev_hash``, ``created_at``, ``correction_of``) é
        gerado aqui, dentro da transação, ANTES do hash. Devolve
        ``{"seq", "record_hash", "created_at", "row_id"}``.

        ``force=True`` só é usado por ``verify_integrity()`` para
        persistir o próprio relatório quando a memória já está em
        modo somente-leitura: o relatório de verificação é a única
        escrita permitida nesse estado, porque cada verificação deve
        persistir o seu relatório (§3.6).
        """
        if self.read_only and not force:
            raise MemoryReadOnlyError(
                "memória em modo somente-leitura (falha de integridade "
                "não resolvida por decisão humana); nenhum append é aceito")
        with self.transaction():
            row = {k: self._normalize(v) for k, v in fields.items()}
            max_seq = self._conn.execute(
                f"SELECT MAX(seq) FROM {table}").fetchone()[0]
            seq = (max_seq or 0) + 1
            last = self._conn.execute(
                f"SELECT record_hash FROM {table} ORDER BY seq DESC LIMIT 1"
            ).fetchone()
            prev_hash = last[0] if last else GENESIS_HASH
            created_at = _now_iso()
            row["seq"] = seq
            row["prev_hash"] = prev_hash
            row["created_at"] = created_at
            if table in _CORRECTION_TABLES:
                row["correction_of"] = correction_of
            # Tabelas de log: o `id` é atribuído pela memória como
            # max(id)+1 na mesma transação, ANTES do hash — o hash
            # cobre a chave primária (§3.4) e o AUTOINCREMENT não
            # permitiria conhecê-la antes de inserir.
            assigned_id = None
            if table in ("strategy_states", "hypothesis_states"):
                max_id = self._conn.execute(
                    f"SELECT MAX(id) FROM {table}").fetchone()[0]
                assigned_id = (max_id or 0) + 1
                row["id"] = assigned_id
            # C1 (Luffy): normalização por afinidade da coluna ANTES
            # do hash. O SQLite converte int -> REAL e float integral
            # -> INTEGER na inserção; sem coerção aqui, _check_chain
            # recalcula o hash com o valor pós-conversão e a cadeia
            # quebra sem nenhuma adulteração.
            affinities = self._column_affinity(table)
            for column, value in list(row.items()):
                affinity = affinities.get(column)
                if affinity == "REAL":
                    if isinstance(value, int):
                        row[column] = float(value)
                elif affinity == "INTEGER":
                    if isinstance(value, float):
                        if value.is_integer():
                            row[column] = int(value)
                        else:
                            raise ValueError(
                                f"valor não-inteiro {value!r} não pode "
                                f"ser persistido na coluna INTEGER "
                                f"{table}.{column}")
            record_hash = _sha256_hex(canonical_json(
                {k: v for k, v in row.items()}))
            row["record_hash"] = record_hash
            columns = ", ".join(row.keys())
            placeholders = ", ".join("?" for _ in row)
            cur = self._conn.execute(
                f"INSERT INTO {table} ({columns}) VALUES ({placeholders})",
                tuple(row.values()))
            row_id = (assigned_id if assigned_id is not None
                      else cur.lastrowid)
            return {"seq": seq, "record_hash": record_hash,
                    "created_at": created_at, "row_id": row_id}

    # -- mapeamentos contrato -> campos (§3.5) -------------------------------

    @staticmethod
    def _trade_fields(trade: TradeRecord) -> dict:
        return {
            "trade_id": trade.trade_id,
            "strategy_name": trade.strategy_name,
            "strategy_version": trade.strategy_version,
            "symbol": trade.symbol,
            "timeframe": trade.timeframe,
            "entry_time": trade.entry_time,
            "exit_time": trade.exit_time,
            "entry_price": trade.entry_price,
            "exit_price": trade.exit_price,
            "entry_idx": trade.entry_idx,
            "exit_idx": trade.exit_idx,
            "return_net": trade.return_net,
            "return_gross": trade.return_gross,
            "fees": trade.fees,
            "entry_capital": trade.entry_capital,
            "exit_capital": trade.exit_capital,
            "origin": trade.origin,
            "fee_pct": trade.costs.fee_pct,
            "slippage_bps": trade.costs.slippage_bps,
            "context_id": trade.context_id,
            "experiment_id": trade.experiment_id,
            "git_commit": trade.git_commit,
        }

    @staticmethod
    def _metrics_dict(metrics: Metrics) -> dict:
        return {
            "total_return": metrics.total_return,
            "total_return_gross": metrics.total_return_gross,
            "total_fees": metrics.total_fees,
            "n_trades": metrics.n_trades,
            "win_rate": metrics.win_rate,
            "win_rate_ci": metrics.win_rate_ci,
            "win_rate_pvalue": metrics.win_rate_pvalue,
            "sharpe_ratio": metrics.sharpe_ratio,
            "sortino_ratio": metrics.sortino_ratio,
            "profit_factor": metrics.profit_factor,
            "expectancy": metrics.expectancy,
            "expectancy_value": metrics.expectancy_value,
            "max_drawdown": metrics.max_drawdown,
            "calmar_ratio": metrics.calmar_ratio,
            "buy_and_hold_return": metrics.buy_and_hold_return,
            "buy_and_hold_diluted": metrics.buy_and_hold_diluted,
            "time_in_market": metrics.time_in_market,
            "outperformance": metrics.outperformance,
            "outperformance_diluted": metrics.outperformance_diluted,
        }

    @staticmethod
    def _bootstrap_dict(bootstrap: BootstrapResult | None) -> dict | None:
        if bootstrap is None:
            return None
        return {
            "observed_expectancy": bootstrap.observed_expectancy,
            "ci_low": bootstrap.ci_low,
            "ci_high": bootstrap.ci_high,
            "ci": bootstrap.ci,
            "n_months": bootstrap.n_months,
            "n_resamples": bootstrap.n_resamples,
            "seed": bootstrap.seed,
        }

    def _evaluation_fields(self, ev: EvaluationRecord) -> dict:
        metrics = self._metrics_dict(ev.metrics)
        return {
            "evaluation_id": ev.evaluation_id,
            "strategy_name": ev.strategy_name,
            "strategy_version": ev.strategy_version,
            "symbol": ev.symbol,
            "timeframe": ev.timeframe,
            "segment": ev.segment,
            "method": ev.method,
            "warm_up": ev.warm_up,
            "min_warm_up": ev.min_warm_up,
            "fee_pct": ev.costs.fee_pct,
            "slippage_bps": ev.costs.slippage_bps,
            "periods_per_year": ev.periods_per_year,
            "metrics_json": metrics,
            "total_return": metrics["total_return"],
            "profit_factor": metrics["profit_factor"],
            "expectancy": metrics["expectancy"],
            "max_drawdown": metrics["max_drawdown"],
            "n_trades": metrics["n_trades"],
            "r1_pvalue": ev.r1_pvalue,
            "r1_n_sims": ev.r1_n_sims,
            "r1_seed": ev.r1_seed,
            "bootstrap_json": self._bootstrap_dict(ev.bootstrap),
            "family_m": ev.family_m,
            "experiment_id": ev.experiment_id,
            "git_commit": ev.git_commit,
            "pandas_version": ev.pandas_version,
            "python_version": ev.python_version,
        }

    # -- funções de escrita (§2.8) ------------------------------------------

    def append_trade(self, trade: TradeRecord) -> str:
        """Persiste um TradeRecord; devolve o ``trade_id``."""
        self._append("trades", self._trade_fields(trade))
        return trade.trade_id

    def correct_trade(self, trade_id: str, corrected: TradeRecord) -> str:
        """Corrige um trade SEM alterar a linha original (§3.4).

        Insere a correção com ``correction_of = trade_id`` e devolve
        o novo ``trade_id``. A linha original permanece intacta.
        """
        if self.get_row("trades", "trade_id", trade_id) is None:
            raise ValueError(f"trade original não encontrado: {trade_id}")
        self._append("trades", self._trade_fields(corrected),
                     correction_of=trade_id)
        return corrected.trade_id

    def append_evaluation(self, ev: EvaluationRecord) -> str:
        """Persiste um EvaluationRecord; devolve o ``evaluation_id``."""
        self._append("evaluations", self._evaluation_fields(ev))
        return ev.evaluation_id

    def append_context(self, ctx: MarketContext) -> str:
        """Persiste um MarketContext; devolve o ``context_id``."""
        self._append("contexts", {
            "context_id": ctx.context_id,
            "symbol": ctx.symbol,
            "timeframe": ctx.timeframe,
            "as_of": ctx.as_of,
            "regime": ctx.regime,
            "adx14": ctx.adx14,
            "realized_vol_20": ctx.realized_vol_20,
            "volume_ratio": ctx.volume_ratio,
            "warm_up_rows": ctx.warm_up_rows,
            "features_version": ctx.features_version,
        })
        return ctx.context_id

    def append_hypothesis(self, h: HypothesisRecord) -> str:
        """Persiste um HypothesisRecord; devolve o ``hypothesis_id``.

        ``experiment_ids`` é DERIVADO (consulta reversa em
        ``experiments.hypothesis_id``) e não é coluna (§3.5).
        """
        self._append("hypotheses", {
            "hypothesis_id": h.hypothesis_id,
            "title": h.title,
            "statement": h.statement,
            "origin": h.origin,
            "preregistered_at": h.preregistered_at,
            "approval_criteria_json": h.approval_criteria,
        })
        return h.hypothesis_id

    def append_hypothesis_state(self, s: HypothesisState) -> int:
        """Persiste um evento em ``hypothesis_states``; devolve o id."""
        result = self._append("hypothesis_states", {
            "hypothesis_id": s.hypothesis_id,
            "old_state": s.old_state,
            "new_state": s.new_state,
            "approval_id": s.approval_id,
            "decided_at": s.decided_at,
        })
        return result["row_id"]

    def append_recommendation(self, rec: RecommendationRecord) -> str:
        """Persiste um RecommendationRecord; devolve o id."""
        self._append("recommendations", {
            "recommendation_id": rec.recommendation_id,
            "as_of": rec.as_of,
            "symbol": rec.symbol,
            "timeframe": rec.timeframe,
            "context_id": rec.context_id,
            "action": rec.action,
            "strategy_name": rec.strategy_name,
            "strategy_version": rec.strategy_version,
            "evidence_json": rec.evidence_summary,
            "risk_note": rec.risk_note,
            "approved_by": rec.approved_by,
        })
        return rec.recommendation_id

    def append_approval(self, ap: ApprovalRecord) -> str:
        """Persiste um ApprovalRecord; devolve o ``approval_id``.

        I2/I3 (07/12/2026): ``action_id`` e ``phase_id`` são
        serializados como marcadores reservados em
        ``evidence_refs_json`` (``"action:<id>"`` /
        ``"phase:<id>"``) — cobertos pelo ``record_hash`` da
        própria aprovação, portanto à prova de adulteração. NÃO há
        coluna nova em ``approvals``: um ``ALTER TABLE ADD COLUMN``
        mudaria o JSON hashado das linhas existentes e quebraria a
        cadeia do banco real (verificado empiricamente em
        /tmp/test_alter2.py), e a história append-only não pode ser
        reescrita. ``get_approval`` reconstrói os campos a partir
        dos marcadores.
        """
        refs = list(ap.evidence_refs)
        if ap.action_id:
            refs.append(f"action:{ap.action_id}")
        if ap.phase_id:
            refs.append(f"phase:{ap.phase_id}")
        self._append("approvals", {
            "approval_id": ap.approval_id,
            "scope": ap.scope,
            "requested_by": ap.requested_by,
            "decided_by": ap.decided_by,
            "decision": ap.decision,
            "decided_at": ap.decided_at,
            "evidence_refs_json": tuple(refs),
        })
        return ap.approval_id

    def is_approval_consumed(self, approval_id: str) -> bool:
        """A aprovação já foi consumida por uma ação? (I2, uso único)"""
        row = self._conn.execute(
            "SELECT 1 FROM approval_consumptions "
            "WHERE approval_id = ? LIMIT 1",
            (approval_id,)).fetchone()
        return row is not None

    def consume_approval(self, approval_id: str, consumed_by: str) -> dict:
        """Registra o consumo de uma aprovação (I2, uso único).

        Append-only, encadeado por hash como as demais tabelas de
        log. Segunda tentativa com o mesmo ``approval_id`` é
        recusada com ``ValueError``. Deve ser chamado DENTRO da
        transação da ação autorizada, para que consumo e ação sejam
        atômicos: se a ação falhar, o consumo é desfeito pelo
        rollback.
        """
        if self.is_approval_consumed(approval_id):
            raise ValueError(
                f"ApprovalRecord {approval_id} já foi consumido "
                f"(uso único, I2)")
        return self._append("approval_consumptions", {
            "approval_id": approval_id,
            "consumed_by": consumed_by,
            "consumed_at": datetime.now(timezone.utc),
        })

    def append_learning(self, learning: LearningRecord) -> str:
        """Persiste um LearningRecord; devolve o ``learning_id``."""
        self._append("learnings", {
            "learning_id": learning.learning_id,
            "title": learning.title,
            "statement": learning.statement,
            "evidence_refs_json": learning.evidence_refs,
            "confidence": learning.confidence,
        })
        return learning.learning_id

    def append_experiment(self, exp: ExperimentRecord) -> str:
        """Persiste um ExperimentRecord; devolve o ``experiment_id``."""
        self._append("experiments", {
            "experiment_id": exp.experiment_id,
            "hypothesis_id": exp.hypothesis_id,
            "method": exp.method,
            "segment": exp.segment,
            "costs_json": {"fee_pct": exp.costs.fee_pct,
                           "slippage_bps": exp.costs.slippage_bps},
            "family_m": exp.family_m,
            "git_commit": exp.git_commit,
            "status": exp.status,
            "result_summary_json": exp.result_summary,
        })
        return exp.experiment_id

    def append_analysis_report(self, rep: AnalysisReport) -> str:
        """Persiste um AnalysisReport; devolve o ``report_id``."""
        self._append("analysis_reports", {
            "report_id": rep.report_id,
            "strategy_name": rep.strategy_name,
            "strategy_version": rep.strategy_version,
            "symbol": rep.symbol,
            "timeframe": rep.timeframe,
            "segment": rep.segment,
            "summary": rep.summary,
            "findings_json": rep.findings,
            "evaluation_ids_json": rep.evaluation_ids,
            "git_commit": rep.git_commit,
        })
        return rep.report_id

    def append_integrity_report(self, rep: IntegrityReport) -> str:
        """Persiste um IntegrityReport; devolve o ``report_id``.

        Uso normal: só ``verify_integrity()`` persiste relatórios
        (ele usa o caminho interno com ``force=True``, porque o
        relatório deve ser persistido mesmo quando a memória já
        está em modo somente-leitura — é a única escrita permitida
        nesse estado, §3.6).
        """
        self._append("integrity_reports", {
            "report_id": rep.report_id,
            "checked_at": rep.checked_at,
            "tables_json": rep.tables,
            "rows_checked": rep.rows_checked,
            "mismatches_json": rep.mismatches,
            "chain_ok": rep.chain_ok,
            "checkpoint_ok": rep.checkpoint_ok,
            "verdict": rep.verdict,
        })
        return rep.report_id

    def _persist_integrity_report(self, rep: IntegrityReport) -> str:
        """Persiste o relatório da verificação em curso (interno).

        Mesmo em modo somente-leitura: cada verificação persiste o
        seu relatório (§3.6). A linha do próprio relatório NÃO foi
        verificada nesta execução — ela será conferida na verificação
        seguinte (observação do Atlas).
        """
        self._append("integrity_reports", {
            "report_id": rep.report_id,
            "checked_at": rep.checked_at,
            "tables_json": rep.tables,
            "rows_checked": rep.rows_checked,
            "mismatches_json": rep.mismatches,
            "chain_ok": rep.chain_ok,
            "checkpoint_ok": rep.checkpoint_ok,
            "verdict": rep.verdict,
        }, force=True)
        return rep.report_id

    def append_strategy_version(self, v: StrategyVersion) -> None:
        """Persiste um StrategyVersion (sem campo de estado, §4.2)."""
        self._append("strategy_versions", {
            "strategy_name": v.strategy_name,
            "version": v.version,
            "rule_text": v.rule_text,
            "parameters_json": v.parameters,
            "required_indicators_json": v.required_indicators,
            "signal_fn": v.signal_fn,
            "warm_up_lookback": v.warm_up_lookback,
            "git_commit": v.git_commit,
        })

    def append_strategy_state(self, s: StrategyState) -> int:
        """Persiste um evento em ``strategy_states``; devolve o id."""
        result = self._append("strategy_states", {
            "strategy_name": s.strategy_name,
            "version": s.version,
            "old_state": s.old_state,
            "new_state": s.new_state,
            "approval_id": s.approval_id,
            "decided_at": s.decided_at,
        })
        return result["row_id"]

    def append_performance_snapshot(self, s: PerformanceSnapshot) -> str:
        """Persiste um PerformanceSnapshot; devolve o ``snapshot_id``."""
        self._append("performance", {
            "snapshot_id": s.snapshot_id,
            "strategy_name": s.strategy_name,
            "strategy_version": s.strategy_version,
            "symbol": s.symbol,
            "timeframe": s.timeframe,
            "segment": s.segment,
            "n_trades": s.n_trades,
            "total_return": s.total_return,
            "profit_factor": s.profit_factor,
            "expectancy": s.expectancy,
            "max_drawdown": s.max_drawdown,
            "calmar": s.calmar,
            "as_of": s.as_of,
        })
        return s.snapshot_id


    # -- leituras --------------------------------------------------------------

    def get_row(self, table: str, pk_column: str, pk_value) -> dict | None:
        """Uma linha como dict (valores armazenados), ou None."""
        row = self._conn.execute(
            f"SELECT * FROM {table} WHERE {pk_column} = ?", (pk_value,)
        ).fetchone()
        return dict(row) if row else None

    def fetch_all(self, table: str) -> list:
        """Todas as linhas de uma tabela, em ordem de ``seq``."""
        rows = self._conn.execute(
            f"SELECT * FROM {table} ORDER BY seq ASC").fetchall()
        return [dict(r) for r in rows]

    def count(self, table: str) -> int:
        return self._conn.execute(
            f"SELECT COUNT(*) FROM {table}").fetchone()[0]

    def max_seq(self, table: str) -> int:
        value = self._conn.execute(
            f"SELECT MAX(seq) FROM {table}").fetchone()[0]
        return value or 0

    def last_record_hash(self, table: str) -> str:
        row = self._conn.execute(
            f"SELECT record_hash FROM {table} ORDER BY seq DESC LIMIT 1"
        ).fetchone()
        return row[0] if row else GENESIS_HASH

    def get_strategy_version(self, name: str,
                             version: str) -> StrategyVersion | None:
        row = self._conn.execute(
            "SELECT * FROM strategy_versions "
            "WHERE strategy_name = ? AND version = ?",
            (name, version)).fetchone()
        row = dict(row) if row else None
        if row is None:
            return None
        return StrategyVersion(
            strategy_name=row["strategy_name"],
            version=row["version"],
            rule_text=row["rule_text"],
            parameters=json.loads(row["parameters_json"]),
            required_indicators=tuple(
                json.loads(row["required_indicators_json"])),
            signal_fn=row["signal_fn"],
            warm_up_lookback=row["warm_up_lookback"],
            git_commit=row["git_commit"],
            created_at=_iso_to_dt(row["created_at"]),
        )

    def list_strategy_versions(self) -> list:
        rows = self._conn.execute(
            "SELECT * FROM strategy_versions ORDER BY seq ASC").fetchall()
        return [self.get_strategy_version(r["strategy_name"], r["version"])
                for r in rows]

    def get_strategy_state_by_id(self, state_id: int) -> StrategyState | None:
        row = self.get_row("strategy_states", "id", state_id)
        if row is None:
            return None
        return StrategyState(
            state_id=row["id"],
            strategy_name=row["strategy_name"],
            version=row["version"],
            old_state=row["old_state"],
            new_state=row["new_state"],
            approval_id=row["approval_id"],
            decided_at=_iso_to_dt(row["decided_at"]),
            created_at=_iso_to_dt(row["created_at"]),
        )

    def strategy_state_events(self, name: str, version: str) -> list:
        """Eventos de estado de uma versão, em ordem de ``seq``."""
        rows = self._conn.execute(
            "SELECT * FROM strategy_states "
            "WHERE strategy_name = ? AND version = ? ORDER BY seq ASC",
            (name, version)).fetchall()
        return [self.get_strategy_state_by_id(r["id"]) for r in rows]

    def current_strategy_state(self, name: str, version: str) -> str | None:
        """Estado atual = ``new_state`` do evento de MAIOR ``seq`` (§4.2).

        Nunca de maior ``id``: o ``id`` é só identificador interno.
        Sem eventos, a versão não tem estado (None).
        """
        row = self._conn.execute(
            "SELECT new_state FROM strategy_states "
            "WHERE strategy_name = ? AND version = ? "
            "ORDER BY seq DESC LIMIT 1", (name, version)).fetchone()
        return row[0] if row else None

    def get_hypothesis_state_by_id(self, state_id: int) -> HypothesisState | None:
        row = self.get_row("hypothesis_states", "id", state_id)
        if row is None:
            return None
        return HypothesisState(
            state_id=row["id"],
            hypothesis_id=row["hypothesis_id"],
            old_state=row["old_state"],
            new_state=row["new_state"],
            approval_id=row["approval_id"],
            decided_at=_iso_to_dt(row["decided_at"]),
            created_at=_iso_to_dt(row["created_at"]),
        )

    def hypothesis_state_events(self, hypothesis_id: str) -> list:
        """Eventos de estado de uma hipótese, em ordem de ``seq``."""
        rows = self._conn.execute(
            "SELECT * FROM hypothesis_states WHERE hypothesis_id = ? "
            "ORDER BY seq ASC", (hypothesis_id,)).fetchall()
        return [self.get_hypothesis_state_by_id(r["id"]) for r in rows]

    def current_hypothesis_state(self, hypothesis_id: str) -> str | None:
        """Estado atual = ``new_state`` do evento de MAIOR ``seq`` (§2.16)."""
        row = self._conn.execute(
            "SELECT new_state FROM hypothesis_states "
            "WHERE hypothesis_id = ? ORDER BY seq DESC LIMIT 1",
            (hypothesis_id,)).fetchone()
        return row[0] if row else None

    def get_approval(self, approval_id: str) -> ApprovalRecord | None:
        row = self.get_row("approvals", "approval_id", approval_id)
        if row is None:
            return None
        refs = json.loads(row["evidence_refs_json"])
        action_id = None
        phase_id = None
        evidence = []
        for ref in refs:
            if isinstance(ref, str) and ref.startswith("action:"):
                # R1 (07/12/2026): marcador malformado (valor vazio)
                # ou conflitante (dois valores distintos) é registro
                # corrompido — falhar fechado, nunca adivinhar o
                # vínculo. Marcadores idênticos repetidos são
                # idempotentes (vale um só).
                value = ref[len("action:"):]
                if not value:
                    raise ValueError(
                        f"ApprovalRecord {approval_id}: marcador "
                        f"'action:' malformado (valor vazio)")
                if action_id is not None and action_id != value:
                    raise ValueError(
                        f"ApprovalRecord {approval_id}: marcadores "
                        f"'action:' conflitantes ({action_id!r} vs "
                        f"{value!r})")
                action_id = value
            elif isinstance(ref, str) and ref.startswith("phase:"):
                value = ref[len("phase:"):]
                if not value:
                    raise ValueError(
                        f"ApprovalRecord {approval_id}: marcador "
                        f"'phase:' malformado (valor vazio)")
                if phase_id is not None and phase_id != value:
                    raise ValueError(
                        f"ApprovalRecord {approval_id}: marcadores "
                        f"'phase:' conflitantes ({phase_id!r} vs "
                        f"{value!r})")
                phase_id = value
            else:
                evidence.append(ref)
        return ApprovalRecord(
            approval_id=row["approval_id"],
            scope=row["scope"],
            requested_by=row["requested_by"],
            decided_by=row["decided_by"],
            decision=row["decision"],
            decided_at=_iso_to_dt(row["decided_at"]),
            evidence_refs=tuple(evidence),
            action_id=action_id,
            phase_id=phase_id,
        )

    def has_approval(self, scope: str, phase_id: str | None = None,
                     action_id: str | None = None) -> bool:
        """Existe um ApprovalRecord APROVADO com o escopo exato?

        I2/I3 (07/12/2026): ``phase_id`` e ``action_id``, quando
        informados, exigem correspondência EXATA com os marcadores
        da aprovação (``"phase:<id>"`` / ``"action:<id>"``) — nunca
        substring. Uma aprovação sem o marcador exigido NÃO autoriza
        (é o caso das aprovações legadas da semente). O antigo
        parâmetro ``evidence_contains`` (substring) foi removido: a
        validação de fase é sempre por igualdade exata.
        """
        rows = self._conn.execute(
            "SELECT evidence_refs_json FROM approvals "
            "WHERE scope = ? AND decision = 'aprovado'",
            (scope,)).fetchall()
        for r in rows:
            refs = json.loads(r[0])
            if phase_id is not None and f"phase:{phase_id}" not in refs:
                continue
            if action_id is not None and f"action:{action_id}" not in refs:
                continue
            return True
        return False

    # -- verificação de integridade (§3.4) ------------------------------------

    def _check_chain(self, conn, table: str, mismatches: list) -> int:
        """Passo 1: cadeia de uma tabela em ordem de ``seq``.

        Confere consecutividade a partir de 1, recalcula o
        ``record_hash`` do JSON canônico de todos os campos
        persistidos exceto o próprio ``record_hash`` e confere o
        ``prev_hash``. Devolve o número de linhas verificadas.
        """
        rows = conn.execute(
            f"SELECT * FROM {table} ORDER BY seq ASC").fetchall()
        expected_seq = 1
        prev_hash = GENESIS_HASH
        for row in rows:
            row = dict(row)
            seq = row["seq"]
            if seq != expected_seq:
                mismatches.append(
                    f"{table}: seq fora de sequência — esperado "
                    f"{expected_seq}, encontrado {seq}")
            expected_seq = seq + 1
            if row["prev_hash"] != prev_hash:
                mismatches.append(
                    f"{table}: prev_hash divergente em seq={seq} — "
                    f"esperado o record_hash da linha de seq={seq - 1}")
            stored_hash = row.pop("record_hash")
            recomputed = _sha256_hex(canonical_json(row))
            if recomputed != stored_hash:
                mismatches.append(
                    f"{table}: record_hash divergente em seq={seq} "
                    f"(linha adulterada ou corrompida)")
            prev_hash = stored_hash
        return len(rows)

    def _check_derived_copies(self, conn, mismatches: list) -> None:
        """Passo 2 (parte): cópias derivadas em ``evaluations``."""
        rows = conn.execute(
            "SELECT seq, total_return, profit_factor, expectancy, "
            "max_drawdown, n_trades, metrics_json FROM evaluations"
        ).fetchall()
        for row in rows:
            metrics = json.loads(row["metrics_json"])
            for column in ("total_return", "profit_factor", "expectancy",
                           "max_drawdown", "n_trades"):
                if row[column] != metrics[column]:
                    mismatches.append(
                        f"evaluations: cópia derivada {column} divergente "
                        f"de metrics_json em seq={row['seq']}")

    def _latest_checkpoints(self) -> dict:
        """Última entrada de checkpoint por tabela.

        Fonte: o espelho externo (prevalece, §3.4); se o espelho não
        existir ou estiver vazio, o manifesto. Devolve
        ``{tabela: entrada}`` (a mais recente por ``created_at``).
        """
        for path in (self.mirror_path, self.manifest_path):
            data = _load_json_file(path)
            entries = data.get("entries", [])
            if not entries:
                continue
            latest: dict = {}
            for entry in entries:
                table = entry["table"]
                if (table not in latest
                        or entry["created_at"] > latest[table]["created_at"]):
                    latest[table] = entry
            return latest
        return {}

    def _check_checkpoint_points(self, conn, latest: dict,
                                 mismatches: list) -> None:
        """Passo 3: o ponto do checkpoint está na cadeia?"""
        for table, entry in latest.items():
            if table not in APPEND_TABLES:
                continue
            rows = entry["rows"]
            max_seq = conn.execute(
                f"SELECT MAX(seq) FROM {table}").fetchone()[0] or 0
            if rows > max_seq:
                mismatches.append(
                    f"checkpoint {table}: rows do checkpoint ({rows}) maior "
                    f"que o seq máximo do banco ({max_seq}) — linhas sumiram")
                continue
            if rows == 0:
                if entry["last_record_hash"] != GENESIS_HASH:
                    mismatches.append(
                        f"checkpoint {table}: tabela vazia mas "
                        f"last_record_hash não é a gênese")
                continue
            row = conn.execute(
                f"SELECT record_hash FROM {table} WHERE seq = ?",
                (rows,)).fetchone()
            if row is None or row[0] != entry["last_record_hash"]:
                mismatches.append(
                    f"checkpoint {table}: o hash do ponto (seq={rows}) "
                    f"não aparece na cadeia")

    def _check_manifest_mirror(self, mismatches: list) -> None:
        """Passo 4: manifesto × espelho, SÓ nos campos de conteúdo.

        O ``publication_commit`` existe só no espelho e é ignorado
        nesta comparação. Um ``publication_commit`` nulo (publicação
        pendente) NÃO é divergência. Se o espelho tiver entradas que
        o manifesto não tem, o espelho prevalece (o manifesto pode
        ser reconstruído) — registrado como divergência, não como
        falha de cadeia. Se o manifesto tiver entradas que o espelho
        não tem, é falha de integridade (edição manual ou
        adulteração).
        """
        manifest = _load_json_file(self.manifest_path).get("entries", [])
        mirror = _load_json_file(self.mirror_path).get("entries", [])

        def content_key(entry: dict) -> tuple:
            return (entry["table"], entry["last_record_hash"])

        def content_fields(entry: dict) -> dict:
            return {k: v for k, v in entry.items()
                    if k != "publication_commit"}

        manifest_by_key = {content_key(e): e for e in manifest}
        mirror_by_key = {content_key(e): e for e in mirror}
        for key, entry in mirror_by_key.items():
            if key not in manifest_by_key:
                mismatches.append(
                    f"checkpoint: espelho tem entrada que o manifesto não "
                    f"tem ({entry['table']}, seq={entry['rows']}) — o "
                    f"espelho prevalece; reconstruir o manifesto")
            elif content_fields(entry) != content_fields(manifest_by_key[key]):
                mismatches.append(
                    f"checkpoint: entrada divergente entre manifesto e "
                    f"espelho ({entry['table']}, seq={entry['rows']})")
        for key, entry in manifest_by_key.items():
            if key not in mirror_by_key:
                mismatches.append(
                    f"checkpoint: manifesto tem entrada que o espelho não "
                    f"tem ({entry['table']}, seq={entry['rows']}) — falha "
                    f"de integridade (edição manual ou adulteração)")

    def _run_checks(self, conn, checkpoint_override: dict | None = None):
        """Executa os passos 1–4 da verificação sobre uma conexão.

        Devolve ``(rows_checked, mismatches, chain_ok, checkpoint_ok)``.
        ``checkpoint_override`` substitui os checkpoints do
        manifesto/espelho (usado pela restauração, §3.6 passo 4:
        compara-se a ponta com o checkpoint do SIDECAR do backup,
        não com o último do manifesto).
        """
        mismatches: list = []
        rows_checked = 0
        for table in APPEND_TABLES:
            rows_checked += self._check_chain(conn, table, mismatches)
        fk_rows = conn.execute("PRAGMA foreign_key_check").fetchall()
        for row in fk_rows:
            mismatches.append(
                f"FK: {row['table']}.{row['rowid']} referencia "
                f"{row['parent']} inexistente")
        self._check_derived_copies(conn, mismatches)
        chain_ok = not mismatches
        latest = checkpoint_override if checkpoint_override is not None \
            else self._latest_checkpoints()
        self._check_checkpoint_points(conn, latest, mismatches)
        checkpoint_mismatches_before = len(mismatches)
        if checkpoint_override is None:
            self._check_manifest_mirror(mismatches)
        # checkpoint_ok: o ponto está na cadeia e o manifesto não tem
        # entradas que o espelho não tenha. O espelho estar adiante
        # (manifesto desatualizado) é recuperável e NÃO é falha de
        # cadeia — é registrado como divergência, não como falha.
        hard_checkpoint_fail = any(
            "falha de integridade (edição manual ou adulteração)" in m
            or "não aparece na cadeia" in m
            or "linhas sumiram" in m
            for m in mismatches)
        checkpoint_ok = not hard_checkpoint_fail
        return rows_checked, mismatches, chain_ok, checkpoint_ok

    def verify_integrity(self, persist: bool = True) -> IntegrityReport:
        """Verifica a integridade da memória (§3.4, passos 1–5).

        OBSERVAÇÃO DO ATLAS — o relatório é persistido DEPOIS da
        verificação: a verificação cobre as linhas existentes até
        aquele instante; a linha do próprio relatório NÃO foi
        verificada nesta execução e será conferida na verificação
        SEGUINTE. Este método nunca afirma que o relatório
        verificou a própria linha.

        Em caso de falha, a memória entra em modo somente-leitura
        até decisão humana — nenhum append novo é aceito sobre um
        histórico suspeito (§3.6). O relatório da verificação é
        persistido mesmo nesse caso (é a única escrita permitida
        em modo somente-leitura).
        """
        with self._lock:
            checked_at = _now_iso()
            rows_checked, mismatches, chain_ok, checkpoint_ok = \
                self._run_checks(self._conn)
            verdict = "ok" if (chain_ok and checkpoint_ok
                               and not mismatches) else "falha"
            # Um espelho adiante do manifesto (manifesto desatualizado)
            # é divergência recuperável, não falha de cadeia: o
            # veredito continua "ok" se a cadeia e o ponto estão
            # íntegros — mas a divergência fica registrada no relatório.
            recoverable_only = (
                mismatches
                and all("espelho tem entrada que o manifesto não tem" in m
                        or "entrada divergente entre manifesto e espelho" in m
                        for m in mismatches))
            if recoverable_only and chain_ok and checkpoint_ok:
                verdict = "ok"
            report = IntegrityReport(
                report_id=str(uuid.uuid4()),
                checked_at=_iso_to_dt(checked_at),
                tables=tuple(APPEND_TABLES),
                rows_checked=rows_checked,
                mismatches=tuple(mismatches),
                chain_ok=chain_ok,
                checkpoint_ok=checkpoint_ok,
                verdict=verdict,
                created_at=_iso_to_dt(checked_at),
            )
            if persist:
                # Persiste DEPOIS da verificação. A linha deste
                # relatório não foi verificada nesta execução; a
                # próxima verificação a cobre (observação do Atlas).
                self._persist_integrity_report(report)
            if verdict == "falha":
                self._set_read_only(True)
            return report


    # -- checkpoint (§3.4) -----------------------------------------------------

    @property
    def _state_path(self) -> Path:
        return self.db_path.parent / "checkpoint_state.json"

    def _load_state(self) -> dict:
        if not self._state_path.exists():
            return {"checkpoint_id": None, "stage": None,
                    "pending_commits": [], "last_error": None}
        return json.loads(self._state_path.read_text(encoding="utf-8"))

    def _save_state(self, state: dict) -> None:
        _atomic_write_json(self._state_path, state)

    def _tip_entries(self, checkpoint_id: str,
                     integrity_report_id: str,
                     restored_from_backup: str | None = None) -> list:
        """Uma entrada de checkpoint por tabela append-only (§3.4)."""
        entries = []
        for table in APPEND_TABLES:
            max_seq = self.max_seq(table)
            if max_seq == 0:
                last_row_id = None
                last_hash = GENESIS_HASH
            else:
                row = self._conn.execute(
                    f"SELECT * FROM {table} ORDER BY seq DESC LIMIT 1"
                ).fetchone()
                pk = _PK[table]
                last_row_id = (f"{row['strategy_name']}/{row['version']}"
                               if pk is None else row[pk])
                last_hash = row["record_hash"]
            entry = {
                "checkpoint_id": checkpoint_id,
                "created_at": _now_iso(),
                "table": table,
                "last_row_id": last_row_id,
                "last_record_hash": last_hash,
                "rows": max_seq,
                "last_seq": max_seq,
                "integrity_report_id": integrity_report_id,
            }
            if restored_from_backup is not None:
                entry["restored_from_backup"] = restored_from_backup
            entries.append(entry)
        return entries

    def _append_entries(self, path: Path, entries: list,
                        with_publication: bool) -> list:
        """Acrescenta entradas a um arquivo de checkpoints (idempotente).

        A identidade de uma entrada é (``table``, ``last_record_hash``):
        reescrever a mesma entrada não duplica nada. Devolve as
        entradas que foram efetivamente acrescentadas.
        """
        data = _load_json_file(path)
        existing = {(e["table"], e["last_record_hash"])
                    for e in data.get("entries", [])}
        added = []
        for entry in entries:
            key = (entry["table"], entry["last_record_hash"])
            if key in existing:
                continue
            stored = dict(entry)
            if not with_publication:
                stored.pop("publication_commit", None)
            data.setdefault("entries", []).append(stored)
            existing.add(key)
            added.append(stored)
        if added:
            _atomic_write_json(path, data)
        return added

    def _retry_pending_commits(self, state: dict) -> None:
        """Tenta os commits pendentes, do mais antigo ao mais recente.

        Um commit pendente nunca trava a memória: se o git continuar
        indisponível, a pendência fica registrada e a operação segue.
        """
        pending = list(state.get("pending_commits", []))
        if not pending:
            return
        mirror = _load_json_file(self.mirror_path)
        entries = mirror.get("entries", [])
        still_pending = []
        for checkpoint_id in pending:
            try:
                commit_hash = self._git_commit_fn(
                    self.project_root, self.manifest_path, checkpoint_id)
            except Exception as exc:  # noqa: BLE001 - git indisponível
                state["last_error"] = (f"commit pendente {checkpoint_id}: "
                                       f"{exc}")
                still_pending.append(checkpoint_id)
                continue
            for entry in entries:
                if entry.get("checkpoint_id") == checkpoint_id:
                    entry["publication_commit"] = commit_hash
            _atomic_write_json(self.mirror_path, mirror)
        state["pending_commits"] = still_pending

    def checkpoint(self) -> dict:
        """Escreve um checkpoint (§3.4, passos 1–6).

        Ordem: bloqueio de escrita -> ``verify_integrity()`` ->
        espelho externo -> manifesto -> commit git -> vínculo de
        publicação SÓ no espelho. O manifesto nunca registra o
        commit que o publicou (sem referência circular).

        Se o commit git falhar, o checkpoint CONTINUA VÁLIDO (o
        commit é publicação, não validade), o ``publication_commit``
        fica ``null`` (publicação pendente), a memória NÃO é
        bloqueada e a próxima execução retenta o commit. Se o
        espelho não puder ser escrito, a operação aborta ANTES de
        tocar no manifesto. Se a escrita do manifesto falhar, ele é
        reconstruído a partir do espelho.

        Devolve ``{"checkpoint_id", "entries", "publication_commit",
        "pending", "ok"}``. Levanta ``CheckpointError`` se a
        verificação falhar ou se o espelho/manifesto não puderem
        ser escritos.
        """
        with self._lock:
            state = self._load_state()
            self._retry_pending_commits(state)
            self._save_state(state)

            checkpoint_id = str(uuid.uuid4())
            state = {"checkpoint_id": checkpoint_id, "stage": "iniciado",
                     "pending_commits": state.get("pending_commits", []),
                     "last_error": None}
            self._save_state(state)

            report = self.verify_integrity()
            if report.verdict != "ok":
                state["stage"] = "verificacao_falhou"
                state["last_error"] = ("verify_integrity() veredito "
                                       f"{report.verdict}")
                self._save_state(state)
                raise CheckpointError(
                    "checkpoint não escrito: a verificação falhou "
                    f"({len(report.mismatches)} divergências); a memória "
                    "está em modo somente-leitura")

            entries = self._tip_entries(checkpoint_id, report.report_id)
            state["stage"] = "verificado"
            self._save_state(state)

            # Passo 3 — espelho externo PRIMEIRO.
            try:
                mirror_entries = [
                    {**e, "publication_commit": None} for e in entries]
                added = self._append_entries(
                    self.mirror_path, mirror_entries, with_publication=True)
            except OSError as exc:
                state["stage"] = "espelho_falhou"
                state["last_error"] = str(exc)
                self._save_state(state)
                raise CheckpointError(
                    f"checkpoint abortado: espelho não pôde ser escrito "
                    f"({exc}); nada mudou") from exc
            if not added:
                # Ponta já checkpointada (nenhum append desde o último
                # checkpoint): nada de novo a escrever — devolve o
                # checkpoint vigente, sem commit vazio.
                existing = next(
                    (e for e in _load_json_file(self.mirror_path)
                     .get("entries", [])
                     if e["table"] == entries[0]["table"]
                     and e["last_record_hash"]
                     == entries[0]["last_record_hash"]),
                    None)
                existing_id = (existing["checkpoint_id"]
                               if existing else checkpoint_id)
                state["stage"] = "ja_checkpointado"
                self._save_state(state)
                return {"checkpoint_id": existing_id,
                        "entries": entries,
                        "publication_commit": (
                            existing.get("publication_commit")
                            if existing else None),
                        "pending": False,
                        "ok": True}
            state["stage"] = "espelho_escrito"
            self._save_state(state)

            # Passo 4 — manifesto (só campos de conteúdo).
            try:
                self._append_entries(self.manifest_path, entries,
                                     with_publication=False)
            except OSError:
                # Recuperação: reconstruir o manifesto a partir do
                # espelho (só os campos de conteúdo) e retomar.
                mirror = _load_json_file(self.mirror_path)
                rebuilt = {"entries": [
                    {k: v for k, v in e.items()
                     if k != "publication_commit"}
                    for e in mirror.get("entries", [])]}
                _atomic_write_json(self.manifest_path, rebuilt)
            state["stage"] = "manifesto_escrito"
            self._save_state(state)

            # Passo 5 — commit do manifesto; depois, o vínculo de
            # publicação SÓ no espelho (nunca no manifesto).
            publication_commit = None
            pending = False
            try:
                publication_commit = self._git_commit_fn(
                    self.project_root, self.manifest_path, checkpoint_id)
                mirror = _load_json_file(self.mirror_path)
                for entry in mirror.get("entries", []):
                    if entry.get("checkpoint_id") == checkpoint_id:
                        entry["publication_commit"] = publication_commit
                _atomic_write_json(self.mirror_path, mirror)
                state["stage"] = "commit_feito"
            except Exception as exc:  # noqa: BLE001 - git indisponível
                pending = True
                state["stage"] = "commit_pendente"
                state["last_error"] = str(exc)
                if checkpoint_id not in state["pending_commits"]:
                    state["pending_commits"].append(checkpoint_id)
            self._save_state(state)
            return {"checkpoint_id": checkpoint_id,
                    "entries": entries,
                    "publication_commit": publication_commit,
                    "pending": pending,
                    "ok": True}

    # -- backup e restauração (§3.6) -------------------------------------------

    @property
    def backup_dir(self) -> Path:
        return self.db_path.parent / "backups"

    def _verify_backup_copy(self, backup_path: Path) -> IntegrityReport:
        """Verifica uma cópia de backup SEM persistir relatório nela.

        A cópia é aberta em modo somente-leitura; roda
        ``PRAGMA integrity_check`` + a verificação completa da cadeia
        (§3.4) sem escrever nada. O relatório devolvido NÃO é
        persistido no backup — ele só existe nesta execução.
        """
        uri = f"file:{backup_path}?mode=ro"
        conn = sqlite3.connect(uri, uri=True)
        conn.row_factory = sqlite3.Row
        try:
            check = conn.execute("PRAGMA integrity_check").fetchone()[0]
            if check != "ok":
                raise BackupError(
                    f"backup {backup_path.name}: integrity_check falhou "
                    f"({check})")
            rows_checked, mismatches, chain_ok, checkpoint_ok = \
                self._run_checks(conn)
            verdict = "ok" if (chain_ok and checkpoint_ok
                               and not mismatches) else "falha"
            return IntegrityReport(
                report_id=str(uuid.uuid4()),
                checked_at=datetime.now(timezone.utc),
                tables=tuple(APPEND_TABLES),
                rows_checked=rows_checked,
                mismatches=tuple(mismatches),
                chain_ok=chain_ok,
                checkpoint_ok=checkpoint_ok,
                verdict=verdict,
                created_at=datetime.now(timezone.utc),
            )
        finally:
            conn.close()

    def backup(self, phase: bool = False) -> Path:
        """Cria um snapshot verificado (§3.6).

        O snapshot é tirado IMEDIATAMENTE APÓS o checkpointing: o
        chamador deve ter rodado ``verify_integrity()`` +
        ``checkpoint()`` antes (o fluxo pós-lote). O sidecar registra
        o checkpoint vigente no momento do snapshot, por tabela.
        A cópia usa a API de backup online do SQLite (A3, 07/12/2026):
        a cópia por arquivo (``shutil.copy2``) podia produzir cópia
        rasgada se um checkpoint ocorresse durante a leitura —
        reproduzido: 4 de 8 backups descartados sob escrita
        concorrente com WAL grande (``integrity_check`` falhou).
        A API copia de forma consistente mesmo com escritores
        concorrentes (páginas alteradas durante a cópia são
        re-lidas) e falha ruidosamente se a fonte estiver travada.
        """
        if getattr(self, "_tx_depth", 0) > 0:
            raise BackupError(
                "backup não pode rodar dentro de uma transação: "
                "a API de backup online exige a conexão fora de "
                "transação")
        with self._lock:
            self._conn.execute("PRAGMA wal_checkpoint(TRUNCATE)")
            self.backup_dir.mkdir(parents=True, exist_ok=True)
            stamp = datetime.now(timezone.utc).strftime(
                "%Y%m%d-%H%M%S-%f")
            name = f"orion_memory_{stamp}.sqlite"
            backup_path = self.backup_dir / name
            target = sqlite3.connect(str(backup_path),
                                     isolation_level=None)
            try:
                target.execute("PRAGMA synchronous=FULL")
                self._conn.backup(target)
            finally:
                target.close()
            latest = self._latest_checkpoints()
            sidecar = {
                "backup_id": name,
                "created_at": _now_iso(),
                "phase_snapshot": bool(phase),
                "checkpoint_id": (next(iter(latest.values()),
                                       {}).get("checkpoint_id")
                                  if latest else None),
                "integrity_report_id": (next(iter(latest.values()),
                                             {}).get("integrity_report_id")
                                        if latest else None),
                "tables": {
                    table: {
                        "last_row_id": entry["last_row_id"],
                        "last_record_hash": entry["last_record_hash"],
                        "rows": entry["rows"],
                    }
                    for table, entry in latest.items()
                },
            }
            sidecar_path = backup_path.with_suffix(".checkpoint.json")
            _atomic_write_json(sidecar_path, sidecar)
            report = self._verify_backup_copy(backup_path)
            if report.verdict != "ok":
                backup_path.unlink(missing_ok=True)
                sidecar_path.unlink(missing_ok=True)
                raise BackupError(
                    f"backup {name} descartado: verificação falhou "
                    f"({len(report.mismatches)} divergências)")
            self._prune_backups()
            return backup_path

    def _prune_backups(self) -> None:
        """Retenção: últimos 30 diários + 1 por entrega de fase (§3.6)."""
        snapshots = sorted(self.backup_dir.glob("orion_memory_*.sqlite"))
        keep: set = set()
        for path in snapshots:
            sidecar = path.with_suffix(".checkpoint.json")
            if sidecar.exists():
                data = json.loads(sidecar.read_text(encoding="utf-8"))
                if data.get("phase_snapshot"):
                    keep.add(path)
        daily = [p for p in snapshots if p not in keep]
        keep.update(daily[-30:])
        for path in snapshots:
            if path not in keep:
                path.unlink(missing_ok=True)
                path.with_suffix(".checkpoint.json").unlink(missing_ok=True)

    def restore(self, backup_path, reason: str = "") -> dict:
        """Restaura um backup (§3.6, passos 1–6).

        1. Para os escritores (fecha a conexão). 2. Preserva o
        arquivo suspeito (renomeia, nunca apaga). 3. Copia o backup
        sobre o arquivo vivo. 4. Verifica a ponta contra o
        checkpoint do SIDECAR daquele backup (não contra o último
        do manifesto). 5. Escreve um checkpoint pós-restauração
        ANTES de retomar os appends. 6. Registra a restauração em
        ``docs/memory_restores.md`` (fora do banco).

        Se o checkpoint do sidecar não existir no manifesto,
        confere-se no espelho externo (o espelho prevalece). Se o
        manifesto tiver entradas que o espelho não tem, NÃO retoma
        — decisão humana.
        """
        backup_path = Path(backup_path)
        if not backup_path.exists():
            raise RestoreError(f"backup não encontrado: {backup_path}")
        sidecar_path = backup_path.with_suffix(".checkpoint.json")
        if not sidecar_path.exists():
            raise RestoreError(
                f"backup {backup_path.name} sem sidecar de checkpoint")
        sidecar = json.loads(sidecar_path.read_text(encoding="utf-8"))

        # A4: o bloqueio EXCLUSIVO é exigido ANTES de tocar em qualquer
        # arquivo (ver _exclusive_restore_lock). Escritor concorrente
        # => RestoreError, sem tocar no banco vivo.
        with self._lock, self._exclusive_restore_lock():
            # Passo 1 — parar escritores.
            self._conn.close()
            # Passo 2 — preservar o suspeito (renomear, nunca apagar).
            stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
            suspect = self.db_path.with_suffix(f".suspect-{stamp}.sqlite")
            for suffix in ("", "-wal", "-shm"):
                src = Path(str(self.db_path) + suffix)
                if src.exists():
                    src.rename(Path(str(suspect) + suffix))
            # Passo 3 — copiar o backup sobre o arquivo vivo.
            shutil.copy2(str(backup_path), str(self.db_path))
            self._conn = sqlite3.connect(str(self.db_path),
                                         isolation_level=None)
            self._conn.row_factory = sqlite3.Row
            self._conn.execute("PRAGMA journal_mode=WAL")
            self._conn.execute("PRAGMA synchronous=FULL")
            self._conn.execute("PRAGMA foreign_keys=ON")
            try:
                # Passo 4 — verificar contra o checkpoint do sidecar.
                check = self._conn.execute(
                    "PRAGMA integrity_check").fetchone()[0]
                if check != "ok":
                    raise RestoreError(
                        f"backup {backup_path.name}: integrity_check "
                        f"falhou ({check})")
                override = {}
                for table, info in sidecar.get("tables", {}).items():
                    override[table] = {
                        "table": table,
                        "last_record_hash": info["last_record_hash"],
                        "rows": info["rows"],
                        "created_at": sidecar["created_at"],
                    }
                rows_checked, mismatches, chain_ok, _ = self._run_checks(
                    self._conn, checkpoint_override=override)
                if mismatches or not chain_ok:
                    raise RestoreError(
                        f"backup {backup_path.name}: a ponta restaurada "
                        f"diverge do checkpoint do sidecar "
                        f"({len(mismatches)} divergências)")
                # O checkpoint do sidecar deve existir no manifesto
                # ou no espelho; manifesto com entradas que o espelho
                # não tem impede a retomada.
                manifest = _load_json_file(self.manifest_path)
                mirror = _load_json_file(self.mirror_path)
                manifest_ids = {e["checkpoint_id"]
                                for e in manifest.get("entries", [])}
                mirror_ids = {e["checkpoint_id"]
                              for e in mirror.get("entries", [])}
                if manifest_ids - mirror_ids:
                    raise RestoreError(
                        "manifesto tem entradas que o espelho não tem — "
                        "não retomar; decisão humana (Kaua/Atlas)")
                sidecar_id = sidecar.get("checkpoint_id")
                if (sidecar_id is not None
                        and sidecar_id not in manifest_ids
                        and sidecar_id not in mirror_ids):
                    raise RestoreError(
                        "checkpoint do sidecar não existe nem no manifesto "
                        "nem no espelho — não retomar; decisão humana")
                # Passo 5 — checkpoint pós-restauração, ANTES de
                # retomar os appends (a verificação do passo 4
                # substitui o verify-first do checkpoint() aqui: o
                # banco foi verificado contra o sidecar). O relatório
                # desta verificação é persistido ANTES do checkpoint,
                # para que a ponta checkpointada o inclua — a sua
                # própria linha será conferida na verificação seguinte
                # (observação do Atlas).
                self._set_read_only(False)
                restore_report = IntegrityReport(
                    report_id=str(uuid.uuid4()),
                    checked_at=datetime.now(timezone.utc),
                    tables=tuple(APPEND_TABLES),
                    rows_checked=rows_checked,
                    mismatches=tuple(mismatches),
                    chain_ok=chain_ok,
                    checkpoint_ok=True,
                    verdict="ok",
                    created_at=datetime.now(timezone.utc),
                )
                self._persist_integrity_report(restore_report)
                checkpoint_id = str(uuid.uuid4())
                entries = self._tip_entries(
                    checkpoint_id, restore_report.report_id,
                    restored_from_backup=sidecar.get("backup_id"))
                mirror_entries = [{**e, "publication_commit": None}
                                  for e in entries]
                self._append_entries(self.mirror_path, mirror_entries,
                                     with_publication=True)
                self._append_entries(self.manifest_path, entries,
                                     with_publication=False)
                try:
                    commit_hash = self._git_commit_fn(
                        self.project_root, self.manifest_path, checkpoint_id)
                    mirror_data = _load_json_file(self.mirror_path)
                    for entry in mirror_data.get("entries", []):
                        if entry.get("checkpoint_id") == checkpoint_id:
                            entry["publication_commit"] = commit_hash
                    _atomic_write_json(self.mirror_path, mirror_data)
                except Exception as exc:  # noqa: BLE001 - git indisponível
                    state = self._load_state()
                    if checkpoint_id not in state.get("pending_commits", []):
                        state.setdefault("pending_commits", []).append(
                            checkpoint_id)
                    state["last_error"] = str(exc)
                    self._save_state(state)
                # Passo 6 — registrar fora do banco.
                restores_path = (self.project_root / "docs"
                                 / "memory_restores.md")
                restores_path.parent.mkdir(parents=True, exist_ok=True)
                with open(restores_path, "a", encoding="utf-8") as fh:
                    fh.write(
                        f"\n## {datetime.now(timezone.utc).isoformat()}Z\n\n"
                        f"- Backup: `{backup_path.name}`\n"
                        f"- Motivo: {reason or '(não informado)'}\n"
                        f"- Checkpoint do sidecar: "
                        f"`{sidecar.get('checkpoint_id')}`\n"
                        f"- Checkpoint pós-restauração: `{checkpoint_id}`\n"
                        f"- Verificação: ok ({rows_checked} linhas)\n")
                return {"backup": backup_path.name,
                        "checkpoint_id": checkpoint_id,
                        "rows_checked": rows_checked,
                        "ok": True}
            except BaseException:
                # Restauração falhou: o arquivo suspeito está
                # preservado; a conexão fica fechada para inspeção.
                self._conn.close()
                raise
