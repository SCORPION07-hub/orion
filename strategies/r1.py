"""Benchmark R1 — entradas aleatórias (EXP-0, especificação).

R1 é um benchmark estatístico, não uma estratégia operacional: ele
responde "a estratégia observada ganha mais do que entrar em
momentos aleatórios, com as mesmas operações?".

Especificação (Atlas, EXP-0):
- 1.000 simulações por ativo.
- Mesmo número de operações e mesmas durações da estratégia observada.
- Datas sorteadas sem sobreposição.
- Mesmos custos, período e regras de capital.
- Sementes fixas e registradas.
- Comparar expectância líquida por operação.
- Valor-p: p = (1 + simulações com resultado igual ou superior ao
  observado) / (1 + total de simulações).

IMPORTANTE: R1 não é executado na EXP-0. Este módulo só prepara a
especificação e os testes de reprodutibilidade (com dados sintéticos).
A execução contra estratégias reais depende de autorização posterior
e não abre o holdout.
"""
import random


def generate_random_entries(n_rows, durations, seed):
    """Sorteia entradas sem sobreposição, com as durações dadas.

    n_rows: número de linhas do período avaliado.
    durations: lista com a duração (em linhas) de cada operação —
    duração = exit_idx − entry_idx, como no backtest.
    seed: semente fixa (reprodutibilidade).
    Retorna a lista de (entrada, saída) ordenada por entrada, onde
    saída = entrada + duração. Levanta ValueError se não couberem
    todas as operações sem sobreposição.

    Convenção de ocupação: um trade com duração d ocupa o intervalo
    fechado [entrada, entrada+d] (d+1 linhas — a posição abre no
    fechamento da entrada e fecha no fechamento da saída, e o
    backtest nunca abre e fecha na mesma linha). Dois trades podem
    se encostar (o próximo começa na linha seguinte ao fechamento
    do anterior), mas nunca dividem uma linha. O método embaralha
    as durações e distribui as linhas livres em uma composição
    aleatória uniforme dos intervalos (antes do primeiro trade,
    entre trades e após o último). Ao contrário do sorteio
    sequencial ganancioso (que podia falhar mesmo havendo encaixe
    — caso denso do BTC 1h na EXP-1), este método sempre encontra
    um encaixe quando ele existe.
    """
    if n_rows is None or n_rows <= 0:
        raise ValueError("n_rows deve ser maior que zero")
    durations = [int(d) for d in durations]
    if any(d <= 0 for d in durations):
        raise ValueError("durações devem ser maiores que zero")
    n_rows = int(n_rows)
    # Pegada de cada trade: duração + 1 linhas (intervalo fechado).
    footprints = [d + 1 for d in durations]
    total = sum(footprints)
    if total > n_rows:
        raise ValueError("soma das durações excede o número de linhas")
    if not durations:
        return []
    rng = random.Random(seed)
    order = list(zip(durations, footprints))
    rng.shuffle(order)
    free = n_rows - total
    k = len(order)
    # Composição aleatória uniforme de `free` em k+1 partes: k
    # divisores distintos em {1, ..., free+k}, ordenados.
    cuts = sorted(rng.sample(range(1, free + k + 1), k))
    gaps = []
    prev = 0
    for cut in cuts:
        gaps.append(cut - prev - 1)
        prev = cut
    gaps.append(free + k - prev)
    entries = []
    pos = gaps[0]
    for i, (duration, footprint) in enumerate(order):
        entries.append((pos, pos + duration))
        pos = pos + footprint + gaps[i + 1]
    return sorted(entries)


def r1_pvalue(observed_expectancy, simulated_expectancies):
    """Valor-p do R1: (1 + simulações >= observado) / (1 + total)."""
    if not simulated_expectancies:
        raise ValueError("sem simulações para calcular o valor-p")
    better_or_equal = sum(
        1 for s in simulated_expectancies if s >= observed_expectancy)
    return (1 + better_or_equal) / (1 + len(simulated_expectancies))
