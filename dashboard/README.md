# Central de Controle Visual do ORION

Painel web local, **somente leitura**, da Central de Controle Visual do
ORION. Nenhuma ação no painel executa operações, escreve no banco ou
altera qualquer arquivo do projeto.

## Como iniciar

```bash
./dashboard/run.sh
```

Ou manualmente, a partir da raiz do repo:

```bash
.venv/bin/streamlit run dashboard/app.py --server.port 8501 --server.address localhost
```

Endereço: **http://localhost:8501**

## O que o painel faz

- **Módulo A — Visão Geral** (`dashboard/app.py`): estado geral do
  sistema, estado dos módulos, ativos monitorados, integridade do banco,
  última atualização, experimentos em andamento e alertas importantes
  (B5, E1, auditoria de consolidação).
- **Módulos B–G** (páginas em `dashboard/pages/`): Mercado,
  Inteligência e Sinais, Estratégias, Aprendizado, Gestão de Risco e
  Auditoria — todos implementados e testados.

## Somente leitura — garantias

- O SQLite é aberto **sempre por URI em `mode=ro`**
  (`sqlite3.connect('file:...?mode=ro', uri=True)`); apenas `SELECT`s.
  Nenhuma escrita, nenhuma tabela criada, nenhum `journal_mode`.
- Se o banco estiver ausente ou uma tabela vazia, as funções retornam
  `None`/vazio e a página mostra **"Dados indisponíveis"** — nunca é
  inventado dado.
- O holdout (`storage/history_4y/`) está **excluído**: os globs de mercado
  miram somente `storage/history/` (2 anos).
- Nenhum commit é feito pelo painel.

## Fontes de dados

- Banco SQLite: `storage/memory/orion_memory.sqlite` (17 tabelas,
  21.927 linhas; modo somente leitura).
- Séries de mercado: `storage/history/` — brapi (PETR4, VALE3 1d),
  coinbase (BTC 1h e 1d, ETH 1d), yahoo (HGLG11, MXRF11 1d).
- Relatórios: `storage/reports/`.
- Auditoria: `docs/AUDITORIA_CONSOLIDACAO_ORION.md` (10/12/2026) —
  112 problemas, 52 decisões pendentes; valores fixos no código porque o
  documento é estático.
- Testes: 580 testes, 0 falhas (verificação independente, auditoria
  10/12/2026).

## Camada de dados — `dashboard/data_access.py`

API usada por todas as páginas (outros construtores: usem estas funções,
não escrevam queries próprias):

| Função | Retorno |
|---|---|
| `get_overview()` | dict com integridade, tabelas/linhas, checkpoint, última atualização, contagens e estado do seletor |
| `get_module_status()` | lista de `{name, status, detail}`; status em `operacional`, `parado`, `não implementado`, `não operacional` |
| `get_experiments()` | lista de experimentos + avaliações + hipótese e veredito |
| `get_strategies()` | lista de `{name, status, trades, win_rate, ev, ci_low, ci_high, pf, r1_p, detail}`; nenhuma aprovada; ICs só quando existem no banco |
| `get_learnings()` | lista de learnings (`learning_id, title, statement, confidence, created_at`) |
| `get_hypotheses()` | lista de hipóteses + estado atual |
| `get_trades(limit=100)` | lista de trades mais recentes |
| `get_market_assets()` | lista de `{symbol, source, timeframe, rows, period_start, period_end, file}` por glob em `storage/history/` |
| `get_market_series(symbol, timeframe)` | DataFrame OHLCV com índice datetime, ou `None` |
| `get_audit_summary()` | dict fixo da auditoria (112 / 12 / 73 / 27, 52 decisões, B5 14, E1 aberto) |
| `get_test_status()` | dict fixo `{tests: 580, failures: 0, ...}` |
| `get_git_log(n=15)` | lista de `{sha, message, date}` via `git log` |
| `get_reports()` | lista de `{name, path, size_kb}` de `storage/reports/` |
| `clear_cache()` | invalida o cache TTL (60 s) de todas as funções |

### Como importar

A partir da raiz do repo (o modo usado pelo `run.sh` e pelo Streamlit):

```python
from dashboard import data_access
# ou
import dashboard.data_access
```

Não há conflito com o pacote `data/` do repo: o módulo se chama
`dashboard.data_access`. Dentro de `dashboard/app.py` a raiz do repo é
inserida em `sys.path` antes do import, para o painel funcionar mesmo
quando o Streamlit é iniciado de outro diretório.

## Tema

Tema escuro em `.streamlit/config.toml`: base escura, turquesa `#2dd4bf`,
fundo azul-marinho `#0a1628`, verde-petróleo `#0f2a33`, texto `#e6f1f1`,
porta 8501, `localhost`.
