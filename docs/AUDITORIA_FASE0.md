# Auditoria — Fase 0: inventário e estado do ORION atual

**Data:** 06/12/2026
**Autor:** Debi (auditoria executada como subagente)
**Escopo:** Fase 0 do Núcleo de Inteligência, autorizada pelo Kaua em 06/12/2026 ("ta autorizado, podem começar"), com início EXCLUSIVAMENTE por esta auditoria. Nenhuma implementação da Fase 1 autorizada antes da revisão do Atlas junto com o Kaua.

## Regras da auditoria (cumpridas)

- Somente leitura: nenhum arquivo de código, estratégia, parâmetro, teste ou dado foi modificado, criado ou apagado — exceto este próprio relatório.
- Nenhum experimento novo, backtest novo, R1, bootstrap ou coleta de dados foi executado.
- Holdout NÃO aberto: a existência de `storage/history_4y/` foi confirmada, sem inspecionar o conteúdo de nenhum arquivo de 4 anos.
- Verificações executadas: suíte de testes (`unittest discover -s tests`) e `scripts/legacy_check.py` — ambos somente leitura.

## 1. Inventário por módulo

Totais verificados: **4.878 linhas** de código Python (produção + scripts, sem `.venv` e sem testes), **35 arquivos de teste**, **293 testes**.

### config — implementado (3 arquivos, 37 linhas)

| Arquivo | Linhas | O que faz | Estado |
|---|---|---|---|
| `config/__init__.py` | 1 | Docstring do pacote de configurações | Implementado |
| `config/settings.py` | 24 | Caminhos (storage, history, history_4y), TTL de cache 900 s, fusos Acre/B3, janela 11h–17h | Implementado |
| `config/assets.py` | 12 | Lista de ativos: BTC/ETH, PETR4.SA, VALE3.SA, HGLG11.SA, MXRF11.SA | Implementado |

### core — AUSENTE (placeholder)

| Arquivo | Linhas | O que faz | Estado |
|---|---|---|---|
| `core/__init__.py` | 1 | Apenas docstring: "Núcleo inteligente do ORION — implementação futura" | Placeholder — é exatamente o módulo que o Núcleo de Inteligência vai construir |

### data — implementado (11 arquivos)

| Arquivo | Linhas | O que faz | Estado |
|---|---|---|---|
| `data/__init__.py` | 18 | Docstring do pacote de coleta/armazenamento | Implementado |
| `data/brapi.py` | 63 | Fallback B3/FIIs via Brapi (token via conector `custom.brapi`) | Implementado |
| `data/cache.py` | 60 | Cache local com TTL de 900 s (15 min) | Implementado |
| `data/coinbase.py` | 68 | Cripto via API pública da Coinbase Exchange | Implementado |
| `data/collector.py` | 48 | Orquestrador: cache → primária → fallback → erro (nunca fabrica dado) | Implementado |
| `data/errors.py` | 9 | Exceções de coleta (`OrionDataError`, `SourceUnavailable`, `RateLimited`, `InvalidSymbol`) | Implementado |
| `data/history.py` | 284 | Histórico ampliado: paginação Coinbase, Brapi/Yahoo, detecção de gaps e candles incompletos, validação, limpeza, save/load com manifesto (2y e 4y) | Implementado |
| `data/http.py` | 42 | HTTP com retry e backoff 1 s/2 s/4 s; 429 → `RateLimited` | Implementado |
| `data/schemas.py` | 37 | Formato padrão: timestamp UTC tz-aware, symbol, open/high/low/close, volume, source | Implementado |
| `data/stooq.py` | 35 | Fonte Stooq — avaliada e DESCARTADA (exige verificação JS no navegador) | Descartado (registro) |
| `data/storage.py` | 48 | Armazenamento local de dados brutos/cache | Implementado |
| `data/yahoo.py` | 79 | B3/FIIs via API de gráfico do Yahoo Finance (sem yfinance) | Implementado |

### indicators — implementado (7 arquivos)

| Arquivo | Linhas | O que faz | Estado |
|---|---|---|---|
| `indicators/__init__.py` | 26 | Docstring do pacote de indicadores | Implementado |
| `indicators/compute.py` | 45 | `compute_all`: adiciona 11 colunas de indicadores (sem coluna de sinal) | Implementado |
| `indicators/momentum.py` | 30 | RSI 14 (Wilder) | Implementado |
| `indicators/trend.py` | 78 | EMA 9/21, MACD 12/26/9 e ADX 14 (ADX fora do `compute_all`, usado só em diagnósticos) | Implementado |
| `indicators/validation.py` | 78 | Validação de dados para indicadores (mínimo 35 linhas; volume zero → aviso) | Implementado |
| `indicators/volume.py` | 41 | SMA 20 de volume, volume_ratio, OBV, VWAP | Implementado |
| `indicators/warmup.py` | 104 | Comprovação da tolerância de warm-up 1e-6; warm-up dinâmico por estratégia (piso 35; 200 se SMA200/EMA200) | Implementado |

### strategies — implementado (11 arquivos)

| Arquivo | Linhas | O que faz | Estado |
|---|---|---|---|
| `strategies/__init__.py` | 38 | Exportações do pacote (inclui `LAB_MIN_WARM_UP = 200`, `split_development`) | Implementado |
| `strategies/backtest.py` | 304 | Backtest long-only; sinal na linha *i* executa no close de *i+1*; custos (fee + slippage), warm-up excluído, equity MTM separada da liquidação | Implementado |
| `strategies/base.py` | 34 | Base de estratégias; sinais BUY/SELL/WAIT | Implementado |
| `strategies/bootstrap.py` | 73 | Bootstrap em blocos por mês de entrada; mínimo 12 meses (`MIN_MONTHS = 12`) | Implementado |
| `strategies/holdout.py` | 107 | `holdout_split` e `prepare_segment`; `split_development` (24 meses dev + 12 meses holdout + 250 warm-up) | Implementado |
| `strategies/macd.py` | 30 | Estratégia MACD v1 — cruzamento com filtro de sinal, sem lookahead | Implementado |
| `strategies/metrics.py` | 315 | Sharpe, Sortino, PF, expectância, drawdown, Wilson CI, CAGR/Calmar (N−1), B&H diluído, tempo investido, p-valor binomial, Bonferroni/Holm | Implementado |
| `strategies/r1.py` | 90 | Benchmark R1 — entradas aleatórias com mesma duração e sem sobreposição (gerador corrigido: composição uniforme, footprint duração+1) | Implementado |
| `strategies/trend_rsi.py` | 32 | Estratégia TrendRSI v1 — EMA9 > EMA21, 30 < RSI14 < 70, volume_ratio ≥ 0,5 | Implementado |
| `strategies/trend_rsi_breakout.py` | 52 | Variante experimental TrendRSI-Breakout V2 (EXP-2) — v1 + rompimento da máxima de 20 períodos | Implementado |
| `strategies/walkforward.py` | 191 | Walk-forward clássico e `walk_forward_lab` (indicadores recomputados por janela, só o teste avaliado) | Implementado |

### risk — implementado, NÃO aprovado (5 arquivos)

| Arquivo | Linhas | O que faz | Estado |
|---|---|---|---|
| `risk/__init__.py` | 30 | Docstring do pacote de risco (Etapa 5) | Implementado |
| `risk/guards.py` | 115 | Proteções: stop/take por preço ou OHLC (prioridade do stop; gap executa na abertura; NaN → ValueError) | Implementado |
| `risk/limits.py` | 51 | `RiskLimits`: risco 1%/trade, perda diária 2%, SL 2%, TP 4%, exposição 100%, drawdown 10%, máx. 3 posições (tudo configurável) | Implementado |
| `risk/manager.py` | 154 | Gerenciador: circuito de perda diária e drawdown com `reset_day()` | Implementado |
| `risk/sizing.py` | 62 | Dimensionamento por fração fixa de risco; sem stop válido → tamanho zero | Implementado |

**Status formal: implementado, NÃO aprovado pelo Atlas.** Nenhuma decisão de aprovação consta nos registros.

### dashboard — AUSENTE (placeholder)

| Arquivo | Linhas | O que faz | Estado |
|---|---|---|---|
| `dashboard/__init__.py` | 1 | Apenas docstring: "Painel de controle (Streamlit) — futuro" | Placeholder — painel Streamlit não existe |

### reports — AUSENTE (placeholder)

| Arquivo | Linhas | O que faz | Estado |
|---|---|---|---|
| `reports/__init__.py` | 1 | Apenas docstring: "Relatórios — futuro" | Placeholder — relatórios hoje são documentos em `docs/` e JSON em `storage/reports/` |

### scripts — implementado (10 arquivos)

| Arquivo | Linhas | O que faz | Estado |
|---|---|---|---|
| `scripts/collect_history.py` | 88 | Coleta do histórico de 2 anos | Implementado |
| `scripts/collect_history_4y.py` | 187 | Coleta do histórico de 4 anos (EXP-1, passo 3) | Implementado |
| `scripts/diagnose_macd_1h.py` | 258 | Investigação diagnóstica do BTC 1h MACD | Implementado |
| `scripts/diagnose_regime.py` | 234 | Diagnóstico de frequência de sinais e regime (pré-registrado) | Implementado |
| `scripts/legacy_check.py` | 118 | Modo legacy — reprodução do snapshot histórico (15 checagens × 14 combinações) | Implementado |
| `scripts/reevaluate.py` | 186 | Reavaliação das estratégias no histórico de 2 anos | Implementado |
| `scripts/reevaluate_lab.py` | 315 | Reavaliação lab da EXP-1 no histórico de 4 anos, só desenvolvimento | Implementado |
| `scripts/risk_demo.py` | 166 | Demonstração do módulo risk (Etapa 5) | Implementado |
| `scripts/run_exp2.py` | 331 | Execução da EXP-2 — TrendRSI-Breakout V2 | Implementado |
| `scripts/walkforward_report.py` | 84 | Relatório walk-forward (BTC 1h e PETR4) | Implementado |

### tests — implementado (35 arquivos, 293 testes)

Cobertura por área (contagem de métodos `def test_` por arquivo, conferida contra a execução):

- Dados (9 arquivos, 32 testes): brapi 2, cache 3, coinbase 3, collector 2, history 11, schemas 2, stooq 1, storage 3, yahoo 5.
- Indicadores (5 arquivos, 32 testes): compute 4, momentum 5, trend 9, validation 9, volume 5.
- Estratégias/backtest (6 arquivos, 71 testes): backtest 25, macd 4, metrics 18, trend_rsi 6, walkforward 11, structure 7 (estrutura do projeto).
- Risco (3 arquivos, 41 testes): guards 19, manager 15, sizing 7.
- EXP-0 (9 arquivos, 76 testes): audit 4, bootstrap 7, calmar 8, g0 26, lab 8, legacy 1, r1 12, signals 1, warmup 9.
- EXP-1 (2 arquivos, 33 testes): collection 4, methodology 29.
- EXP-2 (1 arquivo, 8 testes): breakout 8.

Total por soma dos arquivos: **293** — confere com a execução.

## 2. Resultado dos testes

Executado em 06/12/2026, a partir de `~/workspace/orion`:

```
.venv/bin/python -m unittest discover -s tests
Ran 293 tests in 3.257s — OK
```

**293/293 testes passaram, 0 falhas.** Ambiente: Python 3.12.3, pandas 3.1.2, numpy 2.5.5.

Legacy check (`scripts/legacy_check.py`):

```
OK  BTC 1h TrendRSI (15 checagens)
OK  BTC 1h MACD (15 checagens)
OK  BTC 1d TrendRSI (15 checagens)
OK  BTC 1d MACD (15 checagens)
OK  ETH 1d TrendRSI (15 checagens)
OK  ETH 1d MACD (15 checagens)
OK  PETR4 1d TrendRSI (15 checagens)
OK  PETR4 1d MACD (15 checagens)
OK  VALE3 1d TrendRSI (15 checagens)
OK  VALE3 1d MACD (15 checagens)
OK  HGLG11 1d TrendRSI (15 checagens)
OK  HGLG11 1d MACD (15 checagens)
OK  MXRF11 1d TrendRSI (15 checagens)
OK  MXRF11 1d MACD (15 checagens)

Legacy: 14/14 reproduções dentro da tolerância.
```

**14/14 combinações reproduzidas** (15 checagens cada, 210 no total), com tolerância relativa de 1e-9 no capital final.

## 3. Inventário de dados

### Histórico de 2 anos — `storage/history/` (7 séries, verificado linha a linha)

Contagem de linhas = linhas de dados (cabeçalho excluído). Intervalos em UTC, conforme o arquivo.

| Série | Fonte | Linhas | Intervalo | Base |
|---|---|---|---|---|
| BTC 1h | coinbase | 17.519 | 2024-12-06T19:00Z → 2026-12-06T17:00Z | cripto |
| BTC 1d | coinbase | 729 | 2024-12-07 → 2026-12-05 | cripto |
| ETH 1d | coinbase | 729 | 2024-12-07 → 2026-12-05 | cripto |
| PETR4 1d | brapi | 496 | 2024-12-06 → 2026-12-04 | price_only (sem proventos) |
| VALE3 1d | brapi | 496 | 2024-12-06 → 2026-12-04 | price_only (sem proventos) |
| HGLG11 1d | yahoo | 498 | 2024-12-04 → 2026-12-04 | adjusted (retorno total) |
| MXRF11 1d | yahoo | 498 | 2024-12-04 → 2026-12-04 | adjusted (retorno total) |

Cada série tem seu manifesto JSON correspondente (`<SÉRIE>_<timeframe>.json`) com fonte, timeframe, período, linhas, data de coleta, tratamento de proventos e qualidade. Total: 7 CSV + 7 manifestos.

**Atenção registrada:** PETR4/VALE3 são price_only enquanto HGLG11/MXRF11 são total-return ajustado — não comparar retornos brutos entre essas bases sem notar a diferença.

### Histórico de 4 anos — `storage/history_4y/`

**A pasta existe. Conteúdo NÃO inspecionado nesta auditoria** (ordem do Atlas: holdout fechado). Nenhum arquivo sob `storage/history_4y/` foi lido, listado ou usado. Os números conhecidos de registros anteriores (BTC 1h 35.039 linhas; BTC 1d e ETH 1d 1.459; B3/FIIs 1.021 após extensão da janela) NÃO foram re-verificados aqui, por proibição expressa de acesso.

### Outros dados — `storage/raw/` e `storage/cache/`

- `storage/raw/coinbase/`: snapshots BTC e ETH (`*_2026-12-06.csv` e `*_latest.csv`).
- `storage/raw/yahoo/`: snapshots PETR4.SA, VALE3.SA, HGLG11.SA, MXRF11.SA (2026-12-06 e latest).
- `storage/cache/`: 6 arquivos CSV + 6 manifestos `.meta.json` (cache TTL 900 s).
- `storage/` total: 6,0 MB.

## 4. Inventário de documentos

### `docs/` — 15 documentos (216 KB)

| Documento | Linhas | Sobre |
|---|---|---|
| `ARQUITETURA_NUCLEO_INTELIGENCIA.md` | 187 | Proposta do Atlas para o Núcleo de Inteligência (aprendizado contínuo) — aprovada pelo Kaua em 06/12/2026 |
| `AUDITORIA_DIAGNOSTICO_REGIME.md` | 185 | Auditoria metodológica do diagnóstico de frequência e regime |
| `DIAGNOSTICO_MACD_BTC1H.md` | 178 | Diagnóstico do BTC 1h MACD (investigação pós-EXP-1) |
| `DIAGNOSTICO_REGIME.md` | 181 | Diagnóstico de frequência de sinais e regime |
| `DIAGNOSTICO_REGIME_PRE_REGISTRO.md` | 112 | Pré-registro do diagnóstico de frequência e regime (antes de qualquer análise) |
| `EXP0_RELATORIO.md` | 443 | Relatório de validação do motor (EXP-0), incluindo §12 de correções pós-auditoria |
| `EXP2_RELATORIO.md` | 109 | Relatório da EXP-2: TrendRSI-Breakout V2 descartada |
| `HIPOTESE_VARIANTE_TRENDRSI_BREAKOUT.md` | 225 | Hipótese experimental pré-registrada da EXP-2 |
| `PACOTE_AUDITORIA_LOIDE_EXP0.md` | 178 | Pacote de auditoria da EXP-0 preparado para o Loide |
| `PLANO_EXPERIMENTOS.md` | 850 | Plano corrigido de experimentos (§2.2: 24 meses dev + 12 meses holdout + 250 warm-up; §7–§9 histórico completo) |
| `PROPOSTA_PROXIMA_FASE.md` | 155 | Proposta de próxima fase (pausa e revisão do plano) |
| `REAVALIACAO_ESTRATEGIAS.md` | 166 | Reavaliação das estratégias no histórico de 2 anos |
| `REAVALIACAO_LAB_4Y.md` | 181 | Reavaliação lab da EXP-1, passo 5 (só desenvolvimento, 4 anos) |
| `RELATORIO_ATLAS_AUDITORIA_LOIDE.md` | 107 | Relatório para o Atlas sobre a auditoria parcial do Loide |
| `RESUMO_TECNICO.md` | 334 | Resumo técnico do projeto (para integração do Loide) |

### `storage/reports/` — 5 snapshots JSON

| Arquivo | Tamanho | Sobre |
|---|---|---|
| `reevaluation_2026-12-06.json` | 135.776 bytes | Snapshot da reavaliação de 2 anos (referência legacy; métricas diárias de cripto com ppy=252, subestimadas — preservado, não regenerado) |
| `reevaluation_lab_4y_2026-12-06.json` | 108.453 bytes | Resultados da EXP-1, passo 5 (só desenvolvimento) |
| `diagnostico_macd_btc1h_2026-12-06.json` | 73.066 bytes | Dados do diagnóstico do BTC 1h MACD |
| `diagnostico_regime_2026-12-06.json` | 10.875 bytes | Dados do diagnóstico de frequência e regime |
| `exp2_2026-12-06.json` | 26.404 bytes | Resultados da EXP-2 (variante descartada) |

## 5. Pendências conhecidas

1. **Etapa 5 (risk) sem aprovação formal.** Implementada (166 → 245 → 293 testes, demo com risco −55,57%, DD 58,43%), mas o Atlas nunca se pronunciou explicitamente sobre ela. Uso do módulo risk em avaliações depende dessa decisão.
2. **Experimento de 90% não identificado.** Não existe nos registros da Debi nenhum experimento com 90% de acerto (Analisador BTC: 54% em 30 dias; ORION: 100% só com 1–2 trades). O Atlas consultou o histórico disponível e não conseguiu identificar ativo, estratégia, timeframe, período ou contagem de trades. Registrado como pendente; não inventar os dados.
3. **Documento do Loide para o Atlas pendente.** O uso gratuito do Loide acabou em 06/12/2026 antes de gerar o documento; a conversa ficou pausada (retorno previsto às 17:40 de 06/12/2026). O veredito em texto já foi entregue e levado ao Atlas; o documento formal continua pendente.
4. **Holdout fechado.** O holdout de 4 anos (últimos 12 meses) continua fechado por ordem expressa do Atlas. Nenhuma estratégia foi aprovada para validação final. O holdout antigo (05/12/2025–04/12/2026) está parcialmente contaminado e serve só para diagnóstico.
5. **Nenhuma estratégia aprovada para gerar sinais.** EXP-1 encerrada sem estratégia aprovada; EXP-2 descartada; BTC 1h MACD segue em INVESTIGAR (sem vantagem demonstrada); BTC 1h TrendRSI descartado; demais combinações sem evidência.
6. **Plano original do Loide nunca chegou a este chat.** A metodologia foi reconstruída a partir do trabalho do ORION e corrigida; eventuais itens além da reconstrução são desconhecidos.
7. **Correção pendente de decisão (warm-up):** a normalização da prova de warm-up no código usa magnitude máxima com piso 1,0, não amplitude como os documentos diziam — a conclusão (< 1e-6 com warm-up 200) vale sob ambas, mas a mudança no código aguarda o Atlas.
8. **Solicitações do Loide sem ação:** git log do primeiro commit de `legacy_check.py` (impossível — **não existe repositório git em `~/workspace/orion`**, verificado nesta auditoria; só existe `.gitignore`); decomposição do demo de risco (sizing vs stops) e timing de equity do demo — escopo da Etapa 5, não da EXP-0.
9. **Snapshot de 2 anos com ppy=252 para cripto diário.** O JSON preservado subestima CAGR/Sharpe/Sortino de BTC 1d e ETH 1d (~20%); a tabela ASSETS já usa 365, mas o snapshot não foi regenerado (preservado como referência legacy).
10. **Módulos core, dashboard e reports são placeholders.** Não existe núcleo de inteligência, painel Streamlit nem gerador de relatórios — é exatamente o que as Fases 1–7 vão construir.
11. **Analisador BTC v1 (artefato separado):** pendências menores sem resposta — registrar a operação hipotética de 05/12 (VENDER, −3,19%) no log de trades ou deixá-la só no backtest; oferta de briefing matinal sem resposta; correção cosmética v1.1 (rótulos de datas cortados, formulário baixo) sem aprovação.

## 6. Conclusão

**O que está pronto para receber o núcleo:**

- **Motor validado:** 293/293 testes, legacy 14/14 (210 checagens), warm-up 1e-6 comprovado, R1 e bootstrap com regras corrigidas e documentadas.
- **Dados coletados:** 7 séries de 2 anos verificadas (17.519 linhas de BTC 1h; 729 de BTC/ETH 1d; 496–498 de B3/FIIs) e histórico de 4 anos presente (não inspecionado).
- **Estratégias preservadas e classificadas:** v1 TrendRSI (descartada), MACD v1 (em investigação), V2 Breakout (descartada) — todas intactas, com resultados reproduzíveis.
- **Metodologia documentada:** plano de experimentos corrigido, pré-registros, auditorias e relatórios completos em `docs/`.
- **Infraestrutura de coleta:** Coinbase, Yahoo e Brapi (token conectado via cofre seguro) com cache, retry e validação.

**O que falta:**

- **O núcleo em si:** `core/` é um placeholder de 1 linha. Memória central, biblioteca de estratégias, motor de aprendizado, laboratório de validação, seletor inteligente e governança ainda não existem.
- **Aprovações:** Etapa 5 (risk) sem decisão; nenhuma estratégia validada para sinais; holdout fechado; Fase 1 do núcleo não autorizada até a revisão desta auditoria pelo Atlas junto com o Kaua.
- **Itens externos pendentes:** documento formal do Loide para o Atlas; identificação do experimento de 90%.
- **Painel e relatórios:** `dashboard/` e `reports/` são placeholders; o acompanhamento hoje é feito por documentos Markdown e JSON.

**Veredito da Fase 0:** o ORION atual é um motor de análise sólido e auditado, com dados e resultados preservados — uma base confiável para construir o Núcleo de Inteligência por cima, via adaptadores, sem modificar o que já existe. Nada impede a Fase 1 do ponto de vista técnico; o que falta é a revisão desta auditoria pelo Atlas junto com o Kaua e a autorização formal da Fase 1.
