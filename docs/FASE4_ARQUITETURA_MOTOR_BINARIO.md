# FASE 4 — Arquitetura do Motor Binário

Autorização: Kauã, 11/12/2026 08:28 (prompt oficial de execução da Fase 4).
Branch `fase4-motor-binario` a partir de `02aa5a2` (encerramento da Fase 3).
Sem push, sem merge. Construído sobre as propostas V1/V2/V2.1/V2.2 e a
auditoria de ampliação; pesquisa em `docs/FASE4_PESQUISA_TECNICA.md`,
dados em `docs/FASE4_DADOS_M1.md`, hipóteses em `docs/FASE4_PRE_REGISTRO.md`
(registrado antes de qualquer experimento).

## Princípios inegociáveis

- Decisões: `CALL` / `PUT` / `AGUARDAR`. **AGUARDAR é o default**; qualquer
  bloqueio, dado inválido ou evidência insuficiente ⇒ AGUARDAR com motivo.
- Quatro preços sempre separados (referência entrada, corretora entrada/
  strike, referência expiração, corretora liquidação). Sem feed da
  corretora, preço da corretora = `None` (desconhecido), nunca igualado à
  referência; divergência entra como margem declarada no gate de EV.
- Payout por operação, nunca média. Equilíbrio `p* = 1/(1+q)` condicional;
  `p_all* = (1−e)/(1+q)` com empate reembolsado.
- CALL/PUT só se limite inferior do IC da probabilidade calibrada >
  `p* + margem` e nenhum bloqueio de qualidade/risco.
- Sem dinheiro real, sem execução automática, sem holdout, sem alteração
  autônoma de estratégia. O motor analisa, simula, registra e recomenda.
- Aprovação técnica ≠ rentabilidade. Sem evidência, a saída correta é
  AGUARDAR.

## Pacote `binary/` (stdlib; numpy só onde já usado)

| Módulo | Papel (A–J) |
|---|---|
| `types.py` | Contratos: `Candle`, `Decision`, `StrategySignal`, `ProbabilityEstimate`, `EVEstimate`, `DecisionResult`, `PriceObservation` (quatro preços) |
| `normalize.py` | A — ordenação, duplicados conflitantes, OHLC/NaN inválidos, lacunas |
| `quality.py` | B — bloqueia insuficiente/incompleto/atrasado/lacuna recente; `now` injetado |
| `context.py` | C — tendência/lateralização (efficiency ratio + EMA) e regime de volatilidade (ATR% causal) |
| `strategies.py` | D — hipóteses versionadas: Donchian 20, EMA9/21+RSI, Bollinger+RSI, ROC10; indicadores locais, warmup honesto, causal |
| `signals.py` | E — combinação por família de evidência (tendência conta uma vez; reversão separada); conflito neutraliza |
| `probability.py` | F — estimador empírico Beta(1,1) por estratégia/faixa/direção, IC Wilson sobre n_eff; sem treino ⇒ p≈0,5, IC largo, `calibrated=False` |
| `ev.py` | G — breakeven, EV/unidade, gate `ci_low > p* + margem_base + margem_divergência`; payout inválido bloqueia |
| `engine.py` | H — pipeline qualidade→contexto→estratégias→sinais→probabilidade→EV→risco→decisão, com motivos e bloqueios |
| `risk.py` | I — limites consultados obrigatoriamente pelo motor (sem caminho de contorno; não repete a limitação I-09); payout mínimo, staleness, volatilidade extrema, máx/dia, cooldown, perdas consecutivas em simulação |
| `registry.py` | J — JSONL append-only com hash-chain; resultado é registro separado referenciando a decisão (duplicado/conflitante recusado); `verify()` detecta adulteração interna, **não** truncamento de sufixo sem âncora externa |
| `stats.py` | Wilson, breakeven, n efetivo, Brier/calibração, Holm/Bonferroni, R1 circular e blocos-dia, binomial vs breakeven, ledger de valores-p append-only (hash-chain detecta adulteração interna, não truncamento de sufixo sem âncora externa) |
| `backtest.py` | Rotulagem causal (decisão no fechamento de t, entrada open t+1, expiração close em entrada+expiração), simulação com payout por operação, baselines |
| `validation.py` | Walk-forward expansível com purge=expiração e embargo, calibração só no treino, breakdown por regime, sensibilidade a payout, veredito honesto |

## Fluxo de decisão

```
candles M1 (referência) + payout + now + estado de risco
  → normalizar (A) → qualidade (B) ──bloqueio──┐
  → contexto (C) → estratégias (D) → sinais (E)│
  → probabilidade calibrada + IC (F)           │
  → EV e gate ci_low > p*+margem (G) ──falha───┤
  → risco (I) ──bloqueio───────────────────────┤
  → CALL/PUT somente sem bloqueios e com gate  │
  → AGUARDAR em qualquer outro caso ◄──────────┘
  → registro append-only (J), resultado posterior separado
```

## Validação científica

Pré-registro fechado: 2 ativos × 4 estratégias × 3 expirações = família
primária de 24 testes, Holm, baselines descritivos fora da família,
walk-forward 5 folds com purge/embargo, calibração só no treino, R1
circular primário, binomial com nulo `1/(1+payout)`, n efetivo por
não-sobreposição, piso n_eff 2.551 e margem 0,05 no veredito. Todo
valor-p agregado vai ao ledger `evidencias/fase4_pvalues.jsonl`.
Experimento: `scripts/fase4_experimento.py`; resultados em
`evidencias/fase4_experimento_resultados.json`.

Divergência registrada: a pesquisa técnica recomendou família primária
menor (m=4, BTC/15min primários). O pré-registro adotou a família de 24
com Holm — mais conservador para alegações — e foi registrado antes dos
experimentos; prevalece o pré-registro.

## Limitações conhecidas (honestas)

- Preço da corretora desconhecido: divergência referência×Olymp Trade,
  latência real, regras de liquidação e payout efetivo não medidos.
  Margem de divergência é parâmetro declarado, não medição.
- Dataset M1 de 45 dias é de engenharia/desenho; poder estatístico para
  EV pequeno exige anos (V2.2). Vereditos esperados: sem evidência.
- `calibrated=True` no estimador significa treino suficiente, não
  calibração comprovada fora da amostra (essa é medida no walk-forward).
- Limiares de força/margens/limites são hipóteses declaradas em
  parâmetros, não validados nem otimizados sobre o teste.
- R1 sobre a sequência de trades (espaçamento irregular), não sobre todos
  os candles — limitação declarada nos relatórios.
- Bootstrap spot com cobertura 0,868 (I-69) não é usado como IC calibrado
  aqui; ICs são Wilson sobre n efetivo, também aproximação declarada.
