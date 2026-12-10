# Adendo V2.1 — Seção 3: R1 binário — comparação de nulos

**Especialista 3 — R1 BINÁRIO, COMPARAÇÃO DE NULOS.**
Rascunho para integração pelo montador. Trabalho documental + simulações
**executadas por mim nesta missão** (números de simulação só valem com os
registros abaixo). Nenhuma implementação no sistema de produção, nenhum acesso
ao holdout, nenhum dado real de mercado (séries sintéticas).

## 3.1 O que está em questão

A V2 §2.2 especifica o gerador do R1 binário (`strategies/r1_binary.py`,
proposto): sorteio uniforme **com reposição** de instantes de entrada,
estratificado por bloco-dia, com o multiconjunto de direções e payouts
embaralhado dentro do bloco. A V2 §2.2.5 item 3 registra como limitação conhecida
que o método **não preserva a autocorrelação da sequência de sinais** ("se a
hipótese for que a rajada em si carrega a informação, o teste adequado é outro
(permutação de blocos de sinais — questão aberta para a fase B)").

O Atlas aponta o problema com mais força: o sorteio com reposição permite
sobreposição, mas **destrói a sequência temporal e os agrupamentos dos sinais** —
pode comparar a estratégia com uma referência artificialmente diferente. Ele quer
a comparação com alternativas que preservem os agrupamentos: deslocamento
circular ou permutação de blocos.

**Confirmação prévia no código real (só leitura).** Verifiquei
`strategies/r1.py:25-82` (`generate_random_entries`): ocupação por intervalo
fechado `[entrada, entrada+d]`, pegada `d+1`, `ValueError` se a soma das pegadas
excede `n_rows` — **nenhum parâmetro permite sobreposição**; e
`learning/adapters.py:141-191` (`r1_eval`): estatística spot (retorno contínuo
long-only com fee/slippage), chamada sem `try/except` em `learning/lab.py`
(abortando o experimento sem registro — V2 §2.1.2(d) confirmada). A contradição
da V1 (N-07 vs. §9.6) está confirmada no código: o gerador binário tem de ser
novo. O que esta seção decide é **qual** gerador — entre os três candidatos
abaixo — produz um nulo justo.

## 3.2 Os três métodos comparados

| Método | Sorteio | Preserva | Destrói |
|---|---|---|---|
| **(a) Uniforme com reposição por bloco-dia** (V2 §2.2.6) | Cada aposta observada é re-sorteada uniformemente dentro do mesmo dia, com reposição; direções e payouts embaralhados dentro do dia | Contagem por dia (exata); multiconjuntos de direção e payout por dia; sobreposição (por reposição) | **Ordem e rajadas dentro do dia**; alinhamento sinal→instante; associação instante→payout individual |
| **(b) Deslocamento circular** | Um único offset aleatório `k` aplicado a **toda** a sequência de sinais: `entrada* = (entrada + k) mod (T−D)`; direções e payouts viajam com o sinal | **Tudo na sequência**: ordem, rajadas, espaçamentos, sobreposição, contagens por dia (a menos da borda de wrap), autocorrelação do sinal | Só o alinhamento sinal→preço (é exatamente o que o teste deve destruir); o offset pode cruzar fronteiras de regime/dia |
| **(c) Permutação de blocos-dia** | Os blocos-dia inteiros de sinais são embaralhados: os sinais do dia `d` vão para o dia `π(d)`, preservando horários relativos intra-dia; direções e payouts viajam com o sinal | Rajadas e estrutura **intra-dia**; contagem por dia (como multiconjunto de dias); sobreposição intra-dia | Alinhamento entre dias (regime do dia, deriva do dia); associação dia→sinais |

Variante de payout testada para (a) e (c): **shuffle** (multiconjunto embaralhado,
como na V2 §2.2.4) vs. **payout do instante** (o `q` da réplica é o payout do
instante sorteado, não o da aposta original). Para (b) o payout é sempre o do
novo instante (o payout viaja com o sinal, mas o sinal mudou de instante — ver
§3.5).

## 3.3 Desenho das simulações (executadas)

Script: `docs/v2.1/scripts/sim_r1_nulos.py` (material de análise do adendo, não
código de produção). Ambiente: Python 3.12.3, numpy 2.5.5,
`~/workspace/orion/.venv/bin/python`. Comando:
`python docs/v2.1/scripts/sim_r1_nulos.py` (tempo: 46,5 s). Logs:
`docs/v2.1/logs/sim_r1_nulos.log`. Resultados brutos:
`docs/v2.1/results/sim_r1_nulos.csv` (+ `_detalhe.csv`).

- **Série:** 10 dias M1 (`T = 14.415 min`, expiração `D = 15 min`, `N_ELIG = 14.400`
  para que a permutação de dias preserve a elegibilidade).
- **Estratégia-teste (sem habilidade, em todos os cenários):** sinais CALL sempre,
  em rajadas (Markov: `P(sinal|anterior) = 0,6`, `P(sinal|~anterior) = 0,03` —
  taxa estacionária ~7%, ~1.000 sinais/10 dias, autocorrelação lag-1 do
  indicador de sinal ≈ 0,54, até 15 simultâneos). Os sinais são independentes
  dos retornos futuros por construção — é um nulo verdadeiro.
- **Cenários nulos:**
  - **S-N1 (nulo puro):** passeio aleatório, drift 0, payout fixo 0,80.
    `EV_verdadeira = −0,10/aposta`.
  - **S-N2 (clustering de volatilidade):** `σ_t` Markov 2 estados (calmo 0,5 /
    tempestade 2,0; durações médias 1 dia / 6 h); sinais mais frequentes na
    tempestade (0,20 vs. 0,02/min) + rajadas; drift 0; payout fixo 0,80.
  - **S-N3 (covariância payout × acerto):** episódios de drift Markov (6 h;
    +0,20 / −0,20 / 0); payout do instante `q = 1,00` em episódio de alta,
    `0,60` em queda, `0,80` plano. `Cov(p,q) ≠ 0` por construção (a CALL acerta
    mais quando o payout é maior). `EV_verdadeira ≈ −0,065/aposta`.
- **R1 por dataset:** `N_rep = 200` réplicas; p-valor
  `(1 + #{EV_rep ≥ EV_obs})/(1 + 200)`, unilateral superior; estatística EV por
  aposta em stakes.
- **Réplicas de datasets:** `R_ds = 100` por cenário (erro padrão da taxa de
  falso positivo a 5%: 2,2 pp; IC 95% de Wilson para 5/100: [2,0%, 11,2%];
  para 16/100: [10,1%, 24,4%]). Seeds: mestra 7; dataset `d` do cenário `s`
  usa `seed = 7 + 100·s + d`.

## 3.4 Resultados — taxa de falso positivo e uniformidade dos p-valores

| Cenário | Método | FP empírica (p < 0,05) | p médio | KS vs. uniforme (D; crit. 0,136) |
|---|---|---:|---:|---|
| S-N1 (puro) | (a) uniforme + shuffle | **0,16** | 0,500 | 0,126 (não rejeita) |
| S-N1 | (a) uniforme + instante | **0,17** | 0,507 | 0,125 (não rejeita) |
| S-N1 | **(b) circular** | **0,05** | 0,503 | 0,069 |
| S-N1 | **(c) blocos-dia + shuffle** | **0,04** | 0,504 | 0,059 |
| S-N1 | **(c) blocos-dia + instante** | **0,04** | 0,504 | 0,058 |
| S-N2 (vol) | (a) uniforme + shuffle | **0,13** | 0,518 | **0,151 (rejeita)** |
| S-N2 | (a) uniforme + instante | **0,15** | 0,519 | **0,156 (rejeita)** |
| S-N2 | **(b) circular** | **0,03** | 0,498 | 0,074 |
| S-N2 | **(c) blocos-dia + shuffle** | **0,02** | 0,495 | 0,074 |
| S-N2 | **(c) blocos-dia + instante** | **0,02** | 0,500 | 0,075 |
| S-N3 (payout) | (a) uniforme + shuffle | **0,31** | 0,360 | **0,291 (rejeita)** |
| S-N3 | (a) uniforme + instante | **0,16** | 0,527 | **0,166 (rejeita)** |
| S-N3 | **(b) circular** | **0,06** | 0,512 | 0,106 |
| S-N3 | (c) blocos-dia + shuffle | **0,18** | 0,323 | **0,277 (rejeita)** |
| S-N3 | **(c) blocos-dia + instante** | **0,06** | 0,506 | 0,066 |

**Leitura:**

1. **O método (a) da V2 fabrica significância sob o nulo.** FP de 16–17% no nulo
   puro (3,2× o alfa nominal de 5%; IC 95% [10%, 24%] — exclui 5%) e 13–15%
   sob clustering de volatilidade, com o teste KS rejeitando a uniformidade dos
   p-valores em S-N2. O mecanismo é exatamente o que a V2 §2.2.5 item 3 registra
   como limitação: o sorteio uniforme destrói as rajadas. Diagnóstico estrutural
   (1 dataset S-N2, n=1.181 sinais): autocorrelação lag-1 do indicador de sinal
   observada **0,543**; réplicas (a): **0,071**; réplicas (b)/(c): **0,543**
   (preservada exatamente). Máximo de simultâneos: observado 15; (a): 9,6;
   (b)/(c): 15,0. Réplicas sem rajadas têm **menos sobreposição efetiva** e, por
   isso, uma distribuição nula de EV **mais estreita** que a da estratégia real:
   a EV observada cai nas caudas com frequência demais — e o p-valor mente. O
   p médio de (a) continua ~0,50 (a distribuição é simétrica), mas é
   **superdispersa** (forma de U): o teste KS com R_ds=100 nem sempre rejeita,
   mas a FP o condena.
2. **(b) e (c) são justos nos três cenários.** FP de 0,02–0,06 em todos os
   cenários (todos compatíveis com 5% dado R_ds=100), p médio 0,495–0,512, KS
   nunca rejeita. Preservar a sequência (b) ou os blocos (c) preserva a
   variância nula correta.
3. **O payout embaralhado é um segundo viés, independente.** Em S-N3, (a)+shuffle
   tem FP **0,31** e p médio 0,360 (o nulo está deslocado: as réplicas têm EV
   centrada no payout médio, não na EV verdadeira com `Cov(p,q)`); (c)+shuffle
   tem FP 0,18. Com **payout do instante**, (a) cai para 0,16 (resta só o viés
   das rajadas) e (c) cai para 0,06. **As duas correções são necessárias e
   independentes:** preservar rajadas **e** associar o payout ao instante
   sorteado. Embaralhar o multiconjunto de payouts (V2 §2.2.4) só é inofensivo
   se `Cov(p,q) = 0` — hipótese empírica que a V2 §4.6.2 já proíbe assumir sem
   testar.

## 3.5 Como associar o payout ao instante sorteado

- **Sortear o instante e manter o payout do instante original: errado.** É o que
  o shuffle faz: o payout viaja com a aposta original, não com o instante
  sorteado. Se o payout varia com horário/volatilidade (e a probabilidade de
  acerto também varia com elas), o shuffle quebra `Cov(p,q)` e desloca o centro
  da distribuição nula (S-N3: p médio 0,360 em vez de 0,50; FP 0,31).
- **Sortear o instante e tomar o payout do instante sorteado: correto.** O
  payout é uma propriedade do **instante** (o que a corretora oferecia naquele
  minuto), não da aposta. A réplica deve usar `q(entry*)`, o payout observado
  no instante sorteado — o que exige que o payout esteja registrado por minuto
  (ou por instante elegível), não só por aposta observada. Em S-N3, essa escolha
  sozinha reduz a FP de (c) de 0,18 para 0,06 e a de (a) de 0,31 para 0,16.
- **Deslocamento circular (b):** o payout viaja com o sinal deslocado, mas o
  sinal mudou de instante — o payout que viaja é o do instante **original**.
  Para (b) ser correto em S-N3, é preciso **reatribuir** o payout pelo novo
  instante (`q(entry*)`), como implementado aqui (FP 0,06). A variante "payout
  viaja com o sinal" em (b) equivale ao shuffle (q independente do novo
  instante) e herdaria o viés — não foi executada separadamente porque o
  mecanismo é o mesmo demonstrado em (a)/(c)+shuffle, mas fica registrado:
  **em nenhum método o payout pode viajar com a aposta original.**
- **Consequência para o contrato de dados:** o R1 binário precisa de uma série
  de payout por instante (`q(t)` por minuto elegível, V2 §3.4.3/§3.4.4), não só
  do `q_i` por aposta observada. Sem `q(t)`, o payout-do-instante é
  inexequível — e o R1 fica restrito a células de payout aproximadamente
  constante, com a restrição registrada.

## 3.6 Preservação comparada (resumo)

| Elemento | (a) uniforme | (b) circular | (c) blocos-dia |
|---|---|---|---|
| Frequência global de sinais | Exata (por construção) | Exata | Exata |
| Frequência por dia | Exata (estratificada) | Aproximada (wrap na borda) | Exata (como multiconjunto) |
| Direção CALL/PUT por dia | Exata (multiconjunto/dia) | Exata (viaja com o sinal) | Exata (viaja com o sinal) |
| Payout (multiconjunto) | Exato | — (usa `q` do novo instante) | Exato se shuffle; `q` do instante se instante |
| Rajadas / autocorrelação do sinal | **Destruída** (ac1 0,54 → 0,07) | **Preservada** (0,54) | **Preservada** (0,54) |
| Sobreposição / max. simultâneos | Subestimada (15 → 9,6) | Preservada (15) | Preservada (15) |
| Alinhamento sinal→preço | Destruído (é o teste) | Destruído (é o teste) | Destruído (é o teste) |
| Dependência entre dias | Destruída (sorteio intra-dia) | Preservada (sequência intacta) | **Destruída** (dias embaralhados) |
| Validade do nulo (FP medida) | **Injusto (13–31%)** | **Justo (3–6%)** | **Justo com payout-do-instante (2–6%); injusto com shuffle sob `Cov(p,q)≠0` (18%)** |

Limite de (c): se a dependência relevante viver **entre** dias (regime de dias,
deriva persistente), a permutação de dias destrói parte da estrutura — o nulo
fica mais estreito que o justo. Neste estudo, com regimes de 6 h (intra-dia),
(c) passou; com regimes de 5 dias, (c) pode falhar como (a) falha aqui — é o
teste a fazer antes de congelar (ver §3.7). Limite de (b): o offset único move
todos os sinais juntos — se o offset cair numa região de regime diferente, a
réplica inteira vive noutro regime; com `R_ds` grande isso se equilibra, mas
cada réplica individual é "a estratégia noutro período". (b) e (c) são
complementares: (b) preserva tudo exceto o alinhamento global; (c) preserva a
estrutura intra-dia e destrói a inter-dia.

## 3.7 Decisão recomendada e o que falta demonstrar

**Decisão recomendada em uma frase:** Adotar o deslocamento circular (b) como
método primário do R1 binário e a permutação de blocos-dia com payout do instante
(c') como sensibilidade obrigatória, descartando o sorteio uniforme com reposição
(a) da V2 como gerador decisório, e exigindo payout do instante sorteado em
qualquer método.

**Alterações necessárias na especificação V2:**

1. **V2 §2.2.4/§2.2.6:** substituir o gerador canônico (a) por (b) como primário
   e (c') como sensibilidade; (a) passa a "método de contraste (não decisório)".
   A invariante "frequência por bloco exata" passa a ser "sequência de sinais
   preservada (ordem, rajadas, espaçamentos)".
2. **V2 §2.2.4 (payout):** substituir "multiconjunto de payouts embaralhado" por
   "payout do instante sorteado `q(entry*)`"; registrar o requisito de série
   `q(t)` por instante elegível (§3.5).
3. **V2 §2.2.5 item 3:** a limitação das rajadas deixa de ser "conhecida e
   aceita" e passa a ser o motivo da troca de gerador, com os números desta
   seção (FP 0,16–0,17 no nulo puro).
4. **V2 §2.6 caso 4:** o critério "p-valor ~uniforme em 200 repetições" passa a
   ser o teste de aceitação do gerador (FP empírica a 5% + KS), executado nos
   três cenários nulos desta seção antes do congelamento.

**O que ainda precisa ser demonstrado antes de congelar o R1:**
(i) repetir o estudo com `R_ds ≥ 500` e `N_rep ≥ 1.000` (esta missão: 100 e 200 —
a precisão da FP é ±2,2 pp, suficiente para condenar (a), insuficiente para
distinguir (b) de (c)); (ii) cenário com regime longo (5 dias, S7 da V2 §4.4.2)
para testar (c) onde ela pode falhar; (iii) cenário com seleção de apostas
(sinal AR(1) com limiar, V2 §4.4.1) — sinais que só ocorrem quando o sinal é
forte; (iv) equivalência entre (b) e (c') em células reais de desenvolvimento
(mesmos dados, mesmos N, p-valores dentro de tolerância pré-registrada); (v) o
custo computacional de (b)/(c') em `n` de M1 (a linearidade `O(n)` por réplica
mantém-se — o sorteio é substituído, não acrescentado).

**Números mais importantes (executados aqui):** FP no nulo puro: (a) **0,16–0,17**,
(b) **0,05**, (c) **0,04** (alfa nominal 5%, `R_ds` = 100, `N_rep` = 200);
sob clustering de volatilidade: (a) 0,13–0,15 (KS rejeita uniformidade),
(b) 0,03, (c) 0,02; sob `Cov(p,q) ≠ 0`: (a)+shuffle **0,31**, (c)+shuffle 0,18,
(c)+instante **0,06**, (b) **0,06**; rajadas: ac1 do sinal 0,543 observada vs.
0,071 nas réplicas (a) vs. 0,543 em (b)/(c).
