"""Benchmark R1 — entradas aleatórias (EXP-0, especificação).

R1 é um benchmark estatístico, não uma estratégia operacional: ele
responde "a estratégia observada ganha mais do que entrar em
momentos aleatórios, com as mesmas operações?".

Especificação (Atlas, EXP-0):
- 100.000 simulações por ativo (Fase 3 Etapa 2, P-13: N=100.000 —
  antes 1.000; a mudança é o reparo A7-1, porque com N=1.000 o
  piso 1/1001 tornava o critério A7 do marco de 12 meses
  insatisfazível para m ≥ 6).
- Mesmo número de operações e mesmas durações da estratégia observada.
- Datas sorteadas sem sobreposição.
- Mesmos custos, período e regras de capital.
- Sementes fixas e registradas.
- Comparar expectância líquida por operação.
- Valor-p UNILATERAL: p = (1 + simulações com resultado igual ou
  superior ao observado) / (1 + total de simulações). Só a cauda
  superior conta — o R1 pergunta se a estratégia ganha MAIS do que
  entradas aleatórias, nunca se ganha "diferente" (um resultado
  muito abaixo do aleatório dá p ≈ 1, não p pequeno).

Limitação formal de resolução do A7 (revisão integrada §3.4.5 —
vale para qualquer N, documentada aqui junto com o N):
1. Regra de decisão no limiar (12 meses, m=15): com N=100.000, a
   aprovação exige k ≤ 32 (k=32 → p_corr = 0,0099; k=33 → 0,0102).
   Aos 24 meses, com N=100.000: k ≤ 132.
2. O k é parte do veredito: todo veredito A7 registra o k explícito
   (nº de simulações ≥ observado) junto com o p-valor — um
   p_corr = 0,0099 com k=32 não é a mesma evidência que um
   p_corr = 0,0003 com k=0, embora ambos passem.
3. Probabilidade de passar no limiar exato ≈ 0,45–0,48 (0,454 aos
   12m; 0,477 aos 24m, com N=100.000): uma estratégia exatamente no
   limiar passa menos da metade das vezes — estrutural de um teste
   por limiar com estimador de Monte Carlo, não eliminado por
   nenhum N finito; N maior só aproxima o valor de 0,5 por baixo e
   estreita a faixa de p em que a moeda é jogada.
4. Banda de fragilidade: vereditos com k na vizinhança do corte
   (12m: k ∈ [25, 32]; 24m: k ∈ [110, 132], com N=100.000) são
   vereditos de fronteira — o k deve ser exibido e a fragilidade
   declarada no relatório da rodada. (Definição de relatório, não
   novo critério: não muda quem passa — só rotula a fronteira.)
5. N e alfa não mudam depois de observar resultados: o N aqui é
   fixado no LabConfig antes do primeiro experimento novo, com a
   regra de seed correspondente (42 + offset·N + i).

O "+1" do p-valor (F-R1-6) é a correção de Laplace que impede p=0;
o estimador é viesado para cima em ~1/N e o piso é 1/(N+1), não 0.
Não é um erro — é a especificação — mas o piso não é um artefato
removível: mesmo com N=100.000, o menor p_corr com m=15 é 0,0003,
não 0. Nunca apresentar o piso como "p ≈ 0".

IMPORTANTE: R1 não é executado na EXP-0. Este módulo só prepara a
especificação e os testes de reprodutibilidade (com dados sintéticos).
A execução contra estratégias reais depende de autorização posterior
e não abre o holdout.
"""
import math
import random

# N do R1 (P-13, Fase 3 Etapa 2): 100.000 simulações. Com N=1.000 o
# piso 1/1001 tornava o A7 de 12 meses insatisfazível (mínimo
# corrigido 2m/1001 = 0,0280 para m=14, acima de 0,01); com
# N=100.000 o mínimo corrigido é 2m/100001 (0,00028 para m=14;
# 0,00030 para m=15) e os tetos de m passam a 500/2.000 (12m/24m).
DEFAULT_N_SIMS = 100000

# Repartição de alfa entre os marcos decisórios (P-14, provisória):
# 0,01 no marco de 12 meses, 0,04 no marco de 24 meses.
ALPHA_12M = 0.01
ALPHA_24M = 0.04

# Fator da correção de família (P-16): 2m — Bonferroni sobre os 2m
# valores-p da janela (R1 + binomial por combinação). O binomial é
# métrica complementar (BIN-1), nunca decisório, mas o fator 2m é
# mantido como conservadorismo deliberado.
FAMILY_FACTOR = 2


def piso_r1(n_sims: int) -> float:
    """Piso do valor-p do R1: 1/(N+1) (caso k=0)."""
    if int(n_sims) < 1:
        raise ValueError("n_sims deve ser ao menos 1")
    return 1.0 / (int(n_sims) + 1)


def r1_pvalue_corrigido(p_bruto, family_m: int,
                        factor: int = FAMILY_FACTOR):
    """R1 corrigido por Bonferroni: min(1, p_bruto × factor × m).

    O valor-p BRUTO nunca decide (F-R1-1): só o corrigido entra em
    qualquer critério. None sem valor-p. ``family_m`` None ou < 1
    levanta ValueError (falha fechada — sem família declarada não
    há correção válida).
    """
    if p_bruto is None:
        return None
    if family_m is None or int(family_m) < 1:
        raise ValueError(
            "family_m deve ser ao menos 1 para corrigir o R1")
    if int(factor) < 1:
        raise ValueError("factor deve ser ao menos 1")
    return min(1.0, float(p_bruto) * int(factor) * int(family_m))


def m_max_por_marco(n_sims: int, alfa: float) -> int:
    """Maior m que mantém o A7 satisfazível no marco (P-24).

    Condição 2m/(N+1) < alfa → m < alfa·(N+1)/2; o maior inteiro
    estritamente menor que x é ceil(x) − 1. Com N=100.000: 500
    (alfa 0,01) / 2.000 (alfa 0,04); com N=10.000: 50/200.
    """
    if int(n_sims) < 1:
        raise ValueError("n_sims deve ser ao menos 1")
    if not 0 < alfa < 1:
        raise ValueError("alfa deve estar entre 0 e 1")
    return math.ceil(alfa * (int(n_sims) + 1) / 2) - 1


def k_max_no_limiar(n_sims: int, family_m: int, alfa: float) -> int:
    """Maior k que passa no limiar (revisão §3.4.1).

    Regra (k+1)·2m/(N+1) < alfa → k+1 < alfa·(N+1)/(2m) →
    k_max = ceil(alfa·(N+1)/(2m)) − 2. Com N=100.000 e m=15:
    k ≤ 32 (12m) e k ≤ 132 (24m); com N=10.000: k ≤ 2 e k ≤ 12.
    Devolve −1 quando nem k=0 passa (marco insatisfazível — era o
    caso de N=1.000 aos 12 meses, o defeito A7-1).
    """
    if int(n_sims) < 1:
        raise ValueError("n_sims deve ser ao menos 1")
    if family_m is None or int(family_m) < 1:
        raise ValueError("family_m deve ser ao menos 1")
    if not 0 < alfa < 1:
        raise ValueError("alfa deve estar entre 0 e 1")
    x = alfa * (int(n_sims) + 1) / (2 * int(family_m))
    return math.ceil(x) - 2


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
    """Valor-p UNILATERAL do R1: (1 + simulações >= observado) / (1 + total).

    Só a cauda superior conta (H1: expectância maior que a de
    entradas aleatórias). Observado abaixo de todas as simulações
    dá p = 1,0 — nunca significância."""
    if not simulated_expectancies:
        raise ValueError("sem simulações para calcular o valor-p")
    better_or_equal = sum(
        1 for s in simulated_expectancies if s >= observed_expectancy)
    return (1 + better_or_equal) / (1 + len(simulated_expectancies))
