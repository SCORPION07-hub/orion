# EXP-0 — Relatório de validação do motor

Data: 06/12/2026. Status: **EXP-0 APROVADA pelo Atlas (06/12/2026)**.
Auditoria do Loide concluída (veredito em §11): 4 pontos aprovados
com ressalva, ponto 5 com 7 achados, nenhum bloqueante por si só.
Correções pós-auditoria autorizadas pelo Atlas e executadas (ver
§12): **245/245 testes, legacy 14/14**. EXP-1 ainda não autorizada.
Holdout fechado.

Autorização: Atlas, 06/12/2026 — executar somente EXP-0. Sem
estratégias novas, sem EXP-1, sem abrir o holdout. R1 e bootstrap de
estratégias não executados. Correções da EXP-0 autorizadas pelo Atlas
em 06/12/2026 (ver §10).

## 1. Resumo

- **245 testes no total, 245 aprovados** (228 antes + 17 novos das
  correções pós-auditoria, ver §12). A falha de warm-up foi
  corrigida (ver §10).
- Antes da EXP-0: 166 testes. Novos na EXP-0: 45. Novos nas
  correções: 17. Novos nas correções pós-auditoria: 17.
- **Legacy: 14/14 reproduções dentro da tolerância** (reexecutado
  após as correções — inalterado — e após as correções
  pós-auditoria, agora com capital final relativo a 1e-9).
- **Warm-up 200 comprovado < 1e-6 no histórico real de BTC 1h**
  (17.519 linhas) e na série sintética. Warm-up 35 não comprova.
- **Gap no stop corrigido:** execução no preço de abertura.
- **Equity:** marcação a mercado e liquidação apresentadas
  separadamente.
- R1 e bootstrap só especificados e testados com dados sintéticos,
  não executados.

## 2. Arquivos

Novos:
- `strategies/r1.py` — benchmark R1 (especificação + reprodutibilidade)
- `strategies/bootstrap.py` — bootstrap em blocos (especificação)
- `scripts/legacy_check.py` — reprodução do snapshot histórico
- `tests/test_exp0_g0.py`, `test_exp0_r1.py`, `test_exp0_bootstrap.py`,
  `test_exp0_calmar.py`, `test_exp0_legacy.py`
- `indicators/warmup.py` — comprovação da tolerância de warm-up
  (correção da EXP-0)
- `tests/test_exp0_warmup.py` — exclusão de warm-up e comprovação
  (correção da EXP-0)
- `tests/test_exp0_lab.py`, `test_exp0_signals.py`,
  `test_exp0_audit.py` — modo lab, prova de sinais e auditoria de
  ASSETS/evaluate_one (correções pós-auditoria, §12)

Alterados:
- `strategies/metrics.py` — adicionados `cagr`, `calmar_ratio` e a
  chave `calmar_ratio` em `compute_metrics` (adição, sem alterar
  métricas existentes); `compute_metrics` repassa
  `final_capital_mark_to_market`, `liquidation_cost` e `warm_up`;
  CAGR com N-1 intervalos e convenção de equity do Calmar
  documentada (§12.2)
- `strategies/__init__.py` — exporta os novos nomes
- `strategies/backtest.py` — parâmetro `warm_up` (exclusão de
  warm-up) e campos `final_capital_mark_to_market`,
  `liquidation_cost`, `warm_up` no resultado (correção da EXP-0);
  `min_warm_up` e `LAB_MIN_WARM_UP = 200` (§12.5)
- `strategies/walkforward.py` — parâmetro `warm_up`, janelas sobre
  as linhas avaliadas (correção da EXP-0); `min_warm_up` (§12.5)
- `strategies/bootstrap.py` — mínimo de 12 meses (`MIN_MONTHS`)
  (§12.7)
- `risk/guards.py` — `check_stop_take_ohlc` com `open_price`: gap
  além do limite executa na abertura (correção da EXP-0); NaN
  explícito (§12.8)
- `risk/manager.py` — `should_exit_ohlc` repassa `open_price`
- `scripts/risk_demo.py` — passa a abertura do candle ao stop/take;
  stops a mercado pagam slippage (§12.8)
- `scripts/reevaluate.py` — cripto diário com 365 períodos/ano;
  snapshot registra versões do pandas e do Python (§12.3, §12.4)
- `scripts/legacy_check.py` — capital final relativo a 1e-9 (§12.1)
- `indicators/__init__.py` — exporta `verify_warmup`, `warmup_error`

Não alterados: `strategies/trend_rsi.py`, `strategies/macd.py`,
`indicators/` (exceto a adição de `warmup.py`), `data/`. O
comportamento antigo é preservado com os padrões (`warm_up=0`,
sem `open_price`) — é o que garante o legacy 14/14.

## 3. G0 — Integridade (22 testes)

### 3.1 Aprovados

| Item | Evidência |
|---|---|
| Sem lookahead (truncamento) | Sinais idênticos ao truncar a série em 120/200 linhas |
| Sem lookahead (última linha) | Mudar o último close não altera sinais anteriores |
| Reprodutibilidade (backtest) | Duas execuções idênticas, bit a bit |
| Reprodutibilidade (walk-forward) | Duas execuções idênticas |
| Reconciliação | Livro de operações recomposto = capital final (tolerância 0,01%); equity[0] = capital inicial; equity nunca negativa |
| Custos (round trip) | Conferência manual: entrada 110,055 / taxa 10 / saída 119,94 — valores exatos |
| Custos (liquidação final) | Conferência manual: saída 129,935, com taxa e slippage |
| Custos zero | Líquido = bruto, taxas zero |
| Stop intradiário | Mínima 97 com stop 98 → STOP a 98 |
| Gap abaixo do stop | Abertura 95 abaixo do stop 98 → STOP a 95 (abertura, correção da EXP-0) |
| Stop no 1º candle após a entrada | Checagem vale desde o candle seguinte |
| Conflito no mesmo candle | Stop prevalece (98, não 104) |
| Sem sobreposição | BUY, BUY, SELL → 1 trade |
| Sem entrada no candle do sinal | Sinal só na última linha → 0 trades |
| Marcação a mercado | equity[-1] = ações × último close (ver §3.3) |
| Warm-up (indicadores definidos) | Com 35 linhas, EMA/RSI/MACD definidos nas avaliadas |
| Warm-up (convergência) | Medida — ver §3.2 |
| Duplicatas | Rejeitadas pela validação |
| Gaps | Série com falha → n_gaps ≥ 1 |
| Candle incompleto | Descartado (1 de 100) |
| Volume zero | Sinalizado como aviso, coluna `volume_zero` |

### 3.2 Falha — warm-up não pontuado (CORRIGIDA, ver §10)

**Teste:** `test_warmup_not_scored_known_gap` — **reprovado na
primeira versão da EXP-0; corrigido e substituído por
`test_warmup_excluded_from_evaluation`, agora aprovado.**

O motor (`run_backtest`, `evaluate_strategy`, `walk_forward`) agora
tem parâmetro `warm_up`: as linhas de aquecimento não são pontuadas
(nenhum trade, nenhuma métrica, B&H a partir do close de `warm_up`).
O 70/30 e as janelas de walk-forward são calculados sobre as linhas
avaliadas. Padrão `warm_up=0` preserva o comportamento antigo e o
legacy 14/14.

**Medição de convergência (teste aprovado, com números reais):**

Erro dos indicadores nas linhas avaliadas. Procedimento exato
(registrado após a auditoria do Loide, que apontou a ambiguidade):
série sintética de 600 linhas — 400 de histórico + 200 avaliadas
— com `warmup_error(warm_up, evaluated_rows=200)`; os números
foram reproduzidos exatamente por esse procedimento em 06/12/2026.
No BTC 1h real (17.519 linhas) os erros são ainda menores.

**Correção de normalização (auditoria do Loide):** o texto original
dizia "fração da amplitude do indicador", mas o código
(`indicators/warmup.py`) normaliza pela **maior magnitude**
`max(1,0, max|ref|)`, não pela amplitude (máx − mín). Remedido
com a amplitude verdadeira, warm-up 200 continua abaixo de 1e-6
(máx 4,6e-07 no sintético e 2,5e-07 no BTC 1h real) — a conclusão
se mantém com a normalização mais estrita. A correção da
normalização no código (usar amplitude) aguarda decisão do Atlas.

| Indicador | Sem warm-up | Warm-up 35 | Warm-up 200 |
|---|---|---|---|
| EMA9 | 3,1% | 0,002% | 0 |
| EMA21 | 5,8% | 0,20% | 1,5e-10 |
| RSI14 | 30,6% | 3,0% | 3,1e-07 |
| MACD | 85,3% | 13,5% | 2,7e-07 |

Conclusão: warm-up = maior período (35) garante indicadores
definidos, **não idênticos**. Para erro < 1e-6 em todos os
indicadores, são necessárias ~200 linhas. A verificação escrita no
plano ("idênticos, tolerância de ponto flutuante") foi corrigida
para a tolerância explícita de 1e-6, aprovada pelo Atlas — com a
exigência de comprovação com histórico suficiente (ver §10.2).

### 3.3 Divergências documentadas (não são falhas de teste)

1. **Marcação a mercado vs liquidação (CORRIGIDA, ver §10.4).**
   O resultado agora apresenta os dois valores separadamente:
   `final_capital_mark_to_market` e `final_capital`, com o custo de
   saída em `liquidation_cost`. No cenário de teste (capital 10.000,
   entrada 110, saída 130): MTM 11.800,46 vs liquidação 11.782,77 —
   diferença 17,69 (0,15% do MTM), exatamente o custo de saída.
2. **Gap abaixo do stop (CORRIGIDO, ver §10.3).** O motor agora
   executa o stop no preço de abertura quando o candle abre além do
   limite. A mesma regra vale para o take, por simetria.
3. **Mínima do candle de entrada.** A posição só existe a partir do
   close de entrada; a mínima daquele candle ocorreu antes da
   entrada e não é checada. A checagem de stop vale a partir do
   primeiro candle após a entrada.

## 4. R1 — Entrada aleatória (especificação, não executado)

- Módulo `strategies/r1.py`: sorteio de entradas sem sobreposição,
  com as mesmas durações da estratégia observada, sementes fixas;
  valor-p `p = (1 + simulações ≥ observado) / (1 + total)`.
- 9 testes de reprodutibilidade com dados sintéticos, todos
  aprovados (mesma semente → mesmas entradas; durações preservadas;
  sem sobreposição; valor-p nunca zero).
- **R1 não foi executado contra nenhuma estratégia real**, conforme
  a autorização.

## 5. Bootstrap em blocos (especificação, não executado)

- Módulo `strategies/bootstrap.py`: unidade = mês de entrada,
  reamostragem de meses completos com reposição, 10.000
  reamostragens, IC de 90%, semente e nº de meses registrados.
- 5 testes técnicos com dados sintéticos, todos aprovados
  (reprodutibilidade, IC ordenado, expectância = média, IC acima
  de zero com retornos positivos).
- **Bootstrap de estratégias não foi executado**, conforme a
  autorização.

## 6. Calmar (implementado e testado)

- `cagr(total_return, n_periods, periods_per_year)` e
  `calmar_ratio(result, periods_per_year)` em `strategies/metrics.py`.
- Convenção: cada ponto da equity é um período; anos =
  nº de pontos / períodos por ano. Capital zerado não tem CAGR.
- Drawdown zero → Calmar indefinido (None), nunca infinito.
- 8 testes com dados sintéticos, todos aprovados.

## 7. Modo legacy (14/14)

- Script `scripts/legacy_check.py` re-executa a reavaliação no
  histórico de 2 anos (TrendRSI v1 e MACD v1, 7 séries) e compara
  com o snapshot `storage/reports/reevaluation_2026-12-06.json`.
- Tolerâncias definidas antes da execução: trades exatos; retornos,
  taxas, drawdown, PF, acerto e expectância com |dif| ≤ 1e-9;
  capital final com diferença relativa ≤ 0,01%.
- **Resultado: 14/14 reproduções dentro da tolerância** (15
  checagens por reprodução, 210 no total).
- Nenhum arquivo original foi alterado; resultados legacy não se
  misturam com o modo lab.

## 8. O que bloqueava a EXP-1 (resolvido, ver §10)

1. A falha de warm-up (§3.2): **corrigida** — exclusão de warm-up
   implementada e teste reexecutado com aprovação.
2. A correção do plano sobre a tolerância de warm-up (§3.2):
   **tolerância de 1e-6 aprovada pelo Atlas e comprovada** com
   histórico real (§10.2).

A EXP-1 continua bloqueada até a **reaprovação do Atlas** deste
relatório atualizado.

## 9. Próximo passo (aguardando autorização)

- Reaprovação da EXP-0 pelo Atlas.
- Depois dela: identificar o experimento de 90% e implementar as
  correções do plano §7 (holdout limpo, B&H diluído, valores-p).
  **Veredito (Wave 2c, 11/12/2026 — decisão do coordenador):
  ENCERRADO — o experimento não existe: busca exaustiva Wave 2b,
  10/12/2026 (docs/FASE3_EXPERIMENTO_90_PROVA.md).**
- **Não executar EXP-1, R1, bootstrap de estratégias ou novas
  estratégias sem autorização. Não abrir o holdout.**

## 10. Correções da EXP-0 (decisões do Atlas, 06/12/2026)

### 10.1 Exclusão de warm-up — implementada

- `run_backtest`, `evaluate_strategy` e `walk_forward` aceitam
  `warm_up` (padrão 0 = comportamento antigo, preservado para o
  legacy). Sinais do warm-up não executam; equity e métricas
  começam na primeira linha avaliada; B&H vai do close de `warm_up`
  ao último; o 70/30 e as janelas de walk-forward são calculados
  sobre as linhas avaliadas.
- O teste que reprovava (`test_warmup_not_scored_known_gap`) foi
  substituído por `test_warmup_excluded_from_evaluation` (aprovado)
  e `test_warmup_invalid_raises`, mais 3 testes de exclusão em
  `tests/test_exp0_warmup.py` (70/30, walk-forward, `warm_up=0`
  idêntico ao comportamento antigo).

### 10.2 Comprovação da tolerância de 1e-6 — com histórico real

- Novo módulo `indicators/warmup.py`: `verify_warmup` recalcula os
  indicadores com só `warm_up` linhas de aquecimento e compara com
  o histórico completo disponível. A comprovação é recusada
  (`ValueError`) sem histórico suficiente — a referência precisa ter
  ao menos o dobro de histórico que o warm-up testado.
- **Prova no histórico real de BTC 1h (17.519 linhas):** warm-up
  200 → erro máximo < 1e-6 (aprovado); warm-up 35 → erro acima de
  1e-6 (não aprovado). Mesma conclusão na série sintética de 600
  linhas. A tolerância é agora uma propriedade medida, não uma
  suposição.

### 10.3 Gap no stop — execução na abertura

- `check_stop_take_ohlc` aceita `open_price`: abertura além do
  limite executa na abertura (primeiro preço disponível no candle).
  `RiskManager.should_exit_ohlc` repassa a abertura; o
  `risk_demo.py` passa a abertura de cada candle.
- A mesma regra foi aplicada ao take, por simetria (abertura acima
  do take → saída na abertura). Se o Atlas preferir só o stop, é
  uma reversão de uma linha — está registrado aqui.
- **Demonstração reexecutada após a correção do gap: números
  idênticos** (-54,59%, 461 trades, 88 stops, 54 takes, 319 saídas
  por sinal). Medição correta (corrigida após a auditoria do Loide
  — o argumento anterior, "não há gaps acima de 2% ou 4% vs
  fechamento anterior", estava mal formulado, pois stop/take se
  medem contra o nível da ordem): em 17.519 candles de BTC 1h,
  **0 candles** com o open além do stop ou do take com posição
  aberta e **0 saídas por gap** (88 stops pela mínima intradiária,
  54 takes pela máxima). A correção está coberta por testes
  unitários com gaps sintéticos. **Atenção:** após a correção do
  slippage em stops a mercado (§12.8), a demonstração passou a
  -55,57% (final 4.443,39, DD 58,43%, mesmos 461 trades) — a
  diferença de 97,74 é o slippage dos 88 stops, que antes não era
  cobrado.

### 10.4 Equity — MTM e liquidação separados

- O resultado do backtest traz `final_capital_mark_to_market`
  (último ponto da equity), `final_capital` (após liquidação) e
  `liquidation_cost` (diferença). `compute_metrics` repassa os três.
- Testes G0 atualizados: posição aberta no fim (MTM 11.800,46,
  liquidação 11.782,77, custo 17,69) e sem posição aberta (MTM =
  capital final, custo zero).

### 10.5 Reexecução após as correções

- **228/228 testes aprovados** (211 antes + 17 novos).
- **Legacy reexecutado: 14/14 dentro da tolerância** — as correções
  não alteraram nenhum resultado antigo (padrões preservados).
- Demonstração de risco reexecutada: números idênticos (§10.3).
  (Após §12.8, os números da demonstração mudaram para -55,57% —
  ver §10.3.)

## 11. Aprovação da EXP-0 e auditoria do Loide (Atlas, 06/12/2026)

**EXP-0 APROVADA.** As correções atendem às exigências: 228/228
testes, legacy 14/14, warm-up com tolerância de 1e-6 validado,
candles de aquecimento excluídos, stops e takes com execução na
abertura em caso de gap, patrimônio marcado a mercado separado da
liquidação.

**Regra de gap no take: manter.** A simetria é correta e está
documentada (Atlas).

**EXP-1 ainda não autorizada.** Antes dela, auditoria independente
do Loide sobre este relatório atualizado, principalmente:

1. Integridade do cálculo de equity e liquidação.
2. Tratamento de gaps em stops e takes.
3. Validação do warm-up.
4. Reprodução do legacy.
5. Possíveis falhas que os 228 testes não detectaram.

Depois da auditoria, Atlas decide sobre a EXP-1. Holdout continua
fechado.

## 12. Correções pós-auditoria do Loide (decisões do Atlas, 06/12/2026)

Veredito do Loide (após receber o PDF de evidências com os 10
arquivos-fonte): 1. Equity e liquidação — Aprovado com ressalva;
2. Gaps — Aprovado com ressalva; 3. Warm-up — Aprovado com
ressalva; 4. Legacy — Aprovado com ressalva; 5. Falhas não
detectadas — 7 achados, nenhum bloqueante por si só. Nenhuma
divergência bloqueia a EXP-1 por si só; a decisão é do Atlas.
Lacunas declaradas: não executou a suíte nem o legacy (228/228 e
14/14 são saídas reportadas) e as linhas citadas estavam ~8 linhas
deslocadas do anexo.

Decisão do Atlas: **EXP-1 NÃO liberada ainda** (veredito favorável,
mas pendências podem distorcer os experimentos). **Quatro correções
autorizadas** e **condições do Loide autorizadas**, executadas
abaixo. EXP-0 segue aprovada. Etapa 5 segue não aprovada. Holdout
fechado.

### 12.1 Reconciliação a 1e-9

- Teste G0 `test_trade_book_matches_equity`: tolerância 0,01%
  → 1e-9 relativa. Medição real: pior caso 3,458e-15 (BTC 1h
  TrendRSI) em todas as 14 combinações (7 ativos × 2 estratégias).
- Sensibilidade: erro de 1 bp num trade dá diferença relativa de
  1,0e-04 — falha em 1e-9 com 5 ordens de margem e fica exatamente
  no limite da tolerância antiga (0,01%).
- Legacy: tolerância do capital final também apertada para relativa
  1e-9 (era 0,01%); reexecutado 14/14.

### 12.2 CAGR/Calmar com N-1 intervalos

- `strategies/metrics.py` `cagr()`: anos = (N-1) / períodos_por_ano
  (N pontos = N-1 intervalos). `calmar_ratio` herda a correção.
- Testes `test_exp0_calmar.py` atualizados para a nova convenção
  (253 pontos = 1 ano, 505 pontos = 2 anos; N=1 → None).
- Impacto medido (antes da correção): BTC 1h 3,9e-05; PETR4 2,1e-03.

### 12.3 Cripto diário com 365 períodos/ano

- `scripts/reevaluate.py` ASSETS: BTC 1d e ETH 1d 252 → 365
  (calendário contínuo; 729 linhas = 2,00 anos, não 2,89). B3/FIIs
  seguem 252 (pregões); BTC 1h segue 8760.
- ETH: CAGR 24,1% (252) → 36,8% (365); Sharpe/Sortino subestimados
  ~20% com 252. Retorno, PF, win rate e drawdown não mudam.
- O legacy não compara Sharpe/Sortino/Calmar (só os 15 itens do
  §7): a mudança não quebra a reprodução — reexecutado 14/14.

### 12.4 Versão do pandas/Python nos snapshots

- `evaluate_one` registra `pandas_version` e `python_version` em
  cada resultado do snapshot (estrutura de lista preservada; o
  legacy ignora as chaves novas). Ambiente atual: pandas 3.1.2,
  Python 3.12.3 (venv).

### 12.5 warm_up mínimo 200 no modo lab

- `run_backtest`, `evaluate_strategy` e `walk_forward` aceitam
  `min_warm_up` (constante `LAB_MIN_WARM_UP = 200`); abaixo do
  mínimo, erro explícito. Padrão None: sem exigência (modo legacy,
  warm_up=0 preservado — legacy 14/14 inalterado).
- Testes: abaixo do mínimo falha nos três; no mínimo (200) roda;
  sem mínimo, warm_up=0 roda.

### 12.6 Prova de igualdade de sinais

- Novo `tests/test_exp0_signals.py`: para cada ativo (7) e
  estratégia (2), em várias posições (frações 0,5 / 0,75 / 1,0 da
  série), os sinais de uma janela (200 de aquecimento + 100
  avaliadas, indicadores recalculados só na janela) são comparados
  com os sinais do histórico completo nas mesmas linhas.
- Resultado: **0 divergências** em todas as posições e ativos
  (28+ comparações). Os indicadores são calculados no histórico
  completo antes do fatiamento — sem partida a frio.

### 12.7 Bootstrap com mínimo de 12 meses

- `strategies/bootstrap.py`: `MIN_MONTHS = 12`; abaixo disso, erro
  explícito. Com 1 mês o IC colapsa no valor observado e o
  critério "limite inferior > 0" passaria trivialmente.
- Testes atualizados para 12 meses sintéticos; novos testes: 1 e 11
  meses falham; 12 meses roda.

### 12.8 NaN em OHLC e slippage em stops a mercado

- `risk/guards.py`: NaN em entrada, abertura, mínima, máxima ou
  preço atual é erro explícito (ValueError) — nunca "sem saída"
  silencioso. Testes em `test_risk_guards.py` (NaN em cada preço;
  None continua sendo "sem preço").
- `scripts/risk_demo.py`: saídas por STOP (ordem a mercado) passam
  a pagar slippage de 5 bps, como as saídas por sinal. Take (ordem
  limite) continua sem slippage — executa no limite ou melhor.
- Demonstração reexecutada: -54,59% → **-55,57%** (final 4.443,39,
  DD 58,43%, mesmos 461 trades: 88 stops, 54 takes, 319 sinais).
  A diferença de 97,74 é o slippage dos 88 stops. O backtest sem
  risk não mudou (-76,33%, 377 trades).

### 12.9 Auditoria de evaluate_one e ASSETS

- Novo `tests/test_exp0_audit.py`: a tabela ASSETS confere com os
  valores esperados (fontes, treino/teste, ppy, proventos) e as
  linhas do histórico por ativo (BTC 1h 17.519; BTC 1d 729; ETH 1d
  729; PETR4/VALE3 496; HGLG11/MXRF11 498).
- `evaluate_one` calcula os indicadores no histórico completo
  antes de qualquer fatiamento: o resultado é idêntico ao pipeline
  manual (compute_all → sinais → 70/30 e walk-forward na série já
  com sinais). O snapshot registra as versões (12.4).

### 12.10 Reexecução após as correções pós-auditoria

- **245/245 testes aprovados** (228 antes + 17 novos: 8 de modo lab,
  1 de prova de sinais, 4 de auditoria de ASSETS/evaluate_one, 2 de
  bootstrap, 2 de NaN).
- **Legacy reexecutado: 14/14 dentro da tolerância** (capital final
  agora relativo a 1e-9).
- Demonstração de risco reexecutada: -55,57% (§12.8).
- Não executado (proibido): EXP-1, R1 real, bootstrap de
  estratégias. Aguardando nova aprovação do Atlas.
