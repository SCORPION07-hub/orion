# Adendo V2.1 — Seção 4: Reexecução independente das simulações

**Especialista 4 — REEXECUÇÃO INDEPENDENTE DAS SIMULAÇÕES.**
Rascunho para integração pelo montador. Simulações **executadas por mim nesta
missão**, com seeds, versões e comandos registrados. Nenhuma implementação no
sistema de produção, nenhum acesso ao holdout, nenhum dado real (séries
sintéticas).

## 4.1 Os scripts originais não existem — declaração

Busca executada em 09/12/2026 em `docs/` e em todo o repositório (excluído
`.venv`): **não existe `sim_dependencia.py` nem `sim_cobertura_piloto.py`** em
lugar nenhum. A V2 §4 afirma que "todos os números citados como 'medidos' nesta
seção vêm desses dois scripts", e o Apêndice da V2 registra honestamente que o
montador **não** os re-executou. Consequência: até esta missão, correlações,
cobertura do piloto e resultados de Monte Carlo da V2 §4 eram números
**reportados, não reproduzidos**. Os scripts desta seção são **recriações** a
partir das fórmulas e do desenho escrito da V2 §4/§4.4 — o que foi reproduzido
(fórmulas, desenho, parâmetros) está identificado abaixo; o que foi reconstruído
(código, sementes, escolhas de implementação) também.

Scripts (material de análise do adendo, não código de produção):
`docs/v2.1/scripts/sim_dependencia.py` e `docs/v2.1/scripts/sim_cobertura_piloto.py`.
Ambiente: Python 3.12.3, numpy 2.5.5, `~/workspace/orion/.venv/bin/python`.
Comandos:
`python docs/v2.1/scripts/sim_dependencia.py` (4,3 s) e
`python docs/v2.1/scripts/sim_cobertura_piloto.py` (29,4 s).
Logs: `docs/v2.1/logs/sim_dependencia.log`, `docs/v2.1/logs/sim_cobertura_piloto.log`.
Resultados brutos: `docs/v2.1/results/sim_dependencia_*.csv`,
`docs/v2.1/results/sim_cobertura_piloto*.csv`. Seed mestra: **7** (mesma
convenção do spot).

## 4.2 Recálculo independente das fórmulas analíticas da V2 §4

| Afirmação da V2 | Verificação | Resultado |
|---|---|---|
| Corr. lag-1 `= (2/π)·arcsin(14/15) = 0,766` | Recálculo analítico + Monte Carlo (4.000 caminhos × 3.000 min) | **Confere.** Analítico 0,7662; empírico **0,7663** (V2: 0,7663) |
| Correlações lag 2/5/10/14 | Idem | **Conferem até a 4ª casa:** 0,6674 / 0,4647 / 0,2161 / 0,0418 (idênticas às da V2) |
| Corr. lag 15 e 30 = 0 | Idem | Confere: −0,0006 e 0,0011 (V2: idênticos) |
| `p_cond` empírico = 0,4994 | Idem | **Confere exatamente: 0,4994** |
| `Σρ_k = 4,996`, fator 10,99, `n_eff = n/11` (D=15) | Soma exata | **Confere:** `Σρ_k = 4,9955`, fator **10,9911** |
| Tabela D=5/10/30/60 (3,78 / 7,38 / 21,87 / 43,65) | Soma exata | **Confere integralmente** (3,7803 / 7,3755 / 21,8676 / 43,6522) |
| Inflação da variância n=150 → 10,22; n=1500 → 10,73 | Monte Carlo (janelas de n apostas) | **Parcial:** n=1500 → **10,74** (confere); n=150 → **10,60** (previsto finito 10,65) vs. **10,22** da V2 — **divergência de 0,38, não reproduzida**. Provável diferença de janelamento/semente do piloto original; não altera nenhuma conclusão, mas o valor 10,22 não deve ser citado como reproduzido |
| Apostas não-sobrepostas: corr. lag-1 ≈ 0 | Monte Carlo (1/15 min) | Confere: 0,0010 |
| Poder exato: n = 2.551 (58% vs. 55,56%, poder 80%, alfa 5% unil.) | Binomial exato (via `lgamma`) | **Confere:** n=2.551 → poder **0,8012** (n=2.543 → 0,7943, abaixo de 80%) |
| Poder bicaudal: n ≈ 3.240 | Idem | Confere: n=3.240 → poder 0,8006 |
| `n_bruto` = 28.038 (base) / 38.265 (cons.) | 2.551 × 10,99 / × 15 | Confere: 28.038 / 38.265 |
| Wilson 80/1.000 → 6,47%–9,85% | Recálculo | **Confere** |
| Wilson 9/110 → 4,36%–14,82% | Recálculo | **Confere** (valor do montador no Apêndice da V2) |

**Resumo do §4.2: as fórmulas analíticas da V2 §4 estão corretas; o Monte Carlo
de correlações reproduz os números da V2 até a 4ª casa decimal (inclusive
`p_cond` = 0,4994). A única divergência analítica é o valor n=150 da inflação
(10,60 aqui vs. 10,22 na V2).**

## 4.3 Estudo de cobertura — versão executada (REDUZIDA E DECLARADA)

O estudo completo do §4.4 da V2 (R = 1.000 por cenário e método, 12 meses por
réplica, 9 cenários, ~10 métodos, 10.000 resamples) não foi executado aqui: o
custo dominante é o bootstrap por réplica, e o tempo desta missão não comporta
a versão completa com 12 meses. **O que segue é uma versão reduzida declarada —
não o estudo completo — e não deve ser apresentada como tal.**

| Parâmetro | V2 §4.4 (completo) | Executado aqui |
|---|---|---|
| Réplicas R | ≥ 1.000 (2.000 em S3) | **500** (erro padrão da cobertura 1,34 pp; do FP 0,97 pp) |
| Horizonte T por réplica | 12 meses (525.600 min) | **30 dias (43.200 min)**, como o piloto §4.3 |
| Cenários | S0–S8 (9) | **S0, S2, S3, S4, S7 (5)** — faltam S1 (payout variável), S5 (seleção AR(1)), S6 (GARCH+regime), S8 (empates por tick) |
| Métodos | (a)–(j) (~10) | **5:** Wilson ingênuo, Wilson/subamostra não-sobreposta, BB dia, BB 6h, BB semana |
| Resamples bootstrap | ≥ 10.000 | **2.000** (como o piloto) |
| Estatística / IC | EV por aposta, IC 90% | Idem (percentil 5/95 por blocos de entrada) |

Geradores (V2 §4.4.1): passeio aleatório por minuto, `σ = 1`, CALL a cada minuto,
expiração 15 min, payout fixo `q = 0,80`. S0: `μ = 0` (p=0,5; EV=−0,10). S2:
`μ` tal que p=0,58 (EV=+0,044). S3: `μ` tal que p=p*=0,5556 (EV=0 — o caso
limiar). S4: drift Markov ±0,10, duração média 4 h. S7: drift Markov ±0,10,
duração média 5 dias.

### 4.3.1 Resultados: cobertura empírica do IC 90% e falso positivo

| Cenário | Método | Cobertura | FP (`IC_inf(EV) > 0`) | Largura média (EV) |
|---|---|---:|---:|---:|
| S0 (nulo) | Wilson ingênuo | **0,374** | 0,000 | 0,0142 |
| S0 | Wilson/subamostra (1/15) | 0,914 | 0,000 | 0,0551 |
| S0 | BB dia (30 blocos) | 0,908 | 0,000 | 0,0461 |
| S0 | BB 6h (120 blocos) | 0,908 | 0,000 | 0,0467 |
| S0 | BB semana (5 blocos) | 0,782 | 0,000 | 0,0399 |
| S2 (vantagem) | Wilson ingênuo | 0,392 | (poder) 0,994 | 0,0141 |
| S2 | Wilson/subamostra | 0,898 | 0,840 | 0,0544 |
| S2 | BB dia | 0,878 | 0,932 | 0,0453 |
| S2 | BB 6h | 0,892 | 0,936 | 0,0458 |
| S2 | BB semana | 0,788 | 0,928 | 0,0396 |
| S3 (limiar EV=0) | Wilson ingênuo | 0,394 | **0,272** | 0,0142 |
| S3 | Wilson/subamostra | 0,908 | **0,038** | 0,0548 |
| S3 | BB dia | 0,888 | **0,066** | 0,0459 |
| S3 | BB 6h | 0,908 | **0,050** | 0,0463 |
| S3 | BB semana | 0,824 | **0,084** | 0,0416 |
| S4 (regime 4h) | Wilson ingênuo | 0,238 | 0,000 | 0,0142 |
| S4 | Wilson/subamostra | 0,726 | 0,000 | 0,0551 |
| S4 | BB dia | 0,876 | 0,000 | 0,0753 |
| S4 | BB 6h | 0,864 | 0,000 | 0,0702 |
| S4 | BB semana | 0,802 | 0,000 | 0,0676 |
| S7 (regime 5d) | Wilson ingênuo | 0,042 | **0,162** | 0,0141 |
| S7 | Wilson/subamostra | 0,196 | **0,120** | 0,0548 |
| S7 | BB dia | 0,516 | 0,060 | 0,1446 |
| S7 | BB 6h | 0,320 | 0,088 | 0,0855 |
| S7 | BB semana | 0,694 | 0,038 | 0,2406 |

### 4.3.2 O que reproduz o piloto da V2 — e o que não reproduz

**Reproduzido:** (i) Wilson ingênuo em S0: cobertura **0,374** (V2 §4.3: 0,375)
— o IC ingênuo é destruído pela dependência, como previsto; (ii) **todas as
larguras**: Wilson 0,0142 em EV = 0,0079 em `p_cond` × 1,8 (V2: 0,0079);
subamostra 0,0551 = 0,0306 × 1,8 (V2: 0,0306); BB dia 0,0461 = 0,0256 × 1,8
(V2: 0,0256); BB 6h 0,0467 = 0,0260 × 1,8 (V2: 0,0260) — **as larguras do
piloto reproduzem-se exatamente** (a menos da conversão EV ↔ `p_cond`);
(iii) subamostra e BB 6h recuperam a cobertura nominal em S0 (0,914 / 0,908 vs.
V2: 0,895 / 0,890 — dentro de ~1 erro padrão do piloto, R=200).

**NÃO reproduzido:** a cobertura do **BB dia em S0: 0,908 aqui vs. 0,855 na V2**
— diferença de 5,3 pp, ou ~4 erros padrão do meu R=500 (1,34 pp) e ~2,5 do
piloto (2,1 pp). Com as larguras idênticas (0,0461 vs. 0,0256×1,8), a diferença
está na **implementação do bootstrap** (a V2 não registra se reamostrava blocos
com reposição de (soma, contagem), se usava percentil simples ou BCa, nem a
semente) ou no próprio piloto original. **Conclusão honesta: o número 0,855 do
piloto da V2 para o BB dia não foi reproduzido e não pode ser citado como
evidência — nem a favor nem contra o método.** O mesmo vale, por extensão, para
todos os números de cobertura do piloto: as larguras reproduzem, as coberturas
só parcialmente. O estudo completo (§4.4) é indispensável — e é ele, não o
piloto, que decidirá o método.

**Leituras que a versão reduzida já sustenta:**
- A subamostra não-sobreposta corrige a **sobreposição**, não o **regime**:
  S0 0,914 e S3 0,908, mas S4 0,726 e S7 0,196. Ela é limite inferior de
  incerteza, nunca método decisório único.
- O BB dia e o BB 6h passam na faixa [87%, 93%] em S0–S3 (0,878–0,914), mas o
  BB 6h fica em 0,864 em S4 (abaixo de 87% por 0,6 pp — dentro do erro, R=500)
  e ambos falham em S7 — como a V2 prevê ("o método deve falhar aqui").
- Em S7 **nenhum** método passa (melhor: BB semana, 0,694, com largura 0,2406 —
  17× a largura ingênua): regimes de 5 dias exigem blocos maiores que o dia e
  mais meses de forward. É o resultado que o plano B1 do §4.5 existe para tratar.
- **FP em S0/S4 é ~0 para todos os métodos porque `EV_verdadeira = −0,10` está
  longe de zero** (a 7 desvios-padrão da média): S0/S4 medem cobertura, não
  aprovação. O cenário que mede falso positivo de aprovação é **S3 (EV=0)** —
  e é nele que o Wilson ingênuo mostra FP **0,272** (5,4× o alfa nominal) contra
  0,038–0,084 dos métodos dependência-cientes. **Correção de desenho para o
  estudo completo: reportar a FP por cenário e julgar o método pela FP em S3
  (e S1), não pela FP agregada — e incluir variantes de S4/S7 com EV=0
  (drift centrado no limiar) para medir FP sob regime.**
- Poder em S2: subamostra 0,840; BB dia 0,932; BB 6h 0,936 — os métodos de bloco
  não compram cobertura com perda relevante de poder.

## 4.4 O limite de falso positivo de 7,5% — justificação ou substituição

A V2 §4.4.5 aprova o método decisório se a taxa empírica de falsos positivos for
**≤ 7,5%** (1,5× o alfa nominal de 5%). O Atlas questiona: por que aceitar 7,5%
quando o alfa é 5%? A análise abaixo mostra que o problema do critério da V2 não
é o número 7,5% — é **aplicá-lo à estimativa pontual**.

**O critério pontual é frouxo na fronteira.** Com R réplicas, a taxa empírica
`F̂P` tem erro padrão `√(0,05·0,95/R)` sob FP verdadeira de 5%. A probabilidade
de um método com FP verdadeira **7,5%** passar no critério pontual
(`F̂P ≤ 7,5%`) é:

| R | P(passar \| FP verdadeira 5%) | P(passar \| FP verdadeira 7,5%) |
|---:|---:|---:|
| 200 (piloto) | 0,956 | 0,568 |
| 500 | 0,992 | 0,510 |
| 1.000 | ~1,000 | **0,531** |
| 2.000 | ~1,000 | 0,522 |

Um método com FP verdadeira de 7,5% — 50% acima do nominal — passa no critério
da V2 em **~53% dos estudos**, qualquer que seja R: o critério pontual não
distingue 5% de 7,5% nem com R infinito (a fronteira é o próprio limiar). O
número de réplicas necessário para distinguir 5% de 7,5% com poder 80% a alfa
5% (unilateral, aproximação normal) é **R ≈ 539** — mas "distinguir" exige um
teste, não um limiar pontual.

**Critério proposto (substitui o pontual, preserva o número 7,5%):** exigir que o
**limite superior do IC 95% (Wilson) da taxa empírica de falso positivo seja
≤ 7,5%**. Características operacionais (calculadas exatamente, binomial):

| R | P(passar \| FP verdadeira 5%) | P(passar \| FP verdadeira 6%) | P(passar \| FP verdadeira 7,5%) |
|---:|---:|---:|---:|
| 200 | 0,213 | 0,083 | 0,015 |
| 500 | 0,553 | 0,200 | 0,017 |
| 1.000 | 0,889 | 0,428 | 0,021 |
| 2.000 | **0,996** | 0,733 | **0,021** |

Com **R = 2.000**, um método com FP verdadeira de 5% passa em 99,6% dos estudos
e um com 7,5% passa em 2,1% — o critério separa os dois casos com nitidez.
Com R = 1.000, a separação já é boa (88,9% vs. 2,1%), mas um método bom tem
11% de chance de ser reprovado por azar do estudo — aceitável como conservador,
não como ideal. **Recomendação: R ≥ 2.000 no cenário S3 (o mais sensível) e
R ≥ 1.000 nos demais; critério de aceitação = limite superior do IC 95% da FP
≤ 7,5%.** O número 7,5% sobrevive — não mais como tolerância pontual, e sim
como **teto do limite superior**: a taxa verdadeira pode estar até 7,5% com 95%
de confiança, o que é a leitura honesta de "1,5× o alfa" como margem de
incerteza do estudo, não como licença para 7,5% de fato.

**Observação sobre o critério alternativo "limite superior < 5%":** com 0 falsos
positivos observados em R réplicas, o limite superior de Clopper-Pearson é
`1 − 0,05^(1/R)` ≈ `3/R` (regra de três): R=1.000 → 0,30%; R=200 → 1,49%.
Exigir o limite superior abaixo de 5% **reprova um método com FP verdadeira
exatamente 5% em ~97,5% dos estudos** (só passa se a taxa observada ficar
~2,5% ou menos) — é um critério de **superioridade** (FP < 5% demonstrado),
não de **não-inferioridade** (FP ≤ 5% compatível). Ele é defensável como padrão
mais duro, mas muda a pergunta: passaria a exigir prova de que a FP é
**menor** que o nominal, o que nenhum método com FP verdadeira = 5% consegue
demonstrar com R factível. Não recomendado como critério de aceitação; útil
como **relato** (reportar o limite superior ao lado da pontual).

**Cobertura:** manter a faixa [87%, 93%] para o IC 90% com R ≥ 1.000 (erro
padrão 0,95 pp; a faixa fica a ~3,2 erros padrão de 90% — um método com
cobertura verdadeira 90% raramente sai da faixa por acaso, como a V2 §4.4.3 já
calcula; confere).

## 4.5 Decisão recomendada e alterações na V2

**Decisão recomendada em uma frase:** Congelar o desenho do estudo completo do
§4.4 com R ≥ 2.000 em S3 (R ≥ 1.000 nos demais), T = 12 meses, 9 cenários, e o
critério de falso positivo reformulado como limite superior do IC 95% ≤ 7,5% —
sem aceitar nenhum método de bloco como decisório antes desse estudo.

**Alterações necessárias na especificação V2:**

1. **V2 §4.4.5:** substituir "falso positivo ≤ 7,5% (estimativa pontual)" por
   "limite superior do IC 95% (Wilson) da taxa empírica de falso positivo
   ≤ 7,5%, com R ≥ 2.000 em S3 e R ≥ 1.000 nos demais cenários de nulo".
2. **V2 §4.4.3:** R = 2.000 em S3 (era "recomendado se o custo permitir" —
   passa a obrigatório, pelos números do §4.4); registrar o custo medido antes
   de fixar R nos demais cenários.
3. **V2 §4.4.4 item 2:** reportar a FP **por cenário**, julgada em S3 (EV=0);
   acrescentar variantes de S4/S7 com EV=0 para medir FP sob regime; registrar
   que FP ≈ 0 em S0/S4/S7 com EV=−0,10 não é evidência de FP baixa.
4. **V2 §4.3 (piloto):** corrigir o status dos números — larguras reproduzidas
   exatamente; cobertura do BB dia **não** reproduzida (0,908 aqui vs. 0,855 na
   V2); valor n=150 da inflação (10,60 vs. 10,22) divergente. O piloto continua
   como evidência de executabilidade do desenho, não como evidência de
   cobertura de nenhum método.
5. **V2 §4.2.1 C3:** acrescentar que a cobertura deve ser demonstrada com o
   critério de FP do item 1 acima, e que o estudo completo é pré-requisito do
   congelamento do método em B3 (B3-6).

**O que ainda falta (não feito nesta missão):** o estudo completo — 12 meses,
9 cenários, R ≥ 1.000/2.000, 10.000 resamples, métodos (a)–(j) incluindo BB
mensal, circular, estacionário, subsampling e BCa, e as variantes S1/S5/S6/S8.
Estimativa de custo a medir antes de fixar R: o bootstrap domina o custo
(≈ 6 s por cenário com R=500 e 2.000 resamples nesta máquina; escalar para
R=1.000, 12 meses e 10.000 resamples multiplica por ~40× — vetorização por
contagens agregadas por bloco, V2 §4.2, é pré-requisito).

**Números mais importantes (executados aqui):** correlações reproduzidas até a
4ª casa (lag-1 **0,7663**); `n_eff = n/10,99` confirmado; poder exato **2.551**
confirmado; piloto reproduzido: Wilson ingênuo cobre **37,4%** (V2: 37,5%) e
larguras exatas; BB dia **não** reproduzido (0,908 vs. 0,855); FP em S3:
Wilson **0,272**, subamostra 0,038, BB dia 0,066, BB 6h 0,050; S7: nenhum
método passa (melhor 0,694); critério proposto: limite superior do IC 95% da
FP ≤ 7,5% com **R ≥ 2.000** em S3 (passa 99,6% se FP verdadeira é 5%,
2,1% se é 7,5%).
