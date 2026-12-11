"""Bootstrap em blocos (EXP-0, especificação).

Especificação (Atlas, EXP-0):
- Unidade de agrupamento: mês de entrada das operações.
- Reamostrar meses completos, com reposição.
- 10.000 reamostragens.
- Calcular a expectância líquida em cada reamostragem.
- Relatar IC de 90%.
- Para aprovação futura, o limite inferior precisa ser maior que zero.
- Registrar método, semente e quantidade de meses.
- Mínimo de 12 meses distintos com ao menos 1 trade cada
  (correção pós-auditoria do Loide, autorizada pelo Atlas):
  com poucos meses o IC colapsa no valor observado e o critério
  "limite inferior > 0" passaria trivialmente. Abaixo de 12 meses,
  erro explícito.

NMONTHS (Wave 3): "meses completos" aqui NÃO significa mês de
calendário completo (todos os dias presentes) — nenhum critério
exige isso, e seria inexigível para séries que começam no meio
do mês. "Completo" refere-se à unidade de reamostragem: cada mês
sorteado entra INTEIRO (com todos os seus trades), nunca fatiado.
O que o código conta — e o que o critério R3 (E7/P-19) exige —
são 12 meses DISTINTOS com ao menos 1 trade cada
(``n_months = len(meses distintos)``; o seletor usa o mesmo
``n_months`` em ``FWD_MIN_MONTHS = 12``).

IMPORTANTE: o bootstrap de estratégias não é executado na EXP-0.
Este módulo só prepara a especificação e o teste técnico com dados
sintéticos. A execução contra estratégias reais depende de
autorização posterior e não abre o holdout.
"""
import math
import random
import statistics

MIN_MONTHS = 12


def block_bootstrap_expectancy(trade_returns, entry_months,
                               n_resamples=10000, seed=0, ci=0.90):
    """Bootstrap em blocos por mês de entrada.

    trade_returns: retorno líquido por trade (lista, mesma ordem que
    entry_months). entry_months: mês de entrada de cada trade
    ("AAAA-MM"). Retorna dict com expectância observada, IC, número
    de meses e de reamostragens. A expectância de cada reamostragem
    é a média dos retornos dos trades dos meses sorteados.
    """
    if not trade_returns or len(trade_returns) != len(entry_months):
        raise ValueError("trade_returns e entry_months devem ter o mesmo "
                         "tamanho e não podem estar vazios")
    if not 0 < ci < 1:
        raise ValueError("ci deve estar entre 0 e 1")
    months = {}
    for ret, month in zip(trade_returns, entry_months):
        months.setdefault(month, []).append(ret)
    month_names = sorted(months)
    n_months = len(month_names)
    if n_months < MIN_MONTHS:
        raise ValueError(
            f"Bootstrap exige ao menos {MIN_MONTHS} meses distintos "
            f"com ao menos 1 trade cada (recebidos {n_months}) — com "
            f"poucos meses o IC colapsa e o critério "
            f"'limite inferior > 0' passa trivialmente")
    rng = random.Random(seed)
    estimates = []
    for _ in range(int(n_resamples)):
        sampled = []
        for _ in range(n_months):
            sampled.extend(months[rng.choice(month_names)])
        estimates.append(statistics.mean(sampled))
    estimates.sort()
    alpha = (1 - ci) / 2
    low_idx = max(0, int(math.floor(alpha * len(estimates))))
    high_idx = min(len(estimates) - 1,
                   int(math.ceil((1 - alpha) * len(estimates))) - 1)
    return {
        "observed_expectancy": statistics.mean(trade_returns),
        "ci_low": estimates[low_idx],
        "ci_high": estimates[high_idx],
        "ci": ci,
        "n_months": n_months,
        "n_resamples": int(n_resamples),
        "seed": seed,
    }
