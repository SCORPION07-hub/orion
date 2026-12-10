# Pré-registro — Diagnóstico de frequência de sinais e regime

**Data:** 06/12/2026. **Autorização:** Atlas (06/12/2026) — caminho
proposto pela Debi, aprovado por etapas. **Somente o diagnóstico
pré-registrado está autorizado.** A variante experimental NÃO está
autorizada. Holdout fechado. Não alterar código ou parâmetros das
v1. Este documento foi escrito **antes** de qualquer análise dos
dados — nenhuma métrica aqui foi calculada antes do registro.

## Objetivo

Testar duas perguntas, só com os dados de desenvolvimento
(24 meses, dez/2023 a dez/2025):

1. **Frequência de sinais:** a escassez de trades das estratégias
   diárias se explica pela frequência dos sinais das regras v1?
2. **Dependência de regime:** o P&L do BTC 1h MACD depende do
   regime de mercado (tendência vs consolidação; volatilidade
   alta vs baixa)?

A observação sobre frequência e regime é uma **hipótese de
investigação, não uma conclusão** sobre a causa dos resultados.

## Dados

- Desenvolvimento: BTC 1h 2023-12-06 a 2025-12-06 (17.544
  linhas); BTC 1d e ETH 1d 2023-12-05 a 2025-12-04 (731 linhas);
  PETR4, VALE3, HGLG11, MXRF11 2023-12-04 a 2025-12-03 (502
  linhas). Warm-up de 250 candles, nunca avaliado.
- Sinais calculados por segmento, como no lab (indicadores
  recalculados sobre o segmento, warm-up 250).
- Holdout (12 meses, dez/2025–dez/2026) **fechado — não avaliado
  nem consultado**.

## Parte A — Frequência de sinais (14 combinações)

**Métricas (por combinação, no desenvolvimento):**

- Total de sinais BUY, SELL e WAIT (linhas avaliadas).
- Sinais BUY por mês (média) e sinais SELL por mês (média).
- % de linhas avaliadas com BUY, com SELL e com WAIT.
- Trades executados (do lab) e razão trades / sinais BUY.

**Critérios de interpretação (definidos antes):**

- Uma combinação com **menos de 1 sinal BUY por mês, em média**,
  é classificada como **"praticamente sem sinal"** para aquele
  ativo/timeframe — a regra quase não dispara, e o baixo número
  de trades se explica pela frequência, não por outro fator.
- Uma combinação com **2 ou mais sinais BUY por mês, em média**,
  tem frequência **suficiente para avaliar**.
- Entre 1 e 2 sinais BUY por mês: **frequência baixa**, avaliar
  com cautela.
- A razão trades / sinais BUY abaixo de 0,5 indica que a maior
  parte dos sinais não vira trade (estratégia já posicionada ou
  sinal repetido) — registrar como limitação da regra, não como
  falha de execução.

## Parte B — Dependência de regime (BTC 1h MACD)

**Medidas de regime (na entrada de cada trade):**

- **ADX(14):** > 25 = tendência; ≤ 25 = consolidação. (ADX de
  Wilder, calculado sobre o segmento de desenvolvimento.)
- **Volatilidade realizada:** desvio-padrão móvel de 20 períodos
  dos log-retornos; acima da mediana do desenvolvimento = alta;
  abaixo ou igual = baixa.
- **ADX médio durante o trade:** média do ADX nas linhas do
  trade (entrada a saída), mesma classificação (> 25 tendência).

**Métricas (por balde de regime):**

- Número de trades, retorno médio, taxa de acerto, P&L total e
  participação no lucro bruto e na perda bruta.
- Baldes: entrada em tendência vs entrada em consolidação;
  entrada em volatilidade alta vs baixa; ADX médio do trade em
  tendência vs consolidação.
- Comparação secundária (mesma classificação, só para contexto):
  trades do TrendRSI no BTC 1h.

**Critérios de interpretação (definidos antes):**

- **Consistente com dependência de regime:** trades com entrada
  em tendência têm retorno médio positivo E trades com entrada
  em consolidação têm retorno médio negativo, com **ao menos 10
  trades em cada balde**.
- **Inconclusivo:** diferença pequena entre os baldes, ou
  qualquer balde com **menos de 10 trades**.
- **Não apoiado:** trades com entrada em consolidação têm
  retorno médio maior que os de tendência.
- **Nenhum resultado autoriza afirmação causal**, qualquer que
  seja o desfecho. O diagnóstico é descritivo.
- Se o ADX médio durante o trade discordar da classificação na
  entrada (ex.: entrada em tendência mas trade majoritariamente
  em consolidação), registrar a discordância e usar a
  classificação da entrada como primária (definida antes).

## O que este diagnóstico NÃO faz

- Não altera código ou parâmetros das v1 (o ADX é uma medida
  nova, calculada só para o diagnóstico; as regras TrendRSI e
  MACD não mudam).
- Não cria estratégias, não otimiza, não abre o holdout.
- Não declara vantagem nem reclassifica o MACD.
- Não autoriza a variante experimental — essa decisão só vem
  depois do relatório, com hipótese pré-registrada aprovada.

## Entrega

Relatório com metodologia, resultados, limitações e conclusão
(`docs/DIAGNOSTICO_REGIME.md`) + dados em JSON. Depois, parar e
aguardar aprovação do Atlas.
