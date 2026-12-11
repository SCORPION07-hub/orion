"""Laboratório de validação (Fase 3, sub-etapa 3.2).

Uma função recebe uma hipótese pré-registrada + série + custos e
executa backtest + walk-forward + R1 + bootstrap, registrando
``EvaluationRecord`` + ``ExperimentRecord`` (e os trades) NUMA
ÚNICA transação, com identidade determinística de experimento
(sem duplicatas em reexecuções).

Regras (proposta técnica §6, §9 3.2):
- Recusa experimento sem hipótese pré-registrada, sem segmento,
  ou com segmento ``holdout`` (nesta fase).
- Gate de experimento (G1/I-25, P-11, sem exceção): ``run_experiment``
  chama ``core.governance.guard_experimento`` antes de qualquer
  cálculo ou escrita — exige ApprovalRecord aprovado com escopo
  ``experimento`` E o vínculo exato ``experimento:<hypothesis_id>``;
  sem ele, ``PermissionError`` (fail-closed) e a tentativa negada é
  registrada.
- Avaliação + experimento + trades numa única
  ``memory.transaction()`` — erro no meio dá rollback total.
- Identidade determinística: hash canônico do descritor
  (hipótese + segmento + método + custos + commit git + manifesto
  dos dados). Reexecução idêntica é recusada como duplicata.
  O descritor inclui os parâmetros metodológicos (E1, Fase 3
  Etapa 1): wf_train_size, wf_test_size, r1_n_sims, r1_seed_base,
  bootstrap_n_resamples, bootstrap_seed e family_m — reexecutar
  com N, m, WF ou seed diferentes é um experimento NOVO (novo id),
  nunca UPDATE do registro antigo, que mantém seu id como fato
  histórico.
- O experimento NUNCA é registrado com status "falhou" por erro
  de execução: erro antes da transação não grava nada; erro
  dentro da transação dá rollback.

Metodologia (scripts/reevaluate_lab.py e scripts/run_exp2.py):
custos 0,1%/lado + 5 bps slippage, warm-up 250 (mínimo 200),
walk-forward congelado por timeframe (E2, P-22): 1h (4320, 2160)
e 1d (250, 125), R1 com 100.000 simulações e semente base 42
(A7-1, P-13), bootstrap em blocos com 10000 reamostragens e
semente 7, família declarada antes (EXP-1: m=14; EXP-2: m=1).

Família (FAM-1/U17, P-15/P-16): a regra única R-FAM é m=14 nos
registros históricos e nas erratas e m=15 para decisões futuras e
para a janela histórica como um todo, com correção ×2m para R1 e
binomial. O livro-razão (``family_ledger``, core/memory.py) é a
única fonte de verdade do ``m`` por janela; ``run_experiment``
com ``window_id`` valida o ``family_m`` e o N do R1 contra ele
antes de qualquer cálculo (falha fechada). Crescer ``m`` é um
evento novo no livro-razão, com recorrigição e revogação
append-only quando uma significância se perde — nunca UPDATE.

Atomicidade (E11, P-23): ``validate_evaluation_set`` recusa
decidir sobre um conjunto de avaliações com Ns de R1 misturados
(tudo-ou-nada por conjunto). Holm (P-25) é reportado no
``result_summary`` (``r1_pvalue_holm``) sobre os R1 p-valores das
avaliações do mesmo segmento e mesma família registradas até aqui;
o decisivo continua sendo o Bonferroni (``r1_pvalue_corrigido``).
O p-valor BRUTO nunca decide (F-R1-1): ver ``r1_passou``.

Segmento "forward" (P-08): o vocabulário aceita o valor
(``segment="forward"``) — só a definição/aceitação. Nenhum
experimento forward é executado aqui e nenhuma coleta forward
existe; a execução forward depende de autorização futura.

Só stdlib + pandas/numpy. Sem prints em código de biblioteca.
"""

__all__ = [
    "LabConfig",
    "LEARNING_NAMESPACE",
    "DuplicateExperimentError",
    "experiment_identity",
    "register_hypothesis",
    "run_experiment",
    "declare_family_window",
    "record_family_growth",
    "family_m_vigente",
    "validate_family_against_ledger",
    "validate_evaluation_set",
    "holm_adjusted_pvalues",
    "r1_passou",
    "SAMP1_MIN_TRADES_GLOBAL",
    "A4_MIN_EXPECTANCY",
    "global_sample_sufficient",
    "a4_passou",
    "classify_evidence",
    "confidence_for_evidence_class",
]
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
from indicators.warmup import verify_warmup

from core.contracts import (
    Costs,
    EvaluationRecord,
    ExperimentRecord,
    FrozenDict,
    HypothesisRecord,
    HypothesisState,
    canonical_json,
)
from core.governance import guard_experimento
from core.timeutil import now_utc as _now
from core.memory import Memory
from strategies.backtest import run_backtest
from strategies.metrics import compute_metrics, holm_adjust
from strategies.r1 import (
    ALPHA_12M,
    ALPHA_24M,
    DEFAULT_N_SIMS,
    m_max_por_marco,
    r1_pvalue_corrigido,
)
from strategies.walkforward import walk_forward_lab, wf_sizes_for

from .adapters import (
    bootstrap_eval,
    metrics_from_result,
    periods_per_year_for,
    r1_eval,
    trades_to_records,
    validate_family_m_unique,
)

__all__ = [
    "LabConfig",
    "LEARNING_NAMESPACE",
    "DuplicateExperimentError",
    "experiment_identity",
    "register_hypothesis",
    "run_experiment",
    "SAMP1_MIN_TRADES_GLOBAL",
    "A4_MIN_EXPECTANCY",
    "global_sample_sufficient",
    "a4_passou",
    "classify_evidence",
    "confidence_for_evidence_class",
]

# Namespace fixo para a identidade determinística de experimento
# (uuid5 sobre o JSON canônico do descritor).
LEARNING_NAMESPACE = uuid.UUID("a3f1c2e4-4b5a-4c8d-9e6f-0123456789ab")

_REPO_ROOT = Path(__file__).resolve().parent.parent

# Segmentos que o laboratório aceita nesta fase. O holdout é
# recusado: a validação primária é forward/paper (proposta §8).
# "forward" é vocabulário aceito (P-08, emenda aditiva) — só a
# definição/aceitação do valor; nenhum experimento forward é
# executado nesta fase e nenhuma coleta forward existe.
_ALLOWED_SEGMENTS = ("desenvolvimento", "validacao", "forward")

# Chaves fixas do result_summary do ExperimentRecord (§9 3.2).
# E2 (P-22): os pares congelados de WF por timeframe e os tamanhos
# efetivos usados. A7-1/FAM-1: o R1 corrigido (decisivo) e o Holm
# (reportado, nunca decisório) junto com o p-valor bruto.
_SUMMARY_KEYS = (
    "n_trades",
    "total_return",
    "profit_factor",
    "expectancy",
    "max_drawdown",
    "wf_windows",
    "wf_windows_pf_gt_1",
    "wf_train_size",
    "wf_test_size",
    "wf_1h_train_size",
    "wf_1h_test_size",
    "wf_1d_train_size",
    "wf_1d_test_size",
    # E2/D-X6: override sintético explícito (só True é registrado;
    # ausente/False = par congelado).
    "wf_override_synthetic",
    # I-70/D-X20 (Wave 4): a prova de warm-up (verify_warmup) e o
    # warm-up mínimo efetivo (maior entre o piso do lab e o lookback
    # da versão). ``warmup_proof_override_synthetic`` só é registrado
    # quando True (mesmo padrão do D-X6).
    "warmup_proof",
    "required_warm_up",
    "warmup_proof_override_synthetic",
    # T1: vínculo manifesto→banco — o eco do backtest.
    "manifest_sha256",
    "manifest_symbol",
    "manifest_source",
    "manifest_timeframe",
    "manifest_proventos",
    "manifest_rows",
    "r1_pvalue",
    "r1_pvalue_corrigido",
    "r1_pvalue_holm",
    "r1_error",
    "a4_passou",
    "a4_min_expectancy",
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
    250 (mínimo 200), capital inicial 10000, R1 com 100.000
    simulações e semente base 42 (A7-1, P-13), bootstrap com 10000
    reamostragens e semente 7. ``family_m`` é declarado antes de
    rodar (EXP-1: 14; EXP-2: 1); None = sem família declarada.
    ``git_commit`` None = HEAD atual.

    Walk-forward (E2, P-22; imposição D-X6, Wave 2b): os tamanhos
    são congelados por timeframe — 1h (4320, 2160) e 1d (250, 125)
    — e registrados no descritor e no result_summary
    (``wf_1h_*``/``wf_1d_*``). ``wf_train_size``/``wf_test_size``
    None = usar o par congelado do timeframe do experimento; um
    valor explícito fora do par congelado é RECUSADO por
    ``run_experiment`` sem ``wf_override_synthetic=True``
    (override só para jobs sintéticos, registrado no descritor
    e no resumo).
    """

    fee_pct: float = 0.001
    slippage_bps: float = 5.0
    warm_up: int = 250
    min_warm_up: int = 200
    initial_capital: float = 10000.0
    r1_n_sims: int = DEFAULT_N_SIMS
    r1_seed_base: int = 42
    bootstrap_seed: int = 7
    bootstrap_n_resamples: int = 10000
    wf_train_size: int | None = None
    wf_test_size: int | None = None
    wf_1h_train_size: int = 4320
    wf_1h_test_size: int = 2160
    wf_1d_train_size: int = 250
    wf_1d_test_size: int = 125
    family_m: int | None = None
    git_commit: str | None = None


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
                git_commit: str, data_manifest: dict,
                r1_n_sims: int, r1_seed_base: int,
                bootstrap_n_resamples: int, bootstrap_seed: int,
                wf_train_size: int, wf_test_size: int,
                family_m: int | None,
                wf_1h_train_size: int = 4320,
                wf_1h_test_size: int = 2160,
                wf_1d_train_size: int = 250,
                wf_1d_test_size: int = 125,
                wf_override_synthetic: bool = False,
                warmup_proof_override_synthetic: bool = False) -> dict:
    """Descritor canônico do experimento (§6, 'Sem duplicatas').

    Chaves exatas: hypothesis_id, segment, method, fee_pct,
    slippage_bps, warm_up, git_commit, data_manifest (dict com
    symbol/timeframe/rows/period_start/period_end), r1_n_sims,
    r1_seed_base, bootstrap_n_resamples, bootstrap_seed,
    wf_train_size, wf_test_size, family_m.

    E1 (Fase 3 Etapa 1, P-21): os sete últimos campos são os
    parâmetros metodológicos que o descritor original não cobria —
    sem eles, reexecutar com N, m, WF ou seed novos era recusado
    como duplicata. Os registros antigos mantêm seus ids (fato
    histórico): nenhum código recalcula o descritor a partir das
    linhas gravadas (o manifesto não é persistido — ver T1), e a
    verificação de integridade é sobre a cadeia de hashes das
    linhas, não sobre o descritor.

    E2 (Fase 3 Etapa 2, P-22): os pares congelados de WF por
    timeframe (wf_1h_*, wf_1d_*) também entram no descritor —
    mudar o congelamento produz experimento novo, nunca UPDATE.
    ``wf_train_size``/``wf_test_size`` aqui são os tamanhos
    EFETIVOS usados na execução (resolvidos a partir do par
    congelado do timeframe quando a configuração não os fixa).

    E2/D-X6 (Wave 2b): o override sintético (``wf_override_synthetic``)
    entra no descritor SÓ quando True — a chave é o registro
    visível do override, e a sua presença muda a identidade (o
    experimento com override nunca colide com o congelado). Sem
    override o descritor é byte-idêntico ao anterior: a
    identidade dos experimentos congelados não muda.
    """
    descriptor = {
        "hypothesis_id": hypothesis_id,
        "segment": segment,
        "method": method,
        "fee_pct": fee_pct,
        "slippage_bps": slippage_bps,
        "warm_up": warm_up,
        "git_commit": git_commit,
        "data_manifest": data_manifest,
        "r1_n_sims": r1_n_sims,
        "r1_seed_base": r1_seed_base,
        "bootstrap_n_resamples": bootstrap_n_resamples,
        "bootstrap_seed": bootstrap_seed,
        "wf_train_size": wf_train_size,
        "wf_test_size": wf_test_size,
        "family_m": family_m,
        "wf_1h_train_size": wf_1h_train_size,
        "wf_1h_test_size": wf_1h_test_size,
        "wf_1d_train_size": wf_1d_train_size,
        "wf_1d_test_size": wf_1d_test_size,
    }
    if wf_override_synthetic:
        descriptor["wf_override_synthetic"] = True
    # I-70/D-X20 (Wave 4): o override da prova de warm-up entra no
    # descritor SÓ quando True — mesmo padrão do D-X6: a presença
    # muda a identidade (o experimento com override nunca colide
    # com o comprovado). Sem override o descritor é byte-idêntico
    # ao anterior.
    if warmup_proof_override_synthetic:
        descriptor["warmup_proof_override_synthetic"] = True
    return descriptor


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


def _validate_segment(segment: str) -> None:
    """Valida o segmento (P-08: "forward" é vocabulário aceito).

    Levanta ValueError para qualquer segmento fora de
    ``_ALLOWED_SEGMENTS`` — "holdout" é recusado nesta fase.
    Aceitar "forward" aqui é só aceitar o valor do vocabulário:
    nenhum experimento forward é executado por esta função e
    nenhuma coleta forward existe (a execução forward depende de
    autorização futura).
    """
    if segment not in _ALLOWED_SEGMENTS:
        raise ValueError(
            "holdout recusado — o laboratório não avalia o segmento "
            f"{segment!r} nesta fase (só 'desenvolvimento', "
            "'validacao' e 'forward')")


def _planned_method(n_rows: int, train_size: int, test_size: int,
                    warm_up: int) -> str:
    """Método do experimento, decidido antes de qualquer cálculo.

    ``walk_forward_lab`` só produz janelas quando
    ``warm_up + train + test <= n``; abaixo disso o experimento é
    só backtest. A decisão é aritmética e determinística — o
    método do descritor de identidade é o mesmo que será
    executado e registrado.
    """
    if n_rows >= warm_up + train_size + test_size:
        return "walk_forward_lab"
    return "backtest"


def r1_passou(p_bruto, family_m, alfa: float = 0.05) -> bool:
    """Decisão R1 sobre o valor-p CORRIGIDO (F-R1-1).

    O p-valor bruto NUNCA decide: a aprovação exige
    min(1, p_bruto × 2m) < alfa. Sem p-valor ou sem família
    declarada, falha fechada (False).
    """
    if p_bruto is None or family_m is None:
        return False
    return r1_pvalue_corrigido(p_bruto, family_m) < alfa


# Piso SAMP-1 de existência (P-28, revisão §4.7): 5 trades no
# global. Sem global registrado, não há célula (as células são
# gated pelo global). Abaixo do piso não existe classe de
# evidência — o aprendizado é "insuficiente", fail-closed.
SAMP1_MIN_TRADES_GLOBAL = 5

# Efeito mínimo A4 (P-19/P-29): 0,2%/trade. É o δ da SAMP-1
# (a negativa exige ci_high < δ; "sem poder" exige ci_high >= δ)
# e o critério A4 do seletor forward (mesmo valor).
A4_MIN_EXPECTANCY = 0.002


def global_sample_sufficient(n_trades) -> bool:
    """O global atinge o piso SAMP-1 de existência (n >= 5)?

    ``None`` (amostra desconhecida) é insuficiente — falha fechada.
    """
    return n_trades is not None and int(n_trades) >= SAMP1_MIN_TRADES_GLOBAL


def a4_passou(expectancy):
    """Critério A4 (I-66, P-29): expectância >= 0,2%/trade.

    Devolve True/False; None quando não há expectância (sem dado
    para julgar — fail-closed, nunca convertido em 0).
    """
    if expectancy is None:
        return None
    return float(expectancy) >= A4_MIN_EXPECTANCY


def classify_evidence(n_trades, *, ci_low=None, ci_high=None,
                      r1_corr=None, expectancy=None,
                      profit_factor=None, has_own_ic=True) -> str:
    """Classe de evidência SAMP-1 (§4.4.2 da revisão, P-28–P-31/P-35).

    Partição por precedência fixa — toda combinação registrada cai
    em exatamente uma classe (o campo ``evidence_class`` do
    ``LearningRecord``, P-30):

    1. ``"insuficiente"`` — n < piso 5 (P-28) ou n desconhecido.
       Sem global registrado, não há célula.
    2. ``"sem_evidencia"`` — bootstrap ausente (ci_low/ci_high
       None) ou sem IC próprio (``has_own_ic=False``: a célula
       herda o IC global, que NÃO conta para classificá-la,
       §4.4.3). Números pontuais são descritivos.
    3. ``"positiva"`` — ci_low > 0 E n >= 30 E R1 corrigido
       < 0,05 E expectância > 0 E PF finito > 1. PF ``inf``/None
       (sem perdas observadas) NÃO satisfaz a perna do PF.
    4. ``"negativa"`` — bootstrap existe E ci_high < δ (0,2%/trade):
       o IC inteiro descarta até o efeito mínimo. NÃO exige
       n >= 30 (P-31): descartar um efeito pequeno é mais barato
       que afirmar um.
    5. ``"sem_poder"`` — todo o resto com IC existente: IC inclui
       zero sem descartar o efeito mínimo (ci_low <= 0 e
       ci_high >= δ), ou discordância entre testes (ci_low > 0
       mas alguma perna da positiva falha — R1, PF, n ou
       expectância).

    Precedência decidida aqui (o texto da revisão afirma que
    ci_low > 0 com ci_high < δ seria impossível — não é: um IC
    todo em (0, δ) satisfaz as duas leituras): o ramo ci_low > 0
    é avaliado primeiro — IC positivo com todas as pernas é
    "positiva"; sem todas as pernas é "sem_poder" (discordância),
    nunca "negativa". Uma negativa exige ci_low <= 0.
    """
    if not global_sample_sufficient(n_trades):
        return "insuficiente"
    if not has_own_ic or ci_low is None or ci_high is None:
        return "sem_evidencia"
    if ci_low > 0:
        pf_ok = (profit_factor is not None
                 and profit_factor != float("inf")
                 and profit_factor > 1)
        if (int(n_trades) >= 30
                and r1_corr is not None and r1_corr < 0.05
                and expectancy is not None and expectancy > 0
                and pf_ok):
            return "positiva"
        return "sem_poder"
    if ci_high < A4_MIN_EXPECTANCY:
        return "negativa"
    return "sem_poder"


def confidence_for_evidence_class(evidence_class,
                                  has_validation=False) -> str:
    """Confiança derivada da classe (§4.4.4, P-35).

    "media"/"alta" só existem para evidência positiva (alta exige
    avaliação em segmento "validacao"); todas as demais classes —
    negativa, sem poder, sem evidência, insuficiente — são sempre
    "baixa". Confiança mede "força para propor investigação de
    vantagem", não "certeza da conclusão": a certeza da negativa
    vive na classe e nos números, não no enum.
    """
    if evidence_class == "positiva":
        return "alta" if has_validation else "media"
    return "baixa"


def holm_adjusted_pvalues(p_values) -> list:
    """Holm-Bonferroni sobre uma família de valores-p (P-25).

    Envolve ``strategies.metrics.holm_adjust``: ordena, ajusta
    p_(i) por (m − i + 1), impõe monotonicidade e devolve na ordem
    original. Levanta ValueError com lista vazia fora do caso
    trivial (lista vazia devolve []) ou com valor-p None — um
    valor-p ausente não entra na família. Reportado, nunca
    decisório: o decisivo continua sendo o Bonferroni.
    """
    values = list(p_values or [])
    if any(p is None for p in values):
        raise ValueError(
            "valor-p None não entra na família de Holm (sem R1 "
            "não há o que ajustar)")
    return holm_adjust(values)


def declare_family_window(memory: Memory, window_id: str,
                          family_m: int, n_r1_sims: int | None = None,
                          note: str | None = None,
                          git_commit: str | None = None) -> int:
    """Declara a família de uma janela no livro-razão (U17, P-15).

    Primeira e única declaração da janela: o ``m`` é o nº de
    combinações (estratégia × símbolo × timeframe) declaradas no
    pré-registro da janela (R-FAM). Registra os tetos de m por
    marco dados o N (P-24) e o fator 2m (P-16). Devolve o seq do
    evento. Segunda declaração da mesma janela é recusada —
    crescer ``m`` é ``record_family_growth``, nunca nova
    declaração.
    """
    n = DEFAULT_N_SIMS if n_r1_sims is None else int(n_r1_sims)
    if family_m is None or int(family_m) < 1:
        raise ValueError("family_m deve ser ao menos 1")
    if n < 1:
        raise ValueError("n_r1_sims deve ser ao menos 1")
    if memory.latest_family_ledger(window_id) is not None:
        raise ValueError(
            f"janela {window_id!r} já declarada no livro-razão — "
            "crescer m é record_family_growth, nunca nova declaração")
    return memory.append_family_ledger_event(
        window_id, "declaracao", int(family_m), n_r1_sims=n,
        m_max_12m=m_max_por_marco(n, ALPHA_12M),
        m_max_24m=m_max_por_marco(n, ALPHA_24M),
        note=note, git_commit=git_commit or _current_git_commit())


def family_m_vigente(memory: Memory, window_id: str) -> int | None:
    """``m`` vigente da janela no livro-razão (None sem declaração)."""
    latest = memory.latest_family_ledger(window_id)
    return None if latest is None else int(latest["family_m"])


def validate_family_against_ledger(memory: Memory, window_id: str,
                                   family_m, n_r1_sims=None) -> None:
    """Valida ``family_m`` (e o N, se dado) contra o livro-razão.

    Falha fechada: janela sem declaração, ``family_m`` divergente
    do ``m`` vigente, ou N divergente do N vigente recusam o
    experimento antes de qualquer cálculo (E11 para o N).
    """
    latest = memory.latest_family_ledger(window_id)
    if latest is None:
        raise ValueError(
            f"janela {window_id!r} sem declaração no livro-razão "
            "(U17) — declare a família antes de avaliar")
    if family_m is None or int(family_m) != int(latest["family_m"]):
        raise ValueError(
            f"family_m {family_m!r} diverge do m vigente da janela "
            f"{window_id!r} no livro-razão (m={latest['family_m']})")
    if (n_r1_sims is not None and latest["n_r1_sims"] is not None
            and int(n_r1_sims) != int(latest["n_r1_sims"])):
        raise ValueError(
            f"r1_n_sims {n_r1_sims!r} diverge do N vigente da janela "
            f"{window_id!r} no livro-razão (N={latest['n_r1_sims']}) "
            "— mistura de Ns recusa decisão (E11)")


def record_family_growth(memory: Memory, window_id: str,
                         new_family_m: int, p_bruto=None,
                         alfa: float = 0.05, note: str | None = None,
                         git_commit: str | None = None) -> dict:
    """Cresce ``m`` da janela, com recorrigição append-only (U17).

    Apende "crescimento_m" (o ``m`` novo, com os tetos dados o N
    vigente) e, quando ``p_bruto`` é dado, "recorrigicao" (o p
    corrigido antes e depois, com o fator 2m) e, se a
    significância se perde (p_corr_antes < alfa ≤ p_corr_depois),
    "revogacao". NUNCA UPDATE: a declaração original permanece
    intacta e cada evento cita o anterior em ``supersedes_seq``.
    Crescer além do teto de 12m (P-24) é recusado — o marco
    voltaria a ser insatisfazível (o defeito A7-1).

    Devolve {"crescimento_seq", "recorrigicao_seq"|None,
    "revogacao_seq"|None, "revogou", "p_corr_antes",
    "p_corr_depois"}.
    """
    latest = memory.latest_family_ledger(window_id)
    if latest is None:
        raise ValueError(
            f"janela {window_id!r} sem declaração no livro-razão "
            "(U17) — declare a família antes de crescer m")
    old_m = int(latest["family_m"])
    new_m = int(new_family_m)
    if new_m <= old_m:
        raise ValueError(
            f"crescimento de m exige m maior que o vigente "
            f"({old_m}); recebido {new_m}")
    n = (int(latest["n_r1_sims"]) if latest["n_r1_sims"] is not None
         else DEFAULT_N_SIMS)
    teto_12m = m_max_por_marco(n, ALPHA_12M)
    if new_m > teto_12m:
        raise ValueError(
            f"m={new_m} acima do teto de 12 meses (m ≤ {teto_12m} "
            f"com N={n}) — o marco voltaria a ser insatisfazível "
            "(P-24)")
    teto_24m = m_max_por_marco(n, ALPHA_24M)
    git = git_commit or _current_git_commit()
    seq_cresc = memory.append_family_ledger_event(
        window_id, "crescimento_m", new_m, n_r1_sims=n,
        m_max_12m=teto_12m, m_max_24m=teto_24m,
        supersedes_seq=int(latest["seq"]),
        note=note or f"m {old_m} -> {new_m}",
        git_commit=git)
    result = {"crescimento_seq": seq_cresc, "recorrigicao_seq": None,
              "revogacao_seq": None, "revogou": False,
              "p_corr_antes": None, "p_corr_depois": None}
    if p_bruto is None:
        return result
    antes = r1_pvalue_corrigido(p_bruto, old_m)
    depois = r1_pvalue_corrigido(p_bruto, new_m)
    result["p_corr_antes"] = antes
    result["p_corr_depois"] = depois
    seq_rec = memory.append_family_ledger_event(
        window_id, "recorrigicao", new_m, n_r1_sims=n,
        m_max_12m=teto_12m, m_max_24m=teto_24m,
        supersedes_seq=seq_cresc,
        note=(f"recorrigicao p_bruto={p_bruto}: {antes} -> "
              f"{depois} (alfa={alfa})"),
        git_commit=git, p_bruto=float(p_bruto), p_corr_antes=antes,
        p_corr_depois=depois, alfa=float(alfa))
    result["recorrigicao_seq"] = seq_rec
    if antes < alfa <= depois:
        seq_rev = memory.append_family_ledger_event(
            window_id, "revogacao", new_m, n_r1_sims=n,
            m_max_12m=teto_12m, m_max_24m=teto_24m,
            supersedes_seq=seq_rec,
            note=(f"significancia perdida: p_corr {antes} -> "
                  f"{depois} (alfa={alfa})"),
            git_commit=git, p_bruto=float(p_bruto),
            p_corr_antes=antes, p_corr_depois=depois,
            alfa=float(alfa))
        result["revogacao_seq"] = seq_rev
        result["revogou"] = True
    return result


def validate_evaluation_set(rows, window_id=None,
                            memory=None) -> int:
    """Gate de atomicidade da reexecução (E11, P-23).

    Valida um conjunto de avaliações ANTES de qualquer decisão
    sobre ele: (a) o N do R1 é único no conjunto — mistura de Ns
    recusa decisão (falha fechada; p-valores de N diferentes não
    são comparáveis nem combináveis numa mesma família); (b) o
    ``family_m`` é único (R-FAM); (c) com ``window_id``, o ``m``
    e o N conferem com o livro-razão da janela. Devolve o N comum.
    ``rows`` são linhas (dicts) ou EvaluationRecords.
    """
    rows = list(rows or [])
    if not rows:
        raise ValueError(
            "conjunto de avaliações vazio: nada a validar (E11)")
    ns = []
    for row in rows:
        n = (row.get("r1_n_sims") if isinstance(row, dict)
             else getattr(row, "r1_n_sims", None))
        if n is None:
            raise ValueError(
                "avaliação sem r1_n_sims: sem N não há como "
                "garantir atomicidade (E11)")
        ns.append(int(n))
    unique_ns = sorted(set(ns))
    if len(unique_ns) != 1:
        raise ValueError(
            "mistura de Ns no R1 no conjunto de avaliações: "
            f"{unique_ns} — a reexecução é tudo-ou-nada por "
            "conjunto; enquanto houver mistura, o seletor "
            "recusa-se a decidir (E11)")
    family_m = validate_family_m_unique(rows)
    if window_id is not None:
        if memory is None:
            raise ValueError(
                "window_id exige memory para validar contra o "
                "livro-razão")
        validate_family_against_ledger(
            memory, window_id, family_m, unique_ns[0])
    return unique_ns[0]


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


def _prepare_experiment(memory, hypothesis, df, strategy_name,
                        strategy_version, symbol, timeframe, segment,
                        config=None, data_manifest=None, window_id=None,
                        wf_override_synthetic=False,
                        warmup_proof_override_synthetic=False,
                        requested_by="lab"):
    """Validações (0)–(4) + identidade, ANTES de qualquer cálculo.

    Extraído de ``run_experiment`` (I-51): gate G1, segmento,
    livro-razão da janela, pré-registro, warm-up, congelamento de
    WF (E2/D-X6), versão na biblioteca, descritor e checagem de
    duplicata. Nada aqui calcula resultado nem escreve avaliação —
    só valida (o gate registra a negação quando recusa, como antes)
    e devolve ``{"now", "git_commit", "costs", "method",
    "manifest", "descriptor", "experiment_id", "wf_train_size",
    "wf_test_size", "warmup_proof", "required_warm_up"}``. Lógica
    idêntica à que vivia em ``run_experiment`` — só o lugar mudou
    (ver ``tests/test_wave2c_higiene.py::TestLabPrepare`` e a suíte
    do lab).

    I-70/D-X20 (Wave 4): a prova de warm-up é PORTÃO — antes de
    qualquer cálculo, ``verify_warmup`` comprova que ``warm_up``
    linhas bastam para os indicadores (tol 1e-6); série curta
    demais para comprovar ou prova reprovada recusam a avaliação
    (falha fechada). O override ``warmup_proof_override_synthetic``
    é só para jobs sintéticos (registrado no descritor quando
    True, mesmo padrão do D-X6 para o WF). O warm-up efetivo
    exigido é ``required_warm_up`` = maior entre o piso do lab
    (``min_warm_up``) e o lookback dos indicadores da versão
    registrada (M-09).
    """
    cfg = config or LabConfig()
    now = _now()

    # (0) Gate de experimento (G1/I-25, P-11): sem aprovação
    # vinculada à hipótese, nada é calculado nem escrito.
    # ``requested_by`` padrão "lab": o chamador que conhece o
    # solicitante humano deve declará-lo; o valor só alimenta o
    # registro da negação quando recusado (a autorização em si é
    # por escopo + vínculo, não por solicitante).
    guard_experimento(memory, requested_by,
                      hypothesis_id=hypothesis.hypothesis_id)

    # (1) Segmento.
    _validate_segment(segment)

    # (1b) Janela no livro-razão (U17): family_m e N conferem.
    if window_id is not None:
        validate_family_against_ledger(
            memory, window_id, cfg.family_m, cfg.r1_n_sims)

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
    if cfg.wf_train_size is not None and cfg.wf_train_size < 10 \
            or cfg.wf_test_size is not None and cfg.wf_test_size < 5:
        raise ValueError(
            "wf_train_size deve ser ao menos 10 e wf_test_size ao "
            "menos 5")
    # Tamanhos efetivos de WF (E2): o par congelado do timeframe
    # quando a configuração não fixa os tamanhos.
    frozen_train, frozen_test = wf_sizes_for(timeframe)
    wf_train_size = (cfg.wf_train_size if cfg.wf_train_size is not None
                     else frozen_train)
    wf_test_size = (cfg.wf_test_size if cfg.wf_test_size is not None
                    else frozen_test)
    # (3b) Congelamento de WF IMPOSO (E2/D-X6, Wave 2b): tamanho
    # fora do par congelado só passa por override EXPLÍCITO de
    # job sintético — nunca silenciosamente. Fail-closed, antes
    # de qualquer cálculo ou escrita.
    if ((wf_train_size, wf_test_size) != (frozen_train, frozen_test)
            and not wf_override_synthetic):
        raise ValueError(
            "tamanhos de walk-forward fora do par congelado do "
            f"timeframe {timeframe!r}: ({wf_train_size}, "
            f"{wf_test_size}) — o par congelado é "
            f"({frozen_train}, {frozen_test}) (E2/D-X6); só jobs "
            "sintéticos passam, com wf_override_synthetic=True "
            "explícito (registrado no descritor e no resumo)")

    # (3c) Prova de warm-up (I-70/D-X20, Wave 4): comprovar que
    # `warm_up` linhas bastam para os indicadores ANTES de qualquer
    # cálculo. A comprovação exige referência com ao menos o dobro
    # de histórico do warm-up — série curta demais para comprovar
    # recusa (falha fechada). Jobs sintéticos passam só por
    # override EXPLÍCITO, registrado no descritor.
    warmup_proof = None
    if warmup_proof_override_synthetic:
        pass
    else:
        evaluated_rows = min(200, len(df) - 2 * cfg.warm_up)
        if evaluated_rows < 1:
            raise ValueError(
                "warm-up sem comprovação (I-70/D-X20): a série tem "
                f"{len(df)} linhas e o warm-up é {cfg.warm_up} — "
                "a comprovação exige ao menos o dobro de histórico "
                "(referência >= 2 × warm_up); sem ela, nenhuma "
                "avaliação silenciosa sem warm-up comprovado")
        proof = verify_warmup(df, cfg.warm_up,
                              evaluated_rows=evaluated_rows)
        if not proof["ok"]:
            raise ValueError(
                "prova de warm-up reprovada (I-70/D-X20): "
                f"warm_up {cfg.warm_up} não é suficiente para os "
                f"indicadores (erro máx "
                f"{proof['max_error']:.2e}, tol 1e-6) — "
                "aumente o warm-up ou corrija os indicadores")
        warmup_proof = {
            "warm_up": int(cfg.warm_up),
            "tol": 1e-6,
            "ok": True,
            "max_error": float(proof["max_error"]),
            "n_reference_rows": int(proof["n_reference_rows"]),
            "n_evaluated_rows": int(proof["n_evaluated_rows"]),
        }

    # (4) Versão registrada na biblioteca (FK de trades/evaluations).
    version = memory.get_strategy_version(strategy_name,
                                          strategy_version)
    if version is None:
        raise ValueError(
            f"versão não registrada na biblioteca: {strategy_name} "
            f"{strategy_version} — registre-a antes de avaliar")
    # M-09 (Wave 4): o warm-up da avaliação tem de cobrir o
    # lookback dos indicadores da versão registrada — o campo
    # `warm_up_lookback` da semente agora é portão, não decoração.
    required_warm_up = max(cfg.min_warm_up, version.warm_up_lookback)
    if cfg.warm_up < version.warm_up_lookback:
        raise ValueError(
            f"warm_up ({cfg.warm_up}) abaixo do lookback dos "
            f"indicadores da versão registrada "
            f"({version.warm_up_lookback}) — o warm-up precisa "
            "cobrir os indicadores (M-09)")

    git_commit = cfg.git_commit or _current_git_commit()
    costs = Costs(fee_pct=cfg.fee_pct, slippage_bps=cfg.slippage_bps)
    method = _planned_method(len(df), wf_train_size, wf_test_size,
                             cfg.warm_up)
    manifest = (dict(data_manifest) if data_manifest is not None
                else _manifest_from_df(df, symbol, timeframe))
    descriptor = _descriptor(
        hypothesis.hypothesis_id, segment, method, cfg.fee_pct,
        cfg.slippage_bps, cfg.warm_up, git_commit, manifest,
        cfg.r1_n_sims, cfg.r1_seed_base, cfg.bootstrap_n_resamples,
        cfg.bootstrap_seed, wf_train_size, wf_test_size,
        cfg.family_m, cfg.wf_1h_train_size, cfg.wf_1h_test_size,
        cfg.wf_1d_train_size, cfg.wf_1d_test_size,
        wf_override_synthetic=bool(wf_override_synthetic),
        warmup_proof_override_synthetic=bool(
            warmup_proof_override_synthetic))
    experiment_id = str(uuid.uuid5(LEARNING_NAMESPACE,
                                   canonical_json(descriptor)))
    if memory.get_row("experiments", "experiment_id",
                      experiment_id) is not None:
        raise DuplicateExperimentError(
            f"experimento já registrado: {experiment_id} "
            f"(hipótese {hypothesis.hypothesis_id}, segmento {segment})")

    return {
        "now": now,
        "git_commit": git_commit,
        "costs": costs,
        "method": method,
        "manifest": manifest,
        "descriptor": descriptor,
        "experiment_id": experiment_id,
        "wf_train_size": wf_train_size,
        "wf_test_size": wf_test_size,
        "warmup_proof": warmup_proof,
        "required_warm_up": required_warm_up,
    }


def run_experiment(memory: Memory, hypothesis: HypothesisRecord, df,
                   signal_fn, strategy_name: str, strategy_version: str,
                   symbol: str, timeframe: str, segment: str,
                   config: LabConfig | None = None,
                   data_manifest: dict | None = None,
                   contexts: dict | None = None,
                   r1_seed_offset: int = 0,
                   window_id: str | None = None,
                   wf_override_synthetic: bool = False,
                   warmup_proof_override_synthetic: bool = False,
                   requested_by: str = "lab") -> dict:
    """Executa UMA hipótese pré-registrada e registra o ciclo.

    Validações, nesta ordem, ANTES de qualquer escrita:
    (0) gate de experimento (G1/I-25, P-11, sem exceção):
    ``guard_experimento`` exige ApprovalRecord aprovado com
    escopo ``experimento`` E o vínculo exato à ação
    ``experimento:<hypothesis_id>`` — aprovação genérica sem o
    vínculo NÃO autoriza. Sem ela, levanta ``PermissionError``
    (fail-closed) e a tentativa negada é registrada. Nenhum
    caminho de gravação fica isento.
    (1) segment em ("desenvolvimento", "validacao", "forward") —
    "holdout" levanta ValueError ("holdout recusado"); "forward"
    é vocabulário aceito (P-08) e nenhum experimento forward é
    executado aqui; (1b) com ``window_id``, o ``family_m`` e o N
    do R1 conferem com o livro-razão da janela (U17) — divergência
    recusa antes de qualquer cálculo; (2) a hipótese existe
    na memória e foi pré-registrada antes de agora — senão
    ValueError ("hipótese não pré-registrada"); (3) warm-up:
    len(df) > warm_up e warm_up >= min_warm_up — senão ValueError;
    (3b) congelamento de WF (E2/D-X6, Wave 2b): os tamanhos
    efetivos têm de ser o par congelado do timeframe
    (1h (4320, 2160), 1d (250, 125)) — tamanho não-congelado sem
    ``wf_override_synthetic=True`` levanta ValueError
    fail-closed, antes de qualquer cálculo ou escrita. O override
    é só para jobs sintéticos, explícito por chamada, e fica
    registrado no descritor (chave ``wf_override_synthetic``,
    que muda a identidade) e no result_summary; (3c) prova de
    warm-up (I-70/D-X20, Wave 4): ``verify_warmup`` comprova que
    ``warm_up`` linhas bastam para os indicadores (tol 1e-6) —
    série curta demais para comprovar ou prova reprovada recusam
    a avaliação (falha fechada); o override
    ``warmup_proof_override_synthetic=True`` é só para jobs
    sintéticos (registrado no descritor e no resumo). O warm-up
    tem ainda de cobrir o lookback dos indicadores da versão
    registrada (M-09); (4) identidade determinística: se já existe
    o mesmo id, levanta DuplicateExperimentError. O id cobre os
    parâmetros metodológicos (E1): wf_train_size, wf_test_size,
    r1_n_sims, r1_seed_base, bootstrap_n_resamples, bootstrap_seed
    e family_m — mudar qualquer um deles produz um experimento novo,
    não uma duplicata — e os pares congelados de WF por timeframe
    (E2): wf_1h_* e wf_1d_*. A versão da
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

    O result_summary traz, além das chaves antigas, os tamanhos
    de WF (efetivos e os pares congelados por timeframe, E2), o
    R1 corrigido por Bonferroni ×2m (decisivo — o bruto nunca
    decide) e o Holm reportado sobre os R1 p-valores do mesmo
    segmento e mesma família registrados até aqui (P-25; None sem
    família declarada ou sem R1; nunca decisório). T1 (Wave 2b):
    o vínculo manifesto→banco — o backtest recebe o manifesto
    resolvido e ecoa ``manifest_sha256`` + campos de
    comparabilidade (símbolo, fonte, timeframe, proventos,
    linhas); o resumo carrega esse eco (``manifest_sha256``,
    ``manifest_*``). Nenhuma coluna nova no esquema: o vínculo
    vive no descritor JSON (o manifesto já estava nele) e no
    result_summary JSON.

    ``df`` é a série OHLCV (com as linhas de aquecimento incluídas,
    ex.: saída de ``prepare_segment``); os indicadores e os sinais
    são calculados aqui. ``signal_fn`` recebe o DataFrame com
    indicadores e devolve a coluna de sinais. ``contexts`` é o mapa
    opcional entry_idx -> context_id para vincular os trades.
    ``r1_seed_offset`` distingue as estratégias no R1 (EXP-1:
    TrendRSI 0, MACD 1; EXP-2: V2 1 — mesma convenção dos scripts).
    ``window_id`` vincula o experimento a uma janela declarada no
    livro-razão (U17); sem ele, não há validação de família contra
    o livro-razão. ``wf_override_synthetic`` (E2/D-X6) é o
    override explícito para jobs sintéticos — sem ele, tamanhos
    fora do par congelado são recusados. Devolve o dict com
    experiment_id, evaluation_id,
    n_trades, total_return, profit_factor, expectancy, max_drawdown,
    r1_pvalue, r1_pvalue_corrigido, r1_pvalue_holm, r1_error,
    a4_passou, a4_min_expectancy, bootstrap_ci_low,
    bootstrap_ci_high, wf_windows e wf_windows_pf_gt_1. Falha no
    R1 (I-10) não aborta: r1_pvalue fica None e ``r1_error`` traz
    o motivo registrado no resumo.
    """
    prep = _prepare_experiment(
        memory, hypothesis, df, strategy_name, strategy_version,
        symbol, timeframe, segment, config=config,
        data_manifest=data_manifest, window_id=window_id,
        wf_override_synthetic=wf_override_synthetic,
        warmup_proof_override_synthetic=warmup_proof_override_synthetic,
        requested_by=requested_by)
    cfg = config or LabConfig()
    now = prep["now"]
    git_commit = prep["git_commit"]
    costs = prep["costs"]
    method = prep["method"]
    manifest = prep["manifest"]
    descriptor = prep["descriptor"]
    experiment_id = prep["experiment_id"]
    wf_train_size = prep["wf_train_size"]
    wf_test_size = prep["wf_test_size"]

    # Cálculo, SEM escrever.
    ppy = periods_per_year_for(symbol, timeframe)
    df_signals = compute_all(df.copy())
    df_signals["signal"] = signal_fn(df_signals)
    result = run_backtest(
        df_signals, cfg.initial_capital, fee_pct=cfg.fee_pct,
        slippage_bps=cfg.slippage_bps, warm_up=cfg.warm_up,
        min_warm_up=cfg.min_warm_up, data_manifest=manifest)
    # T1 (Wave 2b): o eco do backtest — manifest_sha256 + campos
    # de comparabilidade — é o vínculo manifesto→banco. Sem eco,
    # os campos ficam None (nunca inventados).
    manifest_echo = result.get("data_manifest") or {}
    metrics = metrics_from_result(
        compute_metrics(result, ppy), ppy)
    trades = result["trades"]

    wf = None
    if method == "walk_forward_lab":
        wf = walk_forward_lab(
            df, signal_fn, train_size=wf_train_size,
            test_size=wf_test_size,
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
    # I-10: a falha no R1 NÃO aborta o experimento. Vira resultado
    # registrado com motivo (``r1_error`` no resumo): o R1 fica
    # None (fail-closed — sem p-valor não há decisão) e o motivo
    # fica gravado, nunca engolido silenciosamente. O experimento
    # (backtest + WF + bootstrap) continua válido e é registrado.
    r1_error = None
    r1_seed = cfg.r1_seed_base + int(r1_seed_offset) * cfg.r1_n_sims
    if trades:
        observed = statistics.mean(t["return"] for t in trades)
        closes_eval = df_signals["close"].iloc[cfg.warm_up:].tolist()
        durations = [t["exit_idx"] - t["entry_idx"] for t in trades]
        try:
            r1_pvalue = r1_eval(
                durations, len(closes_eval), cfg.r1_seed_base,
                seed_offset=int(r1_seed_offset), n_sims=cfg.r1_n_sims,
                closes=closes_eval, observed_expectancy=observed,
                fee_pct=cfg.fee_pct, slippage_bps=cfg.slippage_bps)
        except Exception as exc:  # noqa: BLE001 — motivo registrado
            r1_error = f"{type(exc).__name__}: {exc}"

    bootstrap = None
    if trades:
        bootstrap = bootstrap_eval(
            [t["return"] for t in trades],
            [t["entry_time"].strftime("%Y-%m") for t in trades],
            seed=cfg.bootstrap_seed,
            n_resamples=cfg.bootstrap_n_resamples, ci=0.90)

    # R1 corrigido (Bonferroni ×2m): o valor DECISIVO. O bruto
    # nunca decide (F-R1-1); sem p-valor ou sem família, None
    # (falha fechada no seletor, que já reprova esses casos).
    if r1_pvalue is None or cfg.family_m is None:
        r1_corr = None
    else:
        r1_corr = r1_pvalue_corrigido(r1_pvalue, cfg.family_m)
    # Holm reportado (P-25): sobre os R1 p-valores das avaliações
    # do mesmo segmento e mesma família já registradas, mais este.
    # É o Holm da família parcial até aqui — a família cresce até
    # o fechamento da janela, quando o Holm definitivo é
    # recalculado; o binomial fica fora (métrica complementar,
    # BIN-1). Nunca decisório. None sem R1 ou sem família.
    if r1_pvalue is None or cfg.family_m is None:
        r1_pvalue_holm = None
    else:
        pvalues = [
            row["r1_pvalue"]
            for row in memory.fetch_all("evaluations")
            if row["segment"] == segment
            and row["family_m"] == cfg.family_m
            and row["r1_pvalue"] is not None
        ]
        pvalues.append(r1_pvalue)
        r1_pvalue_holm = holm_adjusted_pvalues(pvalues)[-1]

    # A4 (I-66, P-29): efeito mínimo 0,2%/trade, avaliado sobre a
    # expectância líquida do experimento. None sem expectância.
    a4 = a4_passou(metrics.expectancy)

    summary = FrozenDict({
        "n_trades": metrics.n_trades,
        "total_return": metrics.total_return,
        "profit_factor": metrics.profit_factor,
        "expectancy": metrics.expectancy,
        "max_drawdown": metrics.max_drawdown,
        "wf_windows": wf_windows,
        "wf_windows_pf_gt_1": wf_windows_pf_gt_1,
        "wf_train_size": wf_train_size,
        "wf_test_size": wf_test_size,
        "wf_1h_train_size": cfg.wf_1h_train_size,
        "wf_1h_test_size": cfg.wf_1h_test_size,
        "wf_1d_train_size": cfg.wf_1d_train_size,
        "wf_1d_test_size": cfg.wf_1d_test_size,
        "wf_override_synthetic": bool(wf_override_synthetic),
        "warmup_proof": prep["warmup_proof"],
        "required_warm_up": prep["required_warm_up"],
        "warmup_proof_override_synthetic": bool(
            warmup_proof_override_synthetic),
        "manifest_sha256": manifest_echo.get("manifest_sha256"),
        "manifest_symbol": manifest_echo.get("symbol"),
        "manifest_source": manifest_echo.get("source"),
        "manifest_timeframe": manifest_echo.get("timeframe"),
        "manifest_proventos": manifest_echo.get("proventos"),
        "manifest_rows": manifest_echo.get("rows"),
        "r1_pvalue": r1_pvalue,
        "r1_pvalue_corrigido": r1_corr,
        "r1_pvalue_holm": r1_pvalue_holm,
        "r1_error": r1_error,
        "a4_passou": a4,
        "a4_min_expectancy": A4_MIN_EXPECTANCY,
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
        "r1_pvalue_corrigido": r1_corr,
        "r1_pvalue_holm": r1_pvalue_holm,
        "r1_error": r1_error,
        "a4_passou": a4,
        "a4_min_expectancy": A4_MIN_EXPECTANCY,
        "bootstrap_ci_low": bootstrap.ci_low if bootstrap else None,
        "bootstrap_ci_high": bootstrap.ci_high if bootstrap else None,
        "wf_windows": wf_windows,
        "wf_windows_pf_gt_1": wf_windows_pf_gt_1,
        "wf_train_size": wf_train_size,
        "wf_test_size": wf_test_size,
        "wf_1h_train_size": cfg.wf_1h_train_size,
        "wf_1h_test_size": cfg.wf_1h_test_size,
        "wf_1d_train_size": cfg.wf_1d_train_size,
        "wf_1d_test_size": cfg.wf_1d_test_size,
        "wf_override_synthetic": bool(wf_override_synthetic),
        "manifest_sha256": manifest_echo.get("manifest_sha256"),
        "manifest_symbol": manifest_echo.get("symbol"),
        "manifest_source": manifest_echo.get("source"),
        "manifest_timeframe": manifest_echo.get("timeframe"),
        "manifest_proventos": manifest_echo.get("proventos"),
        "manifest_rows": manifest_echo.get("rows"),
        "data_manifest": dict(manifest_echo) if manifest_echo else None,
    }
