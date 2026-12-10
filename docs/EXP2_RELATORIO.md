# EXP-2 — Relatório: TrendRSI-Breakout V2

**Data:** 06/12/2026. **Hipótese pré-registrada:**
`docs/HIPOTESE_VARIANTE_TRENDRSI_BREAKOUT.md` (aprovada pelo
Atlas em 06/12/2026). **Execução:** `scripts/run_exp2.py`.
Módulo novo `strategies/trend_rsi_breakout.py` (v1 intactas).
**Somente BTC 1h, somente desenvolvimento (24 meses, dez/2023–
dez/2025). Holdout fechado.** Warm-up 250 comprovado (erro máx
4,35e-09, tol 1e-6). Custos: fee 0,1%/lado + slippage 5 bps
(estimativas). JSON: `storage/reports/exp2_2026-12-06.json`.
**Testes: 293/293. Legacy: 14/14.**

## 1. Veredito: DESCARTADA

**A variante falhou nos 7 critérios de aprovação
pré-registrados.** Não haverá segunda variante nem ajuste de
parâmetros (condição da aprovação do Atlas e da proposta).
Nenhum pedido de holdout será feito com base neste resultado.

| Critério (§5 da proposta) | Resultado | Passou? |
|---|---|---|
| 1. Expectância líquida positiva no desenvolvimento | −0,23%/trade | NÃO |
| 2. WF: ≥ 20 trades no teste, PF > 1,2, retorno médio > 0, maioria das janelas lucrativas | 163 trades, PF 0,82, média −4,50%, 2/6 janelas | NÃO |
| 3. Bootstrap IC 90% com limite inferior > 0 | IC [−0,48%, +0,03%] | NÃO |
| 4. R1 valor-p < 0,05 | 0,7433 | NÃO |
| 5. Valores-p binomiais corrigidos (m=1) | 1,0000 | NÃO |
| 6. Calmar positivo | −0,53 | NÃO |
| 7. Superação do v1 (retorno líquido e PF maiores) | retorno −44,31% vs −53,64% (melhor); PF 0,73 vs 0,79 (pior) | NÃO |

## 2. Resultados — desenvolvimento (BTC 1h, 24 meses)

| Métrica | TrendRSI-Breakout V2 | TrendRSI v1 |
|---|---|---|
| Trades | 224 | 379 |
| Retorno líquido | −44,31% | −53,64% |
| Retorno bruto | +9,07% | +44,57% |
| Taxas (fee + slippage) | 3.357,95 | 5.585,43 |
| Capital final (de 10.000) | 5.568,63 | 4.635,63 |
| Expectância | −0,23%/trade | −0,17%/trade |
| Taxa de acerto | 0,317 | 0,280 |
| Profit Factor | 0,73 | 0,79 |
| Drawdown máximo | 48,26% | 57,74% |
| Sharpe / Sortino | −0,94 / −1,32 | −0,99 / −1,40 |
| Calmar | −0,53 | −0,55 |
| Tempo investido | 0,37 | 0,51 |
| vs B&H diluído | −53,38% | −98,21% |
| R1 valor-p | 0,7433 | 0,5055 |
| Bootstrap IC 90% | [−0,48%, +0,03%] | [−0,36%, +0,03%] |

## 3. Resultados — walk-forward (6 janelas, teste)

| Janela | V2: trades | V2: retorno | V2: PF | V2: acerto | v1: retorno | v1: PF |
|---|---|---|---|---|---|---|
| 2024-06-03 a 2024-09-01 | 26 | −12,73% | 0,63 | 0,23 | −18,42% | 0,59 |
| 2024-09-01 a 2024-11-30 | 29 | +18,48% | 1,97 | 0,48 | +44,24% | 2,57 |
| 2024-11-30 a 2025-02-28 | 27 | −20,24% | 0,34 | 0,22 | −22,91% | 0,49 |
| 2025-02-28 a 2025-05-29 | 23 | +9,15% | 1,65 | 0,48 | −4,62% | 0,89 |
| 2025-05-29 a 2025-08-27 | 30 | −4,60% | 0,79 | 0,23 | −11,01% | 0,66 |
| 2025-08-27 a 2025-11-25 | 28 | −17,05% | 0,37 | 0,32 | −22,06% | 0,47 |
| **Agregado** | **163** | **média −4,50%, mediana −8,67%** | **0,82** | **0,33** | **média −5,80%, mediana −14,72%** | **0,85** |

A variante foi melhor que o v1 em 5 das 6 janelas em retorno —
mas só foi lucrativa em 2 (as mesmas janelas em que o mercado
foi favorável). Na melhor janela (set–nov/2024), a variante
ganhou menos que o v1 (+18,48% vs +44,24%): o filtro cortou
parte dos melhores trades da alta.

## 4. O que o filtro fez — e o que não fez

1. **O filtro cortou 155 trades (379 → 224) e reduziu o tempo
   investido de 51% para 37%.** A perda total diminuiu
   (−44,31% vs −53,64%) — mas **não porque os trades
   melhoraram**: a expectância por trade piorou (−0,23% vs
   −0,17%) e o PF piorou (0,73 vs 0,79).
2. **O filtro removeu mais lucro bruto do que perda.** O
   retorno bruto caiu de +44,57% para +9,07% — o breakout
   cortou os grandes ganhos junto com as perdas. A melhora no
   líquido veio de menos taxas (3.358 vs 5.585) e de menos
   tempo exposto, não de trades melhores.
3. **A taxa de acerto subiu (0,317 vs 0,280), mas não basta.**
   Acertar mais vezes com ganhos menores e perdas maiores não
   gera expectância positiva.
4. **O R1 piorou (0,7433 vs 0,5055).** A variante foi pior que
   74,33% das entradas aleatórias com as mesmas durações — o
   filtro não adicionou nenhuma capacidade de escolha de
   momento.
5. **O bootstrap não apoia vantagem.** IC 90% [−0,48%,
   +0,03%] — o limite superior mal toca o zero.

## 5. Conclusão

A hipótese está **refutada nos dados de desenvolvimento**: o
filtro de breakout não transformou o TrendRSI em uma estratégia
lucrativa — ele apenas fez a estratégia operar menos, perder
menos em termos absolutos e piorar por trade. A ideia de que
"evitar entradas em consolidação" bastaria estava errada na
prática: o breakout também removeu os ganhos que sustentavam o
resultado.

Isso não invalida os diagnósticos — a perda do v1 em
consolidações continua sendo um fato (252 trades, 15% de
acerto, perda difusa). O que os dados mostram é que **o filtro
escolhido não resolve o problema**: entrar só após o rompimento
não separa os bons trades dos ruins.

**Veredito da EXP-2: DESCARTADA.** Nenhuma alteração de
parâmetro, nenhuma segunda variante. O holdout continua fechado
e não será solicitado para esta variante. Aguardar a decisão do
Atlas sobre os próximos passos.
