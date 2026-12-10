"""Contratos de comunicação entre módulos do Núcleo de Inteligência (Fase 2).

Especificação: docs/FASE1_DESENHO_TECNICO.md §2 (decisões D3 e D4).

Regra de imutabilidade real: ``frozen=True`` sozinho NÃO basta — ele
congela os atributos da dataclass, mas não os objetos internos.
Por isso todos os contratos seguem três regras, sem exceção:

1. Listas viram tuplas (``tuple[...]``).
2. Dicionários viram ``FrozenDict`` (mapeamento imutável com hash).
3. ``__post_init__`` congela profundamente via ``object.__setattr__``
   (listas recebidas viram tuplas, dicts viram ``FrozenDict``,
   contratos aninhados são congelados recursivamente).

Consequência: todo contrato é hashable e profundamente imutável, o
que torna bem definido o ``record_hash`` (§3.4).

Nenhum contrato importa nada do núcleo: este módulo só depende da
stdlib.
"""
import json
from collections.abc import Mapping
from dataclasses import dataclass, field, fields, is_dataclass
from datetime import datetime, timedelta, timezone
from typing import Any

__all__ = [
    "FrozenDict",
    "canonical_json",
    "datetime64_to_iso",
    "Costs",
    "MarketBar",
    "SeriesManifest",
    "MarketContext",
    "TradeRecord",
    "Metrics",
    "BootstrapResult",
    "EvaluationRecord",
    "HypothesisRecord",
    "LearningRecord",
    "RecommendationRecord",
    "ApprovalRecord",
    "ExperimentRecord",
    "AnalysisReport",
    "IntegrityReport",
    "Signal",
    "StrategyVersion",
    "StrategyState",
    "PerformanceSnapshot",
    "HypothesisState",
]

_GENESIS_HASH = "0" * 64


def datetime64_to_iso(value: Any) -> str:
    """Converte np.datetime64 para ISO-8601 UTC (string canônica, R4).

    O caminho genérico (``.item()``) é PERIGOSO para datas: ``[ns]``
    devolve um inteiro (nanossegundos desde a época), ``[D]``/``[Y]``/
    ``[M]``/``[W]`` devolvem ``date`` (o json falha) e NaT devolve
    ``None`` (ausência silenciosa). Por isso a conversão é explícita
    por unidade — nada é convertido silenciosamente para um valor
    incorreto:
    - NaT -> ValueError (ausência, como o NaN).
    - D -> meia-noite UTC do dia; h/m/s/ms/us -> o instante, em UTC.
    - ns -> só se for exato em microssegundos (resto 0 ao dividir
      por 1000); senão ValueError (perda de precisão).
    - ps/fs/as -> ValueError (precisão sub-nanosegundo não é
      representável em datetime).
    - Y/M/W -> ValueError (sem dia exato: 'Y' inventaria 1º de
      janeiro, 'M' inventaria dia 1, 'W' o dia da semana).
    """
    import numpy as _numpy

    if _numpy.isnat(value):
        raise ValueError(
            "np.datetime64 NaT não pode ser persistido na memória: "
            "é ausência de valor; use None para ausência")
    unit, _ = _numpy.datetime_data(value)
    if unit in ("Y", "M", "W"):
        raise ValueError(
            f"np.datetime64[{unit}] não pode ser persistido: a unidade "
            f"não tem dia exato (converter inventaria um dia)")
    if unit == "D":
        d = value.item()  # datetime.date
        dt = datetime(d.year, d.month, d.day, tzinfo=timezone.utc)
        return dt.isoformat().replace("+00:00", "Z")
    if unit in ("ps", "fs", "as"):
        raise ValueError(
            f"np.datetime64[{unit}] não pode ser persistido: precisão "
            f"sub-nanosegundo não é representável em datetime")
    if unit == "ns":
        total_ns = int(value.astype("datetime64[ns]").astype(_numpy.int64))
        if total_ns % 1000 != 0:
            raise ValueError(
                "np.datetime64[ns] com precisão sub-microssegundo não "
                "pode ser persistido sem perda de precisão")
        epoch = datetime(1970, 1, 1, tzinfo=timezone.utc)
        dt = epoch + timedelta(microseconds=total_ns // 1000)
        return dt.isoformat().replace("+00:00", "Z")
    # h/m/s/ms/us: .item() já devolve datetime (naive, tratado como UTC,
    # mesma convenção do datetime ingênuo em _canonical_value).
    if unit not in ("h", "m", "s", "ms", "us"):
        raise ValueError(
            f"np.datetime64[{unit}] não pode ser persistido: unidade "
            f"não suportada pela conversão canônica")
    dt = value.item()
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")


def _canonical_value(value: Any) -> Any:
    """Normaliza um valor para a forma canônica (antes do JSON)."""
    # Tipos NumPy (Atlas, 07/12/2026): escalares numpy (np.int64,
    # np.float32, np.bool_ ...) não são int/float Python e o
    # json.dumps levanta TypeError. Converte para o escalar nativo
    # aqui — cobre também os escalares aninhados dentro de dataclasses
    # e dicts (ex.: Metrics.n_trades dentro de metrics_json), que o
    # _normalize de memory.py não alcança. Arrays numpy não são
    # escalares e continuam levantando TypeError como antes.
    if type(value).__module__.startswith("numpy"):
        try:
            import numpy as _numpy
        except ImportError:
            return value
        # R4: np.datetime64 NÃO passa pelo .item() genérico (ver
        # datetime64_to_iso) — é interceptado antes.
        if isinstance(value, _numpy.datetime64):
            return datetime64_to_iso(value)
        if isinstance(value, _numpy.generic):
            return _canonical_value(value.item())
        return value
    if isinstance(value, datetime):
        dt = value
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")
    if isinstance(value, FrozenDict):
        return {k: _canonical_value(v) for k, v in value.items()}
    if isinstance(value, Mapping):
        return {k: _canonical_value(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_canonical_value(v) for v in value]
    if is_dataclass(value) and not isinstance(value, type):
        return {f.name: _canonical_value(getattr(value, f.name))
                for f in fields(value)}
    return value


def canonical_json(obj: Any) -> str:
    """JSON canônico: chaves ordenadas, separadores compactos.

    Definição exata (§3.4): chaves ordenadas alfabeticamente,
    separadores compactos (`,` e `:` sem espaços), datetimes em
    ISO-8601 UTC com ``Z``, floats em ``repr`` (o ``json.dumps``
    padrão já usa ``repr`` para floats), ``None`` como ``null`` e
    JSONs aninhados em forma canônica ordenada.

    Nota: floats não finitos (``inf``/``-inf``/``nan``) são
    serializados como ``Infinity``/``-Infinity``/``NaN`` (o
    comportamento padrão do ``json`` do Python, legível por ele
    mesmo). Isso é determinístico nos dois sentidos (escrita e
    verificação usam a mesma função), o que é o que a cadeia de
    hashes exige. Valores assim só aparecem em métricas (ex.:
    ``profit_factor`` infinito quando não há perdas).
    """
    return json.dumps(_canonical_value(obj), sort_keys=True,
                      separators=(",", ":"), ensure_ascii=False)


def _freeze_value(value: Any) -> Any:
    """Congela um valor profundamente: list -> tuple, dict -> FrozenDict."""
    if isinstance(value, FrozenDict):
        return value
    if isinstance(value, Mapping):
        return FrozenDict({k: _freeze_value(v) for k, v in value.items()})
    if isinstance(value, list):
        return tuple(_freeze_value(v) for v in value)
    if isinstance(value, tuple):
        return tuple(_freeze_value(v) for v in value)
    if is_dataclass(value) and not isinstance(value, type):
        _deep_freeze(value)
        return value
    return value


def _deep_freeze(obj: Any) -> None:
    """Congela profundamente os campos de uma dataclass (via object.__setattr__)."""
    if not (is_dataclass(obj) and not isinstance(obj, type)):
        return
    for f in fields(obj):
        current = getattr(obj, f.name)
        frozen = _freeze_value(current)
        if frozen is not current:
            object.__setattr__(obj, f.name, frozen)


class _FrozenContract:
    """Base dos contratos: ``__post_init__`` congela profundamente."""

    def __post_init__(self) -> None:
        _deep_freeze(self)


class FrozenDict(Mapping):
    """Mapeamento imutável: constrói-se uma vez, nunca se altera.

    ``__init__`` faz cópia profunda do dict recebido (dicts aninhados
    viram ``FrozenDict``, listas viram tuplas); não há
    ``__setitem__``/``__delitem__``/``update``/``pop``/``setdefault``.
    O hash é o do JSON canônico ordenado, o que torna o ``FrozenDict``
    usável como chave e no cálculo do ``record_hash`` (§3.4).
    """

    def __init__(self, data: Mapping[str, Any] | None = None):
        source = dict(data) if data is not None else {}
        frozen = {k: _freeze_value(v) for k, v in source.items()}
        object.__setattr__(self, "_data", frozen)

    def __getitem__(self, key: str) -> Any:
        return self._data[key]

    def __iter__(self):
        return iter(self._data)

    def __len__(self) -> int:
        return len(self._data)

    def __eq__(self, other: Any) -> bool:
        if isinstance(other, FrozenDict):
            return dict(self) == dict(other)
        if isinstance(other, Mapping):
            return dict(self) == dict(other)
        return NotImplemented

    def __hash__(self) -> int:
        return hash(canonical_json(dict(self)))

    def __repr__(self) -> str:
        return f"FrozenDict({dict(self)!r})"


# ---------------------------------------------------------------------------
# C1 — Barra de mercado (coletor -> resto do núcleo)
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Costs(_FrozenContract):
    fee_pct: float          # ex.: 0.001 = 0,1% por lado
    slippage_bps: float     # ex.: 5.0 = 5 bps por execução


@dataclass(frozen=True)
class MarketBar(_FrozenContract):
    symbol: str             # "BTC" | "ETH" | "PETR4" | "VALE3" | "HGLG11" | "MXRF11"
    timeframe: str          # "1h" | "1d"
    timestamp: datetime     # UTC, tz-aware
    open: float
    high: float
    low: float
    close: float
    volume: float
    source: str             # "coinbase" | "brapi" | "yahoo"
    proventos: str          # "n/a" | "price_only" | "adjusted"
    collected_at: datetime  # UTC — quando o dado foi obtido
    manifest_ref: str       # ex.: "storage/history/coinbase/BTC_1h.json"


@dataclass(frozen=True)
class SeriesManifest(_FrozenContract):
    symbol: str
    timeframe: str
    source: str
    proventos: str
    period_start: datetime
    period_end: datetime
    rows: int
    collected_at: datetime
    quality: FrozenDict    # o dict de validate_history (gaps, descartes)


# ---------------------------------------------------------------------------
# C2 — Contexto de mercado (contextualizador -> memória/seletor)
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class MarketContext(_FrozenContract):
    context_id: str         # UUID
    symbol: str
    timeframe: str
    as_of: datetime         # UTC — instante classificado
    regime: str             # "tendencia" | "consolidacao" | "indefinido"
    adx14: float | None     # ADX(14) em as_of (None se sem dados)
    realized_vol_20: float | None  # desvio-padrão dos log-retornos, 20 períodos
    volume_ratio: float | None
    warm_up_rows: int       # linhas usadas para aquecer os indicadores
    features_version: str   # ex.: "ctx-v1" — versão do cálculo


# ---------------------------------------------------------------------------
# C3 — Operação (registro -> memória)
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class TradeRecord(_FrozenContract):
    trade_id: str           # UUID, único
    strategy_name: str      # ex.: "trend_rsi"
    strategy_version: str   # ex.: "v1.0.0"
    symbol: str
    timeframe: str
    entry_time: datetime
    exit_time: datetime
    entry_price: float
    exit_price: float
    entry_idx: int
    exit_idx: int
    return_net: float       # líquido (após custos)
    return_gross: float     # bruto (closes)
    fees: float
    entry_capital: float
    exit_capital: float
    origin: str             # "simulada" | "real"
    costs: Costs
    context_id: str | None
    experiment_id: str | None
    git_commit: str
    created_at: datetime


# ---------------------------------------------------------------------------
# C4 — Avaliação (laboratório -> memória/analisador)
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Metrics(_FrozenContract):
    # chaves exatas de strategies.metrics.compute_metrics
    total_return: float | None
    total_return_gross: float | None
    total_fees: float | None
    n_trades: int
    win_rate: float | None
    win_rate_ci: tuple | None   # Wilson (float, float)
    win_rate_pvalue: float | None             # binomial, complementar
    sharpe_ratio: float | None
    sortino_ratio: float | None
    profit_factor: float | None
    expectancy: float | None                  # retorno médio por trade
    expectancy_value: float | None            # em moeda
    max_drawdown: float
    calmar_ratio: float | None                # None se DD == 0
    buy_and_hold_return: float
    buy_and_hold_diluted: float
    time_in_market: float | None
    outperformance: float
    outperformance_diluted: float


@dataclass(frozen=True)
class BootstrapResult(_FrozenContract):
    observed_expectancy: float
    ci_low: float
    ci_high: float
    ci: float               # 0.90
    n_months: int           # >= 12 (MIN_MONTHS)
    n_resamples: int        # 10000
    seed: int


@dataclass(frozen=True)
class EvaluationRecord(_FrozenContract):
    evaluation_id: str      # UUID
    strategy_name: str
    strategy_version: str
    symbol: str
    timeframe: str
    segment: str            # "desenvolvimento" | "validacao" | "holdout"
    method: str             # "backtest" | "walk_forward" | "walk_forward_lab"
    warm_up: int
    min_warm_up: int | None
    costs: Costs
    periods_per_year: int   # tabela §5.6 (BTC 1h 8760; BTC/ETH 1d 365; B3/FIIs 252)
    metrics: Metrics
    r1_pvalue: float | None
    r1_n_sims: int          # 1000
    r1_seed: int
    bootstrap: BootstrapResult | None
    family_m: int | None    # nº de combinações m, declarado antes; a família controlada tem tamanho 2m (§5.7)
    experiment_id: str | None  # experimento que gerou a avaliação
    git_commit: str
    pandas_version: str
    python_version: str
    created_at: datetime


# ---------------------------------------------------------------------------
# C5 — Hipótese (motor de aprendizado -> laboratório)
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class HypothesisRecord(_FrozenContract):
    hypothesis_id: str      # UUID
    title: str
    statement: str          # hipótese objetiva, falseável
    origin: str             # "motor" | "humano"
    preregistered_at: datetime  # ANTES de qualquer teste
    approval_criteria: tuple   # tuple[str, ...] — critérios de aprovação/descarte
    experiment_ids: tuple      # tuple[str, ...] — DERIVADO (consulta reversa em experiments.hypothesis_id), não é coluna

    # NÃO há campo de estado neste contrato (segunda revisão,
    # pendência 4): o estado atual de uma hipótese é derivado
    # exclusivamente do log `hypothesis_states` (contrato C15,
    # §2.16), pelo mesmo padrão das estratégias (§4.2).


@dataclass(frozen=True)
class LearningRecord(_FrozenContract):
    learning_id: str        # UUID
    title: str
    statement: str          # aprendizado, em texto
    evidence_refs: tuple    # tuple[str, ...] — evaluation_id / trade_id que sustentam
    confidence: str         # "baixa" | "media" | "alta"
    created_at: datetime


# ---------------------------------------------------------------------------
# C6 — Recomendação (seletor -> registro)
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class RecommendationRecord(_FrozenContract):
    recommendation_id: str  # UUID
    as_of: datetime
    symbol: str
    timeframe: str
    context_id: str
    action: str             # "simular" | "recomendar" | "ficar_de_fora"
    strategy_name: str | None
    strategy_version: str | None
    evidence_summary: FrozenDict  # métricas que sustentam (ou a falta delas)
    risk_note: str
    approved_by: str | None # quem autorizou (None = nenhuma ação real)


# ---------------------------------------------------------------------------
# C7 — Aprovação (governança -> memória)
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class ApprovalRecord(_FrozenContract):
    approval_id: str        # UUID
    scope: str              # ver taxonomia (§2.7): "fase" | "mudanca_estado_estrategia" |
                            # "nova_versao" | "mudanca_estado_hipotese" | "experimento" |
                            # "abertura_holdout" | "ativacao_risco" | "operacao_real"
    requested_by: str
    decided_by: str
    decision: str           # "aprovado" | "rejeitado"
    decided_at: datetime
    evidence_refs: tuple    # tuple[str, ...] — evaluation_id / hypothesis_id / doc
    # I2 (07/12/2026): identificador exato da ação autorizada, ex.:
    # "nova_versao:trend_rsi:v1.0.0". None = aprovação legada sem
    # vínculo — NÃO autoriza operações novas.
    action_id: str | None = None
    # I3 (07/12/2026): identificador exato da fase autorizada, ex.:
    # "Fase 2". None = aprovação legada sem vínculo de fase — NÃO
    # autoriza operações novas.
    phase_id: str | None = None

    def __post_init__(self) -> None:
        # R1 (07/12/2026): "action:" e "phase:" são prefixos
        # RESERVADOS aos marcadores de vínculo (I2/I3), serializados
        # em evidence_refs_json. Uma evidência legítima com esses
        # prefixos seria reinterpretada como vínculo na leitura e
        # sumiria do round-trip — por isso é rejeitada AQUI, na
        # construção, com erro explícito. Vínculos usam os campos
        # action_id/phase_id, nunca o texto da evidência. Valores
        # vazios de vínculo também são rejeitados (marcador
        # malformado).
        _deep_freeze(self)
        for ref in self.evidence_refs:
            if isinstance(ref, str) and (ref.startswith("action:")
                                         or ref.startswith("phase:")):
                raise ValueError(
                    f"evidence_ref {ref!r} usa prefixo reservado "
                    f"('action:'/'phase:'); vínculos usam os campos "
                    f"action_id/phase_id do ApprovalRecord")
        if self.action_id is not None and self.action_id.strip() == "":
            raise ValueError(
                "action_id vazio não é um vínculo válido (I2)")
        if self.phase_id is not None and self.phase_id.strip() == "":
            raise ValueError(
                "phase_id vazio não é um vínculo válido (I3)")


# ---------------------------------------------------------------------------
# C8 — Experimento (laboratório -> memória)
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class ExperimentRecord(_FrozenContract):
    experiment_id: str      # UUID
    hypothesis_id: str | None  # None = avaliação avulsa sem hipótese
    method: str             # "backtest" | "walk_forward" | "walk_forward_lab"
    segment: str            # "desenvolvimento" | "validacao" | "holdout"
    costs: Costs
    family_m: int | None    # nº de combinações m, declarado antes; a família controlada tem tamanho 2m (§5.7)
    git_commit: str
    status: str             # "executado" | "falhou" — fato fixado na criação, nunca muda (§2.16, nota)
    result_summary: FrozenDict  # resumo do resultado (n_trades, retorno, PF)
    created_at: datetime


# ---------------------------------------------------------------------------
# C9 — Relatório de análise (analisador -> memória)
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class AnalysisReport(_FrozenContract):
    report_id: str          # UUID
    strategy_name: str | None
    strategy_version: str | None
    symbol: str
    timeframe: str
    segment: str            # "desenvolvimento" | "validacao" | "holdout"
    summary: str            # conclusão descritiva, sem veredito automático
    findings: tuple         # tuple[str, ...] — achados, um por linha
    evaluation_ids: tuple   # tuple[str, ...] — avaliações que sustentam
    git_commit: str
    created_at: datetime


# ---------------------------------------------------------------------------
# C10 — Relatório de integridade (memória -> auditoria)
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class IntegrityReport(_FrozenContract):
    report_id: str          # UUID
    checked_at: datetime
    tables: tuple           # tuple[str, ...] — tabelas verificadas
    rows_checked: int
    mismatches: tuple       # tuple[str, ...] — descrições; vazio = sem divergência
    chain_ok: bool          # cadeia de hashes íntegra em todas as tabelas
    checkpoint_ok: bool     # ponto do checkpoint presente e válido na cadeia; manifesto confere com o espelho
    verdict: str            # "ok" | "falha" — fato fixado na criação, nunca muda (§2.16, nota)
    created_at: datetime


# ---------------------------------------------------------------------------
# C11 — Sinal (adaptador A3 -> adaptador A4, transitório)
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Signal(_FrozenContract):
    symbol: str
    timeframe: str
    timestamp: datetime     # UTC — candle do sinal
    row_idx: int
    action: str             # "BUY" | "SELL" | "WAIT"
    strategy_name: str
    strategy_version: str


# ---------------------------------------------------------------------------
# C12 — Versão de estratégia (biblioteca -> memória)
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class StrategyVersion(_FrozenContract):
    strategy_name: str
    version: str            # semântica, ex.: "v1.0.0"
    rule_text: str          # regra exata, em texto
    parameters: FrozenDict  # parâmetros fixos
    required_indicators: tuple   # tuple[str, ...] — colunas exigidas
    signal_fn: str          # ex.: "strategies.trend_rsi.generate_signals"
    warm_up_lookback: int
    git_commit: str
    created_at: datetime


# ---------------------------------------------------------------------------
# C13 — Evento de estado (biblioteca -> memória)
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class StrategyState(_FrozenContract):
    state_id: int           # id da linha em strategy_states (identificador interno; a ordem da cadeia é o seq, §3.4).
                            # Para um evento NOVO, antes do append, use 0 — o id é atribuído
                            # pela memória no append e devolvido por append_strategy_state().
    strategy_name: str
    version: str
    old_state: str | None   # None = registro inicial
    new_state: str          # "NOVA" | "EM INVESTIGACAO" | "VALIDADA" | "REPROVADA" | "EM MONITORAMENTO"
    approval_id: str
    decided_at: datetime
    created_at: datetime


# ---------------------------------------------------------------------------
# C14 — Snapshot de desempenho (analisador -> memória)
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class PerformanceSnapshot(_FrozenContract):
    snapshot_id: str        # UUID
    strategy_name: str
    strategy_version: str
    symbol: str
    timeframe: str
    segment: str
    n_trades: int
    total_return: float | None
    profit_factor: float | None
    expectancy: float | None
    max_drawdown: float
    calmar: float | None
    as_of: datetime
    created_at: datetime


# ---------------------------------------------------------------------------
# C15 — Evento de estado de hipótese (motor -> memória)
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class HypothesisState(_FrozenContract):
    state_id: int           # id da linha em hypothesis_states (identificador interno; a ordem da cadeia é o seq, §3.4).
                            # Para um evento NOVO, antes do append, use 0 — o id é atribuído
                            # pela memória no append e devolvido por append_hypothesis_state().
    hypothesis_id: str
    old_state: str | None   # None = registro inicial
    new_state: str          # "proposta" | "em_validacao" | "confirmada" | "refutada"
    approval_id: str | None # None = evento inicial (proposta do motor, sem decisão);
                            # transições posteriores exigem ApprovalRecord
                            # de escopo `mudanca_estado_hipotese` (§2.7)
    decided_at: datetime
    created_at: datetime
