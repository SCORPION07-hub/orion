# Auditoria metodológica — diagnóstico de frequência e regime

**Data:** 06/12/2026. **Autorização:** Atlas (06/12/2026) — revisão
crítica dos achados do diagnóstico de regime, **não** a criação
de uma variante. **Não foram alterados código, parâmetros ou
estratégias. Não foram executados novos backtests.** A auditoria
reproduziu o diagnóstico já autorizado (mesmos parâmetros, mesmos
dados) apenas para extrair os dados por trade e verificar a
metodologia; a reprodução foi conferida contra o JSON do
diagnóstico. Script de auditoria (fora do repositório):
`/tmp/audit_regime.py`. Diagnóstico auditado:
`docs/DIAGNOSTICO_REGIME.md` e
`storage/reports/diagnostico_regime_2026-12-06.json`.

## 1. Reprodução — os números conferem

A reprodução encontrou exatamente os mesmos totais do
diagnóstico: MACD 72 trades, P&L +4.827,15; TrendRSI 379
trades, P&L −5.364,37. A checagem manual do ADX médio de um
trade (maior ganho do MACD, entrada 04/11/2024, 317 linhas)
bateu exatamente: script 28,0951 = manual 28,0951. O cálculo
está correto como documentado. Os problemas abaixo são
metodológicos, não de implementação.

## 2. Como foi calculado o ADX médio durante cada trade

Fórmula: média (nanmean) do ADX nas linhas da entrada à saída,
**inclusive** (`adx[entry_idx : exit_idx + 1]`). O ADX em si é
causal (suavização de Wilder via ewm, `adjust=False`, só usa
dados até a linha). O primeiro ADX válido do segmento é a linha
26; as entradas começam na linha ≥ 250 (warm-up) — nenhum trade
tem ADX indefinido. O ADX na entrada é conhecido no momento da
entrada (usa só dados até o fechamento da linha de entrada).

**Achado 1 — a classificação é ex post, não acionável.** O ADX
médio usa linhas posteriores à entrada, incluindo a linha de
saída. Isso não é vazamento no backtest (o backtest nunca usa
ADX), mas a classificação "viveu em tendência" só existe depois
que o trade termina. O relatório já dizia isso; a auditoria
confirma e quantifica o efeito (ver §5).

**Achado 2 — o maior trade do diagnóstico ilustra o problema.**
O maior ganho do MACD (+30,92%, entrada 04/11/2024) entrou com
ADX 22,69 (consolidação) e teve ADX médio 28,10 (tendência)
durante o trade. O trade que mais contribuiu para o resultado
do MACD seria classificado como "consolidação" por qualquer
filtro de entrada — e como "tendência" pela classificação
durante o trade. As duas classificações discordam justamente no
trade mais importante.

## 3. Vazamento de informação futura e viés de seleção

**Vazamento 1 — mediana de volatilidade calculada com o futuro.**
A mediana da volatilidade realizada foi calculada sobre as
linhas avaliadas de **todo** o desenvolvimento (24 meses). Um
trade de 2024 foi classificado como "volatilidade alta/baixa"
com um limiar que inclui dados de 2025. Para um diagnóstico
descritivo, é aceitável; para uma regra, seria vazamento. O
efeito não é desprezível: recomputando a classificação com
**mediana expansiva** (só dados até o trade), o resultado muda
— volatilidade alta: 30 trades, P&L +3.564 (era 36 trades,
+6.692); volatilidade baixa: 42 trades, P&L +1.263 (era 36
trades, **−1.865**). A direção sobrevive (alta > baixa), mas o
balde de baixa volatilidade troca de sinal. **O achado de
volatilidade do diagnóstico depende parcialmente da calibração
com o futuro.**

**Vazamento 2 — o ADX médio usa o futuro do trade.** Ver §2,
Achado 1. Não afeta o backtest; afeta a interpretação: o ADX
médio não pode ser lido como "trades que entram em tendência
ganham mais".

**Viés de seleção 1 — os baldes são condicionados à regra.**
Os 72 trades do MACD não são uma amostra aleatória do mercado:
são os trades que o cruzamento do MACD selecionou. O cruzamento
dispara mais em certos regimes — a divisão 17 (tendência) vs 55
(consolidação) nas entradas é produto da seletividade da regra,
não de um experimento. A comparação entre baldes compara dois
subgrupos selecionados, não dois grupos equivalentes.

**Viés de seleção 2 — o ADX médio é endógeno ao resultado.**
A regra de saída do MACD (cruzamento para baixo) dispara quando
a tendência quebra. Um trade vencedor e longo é, por construção,
um trade que permaneceu em tendência — então "trades com ADX
médio alto ganharam mais" é parcialmente tautológico: o trade
durou porque a tendência durou. O mesmo vale para o TrendRSI:
em consolidação, as EMAs oscilam e o sinal SELL dispara logo
após o BUY, gerando muitos trades curtos e perdedores — o
acerto de 15% em consolidação é, em parte, mecânico da regra,
não uma propriedade do mercado.

**Não há vazamento no backtest.** As estratégias v1 não usam
ADX nem volatilidade; os sinais foram calculados por segmento
com warm-up, como no lab; o holdout não foi tocado.

## 4. Consistência das classificações ao longo das janelas

**A classificação ADX > 25 não é estável no tempo.** A fração
de linhas avaliadas com ADX > 25 varia de 32% a 63% por mês
(ADX mediano mensal entre 21,1 e 33,3). Em abril/2025, só 32%
das linhas eram "tendência"; em julho/2024, 61%. "Tendência"
significa coisas diferentes em períodos diferentes — o limiar
divide a amostra de forma desigual ao longo do tempo, o que
enfraquece a comparabilidade entre janelas.

**O padrão entrada-em-tendência não é consistente por janela.**
MACD, por trimestre (retorno médio de entradas em tendência vs
consolidação): set–nov/2024: +1,14% vs **+6,54%** (consolidação
melhor); dez/2024–fev/2025: −3,47% vs +0,65%; mar–mai/2025:
+8,02% vs +1,03%; jun–ago/2025: −1,14% vs −0,69%;
set–nov/2025: +0,97% vs −1,52%. O padrão agregado (tendência
+1,59% vs consolidação +0,47%) se inverte em 2 de 5 janelas e
só aparece em 2. Cada janela tem 6 a 12 trades, com 1 a 3
entradas em tendência — **a análise por janela é fraca demais
para sustentar qualquer conclusão**.

## 5. Dependência de poucos trades ou períodos

**O resultado do MACD por regime depende de poucos trades.**
- Balde de entrada em consolidação (55 trades, P&L +1.553): o
  maior trade é 209% do P&L do balde; os 3 maiores, 417% — sem
  eles, o balde seria fortemente negativo.
- Balde de entrada em tendência (17 trades, P&L +3.274): o
  maior trade é 77%; os 3 maiores, 163% — sem eles, o balde
  também seria negativo.
- Balde de ADX médio em tendência (38 trades, P&L +7.791): os
  3 maiores trades são 99% do P&L do balde.
- Ou seja: **os três baldes "positivos" do MACD dependem dos
  mesmos poucos trades.** Sem os 3 maiores ganhos, nenhum balde
  do MACD ficaria positivo.

**O resultado do TrendRSI em consolidação é o mais robusto do
diagnóstico.** Balde de ADX médio em consolidação (252 trades,
P&L −15.482): o maior trade é só 4% do P&L do balde; os 3
maiores, 9%. A perda em consolidações é difusa e sistemática,
não depende de outliers. O balde de ADX médio em tendência
(127 trades, P&L +10.117) também é razoavelmente difuso (top 3
= 26%).

**Sensibilidade ao limiar do ADX.** Com limiar 20: tendência
29 trades (+1,78%) vs consolidação 43 (+0,03%). Com limiar 30:
tendência 9 trades (+2,42%) vs consolidação 63 (+0,49%). A
direção se mantém, mas o veredito pré-registrado nunca vira
"consistente" (o balde de consolidação nunca fica negativo) e,
com limiar 30, o balde de tendência cai para 9 trades — abaixo
do mínimo de 10 do pré-registro. O veredito é robusto ao
limiar; a amostra, não.

## 6. Vereditos da auditoria

| Achado do diagnóstico | Veredito |
|---|---|
| Cálculo do ADX médio | Correto como documentado; classificação ex post (não acionável) |
| ADX na entrada | Sem vazamento (causal, conhecido na entrada); sem poder preditivo demonstrado |
| Volatilidade (mediana global) | **Parcialmente comprometido** — depende da calibração com o futuro; com mediana expansiva, o balde de baixa troca de sinal |
| MACD: regime na entrada | **Frágil** — 17 trades no balde, top 3 = 163% do P&L, padrão inconsistente por janela (inverte em 2 de 5) |
| TrendRSI: regime durante o trade | **Descritivamente robusto** — perda em consolidações é difusa (top 3 = 9%) e sistemática, mas ex post e parcialmente mecânica da regra |
| MACD diário: "praticamente sem sinal" | **Confirmado** — 3 a 15 sinais em 24 meses; nenhuma análise adicional muda isso |
| TrendRSI diário: frequência não explica a escassez | **Confirmado** — 194 a 293 sinais BUY viraram 12 a 16 trades; a razão trades/BUY (0,04–0,08) é aritmética, não inferência |

## 7. Conclusão

A auditoria **não encontrou erro de cálculo** no diagnóstico —
os números conferem e a reprodução é exata. Encontrou três
fraquezas metodológicas que limitam o que se pode concluir:

1. **A classificação de volatilidade usa o futuro** (mediana
   global). Sem ela, o achado enfraquece e o balde de baixa
   volatilidade troca de sinal.
2. **O resultado do MACD por regime depende de poucos trades**
   e não é consistente por janela. Não sustenta uma hipótese de
   filtro de regime.
3. **O ADX médio durante o trade é endógeno ao resultado** e
   ex post — explica o passado, não prevê a entrada.

O achado mais sólido do diagnóstico é o mais negativo: **o
TrendRSI perde de forma difusa e sistemática em consolidações**
(252 trades, 15% de acerto, top 3 = 9% do P&L). Isso diz o que
a regra faz de errado, não o que fazer de certo — e não autoriza
nenhuma variante por si só.

**Nenhuma alteração de código, parâmetro ou estratégia foi
feita. Nenhum novo backtest foi executado.** A variante
experimental continua não autorizada. Aguardar a decisão do
Atlas sobre a hipótese experimental.
