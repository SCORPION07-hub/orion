# Reavaliação das estratégias — histórico ampliado (2 anos)

Data: 06/12/2026. Script: `scripts/reevaluate.py`.
Resultado bruto em `storage/reports/reevaluation_2026-12-06.json`.

Custos de exemplo: fee 0,1% por lado + slippage 5 bps (não é taxa
universal). Parâmetros fixos, sem otimização. Timeframes separados.
Preços: Brapi = bruto (price_only), Yahoo FIIs = ajustado (retorno
total), cripto = n/a.

## Critério de veredito (walk-forward, amostra do teste)

- 0 trades no teste: DESCARTAR
- < 20 trades: SEM EVIDÊNCIA (amostra pequena; PF alto não prova nada)
- >= 20 trades, PF > 1,2, retorno médio > 0 e maioria das janelas
  lucrativas: EVIDÊNCIA DE VANTAGEM
- >= 20 trades, PF < 1 e retorno médio < 0: DESCARTAR
- Demais casos: INVESTIGAR

## Resumo dos vereditos

| Ativo | TF | Estratégia | Trades teste (WF) | Ret. médio teste | PF agregado | Veredito |
|---|---|---|---|---|---|---|
| BTC | 1h | TrendRSI | 283 | -16,98% | 0,56 | DESCARTAR |
| BTC | 1h | MACD | 59 | -5,05% | 0,72 | DESCARTAR |
| BTC | 1d | TrendRSI | 9 | -8,63% | 0,18 | SEM EVIDÊNCIA |
| BTC | 1d | MACD | 4 | -10,58% | 0,31 | SEM EVIDÊNCIA |
| ETH | 1d | TrendRSI | 9 | -4,45% | 0,75 | SEM EVIDÊNCIA |
| ETH | 1d | MACD | 2 | -5,40% | 0,26 | SEM EVIDÊNCIA |
| PETR4 | 1d | TrendRSI | 4 | +20,70% | 15,92 | SEM EVIDÊNCIA |
| PETR4 | 1d | MACD | 2 | +7,62% | inf | SEM EVIDÊNCIA |
| VALE3 | 1d | TrendRSI | 8 | +8,13% | 2,38 | SEM EVIDÊNCIA |
| VALE3 | 1d | MACD | 1 | +8,82% | inf | SEM EVIDÊNCIA |
| HGLG11 | 1d | TrendRSI | 9 | -0,23% | 0,87 | SEM EVIDÊNCIA |
| HGLG11 | 1d | MACD | 3 | -0,11% | 0,35 | SEM EVIDÊNCIA |
| MXRF11 | 1d | TrendRSI | 6 | +2,27% | 2,98 | SEM EVIDÊNCIA |
| MXRF11 | 1d | MACD | 3 | +0,89% | 1,59 | SEM EVIDÊNCIA |

**Nenhuma estratégia atingiu EVIDÊNCIA DE VANTAGEM.**

## BTC 1h — o único resultado estatisticamente relevante

### TrendRSI — DESCARTAR
- Full 2 anos: -76,33% líquido (bruto -26,63%), 377 trades, acerto 26%
  (IC 0,22–0,31), PF 0,61, Sharpe -2,32, DD 79,04%, vs B&H -22,02%.
- Out-of-sample 70/30: -28,91%, 111 trades, PF 0,63.
- Walk-forward (6 janelas, treino 180d / teste 90d): retorno médio
  -16,98%, 1/6 janelas lucrativas, PF agregado 0,56, acerto 27%.
- Custos são o principal destruidor: 377 trades transformam -26,63%
  bruto em -76,33% líquido. A estratégia opera demais no 1h.

### MACD — DESCARTAR
- Full 2 anos: -12,70% líquido (bruto +9,01%), 74 trades, acerto 36%
  (IC 0,26–0,48), PF 0,90, Sharpe -0,07, DD 38,90%, vs B&H +41,61%.
- Walk-forward: 59 trades no teste, retorno médio -5,05%, 2/6 janelas
  lucrativas, PF 0,72, acerto 34%.
- Perde menos que o buy-and-hold (-54% no período), mas perde dinheiro.
  Perder menos não é a meta (lucro consistente).

## BTC 1d

### TrendRSI — SEM EVIDÊNCIA
- Full: -10,45%, 15 trades, acerto 27% (IC 0,11–0,52), PF 0,78, DD 30,12%.
- Walk-forward: 9 trades, retorno médio -8,63%, 0/3 janelas lucrativas,
  PF 0,18. Direção negativa, amostra pequena.

### MACD — SEM EVIDÊNCIA
- Full: -64,24%, 7 trades, acerto 0% (IC 0,00–0,35), PF 0,00, DD 65,45%.
- Walk-forward: 4 trades, retorno médio -10,58%, 0/3 lucrativas.
  Zero acertos em 11 trades (full + WF). Candidato a descarte, mas a
  amostra ainda é pequena para afirmar.

## ETH 1d

### TrendRSI — SEM EVIDÊNCIA (investigar o conflito)
- Full: +86,92% líquido (bruto +92,04%), 9 trades, acerto 44%
  (IC 0,19–0,73), PF 1,92, Sharpe 0,78, DD 48,59%, vs B&H +153,72%.
- Out-of-sample: +34,93%, 2 trades, PF 9,05.
- Walk-forward: 9 trades, retorno médio -4,45%, 1/3 lucrativas,
  PF 0,75, acerto 22%.
- Conflito: o full é forte, o walk-forward é negativo. Com 9 trades,
  o full pode ser 1–2 acertos grandes. Não dá para concluir.

### MACD — SEM EVIDÊNCIA
- Full: -24,06%, 4 trades, acerto 0%, PF 0,00, DD 29,29%.
- Walk-forward: 2 trades, retorno médio -5,40%. Direção negativa.

## PETR4 1d (preço bruto — dividendos excluídos)

### TrendRSI — SEM EVIDÊNCIA (o mais promissor; investigar)
- Full: +13,38% líquido (bruto +16,83%), 10 trades, acerto 20%
  (IC 0,06–0,51), PF 1,40, Sharpe 0,40, DD 33,97%, vs B&H +6,33%.
- Out-of-sample: +15,33%, 2 trades, PF 8,40.
- Walk-forward: 4 trades, retorno médio +20,70%, 2/3 lucrativas,
  PF agregado 15,92 — PF alto com 4 trades não é prova.
- Padrão positivo em full, out-of-sample e 2/3 das janelas, mas só
  4 trades no teste. Precisa de mais trades para concluir.

### MACD — SEM EVIDÊNCIA
- Full: +18,34%, 2 trades, PF 3,12. Walk-forward: 2 trades,
  retorno médio +7,62%, PF inf. Dois trades não provam nada.

## VALE3 1d (preço bruto)

### TrendRSI — SEM EVIDÊNCIA
- Full: -3,99%, 12 trades, acerto 25%, PF 0,90, DD 27,50%.
- Walk-forward: 8 trades, retorno médio +8,13% (puxado por uma
  janela de +35,53% com 1 trade), mediana -0,71%, 1/3 lucrativas,
  PF 2,38. Resultado misto, puxado por 1 trade.

### MACD — SEM EVIDÊNCIA
- Full: +32,97%, 2 trades, PF 3,74. Walk-forward: 1 trade (+26,45%).
  Um trade não prova nada.

## HGLG11 1d (ajustado — retorno total)

### TrendRSI — SEM EVIDÊNCIA
- Full: +4,16%, 12 trades, acerto 33%, PF 1,45, DD 7,93%, vs B&H -14,82%.
- Walk-forward: 9 trades, retorno médio -0,23%, 1/3 lucrativas,
  PF 0,87. Praticamente zero — sem vantagem.

### MACD — SEM EVIDÊNCIA
- Full: +4,14%, 4 trades, PF 2,55. Walk-forward: 3 trades,
  retorno médio -0,11%, PF 0,35. Sem vantagem.

## MXRF11 1d (ajustado — retorno total)

### TrendRSI — SEM EVIDÊNCIA (investigar)
- Full: +11,84%, 8 trades, acerto 38%, PF 2,33, DD 6,83%, vs B&H -10,57%.
- Out-of-sample: -5,41%, 4 trades, acerto 0%.
- Walk-forward: 6 trades, retorno médio +2,27%, 2/3 lucrativas,
  PF 2,98. Full positivo, out-of-sample negativo, WF levemente
  positivo. Amostra pequena e inconsistente.

### MACD — SEM EVIDÊNCIA
- Full: +19,57%, 1 trade, PF inf. Walk-forward: 3 trades,
  retorno médio +0,89%, PF 1,59. Um trade no full não prova nada.

## Conclusões

1. **Descartar: BTC 1h TrendRSI e MACD.** Amostra grande (283 e 59
   trades no teste), PF 0,56 e 0,72, maioria das janelas negativas.
   O TrendRSI 1h ainda destrói capital com custos (377 trades).
2. **Nenhuma evidência de vantagem em nenhuma estratégia.** O melhor
   resultado (PETR4 TrendRSI) tem só 4 trades no teste.
3. **Estratégias diárias operam pouco demais:** 1–15 trades em 2 anos.
   Não dá para concluir nada com essa frequência — é um problema de
   desenho (regras pouco sensíveis no diário), não de parâmetro.
   Qualquer mudança de regra precisa ser proposta e aprovada, sem
   otimizar para melhorar o passado.
4. **"Bater o buy-and-hold" num crash não é lucro:** BTC/ETH caíram
   -54%/-67% em 2 anos. Estratégias que perderam menos não geraram
   lucro — a meta é lucratividade consistente, não perda menor.
5. **PF alto com poucos trades foi sinalizado, não aceito:** PETR4
   TrendRSI PF 15,92 (4 trades), PETR4 MACD PF inf (2 trades),
   VALE3 MACD PF inf (1 trade), MXRF11 MACD PF inf (1 trade).
6. **Investigar (não aprovar):** PETR4 TrendRSI, ETH TrendRSI
   (conflito full x walk-forward) e MXRF11 TrendRSI. Precisam de mais
   trades ou de regras que operem com mais frequência — sem otimizar
   parâmetros para o passado.

## Próximo passo (aguardando autorização)

- Etapa 5 (`risk`) NÃO autorizada ainda.
- Decisão pendente do Atlas: descartar BTC 1h, investigar PETR4/ETH/
  MXRF11 TrendRSI, ou propor novas regras de estratégia.
