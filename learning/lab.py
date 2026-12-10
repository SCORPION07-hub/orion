"""Laboratório de validação (Fase 3, sub-etapa 3.2).

Uma função recebe uma hipótese pré-registrada + série + custos e
executa backtest + walk-forward + R1 + bootstrap, registrando
``EvaluationRecord`` + ``ExperimentRecord`` (e os trades) NUMA
ÚNICA transação, com identidade determinística de experimento
(sem duplicatas em reexecuções).

Regras (proposta técnica §6, §9 3.2):
- Recusa experimento sem hipótese pré-registrada, sem segmento,
  ou com segmento ``holdout`` (nesta fase).
- Avaliação + experimento + trades numa única
  ``memory.transaction()`` — erro no meio dá rollback total.
- Identidade determinística: hash canônico do descritor
  (hipótese + segmento + método + custos + commit git + manifesto
  dos dados). Reexecução idêntica é recusada como duplicata.
- O experimento NUNCA é registrado com status "falhou" por erro
  de execução: erro antes da transação não grava nada; erro
  dentro da transação dá rollback.

Metodologia (scripts/reevaluate_lab.py e scripts/run_exp2.py):
custos 0,1%/lado + 5 bps slippage, warm-up 250 (mínimo 200),
walk-forward BTC 1h 4320/2160, R1 com 1000 simulações e semente
base 42, bootstrap em blocos com 10000 reamostragens e semente 7,
família declarada antes (EXP-1: m=14; EXP-2: m=1).

Só stdlib + pandas/numpy. Sem prints em código de biblioteca.
"""
import hashlib
import statistics
import subprocess
import sys
import uuid
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
from indicators.compute import compute_all

from core.contracts import (
    Costs,
    EvaluationRecord,
    ExperimentRecord,
    FrozenDict,
    HypothesisRecord,
    HypothesisState,
    canonical_json,
)
from core.memory import Memory
from strategies.backtest import run_backtest
from strategies.metrics import compute_metrics
from strategies.walkforward import walk_forward_lab

from .adapters import (
    bootstrap_eval,
    metrics_from_result,
    periods_per_year_for,
    r1_eval,
    trades_to_records,
)

__all__ = [
    "LabConfig",
    "LEARNING_NAMESPACE",
    "DuplicateExperimentError",
    "experiment_identity",
    "register_hypothesis",
    "run_experiment",
]

# Namespace fixo para a identidade determinística de experimento
# (uuid5 sobre o JSON canônico do descritor).
LEARNING_NAMESPACE = uuid.UUID("a3f1c2e4-4b5a-4c8d-9e6f-0123456789ab")

_REPO_ROOT = Path(__file__).resolve().parent.parent

# Segmentos que o laboratório aceita nesta fase. O holdout é
# recusado: a validação primária é forward/paper (proposta §8).
_ALLOWED_SEGMENTS = ("desenvolvimento", "validacao")

# Chaves fixas do result_summary do ExperimentRecord (§9 3.2).
_SUMMARY_KEYS = (
    "n_trades",
    "total_return",
    "profit_factor",
    "expectancy",
    "max_drawdown",
    "wf_windows",
    "wf_windows_pf_gt_1",
    "r1_pvalue",
    "bootstrap_ci_low",
    "bootstrap_ci_high",
)


class DuplicateExperimentError(ValueError):
    """Reexecução de um experimento que já existe (mesma identidade)."""


@dataclass(frozen=True)
class LabConfig:
    """Configuração do laboratório (custos e metodologia fixos).

    Padrões extraídos de scripts/reevaluate_lab.py e
    scripts/run_exp2.py: fee 0,1%/lado, slippage 5 bps, warm-up
    250 (mínimo 200), capital inicial 10000, R1 com 1000
    simulações e semente base 42, bootstrap com 10000
    reamostragens e semente 7, walk-forward 4320/2160 (BTC 1h).
    ``family_m`` é declarado antes de rodar (EXP-1: 14; EXP-2: 1);
    None = sem família declarada. ``git_commit`` None = HEAD atual.
    """

    fee_pct: float = 0.001
    slippage_bps: float = 5.0
    warm_up: int = 250
    min_warm_up: int = 200
    initial_capital: float = 10000.0
    r1_n_sims: int = 1000
    r1_seed_base: int = 42
    bootstrap_seed: int = 7
    bootstrap_n_resamples: int = 10000
    wf_train_size: int = 4320
    wf_test_size: int = 2160
    family_m: int | None = None
    git_commit: str | None = None


def _now() -> datetime:
    """Instante atual em UTC (tz-aware)."""
    return datetime.now(timezone.utc)


def _as_aware(value: datetime) -> datetime:
    """Datetime ingênuo é tratado como UTC (convenção do núcleo)."""
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value


def _current_git_commit() -> str:
    """HEAD atual do repositório (``git rev-parse HEAD``)."""
    out = subprocess.run(
        ["git", "-C", str(_REPO_ROOT), "rev-parse", "HEAD"],
        check=True, capture_output=True, text=True)
    commit = out.stdout.strip()
    if not commit:
        raise RuntimeError("git rev-parse HEAD devolveu vazio")
    return commit


def _descriptor(hypothesis_id: str, segment: str, method: str,
                fee_pct: float, slippage_bps: float, warm_up: int,
                git_commit: str, data_manifest: dict) -> dict:
    """Descritor canônico do experimento (§6, 'Sem duplicatas').

    Chaves exatas: hypothesis_id, segment, method, fee_pct,
    slippage_bps, warm_up, git_commit, data_manifest (dict com
    symbol/timeframe/rows/period_start/period_end).
    """
    return {
        "hypothesis_id": hypothesis_id,
        "segment": segment,
        "method": method,
        "fee_pct": fee_pct,
        "slippage_bps": slippage_bps,
        "warm_up": warm_up,
        "git_commit": git_commit,
        "data_manifest": data_manifest,
    }


def experiment_identity(descriptor: dict) -> str:
    """Identidade determinística: sha256 hex do JSON canônico."""
    return hashlib.sha256(
        canonical_json(descriptor).encode("utf-8")).hexdigest()


def _manifest_from_df(df, symbol: str, timeframe: str) -> dict:
    """Manifesto mínimo a partir da série (sem manifesto externo)."""
    stamps = pd.to_datetime(df["timestamp"], utc=True)
    return {
        "symbol": symbol,
        "timeframe": timeframe,
        "rows": int(len(df)),
        "period_start": stamps.iloc[0].to_pydatetime(),
        "period_end": stamps.iloc[-1].to_pydatetime(),
    }


def _planned_method(n_rows: int, config: LabConfig) -> str:
    """Método do experimento, decidido antes de qualquer cálculo.

    ``walk_forward_lab`` só produz janelas quando
    ``warm_up + train + test <= n``; abaixo disso o experimento é
    só backtest. A decisão é aritmética e determinística — o
    método do descritor de identidade é o mesmo que será
    executado e registrado.
    """
    if n_rows >= config.warm_up + config.wf_train_size + config.wf_test_size:
        return "walk_forward_lab"
    return "backtest"


def register_hypothesis(memory: Memory, title: str, statement: str,
                        approval_criteria, origin: str = "humano"
                        ) -> HypothesisRecord:
    """Pré-registra uma hipótese (antes de qualquer teste).

    Grava o HypothesisRecord e o evento inicial (state_id=0,
    old_state=None, new_state="proposta", sem aprovação) NUMA ÚNICA
    transação. Devolve o registro. ``approval_criteria`` é
    tuple[str, ...].
    """
    now = _now()
    record = HypothesisRecord(
        hypothesis_id=str(uuid.uuid4()),
        title=title,
        statement=statement,
        origin=origin,
        preregistered_at=now,
        approval_criteria=tuple(approval_criteria),
        experiment_ids=(),
    )
    state = HypothesisState(
        state_id=0,
        hypothesis_id=record.hypothesis_id,
        old_state=None,
        new_state="proposta",
        approval_id=None,
        decided_at=now,
        created_at=now,
    )
    with memory.transaction():
        memory.append_hypothesis(record)
        memory.append_hypothesis_state(state)
    return record


def run_experiment(memory: Memory, hypothesis: HypothesisRecord, df,
                   signal_fn, strategy_name: str, strategy_version: str,
                   symbol: str, timeframe: str, segment: str,
                   config: LabConfig | None = None,
                   data_manifest: dict | None = None,
                   contexts: dict | None = None,
                   r1_seed_offset: int = 0) -> dict:
    """Executa UMA hipótese pré-registrada e registra o ciclo.

    Validações, nesta ordem, ANTES de qualquer escrita:
    (1) segment em ("desenvolvimento", "validacao") — "holdout"
    levanta ValueError ("holdout recusado"); (2) a hipótese existe
    na memória e foi pré-registrada antes de agora — senão
    ValueError ("hipótese não pré-registrada"); (3) warm-up:
    len(df) > warm_up e warm_up >= min_warm_up — senão ValueError;
    (4) identidade determinística: se já existe um experimento com
    o mesmo id, levanta DuplicateExperimentError. A versão da
    estratégia também precisa estar registrada na biblioteca
    (a FK de trades/evaluations exige) — senão ValueError.

    Depois calcula, SEM escrever: backtest, métricas,
    walk-forward (quando couber), R1 bruto e bootstrap. Depois,
    NUMA ÚNICA memory.transaction(): append_experiment,
    append_evaluation e um append_trade por trade. Se qualquer
    append falhar, a transação faz rollback (nada parcial). A
    checagem de duplicata é repetida DENTRO da transação, para que
    duas execuções concorrentes do mesmo experimento gravem
    exatamente um registro (a segunda recebe
    DuplicateExperimentError).

    ``df`` é a série OHLCV (com as linhas de aquecimento incluídas,
    ex.: saída de ``prepare_segment``); os indicadores e os sinais
    são calculados aqui. ``signal_fn`` recebe o DataFrame com
    indicadores e devolve a coluna de sinais. ``contexts`` é o mapa
    opcional entry_idx -> context_id para vincular os trades.
    ``r1_seed_offset`` distingue as estratégias no R1 (EXP-1:
    TrendRSI 0, MACD 1; EXP-2: V2 1 — mesma convenção dos scripts).
    Devolve o dict com experiment_id, evaluation_id, n_trades,
    total_return, profit_factor, expectancy, max_drawdown,
    r1_pvalue, bootstrap_ci_low, bootstrap_ci_high, wf_windows e
    wf_windows_pf_gt_1.
    """
    cfg = config or LabConfig()
    now = _now()

    # (1) Segmento.
    if segment not in _ALLOWED_SEGMENTS:
        raise ValueError(
            "holdout recusado — o laboratório não avalia o segmento "
            f"{segment!r} nesta fase (só 'desenvolvimento' e "
            "'validacao')")

    # (2) Hipótese pré-registrada. A data que vale é a REGISTRADA
    # (linha da memória), não a do objeto recebido — o chamador não
    # pode retroagir o pré-registro passando um objeto forjado.
    stored = memory.get_row("hypotheses", "hypothesis_id",
                            hypothesis.hypothesis_id)
    if stored is None:
        raise ValueError(
            "hipótese não pré-registrada: a hipótese não existe na "
            "memória; registre-a antes de qualquer teste")
    stored_prereg = _as_aware(datetime.fromisoformat(
        str(stored["preregistered_at"]).replace("Z", "+00:00")))
    if _as_aware(hypothesis.preregistered_at) > now \
            or stored_prereg > now:
        raise ValueError(
            "hipótese não pré-registrada: preregistered_at está no "
            "futuro — o pré-registro precisa ser anterior ao teste")

    # (3) Warm-up.
    if cfg.warm_up < cfg.min_warm_up:
        raise ValueError(
            f"warm_up ({cfg.warm_up}) abaixo do mínimo do modo lab "
            f"({cfg.min_warm_up})")
    if len(df) <= cfg.warm_up:
        raise ValueError(
            f"série curta demais para o warm-up: {len(df)} linhas, "
            f"warm_up {cfg.warm_up}")
    if cfg.wf_train_size < 10 or cfg.wf_test_size < 5:
        raise ValueError(
            "wf_train_size deve ser ao menos 10 e wf_test_size ao "
            "menos 5")

    # (4) Versão registrada na biblioteca (FK de trades/evaluations).
    if memory.get_strategy_version(strategy_name,
                                   strategy_version) is None:
        raise ValueError(
            f"versão não registrada na biblioteca: {strategy_name} "
            f"{strategy_version} — registre-a antes de avaliar")

    git_commit = cfg.git_commit or _current_git_commit()
    costs = Costs(fee_pct=cfg.fee_pct, slippage_bps=cfg.slippage_bps)
    method = _planned_method(len(df), cfg)
    manifest = (dict(data_manifest) if data_manifest is not None
                else _manifest_from_df(df, symbol, timeframe))
    descriptor = _descriptor(
        hypothesis.hypothesis_id, segment, method, cfg.fee_pct,
        cfg.slippage_bps, cfg.warm_up, git_commit, manifest)
    experiment_id = str(uuid.uuid5(LEARNING_NAMESPACE,
                                   canonical_json(descriptor)))
    if memory.get_row("experiments", "experiment_id",
                      experiment_id) is not None:
        raise DuplicateExperimentError(
            f"experimento já registrado: {experiment_id} "
            f"(hipótese {hypothesis.hypothesis_id}, segmento {segment})")

    # Cálculo, SEM escrever.
    ppy = periods_per_year_for(symbol, timeframe)
    df_signals = compute_all(df.copy())
    df_signals["signal"] = signal_fn(df_signals)
    result = run_backtest(
        df_signals, cfg.initial_capital, fee_pct=cfg.fee_pct,
        slippage_bps=cfg.slippage_bps, warm_up=cfg.warm_up,
        min_warm_up=cfg.min_warm_up)
    metrics = metrics_from_result(
        compute_metrics(result, ppy), ppy)
    trades = result["trades"]

    wf = None
    if method == "walk_forward_lab":
        wf = walk_forward_lab(
            df, signal_fn, train_size=cfg.wf_train_size,
            test_size=cfg.wf_test_size,
            initial_capital=cfg.initial_capital, fee_pct=cfg.fee_pct,
            slippage_bps=cfg.slippage_bps, periods_per_year=ppy,
            warm_up=cfg.warm_up, min_warm_up=cfg.min_warm_up)
    if wf is not None:
        wf_windows = wf["summary"]["n_windows"]
        wf_windows_pf_gt_1 = sum(
            1 for w in wf["windows"]
            if w["test"]["profit_factor"] is not None
            and w["test"]["profit_factor"] > 1)
    else:
        wf_windows = 0
        wf_windows_pf_gt_1 = 0

    r1_pvalue = None
    r1_seed = cfg.r1_seed_base + int(r1_seed_offset) * cfg.r1_n_sims
    if trades:
        observed = statistics.mean(t["return"] for t in trades)
        closes_eval = df_signals["close"].iloc[cfg.warm_up:].tolist()
        durations = [t["exit_idx"] - t["entry_idx"] for t in trades]
        r1_pvalue = r1_eval(
            durations, len(closes_eval), cfg.r1_seed_base,
            seed_offset=int(r1_seed_offset), n_sims=cfg.r1_n_sims,
            closes=closes_eval, observed_expectancy=observed,
            fee_pct=cfg.fee_pct, slippage_bps=cfg.slippage_bps)

    bootstrap = None
    if trades:
        bootstrap = bootstrap_eval(
            [t["return"] for t in trades],
            [t["entry_time"].strftime("%Y-%m") for t in trades],
            seed=cfg.bootstrap_seed,
            n_resamples=cfg.bootstrap_n_resamples, ci=0.90)

    summary = FrozenDict({
        "n_trades": metrics.n_trades,
        "total_return": metrics.total_return,
        "profit_factor": metrics.profit_factor,
        "expectancy": metrics.expectancy,
        "max_drawdown": metrics.max_drawdown,
        "wf_windows": wf_windows,
        "wf_windows_pf_gt_1": wf_windows_pf_gt_1,
        "r1_pvalue": r1_pvalue,
        "bootstrap_ci_low": bootstrap.ci_low if bootstrap else None,
        "bootstrap_ci_high": bootstrap.ci_high if bootstrap else None,
    })
    evaluation_id = str(uuid.uuid4())
    experiment = ExperimentRecord(
        experiment_id=experiment_id,
        hypothesis_id=hypothesis.hypothesis_id,
        method=method,
        segment=segment,
        costs=costs,
        family_m=cfg.family_m,
        git_commit=git_commit,
        status="executado",
        result_summary=summary,
        created_at=now,
    )
    evaluation = EvaluationRecord(
        evaluation_id=evaluation_id,
        strategy_name=strategy_name,
        strategy_version=strategy_version,
        symbol=symbol,
        timeframe=timeframe,
        segment=segment,
        method=method,
        warm_up=cfg.warm_up,
        min_warm_up=cfg.min_warm_up,
        costs=costs,
        periods_per_year=ppy,
        metrics=metrics,
        r1_pvalue=r1_pvalue,
        r1_n_sims=cfg.r1_n_sims,
        r1_seed=r1_seed,
        bootstrap=bootstrap,
        family_m=cfg.family_m,
        experiment_id=experiment_id,
        git_commit=git_commit,
        pandas_version=pd.__version__,
        python_version=sys.version.split()[0],
        created_at=now,
    )
    trade_records = trades_to_records(
        trades, strategy_name, strategy_version, symbol, timeframe,
        costs, experiment_id, git_commit, context_by_idx=contexts)

    # Persistência atômica: ou tudo é gravado, ou nada é.
    with memory.transaction():
        if memory.get_row("experiments", "experiment_id",
                          experiment_id) is not None:
            raise DuplicateExperimentError(
                f"experimento já registrado: {experiment_id} "
                f"(concorrente gravou primeiro)")
        memory.append_experiment(experiment)
        memory.append_evaluation(evaluation)
        for record in trade_records:
            memory.append_trade(record)

    return {
        "experiment_id": experiment_id,
        "evaluation_id": evaluation_id,
        "n_trades": metrics.n_trades,
        "total_return": metrics.total_return,
        "profit_factor": metrics.profit_factor,
        "expectancy": metrics.expectancy,
        "max_drawdown": metrics.max_drawdown,
        "r1_pvalue": r1_pvalue,
        "bootstrap_ci_low": bootstrap.ci_low if bootstrap else None,
        "bootstrap_ci_high": bootstrap.ci_high if bootstrap else None,
        "wf_windows": wf_windows,
        "wf_windows_pf_gt_1": wf_windows_pf_gt_1,
    }
