# Adendo V2.2 — Seção 1: Amostra operacional por cenário de padrão de operação

**Especialista 1 — AMOSTRA OPERACIONAL.**
Rascunho para integração pelo montador. Trabalho exclusivamente documental e de
simulação reproduzível; nenhuma implementação, nenhum acesso ao holdout. Base:
V2.1 §2 (`docs/PROPOSTA_ORION_OPCOES_BINARIAS_V2.1.md`) e o script
`docs/v2.1/scripts/sim_dependencia.py`, cujas fórmulas e desenho foram
REAVALIADOS aqui, não aceites por autoridade.

## 0. O que esta seção responde — e o veredito em uma frase

O Atlas determinou que o fator de dependência **n/10,99** da V2.1 — derivado de
decisões a cada minuto com expiração de 15 min — **não pode ser aplicado
automaticamente a estratégias com ~5 operações por dia**. Esta seção recalcula
a amostra operacional por cenário de padrão de operação, derivando ou simulando
a estrutura de dependência em cada um, sem escolher nenhum fator arbitrário.

**Veredito em uma frase:** o 10,99 **superestima a dependência em todos os
padrões de ~5 operações/dia simulados** (o divisor real fica entre ~1,0 e ~3,5,
não 11) — mas **não é um teto conservador universal**: ele é exato para
operação a cada minuto, e um padrão com rajadas mais densas ou alinhamento de
regime mais forte que o simulado pode excedê-lo. **O divisor é propriedade do
padrão de operação (estratégia × mercado), não do ativo — tem de ser medido
por padrão, nunca importado de outro.**

## 1. Cenário-limite R0: reprodução do 10,99 antes de qualquer comparação

Reprodução exata do desenho da V2.1 §2.1 / `sim_dependencia.py` parte B:
4.000 caminhos × 3.000 min, seed 7, 1 decisão CALL/min, D = 15 min.

| lag k | ρ analítico (2/π)·arcsin((15−k)/15) | ρ empírico (esta missão) | V2.1 §2.1 | V2 §4.1.2 |
|---:|---:|---:|---:|---:|
| 1 | 0,7662 | 0,7663 | 0,7663 | 0,7663 |
| 2 | 0,6675 | 0,6674 | 0,6674 | 0,6674 |
| 3 | 0,5903 | 0,5902 | — | — |
| 5 | 0,4646 | 0,4647 | 0,4647 | 0,4647 |
| 10 | 0,2163 | 0,2161 | 0,2161 | 0,2161 |
| 14 | 0,0425 | 0,0418 | 0,0418 | 0,0418 |
| 15 | 0,0000 | −0,0006 | −0,0006 | −0,0006 |
| 30 | 0,0000 | 0,0011 | 0,0011 | 0,0011 |

Σρ_k = 4,9955; fator de inflação analítico **10,9911**; inflação empírica
n=150 → **10,60** (previsto finito 10,65), n=1500 → **10,74** (previsto 10,96);
`p_cond` empírico 0,4994; não-sobrepostas (1/15 min): corr lag-1 0,0010.

**Veredito da reprodução: o 10,99 está REPRODUZIDO até a 4ª casa decimal, e o
valor n=150 = 10,60 da V2.1 também (o valor 10,22 da V2 continua NÃO
reproduzido, como já registado na V2.1 §2.1).** A comparação da §4 parte
portanto de uma referência confirmada, não contestada.

## 2. Desenho comum e métricas

**Processo de preço sintético (todos os cenários, salvo R0).** Log-preço em
grade M1, 180 dias × 1.440 min/dia (mercado 24/7, cripto). Incremento por
minuto: `N(0, 1) + drift por minuto` (drift 0 no modelo base; componentes de
dia/semana/regime conforme o cenário). **Regra de sinal:** direção conforme o
cenário (CALL sempre, salvo indicação); **expiração D = 15 min**; desfecho
`Y = 1{dir · S > 0}`, `S` = soma dos 15 incrementos entrada → expiração.
**Payout q = 0,80 fixo** (apenas contexto: a métrica aqui é `n_efetivo`, não
EV). **Empates e = 0 por construção** (modelo contínuo, `P(S = 0) = 0`), como
no modelo base da V2.1. **Réplicas:** R = 400 períodos independentes de 180
dias por cenário; 5 trades/dia → n = 900 trades por réplica.

**Métricas (lag em TRADES, i.e., na ordem dos trades, não em minutos).**
- `ρ_k = Corr(Y_i, Y_{i+k})`, estimada por pooling das 400 réplicas
  (~360 mil pares por lag; SE ≈ 0,0017).
- **Fator de inflação da variância (correlograma):**
  `F(K) = 1 + 2·Σ_{k=1..K} (1 − k/n)·ρ_k`. Corte pré-registrado:
  `K_trunc` = primeiro lag a partir do qual `|ρ_k| < 2·SE` por 3 lags
  consecutivos. Reportam-se também F(30), F(50), F(100) e F(200) como
  sensibilidade ao corte — e a §3.7 mostra que o corte pré-registrado falha
  sob decaimento lento (lição metodológica, não erro escondido).
- **Divisor empírico (sem hipótese de truncamento):**
  `Var(Ȳ_r)` entre as 400 réplicas ÷ `p̄(1−p̄)/n`. É a medida direta de
  `Var(Ȳ)` e serve de checagem do divisor por correlograma. O **divisor
  reportado na tabela-resumo (§4) é o empírico**; o do correlograma é a
  decomposição que explica *de onde* vem a dependência.
- `n_efetivo` por trade bruto = 1/divisor. Calendário a 5 trades/dia:
  dias para `n_eff` = 1.000 e 2.551; `n_eff` de um forward de 12 meses
  (1.825 trades).

## 3. Cenários

### 3.1 (a) 5 operações/dia bem espaçadas

**Gerador.** Entradas fixas 00:00, 04:48, 09:36, 14:24, 19:12 (288 min de
intervalo; janelas de 15 min sem sobreposição). CALL sempre; drift zero.

| lag | 1 | 2 | 3 | 5 | 10 | 15 | 20 | 30 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| ρ_k | −0,0017 | −0,0002 | +0,0013 | −0,0000 | −0,0002 | −0,0025 | +0,0001 | −0,0033 |

Decaimento: nenhum — todos os lags indistinguíveis de zero (|ρ| ≤ 2·SE).
**F_trunc = 1,000 (K_trunc = 0); F(200) = 0,942; divisor empírico 0,961 ±
0,068.** (F(200) < 1 é ruído de soma de 200 lags: DP ≈ 2·√200·0,0017 ≈ 0,048.)

**Leitura:** sem sobreposição e sem drift, trades espaçados são independentes.
**Divisor ≈ 1,0: cada trade bruto vale um trade efetivo.**

### 3.2 (b) 5 operações/dia concentradas em 2h

**Gerador.** Entradas 10:00, 10:24, 10:48, 11:12, 11:36 (24 min de intervalo;
ainda sem sobreposição de janelas). CALL sempre; drift zero.

| lag | 1 | 2 | 3 | 5 | 10 | 15 | 20 | 30 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| ρ_k | +0,0003 | −0,0009 | −0,0009 | −0,0015 | −0,0012 | −0,0011 | −0,0031 | −0,0026 |

Decaimento: nenhum. **F_trunc = 1,000; divisor empírico 1,001 ± 0,071.**

**Leitura:** concentrar 5 trades em 2h **não cria dependência nenhuma** no
modelo base — o que importa é o espaçamento ser ≥ 15 min, não a janela do
dia em que os trades caem. (b) ≡ (a) sob passeio aleatório puro.

### 3.3 (b2) Sensibilidade de (b): 2h com drift local compartilhado

**Gerador.** Mesmos horários de (b), mas com drift local na janela 10:00–
12:00 de cada dia: `15·μ_loc ~ N(0, 1²)` por dia (condições intradiárias
compartilhadas pelos 5 trades). CALL sempre.

| lag | 1 | 2 | 3 | 5 | 10 | 15 | 20 | 30 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| ρ_k | +0,0316 | +0,0257 | +0,0153 | −0,0009 | +0,0004 | −0,0014 | +0,0020 | −0,0018 |

Decaimento: correlação só nos lags 1–3 (pares dentro do mesmo dia) e zero a
partir do lag 5 (pares de dias distintos). **F_trunc = 1,159 (K=4); F(200) =
1,123; divisor empírico 1,112 ± 0,079.**

**Leitura:** condições locais compartilhadas criam dependência real, mas
pequena para a magnitude simulada (drift de 15 min com DP = 1,0 ≈ 0,26·σ_15):
**divisor ≈ 1,1**. A concentração em poucas horas só pesa se as condições
daquelas horas forem compartilhadas — e mesmo assim pouco, nesta magnitude.

### 3.4 (c) Operações em rajadas (1–3 min de intervalo)

**Gerador.** 1 rajada/dia de 5 trades; início sorteado uniformemente no dia;
intervalos entre entradas ~ U{1, 2, 3} min (janelas fortemente sobrepostas).
CALL sempre; drift zero.

| lag | 1 | 2 | 3 | 5 | 10 | 15 | 20 | 30 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| ρ_k | +0,5404 | +0,3189 | +0,1681 | +0,0023 | −0,0026 | +0,0006 | −0,0014 | +0,0016 |

Decaimento: rápido e de curto alcance — ρ_1 = 0,54, ρ_2 = 0,32, ρ_3 = 0,17,
ρ_4 ≈ 0,07 (não tabulado: +0,0663), e **zero a partir do lag 5** (pares de
rajadas/dias distintos). **F_trunc = 3,183 (K=4); F(200) = 3,312; divisor
empírico 3,303 ± 0,234.**

**Checagem analítica (não só simulação).** A fórmula de sobreposição da V2.1
prevê cada lag: ρ(gap) = (2/π)·arcsin((15−gap)/15) dá 0,766 / 0,667 / 0,590
para gaps 1/2/3 min (média 0,674); fração de pares adjacentes dentro da
mesma rajada = 4/5 → ρ_1 ≈ 0,8 × 0,674 = **0,54** (observado 0,5404); ρ_2 ≈
0,6 × 0,53 = **0,32** (observado 0,3189); ρ_3 ≈ 0,4 × 0,44 = **0,18**
(observado 0,1681); Σρ ≈ 1,10 → F ≈ **3,2** (observado 3,18). A estrutura de
sobreposição explica a rajada inteira; não há dependência além dela.

**Leitura:** rajadas são o padrão de ~5/dia com maior dependência de curto
alcance — mas o divisor **≈ 3,3** continua 3,3× abaixo do 10,99, porque 4 em
cada 5 pares adjacentes estão na rajada e a rajada acaba: a correlação morre
no lag 5.

### 3.5 (c2) Sensibilidade de (c): rajada com intervalo fixo de 1 min

**Gerador.** Igual a (c), com intervalos sempre de 1 min (sobreposição máxima
dentro da rajada).

| lag | 1 | 2 | 3 | 5 | 10 | 15 | 20 | 30 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| ρ_k | +0,6135 | +0,4025 | +0,2374 | −0,0008 | +0,0006 | −0,0022 | +0,0037 | +0,0001 |

**F_trunc = 3,712 (K=4); F(200) = 3,708; divisor empírico 3,470 ± 0,246.**

**Leitura:** mesmo no pior caso de rajada (1 min entre entradas, 5 trades),
**divisor ≈ 3,5–3,7**. O teto da dependência de sobreposição para 5 trades/dia
em rajada única está aqui — ainda 3× abaixo do 10,99. Para o divisor se
aproximar de 10,99 seria preciso operar a cada minuto durante muitas horas
seguidas (o próprio R0), não 5 trades/dia em rajada.

### 3.6 (e) Dependência entre dias e entre semanas

**Gerador.** Entradas espaçadas como (a); CALL sempre. Drift com dois
componentes aninhados: por dia `15·μ_d ~ N(0, 1,5²)` e por semana `15·μ_w ~
N(0, 1,0²)` (o drift da semana é compartilhado pelos 7 dias; o do dia, pelos
5 trades do dia). Sem regimes, sem tendência sistemática.

| lag | 1 | 2 | 3 | 5 | 10 | 15 | 20 | 30 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| ρ_k | +0,0985 | +0,0788 | +0,0627 | +0,0275 | +0,0249 | +0,0188 | +0,0169 | +0,0074 |

Decaimento: lento e de longo alcance — ρ_1 = 0,099, ainda 0,025 no lag 10,
0,017 no lag 20, 0,007 no lag 30, e **zero só a partir do lag 35** (uma
semana = 35 trades). É o único cenário, além de (d), com cauda longa:
Σρ ≈ 0,74, dos quais ~0,29 vêm dos lags 1–4 (dia) e ~0,45 dos lags 5–34
(semana). **F_trunc = 2,485 (K=32); F(200) = 2,494; divisor empírico 2,467 ±
0,175.**

**Checagem analítica.** Modelo de componentes de variância (probit): para
pares no mesmo dia, Corr ≈ Var(Φ(a_d+a_w))/0,25 ≈ 0,114; para pares na mesma
semana em dias distintos, ≈ Var(Φ(a_w))/0,25 ≈ 0,040. Contando os pares
(1.800 no mesmo dia; ~13.375 na mesma semana em dias distintos) sobre
C(900,2) pares: divisor ≈ 1 + 2 × (1.800×0,114 + 13.375×0,040)/900 ≈ **2,64**
— próximo do simulado (2,47); a linearização probit superestima um pouco
porque Φ satura. A conta fecha: a dependência vem dos componentes
compartilhados, e a cauda longa é a semana.

**Leitura:** mesmo com trades perfeitamente espaçados (sem sobreposição),
drift compartilhado por dia e por semana gera **divisor ≈ 2,5** — maior que o
da rajada curta em termos de *alcance* (35 lags vs. 4), menor em *magnitude*.
Espaçar elimina a dependência de sobreposição, **não** a dependência de
componentes compartilhados. É a refutação empírica, neste modelo, da leitura
ingénua de "espaçar resolve" (V2.1 §2.1: válida só no modelo base sem drift).

### 3.7 (d) Regimes de mercado (tendência vs. range), com persistência

**Gerador.** Cadeia de Markov por dia (estados: range, tendência de alta,
tendência de baixa; P(ficar) = 0,85; duração média do regime ≈ 6,7 dias).
Drift do dia: `15·μ ~ N(0, 2²)` com o sinal do regime (0 em range). Direção
**trend-following**: CALL em tendência de alta, PUT em tendência de baixa; em
range, direção sorteada por dia e fixa dentro do dia. Entradas espaçadas
como (a).

| lag | 1 | 2 | 3 | 5 | 10 | 15 | 20 | 30 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| ρ_k | +0,0437 | +0,0387 | +0,0303 | +0,0151 | +0,0123 | +0,0092 | +0,0081 | +0,0031 |

Decaimento: geométrico lento (persistência de regime) — ρ ainda 0,012 no lag
10 e 0,003 no lag 30, com cauda fina até ~lag 100. **F(200) = 1,976; divisor
empírico 1,986 ± 0,141.**

**Atenção — o corte pré-registrado falha aqui.** F_trunc = 1,744 (K_trunc =
28): a regra "3 lags consecutivos abaixo de 2·SE" cortou a cauda no lag 28,
mas a cauda fina e longa (ρ ≈ 0,003–0,015 por lag até ~lag 100) ainda soma
~0,23 ao divisor. **Sob decaimento geométrico lento, o corte por
significância individual subestima o divisor; F(200) ≈ divisor empírico é o
número correto.** Lição para a V2.2 §2 (poder) e para qualquer medição futura:
o corte tem de ser justificado pelo decaimento, não por um limiar de
significância por lag — ou o divisor empírico (variância entre réplicas)
tem de acompanhar o correlograma como checagem obrigatória.

**Atenção — `p_médio` = 0,6024 neste cenário, por construção.** A estratégia
trend-following acerta mais que 50% no mundo sintético porque a direção é
alinhada com o drift do regime (o drift tem magnitude |N(0, 2)| e a direção
segue o seu sinal). Isso **não** é uma descoberta sobre estratégias reais: é
o mecanismo que cria a dependência — e é também por isso que a fórmula
`(2/π)·arcsin(ρ)` da V2.1 não se aplica aqui (`p_cond ≠ 0,5` exige bivariada
não-centrada, como a própria V2.1 §2.1 já advertia).

**Leitura:** com alinhamento ao regime, **divisor ≈ 2,0** — metade do da
rajada em magnitude, mas com alcance muito maior (a dependência atravessa
dias e semanas). O número que importa para o veredito operacional é o
divisor, não o alcance: 2,0.

### 3.8 (d2) Sensibilidade de (d): mesmos regimes, direção aleatória por trade

**Gerador.** Regimes e drifts idênticos a (d), mas direção sorteada
independentemente por trade (o sinal ignora o regime).

| lag | 1 | 2 | 3 | 5 | 10 | 15 | 20 | 30 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| ρ_k | +0,0004 | −0,0030 | −0,0014 | −0,0012 | +0,0004 | +0,0002 | +0,0002 | +0,0021 |

**F_trunc = 1,000; divisor empírico 0,966 ± 0,068.**

**Leitura — o achado mecanístico mais importante desta seção.** Os regimes
continuam lá, os drifts continuam lá — e a dependência **desaparece**. A
dependência de regime não é propriedade do mercado sozinho: ela só existe
quando o sinal **se alinha ao regime** (ou quando a direção persiste). Um
sinal que ignora o regime, com direção independente por trade, tem divisor
≈ 1,0 no mesmo mercado em que o trend-following tem divisor ≈ 2,0. Qualquer
afirmação sobre "dependência de regime" tem de especificar a estratégia.

## 4. Tabela-resumo e comparação com n/10,99

Divisor = empírico (variância entre réplicas); F_trunc e F(200) ao lado como
checagem. Razão = divisor / 10,99.

| Cenário | ρ_1 | ρ_5 | ρ_10 | F_trunc (K) | F(200) | **Divisor** | n_eff / trade bruto | Divisor ÷ 10,99 | 10,99… |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| R0 — 1 decisão/min (limite) | 0,766 | 0,465 | 0,216 | 10,99 (analítico) | — | **10,99** | 0,091 | 1,00 | **é exato** |
| (a) espaçadas | −0,002 | −0,000 | −0,000 | 1,00 (0) | 0,94 | **0,96** | 1,04 | 0,09 | superestima ~11× |
| (b) concentradas 2h | +0,000 | −0,002 | −0,001 | 1,00 (0) | 0,98 | **1,00** | 1,00 | 0,09 | superestima ~11× |
| (b2) 2h + drift local | +0,032 | −0,001 | +0,000 | 1,16 (4) | 1,12 | **1,11** | 0,90 | 0,10 | superestima ~10× |
| (c) rajadas 1–3 min | +0,540 | +0,002 | −0,003 | 3,18 (4) | 3,31 | **3,30** | 0,30 | 0,30 | superestima ~3,3× |
| (c2) rajadas 1 min | +0,614 | −0,001 | +0,001 | 3,71 (4) | 3,71 | **3,47** | 0,29 | 0,32 | superestima ~3,2× |
| (e) drift dia+semana | +0,099 | +0,028 | +0,025 | 2,49 (32) | 2,49 | **2,47** | 0,41 | 0,22 | superestima ~4,5× |
| (d) regimes trend-foll. | +0,044 | +0,015 | +0,012 | 1,74 (28)† | 1,98 | **1,99** | 0,50 | 0,18 | superestima ~5,5× |
| (d2) regimes, dir. aleatória | +0,000 | −0,001 | +0,000 | 1,00 (0) | 0,97 | **0,97** | 1,04 | 0,09 | superestima ~11× |

† F_trunc subestima em (d) pelo corte da cauda longa — ver §3.7. O divisor
correto é o empírico / F(200).

**Em quais padrões o 10,99 se aproxima, superestima ou subestima:**

- **Aproxima-se:** só do cenário-limite R0 (operação a cada minuto) — onde é
  exato por construção — e, por extensão, de qualquer padrão que opere a cada
  minuto durante muitas horas seguidas. Nenhum padrão de ~5/dia simulado
  chega perto dele.
- **Superestima (em todos os padrões de ~5/dia):** (a), (b) e (d2) por ~11×
  (divisor ≈ 1); (b2) por ~10×; (d) por ~5,5×; (e) por ~4,5×; (c)/(c2) por
  ~3,2–3,3×. Usar 10,99 num candidato de 5/dia subestima o `n_efetivo` por
  esse fator — é conservador no sentido errado: não protege de nada, apenas
  torna o critério inalcançável (ver §5).
- **Subestimaria (fora dos padrões simulados — advertência, não medição):**
  o 10,99 deixaria de ser conservador se o candidato operasse a cada minuto
  em janelas longas (R0), ou com rajadas mais densas/largas que (c2), ou com
  alinhamento de regime mais forte/longo que (d). O divisor não tem teto
  conhecido a priori: é propriedade do padrão. Por isso nenhum fator fixo —
  nem 10,99, nem 15, nem 3,5 — pode substituir a medição no padrão do
  candidato. A regra `n/15` da V2, aliás, superestima a dependência ainda
  mais que o 10,99 em todos os cenários aqui (15 vs. divisores 1,0–3,5).

## 5. Consequências para a V2.1 §2.4 (requisitos recalculados)

A V2.1 §2.4(B) concluiu que, a 5 trades/dia, o teste de EV operacional
exigiria **15,4 anos** para `n_eff` = 2.551 — usando o fator ×10,99. Com os
divisores por padrão desta seção, o calendário muda por fator 3,3×–11,4×:

| Padrão (5/dia) | Divisor | Dias p/ `n_eff`=1.000 (C-OP1) | Dias p/ `n_eff`=2.551 (poder C-OP3) | `n_eff` em 12 meses de forward |
|---|---:|---:|---:|---:|
| (a) espaçadas | 0,96 | **192 dias** | **490 dias (1,3 ano)** | **1.899** |
| (b) concentradas 2h | 1,00 | 200 dias | 510 dias (1,4 ano) | 1.824 |
| (b2) 2h + drift local | 1,11 | 222 dias | 567 dias (1,6 ano) | 1.641 |
| (c) rajadas 1–3 min | 3,30 | 661 dias (1,8 ano) | 1.685 dias (4,6 anos) | 553 |
| (c2) rajadas 1 min | 3,47 | 694 dias (1,9 ano) | 1.770 dias (4,8 anos) | 526 |
| (e) drift dia+semana | 2,47 | 493 dias (1,3 ano) | 1.259 dias (3,4 anos) | 740 |
| (d) regimes trend-foll. | 1,99 | 397 dias (1,1 ano) | 1.013 dias (2,8 anos) | 919 |
| V2.1 (×10,99, p/ comparação) | 10,99 | 2.198 dias (6,0 anos) | 5.621 dias (**15,4 anos**) | **166** |

**O que muda e o que não muda:**

- **Muda:** o veredito "SEM PODER-OPERACIONAL quase sempre" da V2.1 era
  artefato do fator 10,99 aplicado a 5/dia. Com o divisor do próprio padrão,
  um candidato espaçado atinge `n_eff` = 1.000 em ~200 dias e 2.551 em ~1,3
  ano; um candidato em rajadas, em ~1,8 e ~4,6 anos. O poder deixa de ser
  inalcançável por construção — passa a depender do padrão, que é exatamente
  o que o Atlas pediu para medir.
- **Não muda:** (i) o requisito continua a ser expresso em **observações
  efetivas** (`n_eff` ≥ 1.000 para C-OP1, ≥ 2.551 para o poder do C-OP3) —
  só o multiplicador bruto→efetivo é que é por padrão; (ii) 12 meses de
  forward a 5/dia em rajadas ainda dão `n_eff` ≈ 550, muito abaixo de 2.551
  — o veredito SEM PODER continua plausível para padrões de rajada, mas já
  não para padrões espaçados; (iii) nada disto é medição em dados reais:
  são números de modelo sintético (ver §6), e o divisor do candidato real
  tem de ser medido na sua própria sequência de trades.
- **Implicação para C-OP1/C-OP2:** o quadro de amostragem continua a
  precisar de declaração (V2.1 §2.4), e agora com um motivo a mais: o
  divisor da divergência (observação contínua 1/min) e o divisor dos trades
  do candidato (5/dia, padrão próprio) são números diferentes, medidos em
  sequências diferentes. Não há um único "fator de dependência do ORION".

## 6. Limitações (o que o modelo sintético não captura)

1. **Preço sintético gaussiano, i.i.d. por minuto (salvo os drifts
   declarados).** Não há volatilidade clustering (GARCH), saltos, caudas
   pesadas, microestrutura (bid-ask bounce, arredondamento de grade) nem
   sazonalidade intradiária de volatilidade. Volatilidade clustering, em
   particular, cria dependência entre desfechos mesmo sem sobreposição e sem
   drift — os divisores de (a)/(b) ≈ 1,0 valem no modelo base, não no mercado.
2. **Um único preço.** Não há divergência de corretora (V2.1 §1): os 4
   preços, `f_flip` e `α` não entram aqui. A divergência tem a sua própria
   estrutura de dependência (viradas correlacionadas entre apostas
   sobrepostas — V2.1 §1.4) e somaria ao divisor, não o substituiria.
3. **Empates e = 0, payout fixo q = 0,80.** Empates reais (preço de expiração
   igual ao strike, grade discreta) e payout variável por operação não foram
   modelados; afetam o EV e a variância por aposta, não a estrutura de
   correlação dos desfechos — mas a tradução divisor → poder do teste de EV
   (V2.2 §2, outro especialista) tem de os incluir.
4. **Regimes e drifts com magnitudes escolhidas pelo especialista, não
   medidas.** `15·μ_d ~ N(0, 1,5²)`, `15·μ_w ~ N(0, 1²)`, drift de tendência
   `|N(0, 2)|`, P(ficar) = 0,85, drift local `N(0, 1²)` — são ordens de
   grandeza plausíveis para demonstrar o mecanismo, não estimativas de BTC/ETH.
   Os divisores de (d)/(e)/(b2) escalam com essas magnitudes: drifts maiores
   ou regimes mais persistentes dão divisores maiores, sem teto a priori.
5. **Direção CALL sempre (salvo (d)/(d2)).** Estratégias reais alternam
   CALL/PUT com regras próprias; a persistência da direção é ela mesma uma
   fonte de dependência (ver (d2): direção independente por trade apaga a
   dependência de regime). O divisor do candidato real depende da sua regra
   de direção.
6. **Janela de 180 dias, 400 réplicas.** Os divisores empíricos têm erro de
   Monte Carlo de ±0,07–0,25 (SE reportada no CSV-resumo); a cauda de (d)
   além de 200 lags não foi somada (F(200) ≈ divisor empírico indica que o
   resíduo é pequeno, mas não foi demonstrado lag a lag).
7. **Sem latência, sem custos, sem seleção de sinais.** O estudo mede a
   dependência dos desfechos dada a sequência de entradas; não mede o que
   acontece quando a entrada depende do preço em tempo real (latência) ou
   quando o candidato só opera em condições selecionadas (a seleção pode
   concentrar os trades nos regimes de maior dependência).
8. **Os números são de modelo, não de mercado.** Nenhum divisor desta seção
   pode ser citado como "o divisor do ORION" ou "o divisor do BTC": são
   ordens de grandeza por padrão de operação, para decidir *como* medir — a
   medição no candidato real, com os seus trades e os seus regimes, continua
   por fazer (e é ela que alimenta C-OP1/C-OP3).

## 7. Reprodutibilidade (executado vs. analítico)

**Executado** (script, log e CSVs citados abaixo; seed mestra 7; Python 3.12.3,
numpy 2.5.5; `~/workspace/orion/.venv/bin/python`; 56,8 s):

- Comando:
  `~/workspace/orion/.venv/bin/python docs/v2.2/scripts/sim_amostra_cenarios.py > docs/v2.2/logs/sim_amostra_cenarios.log 2>&1`
- Script: `docs/v2.2/scripts/sim_amostra_cenarios.py` (seeds por cenário
  derivadas da mestra 7 via `SeedSequence(7).spawn(8)`; valores no log).
- Log: `docs/v2.2/logs/sim_amostra_cenarios.log`
- CSVs: `docs/v2.2/results/sim_amostra_cenarios_resumo.csv` (1 linha por
  cenário, com divisores, SEs e calendário),
  `docs/v2.2/results/sim_amostra_cenarios_correlograma.csv` (ρ_k, lags 1–200,
  por cenário),
  `docs/v2.2/results/sim_amostra_cenarios_referencia.csv` (R0, lags 1–30).

**Analítico** (derivado no texto, sem execução): a fórmula de sobreposição
ρ(gap) = (2/π)·arcsin((15−gap)/15) aplicada às rajadas (§3.4); o modelo de
componentes de variância probit para (e) (§3.6, divisor ≈ 2,64 vs. 2,47
simulado); a soma de pares para o divisor teórico de (e) (§3.6). Nenhum
número analítico é apresentado como reproduzido por simulação.

**Correção feita durante a execução (registada, não escondida).** A primeira
execução somava o correlograma só em lags amostrados (1, 2, 3, 5, 10, …) e
subestimou F em (d)/(e) (ex.: (e) F(50) = 2,03 vs. divisor empírico 2,47).
A causa foi identificada — lags intermédios omitidos da soma — e o script
passou a calcular **todos os lags inteiros 1–200**; após a correção,
F_trunc/F(200) e o divisor empírico concordam dentro do erro de Monte Carlo
em todos os cenários, salvo o corte de cauda de (d) (§3.7), que é uma
limitação do critério de corte, não do cálculo. Os CSVs e o log finais são
os da segunda execução.
