# FASE 4 — Pré-registro de hipóteses do Motor Binário

Registrado em 11/12/2026, **antes** de qualquer experimento da Fase 4 ser
executado sobre dados M1. Nenhum resultado era conhecido no momento deste
registro. Alterações posteriores a este documento devem ser feitas como
adendo datado, nunca reescrevendo o pré-registro.

## Hipótese geral

Candles M1 com expiração de 15 minutos são a hipótese inicial de pesquisa
(autorização do Kauã, 11/12/2026). Não é verdade assumida. Expirações de
5 e 10 minutos entram como comparação pré-registrada, em conjuntos de
resultados separados (nunca misturar horizontes).

## Estratégias-hipótese (parâmetros fixos, sem tuning sobre o teste)

| # | Estratégia | Parâmetros | Família de evidência |
|---|-----------|------------|----------------------|
| S1 | Donchian breakout | canal 20 (exclui candle atual), rompimento no fechamento | tendência |
| S2 | Tendência EMA + RSI | EMA 9/21, RSI 14, filtro 30–70 | tendência |
| S3 | Reversão Bollinger + RSI | Bollinger 20/2σ, RSI 14 extremos | reversão |
| S4 | Momentum ROC | ROC 10 | tendência |

O Donchian **não** recebe favorecimento. O episódio 16 green / 6 red foi
operação manual do Kauã em conta demo, estratégia não confirmada, n=22 —
não comprova vantagem e não entra como evidência.

Baselines obrigatórios: sempre-CALL, sempre-PUT, aleatório (seed fixa),
momentum simples. Nenhuma estratégia spot da Fase 3 é herdada como
candidata (7/7 `ficar_de_fora`).

## Família de múltiplas tentativas (fechada a priori)

- Ativos: BTC, ETH (Coinbase M1, preço de referência).
- Estratégias: S1–S4.
- Expirações: 5, 10, 15 min.
- Família primária: 2 × 4 × 3 = **24 testes** de hipótese de vantagem.
- Correção: Holm sobre a família primária; Bonferroni reportado.
- Todo cálculo de valor-p da Fase 4, inclusive exploratório, é registrado
  no ledger de valores-p. Explorações fora desta família são rotuladas
  exploratórias e não sustentam alegação de vantagem.

## Critério de evidência de vantagem (todos necessários)

1. Limite inferior do IC (Wilson sobre n efetivo) da probabilidade
   calibrada acima de `p* + margem`, com `p* = 1/(1+payout)` e margem
   declarada (base + divergência referência×corretora, desconhecida).
2. Valor-p R1 (deslocamento circular) ajustado por Holm < 0,05.
3. n efetivo ≥ piso declarado antes do experimento (poder: V2.2 mediu
   ~2.551 efetivas para EV +4,4% a poder 80%; amostras menores só podem
   concluir "sem evidência suficiente").
4. Calibração probabilística fora da amostra aceitável (Brier melhor que
   a referência de probabilidade constante; tabela de confiabilidade sem
   desvio grosseiro).
5. Resultado não dependente de um único fold/regime (walk-forward com
   purge = expiração e embargo).

Sem cumprir todos: veredito **sem evidência suficiente — AGUARDAR**.
Aprovação técnica do motor não é alegação de rentabilidade.

## Regras de dados e rotulagem

- Fonte M1: Coinbase pública (BTC/ETH). Preço de referência apenas; preço
  da corretora (Olymp Trade) é desconhecido e modelado como incerteza.
- Decisão no fechamento do candle t usando só dados ≤ t; entrada de
  referência = open de t+1; expiração = close do candle que termina em
  entrada + expiração. Empate = reembolso (hipótese contratual a
  confirmar; sensibilidade com empate=perda reportada).
- Payout por operação, nunca média colapsada. Grade de sensibilidade:
  0,70 / 0,75 / 0,80 / 0,85 / 0,90.
- Holdout protegido (`storage/history_4y/`) não é usado nesta fase.
- Sem dinheiro real, sem execução automática, sem alteração autônoma de
  estratégia.

---

## Adendo de 11/12/2026 — correções pós-auditoria e rodada 2

Adendo datado, sem reescrever o pré-registro acima. Registra divergências
e correções encontradas pela auditoria independente (0 críticos, 11
importantes) **depois** da rodada 1 — portanto não são pré-registro da
rodada 2, são correções declaradas com os números da rodada 1 já
conhecidos:

1. **EMA+RSI: implementação ≠ texto pré-registrado.** O pré-registro diz
   "filtro 30–70"; a implementação testada (`TrendEmaRsi` v1.0.0) exige
   RSI ≥ 50 para CALL / RSI ≤ 50 para PUT, com força reduzida em
   RSI > 75 / RSI < 25. A hipótese efetivamente testada é a da
   implementação; o texto 30–70 não descreve o que rodou.
2. **P-valores por fold não foram registrados na rodada 1**, embora este
   pré-registro mande registrar todo cálculo de valor-p. Corrigido: a
   rodada 2 registra agregados e por fold (contexto `scope=fold`,
   descritivo) no mesmo ledger append-only, sem apagar linhas da rodada 1.
3. **Rodada 2 substitui os números da rodada 1.** Mudanças de método
   declaradas: R1 com `min_shift = ceil(expiração/grade)` (exclui
   deslocamentos com janelas sobrepostas), binomial vs breakeven sobre
   n_eff (`wins_eff = round(win_rate × n_eff)`, aproximação declarada),
   veredito com critérios 4/5 operacionalizados (Brier < 0,25; maioria
   estrita dos folds com win_rate > breakeven), Bonferroni, sensibilidade
   a payout 0,70–0,90 e EV com empate=perda reportados por combinação.
4. Família primária (24 testes), margem, alfa, piso de n_eff e desenho
   walk-forward permanecem os do pré-registro original.
