# Proposta — hipótese experimental: variante TrendRSI com filtro de breakout

**Data:** 06/12/2026. **Autorização:** Atlas (06/12/2026) —
preparação de UMA única hipótese experimental, **sem executar
backtest nesta etapa**. Holdout fechado. Estratégias v1 intactas.
Nenhuma segunda variante. Nenhuma alteração sem aprovação.
**Esta proposta não executa nada: é apenas o registro da
hipótese, da regra e dos critérios, para aprovação antes de
qualquer teste.**

## 1. Hipótese objetiva e justificativa nos dados

**Hipótese:** Uma variante do TrendRSI que só entra quando o
preço rompe a máxima dos 20 períodos anteriores (breakout)
evita as entradas dentro de consolidações que causam a maior
parte das perdas do TrendRSI v1 — e, por isso, apresenta
expectância líquida positiva e vantagem estatística no
desenvolvimento do BTC 1h, onde o v1 falhou.

**Justificativa nos dados (diagnósticos já executados):**

- O TrendRSI v1 no BTC 1h perdeu −5.364 no desenvolvimento
  (379 trades, PF 0,79, taxa de acerto 0,28).
- A perda se concentra em consolidações: 252 trades viveram em
  consolidação (ADX médio ≤ 25), com 15% de acerto e P&L de
  −15.482 — quase 3x o P&L total da estratégia. E essa perda é
  difusa (os 3 maiores trades são só 9% do P&L do balde), ou
  seja, é um padrão sistemático, não outliers (auditoria
  metodológica, 06/12/2026).
- O mecanismo é conhecido: dentro de uma consolidação, EMA9 e
  EMA21 ficam próximas e se cruzam com frequência em movimentos
  pequenos — a regra v1 compra dentro do range e vende logo
  depois, no sentido oposto. O diagnóstico de frequência mostrou
  que o TrendRSI diário gera 194 a 293 sinais BUY que viram 12
  a 16 trades (a regra passa a maior parte do tempo
  posicionada); no BTC 1h, o mesmo mecanismo opera em escala
  maior (5.560 sinais BUY, 379 trades).
- O que **não** funciona como filtro, segundo os diagnósticos:
  o ADX na entrada (tendência −0,55% vs consolidação −0,05%
  no TrendRSI — veredito NÃO APOIADO) e a volatilidade na
  entrada (alta −0,22% vs baixa −0,14% — sem diferença). Por
  isso a variante **não** usa ADX nem volatilidade como filtro.

**O que provaria a hipótese errada:** se a variante, testada
conforme §5–§7, tiver expectância líquida ≤ 0, ou PF ≤ 1, ou
retorno médio no walk-forward ≤ 0, ou bootstrap com limite
inferior ≤ 0, ou R1 com p ≥ 0,05, ou menos de 20 trades no
teste — a hipótese é descartada. Ela pode falhar de várias
formas, e qualquer uma delas basta.

## 2. Regra exata da única variante proposta

Nome: **TrendRSI-Breakout** (V2). É o TrendRSI v1 com **um**
filtro adicional na entrada. Todo o resto é idêntico ao v1.

- **BUY** se, na linha *i*:
  - EMA9(*i*) > EMA21(*i*), **e**
  - 30 < RSI14(*i*) < 70, **e**
  - volume_ratio(*i*) ≥ 0,5, **e**
  - **close(*i*) > max(high(*i*−20 : *i*))** — o fechamento
    rompe a máxima dos 20 períodos anteriores (o máximo é
    calculado sobre as 20 linhas *anteriores* à linha atual,
    sem incluir a linha atual).
- **SELL** se EMA9(*i*) < EMA21(*i*). (Inalterado — a saída não
  tem filtro de breakout.)
- **Caso contrário: WAIT.** NaN em qualquer indicador → WAIT.
  Volume zero nunca é BUY (regra do v1, mantida).
- **Execução:** o sinal da linha *i* executa no fechamento da
  linha *i*+1 (mesma regra do backtest v1). Long-only, uma
  posição por vez, capital integral por trade.
- **Causalidade:** a regra usa só dados até o fechamento da
  linha *i* (o máximo dos 20 períodos anteriores exclui a linha
  atual). Nenhum dado futuro.

**Alternativas consideradas e rejeitadas:**

- Filtro ADX > 25 na entrada: rejeitado — a auditoria mostrou
  que o limiar não tem consistência (o Atlas proibiu
  explicitamente essa variante).
- ADX crescente (ADX hoje > ADX 5 períodos atrás): rejeitado —
  é indireto (mede a variação da força da tendência, não se o
  preço saiu do range) e não está ligado ao mecanismo de falha
  observado (comprar dentro do range).
- Separação mínima entre EMA9 e EMA21: rejeitado — o limiar
  seria arbitrário e a separação não garante que o preço saiu
  do range (as EMAs podem se afastar dentro de um range amplo).

## 3. Ativo e timeframe escolhidos

**BTC 1h** (Coinbase, desenvolvimento dez/2023–dez/2025,
17.544 linhas). Justificativa: é o único ativo/timeframe com
amostra suficiente para avaliar uma variante (379 trades do
TrendRSI v1 no desenvolvimento; 72 do MACD). As séries diárias
têm 12 a 16 trades do TrendRSI e 2 a 4 do MACD — qualquer
variante nelas seria não-avaliável. Os achados de regime que
motivam a hipótese foram medidos no BTC 1h. Nenhuma afirmação
de generalização para outros ativos ou timeframes.

## 4. Indicadores e parâmetros fixos, sem otimização

- EMA9, EMA21 (pandas ewm, adjust=False — como no v1).
- RSI14 (Wilder — como no v1).
- volume_ratio = volume / SMA20 do volume (como no v1).
- **Donchian 20 períodos** (máxima dos 20 períodos anteriores).
  Período convencional do canal de Donchian, escolhido antes de
  qualquer teste — **não ajustado aos dados**. Nenhum outro
  período será testado.
- Warm-up: 250 candles (nunca avaliados).
- Custos: fee 0,1% por lado + slippage 5 bps (estimativas, como
  no lab).
- Parâmetros do v1 (EMA 9/21, RSI 14, volume_ratio 0,5):
  **inalterados**.

Nenhum parâmetro será otimizado. Se a variante falhar, ela
falha — não haverá ajuste.

## 5. Critérios de aprovação e descarte definidos antecipadamente

Avaliação: `walk_forward_lab` no desenvolvimento apenas
(holdout fechado), com os custos do §4. Critérios de aprovação
— a variante só avança se cumprir **todos**:

1. Expectância líquida positiva no desenvolvimento.
2. Walk-forward: ≥ 20 trades no teste, PF > 1,2, retorno médio
   > 0 e maioria das janelas lucrativas.
3. Bootstrap em blocos: IC 90% da expectância com limite
   inferior > 0, com ao menos 12 meses completos de entradas.
4. R1: valor-p < 0,05.
5. Valores-p binomiais corrigidos (Bonferroni/Holm, §6).
6. Calmar positivo e drawdown máximo reportado.
7. Superação do v1: retorno líquido e PF da variante maiores
   que os do TrendRSI v1 no mesmo desenvolvimento e com os
   mesmos custos (o v1 teve PF 0,79 e retorno médio no teste de
   −5,80% — a variante precisa ser melhor que a linha de base
   que ela substitui).

**Descarte:** se qualquer critério falhar — ou se a variante
produzir menos de 20 trades no teste — o veredito é
**DESCARTAR** (ou SEM EVIDÊNCIA, se a amostra for insuficiente
para julgar). Não haverá segunda variante nem ajuste de
parâmetros.

**Importante:** um resultado positivo no desenvolvimento
**não aprova** a variante. Ele apenas justificaria pedir ao
Atlas a validação no holdout — que continua fechado e exige
autorização separada. O teste no desenvolvimento pode descartar
a variante; só o holdout pode aprová-la.

## 6. Família de testes e correção para múltiplas comparações

- Família pré-registrada: **esta variante, sozinha (m = 1)** —
  uma única hipótese, registrada antes do teste, após o
  fechamento da família da EXP-1 (m = 14, encerrada). O
  valor-p binomial é corrigido por Bonferroni
  (p_adj = min(1, p·1)) e Holm como secundário — sem mudança
  numérica com m = 1.
- Sensibilidade (reportada, não decisória): o mesmo valor-p
  corrigido para m = 15 (as 14 combinações da EXP-1 + esta
  variante), como robustez contra o histórico total de testes
  do projeto.
- R1 e bootstrap seguem as regras corrigidas e documentadas
  (R1: 1.000 simulações, mesmas durações, sem sobreposição,
  sementes fixas; bootstrap: unidade = mês de entrada, 10.000
  reamostragens, mínimo de 12 meses).

## 7. Custos, risco e métricas de avaliação

- **Custos:** fee 0,1% por lado + slippage 5 bps por execução
  (estimativas; o padrão da biblioteca continua zero).
- **Risco:** a avaliação é o backtest do lab (sem módulo de
  risco — a Etapa 5 não está aprovada). Serão reportados:
  drawdown máximo, Calmar (CAGR líquido / |DD máx.|), tempo
  dentro do mercado e B&H diluído (mesma exposição da variante).
  Nenhuma operação real.
- **Métricas:** retorno líquido e bruto, total de taxas,
  número de trades, taxa de acerto (com IC de Wilson),
  expectância e expectância em valor, PF, Sharpe, Sortino,
  drawdown máximo, Calmar, R1 (valor-p), bootstrap em blocos
  (IC 90%), valores-p binomiais (Bonferroni/Holm),
  outperformance vs B&H diluído e vs TrendRSI v1.
- **Custo computacional:** desprezível (o lab completo das 14
  combinações levou ~7 s; uma variante, menos ainda). Nenhum
  serviço pago ou dependência nova.

## 8. Limitações e possíveis vieses

1. **A hipótese nasceu do diagnóstico (HARKing).** A direção
   (evitar consolidações) veio dos dados de desenvolvimento que
   serão usados para testar a variante. Por isso o teste no
   desenvolvimento **não é uma validação limpa**: um resultado
   positivo pode refletir o fato de a hipótese ter sido
   construída sobre esses mesmos dados. Mitigação: regra e
   critérios fixados antes do teste (§2, §5); e um positivo no
   desenvolvimento só justificaria pedir o holdout, nunca
   aprovar a variante.
2. **O número de trades é desconhecido até o teste.** O filtro
   de breakout pode cortar a maioria dos 5.560 sinais BUY do
   v1. Se restarem menos de 20 trades no teste, o veredito é
   SEM EVIDÊNCIA — a variante falha por falta de amostra.
3. **Falsos breakouts.** O filtro pode entrar em rompimentos
   falsos e perder; o teste mede exatamente isso. Não há
   garantia de que breakout seja melhor que crossover.
4. **Um único ativo e timeframe.** Nada aqui generaliza para
   outros ativos, timeframes ou mercados.
5. **Parâmetro convencional, não otimizado.** Donchian 20 é o
   padrão de mercado, escolhido antes do teste — mas continua
   sendo uma escolha. A sensibilidade a ele **não** será testada
   (testá-la seria otimização).
6. **A v1 permanece intacta.** A variante será um módulo novo
   (`strategies/trend_rsi_breakout.py` ou equivalente); o
   TrendRSI v1 e o MACD v1 não mudam. Os resultados do lab
   continuam comparáveis.
7. **Custos são estimativas.** Fee 0,1%/lado + 5 bps não é uma
   taxa universal; a conclusão depende dessas estimativas.

## 9. Sequência de entrega (após aprovação desta proposta)

1. Implementar a variante como módulo novo, sem tocar nas v1.
2. Rodar o lab no desenvolvimento apenas (holdout fechado).
3. Relatório com todos os critérios do §5, incluindo os
   negativos, e veredito.
4. Parar e aguardar a decisão do Atlas (inclusive sobre o
   holdout).

**Nenhum backtest foi executado para escrever esta proposta.**
