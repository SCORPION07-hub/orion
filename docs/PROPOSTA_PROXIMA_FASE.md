# Proposta de próxima fase — ORION

**Data:** 06/12/2026. **Autor:** Debi. **Decisão que originou:**
Atlas (06/12/2026) — pausar o desenvolvimento experimental e
revisar o plano antes de qualquer nova investigação. Próxima
entrega: apenas esta proposta de planejamento. Depois, aguardar
aprovação. **Sem novas execuções nem alterações por enquanto.**

## 1. Estado atual (o que está concluído)

- **Fases 1–4:** ambiente e estrutura; coleta de dados (Coinbase,
  Yahoo, Brapi); indicadores (EMA, RSI, MACD, volume); estratégias
  v1 (TrendRSI, MACD) e backtest. **281/281 testes, legacy 14/14.**
- **Backtest revisado e corrigido:** simulação unificada,
  validações, custos/slippage (fee 0,1%/lado + 5 bps, como
  estimativa), walk-forward, métricas (Sharpe, Sortino, PF,
  expectância, drawdown, Wilson, Calmar, CAGR N−1, B&H diluído,
  Bonferroni/Holm).
- **Histórico:** 2 anos (dez/2024–dez/2026) e 4 anos (dez/2022–
  dez/2026) coletados e validados; manifestos por ativo.
- **EXP-0:** executada, corrigida, **aprovada pelo Atlas** e
  auditada pelo Loide (4 pontos aprovados com ressalva, ponto 5
  com 7 achados, nenhum bloqueante); correções pós-auditoria
  executadas.
- **EXP-1:** autorizada com escopo controlado e **encerrada em
  06/12/2026, sem estratégia aprovada**. Passos 1–6 concluídos:
  experimento de 90% não identificado; token Brapi conectado;
  histórico de 4 anos; correções de metodologia; reavaliação lab
  (só desenvolvimento, holdout fechado); vereditos apresentados.
  **Veredito (Wave 2c, 11/12/2026 — decisão do coordenador):
  ENCERRADO — o experimento não existe: busca exaustiva Wave 2b,
  10/12/2026 (docs/FASE3_EXPERIMENTO_90_PROVA.md).**
- **Diagnóstico do BTC 1h MACD:** concluído e encerrado (veredito
  segue INVESTIGAR).
- **Etapa 5 (`risk`): implementada, NÃO aprovada** — sem decisão
  do Atlas até hoje.

## 2. O que permanece pendente

| Item | Situação |
|---|---|
| Holdout (12 meses, dez/2025–dez/2026) | Fechado. Nenhuma estratégia aprovada para validação final. |
| Experimento de 90% | **ENCERRADO — não existe: busca exaustiva Wave 2b, 10/12/2026 (docs/FASE3_EXPERIMENTO_90_PROVA.md).** Antes: não identificado (Atlas consultou o histórico e não achou registro confiável). |
| Plano original do Loide | Nunca chegou a este chat; a metodologia foi reconstruída e corrigida. |
| Documento do Loide para o Atlas | Interrompido (uso gratuito esgotado em 06/12/2026); retomar quando o uso resetar ou o Kaua decidir. |
| Etapa 5 (risk) | Implementada, sem decisão de aprovação. |
| Universo amplo do Loide | Não definido; as 7 séries são só o universo inicial. |
| `core` / `dashboard` | Não autorizados. |
| Estratégia aprovada para sinais | Nenhuma. ORION não gera sinais de operação. |

## 3. Critérios para uma estratégia avançar

Uma estratégia só avança (para validação no holdout ou para
aprovação) se cumprir **todos** estes critérios, definidos antes
de rodar, com a família de testes declarada:

1. **Expectância líquida positiva** no desenvolvimento (custos
   de exemplo: fee 0,1%/lado + 5 bps).
2. **Walk-forward:** ≥ 20 trades no teste, PF > 1,2, retorno
   médio > 0 e maioria das janelas lucrativas.
3. **Bootstrap em blocos:** IC 90% da expectância com limite
   inferior > 0, com ao menos 12 meses completos.
4. **R1:** valor-p < 0,05 (superior a entradas aleatórias com as
   mesmas durações).
5. **Múltiplas tentativas:** valores-p corrigidos por Bonferroni
   (família declarada antes) e Holm como secundário.
6. **Calmar e PF** dentro dos critérios, com amostra suficiente
   para não serem artefato de poucos trades.
7. **Regra fundamental (Atlas):** o sistema precisa saber quando
   **não** operar — preferir ficar de fora a perder dinheiro.
   Uma estratégia que só ganha por poucos trades grandes não
   cumpre este critério.

Nenhuma das 14 combinações da EXP-1 cumpriu estes critérios.
A mais próxima, BTC 1h MACD, falhou em 3, 4 e 7.

## 4. Proposta: objetivo da próxima fase

**Objetivo:** decidir, com base em evidência e sem gastar o
holdout, se o ORION tem um caminho viável para uma estratégia
aprovada — ou se o projeto deve ser encerrado como experimento
concluído sem estratégia.

**Não é objetivo desta fase:** criar, otimizar ou testar novas
estratégias; abrir o holdout; construir `core` ou `dashboard`.

## 5. Etapas propostas

1. **Congelamento (já feito):** código, dados, relatórios e
   resultados preservados como estão. Nenhuma alteração.
2. **Revisão do plano (esta proposta):** consolidar o estado
   atual, as pendências e os critérios (§1–§3). Entrega: este
   documento. Aguardar aprovação do Atlas.
3. **Decisão sobre o holdout (só com autorização):** o holdout é
   um recurso de uso único. A proposta é **não abri-lo agora**,
   porque nenhum candidato cumpre os critérios de avanço (§3) —
   gastá-lo no MACD, que já falhou nos testes de evidência no
   desenvolvimento, provavelmente confirmaria "sem vantagem" e
   deixaria o projeto sem validação limpa para qualquer
   estratégia futura. O holdout só deve ser aberto para um
   candidato que já tenha passado nos critérios 1–6 no
   desenvolvimento.
4. **Decisão sobre novas estratégias (só com autorização):** se
   o Atlas quiser uma nova hipótese, ela deve ser registrada
   **antes** de qualquer teste (hipótese, regra, ativo,
   timeframe, período, critérios de aprovação e família de
   testes), para não cair no ciclo de ajustar parâmetros até
   aparecer resultado positivo. O diagnóstico do MACD sugere uma
   direção (menos trades, holds mais longos, filtro contra o
   sangramento de pequenas perdas), mas isso é uma observação,
   não uma hipótese testada — e não autoriza nada por si só.
5. **Decisão de encerramento:** se o Atlas concluir que não há
   caminho viável, encerrar o ORION como experimento concluído:
   relatório final, arquivos preservados, sem apagar resultados
   negativos.

## 6. Riscos

- **Gastar o holdout cedo demais:** abrir o holdout para um
  candidato fraco elimina a única validação limpa do projeto.
  Mitigação: critérios de avanço (§3) como portão.
- **Overfitting por múltiplas tentativas:** cada nova estratégia
  testada sem correção aumenta a chance de um falso positivo.
  Mitigação: família declarada antes, Bonferroni/Holm, e
  hipótese pré-registrada.
- **Confundir diagnóstico com evidência:** o diagnóstico do MACD
  explica o passado; não prova que o padrão se repete.
  Mitigação: nenhuma reclassificação sem validação.
- **Custos de oportunidade:** o tempo gasto em novas tentativas
  sem hipótese é tempo sem resultado. Mitigação: a pausa e esta
  revisão.
- **Perda de contexto:** o plano original do Loide e o
  experimento de 90% seguem sem localização. Mitigação: registrar
  como pendências abertas, sem inventar os dados.
  **Veredito (Wave 2c, 11/12/2026 — decisão do coordenador):** o
  experimento de 90% está ENCERRADO — não existe: busca exaustiva
  Wave 2b, 10/12/2026 (docs/FASE3_EXPERIMENTO_90_PROVA.md). O plano
  original do Loide continua sem localização.

## 7. Custos computacionais

Os custos são desprezíveis em computação; o custo real é
metodológico (o holdout e o risco de falso positivo).

| Operação | Tempo observado (06/12/2026) |
|---|---|
| Suíte de testes (281 testes) | ~3 s |
| Legacy (14/14) | ~2 s |
| Reavaliação lab (14 combinações) | ~7 s |
| Diagnóstico MACD | ~3 s |
| Coleta de 4 anos (7 séries) | ~2 min (BTC 1h paginado) |
| Re-coleta B3/FIIs | ~4 s |

Nenhuma operação desta fase exige hardware, serviço pago ou
dependência nova. O Brapi usa o token gratuito do Kaua, já
conectado.

## 8. Entrega e próximo passo

Entrega desta fase: **esta proposta**. Depois, aguardar aprovação
do Atlas. Nenhuma execução, alteração ou investigação nova sem
autorização explícita dele.
