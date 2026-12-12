# ORION — Analista Financeiro Inteligente

ORION é um analista financeiro em Python. Ele **só analisa** — não executa
operações financeiras nem movimenta dinheiro. Apresenta sinais fundamentados
para o usuário decidir, e sabe ficar de fora quando não há vantagem.

Mercados: criptomoedas, ações da B3 e FIIs.

## Objetivo atual

**Vantagem estatística sustentável, com risco controlado e resultados
verificáveis** — medida por backtest, walk-forward, R1 e bootstrap, com
custos e slippage. Não é uma meta de taxa de acerto: nenhuma porcentagem
(80%, 90%, 100%) é prometida nem tratada como meta.

**Veredito científico (11/12/2026):** o ORION ainda **não demonstra
vantagem estatística** — o seletor decide `ficar_de_fora` em 7/7
recomendações (BTC 1h/1d, ETH 1d, PETR4, VALE3, HGLG11, MXRF11 1d).
O motor é íntegro e detectaria vantagem se existisse (os testes provam
aprovação com célula sintética que passa em todos os critérios).
Detalhes em `docs/FASE3_REAUDITORIA_FINAL_2.md`.

## Estado do projeto (11/12/2026)

- **Fase 3 concluída (11/12/2026):** inventário de 120 linhas
  (`docs/FASE3_INVENTARIO_CONSOLIDADO.md`) — 119 corrigidos, I-33 corrigido
  em código (execução literal pendente de dados forward, decisão D-X26),
  I-38 fora de escopo decidido; 0 defeitos conhecidos pendentes. A 2ª
  re-auditoria independente não encontrou mascaramento
  (`docs/FASE3_REAUDITORIA_FINAL_2.md`). As decisões P-01–P-52 e
  D-X1–D-X29 foram tomadas pela Debi sob autorização geral do Kauã e
  aguardam revisão do Atlas.
- **Fase 4 concluída (engenharia):** motor binário construído
  (`binary/`); rentabilidade não demonstrada.
- **Fase 5 encerrada INCONCLUSIVA (11/12/2026):** validação
  prospectiva encerrada administrativamente; vantagem não comprovada.
- **Fase 6 concluída (engenharia/simulação):** sistema integrado
  (`sistema/`) + painel conectado; pronto para simulação, sem
  operação real.
- Núcleo de inteligência: memória central SQLite append-only com cadeia de
  hashes (`core/memory.py`), contratos imutáveis (`core/contracts.py`),
  governança por aprovações (`core/governance.py`), biblioteca de estratégias
  (`core/library.py`), laboratório, seletor, motor de aprendizado, monitor e
  evolução (`learning/`).
- Dados: Coinbase (cripto), Brapi (B3/FIIs, com token) e Yahoo (fallback).
  O holdout `storage/history_4y/` é **fechado** — nenhuma leitura sem
  `HoldoutSession`.
- Painel visual: Streamlit + Plotly em `dashboard/`, acesso em
  `localhost:8501`. Páginas clássicas somente leitura; página
  Sistema Integrado registra decisões de simulação. Num clone limpo
  (sem `storage/` local, fora do Git por segurança) as páginas
  clássicas explicam a ausência de dados e oferecem demonstração
  sintética rotulada — ver `dashboard/README.md`.

## Fase 6 — Sistema integrado em simulação (11/12/2026)

A Fase 6 integrou o fluxo completo **fonte de dados → validação →
contexto/regime → estratégias → probabilidade → expectativa → risco →
decisão CALL/PUT/AGUARDAR → registro → monitoramento → painel**, no novo
pacote `sistema/` reusando o motor `binary/` como está, e conectou o
painel a ele (página **Sistema Integrado**). É **somente simulação**:
sem dinheiro real, sem ordens, sem corretora, holdout intocado e Fase 5
encerrada **INCONCLUSIVA** somente leitura histórica.

> **Sistema funcional ≠ estratégia lucrativa.** Rentabilidade **não**
> está comprovada e o estimador de probabilidade não é calibrado — por
> isso o motor responde **AGUARDAR**. Nenhum número de simulação é
> promessa de lucro.

Comandos principais (na raiz, após instalar o `requirements.txt`):

```bash
.venv/bin/python -m sistema status      # snapshot somente leitura
.venv/bin/python -m sistema analisar    # mercado atual (Coinbase), registra a decisão
.venv/bin/python -m sistema simular --fonte sintetico --seed 42 --n 1500
.venv/bin/python -m sistema verificar   # integridade do registro
.venv/bin/streamlit run dashboard/app.py --server.port 8501 --server.address localhost
```

Arquitetura real: [`docs/FASE6_ARQUITETURA.md`](docs/FASE6_ARQUITETURA.md).
Relatório final consolidado (testes, ponta a ponta, recuperação,
desempenho, critérios): [`docs/FASE6_RELATORIO_FINAL.md`](docs/FASE6_RELATORIO_FINAL.md).
Uso do painel: [`dashboard/README.md`](dashboard/README.md).

## Como rodar

Ambiente canônico: o `python3` do sistema (Python 3.12.3, numpy 1.26.4,
pandas 2.1.4 — pinados em `requirements.txt`). O `.venv/` está sincronizado
com os mesmos pins; os testes rodam nos dois intérpretes.

```bash
cd orion
python3 -m unittest discover -s tests
```

Suíte completa na Fase 3: **1.128 testes, OK** (relatório em
`docs/FASE3_RELATORIO_TESTES_FINAL.md`). Com a Fase 6: **1.306 testes,
OK** em 353,6 s no `.venv` (11/12/2026; ver `docs/FASE6_RELATORIO_FINAL.md`).

Para o painel (Streamlit):

```bash
.venv/bin/streamlit run dashboard/app.py
```

## Estrutura

```
orion/
  config/       # configurações gerais e lista de ativos (sem segredos)
  core/         # núcleo inteligente: contratos, memória, governança, biblioteca
  data/         # coleta, cache e armazenamento (Coinbase, Brapi, Yahoo)
  indicators/   # RSI, MACD, médias móveis, volume
  strategies/   # estratégias e backtesting
  learning/     # laboratório, seletor, motor, monitor, evolução
  risk/         # gerenciamento de risco
  sistema/      # Fase 6: sistema integrado de análise/simulação + CLI
  dashboard/    # painel Streamlit (clássicas somente leitura; Sistema Integrado em simulação)
  reports/      # relatórios
  scripts/      # scripts de operação (one-shots executados vivem em scripts/arquivo/)
  tests/        # testes (unittest, stdlib)
  docs/         # desenho, decisões, auditorias e relatórios
  evidencias/   # logs de suíte e JSONs de carga (versionados deliberadamente)
  storage/      # dados locais (fora do git, exceto storage/forward/)
```

## Histórico breve

- **Etapa 1 — Preparação (06/12/2026):** estrutura inicial, sem indicadores,
  estratégias, backtesting nem coleta de dados.
- **Etapa 2 — Coleta de dados (06/12/2026):** Coinbase 1h (BTC/ETH), Yahoo
  (B3/FIIs) → Brapi (fallback diário); cache de 15 minutos em `storage/cache/`;
  padronização `timestamp UTC, symbol, open, high, low, close, volume, source`.
  Limitações verificadas: Yahoo instável (429) e volume zero na última vela;
  Brapi sem token só libera PETR4, MGLU3, VALE3 e ITUB4.
- **Etapa 3 — Indicadores (06/12/2026):** EMA 9/21, RSI 14 de Wilder,
  MACD 12/26/9, SMA 20 de volume, volume_ratio, OBV e VWAP; validação
  (mínimo 35 linhas) e `compute_all(df)` com 11 colunas de indicadores.
- **Etapa 4 — Estratégias (06/12/2026):** TrendRSI e MACD com backtesting
  long-only, sem alavancagem e sem short. Conclusão honesta da época:
  nenhuma estratégia chegou perto de 80% de acerto na amostra (1–4 trades,
  out-of-sample instável) — a meta de 80%/90% foi abandonada como objetivo
  e substituída por vantagem estatística sustentável (ver acima).
- **Fase 2 — Núcleo de inteligência (07–08/12/2026):** memória append-only,
  contratos, governança e biblioteca de estratégias.
- **Fase 3 — Correção (10–11/12/2026, concluída):** auditoria de
  consolidação (112 problemas) + inventário de 120 linhas; correção por
  ondas com testes, sem holdout, sem dinheiro real e sem execução
  automática. Resultado: 119/120 corrigidos + I-33 em código + I-38 fora
  de escopo; suíte de 1.128 testes OK; veredito científico inalterado
  (sem vantagem demonstrada, 7/7 `ficar_de_fora`).

## Regras do projeto

- Python, ferramentas gratuitas e open source.
- Sem Binance API e sem CCXT.
- Sem serviços pagos sem autorização.
- Segredos só em `.env` (nunca commitado). Use `.env.example` como modelo.
- Sem dinheiro real, sem corretoras, sem ordens, sem execução automática.
- Holdout fechado: nenhuma leitura de `storage/history_4y/` sem sessão.
- Nenhuma mudança silenciosa de critério; nenhuma evidência inventada.
- Preferir ficar de fora a operar sem vantagem.
