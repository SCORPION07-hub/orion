# Diagnóstico — BTC 1h MACD (investigação pós-EXP-1)

**Data:** 06/12/2026. **Script:** `scripts/diagnose_macd_1h.py`.
**Resultado:** `storage/reports/diagnostico_macd_btc1h_2026-12-06.json`.

## Escopo e limites (ordem do Atlas, 06/12/2026)

- **Somente dados de desenvolvimento** (24 meses, dez/2023 a
  dez/2025; BTC 1h, 17.544 linhas). **Holdout fechado — não foi
  consultado nem avaliado.**
- Não alterar parâmetros, código ou estratégia. Não criar
  estratégias nem otimizar. Não declarar vantagem nem
  reclassificar o MACD. Preservar todos os resultados originais.
- **Confirmação do R1 (exigida antes de analisar): todos os
  valores-p do R1 usados vêm da única execução completa do lab
  (16:57 de 06/12/2026), após as duas correções do gerador
  (16:55).** As execuções anteriores falharam antes de produzir
  qualquer valor-p. Nenhuma análise aqui depende de valor-p
  anterior à correção.
- Custos de exemplo: fee 0,1% por lado + slippage 5 bps.
- Fidelidade da reexecução do walk-forward: as 6 janelas
  reexecutadas aqui reproduzem exatamente os números do lab
  (53 trades no teste, média +8,07%, mediana −3,15%, 2/6
  lucrativas; TrendRSI: 277 trades, média −5,80%, mediana
  −14,72%).

## Conclusão em uma frase

O MACD não ganhou mais que o TrendRSI — **operou 5 vezes menos e
segurou 5 vezes mais tempo, e quando perde, perde mais** (perda média
−2,87% contra −1,25%; maior perda −13,12% contra −5,39%) — e o
resultado positivo dele depende de 3 trades grandes: **sem os 3
maiores ganhos, o P&L do desenvolvimento vira negativo
(−2.913 contra +4.827)**. Nada aqui demonstra vantagem.

## 1. Comparação MACD × TrendRSI (desenvolvimento)

| Métrica | MACD | TrendRSI |
|---|---|---|
| Trades | 72 | 379 |
| Retorno | +48,27% | −53,64% |
| Profit Factor | 1,31 | 0,79 |
| Expectância por trade | +0,73% | −0,17% |
| Acerto | 0,44 | 0,28 |
| Drawdown máx. | 36,48% | 57,74% |
| Tempo investido | 54% | 51% |
| Lucro bruto | 20.447 | 19.978 |
| Perda bruta | −15.619 | −25.342 |
| Ganho médio | +5,23% | +2,60% |
| Perda média | −2,87% | −1,25% |
| Maior ganho | +30,92% | +12,55% |
| Maior perda | −13,12% | −5,39% |
| Duração mediana | 108,5h | 16h |
| Duração média | 132,4h | 23,8h |
| Duração máx. | 505h | 131h |
| R1 (valor-p) | 0,2517 | 0,5055 |
| Bootstrap IC 90% | [−0,59%, +2,14%] | [−0,36%, +0,03%] |

**O que explica a diferença:**

1. **O lucro bruto é praticamente igual (20.447 vs 19.978).**
   Toda a diferença está nas perdas: o MACD perdeu 15.619 e o
   TrendRSI 25.342 no agregado. O MACD não venceu mais — no
   agregado perdeu menos em valor bruto, mas **quando perde, perde
   mais** (perda média −2,87% contra −1,25%; maior perda −13,12%
   contra −5,39%).
2. **Frequência e duração.** O MACD fez 72 trades contra 379 do
   TrendRSI e segurou em mediana 108,5h contra 16h. O TrendRSI
   perde por mil cortes: 273 perdas, média de −1,25% cada. O
   MACD perde menos vezes, mas quando perde, perde mais
   (−2,87% em média; maior perda −13,12% contra −5,39%).
3. **Os ganhos do MACD são maiores porque ele segura mais.**
   Ganho médio +5,23% contra +2,60%. O maior ganho do MACD
   (+30,92%, 316h) é 2,5 vezes o maior do TrendRSI (+12,55%,
   79h). Mas segurar mais também produz as maiores perdas.
4. **As duas estratégias capturaram o mesmo evento.** O melhor
   período para as duas foi a janela de set–nov/2024 (ver §2).
   O TrendRSI também ganhou ali (+12,55% e +10,56% em dois
   trades), mas saiu mais cedo e capturou menos do movimento.

## 2. Walk-forward — as 6 janelas (MACD)

| Janela | Período do teste | Retorno | Trades | PF | Acerto | Maior ganho | Maior perda |
|---|---|---|---|---|---|---|---|
| 0 | 03/06–01/09/2024 | −7,33% | 8 | 0,61 | 0,25 | +10,10% | −7,53% |
| 1 | 01/09–30/11/2024 | **+47,28%** | 8 | 134,50 | 0,75 | **+30,92%** | −0,33% |
| 2 | 30/11/2024–28/02/2025 | −0,63% | 6 | 0,94 | 0,33 | +7,46% | −3,47% |
| 3 | 28/02–29/05/2025 | **+24,13%** | 9 | 5,04 | 0,67 | **+17,49%** | −3,14% |
| 4 | 29/05–27/08/2025 | −5,68% | 12 | 0,62 | 0,33 | +7,53% | −5,84% |
| 5 | 27/08–25/11/2025 | −9,36% | 10 | 0,49 | 0,30 | +6,55% | −4,78% |

**As 2 janelas positivas são, cada uma, um trade só:**

- **Janela 1 (+47,28%, P&L +4.728):** o trade de 04/11 a
  17/11/2024 (+30,92%, P&L +3.248) é 69% do P&L da janela. Sem
  ele, a janela seria +14,8%. A perda máxima da janela foi de
  apenas −0,33% — o PF de 134,50 reflete 6 ganhos e 2 perdas
  mínimas, não uma taxa de acerto alta sustentada (8 trades).
- **Janela 3 (+24,13%, P&L +2.413):** o trade de 08/04 a
  27/04/2025 (+17,49%, P&L +2.526) é maior que o P&L total da
  janela — os outros 8 trades somam −113. Sem ele, a janela
  seria negativa.

**As 4 janelas negativas** têm acerto de 0,25 a 0,33 e maior ganho
entre +6,55% e +10,10% — nenhum ganho grande para compensar as
perdas. A janela 2 é praticamente zero (−0,63%, 6 trades).

**Comparação com o TrendRSI:** a única janela positiva dele
também é a 1 (set–nov/2024, +44,24%, PF 2,57, acerto 0,44,
maior ganho +12,55%). Ou seja, **o melhor período das duas
estratégias é o mesmo evento de mercado** (a alta forte do BTC
em nov/2024) — não uma habilidade específica de uma delas. Nas
outras 5 janelas o TrendRSI perdeu; o MACD perdeu em 4.

## 3. Perfil dos trades (MACD, desenvolvimento)

**Maiores ganhos:**
1. 04/11–17/11/2024: +30,92%, P&L +3.248, 316h (13 dias) — alta
   pós-eleição dos EUA, BTC de ~US$ 70 mil para ~US$ 90 mil.
2. 08/04–27/04/2025: +17,49%, P&L +2.526, 448h (19 dias) —
   recuperação de abril/2025.
3. 07/02–20/02/2024: +20,01%, P&L +1.965, 307h.
4. 26/02–03/03/2024: +15,03%, P&L +1.734, 136h.
5. 09/07–19/07/2025: +7,53%, P&L +1.268, 246h.

**Maiores perdas:**
1. 12/04–13/04/2024: −13,12%, P&L −1.709, 40h — correção de
   abril/2024 (BTC ~US$ 70 mil → ~US$ 61 mil).
2. 28/04–01/05/2024: −10,67%, P&L −1.181, 61h.
3. 22/08–25/08/2025: −5,84%, P&L −1.040, 78h.
4. 20/01–23/01/2024: −7,07%, P&L −715, 62h.
5. 13/10–15/10/2025: −3,76%, P&L −656, 39h.

**Horário de entrada (UTC):** entradas espalhadas pelas 24 horas,
sem concentração relevante (pico em 14h UTC, 8 de 72 trades).
Na janela 11h–17h do Acre (16h–22h UTC): 23 de 72 trades (32%),
próximo da fração do dia (29%). **Nenhum padrão de horário que
explique o resultado.** O TrendRSI tem o mesmo perfil (101 de
379, 27%, na mesma janela).

## 4. Robustez descritiva (MACD)

- **Concentração do lucro:** os 3 maiores ganhos são 38% do lucro
  bruto; os 5 maiores, 53%. **5 trades fazem metade do lucro
  bruto.**
- **Sensibilidade:** P&L total +4.827. Sem o maior ganho:
  +1.579 (ainda positivo). **Sem os 3 maiores ganhos: −2.913
  (negativo).** O resultado positivo depende dos 3 maiores
  trades.
- **Concentração das perdas:** as 3 maiores perdas são 25% da
  perda bruta — menos concentradas que os ganhos, mas relevantes.
- **Comparação:** no TrendRSI os 3 maiores ganhos são só 13% do
  lucro bruto e 18 trades fazem metade dele (resultado difuso,
  mas negativo). A concentração do MACD é o que sustenta o
  positivo — e é também a fragilidade dele.
- **R1 e bootstrap (do lab, já confirmados):** R1 p = 0,2517 —
  a expectância observada não se distingue de entradas
  aleatórias. Bootstrap IC 90% [−0,59%, +2,14%] — inclui zero.
  Nenhum dos dois apoia uma vantagem.

## 5. Limitações

- **Amostras pequenas.** 72 trades no desenvolvimento; 6 a 12
  trades por janela do walk-forward. Uma janela com 8 trades não
  sustenta conclusão sobre PF (o PF de 134,50 da janela 1 é
  artefato de 2 perdas mínimas, não de robustez).
- **Descritivo, não causal.** Não é possível afirmar que
  "segurar mais tempo causa resultado melhor" — o MACD segura
  mais por construção, e o período de desenvolvimento inclui a
  maior alta do BTC no intervalo (nov/2024), que domina o
  resultado das duas estratégias.
- **Os dados não permitem confirmar** se o MACD repetiria o
  resultado em outro período — é exatamente o que o holdout
  (fechado) serviria para testar.
- **O diagnóstico não reclassifica o MACD.** Veredito:
  **INCONCLUSIVO (sem evidência)** — rebaixado de INVESTIGAR
  (D-X10, Wave 3/4): o INVESTIGAR apoiava-se numa janela única
  com PF 134,50, artefato de 2 perdas mínimas (§5), e nenhuma
  reavaliação com mais janelas é possível sem holdout/forward,
  ambos não autorizados. A investigação aguarda dados forward.
  Nenhuma vantagem declarada.

## Entrega

Relatório diagnóstico com evidências, limitações e conclusão
(este documento). Próximo passo: aguardar aprovação do Atlas
antes de qualquer nova etapa.
