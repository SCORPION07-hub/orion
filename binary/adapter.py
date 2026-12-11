"""Adaptador entre o rotulador do backtest e o estimador de probabilidade.

Os dois módulos têm um ``LabeledOutcome`` próprio, com contratos
diferentes de propósito:

- ``binary.backtest.LabeledOutcome``: direção "CALL"/"PUT", resultado
  "win"/"loss"/"tie", quatro preços e timestamps (evidência do trade).
- ``binary.probability.LabeledOutcome``: direção +1/-1, faixa de força,
  win/tie booleanos e estratégia (amostra de treino do estimador).

Este adaptador é a ponte explícita entre eles. Sem ele, passar outcomes
do backtest ao ``ProbabilityEstimator.fit`` era ignorado em silêncio
(tipo desconhecido) — treino vazio disfarçado de treino feito.

Força/estratégia: o outcome do backtest não carrega a força do sinal
que gerou a decisão. Quem chama pode informá-la (``strength`` escalar,
sequência alinhada ou mapa ``index_t -> força``) e a estratégia
(``strategy`` ou atributo ``strategy`` do outcome). Sem força conhecida,
a faixa é ``"*"`` (qualquer força): o estimador conta a amostra só nas
chaves coringa, sem inventar uma faixa.
"""
from __future__ import annotations

from .backtest import LabeledOutcome as BacktestOutcome
from .backtest import direction_sign
from .probability import LabeledOutcome as ProbabilityOutcome
from .probability import strength_bucket

_RESULTADOS = ("win", "loss", "tie")


def adapt_backtest_outcome(outcome, strategy: str | None = None,
                           strength: float | None = None) -> ProbabilityOutcome:
    """Converte UM outcome de ``binary.backtest`` p/ o estimador.

    Levanta TypeError/ValueError em entrada desconhecida ou inválida —
    nunca devolve None para ser ignorado em silêncio.
    """
    if not isinstance(outcome, BacktestOutcome):
        raise TypeError(
            "adapt_backtest_outcome espera binary.backtest.LabeledOutcome, "
            f"recebeu {type(outcome).__name__}")
    if outcome.result not in _RESULTADOS:
        raise ValueError(f"result desconhecido: {outcome.result!r}")
    sinal = direction_sign(outcome.direction)
    if sinal == 0:
        raise ValueError("outcome AGUARDAR não é amostra de treino")
    if strength is None:
        strength = getattr(outcome, "strength", None)
    if strength is not None:
        if not 0.0 <= float(strength) <= 1.0:
            raise ValueError(f"strength fora de [0, 1]: {strength!r}")
        bucket = strength_bucket(float(strength))
    else:
        bucket = str(getattr(outcome, "strength_bucket", None) or "*")
    nome = strategy or getattr(outcome, "strategy", None) or "agregado"
    ts = getattr(outcome, "decision_ts", None)
    return ProbabilityOutcome(
        direction=sinal, strength_bucket=bucket,
        win=outcome.result == "win", tie=outcome.result == "tie",
        strategy=str(nome), ts=int(ts) if ts is not None else None)


def adapt_backtest_outcomes(outcomes, strategy: str | None = None,
                            strengths=None) -> list:
    """Converte uma lista de outcomes do backtest.

    ``strengths``: None, escalar, sequência alinhada aos outcomes ou
    dict ``{index_t: força}``. Tamanho desalinhado é erro explícito.
    """
    outcomes = list(outcomes)
    if strengths is None or isinstance(strengths, (int, float)):
        forcas = [strengths] * len(outcomes)
    elif isinstance(strengths, dict):
        forcas = [strengths.get(o.index_t) for o in outcomes]
    else:
        forcas = list(strengths)
        if len(forcas) != len(outcomes):
            raise ValueError(
                f"strengths desalinhado: {len(forcas)} forças p/ "
                f"{len(outcomes)} outcomes")
    return [adapt_backtest_outcome(o, strategy=strategy, strength=s)
            for o, s in zip(outcomes, forcas)]
