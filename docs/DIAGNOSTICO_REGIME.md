# Diagnóstico — frequência de sinais e regime

**Data:** 06/12/2026. **Autorização:** Atlas (06/12/2026) — diagnóstico
pré-registrado, caminho proposto pela Debi. **Pré-registro:**
`docs/DIAGNOSTICO_REGIME_PRE_REGISTRO.md` (escrito antes de
qualquer análise; métricas, períodos e critérios de interpretação
definidos antes). **Somente dados de desenvolvimento (24 meses,
dez/2023–dez/2025). Holdout fechado.** Não altera código ou
parâmetros das v1 (o ADX é uma medida nova, só para o diagnóstico).
Não cria estratégias, não otimiza, não declara vantagem nem
reclassifica o MACD. Dados: `storage/reports/diagnostico_regime_2026-12-06.json`.
Script: `scripts/diagnose_regime.py`.

## 1. Metodologia

**Parte A — frequência de sinais.** Para cada uma das 14
combinações: sinais BUY, SELL e WAIT nas linhas avaliadas do
desenvolvimento (warm-up de 250 candles excluído), sinais BUY
por mês (meses distintos nas linhas avaliadas), % de linhas com
cada sinal, trades executados no lab e razão trades / sinais BUY.

**Parte B — regime (BTC 1h).** ADX(14) de Wilder e volatilidade
realizada (desvio-padrão móvel de 20 períodos dos log-retornos,
mediana do desenvolvimento = 0,0042). Classificação por trade:
ADX na entrada (> 25 tendência, ≤ 25 consolidação), volatilidade
na entrada (acima/abaixo da mediana) e ADX médio durante o trade
(> 25 tendência). Primário: MACD; secundário, só para contexto:
TrendRSI.

**Critérios pré-registrados.** "Praticamente sem sinal": < 1
sinal BUY por mês. "Frequência suficiente": ≥ 2 BUY por mês.
Regime: "consistente" se entradas em tendência têm retorno médio
positivo E entradas em consolidação têm retorno médio negativo,
com ao menos 10 trades em cada balde; "não apoiado" se as
entradas em consolidação têm retorno médio maior que as de
tendência; caso contrário, "inconclusivo". Nenhum resultado
autoriza afirmação causal.

## 2. Parte A — frequência de sinais

| Ativo | TF | Estratégia | BUY | BUY/mês | SELL | WAIT | Trades | Trades/BUY | Classificação |
|---|---|---|---|---|---|---|---|---|---|
| BTC | 1h | TrendRSI | 5.560 | 222,40 | 8.201 | 3.783 | 379 | 0,07 | suficiente |
| BTC | 1h | MACD | 261 | 10,44 | 223 | 17.060 | 72 | 0,28 | suficiente |
| BTC | 1d | TrendRSI | 262 | 10,48 | 310 | 159 | 16 | 0,06 | suficiente |
| BTC | 1d | MACD | 15 | 0,60 | 7 | 709 | 4 | 0,27 | praticamente sem sinal |
| ETH | 1d | TrendRSI | 212 | 8,48 | 388 | 131 | 16 | 0,08 | suficiente |
| ETH | 1d | MACD | 10 | 0,40 | 14 | 707 | 4 | 0,40 | praticamente sem sinal |
| PETR4 | 1d | TrendRSI | 204 | 8,16 | 265 | 33 | 14 | 0,07 | suficiente |
| PETR4 | 1d | MACD | 3 | 0,12 | 5 | 494 | 2 | 0,67 | praticamente sem sinal |
| VALE3 | 1d | TrendRSI | 194 | 7,76 | 261 | 47 | 12 | 0,06 | suficiente |
| VALE3 | 1d | MACD | 7 | 0,28 | 7 | 488 | 4 | 0,57 | praticamente sem sinal |
| HGLG11 | 1d | TrendRSI | 271 | 10,84 | 194 | 37 | 13 | 0,05 | suficiente |
| HGLG11 | 1d | MACD | 10 | 0,40 | 8 | 484 | 4 | 0,40 | praticamente sem sinal |
| MXRF11 | 1d | TrendRSI | 293 | 11,72 | 165 | 44 | 13 | 0,04 | suficiente |
| MXRF11 | 1d | MACD | 11 | 0,44 | 3 | 488 | 2 | 0,18 | praticamente sem sinal |

**Achados:**

1. **O MACD diário quase não dispara.** Em todas as 6 séries
   diárias, o MACD v1 gerou de 3 a 15 sinais BUY em 24 meses
   (0,12 a 0,60 por mês) e 2 a 4 trades. A escassez de trades do
   MACD diário se explica pela frequência: a regra de cruzamento
   do MACD é praticamente inaplicável a dados diários neste
   universo. Qualquer conclusão sobre o MACD diário é impossível
   com essa amostra.
2. **O TrendRSI diário dispara bastante — e mesmo assim quase
   não opera.** De 194 a 293 sinais BUY por ativo em 24 meses
   (7,76 a 11,72 por mês), mas só 12 a 16 trades. A razão
   trades/BUY é de 0,04 a 0,08: a imensa maioria dos sinais BUY
   não vira trade porque a estratégia já está posicionada
   (long-only: um BUY com posição aberta é ignorado). O baixo
   número de trades do TrendRSI diário **não** se explica pela
   frequência de sinais — explica-se por a regra passar a maior
   parte do tempo dentro do mercado, segurando até o sinal SELL.
3. **BTC 1h:** ambas as estratégias têm frequência suficiente
   (TrendRSI 222 BUY/mês; MACD 10,44 BUY/mês). O problema do BTC
   1h não é falta de sinal.

## 3. Parte B — regime (BTC 1h)

### MACD (72 trades, P&L total +4.827) — veredito: INCONCLUSIVO

| Classificação | Balde | Trades | Retorno médio | Acerto | P&L |
|---|---|---|---|---|---|
| ADX na entrada | tendência | 17 | +1,59% | 0,47 | +3.274 |
| ADX na entrada | consolidação | 55 | +0,47% | 0,44 | +1.553 |
| Vol. na entrada | alta | 36 | +1,90% | 0,56 | +6.692 |
| Vol. na entrada | baixa | 36 | −0,44% | 0,33 | −1.865 |
| ADX médio no trade | tendência | 38 | +1,87% | 0,53 | +7.791 |
| ADX médio no trade | consolidação | 34 | −0,54% | 0,35 | −2.963 |

O critério pré-registrado para "consistente" exigia retorno
médio positivo nas entradas em tendência **e** negativo nas
entradas em consolidação, com ao menos 10 trades em cada balde.
O primeiro se cumpre (+1,59% em 17 trades); o segundo não
(+0,47% em 55 trades — positivo, não negativo). E as entradas
em consolidação não superam as de tendência, então não é "não
apoiado" — é **inconclusivo**. A direção aponta para o regime
(entradas em tendência retornam 3,4x a média das de
consolidação; entradas em volatilidade alta, +1,90% vs −0,44%
em baixa), mas o teste primário não atingiu o critério
pré-registrado.

### TrendRSI (379 trades, P&L total −5.364) — veredito: NÃO APOIADO

| Classificação | Balde | Trades | Retorno médio | Acerto | P&L |
|---|---|---|---|---|---|
| ADX na entrada | tendência | 94 | −0,55% | 0,29 | −3.684 |
| ADX na entrada | consolidação | 285 | −0,05% | 0,28 | −1.680 |
| Vol. na entrada | alta | 170 | −0,22% | 0,34 | −3.156 |
| Vol. na entrada | baixa | 209 | −0,14% | 0,23 | −2.209 |
| ADX médio no trade | tendência | 127 | +1,12% | 0,54 | +10.117 |
| ADX médio no trade | consolidação | 252 | −0,83% | 0,15 | −15.482 |

Pelo critério primário (ADX na entrada), é **não apoiado**:
entradas em tendência perderam mais (−0,55%) que entradas em
consolidação (−0,05%). Mas o ADX médio durante o trade mostra
um contraste forte: trades que viveram em tendência ganharam
(+1,12%, acerto 0,54); trades que viveram em consolidação
perderam pesado (−0,83%, acerto 0,15 — só 15% de acerto em 252
trades).

## 4. O que isso significa — e o que não significa

1. **O regime na entrada não prevê o resultado.** O teste
   primário (ADX na entrada) não apoiou um filtro de regime na
   entrada para nenhuma das duas estratégias: no MACD, foi
   inconclusivo; no TrendRSI, foi não apoiado. A variante óbvia
   — "só entrar quando ADX > 25" — **não é apoiada por este
   diagnóstico** e não deve ser a hipótese a testar.
2. **O regime durante o trade importa — mas é informação
   pós-entrada.** O ADX médio durante o trade separa bem os
   resultados nas duas estratégias. Isso é descritivo, não
   acionável diretamente: na entrada, não se sabe em que regime
   o trade vai viver. O achado diz que o P&L depende do regime
   que o trade *encontra*, não do regime em que ele *começa*.
3. **A perda do TrendRSI se concentra em consolidações.**
   252 trades viveram em consolidação, com 15% de acerto e P&L
   de −15.482 — quase 3x o P&L total da estratégia. A regra
   segura posição em mercado sem tendência e sangra.
4. **O MACD diário é um beco sem saída com a regra atual.**
   Com 3 a 15 sinais em 2 anos, não há amostra para avaliar —
   nem para descartar por evidência, nem para aprovar. A regra
   precisaria ser outra para o timeframe diário, o que seria uma
   estratégia nova, não uma variante.
5. **A frequência não é o problema do TrendRSI diário.** O
   problema é a regra ficar posicionada demais: 194 a 293 sinais
   BUY viram 12 a 16 trades. Qualquer variante futura precisaria
   lidar com o tempo dentro do mercado, não com a geração de
   sinais.

## 5. Limitações

- Amostras pequenas no MACD (17 trades no balde de tendência na
  entrada; 72 trades no total) — o veredito inconclusivo pode
  ser falta de amostra, não ausência de efeito.
- O ADX médio durante o trade usa informação pós-entrada; não
  é um sinal acionável e não deve ser lido como um filtro.
- Descritivo, não causal: nada aqui prova que o regime *causa*
  o resultado.
- O diagnóstico cobre só o desenvolvimento; nada do holdout foi
  consultado.
- O ADX(14) foi implementado para este diagnóstico (padrão
  Wilder via ewm, 4 testes novos); não é usado por nenhuma
  estratégia v1.

## 6. Conclusão

A hipótese de investigação — frequência e regime explicam os
resultados — tem resposta parcial: **a frequência explica a
escassez do MACD diário, mas não a do TrendRSI diário; o regime
na entrada não prevê o resultado de nenhuma das duas
estratégias, embora o regime vivido durante o trade separe bem
os resultados.** A variante óbvia (filtro ADX na entrada) não é
apoiada. Nenhuma vantagem declarada; veredito do MACD segue
INVESTIGAR. A variante experimental continua **não autorizada**
— a decisão sobre ela só vem após a análise deste diagnóstico e
a aprovação formal de uma hipótese pré-registrada.

**Testes: 285/285. Legacy: 14/14.**
