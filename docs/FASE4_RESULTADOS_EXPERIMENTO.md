# FASE 4 — Resultados do experimento pré-registrado (rodada 2)

Execução: `scripts/fase4_experimento.py` (desenho declarado no próprio
script e em `docs/FASE4_PRE_REGISTRO.md`, antes de rodar). Dados: Coinbase
M1 BTC/ETH, 45 dias completos sem lacunas (64.800 candles/ativo,
`docs/FASE4_DADOS_M1.md`). Walk-forward 5 folds, purge = expiração,
embargo = expiração, calibração por buckets só no treino, grade de decisão
de 5 min, janela trailing de 300 candles, payout primário 0,80
(p* = 55,56%). Família primária: 24 testes, Holm sobre p R1 circular.

**Rodada 2 (11/12/2026, pós-auditoria independente): estes números
substituem os da rodada 1.** Correções de método declaradas no adendo do
pré-registro: R1 com `min_shift = ceil(expiração/grade)`, binomial sobre
n_eff, veredito com critérios 4/5 (Brier < 0,25; maioria dos folds acima
do breakeven), Bonferroni/sensibilidade/empate=perda reportados. Ledger
`evidencias/fase4_pvalues.jsonl`: 672 registros (96 da rodada 1
preservados + 576 da rodada 2, incluindo 480 p-valores por fold
descritivos que a rodada 1 não registrava); cadeia íntegra. Resultados
completos: `evidencias/fase4_experimento_resultados.json` (com
`p_bonferroni`, `payout_sensitivity` 0,70–0,90 e `ev_tie_is_loss` por
combinação).

## Veredito: 24/24 sem evidência suficiente — AGUARDAR

Nenhuma combinação cumpriu os critérios (ci_low > p* + 0,05, p Holm <
0,05, n_eff ≥ 2.551, Brier < 0,25 e maioria dos folds acima do
breakeven, simultaneamente).

## Família primária (payout 0,80)

| Ativo | Estratégia | Exp | n | n_eff | Win rate | IC95 (n_eff) | EV/trade | p R1 | p Holm | p Bonferroni | Brier |
|---|---|---|---|---|---|---|---|---|---|---|---|
| BTC | Donchian 20 | 5 | 1.399 | 1.399 | 47,8% | [45,2; 50,4] | -13,9% | 0,980 | 1,000 | 1,000 | 0,250 |
| BTC | Donchian 20 | 10 | 1.399 | 1.227 | 46,4% | [43,6; 49,2] | -16,5% | 0,998 | 1,000 | 1,000 | 0,249 |
| BTC | Donchian 20 | 15 | 1.399 | 1.114 | 45,0% | [42,1; 48,0] | -18,9% | 1,000 | 1,000 | 1,000 | 0,249 |
| BTC | EMA9/21+RSI | 5 | 9.351 | 9.349 | 47,5% | [46,5; 48,6] | -14,4% | 1,000 | 1,000 | 1,000 | 0,250 |
| BTC | EMA9/21+RSI | 10 | 9.350 | 5.020 | 47,0% | [45,6; 48,3] | -15,5% | 1,000 | 1,000 | 1,000 | 0,249 |
| BTC | EMA9/21+RSI | 15 | 9.349 | 3.423 | 46,9% | [45,2; 48,6] | -15,6% | 1,000 | 1,000 | 1,000 | 0,249 |
| BTC | Reversão Bollinger+RSI | 5 | 462 | 462 | 56,1% | [51,5; 60,5] | 0,9% | 0,006 | 0,120 | 0,144 | 0,249 |
| BTC | Reversão Bollinger+RSI | 10 | 462 | 430 | 57,1% | [52,4; 61,7] | 2,9% | 0,003 | 0,066 | 0,072 | 0,247 |
| BTC | Reversão Bollinger+RSI | 15 | 462 | 416 | 55,2% | [50,4; 59,9] | -0,6% | 0,006 | 0,120 | 0,144 | 0,250 |
| BTC | Momentum ROC10 | 5 | 8.116 | 8.115 | 47,3% | [46,2; 48,4] | -14,9% | 1,000 | 1,000 | 1,000 | 0,250 |
| BTC | Momentum ROC10 | 10 | 8.115 | 4.547 | 47,0% | [45,5; 48,4] | -15,4% | 1,000 | 1,000 | 1,000 | 0,249 |
| BTC | Momentum ROC10 | 15 | 8.114 | 3.183 | 47,1% | [45,4; 48,9] | -15,2% | 1,000 | 1,000 | 1,000 | 0,249 |
| ETH | Donchian 20 | 5 | 1.285 | 1.282 | 46,0% | [43,3; 48,8] | -17,1% | 1,000 | 1,000 | 1,000 | 0,249 |
| ETH | Donchian 20 | 10 | 1.285 | 1.142 | 46,6% | [43,7; 49,5] | -16,1% | 0,993 | 1,000 | 1,000 | 0,251 |
| ETH | Donchian 20 | 15 | 1.285 | 1.052 | 43,9% | [40,9; 46,9] | -21,0% | 1,000 | 1,000 | 1,000 | 0,248 |
| ETH | EMA9/21+RSI | 5 | 9.323 | 9.307 | 47,0% | [46,0; 48,1] | -15,3% | 1,000 | 1,000 | 1,000 | 0,250 |
| ETH | EMA9/21+RSI | 10 | 9.322 | 4.981 | 46,5% | [45,1; 47,9] | -16,3% | 1,000 | 1,000 | 1,000 | 0,249 |
| ETH | EMA9/21+RSI | 15 | 9.321 | 3.422 | 46,0% | [44,3; 47,7] | -17,2% | 1,000 | 1,000 | 1,000 | 0,248 |
| ETH | Reversão Bollinger+RSI | 5 | 422 | 422 | 58,1% | [53,3; 62,7] | 4,5% | 0,001 | 0,024 | 0,024 | 0,252 |
| ETH | Reversão Bollinger+RSI | 10 | 422 | 391 | 57,6% | [52,6; 62,4] | 3,6% | 0,003 | 0,066 | 0,072 | 0,253 |
| ETH | Reversão Bollinger+RSI | 15 | 422 | 380 | 58,9% | [53,9; 63,7] | 6,0% | 0,001 | 0,024 | 0,024 | 0,246 |
| ETH | Momentum ROC10 | 5 | 8.493 | 8.480 | 47,2% | [46,1; 48,2] | -15,1% | 1,000 | 1,000 | 1,000 | 0,249 |
| ETH | Momentum ROC10 | 10 | 8.492 | 4.691 | 46,4% | [45,0; 47,8] | -16,4% | 1,000 | 1,000 | 1,000 | 0,249 |
| ETH | Momentum ROC10 | 15 | 8.491 | 3.261 | 46,2% | [44,5; 47,9] | -16,9% | 1,000 | 1,000 | 1,000 | 0,249 |

## O que mudou da rodada 1 (destaque)

- **Vereditos e counts: inalterados** (24/24 AGUARDAR; n/wins/losses/
  ties idênticos nas 48 combinações). Nenhuma conclusão muda.
- p R1 mexeu pouco com o `min_shift`: BTC reversão 5 min Holm
  0,084 → 0,120; BTC reversão 15 min 0,152 → 0,120; ETH reversão
  10 min 0,084 → 0,066. ETH reversão 5 e 15 min seguem Holm = 0,024
  (Bonferroni idem), mas reprovam nos demais critérios: ETH 5 min
  falha também Brier (0,252 ≥ 0,25) e maioria de folds; ETH 15 min
  passa Brier (0,246) e folds, mas ci_low = 53,9% < 60,6% e
  n_eff = 380 ≪ 2.551.
- Binomial vs breakeven agora sobre n_eff (antes n bruto sobreposto):
  p-valores das células de reversão ficaram maiores/mais honestos
  (ex.: ETH reversão 10 min 0,215 → 0,230); nenhum era decisório.

## Leitura honesta

- **Tendência/momentum/Donchian em M1 perdem de forma consistente** nos
  dois ativos e nas três expirações (win rate 44–48%, EV −14% a −21% por
  trade a payout 0,80), piores que o baseline aleatório (EV ≈ −9% a −10%,
  o custo estrutural do payout). O Donchian não mostra vantagem alguma
  aqui — consistente com a evidência spot contrária (V2) e sem relação
  demonstrável com o episódio manual 16/6 em demo.
- **Reversão à média (Bollinger+RSI) é a única hipótese não refutada:**
  EV pontual positivo em 5 de 6 células e p R1 ajustado significativo em
  2 (ETH 5 e 15 min). Mas n_eff = 380–462, muito abaixo do piso de poder
  2.551, e ci_low (50–54%) abaixo de p* + margem (60,6%). É hipótese a
  investigar com mais dados e pré-registro próprio — **não é vantagem
  demonstrada** e não autoriza operar.
- Baselines: sempre-PUT ganhou do sempre-CALL no período (mercado em
  queda nos 45 dias) e mesmo assim EV negativo (−6% a −8%): direção do
  período não é estratégia.
- Brier ≈ 0,246–0,253 em tudo: probabilidades calibradas por bucket mal
  se distinguem da referência 0,25. Calibração não está demonstrada.
- Sensibilidade a payout (EV analítico dos counts, por combinação no
  JSON): a payout 0,70 só ETH reversão 15 min fica levemente positivo
  (+0,1%); a 0,90, as 6 células de reversão ficam positivas (+4,9% a
  +11,9%) e tendência/momentum/Donchian continuam negativos.
- Empate=perda: empates são raros nestes dados (0–1 por célula da
  família); EV com empate=perda ≈ EV com reembolso (diferença ≤ 0,3 p.p.
  por trade nas células de reversão). A regra contratual segue a
  confirmar, mas não é ela que decide este resultado.
- Preços são de referência (Coinbase). Divergência para a corretora,
  latência e liquidação reais só piorariam os números; nada aqui é
  resultado operacional.

## Consequência para o motor

Com a evidência atual, o comportamento correto do motor é **AGUARDAR**
em todas as combinações testadas. O estimador de probabilidade não deve
ser treinado nestes 45 dias para "liberar" CALL/PUT: seria exatamente o
overfitting que o pré-registro existe para impedir. Próximo passo
científico (fora desta fase, requer autorização): coleta M1 longa +
pré-registro focado na hipótese de reversão, com poder calculado.

## Backlog documentado (não implementado nesta rodada)

- Dashboard do Motor Binário e forward/paper contínuo: não existem
  nesta fase; integração testada é motor + estimador + registry + risco
  (`tests/test_binary_integration.py`).
- Âncora externa (hash/seq final fora do arquivo) para detectar
  truncamento de sufixo do ledger/registry: a hash-chain sozinha não
  detecta; limitação declarada nos módulos.
