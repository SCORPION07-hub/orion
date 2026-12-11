# Reavaliação lab — EXP-1, passo 5 (desenvolvimento, 4 anos)

**Data:** 06/12/2026. **Script:** `scripts/reevaluate_lab.py`.
**Resultado:** `storage/reports/reevaluation_lab_4y_2026-12-06.json`.
**Testes:** 281/281. **Legacy:** 14/14.

## Escopo e limites (ordem do Atlas, 06/12/2026)

- **Somente a parte de desenvolvimento.** O holdout (últimos 12
  meses) está **FECHADO — não foi consultado nem avaliado**. A série
  é truncada no início do holdout antes de qualquer cálculo.
- Divisão do experimento (Atlas): **24 meses de desenvolvimento e
  12 meses de holdout, com 250 candles de aquecimento**. A divisão
  60/40 das linhas avaliadas era uma reconstrução e está superada.
- Desenvolvimento: BTC 1h 2023-12-06 a 2025-12-06 (17.544 linhas);
  BTC 1d e ETH 1d 2023-12-05 a 2025-12-04 (731 linhas); PETR4,
  VALE3, HGLG11, MXRF11 2023-12-04 a 2025-12-03 (502 linhas).
- Holdout fechado: BTC 1h 8.761 linhas; BTC 1d e ETH 1d 366 linhas;
  PETR4/VALE3/HGLG11/MXRF11 248 linhas.
- Estratégias v1 e parâmetros intactos. Custos de exemplo: fee
  0,1% por lado + slippage 5 bps. Sem operações reais.
- Warm-up 250 comprovado em todas as 7 séries (erro máx
  4,35e-09 a 1,49e-08, tolerância 1e-6).

## Metodologia aplicada

- Indicadores recalculados por segmento (desenvolvimento e cada
  janela do walk-forward), com warm-up de 250 candles nunca avaliado.
- Walk-forward lab: treino 4.320 / teste 2.160 (BTC 1h, 6 janelas);
  treino 250 / teste 125 (diários, 3 janelas cripto, 2 janelas B3/FIIs).
- B&H diluído (mesma exposição da estratégia) e tempo investido.
- R1: 1.000 simulações por combinação, mesmas durações, entradas
  sem sobreposição, sementes fixas.
- Bootstrap em blocos: unidade = mês de entrada, 10.000
  reamostragens, IC 90%, mínimo de 12 meses completos.
- Bonferroni com família m = 14 (2 estratégias × 7 séries),
  declarada antes de rodar; Holm como secundário. O valor-p
  binomial é métrica complementar.

## Correções aplicadas durante a execução

1. **Gerador do R1** (`strategies/r1.py`): o sorteio sequencial
   ganancioso falhava no caso denso do BTC 1h (379 trades) mesmo
   havendo encaixe, e permitia saída além da última linha
   (intervalo meio aberto, inconsistente com o backtest, que usa
   o intervalo fechado [entrada, saída]). Substituído por
   composição aleatória uniforme das linhas livres, com pegada de
   duração + 1 linhas por trade. Mesma especificação (mesmas
   durações, sem sobreposição, sementes fixas). Testes novos em
   `tests/test_exp0_r1.py` (caso denso, preenchimento exato,
   durações vazias). 281/281 testes, legacy 14/14.
2. **Janela de coleta B3/FIIs** (`scripts/collect_history_4y.py`):
   4 anos civis de B3 só têm 998 pregões — faltavam 2 linhas para
   o aquecimento de 250 antes do desenvolvimento. Janela estendida
   para 2022-11-01 (1.021 linhas). O holdout de 12 meses de B3 tem
   248 pregões (feriados); o piso do orçamento diário foi ajustado
   de 250 para 240 linhas, porque a regra protege a duração de 12
   meses, não o número redondo. O orçamento passa a usar
   `split_development` (a mesma divisão do lab).

## Vereditos (critérios pré-declarados, sobre o walk-forward)

| Ativo | Estratégia | Veredito | Trades teste (WF) | PF teste | Ret. médio teste | Janelas lucrativas |
|---|---|---|---|---|---|---|
| BTC 1h | TrendRSI | **DESCARTAR** | 277 | 0,85 | −5,80% | 1/6 |
| BTC 1h | MACD | **INCONCLUSIVO (sem evidência)** | 53 | 1,70 | +8,07% | 2/6 |
| BTC 1d | TrendRSI | SEM EVIDÊNCIA | 12 | 2,20 | +13,48% | 2/3 |
| BTC 1d | MACD | SEM EVIDÊNCIA | 3 | 5,31 | +15,88% | 2/3 |
| ETH 1d | TrendRSI | SEM EVIDÊNCIA | 8 | 4,03 | +38,32% | 2/3 |
| ETH 1d | MACD | SEM EVIDÊNCIA | 3 | 18,60 | +17,84% | 1/3 |
| PETR4 1d | TrendRSI | SEM EVIDÊNCIA | 9 | 0,00 | −20,43% | 0/2 |
| PETR4 1d | MACD | SEM EVIDÊNCIA | 1 | 0,00 | −0,63% | 0/2 |
| VALE3 1d | TrendRSI | SEM EVIDÊNCIA | 6 | 1,01 | +0,07% | 1/2 |
| VALE3 1d | MACD | SEM EVIDÊNCIA | 2 | 2,99 | +8,38% | 1/2 |
| HGLG11 1d | TrendRSI | SEM EVIDÊNCIA | 8 | 1,62 | +2,30% | 2/2 |
| HGLG11 1d | MACD | SEM EVIDÊNCIA | 3 | 2,73 | +2,39% | 1/2 |
| MXRF11 1d | TrendRSI | SEM EVIDÊNCIA | 6 | 3,73 | +4,83% | 2/2 |
| MXRF11 1d | MACD | SEM EVIDÊNCIA | 2 | inf | +5,62% | 2/2 |

**Nenhuma combinação alcançou EVIDÊNCIA DE VANTAGEM.**

## Detalhes por combinação (desenvolvimento)

- **BTC 1h TrendRSI — DESCARTAR.** Desenvolvimento: 379 trades,
  retorno −53,64%, PF 0,79, expectância −0,17% por trade, DD
  57,74%, vs B&H diluído −98,21%, tempo investido 51%. R1 p =
  0,5055. Bootstrap IC 90% [−0,36%, +0,03%] (25 meses) — inclui
  zero. WF: 277 trades, PF 0,85, média −5,80%, 1/6 janelas.
  Confirma o descarte da reavaliação de 2 anos.
- **BTC 1h MACD — INCONCLUSIVO (sem evidência).** Desenvolvimento: 72 trades,
  retorno +48,27%, PF 1,31, expectância +0,73% por trade, DD
  36,48%, vs B&H diluído −35,76%, tempo investido 54%. R1 p =
  0,2517. Bootstrap IC 90% [−0,59%, +2,14%] (24 meses) — inclui
  zero. WF: 53 trades, PF 1,70, média +8,07%, mediana −3,15%,
  2/6 janelas. Melhor que nos 2 anos (onde foi descartado), mas
  sem evidência: R1 e bootstrap não favorecem, só 2/6 janelas.
  Veredito rebaixado de INVESTIGAR para INCONCLUSIVO (D-X10,
  Wave 3/4): o INVESTIGAR apoiava-se numa janela única com PF
  134,50, artefato de 2 perdas mínimas, e nenhuma reavaliação com
  mais janelas é possível sem holdout/forward, ambos não
  autorizados. A investigação aguarda dados forward.
- **BTC 1d TrendRSI — SEM EVIDÊNCIA.** Desenvolvimento: 16 trades,
  retorno +94,78%, PF 2,05, expectância +5,80% por trade, DD
  28,68%, vs B&H diluído −9,58%. R1 p = 0,1528. Bootstrap IC 90%
  [−1,71%, +14,91%] (14 meses) — inclui zero. WF: 12 trades,
  PF 2,20. **Aviso: PF alto com poucos trades — não é prova.**
- **BTC 1d MACD — SEM EVIDÊNCIA.** Desenvolvimento: 4 trades,
  retorno +48,82%, PF 2,68. R1 p = 0,7283. Bootstrap insuficiente
  (4 meses). WF: 3 trades, PF 5,31. **Aviso: PF alto com poucos
  trades.**
- **ETH 1d TrendRSI — SEM EVIDÊNCIA.** Desenvolvimento: 16 trades,
  retorno +34,08%, PF 1,32, expectância +3,81% por trade, DD
  49,45%, vs B&H diluído −6,60%. R1 p = 0,3457. Bootstrap IC 90%
  [−4,55%, +14,32%] (14 meses). WF: 8 trades, PF 4,03.
  **Aviso: PF alto com poucos trades.**
- **ETH 1d MACD — SEM EVIDÊNCIA.** Desenvolvimento: 4 trades,
  retorno +44,19%, PF 2,77. R1 p = 0,4246. Bootstrap insuficiente
  (4 meses). WF: 3 trades, PF 18,60. **Aviso: PF alto com poucos
  trades.**
- **PETR4 1d TrendRSI — SEM EVIDÊNCIA (sinais negativos fortes).**
  Desenvolvimento: 14 trades, retorno −40,97%, PF 0,19,
  expectância −3,58% por trade, DD 51,20%, vs B&H diluído −2,53%.
  R1 p = 0,9940 — a expectância observada é pior que 99,4% das
  entradas aleatórias. Bootstrap IC 90% [−5,41%, −1,31%] (13
  meses) — **inteiramente negativo**. WF: 9 trades, acerto 0,00,
  PF 0,00, 0/2 janelas. O veredito formal é SEM EVIDÊNCIA
  (< 20 trades no teste), mas os números apontam contra a
  estratégia — o oposto do que a reavaliação de 2 anos sugeria
  (WF +20,70%, 2/3 janelas, só 4 trades). Não reclassificar por
  julgamento posterior: os critérios foram declarados antes.
- **PETR4 1d MACD — SEM EVIDÊNCIA.** Desenvolvimento: 2 trades,
  retorno −12,71%, PF 0,01. R1 p = 0,6144. Bootstrap insuficiente
  (2 meses). WF: 1 trade.
- **VALE3 1d TrendRSI — SEM EVIDÊNCIA.** Desenvolvimento: 12 trades,
  retorno −20,28%, PF 0,46, expectância −1,50% por trade. R1 p =
  0,7692. Bootstrap insuficiente (11 meses). WF: 6 trades,
  PF 1,01, média +0,07%.
- **VALE3 1d MACD — SEM EVIDÊNCIA.** Desenvolvimento: 4 trades,
  retorno −9,53%, PF 0,69. R1 p = 0,4256. Bootstrap insuficiente
  (4 meses). WF: 2 trades, PF 2,99. **Aviso: PF alto com poucos
  trades.**
- **HGLG11 1d TrendRSI — SEM EVIDÊNCIA.** Desenvolvimento: 13 trades,
  retorno +4,65%, PF 1,39, expectância +0,39% por trade, DD
  10,77%, vs B&H diluído −4,16%. R1 p = 0,5624. Bootstrap
  insuficiente (11 meses). WF: 8 trades, PF 1,62, 2/2 janelas.
- **HGLG11 1d MACD — SEM EVIDÊNCIA.** Desenvolvimento: 4 trades,
  retorno +4,96%, PF 3,21. R1 p = 0,5564. Bootstrap insuficiente
  (4 meses). WF: 3 trades, PF 2,73. **Aviso: PF alto com poucos
  trades.**
- **MXRF11 1d TrendRSI — SEM EVIDÊNCIA.** Desenvolvimento: 13 trades,
  retorno +4,15%, PF 1,45, expectância +0,35% por trade, DD
  9,10%, vs B&H diluído −4,14%. R1 p = 0,6364. Bootstrap
  insuficiente (11 meses). WF: 6 trades, PF 3,73, 2/2 janelas.
  **Aviso: PF alto com poucos trades.**
- **MXRF11 1d MACD — SEM EVIDÊNCIA.** Desenvolvimento: 2 trades,
  retorno +9,03%, PF 3,15. R1 p = 0,7842. Bootstrap insuficiente
  (2 meses). WF: 2 trades, PF infinito (sem perdas). **Aviso: PF
  alto com poucos trades.**

## Leitura geral

- **Nenhum valor-p do R1 abaixo de 0,05** (menor: BTC 1d TrendRSI,
  0,1528). Nenhuma estratégia bateu entradas aleatórias de forma
  significativa.
- **Nenhum bootstrap com limite inferior > 0.** O único IC
  inteiramente fora de zero é o do PETR4 TrendRSI — e é negativo.
- **Todos os valores-p binomiais corrigidos (Bonferroni e Holm)
  são 1,0000.**
- **O bootstrap foi insuficiente em 8 das 14 combinações** (menos
  de 12 meses com trades) — o mínimo de 12 meses funcionou como
  projetado, recusando ICs sem base.
- **Atenção às bases de proventos:** PETR4/VALE3 são preço bruto
  (price_only); HGLG11/MXRF11 são retorno total ajustado. Não
  comparar retornos brutos entre essas bases sem registrar a
  diferença.
- **O desenvolvimento não é a validação.** Estes resultados
  descrevem 24 meses (dez/2023 a dez/2025). O holdout (12 meses,
  dez/2025 a dez/2026) continua fechado e só será avaliado com
  nova autorização.

## Próximo passo

Apresentar os vereditos ao Atlas (passo 6) e aguardar a decisão:
abrir o holdout, investigar o BTC 1h MACD, ou encerrar a EXP-1
nesta etapa. Não rodar novas estratégias, não alterar parâmetros,
não abrir o holdout por iniciativa própria.
