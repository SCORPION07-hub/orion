# ORION Fase 4 — Pesquisa técnica do Motor Binário (antes das escolhas de arquitetura)

**Frente:** Pesquisa + Dados · **Branch:** `fase4-motor-binario` · **Data:** 11/12/2026
**Natureza:** documento de pesquisa. Não implementa código, não altera estratégia de
produção, não autoriza operação real, não acessa o holdout (`storage/history_4y/`).
As escolhas de arquitetura devem citar este documento; onde ele recomenda, é
**recomendação a aprovar** (Atlas/Kauã), não decisão tomada.

**Fontes internas lidas:** `docs/PROPOSTA_ORION_OPCOES_BINARIAS_V2.2.md` (V2.2),
`docs/AUDITORIA_AMPLIACAO_ORION.md` (auditoria de ampliação, em especial Parte 3 —
Donchian — e §2.1/§2.2 — microestrutura/feed), `docs/RELATORIO_ENCERRAMENTO_FASE3.md`,
`data/coinbase.py`, `~/workspace/orion-fmp/dashboard/coinbase_m1.py`.
Dados empíricos de M1 estão no documento irmão `docs/FASE4_DADOS_M1.md`.

**Convenções de evidência** (herdadas da auditoria de ampliação):
`[FATO-ORION]` = medido/documentado no projeto, com fonte citada;
`[TEORIA]` = resultado matemático ou literatura geral, não medição do ORION;
`[HIPÓTESE]` = afirmação a testar, sem evidência ainda;
`[OPINIÃO]` = julgamento desta frente.

---

## 0. Resumo executivo — a tese que organiza tudo

1. **Nenhuma vantagem estatística está demonstrada.** `[FATO-ORION]` A Fase 3
   encerrou com veredito honesto: 7/7 recomendações `ficar_de_fora`, nenhuma
   estratégia aprovada (`RELATORIO_ENCERRAMENTO_FASE3.md` §3). A auditoria de
   ampliação conclui que a ausência de vantagem é **problema de sinal, não de
   tecnologia**: regras testadas não têm vantagem em nenhum regime/ativo/timeframe
   examinado. Portanto a Fase 4 não parte de "qual tecnologia amplia o sinal",
   e sim de "existe algum sinal, medido com os instrumentos que já funcionam
   (pré-registro, walk-forward, R1, bootstrap por blocos)?".
2. **O alvo não é taxa de acerto; é EV por operação com payout da própria
   operação.** Taxa de acerto sem payout é número órfão (V2.2 §2.5): 55% de
   acerto a payout 80% perde dinheiro; 58% rende EV ≈ +4,4%/aposta.
3. **A estatística manda no desenho, não o contrário.** Detectar EV=+4,4% com
   poder 80% exige ~2.551 observações **efetivas**; EV=+2% exige ~12.343;
   EV=+1%, ~49.418 (V2.2 §2.5). Qualquer arquitetura que prometa "aprender
   rápido" com dezenas de operações está, por aritmética, prometendo ruído.
4. **Preço de referência ≠ preço da corretora.** Sem medir os quatro preços
   (§2), qualquer vantagem em referência é, no máximo, "aprovado em
   referência" — nunca operacional. A margem ilustrativa da V2.2
   (M_total ≈ 14,2 pp sob hipóteses adversas) mostra a ordem de grandeza do
   que a divergência pode custar.
5. **Complexidade decorativa é rejeitada por princípio.** Cada componente
   candidato abaixo precisa declarar: justificativa, como testar, utilidade
   demonstrável — e o que foi rejeitado e por quê (§14–§15). Componente sem
   teste capaz de reprová-lo não entra.

---

## 1. Matemática do binário — o alvo, antes de qualquer indicador

### 1.1 EV por operação e breakeven condicional

`[TEORIA]` Com stake = 1, payout `q` (fração do stake paga como lucro na
vitória), derrota = −1, empate = 0 (reembolso):

- Retorno: `r = +q` (vitória), `−1` (derrota), `0` (empate).
- `p_cond` = probabilidade de vitória **condicional a não empatar**;
  `e` = fração de empates; `p_all` = probabilidade de vitória sobre todas
  as apostas. Vale `p_all = (1−e)·p_cond`.
- Breakeven condicional: **`p*(q) = 1/(1+q)`**. Exemplos: q=0,70 → 58,82%;
  q=0,80 → 55,56%; q=0,82 → 54,95%; q=0,90 → 52,63%; q=0,95 → 51,28%.
- Breakeven sobre todas as apostas: **`p_all* = (1−e)/(1+q)`** (ex.: q=0,80,
  e=5% → 52,78%). Confundir `p_cond` com `p_all` desloca o limiar e já foi
  fonte de ambiguidade registrada na V2.1/V2.2 — toda métrica da Fase 4 deve
  declarar qual dos dois usa, e reportar `e` ao lado.
- EV por aposta (sem empates): `EV = p_cond·(1+q) − 1`. Com empates:
  `EV = (1−e)·(p_cond·(1+q) − 1)` quando q é fixo.

### 1.2 Payout por operação, nunca média

`[FATO-ORION]` (V2.2 §2.4, §2.6, §2.8): com payout variável, o que decide é
`E[r]` calculado operação a operação com o `q_i` realizado de cada aposta.
Usar payout médio + teste binomial é **proibido como método** no projeto,
porque:

- testa `p_cond > 1/(1+q̄)`, que não equivale a `E[r] > 0` quando
  `Cov(p,q) ≠ 0`;
- sob seleção adversa simulada (payout alto justamente quando o acerto é
  menor), a mesma taxa média de 58% tem EV real +3,8% em vez de +4,4%, o
  n necessário sobe 34% (2.544 → 3.406) e o binomial alegaria poder ~89%
  onde o poder real é 69% (V2.2 §2.8). O erro é silencioso exatamente no
  caso que importa.
- Payout variável **independente** do acerto, ao contrário, quase não muda
  nada (±0,3% no n). O que importa é a covariância, não a variância do
  payout. Logo: medir `Cov(p,q)` por operação (e por direção CALL/PUT) é
  medição obrigatória antes de qualquer veredito de poder (V2.2 D2.2).
- `[FATO-ORION, fonte secundária a confirmar]` A auditoria de ampliação
  (§2.2) registra, via fonte secundária que transcreve a política da
  corretora, que payout pode ser cortado e negociação suspensa perto de
  releases macro. Se confirmado no documento oficial, `q_i` não é só
  variável: é **condicionalmente adverso** e existe ainda a categoria
  "operação recusada/suspensa", que some da amostra (seleção, não custo).
  A Fase 4 deve registrar recusas como categoria própria; tratar só
  operações executadas enviesa a EV para cima.

**Como testar:** em qualquer backtest/forward, a estatística primária é a
média de `r_i` com `q_i` por operação; reportar distribuição de `q_i`,
`Cov(p,q)`, `e`, e EV estratificada por faixa de payout. Sensibilidade com
q fixo declarado (ex.: 0,80) é permitida como cenário rotulado, nunca como
substituto do `q_i` realizado quando ele existir.

### 1.3 Poder: o piso de ~2.551 efetivas é para EV≈+4,4%, não universal

`[FATO-ORION]` (V2.2 §2): o teste decisório é o teste de EV por operação
(`t = r̄ / (s/√n_efetivo)`, unilateral α=5% na convenção atual), usando
**n_efetivo**, nunca n bruto. Grade de poder 80% (q=0,80 fixo, e=0):

| EV verdadeira/aposta | p_cond necessária | n_efetivo (poder 80%) | n_efetivo (poder 90%) |
|---:|---:|---:|---:|
| +0,5% | 55,83% | 197.757 | 273.890 |
| +1,0% | 56,11% | 49.418 | 68.433 |
| +2,0% | 56,67% | 12.343 | 17.087 |
| +4,0% | 57,78% | 3.080 | 4.260 |
| +4,4% | 58,00% | 2.544 (≈2.551 exato) | 3.519 |

O n escala com `1/EV²`. Consequências diretas para a arquitetura:
(i) toda hipótese deve **declarar a EV alvo antes** da coleta — sem EV
declarada não existe "amostra suficiente"; (ii) vantagens pequenas
(≤2%) são praticamente indetectáveis em forward de 12 meses a ~5 trades/dia
em qualquer padrão (V2.2 §3.5) — o veredito esperado é SEM PODER, e isso
deve ser declarado com o prazo para poder 80% ao lado, não escondido;
(iii) aumentar frequência só ajuda se o divisor de dependência não subir
junto (§3).

**Rejeitado:** prometer meta de taxa de acerto (80%/90%/100%) como critério.
Acerto alto com payout baixo pode perder; acerto modesto acima de `p*(q)`
pode ganhar. O critério é EV com incerteza, risco controlado e validação
fora da amostra.

---

## 2. Quatro preços, divergência, latência, spread e qualidade de preço

### 2.1 Os quatro preços são objetos distintos

`[FATO-ORION]` (V2.2 §5.2; auditoria §2.7):

| Preço | Definição | Existe hoje? |
|---|---|---|
| **P1** | Referência (ex.: Coinbase) no instante da decisão | Sim, via M1 (ver `FASE4_DADOS_M1.md`) |
| **P2** | Corretora na entrada realizada (`t_decisão + λ`, o strike) | **Não** — sem feed/conta da corretora |
| **P3** | Referência na expiração | Sim, via M1 |
| **P4** | Corretora na liquidação | **Não** |

`win_ref = 1{P3 > P1}` (CALL) mede habilidade em referência;
`win_op = 1{P4 > P2}` mede o resultado que paga. A diferença entre os dois
é onde vivem divergência, latência e regras de liquidação. `P2⁰/P4⁰`
(corretora no instante da decisão, λ=0) só existem se forem registrados
explicitamente; sem `P2⁰`, divergência e latência realizada **não são
separáveis** — só existe o termo combinado `C_div^medido` (V2.2 §5.5).

`[FATO-ORION]` A auditoria (§2.2) não encontrou API pública oficial da
corretora, nem provedor de cotação nomeado, nem SLA de latência, nem a
regra tick-a-tick de liquidação. Em OTC, segundo fonte secundária a
confirmar, a corretora é fonte do preço e contraparte. Portanto **não
existe "preço de referência externo nomeado" para ancorar P1/P3**: a
referência é construída pelo ORION (Coinbase) e a divergência tem de ser
**medida**, não assumida. Medir P2/P4 (mesmo em demo, verificando termos de
uso e divergência demo×live) é o experimento de maior valor informacional
do binário, antes de qualquer forward (auditoria §2.2) — mas é decisão de
escopo separada, fora desta frente.

### 2.2 Margem de divergência como incerteza: M_total ≈ 14,2 pp (ilustrativo)

`[FATO-ORION]` (V2.2 §5): o critério C-OP4 exige
`IC_inf(p_ref) > p*(q_nominal) + M_total`, com
`M_total = 2 pp (resíduo) + C_div + C_payout + C_lat^{t+1}`, onde:

- `C_div` = limite superior do IC 95% (bootstrap por blocos) de
  `(f_adv − f_fav)·100` medido por reavaliação pareada com os 4 preços
  observados — termo combinado divergência + latência realizada;
- `C_payout = p*(q_p10) − p*(q_nominal)` (pior decil de payout);
- `C_lat = C_lat^{t+1}` **exclusivamente** o estresse prospectivo de
  atrasar cada entrada em +1 vela M1 em modo-referência (decisão do Atlas;
  a latência realizada já está dentro da EV operacional e de
  `C_div^medido` — somá-la de novo seria a dupla contagem real).

No exemplo ilustrativo da V2.2 (hipóteses adversas declaradas, **não
medição**): `M_total = 2 + 7,95 + 3,27 + 1,00 = 14,22 pp`, limiar de
`p_ref` = 55,56% + 14,22 pp ≈ **69,78%**. Leitura correta: sob aquelas
hipóteses, uma estratégia precisaria acertar ~70% em referência para
sobreviver às condições operacionais — o que mostra que **divergência não
é detalhe de implementação, é o tamanho do problema**. Leitura errada a
evitar: tratar 14,2 pp como constante do mercado. Cada termo tem de ser
medido no escopo do candidato (ativo, expiração, horário, direção).

Ordens de grandeza analíticas do estresse de latência `[TEORIA, V2.2 §5.6]`:
sob passeio aleatório gaussiano, atrasar a entrada de δ numa expiração D
vira a fração `arccos((D−δ)/D)/π` dos desfechos: a D=15 min, δ=60 s
(estresse t+1) vira ~11,69%; δ=5 s vira ~3,36%. Virada não é custo: sob o
nulo as viradas são simétricas; o custo é `f_flip·(2α−1)`, com α = fração
adversa das viradas. A curva custo×atraso é desconhecida sem medição — não
se infere custo realizado do estresse nem vice-versa. Expirações curtas
sofrem mais: a D=5 min, 1 min de atraso é 20% da janela e vira ~20,48%
dos desfechos sob o nulo.

### 2.3 Spread, microestrutura e qualidade de preço

`[FATO-ORION]` (auditoria §2.1): o ORION só conhece OHLCV agregado; não há
book, bid/ask, spread, ticks nem fluxo de ordens em nenhum módulo. Volume
agregado (volume_ratio, OBV, VWAP) é higiene de dado, não microestrutura.
No spot 1h/1d isso é lacuna menor; **no binário M1/expiração curta,
microestrutura é o jogo**: o desfecho depende do último tick, e spread,
arredondamento do preço de liquidação e latência decidem viradas
(`f_flip`). Para OTC não existe book externo: "microestrutura" ali
significa auditar o feed da corretora.

Implicações práticas para a Fase 4:

- O close do candle M1 **não** diz qual era o preço dentro do minuto
  (ex.: às 14:00:03). Backtest M1 que entra "no close do candle do sinal"
  sem atraso modelado superestima a vantagem. Regra mínima: sinal só com
  candle fechado, entrada no candle seguinte (open de referência) ou com
  estresse t+1 declarado — nunca no mesmo close que gerou o sinal.
- Qualidade de preço é pré-condição de sinal: lacuna de candles, candle
  corrente incompleto, volume zero/ausente, timestamp desalinhado e dado
  velho (staleness) devem produzir **AGUARDAR**, não sinal. (Semântica de
  volume zero por fonte/mercado é a ressalva P-39 da Fase 3, reaberta pelo
  Atlas: zero observado ≠ ausência ≠ indisponibilidade — ver
  `FASE4_DADOS_M1.md` para a semântica na Coinbase.)
- **Rejeitado por ora:** modelos de impacto/book (Kyle, Almgren–Chriss,
  imbalance) como geradores de sinal. Sem fonte de book da corretora e sem
  sinal validado, seriam complexidade decorativa. O passo barato e útil é
  medir viradas por deslocamento (`f_flip`/`α`) quando P2/P4 existirem.

**Como testar (quando houver feed):** reavaliação pareada dos mesmos
sinais em modo-referência (P1/P3) e modo-corretora (P2/P4), estratificada
por expiração/direção/regime/sessão; IC por bootstrap em blocos, nunca
Wilson sobre n bruto (V2.2 R2).


---

## 3. Operações sobrepostas não são observações independentes

`[FATO-ORION]` (V2.2 §1): com expiração de 15 min e decisão a cada minuto,
desfechos vizinhos compartilham 14 dos 15 minutos de preço: correlação
lag-1 ≈ 0,766 e divisor de dependência (inflação de variância) **d = 10,99**
— 1.000 apostas brutas valem ~91 efetivas, e o IC ingênuo é ~3,25× mais
estreito que o correto. Mas o divisor é **propriedade do padrão de
operação (estratégia × mercado), não do ativo**: medido por simulação a
~5 trades/dia, fica entre **0,96 e 3,47** conforme o padrão:

| Padrão (~5 trades/dia, D=15 min) | Divisor d | n_eff em 12 meses | Tempo p/ 2.551 efetivas |
|---|---:|---:|---:|
| Espaçadas (≥15 min entre entradas) | 0,96 | 1.899 | ~1,3 ano |
| Concentradas em 2 h (espaçadas) | 1,00 | 1.824 | ~1,4 ano |
| 2 h + drift local compartilhado | 1,11 | 1.641 | ~1,6 ano |
| Regimes trend-following | 1,99 | 919 | ~2,8 anos |
| Drift dia+semana (mesmo espaçadas) | 2,47 | 740 | ~3,4 anos |
| Rajadas 1–3 min | 3,30 | 553 | ~4,6 anos |
| Rajadas 1 min | 3,47 | 526 | ~4,8 anos |
| Decisão a cada minuto (limite R0) | 10,99 | 166 | 15,4 anos |

Lições que viram regra de desenho:

1. **Espaçar elimina a dependência de sobreposição, não a de componentes
   compartilhados** (drift de dia/semana, regime alinhado ao sinal somam
   dependência mesmo sem sobreposição). E a dependência de regime só
   existe quando o sinal se alinha ao regime — com direção aleatória ela
   desaparece (V2.2 §1.5, cenário d2). Afirmar "dependência de regime" sem
   especificar a estratégia é erro de categoria.
2. **Nenhum fator fixo substitui a medição no padrão do candidato** — nem
   10,99, nem 15 (regra n/15 antiga, ainda mais conservadora), nem 3,5.
   Medição por correlograma precisa da checagem do divisor empírico
   (variância entre réplicas/períodos): corte por significância lag a lag
   subestima o divisor sob decaimento lento (V2.2 §1.5).
3. **Cooldown é decisão estatística, não só operacional.** Um padrão
   primário sem sobreposição (nova entrada só após a expiração anterior,
   ou espaçamento ≥ D) compra n_efetivo ≈ n_bruto ao custo de menos
   trades. Rajadas fazem o oposto: mais trades brutos, pouco n_efetivo
   adicional, e risco concentrado no mesmo episódio de preço. A Fase 4
   deve pré-registrar o padrão primário e medir o divisor nele; padrões
   alternativos são sensibilidade rotulada.
4. Os números acima são de **modelo sintético** (passeio aleatório com
   componentes declarados). Volatilidade clustering, saltos, sazonalidade
   e divergência de corretora não foram modelados; o divisor real pode
   exceder 3,47. Prazo calculado sem divisor medido no candidato não se
   aplica ao candidato (V2.2 §9.1).

**Rejeitado:** contar operações brutas como amostra; IC/Wilson sobre n
bruto; "aprender" atualizando probabilidade a cada minuto com desfechos
sobrepostos como se fossem evidências independentes (é a mesma evidência
contada ~11 vezes).

---

## 4. Indicadores técnicos e suas limitações

`[TEORIA]` Todo indicador clássico é uma transformação determinística do
passado de preços (e volume). Ele não adiciona informação ao OHLCV; no
máximo, reorganiza-a numa forma em que um mecanismo hipotético fica
testável. Limitações estruturais, válidas para todos:

- **Atraso por construção:** médias, RSI, MACD, ADX e canais só reagem
  depois que o preço se moveu. Em expiração de 15 min sobre M1, o atraso
  do indicador + atraso de execução consomem fração relevante da janela.
- **Redundância:** EMA, MACD, RSI, estocástico e ADX são funções altamente
  correlacionadas dos mesmos retornos recentes. Empilhá-los não empilha
  evidência independente (§10).
- **Parâmetro = grau de liberdade:** cada janela/limiar escolhido após ver
  dados é uma tentativa a mais na família de testes (§12). Parâmetro
  "clássico" (RSI 14, EMA 9/21, ADX 25) não é verdade física; é convenção
  que, se adotada **antes** de testar e sem tuning, pelo menos não é
  overfitting local.
- **Escala de tempo:** indicador calibrado (na literatura) para diário não
  transfere automaticamente para M1, onde ruído de microestrutura,
  wicks de segundos e chegada discreta de ordens dominam.
- **Causalidade obrigatória:** indicador na decisão `t` só pode usar
  candles fechados até `t`. Warm-up insuficiente → AGUARDAR, nunca
  preencher com valor parcial. (O ORION já tem essa higiene no spot:
  NaN → WAIT, volume inválido → WAIT.)

| Indicador | Mecanismo que representaria | Limitação decisiva no M1/binário | Uso defensável na Fase 4 |
|---|---|---|---|
| EMA/SMA (9/21 etc.) | Persistência de tendência de curto prazo | Atraso; whipsaw em lateralização; cruzamentos em rajada geram sinais sobrepostos | Hipótese de momentum simples, parâmetro herdado, sem tuning |
| RSI (14) | Exaustão/reversão (extremos) ou força (faixa média) — **dois mecanismos opostos com o mesmo indicador** | Em tendência forte fica saturado; limiar 30/70 é convenção diária | Só com mecanismo declarado antes: reversão em extremo **ou** filtro de faixa, não os dois conforme o resultado |
| MACD | Momentum/diferença de médias | É EMA transformada: dupla contagem se combinado com EMA; `[FATO-ORION]` BTC 1h MACD foi descartado nas decisões de 06/12/2026 | Não como evidência adicional sobre EMA; no máximo substituto, contando na família |
| ADX/DI (14) | Força de tendência (sem direção no ADX; DI dá direção) | Atrasado e instável: `[FATO-ORION]` fração de linhas ADX>25 em BTC 1h varia 32–63% por mês; regime na entrada não previu resultado do TrendRSI v1 | Classificador de regime congelado (`ctx-v1`: ADX>25) para estratificação/interação pré-registrada, não como gatilho otimizado |
| ATR / bandas de Bollinger | Volatilidade/range esperado | Mede dispersão passada; não prevê direção; squeeze→expansão é padrão de timeframe maior, plausibilidade cai em M1 | Filtro/estratificação de volatilidade e dimensionamento de incerteza, não sinal direcional isolado |
| Volume ratio / OBV / VWAP | Participação/confirmação | Volume Coinbase é volume daquela venue; volume zero tem semântica própria (P-39); VWAP de sessão não existe em cripto 24/7 sem janela declarada | Qualidade de dado e estratificação; confirmação só se pré-registrada como interação testável |
| Estocástico, CCI, Williams %R etc. | Osciladores de posição no range | Quase colineares com RSI em janela curta | **Rejeitados** como acréscimo: mesma evidência com outro nome |

**Como testar qualquer indicador:** como hipótese única pré-registrada
(mecanismo, parâmetro, direção, expiração, padrão de espaçamento),
avaliada por EV com n_efetivo, R1 e walk-forward (§13) — nunca por
"funcionou no gráfico" nem por varredura de parâmetros. Utilidade
demonstrável = melhorar EV fora da amostra além do controle nulo e além
da versão sem o indicador (teste de interação/ablacão), não apenas
"participar" de uma estratégia lucrativa no desenvolvimento.

---

## 5. Price action e estrutura de mercado

`[TEORIA]` Price action (topos/fundos ascendentes, suporte/resistência,
rompimento/reteste, padrões de candle, estrutura HH/HL/LH/LL) descreve o
mesmo passado que os indicadores, com vocabulário geométrico. Vantagem
potencial: regras de estrutura são, em princípio, o mecanismo que
trend-following e breakout tentam capturar. Limitações decisivas:

- **Subjetividade de rotulagem:** onde está o "suporte", qual topo conta,
  qual padrão de candle é válido — sem definição algorítmica congelada,
  dois observadores (ou o mesmo, depois de ver o futuro) rotulam diferente.
  Rotulagem ex post é lookahead disfarçado.
- **Confirmação tardia:** estrutura só se confirma após o movimento;
  em M1, "rompimento e reteste" pode consumir a expiração inteira.
- **Múltiplas comparações invisíveis:** cada nível/padrão que "teria
  funcionado" e não foi operado é uma tentativa não registrada (§12).
  É exatamente o ambiente em que operação manual em demo gera memória
  seletiva (§6.2).
- Padrões nomeados complexos (harmônicos, Elliott, Wyckoff detalhado,
  ICT/SMC com dezenas de conceitos) multiplicam graus de liberdade sem
  mecanismo falsificável único. **Rejeitados** nesta fase.

**Uso defensável:** apenas formas operacionalizadas e congeladas antes do
teste — ex.: máxima/mínima de N candles anteriores (que é o Donchian, §6),
fechamento acima/abaixo de nível definido por regra causal, inclinação de
regressão em janela fixa. Se não pode ser escrito como função causal do
passado com parâmetros declarados, não é componente do motor; é narrativa.

**Como testar:** idêntico a indicador (§4), mais teste de robustez à
definição (a conclusão não pode depender de 1 candle de tolerância no
nível) e registro de todos os sinais que a regra gerou, inclusive os que
perderam — sem seleção manual posterior.

---

## 6. Donchian e rompimentos — incluindo a evidência contrária

### 6.1 O que é e o que já se sabe no ORION

`[TEORIA]` Canal de Donchian N: banda superior = máxima dos highs dos N
períodos anteriores; inferior = mínima dos lows. Rompimento = fechamento
além da banda. É trend-following puro, atrasado por construção: confirma
o movimento depois que parte dele aconteceu. N=20 é o clássico
(Tartarugas usavam 20/55 dias); N menor = mais sinais e mais falsos
rompimentos; N maior = menos sinais e mais atraso. Escolher N olhando
resultado é overfitting.

`[FATO-ORION]` (auditoria Parte 3; EXP-2): no ORION o Donchian existe só
como **filtro de entrada** da variante TrendRSI-Breakout V2 (BTC 1h,
`close > max(high, 20 anteriores)`, causal), sem banda inferior e sem
saída por rompimento — não é um "sistema Donchian" simétrico. Resultado
no desenvolvimento (24 meses, custos incluídos): **descartada, falhou nos
7 critérios pré-registrados**. O filtro cortou trades (379 → 224) e a
perda total caiu por menos taxas/exposição, **não por trades melhores**:

| Métrica (BTC 1h, desenvolvimento) | V2 com Donchian | v1 sem Donchian |
|---|---:|---:|
| Expectância/trade | **−0,23%** | −0,17% |
| Profit Factor | 0,73 | 0,79 |
| R1 (valor-p) | **0,7433** | 0,5055 |
| Taxa de acerto | 0,317 | 0,280 |
| Retorno bruto | +9,07% | +44,57% |

Ou seja: a evidência interna é **contrária** — o filtro piorou a
expectância por trade e o R1 (foi pior que ~74% das entradas aleatórias
com as mesmas durações), removendo mais lucro bruto que perda. A
probabilidade a priori de vantagem condicional explorável foi avaliada na
auditoria como baixa: ~10–15% no spot e **5–10% no binário M1** `[OPINIÃO]`.
Isso não proíbe testar Donchian no binário — proíbe **favorecê-lo**:
ele entra como uma hipótese entre alternativas simples, com o mesmo
ônus de prova, parâmetros herdados (N=20) e sem reabrir N após ver dados.

Mecanismos a favor `[HIPÓTESE]`: rompimento após compressão pode marcar
início de movimento direcional; em tendência, rompimento é continuação;
expiração de 15 min dá tempo de continuação superar o reteste inicial.
Contra: em lateralização, toda máxima de N é rompida e revertida (compra
o topo do range repetidamente); em M1 a máxima de 20 min é rompida por
wicks; o sinal chega tarde e a execução real é dentro do minuto
seguinte; regime/volatilidade **na entrada** não separaram resultados no
v1 (tendência −0,55%, n=94, vs. consolidação −0,05%, n=285 — "não
apoiado"), e o regime "vivido durante o trade" que separa bem é
informação pós-entrada, não acionável.

### 6.2 O episódio 16 green / 6 red não é evidência de vantagem

Registro explícito, para não virar premissa: uma sequência manual em demo
de **16 operações vencedoras e 6 perdedoras (n=22, 72,7%)**, com estratégia
não confirmada/registrada de forma reproduzível, **não comprova vantagem**:

- Contra o breakeven de q=0,80 (p*=55,56%), `P(X ≥ 16 | n=22, p=p*) ≈ 7,8%`
  — nem sequer significativo a 5% unilateral, antes de qualquer correção
  por seleção. O IC de Wilson 95% de 16/22 é aproximadamente
  **[51,8%; 86,8%]**: inclui o breakeven e inclui valores perdedores.
- n=22 é duas ordens de magnitude abaixo do piso de poder para EV
  plausível (§1.3). Mesmo se a taxa verdadeira fosse 58% (EV +4,4%),
  sequências assim são comuns por sorte; e se fosse o breakeven, também
  ocorrem ~1 em cada 13 sequências de 22.
- Operação manual em demo carrega seleção invisível: quais sinais foram
  ignorados, quando a sessão começou/parou, payout de demo (que pode
  divergir do live), preço de demo vs. referência, e memória seletiva do
  placar. Sem registro completo e prévio da regra, não há como separar
  habilidade de sorte nem reproduzir a "estratégia".
- Uso correto do episódio: **motivação para formular hipótese testável**
  (ex.: rompimento Donchian simétrico, §16), nunca como estimativa de
  p, nunca como prior forte, nunca como critério de aprovação. Se a
  hipótese for o que a operação manual fazia, ela precisa ser escrita
  como regra causal completa antes do teste — e o teste usa dados novos
  ou desenvolvimento rotulado, sem contar os 22 como amostra.

### 6.3 Como testar rompimento sem se enganar

- Regra simétrica declarada (CALL no rompimento da máxima, PUT no da
  mínima) ou assimétrica justificada antes — não escolher o lado que
  funcionou.
- Entrada causal (candle seguinte), estresse t+1 reportado, cooldown/
  padrão de espaçamento pré-registrado (rompimentos geram rajadas: sem
  regra anti-rajada, o divisor explode e o n_efetivo desaba, §3).
- Comparação obrigatória: (a) contra o nulo R1 circular (§13); (b) contra
  a mesma estratégia sem o filtro de rompimento (ablação) — foi assim que
  a EXP-2 mostrou o filtro piorando a expectância; (c) interação com
  regime/volatilidade **na entrada** apenas se pré-registrada, com a
  ordenação direcional declarada antes (ex.: tendência > consolidação;
  15 > 10 > 5 min), como no desenho da auditoria §3.4.
- Célula lucrativa isolada, sem interação significativa e sem replicação
  em walk-forward, é ruído de subdivisão — registrar e não aprovar.


---

## 7. Tendência, momentum e reversão à média — mecanismos opostos

`[TEORIA]` São as duas famílias direcionais básicas e apostam em sinais
opostos da autocorrelação de curto prazo:

- **Tendência/momentum:** retorno recente positivo prevê continuação no
  horizonte da expiração. Implementações simples: alinhamento/cruzamento
  de EMAs, sinal do retorno acumulado em janela fixa, rompimento (§6).
  Ganha em movimentos direcionais persistentes; perde em lateralização
  (whipsaw) e entra tarde.
- **Reversão à média:** desvio extremo recente prevê retorno parcial.
  Implementações simples: RSI em extremo contra a direção, z-score do
  preço vs. média curta, fechamento fora de banda com retorno. Ganha em
  range; perde de forma concentrada quando o "extremo" é início de
  tendência/salto — no binário a perda por operação é limitada a −1
  stake, mas a taxa de acerto pode ficar abaixo de `p*(q)` por longos
  regimes.

Pontos que a arquitetura precisa respeitar:

1. **Não misturar os dois sem regra de regime pré-registrada.** "Momentum
   quando funciona, reversão quando não" é HARKing. Se houver chaveamento
   por regime, o classificador, o limiar e a ordenação esperada são
   declarados antes e contam na família.
2. `[FATO-ORION]` No spot, TrendRSI (momentum) e MACD BTC 1h foram
   descartados; PETR4/ETH/MXRF11 TrendRSI ficaram "investigar" sem
   evidência suficiente. Nada disso transfere vantagem para M1 binário —
   transfere apenas o ônus: momentum em M1 é hipótese nova, não herança
   de resultado.
3. Em M1, microestrutura cria autocorrelação espúria de curtíssimo prazo
   (bid-ask bounce em ticks; em candles, wicks e arredondamento). Sinal
   de reversão de 1 candle pode ser artefato de medição que a corretora
   (P2/P4) não paga. Por isso reversão exige, mais que momentum, a
   reavaliação em modo-corretora quando ela existir — e, até lá, o
   estresse t+1 e a margem de divergência como incerteza declarada.
4. Horizonte importa: momentum de 5 min com expiração de 15 min e
   momentum de 60 min com expiração de 15 min são hipóteses diferentes.
   Janela do sinal e expiração são declaradas juntas; varrer combinações
   é multiplicar a família.

**Como testar:** as duas famílias como hipóteses separadas e simples
(§16), mesmo protocolo, mesmo padrão de espaçamento, comparação por EV
com IC e R1 — incluindo a possibilidade honesta de ambas reprovarem, que
é o resultado esperado a priori dado o histórico do projeto.

## 8. Volatilidade, regimes e sessão

`[FATO-ORION]` (auditoria §2.3): o regime atual (`ctx-v1`) é binário e
univariado — ADX(14) > 25 tendência, ≤ 25 consolidação; volatilidade
realizada e volume são registrados, não decidem. Não há sazonalidade
intradiária, saltos, transições nem direção (DI) na classificação. Para
M1/binário, as dimensões plausíveis são:

- **Volatilidade realizada** (ex.: desvio dos log-retornos M1 em janela
  fixa, ou ATR normalizado): em vol baixa, o movimento de 15 min é da
  ordem da divergência referência×corretora e o desfecho vira loteria de
  microestrutura; em vol alta, o sinal é maior que o ruído de medição,
  mas picos de vol em cripto coincidem com liquidações/wicks e falsos
  rompimentos. `[HIPÓTESE]` nos dois sentidos — por isso volatilidade
  entra como **estratificação/interação pré-registrada**, não como filtro
  cuja direção se escolhe depois. Mediana de corte só pode vir de janela
  de calibração anterior e congelada, nunca in-sample da janela avaliada
  (regra já adotada no Anexo A da Fase 3).
- **Regime de tendência** (ADX/DI na entrada): ver §4/§6 — plausível,
  evidência interna contrária/nula até aqui, classificador instável.
- **Sessão/horário UTC:** cripto é 24/7, mas liquidez e volatilidade têm
  sazonalidade (sobreposição Europa/EUA etc.). Risco máximo de data
  snooping: 24 horas para minerar. Só em 2–3 blocos pré-registrados,
  como dimensão secundária; e horário interage com payout (se `q` varia
  por horário, a mesma taxa de acerto muda de sinal econômico — medir
  `q_i` por bloco).
- **Saltos/eventos:** releases macro podem cortar payout/suspender
  negociação (fonte secundária, §1.2) e gerar descontinuidades. Sem
  calendário de eventos confiável e pré-registrado, a defesa é
  operacional: AGUARDAR em lacuna/volatilidade extrema definida por
  regra causal simples, registrando a decisão — não "prever notícia".
  Sentimento de notícias/redes sociais como sinal: **rejeitado** nesta
  fase (sem fonte auditável, latência, e nenhuma evidência interna).

**Custo de estratificar:** cada regime novo multiplica células e divide a
amostra. Com os pisos de poder do §1.3, aprovação **por célula** é
inviável em prazo razoável (auditoria §3.4.6: ~11 anos/célula a
5 trades/dia para EV=+4,4% em 8 células). O desenho viável é: hipótese
agregada primária + **um** teste de interação pooled pré-registrado
("o condicionamento melhora a EV?"), células como descritivas. Quem
promete "o motor aprende em qual regime operar" com dezenas de operações
por regime está prometendo subdivisão de ruído.

**Rejeitados por ora:** BOCPD/detectores de drift como gatilho de trade
(auditoria: incerto como diagnóstico, improvável como gerador de
vantagem; latência de detecção vs. expiração de 15 min); HMM/regimes
latentes estimados in-sample; GARCH como sinal direcional (volatilidade
não é direção). Como **monitor** de degradação/alerta, drift pode ser
revisitado depois que existir sinal — não antes.

## 9. Filtros de lateralização e de falsos rompimentos

A intuição "não operar em lateralização" é correta como princípio — o
ORION deve saber quando **não** operar — mas cada filtro concreto já
testado no projeto falhou em demonstrar valor: `[FATO-ORION]` ADX na
entrada e volatilidade na entrada foram testados como filtros e
rejeitados no diagnóstico que gerou a V2; o filtro Donchian, criado para
evitar entradas em range, piorou a expectância (§6.1). Filtros candidatos
e seu ônus:

| Filtro | Ideia | Risco/limitação | Ônus de prova |
|---|---|---|---|
| ADX > limiar | Só tendência forte | Atrasado; limiar convencional; evidência interna nula na entrada | Interação pré-registrada, limiar congelado (25, `ctx-v1`) |
| Largura de banda / compressão | Rompimento após squeeze | Mecanismo de timeframe maior; em M1 compressão dura minutos | Definir compressão causalmente; testar ordenação declarada |
| Volume de confirmação | Rompimento com participação | Volume de uma venue; semântica de zero (P-39) | Ablação: com vs. sem, mesmo tudo o resto |
| Fechamento além da banda por margem (buffer em ATR/bps) | Evitar rompimento por wick | Buffer é parâmetro novo; margem grande = entrada ainda mais tarde | Buffer pré-registrado em unidade de volatilidade, sem varredura |
| Reteste confirmado | Entrar após retorno ao nível | Consome expiração; definição subjetiva se não algorítmica | Regra causal completa + custo de oportunidade medido (sinais perdidos) |
| Cooldown / anti-rajada | Um sinal por episódio | Reduz frequência bruta | Não é filtro de qualidade: é desenho estatístico (§3); medir divisor com/sem |
| Payout mínimo `q_min` | Não operar payout ruim | Se `q` baixo coincide com sinal bom, vira seleção; limiar arbitrário | Justificar por EV: operar só se `p_prevista > p*(q)+margem` (§11), não por número solto |

Regra geral: filtro novo = hipótese nova. Entra com ablação (mesma
estratégia com e sem filtro, fora da amostra) e conta na família. Filtro
que só reduz trades sem melhorar EV/trade fora da amostra é custo de
complexidade — foi exatamente o diagnóstico da EXP-2. **AGUARDAR por
qualidade de dado** (lacuna, candle incompleto, volume inválido, dado
velho, payout/recusa) não é filtro de estratégia: é pré-condição, sempre
ligada, e suas ocorrências são registradas (decisões perdidas podem ser
selecionadas por volatilidade — teste de viés tipo C-OP6).

## 10. Combinar sinais sem dupla contagem de evidências correlacionadas

`[TEORIA]` Se três indicadores derivados dos mesmos retornos recentes
"concordam", isso não são três evidências independentes: é a mesma
evidência com três nomes. Erros clássicos a proibir por desenho:

- **Naive Bayes / soma de log-odds** assumindo independência entre
  EMA, MACD, RSI, ADX, Donchian: infla a probabilidade prevista para
  perto de 0/1 e destrói a calibração (§11).
- **Score por votação** (2 de 3 indicadores) sem medir a correlação dos
  votos: o limiar vira parâmetro escondido e a "confirmação" é mecânica.
- **Empilhar filtro sobre filtro** até o backtest ficar bonito: cada
  camada corta trades e adiciona grau de liberdade; sem ablação por
  camada, não se sabe qual camada (se alguma) carrega sinal.

Desenhos defensáveis, em ordem de preferência nesta fase:

1. **Uma hipótese, um mecanismo** (§16): combinação só via interação
   pré-registrada única (ex.: rompimento × regime), testada como
   interação, não como soma de scores.
2. **Modelo probabilístico único e simples** (ex.: regressão logística
   com poucas features declaradas, regularização declarada), treinado só
   em janela anterior, avaliado por Brier/log-loss e EV fora da amostra
   em walk-forward com purge/embargo (§13). Features colineares devem
   ser removidas por regra prévia, não por seleção olhando o teste.
   Com a amostra efetiva disponível, modelo com dezenas de features é
   overfitting garantido — **rejeitado** nesta fase (inclui gradient
   boosting/redes como primeira versão).
3. **Ensemble de estratégias** só depois que cada membro tiver evidência
   própria fora da amostra; média de estratégias reprovadas não cria
   vantagem, cria correlação de perdas. Meta-labeling (modelo secundário
   que filtra sinais do primário) idem: `[FATO-ORION]` auditoria julga
   improvável/prematuro sem estratégia primária aprovada — empilha ruído
   sobre ruído. **Rejeitado por ora.**
4. Multiagentes "especialistas" votando: auditoria julga prematuro —
   arquitetura é teatro sem árbitro independente; o que presta já existe
   como processo (pré-registro + auditoria). **Rejeitado** como mecanismo
   de sinal.

**Como testar combinação:** sempre contra os componentes isolados e
contra o nulo, fora da amostra, com a família contando cada combinação
tentada. Utilidade demonstrável = EV/Brier melhor que o melhor componente
isolado, não apenas melhor que zero.


---

## 11. Modelos probabilísticos e calibração

CALL/PUT/AGUARDAR com expiração é aposta probabilística: a decisão
racional é operar só se a probabilidade prevista, **calibrada**, superar
o breakeven da operação com margem: `p_prevista > p*(q_i) + margem`, onde
a margem absorve divergência/latência/incerteza (§2). Sem probabilidade
calibrada, esse limiar não existe e "confiança do sinal" é adjetivo.
`[FATO-ORION]` (auditoria §2.7): hoje não há calibração nenhuma no ORION —
estratégias emitem sinais discretos e a V2.2 trabalha com `p_cond`
observada, não prevista.

### 11.1 Estimar p com amostra pequena: shrinkage, não frequência crua

- **Frequência crua** `k/n` com n pequeno é estimador de variância enorme
  e viés de seleção quando reportada só para a melhor célula/estratégia.
  16/22 = 72,7% é o exemplo (§6.2): IC de Wilson 95% ≈ [51,8%; 86,8%].
- **Intervalo de Wilson** `[TEORIA]`: intervalo para proporção com boa
  cobertura em n pequeno e p perto das bordas — mas pressupõe observações
  independentes. Com sobreposição, usar n_efetivo ou bootstrap por
  blocos; Wilson sobre n bruto é proibido pelo mesmo motivo do §3
  (V2.2 R2). Wilson descreve incerteza; não cria probabilidade prevista
  calibrada para a próxima operação.
- **Beta shrinkage (prior conjugado)** `[TEORIA]`: prior
  `Beta(α, β)` centrado no breakeven `p*(q_nominal)` com força
  `m = α+β` pré-registrada; após k vitórias em n operações (efetivas),
  média posterior `(k+α)/(n+m)`. Com m grande, amostras pequenas quase
  não movem a estimativa — que é o comportamento honesto. Exemplo
  (16/22, prior centrado em 55,56%): m=10 → 67,4%; m=50 → 60,8%;
  m=100 → 58,7%. A escolha de m é decisão de desenho declarada antes
  (sugestão no §16), não parâmetro a ajustar para "liberar" operação.
  Prior centrado em 50% seria errado para decisão: o nulo econômico é
  `p*(q)`, não moeda justa. E posterior de operações sobrepostas deve
  usar n_efetivo, senão o shrinkage é furado pela dupla contagem (§3).
- Atualização sequencial ("aprender a cada operação") só é válida com
  registro completo (inclusive AGUARDAR/recusas), sem apagar operação
  ruim, e com a consciência de que regime muda: posterior antiga com m
  efetivo gigante vira âncora. Janela/desconto temporal é grau de
  liberdade adicional — se usado, pré-registrado e testado fora da
  amostra. Aprendizado contínuo sem essas travas é o mecanismo pelo qual
  o sistema "aprende" o ruído do próprio passado.

### 11.2 Medir calibração: Brier, log-loss e curva de confiabilidade

- **Brier score** = média de `(p_prevista − y)²`, y∈{0,1}: mede
  calibração + discriminação juntas; comparar sempre contra a referência
  climatológica (prever sempre a taxa base / `p*(q)`) — Brier absoluto
  sem referência não diz nada. Decomposição (confiabilidade/resolução/
  incerteza) ajuda a separar "probabilidade honesta" de "sinal que
  discrimina".
- **Log-loss** pune confiança errada com severidade; útil para detectar
  probabilidade inflada por dupla contagem (§10). Sensível a p=0/1 —
  probabilidades previstas devem ser limitadas a intervalo aberto
  declarado.
- **Curva de confiabilidade** (previsto vs. realizado por faixa): com
  amostra pequena, faixas têm poucos pontos e a curva vira ruído com
  aparência de diagnóstico. Reportar n por faixa e IC; não recalibrar
  sobre a mesma amostra que desenhou a curva.
- **Calibração ≠ discriminação ≠ lucro:** um modelo pode ser calibrado
  prevendo sempre ~55% (sem discriminação, sem EV) e pode discriminar
  bem estando descalibrado (ranking bom, limiar de decisão errado).
  Exigir os três: Brier melhor que a referência, calibração por faixa
  compatível, e EV fora da amostra com o limiar declarado.

### 11.3 Platt, isotônica e seus riscos com amostra pequena

- **Platt scaling** (logística sobre o score): 2 parâmetros, relativamente
  estável, mas assume forma sigmoide; com n_efetivo pequeno, os 2
  parâmetros já consomem amostra e a calibração ajustada in-sample
  parece melhor do que é.
- **Regressão isotônica:** não-paramétrica e flexível demais para amostra
  pequena — memoriza degraus do ruído, produz probabilidades extremas
  (0/1) em faixas com poucos pontos e degrada fora da amostra.
  **Rejeitada** até existir amostra efetiva grande e validação temporal
  da própria calibração.
- Regra: calibração é **modelo** — treina em janela anterior, congela,
  avalia em janela posterior (walk-forward, §13), conta na família.
  Recalibrar sobre o período avaliado e reportar o resultado como fora
  da amostra é vazamento.
- Nesta fase, o estimador probabilístico defensável é o mais simples:
  Beta shrinkage por hipótese (§11.1) com prior no breakeven, avaliado
  por Brier contra a referência. Modelo de probabilidade por features
  (logística) é etapa posterior, condicionada a existir sinal.

### 11.4 Dimensionamento não é sinal

Kelly (mesmo fracionário) com p mal calibrado maximiza ruína, não
crescimento (auditoria §2.7). Sem vantagem demonstrada, dimensionamento
ótimo é **zero** (AGUARDAR). Risco fixo pequeno por operação e limites de
perda são travas de sobrevivência para quando houver candidato aprovado
— e o `RiskManager` precisa estar ligado ao caminho de decisão antes de
qualquer avanço operacional (ressalva I-09 da Fase 3: hoje o motor não o
consulta). Probabilidade de ruína sob dependência (rajadas) é maior que
sob independência: o divisor d (§3) entra também aqui.

## 12. Seleção de modelos, overfitting e múltiplas tentativas

`[TEORIA]` + `[FATO-ORION]` (auditoria §2.8): o ORION já é forte aqui —
família declarada (m=15 no spot), Holm, R1, pré-registro, holdout fechado,
append-only. As lacunas são conhecidas e quantificadas; a Fase 4 herda
as regras e os cuidados:

1. **Família é tudo que foi tentado**, incluindo variantes descartadas,
   parâmetros olhados, células examinadas e "olhadas" informais que
   moldaram a próxima hipótese (ressalva I-73: família formal m=15 vs.
   intervalo histórico 122–136 de olhares/cálculos; governança de
   valores-p exploratórios ainda incompleta). Livro-razão append-only de
   tentativas, com método/contexto/resultado/decisão — inclusive as que
   não terminam em decisão.
2. **Correção por multiplicidade:** Holm dentro da família primária
   declarada; reportar valores-p brutos e corrigidos. Família secundária/
   exploratória (ex.: expirações 5/10 min) tem correção própria e **não
   aprova** nada.
3. **HARKing** (hipótese depois do resultado): o antídoto é pré-registro
   congelado — regra, parâmetros, células, família, critérios de
   aprovação/reprovação/SEM EVIDÊNCIA escritos antes de qualquer cálculo
   sobre os dados de avaliação. Hipótese nascida de diagnóstico (como a
   V2 Donchian) é legítima **se** o teste for em dados não usados no
   diagnóstico ou rotulado como desenvolvimento.
4. **Seleção do melhor entre muitos** enviesa qualquer métrica reportada
   (winner's curse): a melhor célula/estratégia no desenvolvimento tem
   EV esperada menor fora da amostra. Por isso aprovação exige
   replicação em walk-forward/forward, não só IC no desenvolvimento.
5. **PBO/CPCV:** `[FATO-ORION]` auditoria: purged/embargo é promissor e
   barato; PBO/CPCV são prematuros com a amostra atual (poucas partições
   → estimador é ruído com aparência científica). PBO como diagnóstico
   futuro, condicionado a gate de partições; CPCV adiado. Implementar
   agora seria complexidade decorativa.
6. **Otimização de parâmetros** (grid/random search sobre janelas e
   limiares) é **rejeitada** nesta fase: com sinal não demonstrado,
   otimizar é minerar ruído e inflar a família invisível. Parâmetros são
   herdados/convenções declaradas (§16); sensibilidade a parâmetro é
   diagnóstico reportado, não busca do melhor.
7. RL, redes profundas, meta-labeling, multiagentes: rejeitados por
   premissa (auditoria Parte 1) — sem sinal validado e sem amostra,
   sobreajuste quase garantido. A ordem é sinal primeiro, tecnologia
   depois.

**Critério de parada honesto:** se as hipóteses mínimas (§16) reprovarem
ou ficarem SEM EVIDÊNCIA com o desenho pré-registrado, o resultado é
registrado como experimento concluído — não se abre nova rodada de
variantes sobre os mesmos dados até "achar" uma que passe. Nova hipótese
exige mecanismo novo declarado e, preferencialmente, dados novos.

## 13. Validação temporal: walk-forward, purge/embargo, leakage e R1

### 13.1 Walk-forward e vazamentos a fechar

`[FATO-ORION]` O walk-forward do spot recalcula indicadores por janela,
warm-up nunca pontuado, regras fixas sem reotimização — base sólida.
Lacunas para o binário M1 (auditoria §1.3):

- **Purge:** remover do treino/calibração amostras cuja janela de rótulo
  (entrada→expiração) ou de indicador sobrepõe o teste. Em M1 com
  expiração de 15 min, qualquer operação cuja expiração cruza a fronteira
  treino/teste é excluída do teste (embargo de expiração).
- **Embargo:** gap entre fim do treino/calibração e início do teste,
  dimensionado pela memória máxima dos indicadores + expiração (ex.:
  janela Donchian 20 + D=15 → embargo ≥ 35 min; na prática, fronteiras
  por dia simplificam e alinham com bootstrap por blocos-dia). Hoje o
  WF do spot não tem gap — fechar isso é higiene barata e recomendada.
- **Leakage clássicos a auditar em cada implementação:** indicador usando
  candle corrente incompleto; entrada no close que gerou o sinal;
  mediana/limiar de regime calculado in-sample; normalização (z-score,
  volatilidade) com janela centrada ou com dados futuros; calibração de
  probabilidade sobre o período avaliado; seleção de ativo/horário/
  expiração pelo resultado; regime classificado pelo comportamento
  **durante** a operação em vez de na entrada; payout médio no lugar de
  `q_i`; empates excluídos sem declarar `e`.
- **Forward/paper** é o teste que importa e ainda não rodou para o
  binário: regras congeladas, registro append-only de cada decisão
  (inclusive AGUARDAR/recusa/perdida), quatro preços quando existirem,
  `q_i`, latência e idade do dado por decisão. Sem isso, "validação" é
  só desenvolvimento com outro nome.

### 13.2 R1: circular primário, blocos-dia sensibilidade, uniforme condenado

`[FATO-ORION]` (V2.2 §4, estudo ampliado R_ds=500, 5 cenários nulos): o
R1 testa habilidade contra um nulo que preserva a estrutura dos sinais
(rajadas, seleção, regime) destruindo só o alinhamento sinal→retorno.

- **Deslocamento circular (b) — primário recomendado:** preserva a
  sequência inteira de sinais; payout do **instante sorteado** `q(entry*)`.
  FP pontual 0,034–0,052 nos 5 cenários, compatível com o nominal 5%.
- **Permutação de blocos-dia (c') — sensibilidade obrigatória:** idem,
  payout do instante; empiricamente equivalente ao circular nestes
  cenários (diferenças pareadas indistinguíveis de zero). A escolha do
  circular como primário é, por ora, princípio (preservação total da
  sequência), não evidência de FP.
- **Uniforme (a) — condenado:** destrói rajadas/seleção; FP 0,126–0,288
  (2,5×–5,8× o nominal) em todos os cenários. Não usar como decisório;
  no máximo contraste rotulado.
- **Payout viajando com a aposta — condenado:** manter o `q` original ao
  re-sortear a entrada quebra `Cov(p,q)` e infla FP até 0,410–0,520 sob
  regime longo. Em nenhum método o payout viaja com o sinal; sem série
  `q(t)` por instante elegível, o R1 fica restrito a células de payout
  aproximadamente constante.
- **Nenhum método está aprovado ainda:** falta repetir cenários-chave com
  R_ds=2.000 (o gate a R_ds=500 reprova método bom em ~45% dos estudos),
  o stress de regime de taxa de sinais de vários dias e equivalência em
  células reais (V2.2 §4.8). A arquitetura deve tratar o R1 binário como
  "recomendado, aguardando aprovação", versionando o método usado em cada
  avaliação.

### 13.3 Bootstrap: subcobertura conhecida (I-69) e BB dia

`[FATO-ORION]` Dois fatos distintos, não confundir:

- **Bootstrap do spot (I-69):** IC nominal de 90% com cobertura global
  medida **0,868** (n=1.000 simulações, EP 0,0095; piores cenários:
  assimétrico 0,840, poucos meses 0,830). É subcobertura leve e
  anticonservadora: quem lê "90%" exato está otimista em ~3 pp, e mais
  na fronteira de amostra pequena/cauda pesada. O Atlas contestou tratar
  o IC como calibrado; a limitação deve ser exibida onde o IC for
  reportado. Simulação sem dependência real — em dados reais pode ser
  pior.
- **Bootstrap por blocos-dia do binário (BB dia, V2.2 §4.7):** cobertura
  apertada a R=2.000 de 0,890 (S0) e 0,883 (S3) para IC 90% — dentro da
  faixa de critérios reformulados nesses cenários, o que **não** aprova
  o método (faltam cenários S4/S7 e o estudo completo; em S7 nenhum
  método passou na V2.1). O número antigo 0,855 não pode ser citado como
  evidência nem a favor nem contra (código do piloto inexistente).

Regras para a Fase 4: unidade de reamostragem = bloco temporal na escala
da dependência demonstrada (dia como padrão inicial no M1), nunca trade
individual sobreposto; reportar cobertura conhecida/limitação junto do
IC; IC inferior > 0 é condição necessária, nunca suficiente sozinha
(exige R1 corrigido + interação quando condicional + replicação WF).


---

## 14. Síntese por componente candidato

Para cada componente: justificativa, como testar, utilidade demonstrável.
"Utilidade demonstrável" = o que precisa acontecer fora da amostra para o
componente merecer existir; se não acontecer, remove-se.

| Componente | Justificativa | Como testar | Utilidade demonstrável |
|---|---|---|---|
| Regra de sinal simples (1 mecanismo) | Sem sinal não há o que ampliar (§0) | Pré-registro + EV/n_efetivo + R1 circular + WF (§13) | EV > 0 com IC inferior > 0 e R1 corrigido < 0,05 fora da amostra |
| AGUARDAR por qualidade de dado/payout/recusa | Saber não operar; evitar seleção silenciosa | Registrar ocorrências; teste de viés (perdidas × volatilidade) | Amostra de decisões completa e auditável; sem viés de seleção demonstrado |
| Cooldown anti-sobreposição | Controlar divisor d e risco por episódio (§3) | Medir divisor no padrão com/sem; comparar n_efetivo/dia | n_efetivo por dia maior ou igual com risco menor; divisor medido, não assumido |
| Beta shrinkage p/ probabilidade | Decisão exige p calibrada vs. `p*(q_i)` (§11) | Brier vs. referência em WF; curva de confiabilidade com n/faixa | Brier melhor que referência e limiar de decisão com EV fora da amostra |
| Estratificação regime/vol/sessão (1 interação) | Mecanismo pode ser condicional (§8) | Teste de interação pooled pré-registrado; células descritivas | Interação significativa na ordenação declarada + replicação WF |
| Filtro anti-lateralização (1, se houver) | Evitar whipsaw/falso rompimento (§9) | Ablação com/sem fora da amostra | EV/trade melhor com filtro, não só menos trades |
| R1 circular + blocos-dia | Nulo que preserva estrutura do sinal (§13.2) | Estudo de FP/cobertura (R_ds=2.000 pendente) | FP compatível com nominal nos cenários; método versionado |
| Bootstrap por blocos-dia | IC honesto sob dependência (§13.3) | Cobertura em sintético + limitação I-69 exibida | Cobertura dentro da faixa declarada nos cenários exigidos |
| Registro 4 preços + `q_i` + latência | Sem P2/P4 não há veredito operacional (§2) | Reavaliação pareada referência×corretora | `C_div`/`C_lat` medidos com IC, por escopo do candidato |
| RiskManager no caminho de decisão | Freio precisa de pedal (I-09) | Testes de bloqueio no caminho de recomendação | Nenhuma recomendação elegível sem passar pelo risco |
| Monitor de degradação/drift | Detectar quebra de regime/desempenho | Alertas investigativos, limiares declarados provisórios | Alerta precede perda relevante sem virar gatilho automático |
| Modelo logístico simples (etapa posterior) | Combinar poucas features sem dupla contagem (§10) | WF com purge/embargo; Brier/EV vs. componentes | Melhor que melhor componente isolado fora da amostra |

## 15. O que foi rejeitado e por quê (sem complexidade decorativa)

| Rejeitado (nesta fase) | Motivo |
|---|---|
| Favorecer Donchian / reabrir N / células pós-resultado | Evidência interna contrária (§6.1); N e células novos = overfitting |
| Tratar 16/6 em demo como evidência/prior | n=22, IC inclui breakeven, seleção invisível (§6.2) |
| Meta de taxa de acerto (80/90/100%) | Acerto sem payout é órfão; critério é EV (§1) |
| Payout médio + binomial | Erro demonstrado sob Cov(p,q) adversa (§1.2) |
| Wilson/IC sobre n bruto sobreposto | IC ~3,25× estreito demais no limite 1/min (§3) |
| R1 uniforme; payout viajando com aposta | FP inflada demonstrada (§13.2) |
| Empilhar indicadores correlatos / votação / naive Bayes | Dupla contagem de evidência (§10) |
| Padrões complexos de price action sem regra causal | Subjetividade = lookahead (§5) |
| Otimização/varredura de parâmetros | Mineração de ruído sem sinal (§12) |
| Meta-labeling, RL, redes profundas, boosting inicial | Premissa ausente: sem sinal/amostra (auditoria Parte 1) |
| Multiagentes como mecanismo de sinal | Teatro sem árbitro independente (auditoria) |
| BOCPD/HMM/GARCH como gatilho direcional | Diagnóstico incerto; latência vs. expiração (§8) |
| PBO/CPCV agora | Amostra insuficiente; ruído com aparência científica (§12) |
| Isotônica p/ calibração agora | Memoriza ruído em amostra pequena (§11.3) |
| Kelly (integral ou como "sinal") | p descalibrado → ruína; sem vantagem, tamanho ótimo = 0 (§11.4) |
| Notícias/sentimento/book da corretora como sinal | Sem fonte auditável; OTC sem book externo (§2.3, §8) |
| Aprender/atualizar estratégia automaticamente | Sem validação, aprende o próprio ruído; mudança exige pré-registro + aprovação |
| Operar/recusar sem registrar | Seleção invisível destrói qualquer estimativa (§1.2, §9) |

Rejeição é **nesta fase e com a evidência atual**. Qualquer item pode ser
reaberto com mecanismo novo declarado, gate de amostra cumprido e
pré-registro — nunca por insistência sobre os mesmos dados.

## 16. Conjunto mínimo de estratégias-hipótese recomendado

Princípio: poucas hipóteses simples, mecanismos distintos (incluindo
opostos), parâmetros herdados/convenções declaradas **antes** de testar,
Donchian sem favorecimento, e controles nulos explícitos. Isto é
**sugestão de pré-registro para aprovação**, não autorização de execução.

### 16.1 Protocolo comum sugerido (vale para todas)

- **Ativo primário:** BTC-USD M1 (referência Coinbase); ETH-USD como
  replicação secundária rotulada (não soma amostra com BTC como se fosse
  o mesmo ativo; correlação BTC×ETH impede tratar como independentes).
- **Expiração primária:** 15 min (hipótese principal herdada). 5 e 10 min:
  família secundária exploratória, correção própria, sem poder de aprovar;
  ordenação direcional pré-declarada para mecanismos de continuação:
  15 > 10 > 5.
- **Causalidade:** sinal só com candle M1 fechado; entrada de referência
  no open do candle seguinte; estresse t+1 sempre reportado. Candle
  corrente incompleto nunca gera sinal.
- **Padrão primário anti-sobreposição:** após um sinal, cooldown até a
  expiração (nova entrada só ≥ 15 min depois) — padrão espaçado, divisor
  esperado próximo de 1 a **medir** no padrão real (§3). Sem cooldown =
  sensibilidade exploratória.
- **AGUARDAR obrigatório:** lacuna de candles na janela do indicador,
  warm-up insuficiente, volume zero/ausente conforme semântica da fonte
  (P-39), dado velho além de limiar declarado, e — quando houver
  corretora — payout/recusa/suspensão registrados como categoria própria.
- **Estatística primária:** EV por operação com `q_i` (ou cenário q fixo
  rotulado enquanto só houver referência), teste de EV com n_efetivo,
  IC por bootstrap em blocos-dia com limitação I-69 exibida, R1 circular
  primário + blocos-dia sensibilidade, Holm na família primária.
- **Probabilidade/decisão:** Beta shrinkage por hipótese, prior centrado
  em `p*(q_nominal)` com força **m = 100** sugerida (declarada, sem
  tuning; sensibilidade m=50/200 apenas reportada), atualizado só com
  operações efetivas completas. Em desenvolvimento, o sinal da regra é a
  hipótese sob teste; o limiar probabilístico `p > p*(q_i) + margem` só
  vira gate de decisão em forward, com margem declarada a partir de
  `C_div`/`C_lat` medidos — enquanto não medidos, margem é incerteza
  declarada, não número inventado.
- **Família primária sugerida:** 4 hipóteses (§16.2) × BTC × 15 min =
  **m = 4** (+ agregado de cada uma já é o teste). ETH, 5/10 min e
  estratificações são famílias secundárias/exploratórias rotuladas.
  Qualquer hipótese adicional entra no livro-razão e na correção.
- **Critérios escritos antes:** aprovação de hipótese exige conjuntamente
  EV > 0 com IC inferior > 0, R1 Holm < 0,05, replicação em walk-forward
  (maioria das janelas e agregado), n_efetivo mínimo declarado para a EV
  alvo (§1.3) e — se condicional — interação significativa. Abaixo do
  n mínimo: **SEM EVIDÊNCIA** (não "reprovado", não "promissor").
  Aprovação em referência ≠ aprovação operacional (§2).

### 16.2 As quatro hipóteses mínimas

| ID | Mecanismo | Regra causal sugerida (parâmetros congelados) | Por que está no conjunto |
|---|---|---|---|
| **H-BIN-1** | Rompimento Donchian simétrico | CALL se close M1 > máxima dos highs dos 20 candles anteriores; PUT se close < mínima dos lows dos 20 anteriores. N=20 herdado da EXP-2/literatura, sem tuning | Testa a hipótese motivadora **sem favorecimento** e de forma simétrica (a V2 spot era só filtro de compra); evidência prévia contrária registrada (§6) |
| **H-BIN-2** | Momentum/tendência EMA | CALL se EMA9 > EMA21 no candle fechado e o cruzamento/alinhamento for o evento declarado no pré-registro (uma das duas formas, escolhida antes); PUT espelhado. EMA 9/21 herdadas do TrendRSI | Alternativa simples de continuação sem rompimento; separa "tendência" de "rompimento" |
| **H-BIN-3** | Reversão à média RSI | CALL se RSI14 ≤ 30; PUT se RSI14 ≥ 70, no candle fechado. Limiares convencionais declarados | Mecanismo oposto: se o M1 reverte, momentum deve falhar e esta deve aparecer — e vice-versa; protege contra viés de confirmação |
| **H-BIN-4** | Rompimento condicional a regime (interação) | H-BIN-1 **somente** quando ADX14 > 25 na entrada (`ctx-v1` congelado); fora disso AGUARDAR | Única interação pré-registrada; testa a pergunta condicional que a EXP-2 deixou, com ordenação declarada (tendência > consolidação) e ablação contra H-BIN-1 |

**Controles obrigatórios (não são estratégias):** (a) nulo R1 circular/
blocos-dia sobre os mesmos sinais; (b) taxa base do período (fração de
janelas de 15 min de alta) para Brier/referência; (c) ablação de H-BIN-4
vs. H-BIN-1. Sem controle, "lucrativo no desenvolvimento" não significa
habilidade.

**O que deliberadamente ficou fora do conjunto mínimo:** MACD (dupla
contagem sobre EMA e histórico descartado), volume como confirmação
(viraria 5ª hipótese/interação — só com pré-registro próprio), squeeze/
Bollinger, sessão/horário como gate, qualquer parâmetro otimizado. Se o
conjunto mínimo reprovar/ficar sem evidência, a conclusão registrada é
essa; ampliar o conjunto exige mecanismo novo e dados novos, não
reciclar os mesmos 45 dias de desenvolvimento (ver `FASE4_DADOS_M1.md`:
45 dias servem para engenharia e desenho, não para provar EV).

## 17. O que esta pesquisa não conclui — perguntas abertas

1. Qual é o divisor de dependência do candidato real e sua `Cov(p,q)`
   real? (V2.2 §9.1–9.2 — só medição no padrão/forward responde.)
2. Qual é a divergência referência×corretora (`C_div`) e a curva de custo
   de latência? Sem P2/P4, M_total continua ilustrativo (§2).
3. A política oficial da corretora confirma payout cortado/suspensão em
   eventos, regra de liquidação e termos sobre coleta/automação?
   (Fonte secundária até aqui — confirmar no oficial antes de virar
   premissa.)
4. R1 circular/blocos e BB dia cumprem os critérios no estudo completo
   (R_ds=2.000, stress de taxa de sinais, S4/S7)? (§13)
5. Poder 80% vs. 90%, unilateral vs. bicaudal, e como tratar IC largo do
   estresse a baixa frequência — decisões de escopo Atlas/Kauã (V2.2 §9).
6. Existe sinal algum em M1 com EV detectável em prazo razoável? A
   resposta honesta hoje é: **não demonstrado** — e o desenho acima é
   para poder responder "não" com a mesma qualidade com que responderia
   "sim".

---

*Fim da pesquisa técnica. Documento irmão: `docs/FASE4_DADOS_M1.md`
(dados empíricos Coinbase M1, limitações de fonte e manifesto da coleta).*
