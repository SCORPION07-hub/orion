"""Pacote de DEMONSTRAÇÃO SINTÉTICA do painel clássico do ORION.

Existe para o clone limpo (sem ``storage/`` real) não nascer vazio e
mudo: quando o proprietário liga o modo demonstração no painel, as
páginas clássicas leem ESTES dados — gerados deterministicamente em
código, gravados num diretório temporário FORA de ``storage/`` e
rotulados "DEMONSTRAÇÃO SINTÉTICA" em todos os registros.

Regras invioláveis:
- Nunca escreve em ``storage/`` nem por cima de dados reais.
- Nunca se apresenta como banco oficial, série real ou resultado.
- Serve só para conhecer as telas; não é evidência de mercado,
  de estratégia nem de rentabilidade.
"""

from __future__ import annotations

import csv
import math
import sqlite3
import tempfile
from datetime import date, timedelta
from pathlib import Path

DEMO_LABEL = "DEMONSTRAÇÃO SINTÉTICA"

_root: Path | None = None


def demo_root() -> Path:
    """Diretório temporário da demonstração (criado uma vez por processo)."""
    global _root
    if _root is None or not (_root / "memory" / "orion_memory.sqlite").exists():
        _root = Path(tempfile.mkdtemp(prefix="orion-demo-sintetica-"))
        _build(_root)
    return _root


def _build(root: Path) -> None:
    (root / "memory").mkdir(parents=True)
    (root / "history" / "demonstracao_sintetica").mkdir(parents=True)
    (root / "reports").mkdir(parents=True)
    _build_db(root / "memory" / "orion_memory.sqlite")
    _build_series(root / "history" / "demonstracao_sintetica")
    (root / "reports" / "LEIA-ME-DEMONSTRACAO.txt").write_text(
        f"{DEMO_LABEL}: relatório fictício gerado em código para "
        "conhecer as telas do painel. Não é dado real do ORION.\n",
        encoding="utf-8",
    )
    (root / "memory" / "checkpoint_state.json").write_text(
        '{"checkpoint_id": "DEMONSTRACAO-SINTETICA-sem-checkpoint-real"}',
        encoding="utf-8",
    )


def _build_db(path: Path) -> None:
    con = sqlite3.connect(path)
    try:
        con.executescript(
            """
            CREATE TABLE integrity_reports (seq INTEGER, verdict TEXT);
            CREATE TABLE hypotheses (seq INTEGER, hypothesis_id TEXT,
                title TEXT, statement TEXT, origin TEXT,
                preregistered_at TEXT, created_at TEXT);
            CREATE TABLE hypothesis_states (seq INTEGER,
                hypothesis_id TEXT, new_state TEXT);
            CREATE TABLE experiments (seq INTEGER, experiment_id TEXT,
                status TEXT, created_at TEXT, hypothesis_id TEXT);
            CREATE TABLE evaluations (seq INTEGER, experiment_id TEXT,
                strategy_name TEXT, strategy_version TEXT, symbol TEXT,
                timeframe TEXT, n_trades INTEGER, total_return REAL,
                profit_factor REAL, expectancy REAL, r1_pvalue REAL,
                bootstrap_json TEXT);
            CREATE TABLE learnings (seq INTEGER, learning_id TEXT,
                title TEXT, statement TEXT, confidence REAL,
                created_at TEXT);
            CREATE TABLE trades (seq INTEGER, trade_id TEXT,
                strategy_name TEXT, strategy_version TEXT, symbol TEXT,
                timeframe TEXT, entry_time TEXT, exit_time TEXT,
                entry_price REAL, exit_price REAL, return_net REAL,
                return_gross REAL, fees REAL, experiment_id TEXT,
                created_at TEXT);
            CREATE TABLE recommendations (seq INTEGER, action TEXT);
            CREATE TABLE strategy_states (seq INTEGER,
                strategy_name TEXT, new_state TEXT);
            CREATE TABLE strategy_versions (strategy_name TEXT,
                version TEXT);
            CREATE TABLE approvals (seq INTEGER);
            """
        )
        d = DEMO_LABEL
        con.executemany(
            "INSERT INTO integrity_reports VALUES (?, ?)",
            [(1, f"{d} — sem banco real neste clone")],
        )
        con.executemany(
            "INSERT INTO hypotheses VALUES (?,?,?,?,?,?,?)",
            [(1, "DEMO-H1", f"{d}: hipótese fictícia de exemplo",
              "Registro sintético para conhecer a tela; não é hipótese "
              "real do ORION.", "demonstracao", None, "2026-12-11")],
        )
        con.executemany(
            "INSERT INTO hypothesis_states VALUES (?,?,?)",
            [(1, "DEMO-H1", "proposta")],
        )
        con.executemany(
            "INSERT INTO experiments VALUES (?,?,?,?,?)",
            [(1, "DEMO-EXP-1", "executado", "2026-12-11", "DEMO-H1")],
        )
        con.executemany(
            "INSERT INTO evaluations VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
            [(1, "DEMO-EXP-1", "demo_estrategia_sintetica", "0.0.0-demo",
              "BTC", "1d", 12, 0.0, 1.0, 0.0, 0.5,
              '{"ci_low": -0.01, "ci_high": 0.01}')],
        )
        con.executemany(
            "INSERT INTO learnings VALUES (?,?,?,?,?,?)",
            [(1, "DEMO-L1", f"{d}: aprendizado fictício",
              "Texto sintético de demonstração; nenhum aprendizado real "
              "é exibido sem o banco oficial.", 0.0, "2026-12-11")],
        )
        con.executemany(
            "INSERT INTO trades VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            [(i, f"DEMO-T{i}", "demo_estrategia_sintetica", "0.0.0-demo",
              "BTC", "1d", "2026-12-01", "2026-12-02", 100.0, 100.0,
              0.0, 0.0, 0.0, "DEMO-EXP-1", "2026-12-11")
             for i in (1, 2, 3)],
        )
        con.executemany(
            "INSERT INTO recommendations VALUES (?,?)",
            [(i, "ficar_de_fora") for i in (1, 2, 3)],
        )
        con.executemany(
            "INSERT INTO strategy_states VALUES (?,?,?)",
            [(1, "demo_estrategia_sintetica", "EM INVESTIGACAO")],
        )
        con.executemany(
            "INSERT INTO strategy_versions VALUES (?,?)",
            [("demo_estrategia_sintetica", "0.0.0-demo")],
        )
        con.commit()
    finally:
        con.close()


def _build_series(directory: Path) -> None:
    """Séries OHLCV sintéticas determinísticas (senoide + tendência zero)."""
    start = date(2026, 9, 1)
    for symbol, base in (("BTC", 100.0), ("ETH", 50.0)):
        path = directory / f"{symbol}_1d.csv"
        with path.open("w", newline="", encoding="utf-8") as fh:
            writer = csv.writer(fh)
            writer.writerow(
                ["timestamp", "open", "high", "low", "close", "volume"])
            for i in range(90):
                close = base * (1 + 0.05 * math.sin(i / 7.0))
                writer.writerow([
                    (start + timedelta(days=i)).isoformat(),
                    f"{close:.4f}", f"{close * 1.01:.4f}",
                    f"{close * 0.99:.4f}", f"{close:.4f}", "1000",
                ])
