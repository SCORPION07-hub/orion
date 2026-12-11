"""Rotulagem causal e simulação do Motor Binário (Fase 4).

Contrato temporal (sem look-ahead, por construção):
- A decisão é tomada no FECHAMENTO do candle ``t`` usando só dados <= t.
- A entrada de referência é o OPEN do candle ``t+1``
  (``reference_entry``), com ``entry_ts`` = timestamp (abertura) de t+1.
  (No motor, ``reference_entry`` da decisão é o CLOSE de t — referência
  conhecida ao decidir; a entrada executável é este open de t+1. Os
  dois usos estão declarados nos dois módulos, sem fingir que são o
  mesmo preço.)
- A entrada exige o candle EXATAMENTE em ``ts_t + 60``: buraco
  pré-entrada descarta a decisão com motivo registrado, nunca rotula
  com o próximo candle disponível (atraso silencioso misturaria
  horizontes). Candle de entrada/expiração com preço não finito
  (NaN/inf) também descarta com motivo.
- A expiração é o CLOSE do candle que TERMINA em
  ``entry_ts + expiry_minutes*60`` (``reference_expiry``). Com candles M1
  cujo ``ts`` é o instante de abertura, esse candle tem
  ``ts = entry_ts + (expiry_minutes-1)*60``.
- Um único horizonte por chamada de :func:`label_outcomes` — horizontes
  nunca são misturados na mesma rotulagem, e o horizonte fica registrado
  em cada outcome.

Quatro preços: ``reference_entry``/``reference_expiry`` são do mercado de
referência; ``broker_entry``/``broker_expiry`` são os preços efetivos da
corretora e permanecem ``None`` (desconhecidos) nesta fase — nunca são
preenchidos com o preço de referência disfarçado.

Candles aceitos: dicts ``{ts|timestamp|time, open, high, low, close}``,
objetos com esses atributos, ou tuplas ``(ts, open, high, low, close)``.
``ts`` pode ser epoch em segundos ou ``datetime``.

Somente stdlib + numpy (numpy nem é necessário aqui). Sem dependência de
``binary.types``: dataclasses leves próprias.
"""

from __future__ import annotations

import math
import random
from dataclasses import asdict, dataclass
from datetime import datetime, timezone

from binary.stats import effective_n_from_entry_times

CALL = "CALL"
PUT = "PUT"
WAIT = "AGUARDAR"


def normalize_direction(direction):
    """Normaliza direção para 'CALL'/'PUT'/'AGUARDAR' (None/0 = aguardar)."""
    if direction is None or direction == 0:
        return WAIT
    if isinstance(direction, str):
        d = direction.strip().upper()
        if d in (CALL, "C", "UP", "ALTA", "+1", "1"):
            return CALL
        if d in (PUT, "P", "DOWN", "BAIXA", "-1"):
            return PUT
        if d in (WAIT, "WAIT", "HOLD", "0"):
            return WAIT
        raise ValueError(f"direção desconhecida: {direction!r}")
    if direction == 1:
        return CALL
    if direction == -1:
        return PUT
    raise ValueError(f"direção desconhecida: {direction!r}")


def direction_sign(direction) -> int:
    """CALL -> +1, PUT -> -1, AGUARDAR -> 0."""
    return {CALL: 1, PUT: -1, WAIT: 0}[normalize_direction(direction)]


def _ts_to_epoch(ts) -> float:
    if isinstance(ts, datetime):
        if ts.tzinfo is None:
            ts = ts.replace(tzinfo=timezone.utc)
        return ts.timestamp()
    return float(ts)


@dataclass(frozen=True)
class Candle:
    ts: float          # abertura do candle, epoch em segundos
    open: float
    high: float
    low: float
    close: float


def normalize_candles(candles) -> list:
    """Converte candles (dict/objeto/tupla) para ``list[Candle]`` validada.

    Exige timestamps estritamente crescentes — série fora de ordem ou
    duplicada é erro de dados, não algo a "consertar" silenciosamente.
    """
    out = []
    for c in candles:
        if isinstance(c, Candle):
            out.append(c)
        elif isinstance(c, dict):
            ts = c.get("ts", c.get("timestamp", c.get("time")))
            if ts is None:
                raise ValueError(f"candle sem ts/timestamp/time: {c!r}")
            out.append(Candle(_ts_to_epoch(ts), float(c["open"]),
                              float(c["high"]), float(c["low"]),
                              float(c["close"])))
        elif isinstance(c, (list, tuple)):
            ts, o, h, l, cl = c
            out.append(Candle(_ts_to_epoch(ts), float(o), float(h),
                              float(l), float(cl)))
        else:
            ts = getattr(c, "ts", getattr(c, "timestamp", None))
            if ts is None:
                raise ValueError(f"candle sem ts/timestamp: {c!r}")
            out.append(Candle(_ts_to_epoch(ts), float(c.open), float(c.high),
                              float(c.low), float(c.close)))
    for a, b in zip(out, out[1:]):
        if b.ts <= a.ts:
            raise ValueError("candles fora de ordem ou com ts duplicado")
    return out


@dataclass
class LabeledOutcome:
    """Resultado rotulado de uma decisão binária (quatro preços)."""
    index_t: int                 # índice do candle da decisão
    direction: str               # CALL / PUT
    decision_ts: float           # abertura do candle t (decisão no fechamento)
    entry_ts: float              # abertura do candle t+1
    expiry_ts: float             # instante de expiração (fim do candle)
    expiry_minutes: float        # horizonte desta rotulagem (único por chamada)
    reference_entry: float       # open de t+1 (mercado de referência)
    reference_expiry: float      # close do candle que termina na expiração
    result: str                  # win / loss / tie
    broker_entry: float = None   # preço efetivo da corretora: desconhecido
    broker_expiry: float = None  # idem — nunca copiar a referência

    @property
    def market_direction(self) -> int:
        """+1 alta, -1 baixa, 0 empate na janela (independe da direção)."""
        if self.reference_expiry > self.reference_entry:
            return 1
        if self.reference_expiry < self.reference_entry:
            return -1
        return 0

    def to_dict(self) -> dict:
        return asdict(self)


def _parse_decision(decision):
    """Decisão: (index_t, direction) ou dict {index_t|index, direction}."""
    if isinstance(decision, dict):
        idx = decision.get("index_t", decision.get("index"))
        if idx is None or "direction" not in decision:
            raise ValueError(f"decisão dict inválida: {decision!r}")
        return int(idx), normalize_direction(decision["direction"])
    idx, direction = decision
    return int(idx), normalize_direction(direction)


def label_outcomes_detailed(candles, decisions, expiry_minutes: float = 15):
    """Rotula outcomes; retorna ``(outcomes, skipped)``.

    ``decisions``: lista de ``(index_t, direction)``. Decisões AGUARDAR
    são ignoradas (não são trade). Decisões cujo candle de entrada ou de
    expiração não existe (fim da série ou buraco nos dados) vão para
    ``skipped`` com o motivo — nunca são rotuladas com um candle
    substituto de outro instante, o que misturaria horizontes.
    Índice fora do intervalo é erro do chamador (ValueError).
    """
    if expiry_minutes <= 0:
        raise ValueError("expiry_minutes deve ser > 0")
    cs = normalize_candles(candles)
    by_ts = {c.ts: c for c in cs}
    outcomes, skipped = [], []
    for decision in decisions:
        idx, direction = _parse_decision(decision)
        if not 0 <= idx < len(cs):
            raise ValueError(f"index_t fora do intervalo: {idx} (n={len(cs)})")
        if direction == WAIT:
            continue
        if idx + 1 >= len(cs):
            skipped.append({"index_t": idx, "direction": direction,
                            "reason": "sem_candle_de_entrada"})
            continue
        entry_candle = cs[idx + 1]
        entry_ts = entry_candle.ts
        # Entrada exatamente em ts_t+60: buraco pré-entrada é descarte
        # registrado, nunca entrada atrasada silenciosa.
        if entry_ts != cs[idx].ts + 60.0:
            skipped.append({"index_t": idx, "direction": direction,
                            "reason": "buraco_pre_entrada",
                            "expected_entry_ts": cs[idx].ts + 60.0,
                            "found_entry_ts": entry_ts})
            continue
        expiry_ts = entry_ts + expiry_minutes * 60.0
        # Candle M1 que termina em expiry_ts abre 60 s antes.
        expiry_candle = by_ts.get(expiry_ts - 60.0)
        if expiry_candle is None:
            skipped.append({"index_t": idx, "direction": direction,
                            "reason": "sem_candle_de_expiracao"})
            continue
        ref_entry = entry_candle.open
        ref_expiry = expiry_candle.close
        if not math.isfinite(float(ref_entry)):
            skipped.append({"index_t": idx, "direction": direction,
                            "reason": "candle_de_entrada_nao_finito",
                            "reference_entry": ref_entry})
            continue
        if not math.isfinite(float(ref_expiry)):
            skipped.append({"index_t": idx, "direction": direction,
                            "reason": "candle_de_expiracao_nao_finito",
                            "reference_expiry": ref_expiry})
            continue
        if ref_expiry == ref_entry:
            result = "tie"
        elif (ref_expiry > ref_entry) == (direction == CALL):
            result = "win"
        else:
            result = "loss"
        outcomes.append(LabeledOutcome(
            index_t=idx, direction=direction, decision_ts=cs[idx].ts,
            entry_ts=entry_ts, expiry_ts=expiry_ts,
            expiry_minutes=expiry_minutes, reference_entry=ref_entry,
            reference_expiry=ref_expiry, result=result))
    return outcomes, skipped


def label_outcomes(candles, decisions, expiry_minutes: float = 15) -> list:
    """Outcomes rotulados (decisões sem candle de entrada/expiração fora).

    Use :func:`label_outcomes_detailed` quando precisar auditar os
    descartes. Um único ``expiry_minutes`` por chamada.
    """
    outcomes, _ = label_outcomes_detailed(candles, decisions, expiry_minutes)
    return outcomes


# --------------------------------------------------------------------------
# Simulação de PnL
# --------------------------------------------------------------------------

def _outcome_field(outcome, name, default=None):
    if isinstance(outcome, dict):
        return outcome.get(name, default)
    return getattr(outcome, name, default)


def _per_trade_values(value, n, name):
    """Escalar -> lista constante; sequência alinhada -> lista; senão erro."""
    if isinstance(value, (list, tuple)):
        if len(value) != n:
            raise ValueError(f"{name} por operação deve ter {n} valores")
        return [float(v) for v in value]
    return [float(value)] * n


def simulate(decisions_outcomes, payout, stake=1.0, tie_refund: bool = True,
             initial_capital: float = 0.0) -> dict:
    """Simula PnL de outcomes rotulados com payout POR OPERAÇÃO.

    ``payout`` e ``stake`` aceitam escalar ou sequência alinhada aos
    outcomes (payout varia por ativo/horário/corretora — assumir payout
    constante quando ele varia distorce o EV). Vitória: ``+stake*payout``;
    derrota: ``-stake``; empate: 0 se ``tie_refund`` senão ``-stake``
    (a regra de empate é da corretora e deve ser confirmada, não presumida).

    Retorna dict serializável com curva de capital, drawdown máximo
    (absoluto, na unidade do stake), win rate entre decisivos e sobre o
    total, EV/trade (PnL médio), n e n_eff (piso guloso por janelas não
    sobrepostas quando há entry_ts; sem timestamps, n_eff=n é um teto,
    assinalado em ``n_eff_is_upper_bound``).
    """
    outcomes = list(decisions_outcomes)
    n = len(outcomes)
    payouts = _per_trade_values(payout, n, "payout")
    stakes = _per_trade_values(stake, n, "stake")
    if any(p <= 0 for p in payouts):
        raise ValueError("payout deve ser > 0 em toda operação")
    if any(s <= 0 for s in stakes):
        raise ValueError("stake deve ser > 0 em toda operação")

    pnls = []
    wins = losses = ties = 0
    for outcome, po, st in zip(outcomes, payouts, stakes):
        result = _outcome_field(outcome, "result")
        if result == "win":
            wins += 1
            pnls.append(st * po)
        elif result == "loss":
            losses += 1
            pnls.append(-st)
        elif result == "tie":
            ties += 1
            pnls.append(0.0 if tie_refund else -st)
        else:
            raise ValueError(f"result desconhecido: {result!r}")

    curve = [float(initial_capital)]
    for pnl in pnls:
        curve.append(curve[-1] + pnl)
    peak = curve[0]
    max_dd = 0.0
    for value in curve:
        peak = max(peak, value)
        max_dd = max(max_dd, peak - value)

    entry_ts = [_outcome_field(o, "entry_ts") for o in outcomes]
    expiry = _outcome_field(outcomes[0], "expiry_minutes") if outcomes else None
    if n and expiry is not None and all(t is not None for t in entry_ts):
        n_eff = effective_n_from_entry_times(entry_ts, expiry)
        n_eff_upper = False
    else:
        n_eff = float(n)
        n_eff_upper = True

    decisive = wins + losses
    return {
        "n": n,
        "wins": wins,
        "losses": losses,
        "ties": ties,
        "win_rate": (wins / decisive) if decisive else None,
        "win_rate_all": (wins / n) if n else None,
        "total_pnl": float(sum(pnls)),
        "ev_per_trade": (float(sum(pnls)) / n) if n else None,
        "pnls": pnls,
        "equity_curve": curve,
        "max_drawdown": float(max_dd),
        "n_eff": float(n_eff),
        "n_eff_is_upper_bound": n_eff_upper,
        "tie_refund": bool(tie_refund),
    }


# --------------------------------------------------------------------------
# Baselines (geradores de decisões comparáveis no mesmo rotulador)
# --------------------------------------------------------------------------

def always_call(indices) -> list:
    """Baseline: CALL em todo índice. Se isto 'funciona', é drift, não sinal."""
    return [(int(i), CALL) for i in indices]


def always_put(indices) -> list:
    """Baseline: PUT em todo índice."""
    return [(int(i), PUT) for i in indices]


def random_baseline(indices, seed: int = 42, p_call: float = 0.5,
                    p_wait: float = 0.0) -> list:
    """Baseline aleatório com seed fixa (reprodutível, não decisório).

    Serve como sanidade do rotulador/simulador. NÃO é o nulo estatístico
    do projeto — esse é o R1 por deslocamento circular (binary.stats).
    """
    if not 0.0 <= p_call <= 1.0 or not 0.0 <= p_wait <= 1.0 or \
            p_call + p_wait > 1.0:
        raise ValueError("p_call/p_wait inválidos")
    rng = random.Random(seed)
    decisions = []
    for i in indices:
        u = rng.random()
        if u < p_wait:
            continue
        decisions.append((int(i), CALL if u < p_wait + p_call * (1 - p_wait)
                          else PUT))
    return decisions


# Alias com o nome pedido na especificação da frente.
random_decisions = random_baseline


def momentum_baseline(candles, lookback: int = 5, indices=None) -> list:
    """Baseline momentum simples: sinal de close[t] - close[t-lookback].

    Causal por construção (só usa candles <= t). Empate exato de preço
    gera AGUARDAR (decisão omitida). ``indices`` restringe os instantes
    de decisão (ex.: índices de teste de um fold).
    """
    if lookback < 1:
        raise ValueError("lookback deve ser >= 1")
    cs = normalize_candles(candles)
    if indices is None:
        indices = range(lookback, len(cs))
    decisions = []
    for i in indices:
        i = int(i)
        if i < lookback:
            continue  # histórico insuficiente: não decide
        if not 0 <= i < len(cs):
            raise ValueError(f"índice fora do intervalo: {i}")
        diff = cs[i].close - cs[i - lookback].close
        if diff > 0:
            decisions.append((i, CALL))
        elif diff < 0:
            decisions.append((i, PUT))
    return decisions


momentum_decisions = momentum_baseline
