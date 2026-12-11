"""Estatística da Fase 4 (Motor Binário) — validação científica.

Princípios (herdados das decisões do ORION):
- O nulo de uma operação binária NÃO é p=0,5: é o breakeven do payout,
  p* = 1/(1+payout) (payout 0,80 exige p > 55,56% para EV positivo).
- Intervalos usam n efetivo (n_eff), nunca o n bruto quando há
  sobreposição de janelas de expiração — trades sobrepostos não são
  observações independentes.
- O teste R1 é por deslocamento circular dos sinais contra os outcomes
  (preserva a autocorrelação de cada série); sorteio uniforme de sinais
  NÃO é usado como decisório em nenhum lugar deste módulo.
- TODO cálculo de p-valor da Fase 4 deve ser registrado no
  ``PValueLedger`` (append-only, com hash-chain), para que a família de
  testes seja auditável e a correção de Holm seja aplicável sem
  "esquecer" testes exploratórios.

Somente stdlib + numpy. Sem dependência de ``binary.types``.
"""

from __future__ import annotations

import hashlib
import json
import math
import os
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

Z_95 = 1.959964


# --------------------------------------------------------------------------
# Breakeven
# --------------------------------------------------------------------------

def breakeven_p(payout: float) -> float:
    """Probabilidade mínima de acerto (entre trades decisivos) para EV=0.

    EV por unidade de stake = p*payout - (1-p) = 0  =>  p* = 1/(1+payout).
    Ex.: payout=0,80 -> p*=0,5556. Payout NaN/infinito levanta
    ValueError (NaN silencioso contaminaria qualquer comparação).
    """
    if not math.isfinite(float(payout)) or payout <= 0:
        raise ValueError(f"payout deve ser finito e > 0: {payout!r}")
    return 1.0 / (1.0 + payout)


def breakeven_p_all(payout: float, tie_rate: float) -> float:
    """Breakeven da fração de vitórias sobre TODOS os trades (com empates).

    Pressupõe empate reembolsado (PnL 0). Com fração de empates ``t`` e
    fração de vitórias ``w`` sobre o total, perdas são ``1-w-t`` e
    EV = w*payout - (1-w-t) = 0  =>  w* = (1-t)/(1+payout).
    Com ``tie_rate=0`` coincide com :func:`breakeven_p`.
    """
    if not math.isfinite(float(payout)) or payout <= 0:
        raise ValueError(f"payout deve ser finito e > 0: {payout!r}")
    if not math.isfinite(float(tie_rate)) or not 0.0 <= tie_rate < 1.0:
        raise ValueError("tie_rate deve estar em [0, 1)")
    return (1.0 - tie_rate) / (1.0 + payout)


# --------------------------------------------------------------------------
# Intervalo de Wilson (com n efetivo)
# --------------------------------------------------------------------------

def wilson_interval_from_p(p: float, n_eff: float, z: float = Z_95) -> tuple:
    """Intervalo de Wilson para uma proporção ``p`` com tamanho ``n_eff``.

    ``n_eff`` pode ser fracionário (amostra efetiva após correção por
    sobreposição). Retorna ``(low, high)`` truncado em [0, 1].
    """
    if not 0.0 <= p <= 1.0:
        raise ValueError("p deve estar em [0, 1]")
    if n_eff <= 0:
        raise ValueError("n_eff deve ser > 0")
    if z <= 0:
        raise ValueError("z deve ser > 0")
    z2 = z * z
    denom = 1.0 + z2 / n_eff
    centre = (p + z2 / (2.0 * n_eff)) / denom
    half = z * math.sqrt(p * (1.0 - p) / n_eff + z2 / (4.0 * n_eff * n_eff)) / denom
    return (max(0.0, centre - half), min(1.0, centre + half))


def wilson_interval(k: float, n_eff: float, z: float = Z_95) -> tuple:
    """Intervalo de Wilson a partir de ``k`` acertos em ``n_eff``.

    ``k`` pode ser fracionário quando derivado de p*n_eff.
    """
    if n_eff <= 0:
        raise ValueError("n_eff deve ser > 0")
    if not 0.0 <= k <= n_eff:
        raise ValueError("k deve estar em [0, n_eff]")
    return wilson_interval_from_p(k / n_eff, n_eff, z=z)


# --------------------------------------------------------------------------
# Tamanho efetivo de amostra sob sobreposição
# --------------------------------------------------------------------------

def effective_sample_size(n: int, overlap_minutes: float, expiry_minutes: float,
                          trades_per_day: float = None) -> float:
    """n efetivo conservador para trades com janelas sobrepostas.

    ``overlap_minutes`` é a sobreposição entre as janelas de expiração de
    trades consecutivos (ex.: expiração de 15 min com entrada a cada 1 min
    => sobreposição de 14 min). O espaçamento entre entradas é
    ``step = expiry - overlap`` e o divisor de dependência é
    ``expiry/step``: cada bloco de ``expiry`` minutos contém no máximo
    ``expiry/step`` entradas, mas só ~1 observação independente.

        n_eff = n * step / expiry        (limitado a [1, n] se n >= 1)

    Ex.: n=1500, overlap=14, expiry=15 -> n_eff=100.
    Sem sobreposição (overlap=0) -> n_eff=n. Sobreposição total
    (overlap>=expiry) -> n_eff=1 (todas as janelas coincidem).

    ``trades_per_day`` (opcional): teto adicional assumindo mercado de
    24 h — no máximo ``1440/expiry`` janelas independentes por dia.
    Para sessões mais curtas que 24 h esse teto é frouxo (não
    conservador); nesses casos prefira não informar o parâmetro e
    confiar no divisor por sobreposição. Nunca retorna > n.
    """
    if n < 0:
        raise ValueError("n deve ser >= 0")
    if expiry_minutes <= 0:
        raise ValueError("expiry_minutes deve ser > 0")
    if overlap_minutes < 0:
        raise ValueError("overlap_minutes deve ser >= 0")
    if n == 0:
        return 0.0
    step = expiry_minutes - overlap_minutes
    if step <= 0:
        n_eff = 1.0
    else:
        n_eff = n * step / expiry_minutes
    if trades_per_day is not None:
        if trades_per_day <= 0:
            raise ValueError("trades_per_day deve ser > 0")
        days = n / trades_per_day
        cap = days * (1440.0 / expiry_minutes)
        n_eff = min(n_eff, cap)
    return float(min(float(n), max(1.0, n_eff)))


def effective_n_from_entry_times(entry_ts, expiry_minutes: float) -> float:
    """n_eff conservador a partir dos instantes reais de entrada.

    Conta, de forma gulosa, quantos trades têm janelas de expiração
    mutuamente não sobrepostas. É um piso de NÃO-SOBREPOSIÇÃO, não uma
    garantia de independência: janelas que não se sobrepõem ainda podem
    ser correlacionadas por correlação serial/regime do mercado, logo
    intervalos calculados com este n_eff podem ser mais estreitos que o
    justificável sob dependência serial. Não afirmar o contrário.
    """
    ts = sorted(float(t) for t in entry_ts)
    if not ts:
        return 0.0
    window = expiry_minutes * 60.0
    count = 0
    next_free = -math.inf
    for t in ts:
        if t >= next_free:
            count += 1
            next_free = t + window
    return float(count)


# --------------------------------------------------------------------------
# Calibração
# --------------------------------------------------------------------------

def _validate_probs_outcomes(probs, outcomes):
    p = np.asarray(probs, dtype=float)
    y = np.asarray(outcomes, dtype=float)
    if p.shape != y.shape or p.ndim != 1:
        raise ValueError("probs e outcomes devem ser vetores 1-D de mesmo tamanho")
    if p.size == 0:
        raise ValueError("probs/outcomes vazios")
    if not np.all(np.isfinite(p)) or not np.all(np.isfinite(y)):
        raise ValueError("probs/outcomes não finitos (NaN/inf)")
    if np.any((p < 0.0) | (p > 1.0)):
        raise ValueError("probs fora de [0, 1]")
    if np.any((y != 0.0) & (y != 1.0)):
        raise ValueError("outcomes devem ser 0/1 (empates devem ser excluídos antes)")
    return p, y


def brier_score(probs, outcomes) -> float:
    """Brier score: média de (p - y)^2. Menor é melhor; 0,25 = p=0,5 sempre."""
    p, y = _validate_probs_outcomes(probs, outcomes)
    return float(np.mean((p - y) ** 2))


def calibration_table(probs, outcomes, bins=10) -> list:
    """Tabela de calibração: probabilidade prevista vs frequência observada.

    ``bins``: número de faixas iguais em [0,1] ou lista de bordas.
    Retorna lista de dicts ``{bin_low, bin_high, n, mean_predicted,
    observed_rate}``; faixas vazias têm ``mean_predicted``/``observed_rate``
    = None (nunca 0 inventado). A última faixa inclui 1,0.
    """
    p, y = _validate_probs_outcomes(probs, outcomes)
    if isinstance(bins, (list, tuple, np.ndarray)):
        edges = [float(e) for e in bins]
        if len(edges) < 2 or edges[0] != 0.0 or edges[-1] != 1.0 or \
                any(b <= a for a, b in zip(edges, edges[1:])):
            raise ValueError("bordas devem ser crescentes de 0 a 1")
    else:
        if int(bins) < 1:
            raise ValueError("bins deve ser >= 1")
        edges = [i / int(bins) for i in range(int(bins) + 1)]
    table = []
    for lo, hi in zip(edges, edges[1:]):
        if hi == 1.0:
            mask = (p >= lo) & (p <= hi)
        else:
            mask = (p >= lo) & (p < hi)
        n_bin = int(np.sum(mask))
        table.append({
            "bin_low": lo,
            "bin_high": hi,
            "n": n_bin,
            "mean_predicted": float(np.mean(p[mask])) if n_bin else None,
            "observed_rate": float(np.mean(y[mask])) if n_bin else None,
        })
    return table


# --------------------------------------------------------------------------
# Correção para testes múltiplos
# --------------------------------------------------------------------------

def _validate_pvalues(pvalues):
    vals = [float(p) for p in pvalues]
    if any(not 0.0 <= p <= 1.0 for p in vals):
        raise ValueError("p-valores fora de [0, 1]")
    return vals


def holm_adjust(pvalues) -> list:
    """Ajuste de Holm (step-down), na ordem original da entrada.

    Controla o FWER da família sem assumir independência. A família é
    TODOS os p-valores calculados (ver PValueLedger), não só os
    reportados.
    """
    vals = _validate_pvalues(pvalues)
    m = len(vals)
    if m == 0:
        return []
    order = sorted(range(m), key=lambda i: vals[i])
    adjusted = [0.0] * m
    running_max = 0.0
    for rank, idx in enumerate(order):
        adj = min(1.0, (m - rank) * vals[idx])
        running_max = max(running_max, adj)  # monotonicidade do step-down
        adjusted[idx] = running_max
    return adjusted


def bonferroni_adjust(pvalues) -> list:
    """Ajuste de Bonferroni: min(1, m*p), na ordem original."""
    vals = _validate_pvalues(pvalues)
    m = len(vals)
    return [min(1.0, m * p) for p in vals]


# Alias curto.
bonferroni = bonferroni_adjust


# --------------------------------------------------------------------------
# Teste binomial exato contra o breakeven (nulo NÃO é 0,5)
# --------------------------------------------------------------------------

def binomial_pvalue_vs_breakeven(wins: int, n: int, payout: float) -> float:
    """P(X >= wins) sob H0: p = p* = 1/(1+payout), teste binomial exato.

    ``n`` = trades decisivos (empates excluídos). Soma em log-espaço
    (lgamma + log-sum-exp) para estabilidade com n grande.
    """
    if n < 0 or not 0 <= wins <= n:
        raise ValueError("exige 0 <= wins <= n")
    p0 = breakeven_p(payout)
    if wins == 0:
        return 1.0
    log_terms = []
    for k in range(wins, n + 1):
        log_comb = (math.lgamma(n + 1) - math.lgamma(k + 1)
                    - math.lgamma(n - k + 1))
        log_terms.append(log_comb + k * math.log(p0)
                         + (n - k) * math.log1p(-p0))
    top = max(log_terms)
    total = math.exp(top) * sum(math.exp(t - top) for t in log_terms)
    return min(1.0, total)


# --------------------------------------------------------------------------
# R1 — deslocamento circular e permutação por blocos-dia
# --------------------------------------------------------------------------
# Codificação comum:
#   signal_direction_array: +1 = CALL, -1 = PUT, 0 = AGUARDAR (sem trade)
#   outcome_win_array:      +1 = preço subiu na janela (CALL venceria),
#                           -1 = preço caiu (PUT venceria), 0 = empate
# Acerto direcional: signal == outcome, ambos != 0. Empates nunca são
# acerto nem erro — simplesmente não pontuam na estatística (contagem de
# acertos), o que é válido porque a mesma estatística é aplicada a cada
# deslocamento/permutação sob o nulo.

def _validate_signal_outcome(signal_direction_array, outcome_win_array):
    s = np.asarray(signal_direction_array)
    o = np.asarray(outcome_win_array)
    if s.shape != o.shape or s.ndim != 1:
        raise ValueError("sinais e outcomes devem ser vetores 1-D de mesmo tamanho")
    if s.size < 2:
        raise ValueError("série curta demais para deslocamento circular (n < 2)")
    if not set(np.unique(s).tolist()) <= {-1, 0, 1}:
        raise ValueError("sinais devem ser -1/0/+1")
    if not set(np.unique(o).tolist()) <= {-1, 0, 1}:
        raise ValueError("outcomes devem ser -1/0/+1 (+1 alta, -1 baixa, 0 empate)")
    return s.astype(int), o.astype(int)


def _hits(signal: np.ndarray, outcome: np.ndarray) -> int:
    return int(np.sum((signal != 0) & (signal == outcome)))


def _circular_hits_all_shifts(signal: np.ndarray, outcome: np.ndarray) -> np.ndarray:
    """Acertos para todo deslocamento circular dos sinais, via FFT.

    hits[shift] = #{i: signal[(i+shift) % n] == outcome[i] != 0}.
    Correlação circular por categoria (+1/-1):
    IFFT(conj(FFT(outcome_ind)) * FFT(signal_ind))[shift]
        = sum_i outcome_ind[i] * signal_ind[(i+shift) % n].
    """
    n = signal.size
    total = np.zeros(n, dtype=float)
    for cat in (1, -1):
        a = (outcome == cat).astype(float)
        b = (signal == cat).astype(float)
        total += np.fft.ifft(np.conj(np.fft.fft(a)) * np.fft.fft(b)).real
    return np.rint(total).astype(int)


def r1_circular_test(signal_direction_array, outcome_win_array,
                     n_sims: int = 999, seed: int = 42,
                     min_shift: int = 0) -> dict:
    """Teste R1 por deslocamento circular (detalhes completos).

    Sob H0 (sinais sem relação com os outcomes futuros), deslocar
    circularmente a série de sinais por um offset uniforme preserva a
    autocorrelação e a frequência de CALL/PUT/AGUARDAR de cada série,
    quebrando só o alinhamento sinal->outcome.
    p = (1 + #{sim >= obs}) / (1 + n_sims).

    ``min_shift`` exclui deslocamentos ``<= min_shift`` e os simétricos
    ``>= n - min_shift``: deslocamentos pequenos demais mantêm as
    janelas de expiração sobrepostas às originais, e o "nulo" continuaria
    correlacionado com o observado. Quem chama declara
    ``min_shift = ceil(expiração / grade de decisão)`` na unidade da
    série (trades ou candles). Limitação residual: se a série é a de
    trades com espaçamento irregular (estratégia que aguarda), o shift é
    em unidades de trade, não de tempo — a exclusão é aproximada e
    correlação serial além da janela não é removida pelo teste.
    """
    s, o = _validate_signal_outcome(signal_direction_array, outcome_win_array)
    if n_sims < 1:
        raise ValueError("n_sims deve ser >= 1")
    if int(min_shift) != min_shift or min_shift < 0:
        raise ValueError(f"min_shift deve ser inteiro >= 0: {min_shift!r}")
    n = s.size
    # Deslocamentos permitidos: min_shift+1 .. n-min_shift-1.
    if n - 2 * int(min_shift) - 1 < 1:
        raise ValueError(
            f"min_shift={min_shift} não deixa deslocamento válido p/ n={n}")
    obs = _hits(s, o)
    all_hits = _circular_hits_all_shifts(s, o)
    rng = np.random.default_rng(seed)
    shifts = rng.integers(int(min_shift) + 1, n - int(min_shift),
                          size=n_sims)
    sim_hits = all_hits[shifts]
    ge = int(np.sum(sim_hits >= obs))
    return {
        "method": "r1_circular_shift",
        "observed_hits": obs,
        "n": int(n),
        "n_decisive_signals": int(np.sum(s != 0)),
        "n_sims": int(n_sims),
        "seed": seed,
        "min_shift": int(min_shift),
        "n_allowed_shifts": int(n - 2 * int(min_shift) - 1),
        "p_value": (1.0 + ge) / (1.0 + n_sims),
    }


def r1_circular_pvalue(signal_direction_array, outcome_win_array,
                       n_sims: int = 999, seed: int = 42,
                       min_shift: int = 0) -> float:
    """P-valor R1 circular (ver :func:`r1_circular_test`)."""
    return r1_circular_test(signal_direction_array, outcome_win_array,
                            n_sims=n_sims, seed=seed,
                            min_shift=min_shift)["p_value"]


def r1_block_permutation_test(signal_direction_array, outcome_win_array,
                              day_ids, n_sims: int = 999, seed: int = 42) -> dict:
    """R1 por permutação de blocos-dia (análise de sensibilidade).

    Os blocos de sinais de cada dia são reordenados como unidades
    (preserva a estrutura intradiária dos sinais) e realinhados contra
    os outcomes originais. Complementa o deslocamento circular quando
    há estrutura de regime por dia. Mesma estatística e mesma fórmula
    de p-valor.
    """
    s, o = _validate_signal_outcome(signal_direction_array, outcome_win_array)
    days = list(day_ids)
    if len(days) != s.size:
        raise ValueError("day_ids deve ter o mesmo tamanho das séries")
    blocks = []
    start = 0
    for i in range(1, s.size + 1):
        if i == s.size or days[i] != days[start]:
            blocks.append(s[start:i])
            start = i
    if len(blocks) < 2:
        raise ValueError("permutação por blocos exige >= 2 dias/blocos")
    obs = _hits(s, o)
    rng = np.random.default_rng(seed)
    ge = 0
    for _ in range(n_sims):
        perm = rng.permutation(len(blocks))
        shuffled = np.concatenate([blocks[j] for j in perm])
        if _hits(shuffled, o) >= obs:
            ge += 1
    return {
        "method": "r1_block_permutation_day",
        "observed_hits": obs,
        "n": int(s.size),
        "n_blocks": len(blocks),
        "n_sims": int(n_sims),
        "seed": seed,
        "p_value": (1.0 + ge) / (1.0 + n_sims),
    }


def r1_block_permutation(signal_direction_array, outcome_win_array, day_ids,
                         n_sims: int = 999, seed: int = 42) -> float:
    """P-valor R1 por blocos-dia (ver :func:`r1_block_permutation_test`)."""
    return r1_block_permutation_test(signal_direction_array, outcome_win_array,
                                     day_ids, n_sims=n_sims, seed=seed)["p_value"]


# --------------------------------------------------------------------------
# Ledger append-only de p-valores (hash-chain)
# --------------------------------------------------------------------------

_GENESIS_HASH = "0" * 64


def _canonical(obj) -> str:
    return json.dumps(obj, sort_keys=True, ensure_ascii=False,
                      separators=(",", ":"), default=str)


class PValueLedger:
    """Registro append-only (JSONL) de TODO p-valor calculado na Fase 4.

    Cada registro: ``seq, timestamp, hypothesis, method, p_value,
    context, prev_hash, hash`` onde
    ``hash = sha256(prev_hash + json_canônico(registro_sem_hash))``.
    Adulterar, remover ou reordenar linha INTERNA quebra a cadeia e
    :meth:`verify` retorna False. Limite honesto: truncar o SUFIXO
    (apagar as últimas linhas) NÃO é detectável pela cadeia sozinha —
    o prefixo restante continua válido; detectar truncamento exige
    âncora externa (ex.: hash/seq do último registro guardado fora do
    arquivo). ``append`` verifica a cadeia antes de escrever e recusa
    gravar sobre um ledger internamente adulterado.

    O objetivo é científico, não burocrático: a família para a correção
    de Holm é tudo que está aqui — inclusive testes exploratórios que
    "não deram nada". Timestamp injetável para testes/reprodutibilidade.
    """

    def __init__(self, path):
        self.path = Path(path)

    # -- leitura -----------------------------------------------------------
    def read_all(self) -> list:
        if not self.path.exists():
            return []
        records = []
        with open(self.path, "r", encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if line:
                    records.append(json.loads(line))
        return records

    @staticmethod
    def _record_hash(record: dict) -> str:
        payload = {k: v for k, v in record.items() if k != "hash"}
        return hashlib.sha256(
            (record["prev_hash"] + _canonical(payload)).encode("utf-8")
        ).hexdigest()

    def verify(self) -> bool:
        """True se a cadeia inteira confere (arquivo ausente/vazio = True)."""
        try:
            records = self.read_all()
        except (json.JSONDecodeError, UnicodeDecodeError):
            return False
        prev = _GENESIS_HASH
        for expected_seq, rec in enumerate(records):
            if rec.get("seq") != expected_seq or rec.get("prev_hash") != prev:
                return False
            if rec.get("hash") != self._record_hash(rec):
                return False
            prev = rec["hash"]
        return True

    # -- escrita -----------------------------------------------------------
    def append(self, hypothesis: str, method: str, p_value: float,
               context: dict = None, timestamp=None) -> dict:
        """Acrescenta um p-valor ao ledger e retorna o registro gravado."""
        p = float(p_value)
        if not 0.0 <= p <= 1.0:
            raise ValueError("p_value fora de [0, 1]")
        if not self.verify():
            raise ValueError(
                "ledger adulterado ou corrompido: append recusado "
                f"({self.path})")
        records = self.read_all()
        if timestamp is None:
            ts = datetime.now(timezone.utc).isoformat()
        elif isinstance(timestamp, datetime):
            ts = timestamp.isoformat()
        else:
            ts = str(timestamp)
        record = {
            "seq": len(records),
            "timestamp": ts,
            "hypothesis": str(hypothesis),
            "method": str(method),
            "p_value": p,
            "context": dict(context or {}),
            "prev_hash": records[-1]["hash"] if records else _GENESIS_HASH,
        }
        record["hash"] = self._record_hash(record)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.path, "a", encoding="utf-8") as fh:
            fh.write(_canonical(record) + "\n")
            fh.flush()
            os.fsync(fh.fileno())
        return record

    def pvalues(self) -> list:
        """Todos os p-valores registrados, em ordem (a família de Holm)."""
        return [rec["p_value"] for rec in self.read_all()]
