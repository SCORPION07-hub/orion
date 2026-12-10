# Adendo V2.2 — Seção 3: Reavaliação dos 15,4 anos

**Especialista 5 — TEMPO DE COLETA / REAVALIAÇÃO DOS 15,4 ANOS.**
Rascunho para integração pelo montador. Trabalho exclusivamente documental e
de cálculo reproduzível; nenhuma implementação, nenhum acesso ao holdout.
Base: V2.1 §2 (em especial §2.4B) e §9/Q5–Q6
(`docs/PROPOSTA_ORION_OPCOES_BINARIAS_V2.1.md`); rascunho do Especialista 1
(`docs/v2.2/drafts/sec1_amostra.md`); rascunho do Especialista 2
(`docs/v2.2/drafts/sec2_poder.md`). Responde ao pedido do Atlas (repassado
por Kauã em 09/12/2026): reavaliar os 15,4 anos — em que condições a
estimativa é correta, superestimada ou subestimada — e o que isso implica
para o veredito B6b "SEM PODER-OPERACIONAL quase sempre".

## Separação executado / analítico / hipótese

- **Executado (fonte primária, citado com origem):** divisores por padrão de
  operação a 5 trades/dia (Especialista 1, `sim_amostra_cenarios_resumo.csv`:
  (a) 0,961; (b) 1,001; (b2) 1,112; (c) 3,303; (c2) 3,470; (e) 2,467;
  (d) 1,986; (d2) 0,966; limite R0 10,99 reproduzido); `n_efetivo` por EV
  para poder 80%/90% (Especialista 2, `sim_poder_ev_nefetivo.csv` e
  `sim_poder_ev_por_pcond.csv`: EV +0,5% → 197.757; +1% → 49.418; +2% →
  12.343; +4% → 3.080; +4,4% → 2.544 analítico / 2.551 exato); poder em
  12 meses por padrão (Especialista 2, §5.2).
- **Analítico (derivado neste rascunho, sem execução nova de Monte Carlo):**
  todas as tabelas de tempo de coleta — aritmética `anos = n_eff × d /
  (f × 365)` sobre os números executados acima — e os fatores de
  sensibilidade (§5). Script, log e CSV em `docs/v2.2/scripts/
  calc_anos_v22.py`, `docs/v2.2/logs/calc_anos_v22.log`,
  `docs/v2.2/results/calc_anos_cenarios.csv` (90 linhas: 5 EVs × 6
  divisores × 3 frequências).
- **Hipótese (a medir, não fato):** que o divisor medido a 5 trades/dia
  valha a 1 ou 20 trades/dia (ver §6 — não foi medido); as distribuições
  de payout/empates do Especialista 2 (QADV, e=2%/5%); a estacionariedade
  de EV, `p_cond`, `q` e `e` ao longo de anos de coleta.

## 0. Resumo executivo — o veredito em uma frase

**Os 15,4 anos são a resposta correta a uma pergunta que o candidato real
não faz:** eles valem exatamente se o candidato operar a cada minuto
(divisor 10,99) com vantagem de EV=+4,4% — e, fora dessas duas hipóteses
juntas, o tempo real fica entre **1,3 e 4,8 anos** a 5 trades/dia para a
mesma vantagem (divisor medido por padrão, 0,96–3,47), ou **muito acima**
de 15,4 anos se a vantagem for menor que ~+2,5% (6,8 anos já com EV=+2%
e divisor ≈1; 27 anos com EV=+1%).

## 1. O que a V2.1 afirmou — e a decomposição das hipóteses por trás dos 15,4 anos

A V2.1 §2.4(B) calcula: poder 80% para detectar `p_cond = 58%` vs.
`p* = 55,56%` exige `n_eff = 2.551` apostas independentes (binomial exato,
verificado no `sim_dependencia.py`, secção C); com o fator de inflação do
modelo base (×10,99), isso são 28.038 brutas; a 5 trades/dia, **15,4 anos**
— e, em 12 meses de forward (1.825 trades, `n_eff ≈ 166`), poder próximo
do alfa. Recomputado neste rascunho (log `calc_anos_v22.log`):
`2.551 × 10,99 / (5 × 365) = 15,36 anos` (com o `n` analítico 2.544:
15,32 anos — o Especialista 2 registra 15,3 na sua §5). A conta fecha;
o que está em questão são as hipóteses que ela embute.

| # | Hipótese embutida nos 15,4 anos | Origem | Status após os itens 1 e 2 |
|---|---|---|---|
| H1 | Vantagem exigida EV = **+4,4%/aposta** (`p_cond` = 58%, `q` = 0,80 fixo, `e` = 0) | V2.1 §2.4(B) | É **uma** vantagem, não a vantagem. O `n_eff` escala com `1/EV²` (Esp. 2, §2.1): EV=+2% → 12.343; EV=+1% → 49.418; EV=+0,5% → 197.757. |
| H2 | Divisor de dependência **d = 10,99** (1 decisão/min, expiração 15 min) aplicado a um candidato de **5 trades/dia** | V2.1 §2.1 | **Falsa para 5/dia.** O 10,99 é exato para decisão contínua a cada minuto (Esp. 1, R0, reproduzido até a 4ª casa) e superestima a dependência em todos os padrões de 5/dia medidos: 3,2×–11,4× (Esp. 1, §4). |
| H3 | Frequência constante de **5 trades/dia, 365 dias/ano** | V2.1 §2.4(B) | Convenção de calendário (cripto 24/7). Se a operação for só em dias úteis (261 dias/ano), o tempo multiplica por **1,40** (§5). Se a frequência real for menor que 5/dia, o tempo cresce na proporção inversa. |
| H4 | Poder **80%**, teste **unilateral**, α = 5% | V2.1 §2.4(B); Esp. 2, §1.1 | Convenção mantida nas tabelas; poder 90% custa **+38%** de `n` (fator 1,385, Esp. 2, §2.1); bicaudal custa **+27%** (3.240 vs. 2.551, Esp. 2, §10.7). |
| H5 | Payout **fixo** `q` = 0,80, `Cov(p,q)` = 0, empates `e` = 0 | V2.1 §2.4(B) | Payout variável independente muda o `n` em ±0,3% (Esp. 2, §2.2 — irrelevante). **Cov(p,q) adversa é o que pesa:** a `p_cond` média fixa de 58%, `n_eff` vai de 2.544 a **3.406 (+34%)** (Esp. 2, §2.4). Empates a `p_cond` fixa: +2% (e=2%) a +5% (e=5%) no `n` (Esp. 2, §2.3). |
| H6 | Nenhuma dependência além da sobreposição de 15 min (sem regimes, sem drift compartilhado, sem divergência de corretora, sem volatilidade clustering) | Modelo base, V2.1 §2.1 | O modelo base é o **piso**, não o teto: regimes alinhados e drift dia/semana **somam** dependência mesmo sem sobreposição (Esp. 1, (d) d=1,99 e (e) d=2,47 com trades espaçados). Volatilidade clustering e divergência de corretora não foram modeladas em nenhum dos dois itens — o divisor real do candidato pode exceder o medido (§6). |
| H7 | EV, `p_cond`, `q`, `e` **constantes** ao longo de toda a coleta | Implícita | Hipótese de trabalho dos dois itens. Com regimes, o poder efetivo cai (a variância entre regimes soma-se à variância dentro — Esp. 2, §10.5). Coletar por 5–15 anos atravessa regimes que o teste agregado não distingue. |

**Leitura da decomposição:** os 15,4 anos são o produto de H1 × H2 × H3
(`2.551 × 10,99 / 1.825 por ano`). H1 e H2 são as duas alavancas que
decidem tudo — e H2 está demonstradamente errada para 5/dia, enquanto H1
é uma escolha de vantagem, não um fato sobre o candidato. Nenhuma das
duas pode ser lida como propriedade do mercado.

## 2. Tabelas de tempo de coleta por cenário

Fórmula (analítica): `anos = n_eff × d / (f × 365)`, com `n_eff` executado
do Especialista 2 (QFIX, `e` = 0) e `d` executado do Especialista 1.
Os divisores representativos são os **medidos**: d≈1 cobre (a) 0,96 /
(b) 1,00 / (d2) 0,97 (usa-se 1,00; o intervalo exato da §3 usa 0,961);
d≈2 é (d) regimes trend-following, 1,99; d≈2,5 é (e) drift dia+semana,
2,47; d≈3,5 é (c2) rajadas de 1 min, 3,47 (pior medido); d=10,99 é o
limite R0; d=15,00 é o conservador `n/15`. **Atenção de leitura:** os
divisores foram medidos a 5 trades/dia; as colunas de 1 e 20 trades/dia
usam-nos como **cenário** (parâmetro), não como medição — ver §6.

### 2.1 Tabela principal — 5 trades/dia, poder 80% (poder 90% entre parênteses)

| EV | `p_cond` (q=0,80) | `n_eff` 80% (90%) | d≈1 | d≈2 | d≈2,5 | d≈3,5 | d=10,99 | d=15 |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| +0,5% | 55,83% | 197.757 (273.890) | **108 a** (150 a) | 216 a (299 a) | 268 a (371 a) | 376 a (521 a) | 1.191 a (1.649 a) | 1.625 a |
| +1,0% | 56,11% | 49.418 (68.433) | **27 a** (38 a) | 54 a (75 a) | 67 a (93 a) | 94 a (130 a) | 298 a (412 a) | 406 a |
| +2,0% | 56,67% | 12.343 (17.087) | **6,8 a** (9,4 a) | 13,5 a (18,6 a) | 16,7 a (23,1 a) | 23,5 a (32,5 a) | 74 a (103 a) | 101 a |
| +4,0% | 57,78% | 3.080 (4.260) | **1,7 a** (2,3 a) | 3,4 a (4,7 a) | 4,2 a (5,8 a) | 5,9 a (8,1 a) | 18,5 a (25,7 a) | 25,3 a |
| **+4,4%** | **58,00%** | **2.544 (3.519)** | **1,4 a** (1,9 a) | **2,8 a** (3,8 a) | **3,4 a** (4,8 a) | **4,8 a** (6,7 a) | **15,3 a** (21,2 a) | **20,9 a** |

Fonte: `calc_anos_cenarios.csv`. Com o `n` exato 2.551 em vez do analítico
2.544, a linha de +4,4% fica 1,40 / 2,78 / 3,45 / 4,85 / 15,36 / 20,96
anos — diferença < 0,3%, irrelevante para qualquer conclusão.

### 2.2 Por frequência — EV=+4,4% e EV=+2,0% (poder 80%; poder 90% entre parênteses)

| EV | Divisor | 1 trade/dia | 5 trades/dia | 20 trades/dia |
|---|---|---:|---:|---:|
| +4,4% | d≈1 | 7,0 a (9,6 a) | **1,4 a** (1,9 a) | 0,35 a (0,48 a) |
| +4,4% | d≈2 | 13,9 a (19,2 a) | **2,8 a** (3,8 a) | 0,69 a (0,96 a) |
| +4,4% | d≈2,5 | 17,2 a (23,8 a) | **3,4 a** (4,8 a) | 0,86 a (1,2 a) |
| +4,4% | d≈3,5 | 24,2 a (33,5 a) | **4,8 a** (6,7 a) | 1,2 a (1,7 a) |
| +4,4% | d=10,99 | 76,6 a (106 a) | **15,3 a** (21,2 a) | 3,8 a (5,3 a) |
| +2,0% | d≈1 | 33,8 a (46,8 a) | **6,8 a** (9,4 a) | 1,7 a (2,3 a) |
| +2,0% | d≈2 | 67,3 a (93,2 a) | **13,5 a** (18,6 a) | 3,4 a (4,7 a) |
| +2,0% | d≈3,5 | 117 a (162 a) | **23,5 a** (32,5 a) | 5,9 a (8,1 a) |
| +2,0% | d=10,99 | 372 a (514 a) | **74 a** (103 a) | 18,6 a (25,7 a) |

Fonte: `calc_anos_cenarios.csv`. **Ler a coluna de 20/dia com a ressalva
da §6:** o divisor a 20/dia não foi medido. Vinte trades/dia espaçados
por 72 min ao longo de 24 h teriam d≈1 por construção (sem sobreposição);
concentrados em 2 h (1 a cada 6 min), o espaçamento cai para a faixa em
que o Especialista 2 deriva d=2,36 (5 min) a d=5,59 (2 min) pela fórmula
de correlação da V2.1 §2.1 (analítico, §9 dele) — ou seja, a coluna de
20/dia com d≈1 só vale se os 20 trades forem espaçados; se forem
concentrados, o divisor correto está entre 2,4 e 5,6 e o tempo real é
2,4×–5,6× o da coluna d≈1. A frequência ajuda **na proporção inversa
só se o espaçamento não colapsar**.

### 2.3 O que muda com cada alavanca (tudo mais constante, a 5/dia, EV=+4,4%)

- **Frequência de sinais maior:** 5 → 20/dia divide o tempo por 4
  (1,4 a → 0,35 a com d≈1) — **se** o divisor não subir com a
  concentração (ver §2.2). 5 → 1/dia multiplica por 5 (1,4 a → 7,0 a
  com d≈1; 15,3 a → 76,6 a com d=10,99).
- **Vantagem exigida maior:** EV +2% → +4,4% divide o tempo por ~4,9
  (6,8 a → 1,4 a com d≈1), porque `n_eff ∝ 1/EV²`. EV +4,4% → +8%
  (`p_cond` = 60%) divide por mais ~3,3 (`n_eff` = 767, Esp. 2, §3):
  1,4 a → 0,42 a com d≈1. A vantagem é a alavanca mais forte que
  existe — e a única que não depende de operar mais.
- **Dependência real menor que a do modelo de 1 minuto:** é exatamente
  a correção dos itens 1 e 2 — trocar d=10,99 pelo divisor do padrão
  divide o tempo por 10,99/d: **11,4×** (d=0,96), **5,5×** (d=1,99),
  **4,4×** (d=2,47), **3,2×** (d=3,47). É a maior correção single da
  V2.1, e ela sozinha tira os 15,4 anos do mapa.

## 3. Quando os 15,4 anos são corretos, superestimados ou subestimados

### 3.1 Corretos — as hipóteses que precisam ser verdadeiras ao mesmo tempo

Os 15,4 anos são corretos se **e somente se** (a menos de arredondamento)
valerem em conjunto: (i) a vantagem a detectar é EV=+4,4% (`p_cond`=58%,
`q`=0,80, `e`=0, `Cov(p,q)`=0); (ii) o divisor é 10,99 — isto é, o
candidato opera **a cada minuto** durante janelas longas (o cenário R0);
(iii) a frequência é 5/dia, 365 dias/ano; (iv) poder 80%, unilateral,
α=5%. Basta **uma** delas falhar para o número mudar — e (ii) falha por
construção para qualquer candidato de ~5/dia: nenhum padrão de 5/dia
medido chega perto de 10,99. Generalizando: 15,4 anos são exatos, a
5/dia e poder 80%, para a vantagem de equilíbrio EV\* da tabela abaixo
(analítico: `EV* = 4,4% × √(2.544 / n_eff*)`, `n_eff* = 15,4×5×365/d`):

| Divisor | `n_eff*` para 15,4 anos a 5/dia | EV\* em que 15,4 anos são exatos |
|---:|---:|---:|
| d≈1 | 28.105 | **EV\* = +1,32%** |
| d≈2 (1,99) | 14.123 | **EV\* = +1,87%** |
| d≈2,5 (2,47) | 11.379 | **EV\* = +2,08%** |
| d≈3,5 (3,47) | 8.099 | **EV\* = +2,47%** |
| d=10,99 | 2.557 | **EV\* = +4,39%** (≈ o caso V2.1) |
| d=15,00 | 1.874 | **EV\* = +5,13%** |

Leitura: com divisor ≈1, os 15,4 anos seriam a resposta certa **para
uma vantagem de +1,3%** — não para +4,4%. A V2.1 acertou o número para
a combinação errada de hipóteses.

### 3.2 Superestimados — e por quanto

| Condição (a 5/dia, EV=+4,4%, poder 80%) | Tempo real | Fator de superestimação |
|---|---|---:|
| Padrão espaçado (a), d=0,96 | **1,3 ano** (490 dias, Esp. 1, §5) | **11,4×** |
| Concentradas 2 h (b), d=1,00 | **1,4 ano** (510 dias) | **11,0×** |
| 2 h + drift local (b2), d=1,11 | **1,6 ano** (567 dias) | **9,9×** |
| Regimes trend-following (d), d=1,99 | **2,8 anos** (1.013 dias) | **5,5×** |
| Drift dia+semana (e), d=2,47 | **3,4 anos** (1.259 dias) | **4,4×** |
| Rajadas 1–3 min (c), d=3,30 | **4,6 anos** (1.685 dias) | **3,3×** |
| Rajadas 1 min (c2), d=3,47 | **4,8 anos** (1.770 dias) | **3,2×** |
| EV=+8% (`p_cond`=60%), d≈1 | **0,42 ano** (`n_eff`=767) | **37×** |
| Frequência 20/dia espaçados, EV=+4,4%, d≈1 | **0,35 ano** | **44×** (com a ressalva da §6) |

**Intervalo revisado (a resposta pedida): a 5 trades/dia, EV=+4,4%,
poder 80%, o tempo de coleta é de 1,3 a 4,8 anos conforme o padrão de
dependência** — mínimo (a) espaçadas, d=0,96 (1,34 ano com o `n` exato
2.551); máximo (c2) rajadas de 1 min, d=3,47 (4,85 anos). Com o `n`
analítico 2.544: 1,34–4,84 anos. O 15,4 anos está superestimado por
**3,2× a 11,4×** nesse caso.

### 3.3 Subestimados — e por quanto

| Condição | Tempo real | Fator de subestimação vs. 15,4 anos |
|---|---|---:|
| EV=+2,0% (d≈1, 5/dia) | **6,8 anos** — ainda abaixo de 15,4; ver abaixo | — (ainda superestimado) |
| EV=+1,0% (d≈1, 5/dia) | **27 anos** | **1,8×** |
| EV=+0,5% (d≈1, 5/dia) | **108 anos** | **7,0×** |
| EV=+1,0% (d≈3,5, 5/dia) | **94 anos** | **6,1×** |
| EV=+0,5% (d≈3,5, 5/dia) | **376 anos** | **24×** |
| Cov(p,q) adversa QADV (p̄=58%, `n_eff`=3.406), d=10,99, 5/dia | **20,5 anos** | **1,34×** |
| Cov(p,q) adversa, d≈1–3,5, 5/dia | **1,8–6,5 anos** (vs. 1,3–4,8 sem Cov) | **1,34×** sobre o intervalo revisado |
| Empates e=5% a `p_cond`=58% fixa (`n_eff`=2.678), d=10,99 | **16,1 anos** | **1,05×** |
| Frequência 1/dia (EV=+4,4%, d=10,99) | **76,6 anos** | **5,0×** |
| Poder 90% em vez de 80% (EV=+4,4%, d=10,99) | **21,2 anos** | **1,38×** |
| Poder 90%, intervalo revisado (d=0,96–3,47) | **1,9–6,7 anos** | **1,38×** sobre o intervalo |
| Teste bicaudal (EV=+4,4%, d=10,99) | **19,5 anos** (`n_eff`=3.240) | **1,27×** |
| Só dias úteis, 261 dias/ano (qualquer cenário) | ×**1,40** sobre o tempo | **1,40×** |
| Divisor real > 10,99 (rajadas mais densas que (c2), regime mais persistente que (d), volatilidade clustering, divergência de corretora — **não medido**) | Desconhecido, acima de 15,4 anos | Não quantificável — ver §6 |

**O ponto de viragem:** a 5/dia, os 15,4 anos passam de superestimados
a subestimados quando a vantagem cai abaixo de EV\* ≈ **+1,3%** (d≈1)
a **+2,5%** (d≈3,5) — tabela da §3.1. Abaixo disso, nem o divisor
corrigido salva o prazo: EV=+1% exige 27–94 anos a 5/dia em qualquer
padrão medido, e EV=+0,5% exige 108–376 anos. A conclusão da V2.1
("inalcançável") estava errada no **mecanismo** (culpava o divisor) e
certa no **espírito** para vantagens pequenas: para EV≤2%, o veredito
de 12 meses continua sendo SEM PODER em qualquer padrão (§4).

## 4. O que isso implica para o veredito B6b "SEM PODER-OPERACIONAL quase sempre"

A V2.1 §2.4(B) conclui: "com a frequência plausível de sinais do
candidato, o veredito operacional B6b será quase sempre
SEM PODER-OPERACIONAL, não aprovação ou reprovação". A frase tem duas
leituras — e elas têm destinos diferentes:

- **Leitura estrutural ("nunca haverá poder") — CAI.** O "quase sempre"
  era artefato do fator 10,99 aplicado a 5/dia. Com o divisor do próprio
  padrão, um candidato espaçado com EV≈+4,4% atinge poder 80% em ~1,3
  ano e já tem poder **0,69** em 12 meses (Esp. 2, §5.2); um candidato
  em rajadas, poder 0,30–0,31 em 12 meses e 0,80 em 4,6–4,8 anos. O
  poder deixa de ser inalcançável por construção e passa a ser uma
  questão de **calendário e padrão** — mensurável, não estrutural.
- **Leitura de 12 meses ("no forward de 12 meses, o veredito esperado é
  SEM PODER") — MANTÉM-SE, com qualificações por padrão e por EV.**
  Poder em 12 meses a 5/dia, EV=+4,4% (Esp. 2, §5.2, calculado sobre
  os `n_eff` do Esp. 1): (a) 0,69; (b) 0,68; (b2) 0,64; (d) 0,44;
  (e) 0,38; (c) 0,31; (c2) 0,30; V2.1 (d=10,99) 0,15. Para EV=+2,0%:
  poder 0,13–0,25 em qualquer padrão; para EV=+8,0% (`p_cond`=60%):
  0,30 com d=10,99 (Esp. 2, §4). Ou seja: **em 12 meses, SEM PODER é
  o veredito esperado para EV≤2% em qualquer padrão, e para padrões de
  rajada mesmo com EV≈+4,4% — mas não para um candidato espaçado com
  EV≈+4,4%, que chega a 0,69 e cruza 0,80 em ~1,3 ano.**

| Cenário (12 meses de forward, 5/dia) | Poder (EV=+4,4%) | Poder (EV=+2%) | B6b se mantém? |
|---|---|---|---|
| Espaçadas (a)/(b), d≈1 | 0,68–0,69 | 0,13–0,25 | **Não** para EV≈4,4% (poder atingível em ~1,3 a); **sim** para EV≤2% |
| 2 h + drift (b2), d=1,11 | 0,64 | ~0,2 | **Não** para EV≈4,4% (~1,6 a); **sim** para EV≤2% |
| Regimes (d), d=1,99 | 0,44 | ~0,15–0,2 | **Parcial**: 2,8 anos para poder 80% — SEM PODER em 12 meses, mas não "quase sempre" |
| Drift dia+semana (e), d=2,47 | 0,38 | ~0,15 | **Parcial**: 3,4 anos — idem |
| Rajadas (c)/(c2), d=3,3–3,5 | 0,30–0,31 | ~0,13 | **Sim** em 12 meses (4,6–4,8 anos para poder 80%) |
| V2.1 (d=10,99) | 0,15 | — | Era o caso que gerou o "quase sempre" — **não se aplica a 5/dia** |

**Consequência para a especificação:** o status SEM PODER-OPERACIONAL
deve ser declarado **por padrão e por EV declarada** (Esp. 2, D2.3),
com o prazo para poder 80% ao lado — "SEM PODER em 12 meses; poder 80%
em ~1,3 ano neste padrão" é informação; "SEM PODER quase sempre" sem
qualificação é desinformação. O C-OP1 (`n_eff` ≥ 1.000) tem o mesmo
perfil: a 5/dia, 192 dias (a) a 694 dias (c2) — alcançável em < 2 anos
em qualquer padrão medido (Esp. 1, §5), contra 6,0 anos com d=10,99.

**Decisão de escopo que fica para Kauã/Atlas (não tomada aqui):** com
os números acima na mesa, as quatro vias da V2.1 §9/Q6 continuam
abertas, mas com os preços corrigidos — (i) **aceitar o veredito**
SEM PODER como resultado normal do forward de 12 meses (ele continua
sendo o esperado para EV≤2% e para rajadas); (ii) **aumentar a
frequência** (20/dia espaçados dividem o tempo por 4 — mas só se o
divisor for medido no novo padrão, §6); (iii) **exigir vantagem maior**
(a alavanca mais forte: EV +2% → +4,4% divide o tempo por ~4,9; mas
exigir +4,4% de um candidato real é uma escolha de escopo, não um
fato); (iv) **mudar o critério** (ex.: veredito por subamostra espaçada
descartando 14/15 das apostas, V2 §4.5 plano B3(ii), ou aceitar
SEM PODER com prazo declarado em vez de veredito binário). Nenhuma
destas vias pode ser escolhida silenciosamente — e nenhuma é
recomendada por este rascunho, que só entrega os preços.

## 5. Intervalos revisados (resumo)

| Caso | Intervalo revisado | Intervalo da V2.1 (para comparação) |
|---|---|---|
| Tempo de coleta, 5/dia, EV=+4,4%, poder 80% | **1,3–4,8 anos** (d=0,96–3,47) | 15,4 anos (d=10,99) |
| Idem, poder 90% | **1,9–6,7 anos** | 21,2 anos |
| Idem, com Cov(p,q) adversa QADV | **1,8–6,5 anos** | 20,5 anos |
| Idem, EV=+2,0%, poder 80% | **6,8–23,5 anos** | 74 anos |
| Idem, EV=+1,0%, poder 80% | **27–94 anos** | 298 anos |
| Idem, EV=+0,5%, poder 80% | **108–376 anos** | 1.191 anos |
| C-OP1 (`n_eff`=1.000), 5/dia | **192–694 dias** (0,5–1,9 ano) | 6,0 anos |
| `n_eff` em 12 meses de forward, 5/dia | **526–1.899** (vs. 166 na V2.1) | 166 |

**Frase de bolso:** a 5 trades/dia, o tempo para poder 80% é
**`n_eff(EV) × d / 1.825` anos** — com `n_eff` da grade do Especialista 2
e `d` do padrão do candidato. Para a vantagem do caso V2.1 (+4,4%):
**1,3–4,8 anos**. Para vantagens realistas menores (+1–2%): **7–94
anos** — aí sim, inalcançável no prazo de um forward.

## 6. Limitações (o que estes números não provam)

1. **Divisores medidos só a 5 trades/dia, em modelo sintético.** As
   colunas de 1 e 20 trades/dia da §2.2 são **extrapolações analíticas**:
   o divisor a 1/dia ou 20/dia não foi medido por ninguém. A 1/dia, a
   sobreposição some, mas o mecanismo de (e) — drift compartilhado por
   semana — atravessa dias e pode deixar d > 1 mesmo com 1 trade/dia
   (não quantificado). A 20/dia, tudo depende do espaçamento (§2.2).
   Nenhum número desta seção pode ser citado como "o tempo do ORION".
2. **Modelo sintético gaussiano, i.i.d. por minuto (salvo os drifts
   declarados).** Sem volatilidade clustering, saltos, caudas pesadas,
   microestrutura ou sazonalidade intradiária (Esp. 1, §6.1). Volatilidade
   clustering cria dependência entre desfechos mesmo sem sobreposição e
   sem drift — os divisores de (a)/(b) ≈ 1,0 valem no modelo base, não
   no mercado. O divisor real do candidato pode exceder 3,47 — e, em
   princípio, exceder 10,99.
3. **Um único preço; sem divergência de corretora.** A divergência tem
   a sua própria estrutura de dependência (viradas correlacionadas —
   V2.1 §1.4) e **soma** ao divisor, não o substitui. O tempo de coleta
   para o veredito **operacional** (B6b, com P2/P4) é maior que o tempo
   para o veredito em referência — sem medição de `f_flip`/`α`, não há
   número.
4. **Empates e payout hipotéticos.** QADV (κ=±0,6) e e=2%/5% são
   hipóteses declaradas do Especialista 2, não medições. A covariância
   real pode ser maior, menor ou de outro sinal — e o tempo move-se
   com ela (§3.3).
5. **Estacionariedade ao longo de anos.** Coletar por 1,3–4,8 anos (ou
   27–94) atravessa regimes; o teste agregado superestima o poder se a
   EV variar por regime (Esp. 2, §10.5). O C-OP2 exige `n_eff` por
   regime justamente por isso — e o tempo por regime é maior que o
   tempo agregado.
6. **Poder 80% é convenção, não lei.** Poder 90% custa +38%; bicaudal,
   +27%; os dois juntos, +76% (`1,385 × 1,27 = 1,76`). Se o Atlas
   exigir poder 90% bicaudal, o intervalo de +4,4% passa a **2,4–8,5
   anos** (analítico: 1,34×1,76=2,36 a 4,85×1,76=8,54).
7. **`n_eff` pequeno e discretização.** A aproximação normal do
   Especialista 2 tem erro < 0,3% na âncora, mas cresce para `n_eff`
   pequeno e EV muito pequena (Esp. 2, §10.1); os valores de
   `n_eff` > 10.000 são analíticos, não executados por Monte Carlo
   (Esp. 2, §6).
8. **Calendário de 365 dias/ano.** Vale para cripto 24/7. Operação só
   em sessões ou dias úteis multiplica todos os tempos por ~1,40.

## 7. Decisões recomendadas e alterações na V2/V2.1

**D3.1 — O "15,4 anos" deixa de ser citado como fato sobre o candidato.**
Toda menção passa a trazer as hipóteses (H1–H7, §1) e o intervalo por
padrão (§5). A V2.1 §2.4(B) é corrigida: o tempo para poder 80% a
5/dia, EV=+4,4%, é **1,3–4,8 anos** (divisor do padrão), não 15,4 anos.

**D3.2 — O piso de poder do C-OP3 passa a ser expresso por EV e por
padrão.** Adotar a grade da §2.1 (EV × divisor → anos) na interface do
C-OP3 (V2.1 §2.4B, D2.1 do Esp. 2): sem EV declarada e sem divisor
medido no padrão do candidato, não há prazo definível — e o status é
SEM PODER-OPERACIONAL **com o prazo para poder 80% declarado ao lado**.

**D3.3 — O veredito B6b "SEM PODER quase sempre" é reescrito por padrão
e por EV** (§4): mantém-se como veredito esperado de 12 meses para
EV≤2% em qualquer padrão e para rajadas com EV≈4,4%; cai como
afirmação estrutural para padrões espaçados com EV≈4,4%.

**D3.4 — Frequência e vantagem são decisões de escopo, não de cálculo.**
Qualquer via (aceitar o veredito / aumentar frequência / exigir vantagem
maior / mudar o critério — V2.1 §9/Q6) exige decisão explícita de
Kauã/Atlas com os preços da §2–§3 na mesa, e qualquer aumento de
frequência exige **nova medição do divisor no novo padrão** antes de
recalcular o prazo.

## Apêndice A — Reprodutibilidade

- Script: `docs/v2.2/scripts/calc_anos_v22.py` (cálculo analítico sobre
  CSVs executados; nenhum sorteio; seed mestra 7 registada por convenção).
  Log: `docs/v2.2/logs/calc_anos_v22.log`.
  Comando: `~/workspace/orion/.venv/bin/python
  docs/v2.2/scripts/calc_anos_v22.py > docs/v2.2/logs/calc_anos_v22.log 2>&1`
  (a partir de `~/workspace/orion`).
- Ambiente: Python 3.12.3, numpy 2.5.5. HEAD 104bc33; B0 não autorizada;
  nenhum arquivo existente alterado; nenhum commit; nenhum acesso ao
  holdout.
- CSV: `docs/v2.2/results/calc_anos_cenarios.csv` (90 linhas: 5 EVs × 6
  divisores × 3 frequências; colunas EV, `p_cond`, `n_eff` 80%/90%,
  divisor, trades/dia, anos 80%/90%).
- Verificações no log: V2.1 reproduzida (15,36 anos com `n` exato 2.551;
  15,32 com 2.544); intervalo 1,34–4,85 anos confere com a §5 do Esp. 1
  (490–1.770 dias); EV\* de equilíbrio por divisor; fatores de
  sensibilidade (QADV 1,339; empates e=5% 1,053; poder 90% 1,384;
  bicaudal 1,270; dias úteis 1,398).

## Apêndice B — Fórmulas de referência

```
anos = n_eff(EV, poder) x d(padrao) / (f x 365)
n_eff(80%) ~ ((1,6449.sigma0 + 0,8416.sigma1) / EV)^2   [Esp. 2, §1.2]
EV* (15,4 anos exatos, 5/dia) = 4,4% x sqrt(2.544 / n_eff*),  n_eff* = 15,4 x 5 x 365 / d
fator poder 90% = 1,385 ; fator bicaudal = 1,270 ; fator dias uteis = 365/261 = 1,40
fator QADV (p=58%) = 3.406/2.544 = 1,339 ; fator empates e=5% (p fixa) = 2.678/2.544 = 1,053
```
