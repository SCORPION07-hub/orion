# ORION — Resumo Técnico (para integração do Loide)

Data: 06/12/2026, atualizado em 07/12/2026. Status: **Fase 1 APROVADA
pelo Atlas em 06/12/2026** (desenho técnico, 1.844 linhas, commit
70a1138) e **Fase 2 (memória central) implementada em 06/12/2026**
(commit 37afc6c). **Testes: 377/377. Legacy: 14/14.** ORION ainda
não tem uma estratégia aprovada para gerar sinais de operação.
**Holdout fechado. Etapa 5 (`risk`) implementada — NÃO aprovada.**
**Nenhuma operação real é executada pelo ORION.**

Histórico resumido: Etapas 1–5 concluídas; backtest revisado, custos,
walk-forward, histórico ampliado, reavaliação em 2 anos concluída
(BTC 1h TrendRSI e MACD descartados; PETR4/ETH/MXRF11 TrendRSI em
investigação; resto sem evidência). **EXP-0 executada, correções
aplicadas e APROVADA pelo Atlas — auditoria do Loide concluída
(4 pontos aprovados com ressalva, ponto 5 com 7 achados, nenhum
bloqueante por si só); correções pós-auditoria executadas (245/245
testes). EXP-1 autorizada com escopo controlado e ENCERRADA pelo
Atlas em 06/12/2026, sem abrir o holdout e sem estratégia aprovada:**
passo 5 (só desenvolvimento, holdout fechado): DESCARTAR BTC 1h
TrendRSI; INVESTIGAR BTC 1h MACD; SEM EVIDÊNCIA nas outras 12
combinações; nenhuma EVIDÊNCIA DE VANTAGEM (ver
docs/REAVALIACAO_LAB_4Y.md). Investigação diagnóstica do BTC 1h
MACD **concluída em 06/12/2026** (ver docs/DIAGNOSTICO_MACD_BTC1H.md):
o MACD perdeu menos que o TrendRSI (lucro bruto quase igual; perda
bruta 15.619 vs 25.342), por operar 5x menos e segurar 5x mais; o
positivo depende dos 3 maiores ganhos (sem eles, P&L −2.913); as 2
janelas positivas do WF são, cada uma, um trade só; R1 p = 0,2517 e
bootstrap incluem zero — nenhuma vantagem. Veredito segue
INVESTIGAR. **Atlas decidiu em 06/12/2026 pausar o desenvolvimento
experimental e revisar o plano** (docs/PROPOSTA_PROXIMA_FASE.md).
**Caminho alternativo aprovado por etapas (Atlas, 06/12/2026):**
diagnóstico pré-registrado sobre frequência de sinais e regime
concluído em 06/12/2026 (docs/DIAGNOSTICO_REGIME.md) — MACD diário
praticamente sem sinal; TrendRSI diário dispara mas não opera;
regime na entrada não prevê o resultado (MACD inconclusivo,
TrendRSI não apoiado); filtro ADX na entrada não é apoiado.
**Auditoria metodológica concluída em 06/12/2026
(docs/AUDITORIA_DIAGNOSTICO_REGIME.md):** nenhum erro de cálculo;
três fraquezas — mediana de volatilidade usa o futuro (com mediana
expansiva o balde de baixa troca de sinal), resultado do MACD por
regime depende de poucos trades e não é consistente por janela, ADX
médio durante o trade é endógeno e ex post; achado mais sólido é a
perda difusa e sistemática do TrendRSI em consolidações. **Atlas
aprovou a auditoria e autorizou preparar UMA hipótese experimental,
sem backtest.** Proposta entregue em 06/12/2026
(docs/HIPOTESE_VARIANTE_TRENDRSI_BREAKOUT.md): TrendRSI-Breakout
(v1 + close rompe a máxima dos 20 períodos anteriores), BTC 1h,
critérios pré-definidos; positivo no desenvolvimento só
justificaria pedir o holdout. **Atlas aprovou e a EXP-2 foi
executada em 06/12/2026 (docs/EXP2_RELATORIO.md): variante
DESCARTADA — falhou nos 7 critérios.** V2 (224 trades): retorno
−44,31% (v1 −53,64%), PF 0,73 (v1 0,79), expectância −0,23%, R1
p = 0,7433, bootstrap IC 90% [−0,48%, +0,03%]; WF 163 trades,
PF 0,82, média −4,50%, 2/6 janelas. O filtro cortou 155 trades e
a perda diminuiu, mas a expectância e o PF pioraram — o breakout
removeu mais lucro bruto do que perda. Hipótese refutada no
desenvolvimento. Sem segunda variante, sem ajuste de parâmetros,
holdout fechado. **Ideia do Kaua (06/12/2026): ORION com
aprendizado contínuo** — aprender com a própria experiência,
guardar erros, acertos, estratégias e versões na memória e evoluir.
Arquitetura do Núcleo de Inteligência proposta pelo Atlas e
aprovada pelo Kaua em 06/12/2026 (docs/ARQUITETURA_NUCLEO_INTELIGENCIA.md):
núcleo central que aprende sem modificar livremente as estratégias;
10 módulos; memória estruturada e auditável com histórico imutável;
8 fases. **Fase 0 auditada e APROVADA pelo Atlas em 06/12/2026**
(docs/AUDITORIA_FASE0.md): 4.878 linhas de código, 293/293 testes,
2 anos de dados verificados. **Fase 1 desenhada e APROVADA em
06/12/2026 após 4 revisões** (docs/FASE1_DESENHO_TECNICO.md,
1.844 linhas, commit 70a1138). **Fase 2 implementada em 06/12/2026**
(commit 37afc6c): memória central (`core/`), 377/377 testes, banco
real com as 3 estratégias registradas. O Kaua autorizou a Debi em
06/12/2026 a alterar códigos que julgar necessários, avisando
sempre o Atlas; no mesmo dia tirou todas as restrições do Atlas
sobre a Debi — ela pode fazer o que quiser no projeto, contanto
que seja algo certeiro e que beneficie o projeto. A Debi mantém,
por julgamento próprio, as salvaguardas metodológicas
(pré-registro antes de testar; holdout fechado até existir
candidato que cumpra os critérios).

## Equipe

- **Atlas** — arquitetura, planejamento e coordenação.
- **Debi (Muse)** — desenvolvimento e implementação.
- **Loide (Claude)** — auditor técnico independente: revisa arquitetura,
  código, estratégias, testes e resultados dos backtests.

## Objetivo e regras

ORION é um analista financeiro em Python. **Só analisa — não executa
operações financeiras nem movimenta dinheiro.** Apresenta sinais
fundamentados para o usuário decidir.

Mercados: criptomoedas, ações da B3 e FIIs.
Meta (revisada pelo Atlas em 06/12/2026): **não é mais 80% de
acerto** — é construir uma estratégia consistentemente lucrativa,
com risco controlado e resultados verificáveis. **Nenhuma
porcentagem é garantida.** O objetivo de chegar perto de 100% de
acertos (ideia do Kaua) orienta a ambição; o critério de sucesso é
vantagem estatística sustentável com risco controlado.

Regras: Python, VS Code, ferramentas gratuitas e open source.
Sem Binance API e sem CCXT. Sem serviços pagos sem autorização.
Segredos só em `.env` (nunca commitado) e no cofre seguro
(token Brapi no conector `custom.brapi`). Projeto em
`~/workspace/orion`, com Git desde a Fase 1 (commits 12d78c6 →
bc8761f → 791d0c7 → 1aeda24 → 8195923 → 70a1138 → aa31d5c →
37afc6c; `storage/` e `.venv/` ignorados pelo Git).

O Analisador BTC v1 é um artefato separado (web) e **não deve ser alterado**
pelo ORION.

## 1. Arquitetura atual

Fluxo: coleta → padronização → indicadores → estratégias → backtest
→ (Fase 2) memória central.

- `config`: settings (fuso Acre `America/Rio_Branco`, fuso B3
  `America/Sao_Paulo`, janela 11h–17h, TTL de cache 900s) e lista de ativos.
- `data`: coleta e armazenamento. Fonte-agnóstica: toda fonte devolve o
  mesmo formato padronizado (`timestamp UTC, symbol, open, high, low,
  close, volume, source`).
- `indicators`: EMA 9/21, RSI 14, MACD, ADX (só no diagnóstico de
  regime, fora de `compute_all`), indicadores de volume + validação.
- `strategies`: 3 estratégias (TrendRSI v1, MACD v1, TrendRSI-Breakout
  V2 — esta última descartada e preservada para aprendizado) + backtest
  long-only, sem lookahead, com warm-up e custos. Métricas: Sharpe,
  Sortino, PF, expectância, Calmar, IC de Wilson. R1 (benchmark de
  entradas aleatórias) e bootstrap em blocos executados no laboratório
  da EXP-1/EXP-2 (regras corrigidas e documentadas).
- `risk`: limites, dimensionamento de posição, proteções e
  gerenciador de risco (Etapa 5) — só análise, sem execução real.
  Stop/take com execução na abertura em caso de gap (correção da
  EXP-0). **Implementado, NÃO aprovado; não integrado ao núcleo.**
- `core`: **implementado na Fase 2** — contratos C1–C15, memória
  SQLite append-only com encadeamento de hashes, checkpoint, backup
  e governança por escopo (ver §3, Fase 2).
- `dashboard`, `reports`: só `__init__.py` por enquanto
  (futuro: Streamlit, relatórios).

Decisões: cache de 15 min em arquivo; retry com backoff; erro explícito
(`RateLimited`, `SourceUnavailable`, `InvalidSymbol`); validação rejeita
dados insuficientes, fontes/símbolos misturados e timestamps duplicados;
volume zero é aviso, nunca dado válido silencioso; backtest executa o
sinal da linha i no close da linha i+1; warm-up mínimo de 200 no modo
lab; custos estimados (taxa 0,1% por lado + slippage 5 bps) sempre
explícitos.

## 2. Estrutura de arquivos

```
orion/
  README.md  requirements.txt  .env.example  .gitignore
  config/__init__.py  config/settings.py  config/assets.py
  core/__init__.py  core/contracts.py  core/memory.py
    core/governance.py  core/library.py
  data/__init__.py  data/http.py  data/errors.py  data/schemas.py
    data/cache.py  data/storage.py  data/collector.py
    data/coinbase.py  data/yahoo.py  data/brapi.py  data/stooq.py
    data/history.py
  indicators/__init__.py  indicators/validation.py  indicators/trend.py
    indicators/momentum.py  indicators/volume.py  indicators/compute.py
    indicators/warmup.py
  strategies/__init__.py  strategies/base.py  strategies/trend_rsi.py
    strategies/macd.py  strategies/trend_rsi_breakout.py
    strategies/backtest.py  strategies/metrics.py
    strategies/walkforward.py  strategies/r1.py  strategies/bootstrap.py
    strategies/holdout.py
  risk/__init__.py  risk/limits.py  risk/sizing.py  risk/guards.py
    risk/manager.py
  dashboard/__init__.py  reports/__init__.py
  scripts/walkforward_report.py  scripts/collect_history.py
    scripts/arquivo/collect_history_4y.py  scripts/reevaluate.py
    scripts/reevaluate_lab.py  scripts/arquivo/diagnose_macd_1h.py
    scripts/arquivo/diagnose_regime.py  scripts/run_exp2.py
    scripts/risk_demo.py  scripts/legacy_check.py
    scripts/seed_library.py
  tests/test_structure.py  tests/test_data_*.py (8)
    tests/test_indicators_*.py (5)  tests/test_strategies_*.py (3)
    tests/test_risk_*.py (3)  tests/test_exp0_*.py (5)
    tests/test_exp1_*.py  tests/test_exp2_breakout.py
    tests/test_core_*.py (6)
  storage/raw/<fonte>/<SIMBOLO>_latest.csv
  storage/cache/<hash>.csv + <hash>.meta.json
  storage/history/<fonte>/<SIMBOLO>_<timeframe>.csv + .json
  storage/history_4y/<fonte>/<SIMBOLO>_<timeframe>.csv + .json
  storage/memory/orion_memory.sqlite
  storage/reports/reevaluation_2026-12-06.json
  storage/reports/reevaluation_lab_4y_2026-12-06.json
  storage/reports/exp2_2026-12-06.json
  docs/RESUMO_TECNICO.md (este arquivo)
  docs/REAVALIACAO_ESTRATEGIAS.md  docs/REAVALIACAO_LAB_4Y.md
  docs/PLANO_EXPERIMENTOS.md  docs/EXP0_RELATORIO.md
  docs/PACOTE_AUDITORIA_LOIDE_EXP0.md
  docs/DIAGNOSTICO_MACD_BTC1H.md  docs/DIAGNOSTICO_REGIME.md
  docs/DIAGNOSTICO_REGIME_PRE_REGISTRO.md
  docs/AUDITORIA_DIAGNOSTICO_REGIME.md
  docs/PROPOSTA_PROXIMA_FASE.md
  docs/HIPOTESE_VARIANTE_TRENDRSI_BREAKOUT.md
  docs/EXP2_RELATORIO.md
  docs/ARQUITETURA_NUCLEO_INTELIGENCIA.md
  docs/AUDITORIA_FASE0.md  docs/FASE1_DESENHO_TECNICO.md
```

Ativos iniciais: BTC, ETH, PETR4.SA, VALE3.SA, HGLG11.SA, MXRF11.SA.
Ambiente: Python 3.12.3, venv em `orion/.venv` (pandas 3.1.2 no venv;
2.1.4 no Python do sistema), numpy, requests. Sem dependências novas
na Etapa 4.

## 3. Funcionalidades implementadas

**Fase 1 — Estrutura:** venv, README, requirements mínimo, config,
pastas modulares, 7 testes de estrutura.

**Etapa 2 — Coleta de dados:**
- Cripto: Coinbase Exchange API pública (`BTC-USD`, `ETH-USD`, candles 1h).
- B3/FIIs: Yahoo Finance (primária, 1h) → Brapi (fallback, diário).
- Cache 15 min, padronização, retry, armazenamento local em
  `storage/raw/` e `storage/cache/`.
- Brapi com token: conectado em 06/12/2026 via cofre seguro
  (conector `custom.brapi`, token nunca pelo chat); HGLG11 verificado
  com dados. Sem token, a Brapi só libera PETR4, MGLU3, VALE3 e ITUB4.

**Etapa 3 — Indicadores:**
- EMA 9/21, RSI 14 (Wilder), MACD 12/26/9, volume SMA 20,
  volume_ratio, OBV, VWAP.
- Validação com mínimo de 35 linhas; `compute_all(df)` preserva
  `timestamp`, `symbol` e `source`, adiciona 11 colunas, sem sinal.
- ADX(14) implementado em `indicators/trend.py` (só usado no
  diagnóstico de regime, fora de `compute_all`).

**Etapa 4 — Estratégias:**
- TrendRSI: BUY se EMA9 > EMA21 e 30 < RSI14 < 70 e volume_ratio >= 0,5;
  SELL se EMA9 < EMA21.
- MACD: BUY no cruzamento para cima com MACD > 0; SELL no cruzamento
  para baixo com MACD < 0.
- Backtest long-only, sem alavancagem e sem short; métricas: retorno,
  trades, acerto, drawdown máximo, capital final, buy-and-hold;
  validação 70/30 cronológica.
- Custos no backtest: `fee_pct` por lado e `slippage_bps` por execução,
  parametrizáveis, padrão zero. Resultado com retorno líquido e bruto.
- Métricas estatísticas: Sharpe, Sortino, Profit Factor, expectância,
  drawdown máximo, IC de Wilson da taxa de acerto, comparação com B&H
  (incluindo B&H diluído e tempo investido), Calmar, CAGR com N−1.
- Walk-forward: janelas cronológicas sem vazamento, estratégia fixa
  (avaliação, sem reotimização), reproduzível. Script em
  `scripts/walkforward_report.py`. `walk_forward_lab` recalcula
  indicadores por janela e avalia só o teste.
- Histórico ampliado (2 anos): BTC 1h 17.519 linhas e 1d 729 (Coinbase),
  ETH 1d 729, PETR4/VALE3 1d 496 (Brapi, preço bruto), HGLG11/MXRF11
  1d 498 (Yahoo ajustado, retorno total). Manifesto por ativo em
  `storage/history/` com fonte, timeframe, período e qualidade.

**Reavaliação das estratégias (2 anos, `scripts/reevaluate.py`):**
- **Descartar:** BTC 1h TrendRSI (full: -76,33% líquido, 377 trades,
  DD 79,04%; walk-forward: 283 trades no teste, PF 0,56, 1/6 janelas
  lucrativas) e BTC 1h MACD (full: -12,70%, 74 trades; walk-forward:
  59 trades no teste, PF 0,72).
- **Nenhuma evidência de vantagem** em nenhuma estratégia.
- **Investigar:** PETR4 TrendRSI, ETH TrendRSI (full +86,92% mas
  walk-forward -4,45%) e MXRF11 TrendRSI — amostras pequenas.
- Diárias com 1–15 trades em 2 anos: sem conclusão. PF alto com
  poucos trades sinalizado, não aceito.
- Relatório completo em `docs/REAVALIACAO_ESTRATEGIAS.md`.

**Etapa 5 — Risco (`risk/`):**
- `RiskLimits`: risco por trade (padrão 1%), perda diária (2%),
  stop-loss (2%), take-profit (4%), exposição máxima (100%),
  drawdown máximo (10%), posições abertas (3). Tudo configurável.
- `sizing`: posição dimensionada pelo risco fixo (perda = risco se o
  stop for atingido); sem stop válido, tamanho zero — fica de fora.
- `guards`: stop/take (por preço ou por mínima/máxima do candle,
  stop tem prioridade), perda diária, drawdown, exposição,
  posições abertas. NaN em OHLC gera erro explícito (correção
  pós-auditoria).
- `RiskManager`: estado e decisão. Circuito por perda diária (libera
  no `reset_day`) e por drawdown (libera quando a equity recupera
  ou quando `reset_day(capital=nova_base)` aceita a perda e
  reinicia o pico). Enquanto bloqueado, nenhuma nova operação.
- Regra fundamental: saber quando NÃO operar — ficar de fora é o
  comportamento esperado.
- Demonstração (`scripts/risk_demo.py`, BTC 1h TrendRSI, 2 anos):
  sem risk -76,33% (DD 79,04%, 377 trades); com risk -55,57%
  (DD 58,43%, 461 trades, 88 stops, 54 takes, 11 entradas
  bloqueadas por perda diária). Stops a mercado pagam slippage de
  5 bps (correção pós-auditoria; antes -54,59%). O risco reduz a
  perda, mas não transforma estratégia descartada em vencedora.
- **Status: implementada, NÃO aprovada pelo Atlas; não integrada
  ao núcleo do Núcleo de Inteligência.**

**EXP-0 — validação do motor (APROVADA pelo Atlas em 06/12/2026):**
- G0: sem lookahead (truncamento e última linha), reprodutibilidade,
  reconciliação livro x curva (1e-9, apertada de 0,01% após a
  auditoria), custos conferidos manualmente por operação, stops
  (intradiário, gap, 1º candle), stop prevalece no conflito, sem
  sobreposição, sem entrada no candle do sinal, warm-up, dados
  (duplicatas, gaps, incompletos, volume zero).
- Correções aplicadas: exclusão de warm-up (`warm_up` em backtest,
  70/30 e walk-forward, padrão 0); tolerância de 1e-6 comprovada com
  histórico real de BTC 1h (17.519 linhas) e série sintética —
  warm-up 200 < 1e-6, warm-up 35 não comprova; gap no stop executa
  na abertura (mesma regra no take, por simetria, confirmada pelo
  Atlas); equity com MTM e liquidação separados
  (`final_capital_mark_to_market`, `liquidation_cost`).
- Correções pós-auditoria (Atlas, 06/12/2026): CAGR/Calmar com
  N-1 intervalos; cripto diário com 365 períodos/ano; snapshot com
  versões do pandas e do Python; warm_up mínimo 200 no modo lab
  (`LAB_MIN_WARM_UP`, erro explícito); prova de igualdade de sinais
  (0 divergências, 7 ativos); bootstrap com mínimo de 12 meses;
  NaN explícito em OHLC para stop/take; stops a mercado com
  slippage na demonstração; convenção de equity do Calmar
  documentada; auditoria de evaluate_one e ASSETS.
- **228/228 testes na aprovação; 245/245 após as correções
  pós-auditoria.** Legacy: 14/14 reproduções do snapshot de 2 anos
  dentro da tolerância (script `scripts/legacy_check.py`, capital
  final agora relativo a 1e-9).
- R1 e bootstrap: especificados e testados com dados sintéticos na
  EXP-0; executados com dados reais só a partir da EXP-1.
  Calmar implementado (DD zero = indefinido).
- Relatório completo em `docs/EXP0_RELATORIO.md` (§11 aprovação,
  §12 correções pós-auditoria).

**Auditoria do Loide sobre a EXP-0 (veredito, 06/12/2026):**
- Pontos 1–4 **aprovados com ressalva** (equity/liquidação; gaps;
  warm-up; legacy). Ponto 5: **7 achados, nenhum bloqueante por si
  só** — entre eles: reconciliação 0,01% frouxa (1 bp de erro dá
  1,0e-4); Calmar mistura bases (numerador pós-liquidação,
  denominador DD em equity MTM, ~0,15%); CAGR com N pontos;
  demonstração nunca exercita gap nem conflito stop+take no mesmo
  candle (0 casos reais); stops sem slippage favorecem os stops
  (~2% do capital nos 88 stops da demonstração); `check_stop_take_ohlc`
  não tratava NaN; warm-up com normalização por magnitude máxima,
  não amplitude; bootstrap sem mínimo de meses; legacy com cobertura
  parcial. **Nenhuma divergência bloqueia a EXP-1 por si só; a
  decisão é do Atlas.** Lacunas declaradas pelo Loide: ele não
  executou a suíte nem o legacy (228/228 e 14/14 são resultados
  reportados pela Debi); linhas citadas ~8 deslocadas do anexo.
- Condições do Loide antes da EXP-1: aplicar reconciliação 1e-9,
  CAGR N−1 e 365 para cripto diário; warm_up mínimo 200 no modo lab;
  prova de igualdade de sinais; mínimo de meses no bootstrap;
  corrigir o relatório da EXP-0; checar `evaluate_one` e ASSETS.
  Todas aplicadas (ver acima).
- **O documento do Loide para o Atlas ficou pendente:** a resposta
  dele foi interrompida em 06/12/2026 pelo fim do uso gratuito
  (retorno às 17:40 do mesmo dia); o veredito em texto já é o
  relatório, mas o documento formal não foi gerado.

**EXP-1 (autorizada com escopo controlado; ENCERRADA pelo Atlas em
06/12/2026, sem estratégia aprovada):**
- Passo 1 (experimento de 90%): **não identificado** — o Atlas
  consultou o histórico e não encontrou registro confiável (ativo,
  estratégia, timeframe, período ou nº de operações). Decisão: não
  inventar os dados; registrar como pendência. Família da EXP-1:
  14 combinações.
  **Veredito (Wave 2c, 11/12/2026 — decisão do coordenador):
  ENCERRADO — o experimento não existe: busca exaustiva Wave 2b,
  10/12/2026 (docs/FASE3_EXPERIMENTO_90_PROVA.md).**
- Passo 2 (token Brapi): concluído — token conectado e verificado.
- Passo 3 (coleta de 4 anos, `scripts/arquivo/collect_history_4y.py` —
  arquivado na Wave 2a, 10/12/2026, ver `scripts/arquivo/README.md`):
  BTC 1h **35.039 linhas** (2022-12-07T22:00Z a 2026-12-06T20:00Z,
  0 gaps); BTC 1d e ETH 1d **1.459 linhas** (0 gaps); PETR4/VALE3/
  HGLG11/MXRF11 **998 linhas** (19 gaps de feriados B3). Arquivos em
  `storage/history_4y/`; os de 2 anos intactos.
- Passo 4 (correções de metodologia): `strategies/holdout.py`
  (`holdout_split`, `prepare_segment`), warm-up dinâmico, B&H
  diluído, Bonferroni/Holm, `walk_forward_lab`, loader de 4 anos.
  **272/272 testes, legacy 14/14.**
- Passo 5 (só desenvolvimento — holdout fechado por ordem do Atlas):
  divisão **24 meses de desenvolvimento + 12 meses de holdout +
  250 candles de warm-up** (a divisão 60/40 anterior foi superada).
  Desenvolvimento: BTC 1h 17.544 linhas (2023-12-06 a 2025-12-06);
  BTC 1d/ETH 1d 731 linhas; B3/FIIs 502 linhas (janela estendida
  para 2022-11-01, 1.021 linhas; piso diário 250 → 240). Holdout
  fechado: BTC 1h 8.761 linhas; BTC 1d/ETH 1d 366; B3/FIIs 248.
  Warm-up 250 comprovado em todas as 7 séries (erro máx. 4,35e-09
  a 1,49e-08, tolerância 1e-6). **281/281 testes, legacy 14/14.**
  Vereditos: **DESCARTAR BTC 1h TrendRSI** (379 trades, −53,64%,
  PF 0,79, expectância −0,17%/trade, DD 57,74%; WF 277 trades no
  teste, PF 0,85, média −5,80%, 1/6 janelas; R1 p = 0,5055;
  bootstrap IC 90% [−0,36%, +0,03%], 25 meses); **INVESTIGAR BTC
  1h MACD** (72 trades, +48,27%, PF 1,31, expectância +0,73%/trade,
  DD 36,48%; WF 53 trades no teste, PF 1,70, média +8,07%, 2/6
  janelas; R1 p = 0,2517; bootstrap IC 90% [−0,59%, +2,14%], 24
  meses); **SEM EVIDÊNCIA nas outras 12 combinações.** Nenhum R1
  p < 0,05 (menor: BTC 1d TrendRSI 0,1528); nenhum bootstrap com
  limite inferior > 0; todos os valores-p binomiais corrigidos
  (Bonferroni/Holm) = 1,0000. PETR4 TrendRSI (mais promissor nos
  2 anos) teve sinais fortemente negativos no desenvolvimento
  (R1 p = 0,9940; bootstrap IC inteiramente negativo) — veredito
  formal SEM EVIDÊNCIA, sem reclassificação. Todos os 14 valores-p
  do R1 foram calculados com o gerador corrigido (composição
  aleatória, pegada duração + 1; as duas execuções anteriores
  falharam antes de produzir qualquer valor-p).
- Passo 6: vereditos apresentados; **Atlas encerrou a EXP-1 sem
  abrir o holdout.** Nenhuma estratégia aprovada para validação
  final. Relatório em `docs/REAVALIACAO_LAB_4Y.md`; JSON em
  `storage/reports/reevaluation_lab_4y_2026-12-06.json`.

**Diagnóstico do BTC 1h MACD (06/12/2026, docs/DIAGNOSTICO_MACD_BTC1H.md):**
- O MACD não venceu mais — perdeu menos. Lucro bruto quase igual
  (20.447 vs 19.978); perda bruta 15.619 vs 25.342. MACD: 72 trades
  vs 379; duração mediana 108,5h vs 16h; acerto 0,44 vs 0,28.
- Concentração: os 3 maiores ganhos do MACD são 38% do lucro bruto
  (top 5 = 53%); sem o top 1, P&L +1.579; sem o top 3, P&L −2.913
  (total +4.827). As 2 janelas positivas do WF são, cada uma, um
  trade só (2024-11-04→17, +30,92%, 69% do P&L da janela;
  2025-04-08→27, +17,49%, acima do P&L total da janela). A melhor
  janela dos dois é a mesma (set–nov/2024, rali do BTC) — evento
  de mercado, não habilidade da estratégia. Veredito segue
  INVESTIGAR; nenhuma vantagem declarada.

**Diagnóstico de regime — frequência e ADX (06/12/2026,
docs/DIAGNOSTICO_REGIME.md, pré-registro em
docs/DIAGNOSTICO_REGIME_PRE_REGISTRO.md):**
- Parte A (frequência): MACD diário **praticamente sem sinal** em
  todos os ativos (3–15 BUY em 24 meses; 0,12–0,60 BUY/mês; 2–4
  trades). TrendRSI diário dispara bastante (194–293 BUY) mas só
  executa 12–16 trades (trades/BUY 0,04–0,08) — a regra passa a
  maior parte do tempo posicionada. MACD BTC 1h: 261 BUY, 72 trades.
- Parte B (regime na entrada, BTC 1h): MACD — tendência (ADX > 25)
  17 trades, média +1,59%, P&L +3.274; consolidação 55 trades,
  média +0,47%, P&L +1.553 → **INCONCLUSIVO** pela regra
  pré-registrada. TrendRSI — tendência 94 trades, −0,55%;
  consolidação 285 trades, −0,05% → **NÃO APOIADO**. Regime vivido
  durante o trade separa bem os resultados (TrendRSI em
  consolidação: 252 trades, 15% de acerto, P&L −15.482), mas é
  informação ex post. **O filtro ADX > 25 na entrada NÃO é
  apoiado e não deve ser a hipótese a testar.**
- Suite após o ADX: **285/285 testes, legacy 14/14.**

**Auditoria metodológica do diagnóstico de regime (06/12/2026,
docs/AUDITORIA_DIAGNOSTICO_REGIME.md):**
- Nenhum erro de cálculo encontrado (média de ADX conferida à mão
  no maior ganho do MACD: 28,0951 = 28,0951). Três fraquezas:
  (a) a mediana de volatilidade usa o futuro — com mediana
  expansiva, o balde de baixa volatilidade **troca de sinal**
  (diagnóstico: baixa −1.865; expansiva: baixa +1.263);
  (b) os resultados do MACD por regime dependem de poucos trades
  e são inconsistentes por janela (o padrão vale em 2 de 5
  janelas, reverte em 2); (c) o ADX médio durante o trade é
  endógeno e ex post (a regra de saída dispara quando a tendência
  quebra). Achado mais sólido: **o TrendRSI perde de forma difusa
  e sistemática em consolidações** (252 trades, 15% de acerto,
  top 3 = 9% do P&L). Atlas aprovou a auditoria; próxima etapa
  autorizada: preparar UMA hipótese experimental, sem backtest.

**EXP-2 — TrendRSI-Breakout V2 (06/12/2026, docs/EXP2_RELATORIO.md):**
- Hipótese pré-registrada (docs/HIPOTESE_VARIANTE_TRENDRSI_BREAKOUT.md):
  v1 + filtro de breakout (close rompe a máxima dos 20 períodos
  anteriores) evita entradas em consolidação; BTC 1h; Donchian 20
  fixo, sem otimização; 7 critérios de aprovação pré-definidos;
  família m = 1, sensibilidade m = 15. Limitação central declarada:
  hipótese nascida do diagnóstico (HARKing) — positivo no
  desenvolvimento só justificaria pedir o holdout, nunca aprovar
  a variante.
- Módulo separado `strategies/trend_rsi_breakout.py` (v1 intacta).
  **293/293 testes, legacy 14/14.**
- **Veredito: DESCARTADA — falhou nos 7 critérios.** V2 (224
  trades): retorno −44,31% (v1 −53,64%), PF 0,73 (v1 0,79),
  expectância −0,23% (v1 −0,17%), R1 p = 0,7433 (v1 0,5055),
  bootstrap IC 90% [−0,48%, +0,03%] (v1 [−0,36%, +0,03%]),
  binomial p = 1,0000 (m = 1 e m = 15), Calmar −0,53, DD 48,26%,
  tempo investido 0,37 (v1 0,51). WF: 163 trades no teste, PF 0,82,
  média −4,50%, mediana −8,67%, 2/6 janelas lucrativas.
- **Leitura central:** o filtro cortou 155 trades e a perda total
  diminuiu, mas a expectância por trade e o PF pioraram — o
  breakout removeu mais lucro bruto (+44,57% → +9,07%) do que
  perda; a melhora líquida veio de menos taxas e menos tempo
  exposto, não de trades melhores. Hipótese refutada no
  desenvolvimento. Sem segunda variante, sem ajuste de parâmetros,
  holdout fechado e não solicitado para esta variante. Atlas
  registrou: a V2 perdeu menos no total, mas não melhorou a
  qualidade das operações.

**Ideia do Kaua — aprendizado contínuo (06/12/2026):**
- Palavras do Kaua: o problema não está no ORION em si, está nas
  IAs que o desenvolvem, que pensam muito pequeno; pessoas ganham
  dinheiro no mercado sem o ORION, então o problema não é a
  estratégia, é o conhecimento; o ORION deve aprender em cada
  operação e guardar na memória para não cometer os mesmos erros,
  guardando erros, acertos e todas as estratégias e analisando
  todas para saber quais darão certo — e assim chegar numa média
  de 100% de acertos. Kaua confirmou que a ideia recuperada pelo
  Atlas é exatamente a dele.
- Arquitetura do Núcleo de Inteligência (Atlas, 06/12/2026,
  aprovada pelo Kaua; docs/ARQUITETURA_NUCLEO_INTELIGENCIA.md):
  núcleo central que aprende com os resultados de todos os
  módulos sem modificar livremente as estratégias. **10 módulos:**
  1. Coletor de mercado, 2. Contextualizador, 3. Registro de
  operações, 4. Memória central, 5. Biblioteca de estratégias,
  6. Analisador de resultados, 7. Motor de aprendizado,
  8. Laboratório de validação, 9. Seletor inteligente, 10.
  Governança e risco. **Memória:** estruturada, auditável, com
  histórico imutável (nunca apagar operação ruim nem reescrever
  resultado; correção gera novo registro). **Ciclo:**
  observar → analisar → executar/simular → avaliar → guardar →
  aprender → validar e evoluir. **Integração por adaptadores, sem
  modificar** v1 TrendRSI, MACD v1, V2, backtest, walk-forward, R1,
  bootstrap ou risk. **5 estados de estratégia:** NOVA, EM
  INVESTIGAÇÃO, VALIDADA, REPROVADA, EM MONITORAMENTO. **3 níveis
  de autonomia:** aprender e registrar; pesquisar e propor
  experimentos; mudanças controladas com autorização. **8 fases:**
  Fase 0 auditoria; Fase 1 arquitetura e contratos; Fase 2 memória
  central; Fase 3 integração das estratégias; Fase 4 ciclo de
  aprendizado; Fase 5 laboratório de validação; Fase 6 seletor
  inteligente; Fase 7 simulação contínua. Nenhuma fase autoriza
  operações reais. Critério de sucesso do Atlas: vantagem
  estatística sustentável com risco controlado, não uma taxa de
  acerto prometida.

**Fase 0 — auditoria do ORION atual (APROVADA pelo Atlas em
06/12/2026, docs/AUDITORIA_FASE0.md):**
- 8 módulos inventariados (config, data, indicators, strategies e
  risk implementados; core, dashboard e reports placeholders),
  10 scripts, 35 arquivos de teste, **4.878 linhas de código**,
  15 documentos e 5 snapshots JSON. **293/293 testes, legacy
  14/14** (210 checagens). Dados de 2 anos verificados linha a
  linha (BTC 1h 17.519; BTC/ETH 1d 729; PETR4/VALE3 496;
  HGLG11/MXRF11 498, cada um com manifesto). 11 pendências
  listadas. Conclusão: motor sólido e auditado, base confiável
  para o núcleo via adaptadores.
- 5 cuidados do Atlas para a Fase 1: estabelecer Git e registrar o
  estado original antes de implementar; risk implementado mas NÃO
  aprovado — não tratar como mecanismo operacional autorizado;
  holdout continua fechado; não misturar PETR4/VALE3 (preço) com
  HGLG11/MXRF11 (ajustado) sem considerar a diferença; não
  importar cegamente as métricas antigas de cripto diário com
  ppy=252.

**Fase 1 — desenho técnico do Núcleo de Inteligência (APROVADA
pelo Atlas em 06/12/2026, docs/FASE1_DESENHO_TECNICO.md, 1.844
linhas, commit 70a1138):**
- Desenho original 837 linhas (commit bc8761f). **1ª revisão**
  1.250 linhas (commit 791d0c7): 6 correções do Atlas — status
  mutável removido de `strategy_versions` (estado derivado só do
  log `strategy_states`, contrato C13); encadeamento de hashes
  (`prev_hash` + `record_hash`) + checkpoints externos no manifesto
  versionado; contratos C8–C14 definidos + mapeamento das 14
  tabelas; imutabilidade real (tuplas e `FrozenDict`); §3.6 de
  backup/recuperação; taxonomia de escopos + não-transitividade.
- **2ª revisão** 1.514 linhas (commit 1aeda24): 6 novas pendências
  — hash cobrindo TODOS os campos com significado histórico
  (inclusive `created_at`); procedimento `checkpoint()`; backup
  com sidecar do checkpoint vigente; log de eventos de hipótese
  (`hypothesis_states`, contrato C15); escopos coerentes
  (`nova_versao` = ato atômico inicial); âncora independente em
  duas camadas (espelho externo fora do repositório + hash do
  checkpoint publicado em relatório de entrega).
- **3ª revisão** 1.737 linhas (commit 8195923): 4 novos pontos —
  Bonferroni/Holm para TODOS os valores-p da rodada (binomial e
  R1), aprovação com valor ajustado; bootstrap de aprovação com IC
  90% fixo, IC ajustado por m só como sensibilidade; coluna `seq`
  explícita por tabela append-only; `checkpoint()` em etapas com
  estado registrado (commit é publicação, não validade; memória
  nunca bloqueada por falha de commit); exemplos com
  `period="4y"`. Atlas declarou resolvidos: estados por eventos
  append-only, hash cobrindo os campos, verificação e recuperação
  de backups, separação dev/holdout, `period="4y"`, separação
  simulação/operação real/autorizações.
- **4ª revisão** 1.844 linhas (commit 70a1138): 3 novos problemas
  — referência circular do checkpoint Git eliminada (`git_commit`
  removido do manifesto versionado; vínculo de publicação só no
  espelho externo como `publication_commit`); **família única de
  `2m` valores-p** (binomial + R1 por combinação), Bonferroni
  `p_adj = min(1, p·2m)`, Holm sobre os `2m` brutos, Wilson e
  bootstrap-sensibilidade no nível `1 − 0,05/(2m)`, bootstrap de
  aprovação com IC 90% fixo (duas famílias separadas a 0,05
  deixariam o falso positivo da rodada chegar a ~0,0975);
  recálculo histórico sem mudança de veredito (EXP-1: R1
  ajustados todos 1,0000; EXP-2: R1 ajustado 1,0000); `seq`
  coluna explícita em TODAS as tabelas append-only, `id`
  AUTOINCREMENT só como identificador interno.
- **Decisão do Atlas (06/12/2026): FASE 1 APROVADA.** Aprovação
  limitada ao desenho técnico. Fase 2 continuava bloqueada até
  autorização expressa do Kaua (dada em 06/12/2026). Nenhuma
  implementação, experimento, abertura do holdout ou ativação de
  risco autorizada por esta decisão.
- **Observação do Atlas para a Fase 2 (não impede a aprovação):**
  `verify_integrity()` persiste um `IntegrityReport` depois de
  verificar o banco — o registro desse próprio relatório ainda
  não foi verificado naquela execução. A implementação deve deixar
  explícito que ele será conferido na verificação seguinte, sem
  afirmar que o relatório verificou a própria linha.
- Em todas as revisões: só o documento foi alterado, nenhum `.py`,
  estratégia, teste ou dado; **293/293 testes, legacy 14/14**;
  holdout fechado em todo o processo.

**Fase 2 — memória central (implementada em 06/12/2026, commit
37afc6c, 4.432 inserções):**
- Arquivos criados: `core/contracts.py` (527 linhas, contratos
  C1–C15 como frozen dataclasses, `FrozenDict`, `canonical_json`,
  `__post_init__` com congelamento profundo; nenhum campo usa
  `list`/`dict`), `core/memory.py` (1.971 linhas, SQLite
  append-only, WAL + `synchronous=FULL`, 14 tabelas + `schema_meta`,
  triggers `BEFORE UPDATE/DELETE`, `seq` explícito, `prev_hash` +
  `record_hash` SHA-256 do JSON canônico de todos os campos
  persistidos, `verify_integrity()`, `checkpoint()`, backup com
  sidecar + retenção, restauração em 5 passos),
  `core/governance.py` (153 linhas, 8 escopos, não-transitividade,
  `PermissionError` + registro da tentativa negada; não importa
  `risk/`), `core/library.py` (170 linhas, registro atômico e
  estados por eventos), `scripts/seed_library.py` (165 linhas).
  Modificado: `core/__init__.py` (placeholder → exports).
  **Não tocados:** estratégias v1/MACD/V2, backtest, walk-forward,
  R1, bootstrap, indicadores, coleta, `risk/`. Holdout não aberto.
- Testes novos (84): `test_core_contracts.py` 13,
  `test_core_memory.py` 26, `test_core_checkpoint.py` 12,
  `test_core_backup.py` 9, `test_core_governance.py` 10,
  `test_core_library.py` 14. **383/383 testes (377 + 6 das
  correções C1/I1 de 07/12/2026), legacy 14/14.**
- Banco real (`storage/memory/orion_memory.sqlite`, fora do Git):
  3 versões, 3 estados, 3 aprovações, 3 relatórios de integridade
  (12 linhas conferidas na verificação de 07/12/2026 14:35 UTC,
  sem persistir: 0 divergências, cadeia íntegra, verdict `ok`).
  A verificação das 01:16 UTC contou 11 linhas (9 de negócio + 2
  relatórios) antes de persistir o próprio relatório (seq 3) — é
  a observação do IntegrityReport que não verifica a própria
  linha, não uma inconsistência. Estratégias
  registradas: **trend_rsi v1.0.0 → REPROVADA; macd v1.0.0 → EM
  INVESTIGACAO; trend_rsi_breakout v2.0.0 → REPROVADA**, cada uma
  com seu `ApprovalRecord` `nova_versao`. Primeiro checkpoint
  (A1) executado em 07/12/2026, com autorização específica do
  Kauã: checkpoint `56ac1d25-0aee-4df9-9eef-c5fc643ba2bd`,
  publicado no commit `7512d42`; o banco passa a 13 linhas
  (4 relatórios de integridade), verificação pós-checkpoint `ok`.
  Âncora externa (hashes da ponta): ver
  `docs/PLANO_CORRECOES_FASE2.md` §5.
- Os 5 critérios do Atlas para a implementação, cobertos com
  testes: (1) integridade — adulteração de valor, só de
  `created_at`, de `prev_hash`, exclusão de linha, reordenação de
  `seq`, divergência de cópia derivada; (2) atomicidade — violação
  de FK sem deixar linha, rollback, NaN rejeitado, git falho
  (checkpoint válido, memória não bloqueada, retentativa), espelho
  falho (aborta antes do manifesto), manifesto falho
  (reconstruído do espelho); (3) recuperação — backup + sidecar,
  restauração após corrupção (suspeito preservado, registro em
  `docs/memory_restores.md`), recusa de backup adulterado/sem
  sidecar, retenção 30 + fase; (4) imutabilidade — UPDATE/DELETE
  bloqueados pelos triggers, contratos profundamente imutáveis e
  hashable; (5) governança — recusa sem aprovação, negação
  registrada, não-transitividade, `REPROVADA` final, estado
  derivado de maior `seq` (provado com ids embaralhados por SQL).
- Observação do Atlas implementada como especificado: o
  `IntegrityReport` é persistido depois da verificação, e o
  código/docstring deixam explícito que a linha dele só é
  conferida na verificação seguinte.
- Desvios do desenho (documentados no commit): (1) o `id` das
  tabelas de log é atribuído pela memória (`max(id)+1` na
  transação, antes do hash) — o desenho exige o `id` dentro do
  hash, o que é impossível com AUTOINCREMENT; lacunas de `id`
  continuam possíveis e irrelevantes; (2) `verify_integrity()`
  persiste seu relatório mesmo em modo somente-leitura — única
  escrita permitida nesse estado, porque §3.6 exige que cada
  verificação persista seu relatório; (3) negação da governança
  registrada como `ApprovalRecord` rejeitado — o desenho pede o
  registro sem definir a tabela; (4) NaN rejeitado no append
  (`ValueError`) — o SQLite grava NaN como NULL, o que quebraria
  a cadeia; (5) checkpoint sem novos registros de negócio gera
  novo `checkpoint_id` — o próprio `verify_integrity()` persiste
  um relatório novo a cada execução, então a ponta sempre avança
  em `integrity_reports`.
- Limitações conhecidas: primeiro checkpoint ainda não executado
  no banco real (acontece no próximo lote de laboratório); o
  `verify_integrity()` não verifica manifesto/espelho com
  `checkpoint_override` na restauração; amarração de fase depende
  de `evidence_contains`; sem concorrência multiprocesso testada
  (bloqueio `threading.RLock` + `BEGIN IMMEDIATE`); a restauração
  não coordena escritores externos.
- Pendente para a Fase 3: adaptadores A1–A7 e demais módulos.
  Nada disso foi iniciado.

## 4. Resultados dos testes

**377/377 testes passaram** (verificado em 07/12/2026, no venv):
- 7 estrutura + 18 dados + 28 indicadores + 15 estratégias
  + 12 correções do backtest + 8 custos + 29 métricas/walk-forward
  + 14 histórico + 35 risco + **45 EXP-0 (G0 22, R1 9, bootstrap 5,
  Calmar 8, legacy 1)** + **17 correções da EXP-0 (warm-up 9,
  gap 4, G0 atualizados 4)** + **17 correções pós-auditoria (modo
  lab 8, prova de sinais 1, auditoria ASSETS/evaluate_one 4,
  bootstrap 2, NaN 2)** = 245.
- Metodologia da EXP-1 e laboratório: 245 → **272** (passo 4) →
  **276** (coleta 4 anos) → **278** (divisão por calendário) →
  **281** (gerador do R1 corrigido) → **285** (ADX) → **293**
  (EXP-2, 8 testes do breakout). **Legacy 14/14 em todos os
  marcos.**
- Fase 2 (memória central): 293 → **377** (84 novos: contratos 13,
  memória 26, checkpoint 12, backup 9, governança 10, biblioteca 14).
- Testes usam mock (sem rede) + verificação ao vivo com dados reais.

Correções feitas no caminho:
- Teste de OBV com expectativa errada (esperava 200, o certo é 100).
- Pandas truncava membros str-Enum em Series (virava "Sig"); sinais
  agora usam strings simples "BUY"/"SELL"/"WAIT".

Verificação ao vivo (06/12, capital inicial 10.000):
- BTC 300h Coinbase, TrendRSI: 4 trades, 25%, +1,45%, DD 4,71%,
  vs buy-and-hold -22,98%. MACD: 1 trade, 0%, -4,71%.
- PETR4 6 meses diário Yahoo, TrendRSI: 1 trade, +15,89% total,
  in-sample +33,62% e out-of-sample -19,05%. MACD: 2 trades, -11,71%.
- HGLG11 6 meses, TrendRSI: 2 trades, 50%, +1,00%. MXRF11: 2 trades,
  0%, -5,56%.
- Último sinal: BTC WAIT, PETR4 SELL, HGLG11 SELL, MXRF11 SELL.
- Indicadores ao vivo: BTC RSI 64,7 / MACD 523,79; PETR4 RSI 53,6;
  HGLG11 RSI 38,5.

## 5. Limitações conhecidas

- Yahoo instável: 429 em 05/12 e no endpoint `query2` em 06/12.
- Volume do Yahoo na última vela horária veio 0 (2 linhas em PETR4,
  3 em HGLG11) — sinalizado, não tratado como válido.
- Stooq descartado: exige verificação por JavaScript, não devolve CSV.
- Brapi: token conectado em 06/12/2026 (conector `custom.brapi`).
  Sem token, só libera PETR4, MGLU3, VALE3 e ITUB4; FIIs precisam
  de token. Com `range=5d` devolve só 4 linhas diárias — insuficiente
  para indicadores (mínimo 35).
- Backtests com pouquíssimos trades nas diárias (1–15 por ativo em
  2 anos) e out-of-sample instável. Nenhuma estratégia chega perto
  de 80% nesta amostra. BTC 1h TrendRSI/MACD descartados.
- B3/FIIs com dados até 04/12 (sexta) — 06/12 é domingo.
- O snapshot de 2 anos (`storage/reports/reevaluation_2026-12-06.json`)
  registra as métricas anualizadas de cripto diário com ppy=252
  (subestimadas ~20%); é referência legada, preservada como está —
  a tabela ASSETS atual usa 365, mas o snapshot não foi regenerado.
- A prova de warm-up usa normalização por magnitude máxima com piso
  1,0, não amplitude — a conclusão (< 1e-6 com warm-up 200) se mantém
  sob amplitude (máx. 4,6e-07 sintético, 2,5e-07 BTC 1h real).
- O `legacy_check` compara só 15 itens (não compara Sharpe, Sortino,
  Calmar, B&H nem 70/30).
- O diagnóstico de regime usou mediana global de volatilidade
  (calibração com o futuro); com mediana expansiva, o balde de baixa
  volatilidade troca de sinal.
- PETR4/VALE3 são preço bruto (Brapi) e HGLG11/MXRF11 são retorno
  total ajustado (Yahoo) — não comparar retornos brutos entre as
  bases sem registrar a diferença.
- Memória central (Fase 2): primeiro checkpoint ainda não executado
  no banco real; sem concorrência multiprocesso testada; restauração
  não coordena escritores externos; `verify_integrity()` não verifica
  manifesto/espelho com `checkpoint_override` na restauração.
- Sem dashboard e sem relatórios automáticos (placeholders).

## 6. Pendências

1. **Resultado da Fase 2 aguardando apresentação ao Atlas** — o
   Atlas atingiu o limite de mensagens em 06/12/2026 (renova no dia
   seguinte); a apresentação (testes, resultados, arquivos e
   limitações) está pendente.
2. **Documento do Loide para o Atlas, pendente desde a EXP-0** —
   a resposta dele foi interrompida em 06/12/2026 pelo fim do uso
   gratuito; o veredito em texto já é o relatório, mas o documento
   formal não foi gerado (ver §7).
3. **Experimento de 90% não identificado** — o Atlas consultou o
   histórico em 06/12/2026 e não encontrou registro confiável
   (ativo, estratégia, timeframe, período ou nº de operações).
   Registrar como pendência; localizar o original continua sendo
   pré-condição para julgá-lo e incluí-lo numa família de testes.
   **Veredito (Wave 2c, 11/12/2026 — decisão do coordenador):
   ENCERRADO — o experimento não existe: busca exaustiva Wave 2b,
   10/12/2026 (docs/FASE3_EXPERIMENTO_90_PROVA.md).**
   Nada anterior foi apagado.
4. **Plano original do Loide nunca chegou a este chat** — a
   metodologia foi reconstruída a partir do trabalho do ORION e
   corrigida (a divisão 24 + 12 + 250 veio do plano original, via
   correção do Atlas). Se o Atlas enviar o documento, incorporar
   os itens além da metodologia reconstruída em
   `docs/PLANO_EXPERIMENTOS.md`.
5. **Universo mais amplo indefinido** — as 7 séries (BTC 1h/1d,
   ETH 1d, PETR4, VALE3, HGLG11, MXRF11) são só o universo inicial
   de desenvolvimento; o universo mais amplo do Loide não está
   definido nos registros da Debi.
6. Etapa 5 (risk) aguardando decisão do Atlas — implementada, com
   35 testes, mas NÃO aprovada.
7. Primeiro checkpoint da memória central ainda não executado no
   banco real — acontece no próximo lote de laboratório.
8. Fase 3 (adaptadores A1–A7 e demais módulos) não iniciada —
   aguardar revisão da Fase 2 e autorização expressa do Kaua.
9. Próxima etapa: a definir pelo Atlas e pelo Kaua — **não iniciar
   sem autorização**.

## 7. O que se pede ao Loide

Revisão técnica independente do estado completo do projeto até a
Fase 2, com atenção especial a:

1. **Implementação da Fase 2 (memória central)** — `core/contracts.py`,
   `core/memory.py`, `core/governance.py`, `core/library.py` e os 6
   arquivos de teste: contratos imutáveis (C1–C15), encadeamento de
   hashes, coluna `seq`, `checkpoint()` (espelho → manifesto →
   commit, `publication_commit` só no espelho), backup e restauração,
   governança por escopo e não-transitividade. Verificar se a
   implementação cumpre o desenho aprovado (docs/FASE1_DESENHO_TECNICO.md,
   1.844 linhas) e os 5 critérios do Atlas (integridade, atomicidade,
   recuperação, imutabilidade, governança), e avaliar os 5 desvios
   documentados no commit 37afc6c.
2. **O desenho técnico da Fase 1** — se as 4 revisões resolveram de
   fato os pontos levantados pelo Atlas (referência circular do
   checkpoint Git, família única de `2m` valores-p, `seq` explícito)
   e se resta alguma incoerência.
3. **As conclusões dos experimentos** — EXP-1 (sem evidência de
   vantagem em nenhuma das 14 combinações, holdout fechado), EXP-2
   (variante descartada) e os diagnósticos (MACD e regime): há algum
   erro, viés ou leitura indevida nos números apresentados?
4. **Entregar o documento dele para o Atlas**, pendente desde a
   EXP-0 — o veredito em texto já foi dado, mas o documento formal
   não foi gerado por causa da interrupção de 06/12/2026.

Limites da revisão: não executar backtests ou experimentos novos;
não abrir o holdout; não alterar código, estratégias ou dados.
O relatório da revisão vai para o Atlas junto com o Kaua, que
decide os próximos passos. Nenhuma conclusão deste resumo promete
resultado financeiro, e nenhuma estratégia tem vantagem declarada.

## Como rodar

```bash
cd orion
python -m venv .venv
# Windows: .venv\Scripts\activate | macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
.venv/bin/python -m unittest discover -s tests -v
```
