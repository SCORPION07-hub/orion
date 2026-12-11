# Central de Controle Visual do ORION

Painel web local da Central de Controle Visual do ORION. As páginas
clássicas (Visão Geral e Módulos B–G) são **somente leitura**. A página
**Sistema Integrado** (Fase 6) é conectada ao pacote `sistema/` em modo
**simulação**: ela registra decisões de simulação e simulações
rotuladas no registry do sistema (`storage/sistema/`), mas **nenhuma
página executa ordens, fala com corretora ou usa dinheiro real**.
Rentabilidade **não comprovada** (Fase 5 encerrada INCONCLUSIVA) — o
aviso fica visível permanentemente na página do sistema.

## Como abrir no seu computador

Pré-requisito: Python 3.12 (versão do ambiente do projeto) e o código
do repositório clonado/baixado. Na raiz do repositório:

Linux/macOS:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/streamlit run dashboard/app.py --server.port 8501 --server.address localhost
```

Windows (PowerShell):

```powershell
py -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\streamlit run dashboard/app.py --server.port 8501 --server.address localhost
```

O `requirements.txt` já traz as versões pinadas exatas
(`streamlit==1.68.0`, `plotly==7.2.0`, `pyarrow==25.0.1`,
`numpy==1.26.4`, `pandas==2.1.4`, `requests==2.31.0`) — não instale
versões soltas. O pin do pyarrow é necessário: a 26.x exige NumPy ≥ 2
e quebra as tabelas (`st.dataframe`/`st.table`) com o
`numpy==1.26.4` do projeto; a 25.0.1 é a mais nova compatível.
Depois abra no navegador: **http://localhost:8501** e escolha a página
no menu lateral (a do sistema é **Sistema Integrado**). Para parar,
volte ao terminal e aperte **Ctrl+C**. Atalho no Linux/macOS, se o
`.venv` já existir: `./dashboard/run.sh`.


## O que o painel faz

- **Módulo A — Visão Geral** (`dashboard/app.py`): estado geral do
  sistema, estado dos módulos, ativos monitorados, integridade do banco,
  última atualização, experimentos em andamento e alertas importantes
  (B5, E1, auditoria de consolidação).
- **Módulos B–G** (páginas em `dashboard/pages/`): Mercado,
  Inteligência e Sinais, Estratégias, Aprendizado, Gestão de Risco e
  Auditoria — todos implementados e testados.
- **Sistema Integrado** (`dashboard/pages/9_Sistema_Integrado.py`,
  Fase 6): painel conectado ao sistema real de simulação — ver seção
  própria abaixo.

## Sistema Integrado (Fase 6) — como usar

Fonte de dados: `sistema.estado.snapshot_estado()` (somente leitura;
o snapshot **não** busca rede — o mercado exibido é o da última
decisão registrada). A transformação para exibição fica em
`dashboard/sistema_view.py` (funções puras testáveis sem Streamlit);
a página só renderiza. Cada bloco mostra o **rótulo de origem**
(mercado atual / simulação / histórico / sintético / fixture) e dado
ausente aparece como **"indisponível"** — nunca número inventado.

Seções, na ordem da página:

1. **Ações (simulação apenas)** — os únicos botões que escrevem algo,
   e só no registry do sistema (`storage/sistema/`):
   - *Atualizar análise (mercado atual)*: busca candles M1 reais
     assentados da Coinbase (API pública, sem chave), roda o monitor
     de saúde e o motor CALL/PUT/AGUARDAR e **registra a decisão de
     simulação**. Se o relógio do computador estiver fora do limite
     de 1 s (ou desconhecido), o monitor fica inseguro e a decisão
     sai **AGUARDAR** com o alerta na tela — corrija o relógio do
     sistema operacional; o painel não contorna o bloqueio.
   - *Executar simulação sintética rotulada*: roda a simulação em
     grade sobre série sintética (seed e nº de candles ajustáveis) e
     mostra as métricas. É encanamento rotulado, **não** evidência de
     mercado nem de rentabilidade. Cada execução é registrada de novo
     (registry append-only).
   - *Executar simulação com fixture rotulada*: idem, com arquivo
     CSV/JSON informado no campo (colunas `ts,open,high,low,close,
     volume`).
   - *Verificar integridade*: confere a cadeia de hashes dos
     registries principal e de simulação (somente leitura).
   - *Backup do registry*: grava cópia com manifesto SHA-256 em
     `storage/sistema_backups/<data-hora UTC>/`.
2. **Visão geral** — estado, módulos/fontes, última atualização,
   alertas ativos (incl. relógio) e integridade.
3. **Mercado** — ativo, preço de referência (da fonte; não é preço de
   corretora), gráfico de candles Plotly com os candles reais da
   última decisão, timeframe, tendência/regime, volatilidade,
   indicadores, qualidade e idade dos dados.
4. **Inteligência e decisões** — CALL/PUT/AGUARDAR em destaque,
   sinais por estratégia, probabilidade com intervalo de incerteza,
   `n_eff` e se é calibrada (sem calibração o motor aguarda), EV,
   payout de cenário, bloqueios e justificativa.
5. **Desempenho** — histórico de decisões, simulações, acerto, EV,
   drawdown, por estratégia e por ativo/regime, `n`/`n_eff` (tudo de
   simulação rotulada).
6. **Operação e monitoramento** — logs do registry, erros críticos,
   memória do processo, serviços, última execução, falhas de conexão
   e reinicializações registradas.
7. **Fase 5 encerrada (histórico)** — veredito INCONCLUSIVA e resumo
   da Etapa A, somente leitura histórica, separados de simulação e
   de mercado atual.

Configuração opcional por variáveis de ambiente `ORION_*` (ex.:
`ORION_DATA_DIR`, `ORION_SYMBOL`, `ORION_PAYOUT`) — nenhuma chave é
aceita nem necessária. O holdout (`storage/history_4y/`) nunca é
lido pelo painel.

## Somente leitura — garantias (páginas clássicas)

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
