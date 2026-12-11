"""Validação walk-forward do Motor Binário (Fase 4).

Regras anti-vazamento, impostas por construção (não por disciplina):
- Folds temporais treino -> teste (janela expansível), com PURGE: amostras
  de treino cujo outcome ainda não resolveu quando o teste começa são
  removidas (purge = expiry, em minutos/candles M1).
- EMBARGO após cada fold de teste: os ``embargo_minutes`` candles
  seguintes ao fim do teste não entram no treino de folds posteriores
  (correlação serial pós-teste não vaza para o treino).
- A estratégia recebe, para decidir no índice ``i``, SOMENTE
  ``candles[:i+1]`` (janela truncada) — não existe caminho para ela ler
  o futuro através desta API.
- Calibração de probabilidades é ajustada só no treino de cada fold e
  aplicada ao teste.
- Um único horizonte (``expiry_minutes``) por avaliação.

Veredito honesto: "evidência de vantagem" exige SIMULTANEAMENTE
limite inferior do IC (Wilson com n_eff) acima do breakeven + margem,
p-valor ajustado por Holm na família inteira abaixo de alfa, e n_eff
acima de um piso declarado — e, quando fornecidos, Brier < 0,25 e
maioria dos folds com win_rate acima do breakeven (critérios 4/5 do
pré-registro). Qualquer outra combinação é "sem evidência suficiente
— AGUARDAR". Margem, alfa e piso são parâmetros explícitos de quem
chama — nada escondido em default otimista.

Binomial vs breakeven usa n_eff (wins_eff = round(win_rate * n_eff)),
não o n bruto sobreposto: trades com janelas sobrepostas não são
tentativas independentes e o n bruto inflaria a significância. É uma
aproximação declarada (wins_eff arredondado), coerente com o IC.

Somente stdlib + numpy. Sem dependência de ``binary.types``.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from binary.backtest import (WAIT, direction_sign, label_outcomes_detailed,
                             normalize_candles, normalize_direction, simulate)
from binary.stats import (breakeven_p, brier_score, calibration_table,
                          effective_n_from_entry_times, holm_adjust,
                          binomial_pvalue_vs_breakeven, r1_circular_test,
                          wilson_interval_from_p)


# --------------------------------------------------------------------------
# Splits walk-forward com purge + embargo
# --------------------------------------------------------------------------

@dataclass
class WalkForwardSplit:
    fold: int
    train_indices: list
    test_indices: list
    purge_minutes: float
    embargo_minutes: float

    def to_dict(self) -> dict:
        return {
            "fold": self.fold,
            "train_indices": list(self.train_indices),
            "test_indices": list(self.test_indices),
            "purge_minutes": self.purge_minutes,
            "embargo_minutes": self.embargo_minutes,
        }


def walk_forward_splits(n: int, n_folds: int, expiry_minutes: float,
                        embargo_minutes: float = None) -> list:
    """Folds walk-forward expansíveis sobre índices de candle M1 ``0..n-1``.

    A série é dividida em ``n_folds + 1`` segmentos contíguos; o fold k
    testa no segmento k+1 e treina em tudo que vem antes, menos:
    - purge: índices ``i`` com ``i >= test_start - expiry_minutes``
      (o outcome de uma decisão em ``i`` resolve no candle
      ``i + expiry_minutes``; se isso alcança o teste, a amostra de
      treino "conhece" preços do período de teste);
    - embargo: zonas ``[test_end_k, test_end_k + embargo_minutes)`` de
      folds anteriores, excluídas do treino dos folds seguintes.
      Default do embargo: o próprio ``expiry_minutes``.

    Retorna lista de :class:`WalkForwardSplit` com índices explícitos.
    Levanta ValueError se algum fold ficar sem treino ou sem teste —
    fold vazio silencioso esconderia falta de dados.
    """
    if n_folds < 1:
        raise ValueError("n_folds deve ser >= 1")
    if expiry_minutes <= 0:
        raise ValueError("expiry_minutes deve ser > 0")
    if embargo_minutes is None:
        embargo_minutes = expiry_minutes
    if embargo_minutes < 0:
        raise ValueError("embargo_minutes deve ser >= 0")
    purge = int(math.ceil(expiry_minutes))
    embargo = int(math.ceil(embargo_minutes))

    segment = n // (n_folds + 1)
    if segment < 1:
        raise ValueError(f"n={n} pequeno demais para {n_folds} folds")
    bounds = [segment * k for k in range(n_folds + 1)] + [n]

    splits = []
    embargo_zones = []  # (start, end) excluídos de treinos futuros
    for fold in range(n_folds):
        test_start, test_end = bounds[fold + 1], bounds[fold + 2]
        test_indices = list(range(test_start, test_end))
        train_limit = test_start - purge  # i < train_limit => outcome < teste
        train_indices = [
            i for i in range(0, max(0, train_limit))
            if not any(z0 <= i < z1 for z0, z1 in embargo_zones)
        ]
        if not test_indices:
            raise ValueError(f"fold {fold} sem índices de teste")
        if not train_indices:
            raise ValueError(
                f"fold {fold} sem treino após purge de {purge} "
                f"(n={n}, n_folds={n_folds}, expiry={expiry_minutes})")
        splits.append(WalkForwardSplit(
            fold=fold, train_indices=train_indices,
            test_indices=test_indices, purge_minutes=float(purge),
            embargo_minutes=float(embargo)))
        embargo_zones.append((test_end, test_end + embargo))
    return splits


# --------------------------------------------------------------------------
# Avaliação walk-forward de uma estratégia
# --------------------------------------------------------------------------

def _parse_strategy_output(output):
    """Saída da estratégia -> (direction, prob|None).

    Aceita: direção simples, tupla ``(direction, prob)`` ou dict
    ``{direction, prob|probability}``. ``prob`` é a probabilidade
    estimada de a operação vencer (antes da calibração).
    """
    prob = None
    if isinstance(output, dict):
        direction = output.get("direction")
        prob = output.get("prob", output.get("probability"))
    elif isinstance(output, (list, tuple)):
        direction = output[0]
        prob = output[1] if len(output) > 1 else None
    else:
        direction = output
    direction = normalize_direction(direction)
    if prob is not None:
        prob = float(prob)
        if not 0.0 <= prob <= 1.0:
            raise ValueError(f"probabilidade fora de [0, 1]: {prob}")
    return direction, prob


def _run_strategy(candles, strategy_fn, indices):
    """Decisões causais: strategy_fn recebe só candles[:i+1] e o índice i."""
    decisions = []  # (index, direction, prob|None)
    for i in indices:
        history = candles[:i + 1]  # truncada: futuro inacessível
        direction, prob = _parse_strategy_output(strategy_fn(history, i))
        if direction != WAIT:
            decisions.append((i, direction, prob))
    return decisions


def _metrics(outcomes, probs_by_index, payout, expiry_minutes,
             seed, n_sims_r1, ledger=None, hypothesis="walk_forward",
             r1_min_shift=0, ledger_context=None):
    """Métricas de um conjunto de outcomes rotulados (dict serializável)."""
    sim = simulate(outcomes, payout)
    decisive = [o for o in outcomes if o.result != "tie"]
    wins = sim["wins"]
    # n_eff sobre os trades decisivos (base do IC e do teste binomial).
    n_eff = effective_n_from_entry_times(
        [o.entry_ts for o in decisive], expiry_minutes) if decisive else 0.0
    win_rate = sim["win_rate"]
    ci = (wilson_interval_from_p(win_rate, n_eff)
          if win_rate is not None and n_eff > 0 else (None, None))

    # Brier/calibração só onde há probabilidade e outcome decisivo.
    brier = None
    calib = None
    paired = [(probs_by_index[o.index_t], 1.0 if o.result == "win" else 0.0)
              for o in decisive if probs_by_index.get(o.index_t) is not None]
    if paired:
        brier = brier_score([p for p, _ in paired], [y for _, y in paired])
        calib = calibration_table([p for p, _ in paired],
                                  [y for _, y in paired], bins=10)

    # R1 circular sobre os pontos de decisão negociados (espaçamento pode
    # ser irregular se a estratégia aguarda; o deslocamento é sobre a
    # sequência de trades — limitação documentada no relatório).
    p_r1 = None
    if len(outcomes) >= 2:
        signals = [direction_sign(o.direction) for o in outcomes]
        market = [o.market_direction for o in outcomes]
        if any(s != 0 for s in signals) and any(m != 0 for m in market):
            p_r1 = r1_circular_test(signals, market, n_sims=n_sims_r1,
                                    seed=seed,
                                    min_shift=r1_min_shift)["p_value"]
    # Binomial sobre n_eff (aproximação declarada): wins_eff arredondado
    # da win_rate decisiva; nunca o n bruto de janelas sobrepostas.
    wins_eff = n_eff_int = None
    p_binom = None
    if decisive and win_rate is not None and n_eff >= 1:
        n_eff_int = int(round(n_eff))
        wins_eff = int(round(win_rate * n_eff))
        wins_eff = max(0, min(n_eff_int, wins_eff))
        p_binom = binomial_pvalue_vs_breakeven(wins_eff, n_eff_int, payout)

    if ledger is not None:
        extra = dict(ledger_context or {})
        if p_r1 is not None:
            ledger.append(hypothesis, "r1_circular_shift", p_r1,
                          context={"n": len(outcomes), "seed": seed,
                                   "n_sims": n_sims_r1,
                                   "min_shift": r1_min_shift, **extra})
        if p_binom is not None:
            ledger.append(hypothesis, "binomial_vs_breakeven", p_binom,
                          context={"wins": wins, "n_decisive": len(decisive),
                                   "wins_eff": wins_eff, "n_eff": n_eff_int,
                                   "payout": payout, **extra})

    return {
        "n_trades": sim["n"],
        "wins": wins,
        "losses": sim["losses"],
        "ties": sim["ties"],
        "n_decisive": len(decisive),
        "n_eff": float(n_eff),
        "win_rate": win_rate,
        "win_rate_ci95": {"low": ci[0], "high": ci[1]},
        "breakeven_p": breakeven_p(payout),
        "ev_per_trade": sim["ev_per_trade"],
        "total_pnl": sim["total_pnl"],
        "max_drawdown": sim["max_drawdown"],
        "brier": brier,
        "calibration": calib,
        "p_r1_circular": p_r1,
        "p_binomial_vs_breakeven": p_binom,
        "p_binomial_wins_eff": wins_eff,
        "p_binomial_n_eff": n_eff_int,
        "p_binomial_note": ("binomial sobre n_eff: wins_eff="
                            "round(win_rate*n_eff) (aproximação declarada; "
                            "n bruto sobreposto não é usado)"),
    }


def evaluate_walk_forward(candles, strategy_fn, expiry_minutes: float = 15,
                          payout: float = 0.8, n_folds: int = 5,
                          calibrate_fn=None, embargo_minutes: float = None,
                          seed: int = 42, n_sims_r1: int = 999,
                          regimes=None, regime_fn=None, ledger=None,
                          hypothesis: str = "walk_forward",
                          r1_min_shift: int = 0) -> dict:
    """Avalia ``strategy_fn`` em walk-forward e retorna relatório dict.

    ``strategy_fn(history, index)`` recebe a janela truncada
    ``candles[:index+1]`` e retorna direção (CALL/PUT/AGUARDAR ou
    +1/-1/0), opcionalmente com probabilidade de vitória:
    ``(direction, prob)`` ou ``{"direction": ..., "prob": ...}``.

    ``calibrate_fn(train_probs, train_outcomes) -> callable(prob)->prob``:
    ajustado SOMENTE com decisões/outcomes do treino de cada fold
    (outcomes 0/1, empates excluídos) e aplicado às probs do teste.
    Exige que a estratégia emita probabilidades.

    ``regimes``: lista de rótulos alinhada aos candles; ou
    ``regime_fn(history, index) -> rótulo`` (também causal). Gera
    breakdown por regime do candle de decisão.

    ``ledger``: PValueLedger opcional — se fornecido, TODOS os
    p-valores calculados são registrados nele: agregados e por fold
    (contexto ``scope=fold, descriptive=True``), como manda o
    pré-registro ("todo cálculo de valor-p é registrado"). Os de fold
    são descritivos e não decisórios sem entrar na família de Holm,
    mas não ficam fora do livro.

    ``r1_min_shift``: deslocamento circular mínimo excluído no R1
    (ver binary.stats.r1_circular_test); quem chama declara
    ceil(expiração/grade) na unidade da série de trades.

    Custo: a estratégia é chamada uma vez por índice de teste (e por
    índice de treino, se houver calibração), cada vez com uma cópia da
    janela truncada — O(n) chamadas, O(n^2) cópia no pior caso. Para
    séries muito longas, a estratégia deve ser barata.
    """
    cs = normalize_candles(candles)
    if regimes is not None and len(regimes) != len(cs):
        raise ValueError("regimes deve ter o mesmo tamanho de candles")
    splits = walk_forward_splits(len(cs), n_folds, expiry_minutes,
                                 embargo_minutes=embargo_minutes)

    all_outcomes = []
    all_probs = {}
    fold_reports = []
    regime_of_trade = {}

    for split in splits:
        calibrator = None
        if calibrate_fn is not None:
            train_decisions = _run_strategy(cs, strategy_fn,
                                            split.train_indices)
            train_probs = {i: p for i, _, p in train_decisions
                           if p is not None}
            if len(train_probs) != len(train_decisions):
                raise ValueError(
                    "calibrate_fn exige probabilidade em toda decisão da "
                    "estratégia (treino sem prob detectado)")
            train_outcomes, _ = label_outcomes_detailed(
                cs, [(i, d) for i, d, _ in train_decisions], expiry_minutes)
            paired = [(train_probs[o.index_t],
                       1.0 if o.result == "win" else 0.0)
                      for o in train_outcomes if o.result != "tie"]
            if not paired:
                raise ValueError("treino sem outcomes decisivos p/ calibrar")
            calibrator = calibrate_fn([p for p, _ in paired],
                                      [y for _, y in paired])
            if not callable(calibrator):
                raise ValueError("calibrate_fn deve retornar um callable")

        test_decisions = _run_strategy(cs, strategy_fn, split.test_indices)
        probs = {}
        for i, _, p in test_decisions:
            if p is not None:
                probs[i] = float(calibrator(p)) if calibrator else p
                if not 0.0 <= probs[i] <= 1.0:
                    raise ValueError("probabilidade calibrada fora de [0, 1]")
        outcomes, skipped = label_outcomes_detailed(
            cs, [(i, d) for i, d, _ in test_decisions], expiry_minutes)

        for o in outcomes:
            if regimes is not None:
                regime_of_trade[o.index_t] = regimes[o.index_t]
            elif regime_fn is not None:
                regime_of_trade[o.index_t] = regime_fn(
                    cs[:o.index_t + 1], o.index_t)

        fold_metrics = _metrics(
            outcomes, probs, payout, expiry_minutes, seed=seed,
            n_sims_r1=n_sims_r1, ledger=ledger,
            hypothesis=f"{hypothesis}:fold{split.fold}",
            r1_min_shift=r1_min_shift,
            ledger_context={"scope": "fold", "fold": split.fold,
                            "descriptive": True})
        fold_reports.append({
            "fold": split.fold,
            "n_train_indices": len(split.train_indices),
            "n_test_indices": len(split.test_indices),
            "n_decisions": len(test_decisions),
            "n_skipped_no_candle": len(skipped),
            "metrics": fold_metrics,
        })
        all_outcomes.extend(outcomes)
        all_probs.update(probs)

    aggregate = _metrics(all_outcomes, all_probs, payout, expiry_minutes,
                         seed=seed, n_sims_r1=n_sims_r1, ledger=ledger,
                         hypothesis=hypothesis, r1_min_shift=r1_min_shift,
                         ledger_context={"scope": "aggregate",
                                         "descriptive": False})

    breakdown = None
    if regime_of_trade:
        breakdown = {}
        for regime in sorted({str(r) for r in regime_of_trade.values()}):
            subset = [o for o in all_outcomes
                      if str(regime_of_trade.get(o.index_t)) == regime]
            sim = simulate(subset, payout)
            breakdown[regime] = {
                "n_trades": sim["n"], "wins": sim["wins"],
                "losses": sim["losses"], "ties": sim["ties"],
                "win_rate": sim["win_rate"],
                "ev_per_trade": sim["ev_per_trade"],
            }

    return {
        "expiry_minutes": expiry_minutes,
        "payout": payout,
        "n_folds": n_folds,
        "seed": seed,
        "aggregate": aggregate,
        "folds": fold_reports,
        "regime_breakdown": breakdown,
        "limitations": [
            "R1 calculado sobre a sequência de trades (espaçamento "
            "irregular se a estratégia aguarda), não sobre todos os "
            "candles.",
            "Preços são de referência; broker_entry/broker_expiry "
            "desconhecidos (None) — divergência corretora vs referência "
            "não está modelada.",
            "P-valores por fold são descritivos (registrados no "
            "ledger com scope=fold); o decisório é o agregado, "
            "ajustado por Holm na família primária.",
            "Binomial vs breakeven usa n_eff com wins_eff arredondado "
            "(aproximação); R1 exclui deslocamentos <= min_shift, mas "
            "na série de trades o shift é em unidades de trade, não de "
            "tempo (espaçamento irregular = exclusão aproximada).",
        ],
    }


# --------------------------------------------------------------------------
# Sensibilidade a payout e veredito honesto
# --------------------------------------------------------------------------

def sensitivity_payout(outcomes, payouts, tie_refund: bool = True) -> list:
    """EV e leitura descritiva por payout, sobre os MESMOS outcomes.

    Mostra quanto do resultado depende do payout assumido. O "veredito"
    aqui é apenas descritivo (EV positivo ou não no backtest) — NÃO é
    evidência estatística; para isso, ver :func:`honest_verdict`.
    """
    rows = []
    for payout in payouts:
        sim = simulate(outcomes, payout, tie_refund=tie_refund)
        ev = sim["ev_per_trade"]
        rows.append({
            "payout": float(payout),
            "breakeven_p": breakeven_p(payout),
            "ev_per_trade": ev,
            "total_pnl": sim["total_pnl"],
            "win_rate": sim["win_rate"],
            "verdict": ("EV positivo (descritivo, sem significância)"
                        if ev is not None and ev > 0
                        else "EV não positivo — AGUARDAR"),
        })
    return rows


def adjust_family_pvalues(pvalues_by_name: dict) -> dict:
    """Holm sobre a família inteira {nome: p} -> {nome: p_ajustado}."""
    names = list(pvalues_by_name)
    adjusted = holm_adjust([pvalues_by_name[n] for n in names])
    return dict(zip(names, adjusted))


def honest_verdict(ci_low, breakeven: float, margin: float,
                   p_adjusted, alpha: float, n_eff: float,
                   min_n_eff: float, brier=None,
                   fold_win_rates=None) -> dict:
    """Veredito honesto de vantagem estatística.

    Só declara "evidência de vantagem" se TODOS valerem:
    1. ``ci_low > breakeven + margin`` (IC de Wilson com n_eff);
    2. ``p_adjusted < alpha`` (p já ajustado por Holm na família);
    3. ``n_eff >= min_n_eff`` (piso de amostra efetiva declarado);
    4. se ``brier`` fornecido: ``brier < 0,25`` (melhor que a
       referência de probabilidade constante 0,5 — critério 4 do
       pré-registro, operacionalizado);
    5. se ``fold_win_rates`` fornecido: maioria estrita dos folds com
       win_rate > breakeven (fold sem win_rate/None conta como não
       acima; lista vazia reprova — critério 5, não depender de um
       único fold).
    Caso contrário: "sem evidência suficiente — AGUARDAR", com os
    critérios individuais e os motivos da reprovação. ``ci_low`` ou
    ``p_adjusted`` None (sem dados) reprovam, nunca aprovam.
    """
    if margin < 0:
        raise ValueError("margin deve ser >= 0")
    if not 0.0 < alpha < 1.0:
        raise ValueError("alpha deve estar em (0, 1)")
    if min_n_eff < 0:
        raise ValueError("min_n_eff deve ser >= 0")
    criteria = {
        "ci_low_above_breakeven_plus_margin": (
            ci_low is not None and ci_low > breakeven + margin),
        "p_adjusted_below_alpha": (
            p_adjusted is not None and p_adjusted < alpha),
        "n_eff_at_least_floor": n_eff >= min_n_eff,
    }
    if brier is not None:
        criteria["brier_below_0_25"] = (
            math.isfinite(float(brier)) and float(brier) < 0.25)
    folds_acima = None
    if fold_win_rates is not None:
        rates = list(fold_win_rates)
        folds_acima = sum(1 for r in rates
                          if r is not None and math.isfinite(float(r))
                          and float(r) > breakeven)
        criteria["majority_folds_above_breakeven"] = (
            len(rates) > 0 and folds_acima > len(rates) / 2)
    reasons = []
    if not criteria["ci_low_above_breakeven_plus_margin"]:
        reasons.append(
            f"ci_low={ci_low} não supera breakeven+margem="
            f"{breakeven + margin:.4f}")
    if not criteria["p_adjusted_below_alpha"]:
        reasons.append(f"p_ajustado={p_adjusted} não é < alfa={alpha}")
    if not criteria["n_eff_at_least_floor"]:
        reasons.append(f"n_eff={n_eff} abaixo do piso {min_n_eff}")
    if brier is not None and not criteria["brier_below_0_25"]:
        reasons.append(f"brier={brier} não é < 0,25 (referência constante)")
    if fold_win_rates is not None \
            and not criteria["majority_folds_above_breakeven"]:
        reasons.append(
            f"folds acima do breakeven: {folds_acima}/"
            f"{len(list(fold_win_rates))} (exige maioria estrita)")
    approved = all(criteria.values())
    return {
        "verdict": ("evidência de vantagem" if approved
                    else "sem evidência suficiente — AGUARDAR"),
        "approved": approved,
        "criteria": criteria,
        "reasons": reasons,
        "inputs": {
            "ci_low": ci_low, "breakeven_p": breakeven, "margin": margin,
            "p_adjusted": p_adjusted, "alpha": alpha, "n_eff": n_eff,
            "min_n_eff": min_n_eff, "brier": brier,
            "fold_win_rates": (list(fold_win_rates)
                               if fold_win_rates is not None else None),
        },
    }


# Alias em português.
veredito_honesto = honest_verdict
