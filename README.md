# ORION — Analista Financeiro Inteligente

ORION é um analista financeiro em Python. Ele **só analisa** — não executa
operações financeiras nem movimenta dinheiro. Apresenta sinais fundamentados
para o usuário decidir.

Mercados: criptomoedas, ações da B3 e FIIs.

## Fase 1 — Preparação do ambiente e estrutura inicial (concluída)

Esta etapa cria **somente** a preparação e a estrutura. Não inclui indicadores,
estratégias, backtesting nem coleta de dados — isso fica para etapas próprias.

## Etapa 2 — Coleta de dados (concluída)

Só coleta. Sem indicadores, sem estratégias, sem alterar o Analisador BTC v1.

- Cripto: Coinbase Exchange API pública (`BTC-USD`, `ETH-USD`, candles 1h)
- B3 / FIIs: Yahoo Finance (primária, 1h) → Brapi (fallback, diário)
- Cache de 15 minutos em `storage/cache/`, TTL 900s
- Padronização: `timestamp UTC, symbol, open, high, low, close, volume, source`
- Tratamento de erros: retry com backoff, 429 → `RateLimited`,
  5xx/rede → `SourceUnavailable`, símbolo inválido → `InvalidSymbol`
- Armazenamento local: `storage/raw/<fonte>/<SIMBOLO>_latest.csv`
- Testes: 25 no total (7 de estrutura + 18 de dados), todos com mock + verificação ao vivo

Limitações verificadas em 06/12/2026:
- Yahoo é instável: retornou 429 em 05/12 e em `query2` em 06/12; `query1` funcionou.
- Volume do Yahoo na última vela horária veio 0 — dado incompleto de fechamento.
- Stooq foi descartado: exige verificação por JavaScript e não devolve CSV via requests.
- Brapi sem token só libera PETR4, MGLU3, VALE3 e ITUB4; FIIs precisam de token grátis (`BRAPI_TOKEN` no `.env`).
- B3/FIIs com dados até 04/12 (sexta) — 06/12 é domingo, mercado fechado.

## Etapa 3 — Indicadores técnicos (concluída)

Só indicadores. Sem estratégias, sem sinais de compra/venda, sem alterar o Analisador BTC v1.

- EMA 9 e EMA 21 (`indicators/trend.py`, `ewm(span, adjust=False)`)
- RSI 14 de Wilder (`indicators/momentum.py`)
- MACD 12/26/9 (`indicators/trend.py`)
- Volume: SMA 20, volume_ratio, OBV e VWAP (`indicators/volume.py`)
- Validação (`indicators/validation.py`, mínimo 35 linhas): rejeita dados
  insuficientes, coluna ausente, NaN no close, timestamps duplicados/fora
  de ordem, símbolos ou fontes misturados. Volume zero vira aviso
  `volume_zero` + coluna `volume_zero`, nunca é tratado como válido.
- `compute_all(df)` preserva `timestamp`, `symbol` e `source` e devolve
  o DataFrame original + 11 colunas de indicadores. Sem coluna de sinal.
- Testes: 53 no total (25 anteriores + 28 de indicadores), todos passaram.

Verificação ao vivo em 06/12 (dados reais armazenados na Etapa 2):
- BTC (Coinbase, 100 linhas): EMA9 45.851,88 / EMA21 45.096,37 / RSI 64,7 / MACD 523,79
- PETR4 (Yahoo, 36 linhas): EMA9 41,57 / EMA21 41,56 / RSI 53,6 / MACD -0,02 — aviso: 2 linhas com volume 0
- HGLG11 (Yahoo, 36 linhas): EMA9 142,68 / EMA21 143,13 / RSI 38,5 / MACD -0,62 — aviso: 3 linhas com volume 0

Limitação encontrada (cobertura de FIIs):
- Brapi com `range=5d` devolve só 4 linhas diárias — insuficiente para
  RSI/MACD (mínimo 35). O `compute_all` rejeita corretamente.
  Para resolver, será preciso ampliar o range da Brapi (ex.: 6 meses)
  e/ou usar token grátis para FIIs — isso é ajuste de dados, fora do
  escopo da Etapa 3, proposto para a próxima revisão.

## Etapa 4 — Estratégias de análise (concluída)

Só estratégias e backtesting. Sinais são só análise, nada é executado.
Sem alterar o Analisador BTC v1. Sem módulo de risco completo.

- `strategies/base.py`: sinal BUY / SELL / WAIT, sem lookahead.
- `strategies/trend_rsi.py`: BUY se EMA9 > EMA21 e 30 < RSI14 < 70 e
  volume_ratio >= 0,5; SELL se EMA9 < EMA21; senão WAIT.
- `strategies/macd.py`: BUY no cruzamento do MACD para cima do sinal
  com MACD > 0; SELL no cruzamento para baixo com MACD < 0.
- `strategies/backtest.py`: long-only, sem alavancagem e sem short.
  Sinal na linha i executa no close da linha i+1. Métricas: retorno,
  nº de trades, taxa de acerto, drawdown máximo, capital final e
  buy-and-hold. Validação 70/30 cronológica (in-sample / out-of-sample).
- Testes: 68 no total (53 anteriores + 15 de estratégias), todos passaram.
  Correção feita: o pandas truncava membros str-Enum em Series — sinais
  agora usam strings simples ("BUY"/"SELL"/"WAIT").

Verificação ao vivo em 06/12 (capital inicial US$ 10.000 / R$ 10.000):
- BTC 300h Coinbase, TrendRSI: 4 trades, 25% acerto, +1,45%, DD 4,71%,
  vs buy-and-hold -22,98%. MACD: 1 trade, 0%, -4,71%.
- PETR4 6 meses diário Yahoo, TrendRSI: 1 trade, +15,89% no total,
  mas in-sample +33,62% e out-of-sample -19,05% — divergência forte.
  MACD: 2 trades, -11,71%, DD 32,05%.
- HGLG11 6 meses, TrendRSI: 2 trades, 50%, +1,00%, DD 7,93%.
  MXRF11: 2 trades, 0%, -5,56%.
- Último sinal: BTC WAIT, PETR4 SELL, HGLG11 SELL, MXRF11 SELL.

Conclusão honesta: nenhuma estratégia chega perto de 80% de acerto
nesta amostra — pouquíssimos trades (1–4) e out-of-sample instável.
Meta de 80%/90% continua experimental, não atingida.

## Como rodar (VS Code, na sua máquina)

```bash
cd orion
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python -m unittest discover -s tests -v
```

## Estrutura

```
orion/
  config/       # configurações gerais e lista de ativos (sem segredos)
  core/         # núcleo inteligente (futuro)
  data/         # coleta e armazenamento (etapa própria, futura)
  indicators/   # RSI, MACD, médias móveis (futuro)
  strategies/   # estratégias e backtesting (futuro)
  risk/         # risco e retorno (futuro)
  dashboard/    # painel Streamlit (futuro)
  reports/      # relatórios (futuro)
  tests/        # testes
```

## Regras do projeto

- Python, ferramentas gratuitas e open source.
- Sem Binance API e sem CCXT.
- Sem serviços pagos sem autorização.
- Segredos só em `.env` (nunca commitado). Use `.env.example` como modelo.
- Meta experimental: 80% e depois 90% de precisão, medida por backtest
  e validação fora da amostra. Nenhuma porcentagem é garantida.
