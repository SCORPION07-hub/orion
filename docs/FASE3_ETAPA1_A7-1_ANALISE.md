# A7-1 — Análise preparatória (Fase 3, Etapa 1)

**Status:** BLOQUEADO POR DECISÃO — preparação, sem alteração de código.
**Decisões que faltam:** **P-13** (DH-§8.4/DH-F4.5 — N do R1: recomendação
N=100.000, alternativa N=10.000 com a limitação aceita) e **P-14**
(confirmar a repartição de alfa 0,01/0,04, provisória, ou alterá-la
antes do congelamento). Decisor: Kauã/Atlas.
**Data:** 10/12/2026. **Autor:** Debi (Especialista 3 — núcleo estatístico).
**Escopo:** somente análise. O default do R1 continua **1.000**
(`LabConfig.r1_n_sims`, `learning/lab.py:119`); nada foi alterado.

Referências: `docs/REVISAO_INTEGRADA_ETAPA3.md` §3 (memória de cálculo),
`docs/DIAGNOSTICO_ATUALIZACAO_ORION.md` §2 (A7-1),
`docs/PLANO_ATUALIZACAO_ORION.md` §3.1 (cadeia estatística) e §6 fase B.

---

## 1. O problema (recapitulado)

`strategies/r1.py:84-90`: `p = (1 + k) / (1 + N)`, com `N = 1.000` →
piso `1/1001 ≈ 0,000999`. O critério A7 exige `p_corr < 0,01` (marco de
12 meses) com `p_corr = min(1, p × 2m)` → mínimo `2m/1001`: com m=14,
`0,0280`; com m=15, `0,0300`. Só m ≤ 5 passa aos 12 meses; no marco de
24 meses (< 0,04), o teto é m ≤ 20. Com a família atual, o marco
decisório de 12 meses é **insatisfazível por construção** — a Fase 4
promete um veredito que o código não pode dar.

## 2. Re-verificação da matemática do piso

**Método:** recomputação independente em `/tmp/e1_fase3/verifica_a7_matematica.py`
(`Fraction`, exato; binomial exato por recorrência da pmf, não
aproximação de Poisson). **Todos os valores da revisão §3.2/§3.4 foram
reproduzidos exatamente** — nenhum número da revisão precisou de
correção.

### 2.1 Piso do R1: `p = (1+k)/(1+N)`, piso `1/(N+1)`

| N | Piso `1/(N+1)` | Valor decimal |
|---|---|---|
| 1.000 (atual) | 1/1001 | ≈ 0,00099900 |
| **10.000** | **1/10001** | **≈ 0,00009999** |
| **100.000** | **1/100001** | **≈ 0,00001000** |

### 2.2 Mínimo corrigido Bonferroni (caso k = 0): `2m/(N+1)`

| N | m=14 (`28/(N+1)`) | m=15 (`30/(N+1)`) | 12m (< 0,01) | 24m (< 0,04) |
|---|---|---|---|---|
| 1.000 | 0,02797 | 0,02997 | insatisfazível (ambos) | satisfazível (ambos) |
| **10.000** | **0,0027997** | **0,0029997** | **satisfazível** | **satisfazível** |
| **100.000** | **0,0002800** | **0,0003000** | **satisfazível** | **satisfazível** |

**Veredito matemático: com N=10.000, o A7 volta a ser satisfazível nos
dois marcos com m=15** (mínimo corrigido 0,0030 < 0,01 e < 0,04). Margem
sobre o limiar: 3,33× aos 12 meses e 13,33× aos 24 meses. Com N=100.000,
as margens são 33,3× e 133,3×.

**N mínimo que torna m=15 satisfazível aos 12 meses: N = 3.000**
(`30/3001 ≈ 0,009997 < 0,01`; N = 2.999 dá exatamente `30/3000 = 0,01`,
que **não** passa no `<` estrito). Para m=14: N mínimo = 2.800.

### 2.3 Teto de m por marco (condição `2m/(N+1) < alfa`, exata)

| Marco | N = 1.000 | N = 10.000 | N = 100.000 |
|---|---|---|---|
| 12 meses (alfa 0,01) | m ≤ 5 | **m ≤ 50** | **m ≤ 500** |
| 24 meses (alfa 0,04) | m ≤ 20 | **m ≤ 200** | **m ≤ 2.000** |

Com N=10.000, a família atual (m=15) tem folga de crescimento de 3,3×
até o teto de 12 meses. Com N=1.000, m=15 já estourava o teto de 12
meses (5) — a incompatibilidade A7-1 diagnosticada. **N=10.000 resolve
a incompatibilidade estrutural A7-1 para a família atual e para
qualquer crescimento plausível de curto prazo.** O teto volta a ser `m`,
não o piso.

### 2.4 Resolução no limiar (quantos sucessos k passam)

Regra: `p_corr = (k+1)·2m/(N+1) < alfa`. Maior k que passa, com m=15:

| Marco | N = 1.000 | N = 10.000 | N = 100.000 |
|---|---|---|---|
| 12m (alfa 0,01) | **nenhum** (k=0 já dá 0,0300 > 0,01) | **k ≤ 2** (0,0030 / 0,0060 / 0,0090; k=3 → 0,0120) | **k ≤ 32** (k=32 → 0,0099; k=33 → 0,0102) |
| 24m (alfa 0,04) | **k ≤ 0** (k=1 → 0,0599) | **k ≤ 12** | **k ≤ 132** |

Com m=14, os limites são k ≤ 2 / k ≤ 34 (12m, N=10.000/100.000) e
k ≤ 13 / k ≤ 141 (24m). A diferença m=14 vs m=15 no limiar é de 2
sucessos em 100.000 — irrelevante (ver FAM-1, §3.5.5 da revisão).

### 2.5 Erro de Monte Carlo no limiar (exato, binomial)

`p*` = p bruto no limiar (`alfa/2m`); `p̂` tem desvio-padrão
`√[p*(1−p*)/N]`; `P(passar)` = P(K ≤ k_max), K ~ Binomial(N, p*).
Marco de 12 meses, m=15 (`p* = 1/3000 ≈ 0,000333`):

| N | Desvio-padrão de p̂ no limiar | Erro relativo | P(passar \| p verdadeiro no limiar) | P(passar \| p_corr verdadeiro 0,006) |
|---|---|---|---|---|
| 1.000 | 0,000577 | 173% | 0,000 (inalcançável) | 0,000 |
| 10.000 | 0,000183 | **54,8%** | **0,353** | **0,677** |
| 100.000 | 0,0000577 | **17,3%** | **0,454** | **0,995** |

Marco de 24 meses, m=15 (`p* = 0,04/30 ≈ 0,001333`):

| N | Desvio-padrão | Erro relativo | P(passar \| no limiar) | P(passar \| p_corr 0,006) |
|---|---|---|---|---|
| 10.000 | 0,000365 | 27,4% | 0,427 | ~1,000 |
| 100.000 | 0,000115 | 8,7% | 0,477 | ~1,000 |

**Leitura — o benefício de N=100.000 é real e está na potência do
teste, não no piso:**

- Aos 12 meses com N=10.000, uma estratégia **genuinamente** abaixo do
  limiar com margem (p_corr verdadeiro 0,006, i.e. 40% abaixo de 0,01)
  passa só **68% das vezes** — o veredito de 12 meses é dominado pelo
  ruído de simulação em 1 de cada 3 casos. Com N=100.000, passa
  **99,5%**.
- P(passar | exatamente no limiar) vai de 0,353 para 0,454 (o limite
  assintótico é ~0,5: no limiar exato, o teste é uma moeda — isso é
  estrutural de qualquer teste por limiar, não um defeito de N).
- O erro relativo no limiar cai 3,16× (54,8% → 17,3% aos 12m; 27,4% →
  8,7% aos 24m) — exatamente √10, como esperado.
- Aos 24 meses o benefício é menor (o limiar é 4× mais frouxo):
  N=10.000 já dá potência ~1,000 para p_corr 0,006. O ganho de
  N=100.000 concentra-se no marco de 12 meses — o marco decisório mais
  exigente e o primeiro.

## 3. Re-medição do custo de N=100.000

**Método:** `/tmp/e1_fase3/mede_custo_r1.py`, com o código ORION
existente (`learning/adapters.py::r1_eval`, Python puro), mesma
máquina/ambiente do repositório. Usa as **durações reais** dos trades
(cópia `/tmp` do banco, `mode=ro`) e closes sintéticos (random walk
determinístico) com os `n_rows` do desenvolvimento (17.544 BTC 1h; 731
BTC/ETH 1d; 502 B3/FIIs 1d). O custo depende de nº de trades e nº de
linhas, não dos valores — a síntese dos closes não afeta a medição.
Nenhum dado do holdout foi lido; nada foi gravado no banco real.

| Avaliação | N=1.000 | N=10.000 | N=100.000 |
|---|---|---|---|
| trend_rsi / BTC 1h (379 trades) | 0,86 s | 9,03 s | 100,89 s |
| trend_rsi_breakout / BTC 1h (224 trades) | 0,51 s | 5,07 s | 57,30 s |
| macd / BTC 1h (72 trades) | 0,27 s | 1,93 s | 19,06 s |
| demais 1d (2–16 trades) | 0,03–0,10 s | 0,33–0,82 s | 3,37–8,87 s |
| **Total das 15 avaliações** | **2,3 s** | **22,5 s** | **245,2 s (~4,1 min)** |

**Confirmação da revisão §3.4.3:** a revisão mediu 2,3 s / 22,2 s /
220,0 s (~3,7 min). A re-medição desta sessão dá 2,3 s / 22,5 s /
245,2 s — **dentro de ~11%** (a diferença concentra-se na avaliação
mais pesada: 100,89 s vs 92,2 s, variação de máquina/carga). Fator
medido: ≈ 10× por década de N (22,5/2,3 = 9,8×; 245,2/22,5 = 10,9×) —
custo linear em N e aproximadamente linear no nº de trades. **A
conclusão de custo da revisão está confirmada: ~4 min por rodada
completa de 15 avaliações com N=100.000, sem necessidade de
paralelização, cache ou mudança de algoritmo.**

## 4. Limitação de resolução no limiar — N=10.000 vs N=100.000

Se a P-13 optar por N=10.000 (alternativa P2), a limitação formal a
constar do critério A7 (Fase 4 §8.1) é:

- **Regra de decisão no limiar (12 meses, m=15):** com N=10.000, a
  aprovação exige **k ≤ 2** (k=2 → p_corr = 0,0090; k=3 → 0,0120). Com
  N=100.000, a regra seria k ≤ 32. Aos 24 meses, com N=10.000: k ≤ 12
  (com N=100.000: k ≤ 132).
- **O k é parte do veredito:** todo veredito A7 registra o `k`
  explícito (nº de simulações ≥ observado) junto com o p-valor — um
  `p_corr = 0,0090` com k=2 não é a mesma evidência que um
  `p_corr = 0,0003` com k=0, embora ambos passem.
- **Potência aceita como limitação:** com N=10.000, um candidato com
  p_corr verdadeiro 0,006 passa só 67,7% das vezes aos 12 meses — ou
  seja, **1 em cada 3 candidatos genuinamente aprovados seria rejeitado
  por ruído de simulação**. Com N=100.000, passa 99,5%. Se N=10.000 for
  escolhido, essa potência de 0,677 passa a ser uma limitação **aceita
  e documentada**, não um detalhe.
- **Probabilidade de passar no limiar exato ≈ 0,35–0,43** com N=10.000
  (0,353 aos 12m; 0,427 aos 24m): uma estratégia exatamente no limiar
  passa pouco mais de 1/3 das vezes — estrutural de um teste por
  limiar, não eliminado por nenhum N finito.
- **Banda de fragilidade:** vereditos com k na vizinhança do corte
  (12m: k ∈ [1, 2]; 24m: k ∈ [10, 12], com N=10.000) são vereditos de
  fronteira — o `k` deve ser exibido e a fragilidade declarada no
  relatório da rodada. (Definição de relatório, não novo critério: não
  muda quem passa — só rotula a fronteira.)

A limitação residual formal da revisão §3.4.5 vale para qualquer N e
deve ser documentada no A7 quando do congelamento — com os números
desta seção substituídos conforme o N decidido.

## 5. Achados adicionais documentados (revisão §3.7)

### F-R1-5 — a derivação de seed acopla N entre reexecuções

`learning/lab.py:412` (era `:377` antes do E1) — `r1_seed = seed_base +
offset · r1_n_sims`, e a simulação `i` usa `seed_base + offset·N + i`
(`learning/adapters.py::r1_eval`). Consequências, confirmadas:

- (a) Para offset 0 (TrendRSI), mudar N **estende** o fluxo (as N
  antigas são prefixo das novas); para offset 1 (MACD, V2), mudar N
  **troca** o fluxo inteiro. Os p-valores de N diferentes para TrendRSI
  **não** são estimativas independentes — a comparação "p10k vs p1k"
  (§3.3 da revisão) subestima a variabilidade entre execuções
  independentes.
- (b) Qualquer mudança futura de N invalida a comparabilidade direta
  dos p-valores antigos com os novos — por isso a reexecução deve ser
  **novo registro, nunca UPDATE** (já previsto no plano §3.1 A7-1, e
  agora executável via E1: o descritor distingue o N).
- (c) Se um dia se quiser um segundo R1 de confirmação com seed
  independente (opção P2 da resposta à §15), ele exige um `seed_base`
  diferente registrado — não basta rodar o mesmo N duas vezes (daria o
  mesmo número). O E1 já inclui `r1_seed_base` e `bootstrap_seed` no
  descritor, de modo que um segundo R1 com seed diferente também é um
  experimento novo, distinguível.

**Recomendação (não decisão):** documentar a regra de seed junto com o
N no congelamento (uma linha no `LabConfig` e no §8.1), não como
detalhe de implementação.

### F-R1-6 — o "+1" do p-valor e o piso como viés conhecido

`strategies/r1.py:84-90` — `p = (1+k)/(1+N)`. O "+1" é a correção de
Laplace que impede p=0; o estimador é viesado para cima em ~1/N e o
piso é `1/(N+1)`, não 0. **Não é um erro** — é a especificação (Atlas,
EXP-0) — mas vale registrar que o piso **não** é um artefato removível:
mesmo com N=100.000, o menor `p_corr` com m=15 é 0,0003, não 0.
Qualquer leitura de "p=0" (ou de significância infinita) a partir do
R1 estaria errada por construção. Nenhuma ação necessária além de
documentar — e de nunca apresentar o piso como "p ≈ 0".

## 6. O que falta decidir (P-13, P-14)

| # | Decisão | O que destrava |
|---|---|---|
| **P-13** | **N do R1** — recomendação: **N=100.000** (§2.5/§3: potência 0,677 → 0,995 aos 12m; custo ~4 min/rodada confirmado); alternativa documentada: N=10.000 com a limitação k ≤ 2 e potência 0,677 aceitas e registradas (§4) | Congelamento do R1, reexecução da fase B, qualquer experimento novo |
| **P-14** | **Alfa** — confirmar a repartição 0,01/0,04 (provisória) ou alterá-la antes do congelamento | FAM-1, U17, SEL-2, congelamento de critérios (C5) |

**Regra que acompanha qualquer das duas decisões:** N e alfa não mudam
depois de observar resultados. O N decidido, se aprovado, é fixado no
`LabConfig` antes do primeiro experimento novo, com a regra de seed
correspondente (`42 + offset·N + i`) — e o E1 garante que a mudança de
N produza novos registros, nunca UPDATE dos 15 históricos.

**Recomendação técnica (não decisão):** N = 100.000. Justificativa
quantitativa (revisão §3.4.4, confirmada nesta sessão): (1) a potência
do A7 de 12 meses contra um candidato com p_corr verdadeiro 0,006 sobe
de 0,677 (N=10.000) para 0,995 (N=100.000); (2) o erro relativo de
Monte Carlo no limiar cai de 54,8% para 17,3% (12m) e de 27,4% para
8,7% (24m); (3) a grade de `p_corr` passa de 3 para 33 degraus abaixo
do limiar de 12 meses (k ≤ 32 em vez de k ≤ 2); (4) o teto de m aos 12
meses sobe de 50 para 500, eliminando o teto como preocupação prática;
(5) o custo é ~4 min por rodada completa (pior avaliação ~101 s), sem
necessidade de paralelização, cache ou mudança de algoritmo.

## 7. Verificação feita nesta sessão (evidência)

- Matemática §2: recomputação independente com `Fraction` e binomial
  exato (`/tmp/e1_fase3/verifica_a7_matematica.py`) — **todos** os
  valores da revisão §3.2/§3.4 reproduzidos exatamente (piso, mínimo
  corrigido, N mínimo 3.000, tetos de m, k_max, erros relativos,
  P(passar) 0,353/0,677/0,454/0,995/0,427/0,477).
- Custo §3: re-medição com o código ORION e durações reais da cópia
  `/tmp` do banco — 2,3 s / 22,5 s / 245,2 s (revisão: 2,3 s / 22,2 s /
  220,0 s). Confirmação dentro de ~11%.
- F-R1-5/F-R1-6: linhas de código conferidas (`lab.py`, `adapters.py`,
  `r1.py`); o E1 (commit c1843be) já inclui `r1_seed_base` e
  `bootstrap_seed` no descritor.
- Nenhuma mudança de N foi feita no código (default continua 1.000).
