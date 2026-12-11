"""Monitoramento (Fase 3, sub-etapa 3.5).

Snapshots de desempenho (``PerformanceSnapshot``), detecção de
degradação e relatório de monitoramento em ``storage/reports/``.

O monitor só LÊ avaliações e snapshots e ESCREVE snapshots e
relatórios: ele nunca altera estratégias, parâmetros ou estados,
nunca decide operar e nunca inventa alertas sem dados.
"""
import json
import uuid
from datetime import datetime, timezone
from pathlib import Path

from core.contracts import PerformanceSnapshot
from core.timeutil import now_utc as _now
from core.memory import APPEND_TABLES
from learning.adapters import bootstrap_status
from reports.cycle import write_cycle_report

__all__ = [
    "snapshot_performance",
    "detect_degradation",
    "check_degradation",
    "write_monitoring_report",
]

REPORT_TITLE = "ORION — Relatório de monitoramento"


def _parse_dt(value):
    """Converte um valor de data/hora da memória para datetime UTC."""
    if value is None:
        return None
    if isinstance(value, datetime):
        return value
    return datetime.fromisoformat(str(value).replace("Z", "+00:00"))


def _snapshot_from_row(row: dict) -> PerformanceSnapshot:
    """Reconstrói um PerformanceSnapshot a partir de uma linha da tabela."""
    return PerformanceSnapshot(
        snapshot_id=row["snapshot_id"],
        strategy_name=row["strategy_name"],
        strategy_version=row["strategy_version"],
        symbol=row["symbol"],
        timeframe=row["timeframe"],
        segment=row["segment"],
        n_trades=row["n_trades"],
        total_return=row["total_return"],
        profit_factor=row["profit_factor"],
        expectancy=row["expectancy"],
        max_drawdown=row["max_drawdown"],
        calmar=row["calmar"],
        as_of=_parse_dt(row["as_of"]),
        created_at=_parse_dt(row["created_at"]),
    )


def _matching(rows: list, strategy_name: str, strategy_version: str,
              symbol: str, timeframe: str) -> list:
    """Linhas de uma combinação, ordenadas por ``created_at`` crescente."""
    matched = [r for r in rows
               if r["strategy_name"] == strategy_name
               and r["strategy_version"] == strategy_version
               and r["symbol"] == symbol
               and r["timeframe"] == timeframe]
    matched.sort(key=lambda r: _parse_dt(r["created_at"])
                 or datetime.min.replace(tzinfo=timezone.utc))
    return matched


def snapshot_performance(memory, strategy_name, strategy_version, symbol,
                         timeframe, segment, as_of=None) -> PerformanceSnapshot:
    """Fotografa o desempenho atual de uma combinação, a partir da
    avaliação MAIS RECENTE (maior ``created_at``) em ``evaluations``.

    Sem avaliação registrada, NÃO há snapshot: não há drawdown
    medido e inventar ``max_drawdown=0.0`` seria fabricar dado
    (I-03 / MON-1). A gravação é recusada com ``ValueError``
    explicando a ausência — nada é escrito (fail-closed). O
    ``as_of`` é o instante da avaliação mais recente (ou o
    instante informado explicitamente); ``created_at`` é sempre o
    instante atual. O snapshot é gravado na memória e devolvido.

    Pendência de esquema (fora de ``learning/monitor.py``): para
    REGISTRAR a ausência em vez de recusar, a coluna
    ``performance.max_drawdown`` precisaria aceitar NULL (hoje é
    ``REAL NOT NULL`` em ``core/memory.py``) e
    ``PerformanceSnapshot.max_drawdown`` precisaria ser
    ``float | None`` (hoje é ``float`` em ``core/contracts.py``).
    Até lá, a recusa é a correção honesta — o caminho de leitura
    (``detect_degradation``) já trata ``None`` como "sem
    informação", sem alertar e sem ler 0.0.
    """
    evaluations = _matching(memory.fetch_all("evaluations"), strategy_name,
                            strategy_version, symbol, timeframe)
    now = _now()
    if not evaluations:
        raise ValueError(
            "sem avaliação registrada para "
            f"{strategy_name} {strategy_version} {symbol} {timeframe}: "
            "snapshot não gravado — max_drawdown ausente (nenhum "
            "drawdown medido) e nunca inventado como 0.0 (I-03/MON-1)")
    latest = evaluations[-1]
    metrics = json.loads(latest["metrics_json"]) \
        if latest.get("metrics_json") else {}
    snapshot = PerformanceSnapshot(
        snapshot_id=str(uuid.uuid4()),
        strategy_name=strategy_name,
        strategy_version=strategy_version,
        symbol=symbol,
        timeframe=timeframe,
        segment=segment,
        n_trades=latest["n_trades"],
        total_return=latest["total_return"],
        profit_factor=latest["profit_factor"],
        expectancy=latest["expectancy"],
        max_drawdown=latest["max_drawdown"],
        calmar=metrics.get("calmar_ratio"),
        as_of=as_of or _parse_dt(latest["created_at"]) or now,
        created_at=now,
    )
    memory.append_performance_snapshot(snapshot)
    return snapshot


def detect_degradation(baseline, current) -> dict:
    """Compara dois snapshots e devolve ``{"degraded", "severity",
    "reasons"}``.

    Regras do monitor v1 (``baseline`` = snapshot mais antigo,
    ``current`` = snapshot mais recente):

    - ``critica``: a expectância atual ficou negativa enquanto a
      baseline era positiva, OU o drawdown máximo subiu mais de
      10 pontos percentuais (``current - baseline > 0.10``).
    - ``atencao``: o profit factor atual caiu abaixo de 1.0
      enquanto a baseline era maior que 1.2, OU a expectância
      atual caiu mais de 50% em relação à baseline (com
      baseline > 0).
    - ``nenhuma``: nenhum dos casos acima.

    Valores ``None`` são "sem informação": não geram alerta
    sozinhos. ``degraded`` é True quando ``severity != "nenhuma"``.

    Os limiares acima (Fase 3 §4.6.2) são PROVISÓRIOS (P-45,
    10/12/2026) — valores de desenho, não medidos — e saem
    declarados como tais no relatório de monitoramento
    (``write_monitoring_report``, seção ``limiares``).
    """
    reasons = []
    severity = "nenhuma"

    # -- crítica: expectância virou negativa -------------------------
    if (baseline.expectancy is not None and current.expectancy is not None
            and baseline.expectancy > 0 and current.expectancy < 0):
        severity = "critica"
        reasons.append(
            f"expectância virou negativa "
            f"(baseline {baseline.expectancy:.4f} -> "
            f"atual {current.expectancy:.4f})")

    # -- crítica: drawdown subiu mais de 10 pontos percentuais -------
    if (baseline.max_drawdown is not None
            and current.max_drawdown is not None
            and current.max_drawdown - baseline.max_drawdown > 0.10):
        severity = "critica"
        reasons.append(
            "drawdown máximo subiu "
            f"{(current.max_drawdown - baseline.max_drawdown) * 100:.1f} "
            f"pontos percentuais "
            f"(baseline {baseline.max_drawdown:.4f} -> "
            f"atual {current.max_drawdown:.4f})")

    # -- atenção: profit factor caiu abaixo de 1.0 --------------------
    if (baseline.profit_factor is not None
            and current.profit_factor is not None
            and baseline.profit_factor > 1.2
            and current.profit_factor < 1.0):
        if severity != "critica":
            severity = "atencao"
        reasons.append(
            f"profit factor caiu abaixo de 1.0 "
            f"(baseline {baseline.profit_factor:.2f} -> "
            f"atual {current.profit_factor:.2f})")

    # -- atenção: expectância caiu mais de 50% ------------------------
    if (baseline.expectancy is not None and current.expectancy is not None
            and baseline.expectancy > 0
            and (baseline.expectancy - current.expectancy)
            / baseline.expectancy > 0.5):
        if severity != "critica":
            severity = "atencao"
        reasons.append(
            "expectância caiu "
            f"{(baseline.expectancy - current.expectancy) / baseline.expectancy * 100:.1f}% "
            f"em relação à baseline "
            f"(baseline {baseline.expectancy:.4f} -> "
            f"atual {current.expectancy:.4f})")

    return {"degraded": severity != "nenhuma",
            "severity": severity,
            "reasons": reasons}


def check_degradation(memory, strategy_name, strategy_version, symbol,
                      timeframe) -> dict:
    """Aplica ``detect_degradation`` aos dois snapshots MAIS RECENTES
    de uma combinação.

    Com menos de 2 snapshots não há o que comparar: devolve
    ``severity "nenhuma"`` com o motivo "amostra insuficiente para
    comparar" — sem inventar alerta.
    """
    rows = _matching(memory.fetch_all("performance"), strategy_name,
                     strategy_version, symbol, timeframe)
    if len(rows) < 2:
        return {"degraded": False, "severity": "nenhuma",
                "reasons": ["amostra insuficiente para comparar"]}
    baseline = _snapshot_from_row(rows[-2])
    current = _snapshot_from_row(rows[-1])
    return detect_degradation(baseline, current)


def _snapshot_summary(snapshot: PerformanceSnapshot) -> dict:
    """Snapshot em forma de dict JSON (para o relatório)."""
    return {
        "snapshot_id": snapshot.snapshot_id,
        "strategy_name": snapshot.strategy_name,
        "strategy_version": snapshot.strategy_version,
        "symbol": snapshot.symbol,
        "timeframe": snapshot.timeframe,
        "segment": snapshot.segment,
        "n_trades": snapshot.n_trades,
        "total_return": snapshot.total_return,
        "profit_factor": snapshot.profit_factor,
        "expectancy": snapshot.expectancy,
        "max_drawdown": snapshot.max_drawdown,
        "calmar": snapshot.calmar,
        "as_of": snapshot.as_of.isoformat(),
        "created_at": snapshot.created_at.isoformat(),
    }


def write_monitoring_report(memory, output_dir="storage/reports") -> str:
    """Monta e escreve o relatório de monitoramento; devolve o caminho
    do JSON.

    Para cada combinação (estratégia, versão, símbolo, timeframe) com
    snapshots: o snapshot mais recente + o resultado de
    ``check_degradation``. Mais as contagens atuais das 16 tabelas
    append-only (``APPEND_TABLES``) e o veredicto da verificação de
    integridade (``verify_integrity(persist=False)`` — a verificação
    de rotina do relatório não grava um relatório de integridade
    novo). Contagens verificadas no banco real em 11/12/2026
    (mode=ro): 18 tabelas no banco (16 append-only + ``schema_meta``
    + ``sqlite_sequence``), 21.943 linhas totais / 21.939
    append-only. Os limiares de degradação (§4.6.2) são
    PROVISÓRIOS (P-45) e saem declarados como tais no relatório.

    O arquivo sai em ``output_dir`` com o nome base
    ``monitoramento_<AAAAMMDD_HHMMSS>`` (versionado se já existir).
    """
    snapshots = memory.fetch_all("performance")
    combinations = {}
    for row in snapshots:
        key = (row["strategy_name"], row["strategy_version"],
               row["symbol"], row["timeframe"])
        combinations.setdefault(key, []).append(row)

    entries = []
    for key in sorted(combinations):
        rows = sorted(
            combinations[key],
            key=lambda r: _parse_dt(r["created_at"])
            or datetime.min.replace(tzinfo=timezone.utc))
        latest = _snapshot_from_row(rows[-1])
        degradation = check_degradation(
            memory, key[0], key[1], key[2], key[3])
        # I14/P-32 — seção de bootstrap via acessor mediado
        # (learning.adapters.bootstrap_status): o monitor NÃO lê o
        # esquema de evaluations direto — o motivo de um IC ausente
        # (poucos_meses / sem_trades / motivo_nao_registrado) vem
        # do único ponto de mediação. Sem avaliação para a
        # combinação, não há bootstrap a resumir.
        bootstrap = None
        evaluations = _matching(
            memory.fetch_all("evaluations"),
            key[0], key[1], key[2], key[3])
        if evaluations:
            bootstrap = dict(bootstrap_status(
                memory, evaluations[-1]["evaluation_id"]))
        entries.append({
            "strategy_name": key[0],
            "strategy_version": key[1],
            "symbol": key[2],
            "timeframe": key[3],
            "snapshot": _snapshot_summary(latest),
            "degradation": degradation,
            "bootstrap": bootstrap,
        })

    integrity = memory.verify_integrity(persist=False)
    sections = {
        "resumo": (
            f"{len(entries)} combinação(ões) com snapshots de desempenho; "
            f"integridade da memória: {integrity.verdict} "
            f"({integrity.rows_checked} linhas verificadas)."),
        "combinacoes": entries,
        "tabelas": {table: memory.count(table) for table in APPEND_TABLES},
        "limiares": {
            # P-45 (10/12/2026): limiares de §4.6.2 adotados como
            # PROVISÓRIOS — valores de desenho, não medidos.
            "provisorios": True,
            "origem": "Fase 3 §4.6.2 (decisão P-45)",
            "critica_expectancia_negativa": True,
            "critica_drawdown_pp": 0.10,
            "atencao_profit_factor": "baseline > 1.2 e atual < 1.0",
            "atencao_queda_expectancia": 0.50,
        },
        "integridade": {
            "verdict": integrity.verdict,
            "rows_checked": integrity.rows_checked,
            "chain_ok": integrity.chain_ok,
            "checkpoint_ok": integrity.checkpoint_ok,
            "mismatches": list(integrity.mismatches),
        },
    }
    stamp = _now().strftime("%Y%m%d_%H%M%S")
    output_path = Path(output_dir) / f"monitoramento_{stamp}"
    return write_cycle_report(output_path, REPORT_TITLE, sections)
