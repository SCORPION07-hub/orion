"""Módulo F — estimador empírico de probabilidade, calibrável.

Distinção essencial: a TAXA HISTÓRICA BRUTA (vitórias/operacões no
treino) não é a probabilidade estimada. A estimativa aqui aplica
shrinkage Beta(1,1) (prior uniforme que puxa amostras pequenas para
0,5), separa empates, e carrega um intervalo de Wilson calculado sobre
o tamanho EFETIVO de amostra ``n_eff`` — expirações sobrepostas geram
resultados correlacionados, então ``n`` bruto superestima a evidência;
o chamador declara o ``overlap_divisor`` e ``n_eff = n / divisor``.

O estimador só conhece os outcomes rotulados que recebe em ``fit`` —
que devem vir SOMENTE do período de treino declarado. Ele não busca
dados, não olha o futuro e não se re-treina sozinho. Sem treino
suficiente (``n_eff`` abaixo do mínimo): p ≈ 0,5 nominal, IC largo,
``calibrated=False`` — e o motor trata isso como AGUARDAR.

Pooling entre direções NÃO calibra: treino só de PUT não autoriza CALL
(e vice-versa). Pressupor simetria CALL/PUT sem evidência da direção
pedida liberaria o gate com amostra de outra hipótese. A contagem
agrupada (direção 0) só é usada para direção neutra, sempre com
``calibrated=False``.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

from .types import ProbabilityEstimate

BUCKETS = ("baixa", "media", "alta")


def strength_bucket(strength: float) -> str:
    """Faixa de força do sinal: baixa < 1/3 <= media < 2/3 <= alta."""
    s = float(strength)
    if s < 1 / 3:
        return "baixa"
    if s < 2 / 3:
        return "media"
    return "alta"


bucket_for_strength = strength_bucket


@dataclass(frozen=True)
class LabeledOutcome:
    """Resultado rotulado de treino (direção apostada e desfecho)."""

    direction: int  # +1 CALL, -1 PUT
    strength_bucket: str
    win: bool
    tie: bool = False
    strategy: str = "agregado"  # ou nome da estratégia
    ts: int | None = None


def wilson_interval(p_hat: float, n_eff: float, z: float = 1.96):
    """Intervalo de Wilson para uma proporção, sobre n efetivo."""
    if n_eff <= 0:
        return 0.0, 1.0
    denom = 1 + z * z / n_eff
    centro = (p_hat + z * z / (2 * n_eff)) / denom
    margem = (z * math.sqrt(p_hat * (1 - p_hat) / n_eff
                            + z * z / (4 * n_eff * n_eff)) / denom)
    return max(0.0, centro - margem), min(1.0, centro + margem)


class ProbabilityEstimator:
    """Frequência empírica com shrinkage, por (estratégia, faixa)."""

    def __init__(self, min_n_eff: float = 30.0, overlap_divisor: float = 1.0,
                 z: float = 1.96):
        if overlap_divisor < 1:
            raise ValueError("overlap_divisor deve ser >= 1")
        self.min_n_eff = float(min_n_eff)
        self.overlap_divisor = float(overlap_divisor)
        self.z = float(z)
        self._counts: dict = {}  # (chave, bucket) -> [wins, losses, ties]
        self.train_period: str | None = None
        self.n_train = 0

    # ---------------------------------------------------------------- treino
    def fit(self, outcomes, train_period: str | None = None):
        """Treina SOMENTE com os outcomes fornecidos (período declarado)."""
        self._counts = {}
        self.train_period = train_period
        self.n_train = 0
        for item in outcomes or ():
            o = self._coerce(item)
            if o.direction == 0:
                raise ValueError(
                    "outcome de treino com direção 0 (AGUARDAR) não é "
                    "amostra: remova-o explicitamente antes do fit")
            self.n_train += 1
            # Chaves por direção e agrupadas (direção 0 = CALL+PUT juntos;
            # usar a agrupada pressupõe simetria e isso fica declarado
            # no método da estimativa).
            direcao = 1 if o.direction > 0 else -1
            for chave in {(o.strategy, o.strength_bucket, direcao),
                          ("agregado", o.strength_bucket, direcao),
                          (o.strategy, "*", direcao),
                          ("agregado", "*", direcao),
                          (o.strategy, o.strength_bucket, 0),
                          ("agregado", o.strength_bucket, 0),
                          (o.strategy, "*", 0), ("agregado", "*", 0)}:
                c = self._counts.setdefault(chave, [0, 0, 0])
                if o.tie:
                    c[2] += 1
                elif o.win:
                    c[0] += 1
                else:
                    c[1] += 1
        return self

    @staticmethod
    def _coerce(item) -> LabeledOutcome:
        """Aceita LabeledOutcome daqui, dict válido ou outcome do backtest.

        Tipo desconhecido ou dict malformado levanta erro claro — ignorar
        em silêncio transformaria treino perdido em "sem evidência" (ou,
        pior, em evidência de outra amostra). Outcomes de
        ``binary.backtest`` são convertidos via ``binary.adapter``.
        """
        if isinstance(item, LabeledOutcome):
            return item
        if isinstance(item, dict):
            try:
                bucket = item.get("strength_bucket") or strength_bucket(
                    float(item.get("strength", 0.5)))
                return LabeledOutcome(
                    direction=int(item["direction"]),
                    strength_bucket=str(bucket),
                    win=bool(item.get("win", False)),
                    tie=bool(item.get("tie", False)),
                    strategy=str(item.get("strategy", "agregado")),
                    ts=item.get("ts"))
            except (KeyError, TypeError, ValueError) as exc:
                raise ValueError(
                    f"outcome dict malformado p/ fit: {item!r} ({exc})") from exc
        # Outcome do rotulador do backtest: conversão explícita.
        from .adapter import adapt_backtest_outcome
        from .backtest import LabeledOutcome as BacktestOutcome
        if isinstance(item, BacktestOutcome):
            return adapt_backtest_outcome(item)
        raise TypeError(
            "fit espera binary.probability.LabeledOutcome, dict válido ou "
            f"binary.backtest.LabeledOutcome; recebeu {type(item).__name__}")

    # ---------------------------------------------------------------- estimativa
    def estimate(self, direction: int, strength: float,
                 strategy: str = "agregado",
                 overlap_divisor: float | None = None) -> ProbabilityEstimate:
        divisor = float(overlap_divisor or self.overlap_divisor)
        if divisor < 1:
            raise ValueError("overlap_divisor deve ser >= 1")
        bucket = strength_bucket(strength)
        # Hierarquia SOMENTE dentro da direção pedida: específico >
        # agregado da faixa > coringa de força. Pooling CALL+PUT
        # (direção 0) nunca calibra nem libera gate — só descreve a
        # direção neutra, sempre não calibrada. Nunca inventa amostra.
        direcao = 1 if direction > 0 else (-1 if direction < 0 else 0)
        if direcao != 0:
            candidatos = [(strategy, bucket, direcao),
                          ("agregado", bucket, direcao),
                          (strategy, "*", direcao),
                          ("agregado", "*", direcao)]
        else:
            candidatos = [(strategy, bucket, 0), ("agregado", bucket, 0),
                          (strategy, "*", 0), ("agregado", "*", 0)]
        escolhido, counts = None, [0, 0, 0]
        for chave in candidatos:
            c = self._counts.get(chave, [0, 0, 0])
            if sum(c) / divisor >= self.min_n_eff:
                escolhido, counts = chave, c
                break
            # Nenhum suficiente: fica o de maior amostra (mais evidência),
            # ainda assim não calibrado.
            if sum(c) > sum(counts):
                escolhido, counts = chave, c
        wins, losses, ties = counts
        n = wins + losses + ties
        n_eff = n / divisor
        # Calibrado exige treino DA DIREÇÃO pedida em quantidade
        # suficiente; direção neutra nunca calibra.
        calibrated = (direcao != 0 and escolhido is not None
                      and escolhido[2] == direcao
                      and n_eff >= self.min_n_eff and n > 0)

        if n == 0:
            return ProbabilityEstimate(
                p_call=0.5, p_put=0.5, p_tie=0.0, ci_low=0.0, ci_high=1.0,
                n_eff=0.0, calibrated=False,
                method="sem treino: p nominal 0,5, IC [0,1]")

        # Beta(1,1) em empate vs não-empate e em vitória vs derrota.
        p_tie = (ties + 1) / (n + 2)
        decisivos = wins + losses
        p_win_decisivo = (wins + 1) / (decisivos + 2)
        p_win = (1 - p_tie) * p_win_decisivo
        p_loss = (1 - p_tie) * (1 - p_win_decisivo)
        if direction > 0:
            p_call, p_put = p_win, p_loss
        elif direction < 0:
            p_call, p_put = p_loss, p_win
        else:
            p_call = p_put = (1 - p_tie) / 2
            p_win = p_call
        ci_low, ci_high = wilson_interval(p_win, n_eff, self.z)
        method = (f"empírico Beta(1,1) chave={escolhido} "
                  f"W/L/T={wins}/{losses}/{ties} n={n} n_eff={n_eff:.1f}"
                  + ("" if calibrated else " (insuficiente)"))
        return ProbabilityEstimate(
            p_call=p_call, p_put=p_put, p_tie=p_tie, ci_low=ci_low,
            ci_high=ci_high, n_eff=n_eff, method=method,
            calibrated=calibrated)
