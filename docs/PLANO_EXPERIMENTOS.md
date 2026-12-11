# Plano corrigido — Experimentos do ORION

Data: 06/12/2026. Status: **plano aprovado com ressalva estatística
(Atlas, 06/12/2026); EXP-0 autorizada e APROVADA; auditoria do
Loide concluída; correções pós-auditoria executadas; EXP-1
AUTORIZADA (Atlas, 06/12/2026, escopo controlado)**. Execução de
EXP-1 em andamento: passo 4 (correções de metodologia) concluído
em 06/12/2026 — holdout limpo, warm-up dinâmico, B&H diluído,
Bonferroni/Holm, walk-forward lab, loader de 4 anos. Passos 1
(identificar o 90%) e 2 (token Brapi) aguardando o Atlas. Abertura
do holdout **não autorizada** — nenhuma estratégia nova.

Origem: metodologia do Loide, aprovada pelo Atlas com cinco
correções (primeira revisão), e revisada novamente pelo Atlas com
seis pontos (esta revisão). Observação: o documento original do
plano do Loide não chegou a este chat — a metodologia abaixo foi
reconstruída a partir do trabalho do ORION até aqui (Fase 1,
Etapas 2–5, reavaliação) e corrigida com as observações do Atlas.
Se o plano do Loide tiver itens além destes, o Atlas deve enviá-lo
para incorporar.

## 1. Meta

A meta de 80% de acerto continua **abandonada**. A meta é a definida
pelo Atlas: construir uma estratégia consistentemente lucrativa, com
risco controlado e resultados verificáveis. Taxa de acerto é métrica
de relatório, nunca a meta.

## 2. As cinco correções do Atlas

### 2.1 Holdout parcialmente contaminado — revisado

**Problema atual (confirmado no código):** em `evaluate_strategy` e
em `walk_forward`, os indicadores são calculados sobre o DataFrame
inteiro antes da divisão. Os indicadores são causais (só usam o
passado), então não há vazamento de futuro — mas o trecho de teste
herda o aquecimento do treino. Não é um teste limpo do zero.

**Correção:**
- O teste **recebe o histórico anterior como aquecimento**: os
  indicadores do teste são calculados sobre
  `[início do teste − warm-up, fim]`. O histórico anterior é usado —
  não é ignorado. O que não acontece é **avaliar** os candles de
  aquecimento: nenhum trade, retorno ou métrica conta esses candles.
- O mesmo vale para o treino (seus indicadores usam o histórico
  anterior a ele, quando existir) e para cada janela de walk-forward
  (indicadores recalculados sobre
  `[início do treino − warm-up, fim do teste]`, avaliando só o teste).
- Verificação: teste automatizado provando que alterar um dado do
  treino não muda nenhum resultado do teste; e que os indicadores
  nas linhas avaliadas são idênticos calculados com warm-up ou com
  o histórico completo (tolerância de ponto flutuante).
- **Correção pendente (EXP-0, 06/12/2026, aguardando decisão do
  Atlas):** a verificação acima é inalcançável com warm-up 35.
  Medido: erro de até 13,5% da amplitude (MACD), 3,0% (RSI),
  < 0,3% (EMAs); com warm-up 200, erro < 1e-6 em todos. Warm-up =
  maior período garante indicadores definidos, não idênticos.
  Proposta: tolerância explícita de 1e-6 com warm-up ~200 linhas
  (ver docs/EXP0_RELATORIO.md §3.2).
- **Decisão do Atlas (06/12/2026):** tolerância máxima de 1e-6
  APROVADA, mas deve ser comprovada com histórico suficiente — não
  basta assumir que 200 linhas sempre resolvem. A comprovação faz
  parte das correções da EXP-0 autorizadas.

#### 2.1a Warm-up — respeita o maior período utilizado

- `warm-up` = maior período (lookback) entre os indicadores usados
  no experimento. Piso: 35 linhas (MACD 26+9, o maior dos
  indicadores atuais).
- Se o experimento usar SMA200 ou EMA200 → `warm-up` = 200 linhas.
- Regra: o warm-up nunca é menor que o maior lookback; se um novo
  indicador for adicionado, o warm-up é recalculado — e os
  experimentos anteriores são revalidados se o warm-up mudar o
  conjunto de linhas avaliadas.
- Os candles de warm-up nunca entram na avaliação (nem trades, nem
  métricas, nem B&H).

### 2.2 Histórico de aproximadamente 4 anos por ativo

**Problema atual:** 2 anos por ativo. Poucos trades nas diárias
(1–15 em 2 anos) e poucos regimes de mercado.

**Correção:**
- Coletar ~4 anos (dez/2022 a dez/2026) para todos os ativos da
  lista definitiva (§6).
- BTC 1h: ~35.040 candles (Coinbase, 300 por requisição, ~117
  requisições). BTC/ETH 1d: ~1.461 linhas. B3/FIIs 1d: ~1.000 pregões.
- Os arquivos de 2 anos **não são apagados nem sobrescritos** — a
  coleta de 4 anos vai para `storage/history_4y/` (mesmo formato e
  manifesto: fonte, timeframe, período, qualidade, proventos).
- O carregador (`data/history.py`) será estendido para ler os dois
  períodos; a reavaliação de 2 anos continua reproduzível.
- 4 anos cobrem mais regimes (bear 2022, alta 2023–2024, queda
  2025–2026), o que aumenta trades e poder estatístico.

**Orçamento dos 4 anos — aquecimento, desenvolvimento e validação:**
- Os 4 anos precisam comportar as três etapas; nenhuma é sacrificada.
- **Correção do Atlas (06/12/2026): a divisão do experimento é 24
  meses de desenvolvimento e 12 meses de holdout, com 250 candles
  de aquecimento** (do plano original do Loide). A divisão 60/40
  das linhas avaliadas era uma reconstrução da Debi e está
  **superada** — não usar. Diários (~1.000 pregões): reservatório
  de aquecimento ~250 pregões + desenvolvimento ~500 pregões
  (24 meses) + holdout ~250 pregões (12 meses). BTC 1h: aquecimento
  250 candles + desenvolvimento 24 meses + holdout 12 meses.
- Walk-forward (desenvolvimento): treino 250 / teste 125 (diário),
  treino 4.320 / teste 2.160 (BTC 1h), com warm-up anteposto a
  cada janela.
- Regra de mínimo: a validação precisa ter no mínimo 250 linhas
  avaliadas (diário) ou 2.000 (horário). Se os 4 anos não
  comportarem aquecimento + desenvolvimento + validação mínima, a
  coleta é estendida (5 anos) — nunca se corta a validação.
- 4 anos é objetivo de coleta, não teto.
- **Holdout antigo (Atlas, 06/12/2026): 05/12/2025 a 04/12/2026.**
  Já foi parcialmente contaminado e serve apenas para diagnóstico
  dos ativos cujos resultados foram vistos — não é validação limpa.

### 2.3 Corrigir o cálculo do Buy & Hold diluído

**Problema atual (confirmado no código):** `run_backtest` calcula
`buy_and_hold_return = último close / primeiro close − 1` sobre o
período inteiro — totalmente investido. A estratégia, porém, fica
fora do mercado na maior parte do tempo. Comparar o retorno de uma
estratégia parcialmente investida com um B&H totalmente investido
mistura habilidade de timing com exposição.

**Correção — dois benchmarks separados, com definição matemática:**

Sejam `p_0, …, p_N` os closes do período avaliado, e `r_i =
p_{i+1}/p_i − 1` o retorno do ativo na linha `i`.

- **Buy & Hold integral** (o atual, mantido como referência):
  `R_int = p_N / p_0 − 1 = ∏(1 + r_i) − 1`.
- **Benchmark de exposição equivalente (B&H diluído):** para cada
  trade `k` da estratégia, com entrada no preço `p_in,k` e saída no
  preço `p_out,k` (os mesmos preços de execução do backtest),
  fator `f_k = p_out,k / p_in,k`. Então
  `R_dil = ∏_k f_k − 1`.
  Períodos fora do mercado contribuem com fator 1 (caixa rende 0).
  É exatamente o retorno de manter o ativo só nos períodos em que a
  estratégia estava investida, sem custos.
- **Tempo investido:** `T = (linhas com posição aberta) / (linhas
  avaliadas)`.
- **Superação:** a medida de habilidade é `R_estratégia − R_dil`.
  A superação contra o integral (`R_estratégia − R_int`) continua
  sendo reportada, separadamente, mas não é a medida de habilidade.
- O benchmark diluído é **bruto** (sem custos); os custos se aplicam
  só à estratégia.
- Verificação: teste automatizado — estratégia sempre investida tem
  `R_dil = R_int`; estratégia nunca investida tem `R_dil = 0`; e o
  `R_dil` calculado a partir dos trades é igual ao produto dos
  retornos do ativo nas linhas com posição aberta.

### 2.4 Considerar múltiplas tentativas na correção estatística

**Problema atual:** na reavaliação foram testadas 14 combinações
(estratégia × ativo × timeframe). Um intervalo de confiança de 95%
por combinação não significa 95% no conjunto — a chance de pelo
menos um falso positivo cresce com o número de testes. Um resultado
"bom" entre muitos testes pode ser sorte.

**Correção:**
- **Família de testes:** todas as combinações (estratégia × ativo ×
  timeframe) avaliadas na rodada, incluindo as descartadas e o
  experimento de 90% quando identificado. Tamanho `m` declarado
  **antes** de rodar. Adicionar uma combinação depois exige recontar
  `m` e recorrigir tudo — nada de incluir variantes após ver os
  resultados sem pagar o preço estatístico.
- **Teste de hipótese por combinação (ressalva do Atlas, 06/12/2026):
  o teste binomial de 50% fica apenas como métrica complementar e
  NÃO é usado para aprovar estratégias.** A evidência principal é:
  expectância líquida positiva, bootstrap em blocos, comparação com
  entradas aleatórias R1, Profit Factor e Calmar — com correção de
  múltiplas tentativas.
- O valor-p binomial continua sendo calculado e corrigido por
  Bonferroni (`p_adj = min(1, p · m)`), com Holm-Bonferroni como
  verificação secundária — mas como métrica complementar, não como
  critério de aprovação.
- **Intervalos de confiança** da taxa de acerto usam o nível
  corrigido (`1 − 0,05/m`) — como complemento, não como única
  correção.
- **Regra de decisão (atualizada):** evidência exige expectância
  líquida positiva, bootstrap em blocos favorável, superioridade
  sobre entradas aleatórias R1, PF e Calmar dentro dos critérios, e
  correção de múltiplas tentativas — **e** os critérios de veredito
  (≥ 20 trades no teste, PF > 1,2, maioria das janelas lucrativas).
  Um valor-p bruto < 0,05 sem correção não é evidência.
- **Pendente de definição (plano do Loide):** os protocolos de
  bootstrap em blocos, entradas aleatórias R1 e Calmar, e as
  especificações da EXP-0 (testes G0 e modo legacy) fazem parte do
  plano do Loide, que não chegou a este chat. Serão incorporados
  quando recebidos — nada disso será inventado pela Debi.
  **Atualização 06/12/2026:** o Atlas enviou as especificações da
  EXP-0 — ver §9.
- Critérios de veredito são fixados **antes** de rodar (prática já
  adotada em `scripts/reevaluate.py`, agora formalizada): 0 trades =
  descartar; < 20 trades no teste = sem evidência; ≥ 20 trades com
  PF > 1,2 e maioria das janelas lucrativas = evidência de vantagem.
- O experimento de 90% (§3) será julgado com esta correção.

### 2.5 Em caso de conflito no mesmo candle, prevalece o stop

**Situação atual:** a regra já existe em `risk/guards.py`
(`check_stop_take_ohlc`: se mínima e máxima atingem os dois limites
no mesmo candle, sai no stop) e já tem teste. Mas não estava
formalizada como regra do projeto, e o backtest não usa stop/take.

**Correção:**
- Regra formal do ORION, válida em **toda** simulação com stop/take:
  mínima ≤ stop e máxima ≥ take no mesmo candle → saída no stop,
  no preço do stop. É a saída conservadora (a pior das duas).
- Toda simulação futura com stop/take deve usar
  `check_stop_take_ohlc` (nunca checagens separadas de stop e take).
- O backtest atual continua sem stop/take (long-only com saída por
  sinal); stop/take só entram nas simulações que declararem usar o
  módulo `risk`.

## 3. O experimento de 90% — preservação e investigação

**Nada foi apagado.** Todos os resultados anteriores estão
preservados: reavaliação em `storage/reports/reevaluation_2026-12-06.json`,
relatório em `docs/REAVALIACAO_ESTRATEGIAS.md`, e os resultados
anteriores (Etapas 2–5) no repositório.

**Ponto em aberto — preciso do Atlas:** nos meus registros não há
nenhum experimento com 90% de acerto. O que existe:
- Analisador BTC v1: backtest de 30 dias, 54% (24 operações).
- ORION: melhores taxas em amostras minúsculas (100% com 1–2 trades;
  PETR4 TrendRSI 100% fora da amostra com 1 trade). Nenhuma com 90%.
- Afirmação original do Kaua: 100% com a janela 11h–17h (não
  verificada no ORION).

Para preservar e investigar corretamente, o Atlas precisa identificar
o experimento: ativo, estratégia, timeframe, período e onde ele rodou
(ORION, Analisador BTC ou outro sistema). Com isso, registro:
número de operações, lucro líquido, perdas, consistência entre
janelas de walk-forward — e rodo a investigação com a metodologia
corrigida (§2): holdout limpo, histórico de 4 anos, B&H diluído e
correção por múltiplas tentativas.

**Decisão do Atlas (06/12/2026, após consultar o histórico
disponível): não conseguiu identificar o experimento original de
90%.** Não há registro confiável de ativo, estratégia, timeframe,
período ou quantidade de operações. O que ele encontrou: Analisador
BTC 54% (24 operações em 30 dias); ORION com 100% em apenas 1–2
operações; o suposto resultado de 90% foi mencionado como backtest,
sem dados suficientes para identificá-lo. **Decisão: não inventar
os dados nem incluir esses resultados como experimento
identificado. Registrar como pendência.** Localizar o original
continua sendo pré-condição para julgá-lo e incluí-lo na família
de testes da EXP-1. A família da EXP-1, por enquanto, tem as 14
combinações (2 estratégias × 7 séries) — sem o experimento de 90%.

**Veredito (Wave 2c, 11/12/2026 — decisão do coordenador):
ENCERRADO — o experimento não existe: busca exaustiva Wave 2b,
10/12/2026 (docs/FASE3_EXPERIMENTO_90_PROVA.md).** A pergunta fica
preservada no histórico acima; a pendência de "localizar o original"
está fechada — não há o que localizar.

**Regra de julgamento:** se os 90% não sobreviverem à metodologia
corrigida, o resultado é classificado como específico do backtest
(sorte, amostra pequena ou contaminação) — e não como vantagem. Se
sobreviver, vira candidato a investigação aprofundada, não aprovação
automática.

## 4. Custos — estimativas até confirmação

Os custos atuais (fee 0,1% por lado + slippage 5 bps) continuam como
**estimativas**, claramente rotulados nos relatórios. A biblioteca
mantém o padrão zero (nenhuma taxa universal inventada); as
estimativas vivem só nos scripts de experimento. Antes das conclusões
finais, o Atlas confirma as taxas reais da corretora/exchange usada.
Nenhum resultado com custos é apresentado como definitivo sem essa
confirmação.

## 5. Token Brapi e coleta de histórico longo

**Autorizado.** Passos (depois da aprovação deste plano):
1. Criar conta gratuita em brapi.dev e gerar o token. O token é do
   Kaua/Atlas — a Debi não cria conta em nome dele; ele informa o
   token por entrada segura e a Debi guarda em `.env` (`BRAPI_TOKEN`,
   nunca commitado).
2. Testar o token com um FII (HGLG11) para confirmar o acesso.
3. Coletar ~4 anos por ativo (§2.2) para `storage/history_4y/`, com
   manifesto por ativo.
4. Validar a coleta: linhas, gaps (só feriados B3), candles
   incompletos descartados, proventos registrados.

**Limitação que o token não resolve:** preços da Brapi continuam
brutos (sem ajuste de proventos). Para FIIs, o Yahoo ajustado
continua sendo a fonte primária de retorno total; a Brapi com token
serve como fonte alternativa e para ações.

## 6. Lista definitiva de ativos — universo inicial de desenvolvimento

**Limitação registrada:** as 7 séries abaixo são o universo inicial
de desenvolvimento. **Não representam o universo amplo proposto
pelo Loide**, que ainda não foi recebido neste chat. A ampliação do
universo (mais ativos, mais timeframes) depende da definição desse
universo pelo Atlas/Loide e só acontece após a validação no universo
inicial. Nenhuma conclusão deste plano deve ser lida como válida
para ativos fora dele.

A mesma lista da reavaliação, para comparabilidade direta. Nada
adicionado, nada removido.

| Ativo | Mercado | TF | Fonte primária | Fallback | Proventos |
|---|---|---|---|---|---|
| BTC | Cripto | 1h | Coinbase | — | n/a |
| BTC | Cripto | 1d | Coinbase | — | n/a |
| ETH | Cripto | 1d | Coinbase | — | n/a |
| PETR4 | B3 | 1d | Brapi (token) | Yahoo | bruto (Brapi) / ajustado (Yahoo) |
| VALE3 | B3 | 1d | Brapi (token) | Yahoo | bruto (Brapi) / ajustado (Yahoo) |
| HGLG11 | FII | 1d | Yahoo ajustado | Brapi (token) | retorno total (Yahoo) / bruto (Brapi) |
| MXRF11 | FII | 1d | Yahoo ajustado | Brapi (token) | retorno total (Yahoo) / bruto (Brapi) |

7 séries, 6 ativos. Candidatos **não** incluídos (só por decisão do
Atlas): ETH 1h, ITUB4, MGLU3 e outros FIIs.

## 7. Ordem de execução (após aprovação)

**EXP-0 autorizada (Atlas, 06/12/2026) — validação do motor, somente:**
0. EXP-0: executar os testes de integridade G0; verificar custos,
   stops, gaps e warm-up; validar a reprodutibilidade; reproduzir a
   versão antiga em modo legacy; documentar falhas e resultados.
   Sem estratégias novas, sem EXP-1, sem abrir o holdout.
   (Especificações de G0 e modo legacy pendentes — ver §2.4.)

Depois da EXP-0, e só com nova autorização:
1. Identificar o experimento de 90% (§3) e registrar seus números.
   **Não identificado — Atlas consultou o histórico em 06/12/2026 e
   não encontrou registro confiável (ativo, estratégia, timeframe,
   período ou nº de operações). Decisão dele: não inventar os dados;
   registrar como pendência; localizar o original continua sendo
   pré-condição para julgá-lo e incluí-lo na família de testes.
   Família da EXP-1, por enquanto: 14 combinações.**
   **Veredito (Wave 2c, 11/12/2026 — decisão do coordenador):
   ENCERRADO — o experimento não existe: busca exaustiva Wave 2b,
   10/12/2026 (docs/FASE3_EXPERIMENTO_90_PROVA.md).**
2. Obter e testar o token Brapi (§5).
   **Concluído em 06/12/2026 — token conectado (custom.brapi) e
   verificado (HGLG11 retornou dados).** O token fica no cofre
   seguro; nunca pelo chat.
3. Coletar o histórico de 4 anos e validar (§2.2, §5).
   **Concluído em 06/12/2026:** script
   `scripts/collect_history_4y.py` (Coinbase 1.460 dias; Brapi via
   conector para PETR4/VALE3; Yahoo ajustado para HGLG11/MXRF11;
   corte em 2022-12-06). BTC 1h 35.039 linhas (0 gaps, validação
   ~13.935); BTC 1d e ETH 1d 1.459 linhas (0 gaps, validação ~503);
   PETR4/VALE3/HGLG11/MXRF11 998 linhas (19 gaps de feriados B3,
   validação ~319). Orçamento de validação OK em todas as séries.
   Arquivos em `storage/history_4y/`; os de 2 anos intactos.
4. Implementar as correções no código: holdout limpo com aquecimento
   (§2.1), warm-up dinâmico pelo maior período (§2.1a), B&H diluído
   com definição matemática (§2.3), valores-p corrigidos por
   Bonferroni e IC corrigido (§2.4). Stop prioritário já existe
   (§2.5) — só formalizar o uso.
   **Concluído em 06/12/2026 (Debi):** `strategies/holdout.py`
   (holdout_split, prepare_segment, com verificação de isolamento);
   warm-up dinâmico em `indicators/warmup.py` (piso 35, 200 se
   SMA200/EMA200; no modo lab vale o mínimo de 200);
   `diluted_buy_and_hold` e `time_in_market` em
   `strategies/metrics.py` (e chaves novas em `compute_metrics`);
   valor-p binomial, `bonferroni_adjust`, `holm_adjust`,
   `bonferroni_confidence`; `walk_forward_lab` (recálculo por
   janela, só o teste avaliado); loader de 4 anos em
   `data/history.py` (period='4y'). Testes em
   `tests/test_exp1_methodology.py`. **272/272 testes, legacy 14/14.**
   Script do passo 5 pronto: `scripts/reevaluate_lab.py`
   (desenvolvimento 60% + holdout 40%, WF lab, R1, bootstrap,
   Bonferroni m=14) — **não executado; aguardando esclarecimento
   do Atlas sobre o holdout (ver §9.8).**
5. Re-rodar a reavaliação no histórico de 4 anos com a metodologia
   corrigida, incluindo a investigação do experimento de 90%.
   **Veredito (Wave 2c, 11/12/2026 — decisão do coordenador):
   ENCERRADO — o experimento não existe: busca exaustiva Wave 2b,
   10/12/2026 (docs/FASE3_EXPERIMENTO_90_PROVA.md). A investigação
   incluída neste passo não encontrou o experimento; a pendência de
   "localizar" está fechada.**
   **Concluído em 06/12/2026 (Debi) — SOMENTE DESENVOLVIMENTO.**
   Ordem do Atlas: holdout fechado, sem consulta nem avaliação no
   passo 5; executar só a parte de desenvolvimento (24 meses, warm-up
   250). Script `scripts/reevaluate_lab.py` (281/281 testes, legacy
   14/14), relatório em `docs/REAVALIACAO_LAB_4Y.md` e JSON em
   `storage/reports/reevaluation_lab_4y_2026-12-06.json`. Vereditos:
   **DESCARTAR** BTC 1h TrendRSI; **INVESTIGAR** BTC 1h MACD;
   **SEM EVIDÊNCIA** nas outras 12 combinações. **Nenhuma
   EVIDÊNCIA DE VANTAGEM.** Nenhum R1 p < 0,05; nenhum bootstrap
   com limite inferior > 0; todos os valores-p corrigidos = 1,0000.
   PETR4 TrendRSI (mais promissor nos 2 anos) teve sinais negativos
   fortes no desenvolvimento (R1 p = 0,9940; bootstrap IC
   inteiramente negativo) — veredito formal SEM EVIDÊNCIA (< 20
   trades), sem reclassificação posterior. Correções aplicadas
   durante a execução: gerador do R1 (composição aleatória, pegada
   duração + 1) e janela B3/FIIs estendida para 2022-11-01 (1.021
   linhas; piso do orçamento diário 250 → 240 por causa dos
   feriados). **O experimento de 90% não foi identificado (ver
   §3); a família fica com as 14 combinações.**
   **Veredito (Wave 2c, 11/12/2026 — decisão do coordenador):
   ENCERRADO — o experimento não existe: busca exaustiva Wave 2b,
   10/12/2026 (docs/FASE3_EXPERIMENTO_90_PROVA.md).**
6. Apresentar vereditos e aguardar decisão antes de qualquer nova
   estratégia ou da Etapa seguinte (`core`/`dashboard`).
   **Concluído em 06/12/2026 (Debi):** vereditos apresentados ao
   Atlas (passo 5, desenvolvimento apenas). **Decisão do Atlas
   (06/12/2026): encerrar a EXP-1 nesta etapa, sem abrir o
   holdout. Nenhuma estratégia apresentou evidência de vantagem.**
   BTC 1h TrendRSI descartado; BTC 1h MACD com investigação
   diagnóstica autorizada (só dados de desenvolvimento, sem
   alterar parâmetros, sem declarar vantagem, sem novas
   estratégias); demais combinações sem evidência. Holdout
   continua fechado. **EXP-1 registrada como concluída, sem
   estratégia aprovada.** ORION ainda não tem uma estratégia
   aprovada para gerar sinais de operação. Preservar dados,
   snapshots, resultados e estratégias v1; aguardar aprovação
   antes de qualquer nova etapa.

## 8. O que continua proibido

- Não alterar estratégias para melhorar resultados do passado.
- Não otimizar parâmetros.
- Não executar operações reais nem conectar corretoras.
- Não apagar ou descartar resultados anteriores.
- Não avançar para `core` ou `dashboard` sem autorização.

## 9. Especificações da EXP-0 (Atlas, 06/12/2026)

"Não precisamos inventar resultados; precisamos fixar regras
reproduzíveis antes de executar."

### 9.1 G0 — Integridade

Todos os testes abaixo devem passar antes de qualquer resultado ser
interpretado. Qualquer falha bloqueia a EXP-1 até correção e
reexecução dos testes afetados.

- Sem lookahead: truncar a série não pode alterar sinais já calculados.
- Reprodutibilidade: mesma entrada, configuração e semente devem
  gerar resultados idênticos.
- Reconciliação: livro de operações e curva de capital devem
  coincidir, tolerância máxima de 0,01%.
- Custos: conferir manualmente uma operação por classe, com taxa e
  slippage na entrada e saída.
- Stops: testar stop intradiário, gap abaixo do stop e stop no
  candle de entrada.
- Conflito no mesmo candle: prevalece o stop.
- Posição: proibir sobreposição e entrada no candle do sinal;
  posição aberta no fim deve ser marcada a mercado.
- Warm-up: respeitar o maior período dos indicadores e não pontuar
  candles de aquecimento.
- Dados: verificar duplicatas, gaps, candles incompletos e volume zero.
- Legacy: reproduzir os resultados antigos dentro da tolerância
  definida antes da execução.

### 9.2 R1 — Entrada aleatória

- 1.000 simulações por ativo.
- Mesmo número de operações e mesmas durações da estratégia observada.
- Datas sorteadas sem sobreposição.
- Mesmos custos, período e regras de capital.
- Sementes fixas e registradas.
- Comparar expectância líquida por operação.
- Valor-p: `p = (1 + simulações com resultado igual ou superior ao
  observado) / (1 + total de simulações)`.
- R1 é benchmark estatístico; não é estratégia operacional.
- **R1 não será executada na EXP-0.** Apenas terá sua especificação
  e testes de reprodutibilidade preparados.

### 9.3 Bootstrap em blocos

- Unidade de agrupamento: mês de entrada das operações.
- Reamostrar meses completos, com reposição.
- 10.000 reamostragens.
- Calcular a expectância líquida em cada reamostragem.
- Relatar IC de 90%.
- Para aprovação futura, o limite inferior precisa ser maior que zero.
- Registrar método, semente e quantidade de meses.
- **Também não será executado na EXP-0**; apenas especificado e
  testado tecnicamente com dados sintéticos.

### 9.4 Calmar

`Calmar = CAGR líquido / |drawdown máximo|`.

Se o drawdown máximo for zero, registrar como indefinido, não
infinito. Usar a mesma frequência e convenção de anualização para
estratégia e benchmarks.

### 9.5 Modo legacy

- Reproduzir exatamente a lógica histórica das versões TrendRSI v1
  e MACD v1.
- Não alterar os arquivos originais.
- Usar os mesmos dados, parâmetros, custos e convenções do snapshot
  histórico.
- Comparar operações, sinais, retorno, drawdown e métricas antigas.
- Registrar divergências e tolerâncias antes da execução.
- Não misturar resultados legacy com resultados do modo lab.

### 9.6 Limite da autorização

Executar somente EXP-0. Não rodar R1, bootstrap de estratégias,
EXP-1 ou novas estratégias. Não abrir o holdout. Ao concluir,
apresentar relatório com testes aprovados, reprovados, divergências
e evidências reproduzíveis. Aguardar autorização do Atlas para avançar.

### 9.7 Decisões do Atlas sobre o relatório da EXP-0 (06/12/2026)

EXP-0 **ainda não aprovada** — existe uma falha que afeta a
integridade dos resultados.

- Warm-up: tolerância máxima de 1e-6 **aprovada**, mas deve ser
  comprovada com histórico suficiente. Não basta assumir que 200
  linhas sempre resolvem.
- Falha no aquecimento: **autorizada a correção** — excluir os
  candles de aquecimento da avaliação.
- Gap no stop: **corrigir a execução para o preço de abertura**
  quando houver gap além do stop. Executar no preço do stop é
  otimista.
- Equity: **manter a marcação a mercado** e apresentar separadamente
  o patrimônio após liquidação, incluindo o custo de saída.
- Legacy: 14/14 reproduções **aprovadas**. Preservar os resultados.
- **Correções da EXP-0 autorizadas.** Depois das correções,
  executar novamente os testes afetados e apresentar o relatório
  atualizado.
- **Correções executadas (Debi, 06/12/2026):** exclusão de warm-up
  (`warm_up` em backtest/walk-forward, padrão 0), comprovação de
  1e-6 com histórico real de BTC 1h (`indicators/warmup.py`),
  execução de stop em gap na abertura (mesma regra no take, por
  simetria), MTM e liquidação separados. 228/228 testes, legacy
  14/14 reexecutado. Relatório atualizado em
  docs/EXP0_RELATORIO.md §10. Aguardando reaprovação da EXP-0.
- **EXP-0 APROVADA pelo Atlas em 06/12/2026** (relatório atualizado
  aprovado: 228/228 testes, legacy 14/14, warm-up 1e-6 validado,
  warm-up excluído, stops/takes com execução na abertura em gap,
  MTM separado da liquidação). Regra de gap no take: MANTER
  (simetria correta e documentada, confirmada pelo Atlas). EXP-1
  AINDA NÃO autorizada: antes, auditoria independente do Loide
  sobre o relatório atualizado da EXP-0 — 1) integridade do cálculo
  de equity e liquidação, 2) tratamento de gaps em stops e takes,
  3) validação do warm-up, 4) reprodução do legacy, 5) possíveis
  falhas que os 228 testes não detectaram. Depois da auditoria,
  Atlas decide sobre a EXP-1. Holdout fechado. Na conversa do
  ChatGPT, após a aprovação, o Kaua respondeu "sim" a algo do Atlas
  e o Atlas disse "Pode mandar o relatório do Loide. Vou revisar e
  decidir se a EXP-1 está liberada." — o relatório de auditoria do
  Loide ainda não existe; é o próximo passo.
- Continuam proibidos: EXP-1, R1 real, bootstrap de estratégias,
  novas estratégias e abertura do holdout.
- Localizar o experimento dos 90% continua pendente, mas não impede
  a correção técnica da EXP-0.
  **Veredito (Wave 2c, 11/12/2026 — decisão do coordenador):
  ENCERRADO — o experimento não existe: busca exaustiva Wave 2b,
  10/12/2026 (docs/FASE3_EXPERIMENTO_90_PROVA.md).**

### 9.8 Veredito do Loide e decisões do Atlas (06/12/2026)

Veredito do Loide (após receber o PDF de evidências): 1. Equity e
liquidação — Aprovado com ressalva; 2. Gaps — Aprovado com ressalva;
3. Warm-up — Aprovado com ressalva; 4. Legacy — Aprovado com
ressalva; 5. Falhas não detectadas — 7 achados, nenhum bloqueante
por si só. Nenhuma divergência bloqueia a EXP-1 por si só. Lacunas
declaradas: não executou a suíte nem o legacy; linhas citadas ~8
deslocadas do anexo. O uso gratuito do Loide acabou antes de gerar
o documento para o Atlas — o documento fica para o dia seguinte; o
veredito em texto já é o relatório.

Decisão do Atlas: **EXP-1 NÃO liberada ainda** (veredito favorável,
mas pendências podem distorcer os experimentos: stops a mercado sem
slippage, NaN em stop/take, anualização do cripto diário, mistura
de bases no Calmar).

**Correções autorizadas e executadas (Debi, 06/12/2026):**
reconciliação a 1e-9 (G0 e capital final do legacy); CAGR/Calmar
com N-1 intervalos; cripto diário com 365 períodos/ano; snapshot
com versões do pandas e do Python; warm_up mínimo 200 no modo lab
(`LAB_MIN_WARM_UP`, erro explícito); prova de igualdade de sinais
(0 divergências, 7 ativos, várias posições); bootstrap com mínimo
de 12 meses completos; NaN explícito em OHLC para stop/take, com
testes; stops a mercado com slippage na demonstração (demo
-54,59% → -55,57%); convenção de equity do Calmar documentada;
auditoria de evaluate_one e ASSETS. **245/245 testes, legacy 14/14.**
Relatório atualizado em docs/EXP0_RELATORIO.md §12.

**Ordem do Atlas:** executar somente as correções e verificações
autorizadas; rodar os testes e o legacy completo; apresentar as
verificações de sinais, warm-up e bootstrap; confirmar a auditoria
de evaluate_one e ASSETS; **não executar EXP-1, R1 real ou
bootstrap de estratégias**; aguardar nova aprovação. EXP-0 segue
aprovada; Etapa 5 segue não aprovada; holdout fechado.

**Esclarecimento do holdout (Atlas, 06/12/2026, após a pergunta da
Debi):** NÃO autorizar abrir o holdout no passo 5. Duas referências
separadas: (1) holdout antigo, 05/12/2025 a 04/12/2026, já
parcialmente contaminado, serve apenas para diagnóstico dos ativos
cujos resultados foram vistos; (2) validação do histórico de 4 anos:
o plano previa 24 meses de desenvolvimento e 12 meses de holdout,
com 250 candles de aquecimento — os 40% finais NÃO foram definidos
como substituição dessa divisão. Ordem atual: holdout fechado, sem
consulta nem avaliação no passo 5; executar o passo 5 somente na
parte de desenvolvimento; apresentar os resultados e aguardar nova
autorização. Não alterar estratégias nem abrir o holdout por
iniciativa própria. Correção aplicada: `strategies/holdout.py`
(`split_development`, divisão por calendário) e
`scripts/reevaluate_lab.py` reescrito para desenvolvimento apenas
(warm-up 250, série truncada no início do holdout antes de
qualquer cálculo; R1 e bootstrap sobre os trades do
desenvolvimento). A divisão 60/40 anterior está superada (ver
§2.2).

**Decisão do Atlas sobre o passo 5 (06/12/2026): encerrar a EXP-1
nesta etapa, sem abrir o holdout.** Nenhuma das 14 combinações
demonstrou vantagem estatística. BTC 1h TrendRSI descartado; BTC
1h MACD com investigação diagnóstica autorizada (só dados de
desenvolvimento, sem alterar parâmetros, sem declarar vantagem,
sem novas estratégias); demais combinações sem evidência. Holdout
continua fechado; nenhuma estratégia aprovada para validação
final. **EXP-1 registrada como concluída, sem estratégia
aprovada.** ORION ainda não tem uma estratégia aprovada para gerar
sinais de operação. Preservar dados, snapshots, resultados e
estratégias v1; aguardar aprovação antes de qualquer nova etapa.

**Confirmação do R1 (Debi, 06/12/2026): todos os valores-p do R1
apresentados foram calculados com a versão corrigida do gerador.**
Prova: as duas execuções anteriores ao lab final falharam antes de
produzir qualquer valor-p do R1 (a primeira no sorteio, a segunda
no cálculo do retorno simulado); a única execução completa foi a
final (16:57), após as duas correções do gerador (composição
aleatória 16:55 e pegada duração + 1). O JSON
`storage/reports/reevaluation_lab_4y_2026-12-06.json` (escrito
16:57) contém os 14 valores-p do R1, todos da versão corrigida.
Não há valor-p do R1 a recalcular. A correção está documentada em
`docs/REAVALIACAO_LAB_4Y.md` (§ Correções aplicadas durante a
execução) e em `strategies/r1.py` (docstring do gerador).

### 9.9 Investigação diagnóstica do BTC 1h MACD (Atlas, 06/12/2026)

**Autorizada e concluída em 06/12/2026 (Debi).** Escopo: comparação
MACD × TrendRSI, 6 janelas do walk-forward, perfil dos trades,
robustez descritiva, limitações. Restrições: só dados de
desenvolvimento, holdout fechado, sem alterar parâmetros/código/
estratégia, sem novas estratégias, sem declarar vantagem ou
reclassificar o MACD. Relatório em
`docs/DIAGNOSTICO_MACD_BTC1H.md`; dados em
`storage/reports/diagnostico_macd_btc1h_2026-12-06.json`; script
`scripts/diagnose_macd_1h.py` (reexecução do WF verificada contra
o lab: números idênticos).

**Achados:** o MACD não ganhou mais que o TrendRSI — perdeu menos
(lucro bruto quase igual, 20.447 vs 19.978; perda bruta 15.619 vs
25.342), por operar 5x menos (72 vs 379 trades) e segurar 5x mais
(mediana 108,5h vs 16h). O resultado positivo depende dos 3
maiores ganhos (38% do lucro bruto): sem eles o P&L vira −2.913.
As 2 janelas positivas do WF são, cada uma, um trade só (nov/2024
+30,92% e abr/2025 +17,49%). A melhor janela das duas estratégias
é a mesma (set–nov/2024, alta do BTC) — evento de mercado, não
habilidade específica. R1 p = 0,2517 e bootstrap IC 90%
[−0,59%, +2,14%] não apoiam vantagem. **Veredito segue
INVESTIGAR; nenhuma vantagem declarada.** Aguardar aprovação do
Atlas antes de qualquer nova etapa.

**Decisão do Atlas sobre o diagnóstico (06/12/2026): relatório
recebido e investigação encerrada.** Conclusão coerente com os
números. Veredito permanece INVESTIGAR. Não autoriza abrir o
holdout, alterar estratégias, otimizar parâmetros ou iniciar outra
etapa. Preservar arquivos e resultados. ORION permanece sem
estratégia aprovada para gerar sinais de operação. Aguardar nova
autorização.

### 9.10 Pausa do desenvolvimento experimental (Atlas, 06/12/2026)

**Decisão do Atlas:** pausar o desenvolvimento experimental do
ORION e revisar o plano antes de qualquer nova investigação.
Congelar o estado atual (código, dados, relatórios e resultados
preservados); holdout continua fechado; não investigar outras
estratégias agora (evitar testes sem hipótese bem definida);
revisar o plano (o que foi concluído, o que permanece pendente,
quais critérios uma estratégia precisa cumprir para avançar);
apresentar uma proposta de próxima fase (objetivo, etapas,
critérios de aprovação, riscos e custos computacionais). Sem novas
execuções nem alterações por enquanto. Próxima entrega: apenas a
proposta de planejamento; depois, aguardar aprovação.

**Proposta entregue (Debi, 06/12/2026):**
`docs/PROPOSTA_PROXIMA_FASE.md` — estado atual, pendências,
critérios de avanço, objetivo, etapas (congelamento, revisão,
decisão sobre o holdout, decisão sobre novas estratégias, decisão
de encerramento), riscos e custos computacionais. Recomendação
central: **não abrir o holdout agora**, porque nenhum candidato
cumpre os critérios de avanço — gastá-lo no MACD provavelmente
confirmaria "sem vantagem" e deixaria o projeto sem validação
limpa para qualquer estratégia futura.

**Decisão do Atlas sobre a opinião da Debi (06/12/2026): aprova
o caminho proposto, com uma condição — avançar por etapas e sem
autorização automática para a fase seguinte.** 1) Diagnóstico
pré-registrado AUTORIZADO: só dados de desenvolvimento, holdout
fechado, frequência de sinais por ativo/timeframe/estratégia,
dependência do P&L do MACD em relação ao regime (ADX e
volatilidade realizada), métricas/períodos/critérios definidos
antes, sem alterar código ou parâmetros das v1. 2) Entrega:
relatório com metodologia, resultados, limitações e conclusão;
depois, parar e aguardar. 3) Uma única variante experimental:
AINDA NÃO autorizada — só após analisar o diagnóstico e aprovar
formalmente uma hipótese pré-registrada. 4) Holdout permanece
fechado até existir candidato que cumpra os critérios de avanço.
A observação sobre frequência e regime é uma hipótese de
investigação, não uma conclusão sobre a causa dos resultados.

### 9.11 Diagnóstico pré-registrado — frequência e regime (06/12/2026)

**Pré-registro:** `docs/DIAGNOSTICO_REGIME_PRE_REGISTRO.md`
(escrito antes de qualquer análise). **Execução:**
`scripts/diagnose_regime.py`, relatório
`docs/DIAGNOSTICO_REGIME.md`, JSON
`storage/reports/diagnostico_regime_2026-12-06.json`. ADX(14)
implementado em `indicators/trend.py` (só para o diagnóstico;
v1 intactas). **285/285 testes, legacy 14/14.**

**Achados — Parte A (frequência):** MACD diário praticamente
sem sinal (3–15 BUY em 24 meses, 0,12–0,60/mês, 2–4 trades) —
a escassez se explica pela frequência; a regra é praticamente
inaplicável ao diário. TrendRSI diário dispara bastante (194–
293 BUY, 7,76–11,72/mês) mas só executa 12–16 trades
(trades/BUY 0,04–0,08) — a regra passa a maior parte do tempo
posicionada; a frequência não explica a escassez. BTC 1h tem
frequência suficiente nas duas estratégias.

**Achados — Parte B (regime, BTC 1h):** MACD — veredito
**INCONCLUSIVO** (critério pré-registrado): entradas em
tendência +1,59% (17 trades) vs consolidação +0,47% (55
trades) — direção favorável ao regime, mas o balde de
consolidação não foi negativo como o critério exigia; entradas
em vol. alta +1,90% vs baixa −0,44%; ADX médio no trade:
tendência +1,87% (38) vs consolidação −0,54% (34). TrendRSI —
veredito **NÃO APOIADO** (ADX na entrada): tendência −0,55%
(94) vs consolidação −0,05% (285); mas ADX médio no trade:
tendência +1,12% (127, acerto 0,54) vs consolidação −0,83%
(252, acerto 0,15, P&L −15.482).

**Conclusão:** o regime na entrada não prevê o resultado — a
variante óbvia (filtro ADX na entrada) **não é apoiada** e não
deve ser a hipótese a testar. O regime vivido durante o trade
separa bem os resultados, mas é informação pós-entrada. Nenhuma
vantagem declarada; veredito do MACD segue INVESTIGAR. Variante
experimental continua não autorizada. Aguardar decisão do
Atlas.

**Decisão do Atlas sobre o diagnóstico de regime (06/12/2026):
próxima etapa autorizada é uma revisão crítica dos achados, NÃO
a criação de uma variante.** MACD permanece INVESTIGAR (o
regime na entrada não justificou um filtro ADX). TrendRSI:
resultado NÃO APOIADO (a relação com o regime durante o trade
é interessante, mas não pode ser transformada diretamente em
regra de entrada). MACD diário: suspender novas análises dessa
configuração por insuficiência de operações. Holdout continua
fechado. Revisão crítica pedida: como foi calculado o ADX médio
durante cada trade; vazamento de informação futura ou viés de
seleção; consistência das classificações de regime ao longo das
janelas; dependência de poucos trades ou períodos específicos.
Não alterar código, parâmetros ou estratégias. Não executar
novos backtests. Entregar somente um relatório de auditoria
metodológica; depois, aguardar a decisão sobre a hipótese
experimental.

### 9.12 Auditoria metodológica do diagnóstico de regime (06/12/2026)

**Relatório:** `docs/AUDITORIA_DIAGNOSTICO_REGIME.md`.
Script de auditoria fora do repositório (`/tmp/audit_regime.py`);
nenhuma alteração de código, parâmetro ou estratégia; nenhum
novo backtest (reprodução do diagnóstico autorizado, conferida
contra o JSON: MACD 72 trades, P&L +4.827,15; TrendRSI 379
trades, P&L −5.364,37; ADX médio do maior ganho conferido
manualmente: 28,0951 = 28,0951).

**Vereditos:** nenhum erro de cálculo. Três fraquezas: (1) a
mediana de volatilidade usa o futuro — com mediana expansiva,
o balde de baixa volatilidade troca de sinal (−1.865 → +1.263);
(2) o resultado do MACD por regime depende de poucos trades
(top 3 = 163% do P&L do balde de tendência, 417% do de
consolidação) e não é consistente por janela (inverte em 2 de
5); (3) o ADX médio durante o trade é endógeno ao resultado e
ex post. O achado mais sólido é o mais negativo: o TrendRSI
perde de forma difusa e sistemática em consolidações (252
trades, 15% de acerto, top 3 = 9% do P&L). O maior ganho do
MACD entrou com ADX 22,69 (consolidação) e teve ADX médio 28,10
(tendência) — as classificações discordam no trade mais
importante. Variante experimental continua não autorizada.
Aguardar decisão do Atlas sobre a hipótese experimental.

**Decisão do Atlas sobre a auditoria (06/12/2026): auditoria
aprovada.** Os achados mudam a direção: não construir um filtro
de ADX com base nesses resultados. **Autorizada a preparação de
UMA única hipótese experimental, ainda sem executar backtest.**
Direção escolhida: investigar uma variante do TrendRSI com foco
em evitar entradas durante consolidações — mas NÃO simplesmente
adicionar ADX > 25 (a auditoria mostrou que o limiar não tem
consistência). Próxima entrega: proposta com (1) hipótese
objetiva e justificativa nos dados, (2) regra exata, (3) ativo e
timeframe, (4) indicadores e parâmetros fixos sem otimização,
(5) critérios de aprovação e descarte, (6) família de testes e
correção, (7) custos, risco e métricas, (8) limitações e vieses.
Restrições mantidas: holdout fechado; v1 intactas; nenhum
backtest nesta etapa; nenhuma segunda variante; nenhuma
alteração sem aprovação. Quer uma hipótese que possa ser
comprovadamente errada, não uma configuração feita para
produzir lucro no histórico. Depois da proposta, aguardar
aprovação.

### 9.13 Proposta da hipótese experimental — TrendRSI-Breakout (06/12/2026)

**Proposta:** `docs/HIPOTESE_VARIANTE_TRENDRSI_BREAKOUT.md`
(escrita sem executar nenhum backtest). **Hipótese:** o
TrendRSI v1 com filtro de breakout (só entra quando o fechamento
rompe a máxima dos 20 períodos anteriores) evita as entradas
dentro de consolidações que causam a maior parte das perdas e
apresenta expectância líquida positiva e vantagem estatística
no BTC 1h. **Ativo/timeframe:** BTC 1h (único com amostra
suficiente). **Regra exata:** v1 + close > max(high dos 20
períodos anteriores); saída inalterada (EMA9 < EMA21); sem ADX
e sem volatilidade no filtro. **Critérios:** os do plano §3 +
superação do v1 + mínimo de 20 trades no teste; qualquer falha
→ DESCARTAR. **Família:** m = 1 (pré-registrada), com
sensibilidade m = 15 reportada. **Limitação central:** a
hipótese nasceu do diagnóstico (HARKing) — um positivo no
desenvolvimento só justificaria pedir o holdout, nunca aprovar
a variante. Aguardar aprovação do Atlas.

**Decisão do Atlas sobre a proposta (06/12/2026): proposta
aprovada. EXP-2 AUTORIZADA** — TrendRSI-Breakout V2,
exatamente como pré-registrada. Condições: módulo separado, sem
alterar v1; parâmetros fixos (Donchian 20); somente BTC 1h,
só desenvolvimento; custos e critérios registrados; holdout
fechado; sem outras variantes nem ajuste de parâmetros se o
resultado for negativo; preservar código, logs, snapshots e
resultados. Mesmo com todos os critérios atingidos, o resultado
seria apenas autorização para solicitar validação no holdout —
nunca aprovação automática. Ao terminar, entregar o relatório
completo, inclusive negativos, e aguardar decisão.

### 9.14 EXP-2 — TrendRSI-Breakout V2 (06/12/2026)

**Execução:** `scripts/run_exp2.py`, módulo novo
`strategies/trend_rsi_breakout.py` (v1 intactas), relatório
`docs/EXP2_RELATORIO.md`, JSON
`storage/reports/exp2_2026-12-06.json`. **293/293 testes,
legacy 14/14.** **Veredito: DESCARTADA — falhou nos 7
critérios.** V2 no desenvolvimento (224 trades): retorno líquido
−44,31% (v1 −53,64%), PF 0,73 (v1 0,79), expectância −0,23%
(v1 −0,17%), DD 48,26%, Calmar −0,53, tempo investido 0,37
(v1 0,51), R1 p = 0,7433, bootstrap IC 90% [−0,48%, +0,03%].
WF: 163 trades no teste, PF 0,82, média −4,50%, 2/6 janelas
lucrativas. **Leitura central:** o filtro cortou 155 trades e
a perda total diminuiu, mas a expectância por trade piorou e o
PF piorou — o breakout removeu mais lucro bruto (+44,57% →
+9,07%) do que perda; a melhora no líquido veio de menos taxas
e menos tempo exposto, não de trades melhores. A hipótese está
refutada no desenvolvimento. Sem segunda variante, sem ajuste
de parâmetros, holdout fechado e não solicitado para esta
variante. Aguardar decisão do Atlas.

**Decisão do Atlas sobre a EXP-2 (06/12/2026): resultado
recebido, EXP-2 oficialmente descartada. Decisão: aguardar a
ideia do Kaua.** Não criar outra variante, não modificar
parâmetros, não executar novos testes por enquanto. Preservar:
TrendRSI v1 e MACD v1; TrendRSI-Breakout V2 e seu relatório;
dados, logs e resultados da EXP-1 e EXP-2; holdout fechado.
**Ponto registrado a pedido do Atlas: a V2 perdeu menos
dinheiro no total, mas não melhorou a qualidade das operações.**
O Kaua terá a palavra sobre a próxima hipótese.

### 9.15 Fase 1 — desenho técnico APROVADO pelo Atlas (06/12/2026)

**Histórico das revisões:** desenho original 837 linhas (commit
bc8761f); 1ª revisão 1.250 linhas (commit 791d0c7, 6 correções do
Atlas aceitas); 2ª revisão 1.514 linhas (commit 1aeda24, 6 novas
pendências tratadas); 3ª revisão 1.737 linhas (commit 8195923,
4 novos pontos incorporados, 6 itens declarados resolvidos pelo
Atlas); 4ª revisão 1.844 linhas (commit 70a1138, 3 novos
problemas corrigidos). **293/293 testes, legacy 14/14** em todas
as revisões; só o documento foi alterado, nenhum `.py`, estratégia,
teste ou dado; holdout fechado em todo o processo.

**Decisões finais da 4ª revisão (aceitas pelo Atlas):** referência
circular do checkpoint Git eliminada (`git_commit` removido do
manifesto versionado; vínculo de publicação só no espelho externo
como `publication_commit`); família única de `2m` valores-p
(binomial + R1 por combinação), Bonferroni `p_adj = min(1, p·2m)`,
Holm sobre os `2m` brutos, bootstrap de aprovação com IC 90%
fixo; `seq` explícito em todas as tabelas append-only, `id`
AUTOINCREMENT só como identificador interno. Recálculo histórico
sem mudança de veredito (EXP-1: R1 ajustados todos 1,0000;
EXP-2: R1 ajustado 1,0000).

**Decisão do Atlas (06/12/2026): FASE 1 APROVADA.** Aprovação
limitada ao desenho técnico. **Fase 2 continua bloqueada até
autorização expressa do Kaua.** Nenhuma implementação,
experimento, abertura do holdout ou ativação de risco está
autorizada por esta decisão.

**Observação do Atlas para a implementação da Fase 2 (não
impede a aprovação):** `verify_integrity()` persiste um
`IntegrityReport` depois de verificar o banco — o registro desse
próprio relatório ainda não foi verificado naquela execução. A
implementação deve deixar explícito que ele será conferido na
verificação seguinte, sem afirmar que o relatório verificou a
própria linha.
