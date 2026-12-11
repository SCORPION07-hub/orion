# Fase 1 — Desenho técnico do Núcleo de Inteligência (ORION)

**Data:** 06/12/2026
**Autor:** Debi
**Estado:** DESENHO APENAS — aprovado pelo Kaua em 06/12/2026 ("comece").
Nenhum módulo foi implementado, nenhum código do núcleo foi criado,
nenhuma estratégia foi alterada, nenhum backtest ou experimento novo
foi executado, o holdout não foi aberto e o módulo `risk` não foi
ativado. A Fase 2 só começa com nova autorização expressa do Kaua.

**Revisão (06/12/2026):** 6 correções do Atlas aplicadas — (1) estado de
estratégia derivado exclusivamente do log `strategy_states`, sem campo
mutável (§3.4, §4.2); (2) encadeamento de hashes + checkpoints externos
(§3.4, §3.6); (3) contratos C8–C14 definidos e mapeamento tabelas ↔
contratos (§2.9–§2.15, §3.5); (4) imutabilidade real dos contratos —
tuplas + `FrozenDict` (§2); (5) política de backup e restauração (§3.6);
(6) taxonomia de escopos e não-transitividade das aprovações (§1.4,
§2.7). Nenhuma decisão D1–D10 foi alterada, salvo D3 e D4, ajustadas
pelas correções 4 e 2.

**Segunda revisão (06/12/2026):** 6 novas pendências do Atlas
resolvidas — (1) hash inclui TODOS os campos persistidos com
significado histórico, inclusive `created_at` (§3.4, D4); (2)
procedimento de atualização do checkpoint definido: `memory.checkpoint()`
após cada lote de laboratório e ao fim de cada fase, sob bloqueio de
escrita, com o `integrity_report_id` que verificou aquela ponta
(§3.4); (3) cada backup é vinculado ao checkpoint vigente no momento
do snapshot, e a restauração verifica o backup contra o SEU
checkpoint, não contra o mais recente (§3.6); (4) estado de hipótese
derivado exclusivamente do log `hypothesis_states` (contrato C15),
mesmo padrão das estratégias (§2.5, §3.2, §3.3, §3.5, §8.3);
(5) escopos coerentes: `nova_versao` cobre o registro inicial
(versão + primeiro evento de estado) atomicamente; transições
posteriores usam `mudanca_estado_estrategia` (§2.7, §4.4); (6) âncora
externa independente: checkpoints espelhados fora do repositório
e publicados nos relatórios de fase (§3.4). Nenhuma decisão D1–D10
foi alterada, salvo D4, ajustada pelas pendências 1, 2 e 6.

**Terceira revisão (06/12/2026):** 4 novos pontos do Atlas
resolvidos — (1) correção estatística coerente: Bonferroni/Holm
aplicados aos valores-p binomiais E aos valores-p R1, com p
ajustado < 0,05 como critério de aprovação; bootstrap com IC
90% fixo para aprovação e IC ajustado por m como sensibilidade
(§4.3, §5.7); (2) chave de ordenação explícita da cadeia —
`seq` monotônico por tabela, atribuído na transação de append e
incluído no hash, com violação de ordenação definida como falha
de integridade (§3.4); (3) recuperação de checkpoint parcial —
operação em etapas com estado registrado, espelho escrito antes
do manifesto, espelho prevalece em divergência, commit pendente
não bloqueia a memória (§3.4, §3.6); (4) exemplos corrigidos
para period="4y" — 2 anos não bastam para 24 meses de
desenvolvimento + 12 meses de holdout + 250 candles de
warm-up (§2.1, §2.8, §5.4, §8.1). Nenhuma decisão D1–D10 foi
alterada.

**Quarta revisão (06/12/2026):** 3 novos problemas do Atlas
resolvidos — (1) checkpoint Git sem referência circular: o
manifesto versionado registra só o conteúdo do checkpoint, sem
`git_commit`; o vínculo de publicação (qual commit publicou
qual checkpoint) vive só no espelho externo
(`publication_commit`), fora do git (§3.4, §3.6); (2) família
estatística redefinida: a família controlada é de `2m`
valores-p — binomial + R1 por combinação —, com Bonferroni
`p_adj = min(1, p·2m)` e Holm sobre os `2m` valores-p; Wilson e
bootstrap-sensibilidade no nível `1 − 0,05/(2m)`; recálculo da
EXP-1/EXP-2 sem mudança de veredito (§4.3, §5.7); (3)
sequência explícita em TODAS as tabelas append-only, inclusive
nas tabelas de log: o `id` AUTOINCREMENT é só identificador
interno, sem significado de ordenação; o estado é derivado do
evento de maior `seq` (§2.14, §2.16, §3.2, §3.3, §3.4, §3.5,
§4.2). Nenhuma decisão D1–D10 foi alterada.

**Base:** `docs/ARQUITETURA_NUCLEO_INTELIGENCIA.md` (proposta do Atlas,
aprovada pelo Kaua), `docs/AUDITORIA_FASE0.md` (inventário: 4.878
linhas, 293/293 testes, legacy 14/14) e `docs/PLANO_EXPERIMENTOS.md`
(metodologia; §2.2: 24 meses de desenvolvimento + 12 meses de holdout
+ 250 candles de warm-up; §9: especificações EXP-0/R1/bootstrap).

**Git (cuidado nº 1 do Atlas, cumprido antes de tudo):** repositório
iniciado em `~/workspace/orion`; commit inicial `12d78c6`
"Estado original — Fase 0 aprovada", 106 arquivos. `.gitignore`
já existente e verificado: ignora `.venv/`, `storage/` (todos os
dados, inclusive `storage/history_4y/`), `.env`, `__pycache__/` e
`*.csv`. Nenhum dado e nenhum segredo entrou no versionamento
(`.env.example` versionado contém só placeholder).

**Os 5 cuidados do Atlas, respeitados neste desenho:**
1. Git estabelecido e estado original registrado antes de qualquer
   implementação futura (ver acima).
2. `risk` implementado mas NÃO aprovado — não é tratado como
   mecanismo operacional autorizado; não há adaptador de risco
   (§6, item A8) e a governança não importa `risk/` (§1.4).
3. Holdout fechado — nenhuma inspeção ou utilização; o acesso é
   bloqueado por padrão (§5.4, adaptador A7).
4. PETR4/VALE3 (`price_only`, Brapi) e HGLG11/MXRF11 (`adjusted`,
   Yahoo) nunca são misturados sem o campo `proventos` explícito
   (§2, `MarketBar.proventos`; §5.5).
5. Cripto diário usa `periods_per_year = 365` (nunca 252); a tabela
   de anualização é centralizada e obrigatória (§5.6).

## 0. Decisões técnicas justificadas

Toda decisão abaixo é uma escolha de desenho, não uma implementação.
Cada uma lista as alternativas consideradas e o motivo da escolha.

| # | Decisão | Alternativas | Escolha e justificativa |
|---|---|---|---|
| D1 | Armazenamento da memória central | JSON por arquivo; PostgreSQL; DuckDB | **SQLite** (`storage/memory/orion_memory.sqlite`, stdlib `sqlite3`, sem dependência nova). Justificativa: estruturado e consultável (SQL com junções entre operações, estratégias, contexto e avaliações); transacional (append atômico — a imutabilidade precisa de atomicidade); arquivo único, sem servidor; auditável (exporta para JSON). JSON não tem junções nem atomicidade e degrada com milhares de trades; PostgreSQL exige servidor para um projeto local; DuckDB é dependência extra sem ganho para este volume. |
| D2 | Layout do núcleo | Um único módulo `core.py`; módulos soltos na raiz | **Pacote `core/` com um arquivo por módulo + `core/adapters/` separado.** Justificativa: os 10 módulos da proposta têm responsabilidades distintas e precisam conversar só por interfaces; separar os adaptadores do núcleo impede que o núcleo importe detalhes dos módulos existentes (o núcleo só conhece contratos). |
| D3 | Contratos como código de especificação | Documentar só em texto; validar em runtime com pydantic; `frozen=True` sozinho | **Dataclasses `frozen=True` em `core/contracts.py` + regra de imutabilidade real (§2): campos de lista viram `tuple[...]`; campos de dicionário viram `FrozenDict` (mapeamento imutável com hash, §2); `__post_init__` congela profundamente os valores recebidos via `object.__setattr__`.** Justificativa: `frozen=True` sozinho NÃO torna imutáveis os objetos internos de listas e dicionários — um contrato "congelado" com um `dict` dentro continua mutável por dentro. A regra de tuplas + `FrozenDict` é aplicável por construção (o objeto nasce imutável, sem depender de disciplina do chamador) e testável (tentar mutar levanta erro). Sem dependência nova (pydantic seria dependência extra). Bônus: contratos passam a ser hashable, o que torna bem definido o `record_hash` (§3.4). |
| D4 | Imutabilidade do histórico | "Não apagar por convenção"; versionar arquivos; hash individual por registro | **Append-only no banco + triggers `BEFORE UPDATE/DELETE` que abortam + encadeamento de hashes + checkpoints externos com âncora independente (§3.4, §3.6).** Justificativa: convenção não impede erro; trigger impede até por engano. Correção = nova linha com `correction_of` apontando a original. O hash individual sozinho NÃO prova que o histórico não foi adulterado: um atacante pode reescrever uma linha e recalcular o seu hash, e a contagem de linhas não detecta alteração de conteúdo com a mesma quantidade de registros. Por isso cada registro carrega `prev_hash` (o hash do registro anterior da mesma tabela) e `record_hash` é o SHA-256 do JSON canônico de TODOS os campos persistidos da linha, exceto o próprio `record_hash` — inclusive `created_at`, `prev_hash`, `correction_of` e o `id` da linha (segunda revisão, pendência 1; definição exata em §3.4). Alterar qualquer linha — inclusive só a sua data — quebra a cadeia a partir dela. E a ponta da cadeia é ancorada fora do banco: checkpoints periódicos (tabela, último id, último hash, contagem de linhas) registrados em manifesto versionado no git (`docs/memory_checkpoints.json`) E espelhados fora do repositório, com o hash publicado nos relatórios de fase (âncora independente, segunda revisão, pendência 6); a verificação localiza o ponto do checkpoint na cadeia (a ponta
pode estar legitimamente adiante dele) e compara o manifesto
com o espelho. |
| D5 | Acesso ao holdout | Confiar no chamador; truncar na leitura | **Porta default-deny no adaptador A7.** Justificativa: a contaminação do holdout é irreversível — um único acesso destrói a validação futura. O adaptador recusa qualquer leitura de linhas do holdout salvo com um `ApprovalRecord` de escopo `abertura_holdout`; toda tentativa (permitida ou negada) é registrada. |
| D6 | Módulo `risk` | Integrar `risk/` à governança já na Fase 2 | **Não integrar.** Justificativa: o Atlas não aprovou a Etapa 5. Os valores de `RiskLimits` ficam registrados apenas como referência documental (§1.4). A ativação exige autorização formal separada do Atlas. |
| D7 | Comportamento padrão do seletor | Escolher a melhor estratégia disponível | **Padrão = ficar de fora.** Justificativa: regra fundamental do projeto (Atlas, 06/12/2026) — preferir ficar de fora a perder dinheiro. O seletor só recomenda uma estratégia com evidência pré-definida; sem evidência, a recomendação é `ficar_de_fora`. |
| D8 | Anualização (ppy) | Cada chamador informa `periods_per_year` | **Tabela central única (§5.6), obrigatória.** Justificativa: o erro ppy=252 para cripto diário já aconteceu e subestimou CAGR/Sharpe/Sortino em ~20%. A tabela é o único lugar onde o valor vive; `compute_metrics` recebe o ppy dessa tabela, nunca de literal espalhado. |
| D9 | Custos | Padrão global de fee/slippage na biblioteca | **Custo sempre explícito por avaliação; padrão da biblioteca = zero.** Justificativa: plano §4 — fee 0,1%/lado + 5 bps são estimativas, não taxas universais. `Costs` é campo obrigatório de `EvaluationRecord` e de `TradeRecord`; avaliação sem custos declarados é inválida. |
| D10 | Rastreabilidade | Registrar só nome da estratégia | **Toda linha de memória carrega `strategy_version` + `git_commit` + `experiment_id`.** Justificativa: reprodutibilidade exige saber exatamente qual código produziu o resultado. Sem o commit, um resultado não pode ser recriado nem auditado. |

## 1. Arquitetura técnica detalhada do núcleo

### 1.1 Princípios

1. **O núcleo não modifica o que existe.** Todo dado dos módulos
   atuais entra por adaptadores (§6). Nenhum arquivo de
   `data/`, `indicators/`, `strategies/` ou `risk/` é alterado
   pela construção do núcleo.
2. **Interfaces definidas, nada improvisado.** Dois módulos só se
   comunicam pelos contratos da §2. Nenhum módulo importa
   internals de outro (só `core/contracts.py`).
3. **A memória é o único escritor do banco.** Só `core/memory.py`
   executa INSERT no SQLite. Os demais módulos pedem escrita
   pelas funções de append da §2 (ex.: `memory.append_trade`).
4. **Nada decide sozinho.** O seletor recomenda; a governança
   exige aprovação; nenhuma recomendação vira operação real sem
   autorização expressa (e a Fase 2 sequer implementa execução).
   Uma aprovação vale só para o escopo que ela declara
   (não-transitividade, §1.4 e §2.7): aprovar uma fase não
   autoriza operação real, abertura de holdout nem ativação de
   risco.
5. **Ficar de fora é uma decisão válida.** O padrão do seletor é
   `ficar_de_fora` (D7).

### 1.2 Os 10 módulos

| # | Módulo (arquivo previsto) | Responsabilidade | Entrada | Saída |
|---|---|---|---|---|
| 1 | Coletor de mercado (`core/market.py`) | Carregar séries OHLC com origem e manifesto, via adaptador A1; nunca fabricar dado | Pedido de série (`symbol`, `timeframe`, `period`) | `list[MarketBar]` + `SeriesManifest` |
| 2 | Contextualizador (`core/context.py`) | Classificar as condições de mercado em cada instante, só com dados até aquele instante | `list[MarketBar]` + instante `as_of` | `MarketContext` |
| 3 | Registro de operações (`core/operations.py`) | Receber trades de backtests/simulações e registrá-los na memória, com origem declarada (`simulada`/`real`) | `TradeRecord` (via adaptador A4) | `trade_id` (UUID) |
| 4 | Memória central (`core/memory.py`) | Único dono do SQLite; append-only; consultas; verificação de integridade; exportação para auditoria | Chamadas de append/consulta dos demais módulos | Registros persistidos + prova de integridade |
| 5 | Biblioteca de estratégias (`core/library.py`) | Registrar estratégias e versões; registrar eventos de mudança de estado em `strategy_states` (o estado atual é derivado do log, §4.2 — não há campo mutável de estado); servir a regra e os parâmetros de cada versão | Pedido de registro / mudança de estado (+ `ApprovalRecord`) | `StrategyVersion` + histórico de estados |
| 6 | Analisador de resultados (`core/analyzer.py`) | Comparar avaliações e identificar padrões (por regime, por ativo, por versão); nunca concluir com amostra pequena | `EvaluationRecord`s + `MarketContext`s | `AnalysisReport` (descritivo, sem veredito automático) |
| 7 | Motor de aprendizado (`core/learning.py`) | Formular hipóteses a partir das experiências e propor experimentos; nunca alterar estratégia nem aprovar nada sozinho | `AnalysisReport` + memória | `HypothesisRecord` + primeiro evento em `hypothesis_states` (estado inicial `proposta`, §2.16) |
| 8 | Laboratório de validação (`core/lab.py`) | Executar validações por adaptadores (backtest, WF lab, R1, bootstrap) com custos e família declarados | `HypothesisRecord` + `StrategyVersion` + segmento | `EvaluationRecord` + `ExperimentRecord` |
| 9 | Seletor inteligente (`core/selector.py`) | Recomendar estratégia por condição de mercado, só entre VALIDADA/EM MONITORAMENTO; padrão = ficar de fora | `MarketContext` + biblioteca + avaliações | `RecommendationRecord` |
| 10 | Governança e risco (`core/governance.py`) | Exigir aprovações; registrar decisões; bloquear holdout por padrão; auditar integridade; **não importa `risk/`** | Pedido de ação sensível | `ApprovalRecord` ou recusa registrada |

### 1.3 Layout previsto (especificação, não implementado)

```text
core/
  __init__.py
  contracts.py     # dataclasses frozen das interfaces (§2)
  market.py        # 1. Coletor
  context.py       # 2. Contextualizador
  operations.py    # 3. Registro de operações
  memory.py        # 4. Memória central (SQLite)
  library.py       # 5. Biblioteca de estratégias
  analyzer.py      # 6. Analisador de resultados
  learning.py      # 7. Motor de aprendizado
  lab.py           # 8. Laboratório de validação
  selector.py      # 9. Seletor inteligente
  governance.py    # 10. Governança (sem importar risk/)
  adapters/
    __init__.py
    history.py     # A1 — load_history / fetch_* / manifestos
    indicators.py  # A2 — compute_all / ADX
    strategies.py  # A3 — generate_signals das v1/V2
    backtest.py    # A4 — run_backtest / evaluate_strategy
    walkforward.py # A5 — walk_forward / walk_forward_lab
    statistics.py  # A6 — métricas / R1 / bootstrap / correção
    holdout.py     # A7 — split_development / prepare_segment (default-deny)
    # A8 (risk): NÃO EXISTE na Fase 2 — ver §6.
```

### 1.4 O que a governança NÃO faz (restrição do Atlas)

- Não importa `risk/limits.py`, `risk/guards.py`,
  `risk/manager.py` nem `risk/sizing.py`. Os valores padrão de
  `RiskLimits` (risco 1%/trade, perda diária 2%, SL 2%, TP 4%,
  exposição 100%, drawdown 10%, máx. 3 posições) ficam registrados
  neste documento apenas como referência documental; não são
  aplicados por código nenhum do núcleo até autorização formal
  separada do Atlas.
- Não autoriza operação real, não altera estado de estratégia e
  não abre o holdout sem `ApprovalRecord` correspondente.

**Não-transitividade das aprovações (regra explícita).** Um
`ApprovalRecord` de escopo `fase` autoriza SOMENTE o trabalho da
fase que ele declara (nas suas referências de evidência) — ele
NÃO concede automaticamente autorização para operações reais,
abertura do holdout ou ativação de risco. Cada uma dessas ações
exige o seu próprio `ApprovalRecord`, com o seu próprio escopo
(`operacao_real`, `abertura_holdout`, `ativacao_risco` — taxonomia
completa na §2.7). A governança deve RECUSAR qualquer ação
sensível cujo escopo não tenha um `ApprovalRecord` aprovado
correspondente, com erro explícito (`PermissionError` informando
o escopo exigido), e registrar a tentativa negada. Nenhuma
aprovação implica outra, por mais ampla que pareça: aprovar a
Fase 1 (desenho) não autoriza a Fase 2 (implementação), e
aprovar a Fase 2 não autoriza operar.

## 2. Contratos de comunicação entre módulos

Regras gerais: todos os contratos são dataclasses em
`core/contracts.py` (especificação), com a regra de imutabilidade
real abaixo. Nenhum módulo constrói o registro de outro módulo
diretamente — usa a função de append/consulta da §2.8. Valores
monetários em moeda do ativo; retornos como fração (ex.: 0,05 =
5%); timestamps sempre UTC tz-aware.

**Regra de imutabilidade real (correção 4).** `frozen=True`
sozinho NÃO basta: ele congela os atributos da dataclass, mas
não os objetos internos — um campo `list` ou `dict` dentro de
uma dataclass congelada continua mutável por dentro. Por isso
todos os contratos seguem estas três regras, sem exceção:

1. **Listas viram tuplas.** Todo campo que seria `list[X]` é
   declarado `tuple[X, ...]` (ex.: `approval_criteria:
   tuple[str, ...]`). Tupla é imutável e hashable.
2. **Dicionários viram `FrozenDict`.** Todo campo que seria
   `dict` é declarado `FrozenDict` — um mapeamento imutável
   definido em `core/contracts.py`, com hash (do JSON canônico
   ordenado), sem nenhum método de escrita:
   ```python
   class FrozenDict(Mapping[str, Any]):
       """Mapeamento imutável: constrói-se uma vez, nunca se altera.
       __init__ faz cópia profunda do dict recebido; não há
       __setitem__/__delitem__/update/pop/setdefault."""
       def __init__(self, data: Mapping[str, Any]): ...
       def __hash__(self) -> int:
           return hash(json.dumps(dict(self), sort_keys=True,
                                  default=str))
   ```
3. **`__post_init__` congela profundamente.** Cada dataclass
   tem `__post_init__` que converte, via `object.__setattr__`,
   qualquer `list` recebida em `tuple`, qualquer `dict` em
   `FrozenDict`, e aplica a mesma conversão recursivamente aos
   contratos aninhados (`Metrics`, `BootstrapResult`, `Costs`).
   Um chamador que passe uma lista mutável recebe um contrato
   imutável de volta — a mutação posterior da lista original
   não afeta o contrato (cópia defensiva na construção).

Consequência: todo contrato é hashable e profundamente imutável,
o que torna bem definido o `record_hash` (§3.4) e permite usar
contratos como chaves e em conjuntos. Testes da Fase 2 devem
provar a imutabilidade de cada contrato (tentar `append`,
`__setitem__` ou atribuição de atributo levanta erro).

### 2.1 C1 — Barra de mercado (coletor → resto do núcleo)

```python
@dataclass(frozen=True)
class Costs:
    fee_pct: float          # ex.: 0.001 = 0,1% por lado
    slippage_bps: float     # ex.: 5.0 = 5 bps por execução

@dataclass(frozen=True)
class MarketBar:
    symbol: str             # "BTC" | "ETH" | "PETR4" | "VALE3" | "HGLG11" | "MXRF11"
    timeframe: str          # "1h" | "1d"
    timestamp: datetime     # UTC, tz-aware
    open: float; high: float; low: float; close: float
    volume: float
    source: str             # "coinbase" | "brapi" | "yahoo"
    proventos: str          # "n/a" | "price_only" | "adjusted"
    collected_at: datetime  # UTC — quando o dado foi obtido
    manifest_ref: str       # ex.: "storage/history/coinbase/BTC_1h.json"

@dataclass(frozen=True)
class SeriesManifest:
    symbol: str; timeframe: str; source: str; proventos: str
    period_start: datetime; period_end: datetime
    rows: int; collected_at: datetime
    quality: FrozenDict    # o dict de validate_history (gaps, descartes)
```

Função (especificação): `market.carregar_serie(symbol, timeframe,
period) -> tuple[list[MarketBar], SeriesManifest]`. Implementação
futura usa o adaptador A1 (`load_history`); levanta
`FileNotFoundError` se a série não existir; nunca fabrica dado.

**Exemplo concreto:**

```python
bars, manifest = market.carregar_serie("BTC", "1h", period="4y")
# bars[0] = MarketBar(symbol="BTC", timeframe="1h",
#   timestamp=2022-12-07T22:00:00+00:00, open=..., high=...,
#   low=..., close=..., volume=..., source="coinbase",
#   proventos="n/a", collected_at=..., manifest_ref="...")
# manifest.rows == 35039
```

**Período (terceira revisão, ponto 4).** O exemplo usa
`period="4y"`: a divisão temporal do desenho (§5.4) exige 24
meses de desenvolvimento + 12 meses de holdout + 250 candles de
warm-up, o que não cabe em 2 anos de histórico. O histórico de 2
anos (17.519 linhas no BTC 1h) existe como referência legada
(EXP-0 e reavaliação de 2 anos) e não sustenta a divisão
dev/holdout.

### 2.2 C2 — Contexto de mercado (contextualizador → memória/seletor)

```python
@dataclass(frozen=True)
class MarketContext:
    context_id: str         # UUID
    symbol: str; timeframe: str
    as_of: datetime         # UTC — instante classificado
    regime: str             # "tendencia" | "consolidacao" | "indefinido"
    adx14: float | None     # ADX(14) em as_of (None se sem dados)
    realized_vol_20: float | None  # desvio-padrão dos log-retornos, 20 períodos
    volume_ratio: float | None
    warm_up_rows: int       # linhas usadas para aquecer os indicadores
    features_version: str   # ex.: "ctx-v1" — versão do cálculo
```

Regra: todo campo é calculado só com linhas `<= as_of`
(causalidade). Estatísticas de referência usam janelas expansivas
(só o passado até `as_of`) — nunca mediana global do período
(fraqueza nº 1 da auditoria do diagnóstico de regime, §9.12).

Função (especificação): `context.classificar(bars, as_of) ->
MarketContext`.

### 2.3 C3 — Operação (registro → memória)

```python
@dataclass(frozen=True)
class TradeRecord:
    trade_id: str           # UUID, único
    strategy_name: str      # ex.: "trend_rsi"
    strategy_version: str   # ex.: "v1.0.0"
    symbol: str; timeframe: str
    entry_time: datetime; exit_time: datetime
    entry_price: float; exit_price: float
    entry_idx: int; exit_idx: int
    return_net: float       # líquido (após custos)
    return_gross: float     # bruto (closes)
    fees: float
    entry_capital: float; exit_capital: float
    origin: str             # "simulada" | "real"
    costs: Costs
    context_id: str | None
    experiment_id: str | None
    git_commit: str
    created_at: datetime
```

Mapeamento 1:1 com o dict de trade de `run_backtest`
(`entry_time`, `entry_price`, `exit_time`, `exit_price`,
`return`, `return_gross`, `fees`, `entry_capital`,
`exit_capital`, `entry_idx`, `exit_idx`) + envelope do núcleo
(`trade_id`, estratégia, origem, custos, contexto, experimento,
commit). Função (especificação): `operations.registrar_trade(
trade: TradeRecord) -> str` (devolve `trade_id`).

### 2.4 C4 — Avaliação (laboratório → memória/analisador)

```python
@dataclass(frozen=True)
class Metrics:
    # chaves exatas de strategies.metrics.compute_metrics
    total_return: float | None
    total_return_gross: float | None
    total_fees: float | None
    n_trades: int
    win_rate: float | None
    win_rate_ci: tuple[float, float] | None   # Wilson
    win_rate_pvalue: float | None             # binomial, complementar
    sharpe_ratio: float | None
    sortino_ratio: float | None
    profit_factor: float | None
    expectancy: float | None                  # retorno médio por trade
    expectancy_value: float | None            # em moeda
    max_drawdown: float
    calmar_ratio: float | None                # None se DD == 0
    buy_and_hold_return: float
    buy_and_hold_diluted: float
    time_in_market: float | None
    outperformance: float
    outperformance_diluted: float

@dataclass(frozen=True)
class BootstrapResult:
    observed_expectancy: float
    ci_low: float; ci_high: float; ci: float  # 0.90
    n_months: int            # >= 12 (MIN_MONTHS)
    n_resamples: int         # 10000
    seed: int

@dataclass(frozen=True)
class EvaluationRecord:
    evaluation_id: str      # UUID
    strategy_name: str; strategy_version: str
    symbol: str; timeframe: str
    segment: str            # "desenvolvimento" | "validacao" | "holdout"
    method: str             # "backtest" | "walk_forward" | "walk_forward_lab"
    warm_up: int; min_warm_up: int | None
    costs: Costs
    periods_per_year: int   # tabela §5.6 (BTC 1h 8760; BTC/ETH 1d 365; B3/FIIs 252)
    metrics: Metrics
    r1_pvalue: float | None
    r1_n_sims: int          # 1000
    r1_seed: int
    bootstrap: BootstrapResult | None
    family_m: int | None    # nº de combinações m, declarado antes; a família controlada tem tamanho 2m (§5.7)
    experiment_id: str | None  # experimento que gerou a avaliação
    git_commit: str
    pandas_version: str; python_version: str
    created_at: datetime
```

Função (especificação): `lab.avaliar(...) -> EvaluationRecord`.

### 2.5 C5 — Hipótese (motor de aprendizado → laboratório)

```python
@dataclass(frozen=True)
class HypothesisRecord:
    hypothesis_id: str      # UUID
    title: str
    statement: str          # hipótese objetiva, falseável
    origin: str             # "motor" | "humano"
    preregistered_at: datetime  # ANTES de qualquer teste
    approval_criteria: tuple[str, ...]  # critérios de aprovação/descarte
    experiment_ids: tuple[str, ...]

# NÃO há campo de estado neste contrato (segunda revisão,
# pendência 4): o estado atual de uma hipótese é derivado
# exclusivamente do log `hypothesis_states` (contrato C15,
# §2.16), pelo mesmo padrão das estratégias (§4.2). A criação
# da hipótese insere o registro E o primeiro evento de estado
# (old_state = None, new_state = "proposta"); mudanças
# posteriores são eventos append-only, nunca UPDATE na linha
# original. Estados: "proposta" | "em_validacao" | "confirmada"
# | "refutada".
```

Regra: `preregistered_at` é anterior a qualquer
`ExperimentRecord` vinculado; hipótese testada antes de registrada
é inválida por construção (anti-HARKing).

```python
@dataclass(frozen=True)
class LearningRecord:
    learning_id: str        # UUID
    title: str
    statement: str          # aprendizado, em texto
    evidence_refs: tuple[str, ...]  # evaluation_id / trade_id que sustentam
    confidence: str         # "baixa" | "media" | "alta"
    created_at: datetime
```

Regra: aprendizado sem evidência referenciada é inválido.

### 2.6 C6 — Recomendação (seletor → registro)

```python
@dataclass(frozen=True)
class RecommendationRecord:
    recommendation_id: str  # UUID
    as_of: datetime
    symbol: str; timeframe: str
    context_id: str
    action: str             # "simular" | "recomendar" | "ficar_de_fora"
    strategy_name: str | None
    strategy_version: str | None
    evidence_summary: FrozenDict  # métricas que sustentam (ou a falta delas)
    risk_note: str
    approved_by: str | None # quem autorizou (None = nenhuma ação real)
```

### 2.7 C7 — Aprovação (governança → memória)

```python
@dataclass(frozen=True)
class ApprovalRecord:
    approval_id: str        # UUID
    scope: str              # ver taxonomia abaixo (ex.: "fase")
    requested_by: str; decided_by: str
    decision: str           # "aprovado" | "rejeitado"
    decided_at: datetime
    evidence_refs: tuple[str, ...]  # evaluation_id / hypothesis_id / doc
```

**Taxonomia de escopos (correção 6).** Cada escopo autoriza
exatamente uma classe de ação, e nenhuma outra:

| Escopo | Autoriza | NÃO autoriza |
|---|---|---|
| `fase` | Executar o trabalho da fase declarada nas referências de evidência (ex.: Fase 1 = desenho técnico) | Implementar módulos de outra fase; operações reais; abertura do holdout; ativação de risco |
| `mudanca_estado_estrategia` | Uma transição de estado de uma versão, APÓS o registro inicial (§4.2) | Criar nova versão; registrar o estado inicial (isso é `nova_versao`); alterar regra ou parâmetro |
| `nova_versao` | Registrar uma nova versão de estratégia (§4.1) E, atomicamente no mesmo ato, o seu primeiro evento de estado (`old_state = None`) — o estado inicial faz parte da criação da versão, não é uma transição (§4.4) | Mudar o estado de versão já registrada (isso é `mudanca_estado_estrategia`); alterar regra ou parâmetro |
| `mudanca_estado_hipotese` | Uma transição de estado de uma hipótese, APÓS o registro inicial (C15, §2.16) | Criar nova hipótese (isso é ato do motor, sem `ApprovalRecord`); alterar o enunciado da hipótese |
| `experimento` | Executar um experimento pré-registrado | Avaliar fora do segmento autorizado; abrir o holdout |
| `abertura_holdout` | Uma única leitura do holdout, para o candidato declarado | Qualquer outro uso do holdout; reutilizar a abertura para outro candidato |
| `ativacao_risco` | Ativar o módulo `risk` como mecanismo do núcleo | Operações reais (a ativação do risco não autoriza operar) |
| `operacao_real` | Executar operações reais (fora do núcleo; não implementado) | Qualquer coisa além da operação declarada |

**Não-transitividade (regra explícita).** Uma aprovação nunca
implica outra. A governança deve verificar, antes de cada ação
sensível, se existe um `ApprovalRecord` aprovado com o escopo
exato daquela ação; sem ele, a ação é recusada com
`PermissionError` informando o escopo exigido, e a tentativa
negada é registrada. Aprovar a Fase 1 não autoriza a Fase 2;
aprovar a Fase 2 não autoriza operar; ativar o risco não
autoriza operar; abrir o holdout uma vez não autoriza abri-lo
de novo.

### 2.8 Funções de escrita da memória (único ponto de INSERT)

```python
memory.append_trade(trade: TradeRecord) -> str
memory.append_evaluation(ev: EvaluationRecord) -> str
memory.append_context(ctx: MarketContext) -> str
memory.append_hypothesis(h: HypothesisRecord) -> str
memory.append_hypothesis_state(s: HypothesisState) -> int
memory.append_recommendation(rec: RecommendationRecord) -> str
memory.append_approval(ap: ApprovalRecord) -> str
memory.append_learning(learning: LearningRecord) -> str
memory.append_experiment(exp: ExperimentRecord) -> str
memory.append_analysis_report(rep: AnalysisReport) -> str
memory._persist_integrity_report(rep: IntegrityReport) -> str
# interno — só chamado por memory.verify_integrity(); a via pública
# anterior foi removida (duplicava esta função)
memory.append_strategy_version(v: StrategyVersion) -> None
memory.append_strategy_state(s: StrategyState) -> int
memory.append_performance_snapshot(s: PerformanceSnapshot) -> str
memory.correct_trade(trade_id: str, corrected: TradeRecord) -> str
# correct_trade NÃO altera a linha original: insere a correção com
# correction_of=trade_id e devolve o novo trade_id.
memory.verify_integrity() -> IntegrityReport
```

**Exemplo concreto de uso combinado:**

```python
bars, manifest = market.carregar_serie("BTC", "1h", period="4y")
ctx = context.classificar(bars, as_of=bars[-1].timestamp)
ctx_id = memory.append_context(ctx)
ev = lab.avaliar(strategy="macd", version="v1.0.0", symbol="BTC",
                 timeframe="1h", segment="desenvolvimento",
                 costs=Costs(fee_pct=0.001, slippage_bps=5.0))
ev_id = memory.append_evaluation(ev)
rec = selector.recomendar(context_id=ctx_id, as_of=bars[-1].timestamp)
memory.append_recommendation(rec)
```

### 2.9 C8 — Experimento (laboratório → memória)

```python
@dataclass(frozen=True)
class ExperimentRecord:
    experiment_id: str      # UUID
    hypothesis_id: str | None  # None = avaliação avulsa sem hipótese
    method: str             # "backtest" | "walk_forward" | "walk_forward_lab"
    segment: str            # "desenvolvimento" | "validacao" | "holdout"
    costs: Costs
    family_m: int | None    # nº de combinações m, declarado antes; a família controlada tem tamanho 2m (§5.7)
    git_commit: str
    status: str             # "executado" | "falhou"
    result_summary: FrozenDict  # resumo do resultado (n_trades, retorno, PF)
    created_at: datetime
```

### 2.10 C9 — Relatório de análise (analisador → memória)

```python
@dataclass(frozen=True)
class AnalysisReport:
    report_id: str          # UUID
    strategy_name: str | None
    strategy_version: str | None
    symbol: str; timeframe: str
    segment: str            # "desenvolvimento" | "validacao" | "holdout"
    summary: str            # conclusão descritiva, sem veredito automático
    findings: tuple[str, ...]  # achados, um por linha
    evaluation_ids: tuple[str, ...]  # avaliações que sustentam
    git_commit: str
    created_at: datetime
```

### 2.11 C10 — Relatório de integridade (memória → auditoria)

```python
@dataclass(frozen=True)
class IntegrityReport:
    report_id: str          # UUID
    checked_at: datetime
    tables: tuple[str, ...]  # tabelas verificadas
    rows_checked: int
    mismatches: tuple[str, ...]  # descrições; vazio = sem divergência
    chain_ok: bool          # cadeia de hashes íntegra em todas as tabelas
    checkpoint_ok: bool     # ponto do checkpoint presente e válido na cadeia; manifesto confere com o espelho
    verdict: str            # "ok" | "falha"
    created_at: datetime
```

Função (especificação): `memory.verify_integrity() ->
IntegrityReport` (§3.4). O relatório é persistido DEPOIS da
verificação (por `memory._persist_integrity_report`, interno — a
verificação cobre as linhas existentes até aquele instante; a linha
do próprio relatório é coberta pela próxima verificação).

### 2.12 C11 — Sinal (adaptador A3 → adaptador A4, transitório)

```python
@dataclass(frozen=True)
class Signal:
    symbol: str; timeframe: str
    timestamp: datetime     # UTC — candle do sinal
    row_idx: int
    action: str             # "BUY" | "SELL" | "WAIT"
    strategy_name: str
    strategy_version: str
```

Regra: `Signal` é TRANSITÓRIO — produzido por A3
(`generate_signals`), consumido por A4 (`run_backtest`), e NÃO
persistido. Sinais são reconstruíveis a partir de estratégia +
indicadores + `git_commit`; persistir duplicaria dados. Por
isso não há tabela de sinais (§3.5, exceção documentada).

### 2.13 C12 — Versão de estratégia (biblioteca → memória)

```python
@dataclass(frozen=True)
class StrategyVersion:
    strategy_name: str
    version: str            # semântica, ex.: "v1.0.0"
    rule_text: str          # regra exata, em texto
    parameters: FrozenDict  # parâmetros fixos
    required_indicators: tuple[str, ...]  # colunas exigidas
    signal_fn: str          # ex.: "strategies.trend_rsi.generate_signals"
    warm_up_lookback: int
    git_commit: str
    created_at: datetime
```

Não há campo de estado: o estado atual de uma versão é
derivado exclusivamente do log `strategy_states` (§4.2).

### 2.14 C13 — Evento de estado (biblioteca → memória)

```python
@dataclass(frozen=True)
class StrategyState:
    state_id: int           # id da linha em strategy_states (identificador interno; a ordem da cadeia é o seq, §3.4)
    strategy_name: str; version: str
    old_state: str | None   # None = registro inicial
    new_state: str          # "NOVA" | "EM INVESTIGACAO" | "VALIDADA" | "REPROVADA" | "EM MONITORAMENTO"
    approval_id: str
    decided_at: datetime
    created_at: datetime
```

### 2.15 C14 — Snapshot de desempenho (analisador → memória)

```python
@dataclass(frozen=True)
class PerformanceSnapshot:
    snapshot_id: str        # UUID
    strategy_name: str; strategy_version: str
    symbol: str; timeframe: str
    segment: str
    n_trades: int
    total_return: float | None
    profit_factor: float | None
    expectancy: float | None
    max_drawdown: float
    calmar: float | None
    as_of: datetime
    created_at: datetime
```

Funções de escrita adicionais (§2.8): `memory.append_experiment`,
`memory.append_analysis_report`, `memory.append_strategy_version`,
`memory.append_strategy_state`, `memory.append_performance_snapshot`,
`memory.append_hypothesis_state` — todas listadas em §2.8. O relatório
de integridade NÃO tem função pública de escrita: ele é persistido
internamente por `memory._persist_integrity_report`, chamado por
`memory.verify_integrity()` (§2.11).

### 2.16 C15 — Evento de estado de hipótese (motor → memória)

```python
@dataclass(frozen=True)
class HypothesisState:
    state_id: int           # id da linha em hypothesis_states (identificador interno; a ordem da cadeia é o seq, §3.4)
    hypothesis_id: str
    old_state: str | None   # None = registro inicial
    new_state: str          # "proposta" | "em_validacao" | "confirmada" | "refutada"
    approval_id: str | None # None = evento inicial (proposta do motor, sem decisão);
                            # transições posteriores exigem ApprovalRecord
                            # de escopo `mudanca_estado_hipotese` (§2.7)
    decided_at: datetime
    created_at: datetime
```

Regra (segunda revisão, pendência 4): o estado de uma hipótese
é um fato derivado, não um campo — mesmo padrão das estratégias
(§4.2). Não existe coluna de estado em `hypotheses` e nenhuma
função atualiza estado em lugar nenhum: uma mudança de estado é
um EVENTO append-only em `hypothesis_states`, e o estado atual
de uma hipótese é o `new_state` do evento de maior `seq` para
aquele `hypothesis_id`; sem eventos, a hipótese não tem estado
(o registro inicial sempre cria o primeiro evento, §8.3, passo
2). Função (especificação): `learning.mudar_estado_hipotese(
hypothesis_id, new_state, approval_id) -> HypothesisState` —
valida a transição permitida (`proposta` → `em_validacao` →
`confirmada` | `refutada`; `refutada` é final), insere o evento
e devolve o evento; nunca altera linha existente. A transição
para `em_validacao` exige o `ApprovalRecord` de escopo
`experimento` que autoriza a execução; as transições para
`confirmada`/`refutada` exigem `ApprovalRecord` de escopo
`mudanca_estado_hipotese`, com as avaliações que as sustentam
como evidência.

Nota: campos de "estado" que são fixados na criação NÃO são o
mesmo problema e NÃO usam log de eventos: `ExperimentRecord.status`
(`executado`/`falhou`) e `IntegrityReport.verdict` (`ok`/`falha`)
são fatos registrados no momento do append e nunca mudam depois
— não há transição de estado nesses registros, portanto não há
nada a atualizar. O log de eventos existe só para estados que
EVOLUEM no tempo: estratégias (C13) e hipóteses (C15).

## 3. Modelo de dados da memória central

### 3.1 Decisão de armazenamento (D1)

**SQLite**, arquivo `storage/memory/orion_memory.sqlite`
(dentro de `storage/`, portanto fora do git). Modo WAL,
`PRAGMA foreign_keys = ON`. Biblioteca padrão `sqlite3` — nenhuma
dependência nova. Esquema versionado por `PRAGMA user_version` +
tabela `schema_meta`; migrações são append-only (cada migração é
uma nova versão, nunca se edita uma migração antiga).

### 3.2 Entidades e campos

| Tabela | Campos principais | Chave |
|---|---|---|
| `trades` (operações) | `trade_id` TEXT PK, `strategy_name`, `strategy_version`, `symbol`, `timeframe`, `entry_time`, `exit_time`, `entry_price`, `exit_price`, `entry_idx`, `exit_idx`, `return_net`, `return_gross`, `fees`, `entry_capital`, `exit_capital`, `origin` (`simulada`/`real`), `fee_pct`, `slippage_bps`, `context_id` FK, `experiment_id` FK, `git_commit`, `record_hash`, `prev_hash`, `correction_of` NULL, `created_at` | `trade_id` |
| `strategy_versions` | `strategy_name`, `version` (ex.: `v1.0.0`), `rule_text` (regra exata), `parameters_json`, `required_indicators_json`, `signal_fn` (ex.: `strategies.trend_rsi.generate_signals`), `warm_up_lookback`, `git_commit`, `record_hash`, `prev_hash`, `created_at` — SEM campo de estado: o estado atual é derivado de `strategy_states` (§4.2) | (`strategy_name`, `version`) |
| `strategy_states` (log de estados) | `id` INTEGER PK AUTOINCREMENT, `seq` INTEGER NOT NULL UNIQUE, `strategy_name`, `version`, `old_state`, `new_state`, `approval_id` FK, `decided_at`, `record_hash`, `prev_hash`, `created_at` | `id` |
| `contexts` | `context_id` TEXT PK, `symbol`, `timeframe`, `as_of`, `regime`, `adx14`, `realized_vol_20`, `volume_ratio`, `warm_up_rows`, `features_version`, `record_hash`, `prev_hash`, `correction_of` NULL, `created_at` | `context_id` |
| `evaluations` | `evaluation_id` TEXT PK, `strategy_name`, `strategy_version`, `symbol`, `timeframe`, `segment`, `method`, `warm_up`, `min_warm_up`, `fee_pct`, `slippage_bps`, `periods_per_year`, `metrics_json`, `total_return`, `profit_factor`, `expectancy`, `max_drawdown`, `n_trades`, `r1_pvalue`, `r1_n_sims`, `r1_seed`, `bootstrap_json`, `family_m`, `experiment_id` FK, `git_commit`, `pandas_version`, `python_version`, `record_hash`, `prev_hash`, `correction_of` NULL, `created_at` | `evaluation_id` |
| `hypotheses` | `hypothesis_id` TEXT PK, `title`, `statement`, `origin`, `preregistered_at`, `approval_criteria_json`, `record_hash`, `prev_hash`, `created_at` — SEM campo de estado: o estado atual é derivado de `hypothesis_states` (§2.16) | `hypothesis_id` |
| `hypothesis_states` (log de estados de hipótese) | `id` INTEGER PK AUTOINCREMENT, `seq` INTEGER NOT NULL UNIQUE, `hypothesis_id`, `old_state`, `new_state`, `approval_id` FK NULL (NULL = evento inicial, proposta do motor), `decided_at`, `record_hash`, `prev_hash`, `created_at` | `id` |
| `experiments` | `experiment_id` TEXT PK, `hypothesis_id` FK (NULL permitido: avaliação avulsa sem hipótese), `method`, `segment`, `costs_json`, `family_m`, `git_commit`, `status` (`executado`/`falhou`), `result_summary_json`, `record_hash`, `prev_hash`, `created_at` | `experiment_id` |
| `learnings` (aprendizados) | `learning_id` TEXT PK, `title`, `statement`, `evidence_refs_json` (evaluation_id / trade_id), `confidence` (`baixa`/`media`/`alta`), `record_hash`, `prev_hash`, `created_at` | `learning_id` |
| `recommendations` | `recommendation_id` TEXT PK, `as_of`, `symbol`, `timeframe`, `context_id` FK, `action`, `strategy_name`, `strategy_version`, `evidence_json`, `risk_note`, `approved_by`, `record_hash`, `prev_hash`, `created_at` | `recommendation_id` |
| `approvals` | `approval_id` TEXT PK, `scope`, `requested_by`, `decided_by`, `decision`, `decided_at`, `evidence_refs_json`, `record_hash`, `prev_hash`, `created_at` | `approval_id` |
| `performance` (desempenho agregado) | `snapshot_id` TEXT PK, `strategy_name`, `strategy_version`, `symbol`, `timeframe`, `segment`, `n_trades`, `total_return`, `profit_factor`, `expectancy`, `max_drawdown`, `calmar`, `as_of`, `record_hash`, `prev_hash`, `created_at` | `snapshot_id` |
| `analysis_reports` | `report_id` TEXT PK, `strategy_name`, `strategy_version`, `symbol`, `timeframe`, `segment`, `summary`, `findings_json`, `evaluation_ids_json`, `git_commit`, `record_hash`, `prev_hash`, `created_at` | `report_id` |
| `integrity_reports` | `report_id` TEXT PK, `checked_at`, `tables_json`, `rows_checked`, `mismatches_json`, `chain_ok`, `checkpoint_ok`, `verdict` (`ok`/`falha`), `record_hash`, `prev_hash`, `created_at` | `report_id` |
| `schema_meta` | `key` TEXT PK, `value` TEXT | `key` |

Regra geral (correção 2): TODAS as tabelas append-only carregam
`record_hash` e `prev_hash` (cadeia por tabela, §3.4). Única
exceção: `schema_meta` (metadados de esquema, não é tabela de
fatos — versionada por `PRAGMA user_version`). Toda tabela
append-only tem ainda uma coluna de sequência monotônica `seq`
(`INTEGER NOT NULL UNIQUE`) — a chave de ordenação da cadeia,
definida em §3.4 — INCLUSIVE as tabelas de log
`strategy_states` e `hypothesis_states` (quarta revisão, ponto
3): nelas o `seq` é uma coluna explícita, separada do `id`. O
`id INTEGER PK AUTOINCREMENT` dessas tabelas é apenas um
identificador interno e NÃO tem significado de ordenação: uma
transação abortada pode consumir um `id` e deixar uma lacuna,
e lacunas de `id` são possíveis e irrelevantes — só o `seq` é
verificado quanto à consecutividade.

### 3.3 Relações

- `trades.strategy_name + strategy_version` → `strategy_versions`
  (toda operação pertence a uma versão registrada).
- `trades.context_id` → `contexts` (0..1; operação sem contexto
  registrado é permitida, mas fica marcada).
- `trades.experiment_id` → `experiments` (0..1).
- `evaluations.strategy_*` → `strategy_versions`;
  `evaluations.experiment_id` → `experiments`.
- `strategy_states.approval_id` → `approvals` (obrigatório: toda
  mudança de estado exige aprovação).
- `hypothesis_states.approval_id` → `approvals` (obrigatório para
  transições após o registro inicial; NULL no evento inicial, que é
  a proposta do motor — §2.16).
- `hypotheses` NÃO tem estado próprio: o estado atual de uma
  hipótese é derivado de `hypothesis_states` — o `new_state` do
  evento de maior `seq` para aquele `hypothesis_id` (§2.16). Não
  existe nenhuma outra fonte de estado de hipótese.
- `learnings` referencia avaliações/trades por `evidence_refs_json`
  (lista de IDs; aprendizado sem evidência é inválido).
- `recommendations.context_id` → `contexts` (obrigatório).
- `analysis_reports.evaluation_ids_json` referencia `evaluations`
  (lista de IDs; relatório sem avaliação que o sustente é inválido).
- `experiments.hypothesis_id` → `hypotheses` (0..1; NULL quando a
  avaliação é avulsa, sem hipótese).
- `evaluations.experiment_id` → `experiments` (0..1).
- `strategy_versions` NÃO tem estado próprio: o estado atual de
  uma versão é derivado de `strategy_states` — o `new_state` do
  evento de maior `seq` para aquele (`strategy_name`, `version`)
  (§4.2). Não existe nenhuma outra fonte de estado.

### 3.4 Histórico imutável (D4)

- Todas as tabelas de fatos (`trades`, `strategy_versions`,
  `strategy_states`, `contexts`, `evaluations`, `hypotheses`,
  `hypothesis_states`, `experiments`, `learnings`, `recommendations`,
  `approvals`, `performance`, `analysis_reports`,
  `integrity_reports`) são append-only: triggers `BEFORE UPDATE`
  e `BEFORE DELETE` abortam a operação. Não há nenhuma exceção:
  `strategy_versions` NÃO tem campo de estado mutável (correção 1)
  — o estado é derivado do log `strategy_states`; `hypotheses`
  também NÃO tem campo de estado (segunda revisão, pendência 4)
  — o estado é derivado do log `hypothesis_states`.
- Correção: `memory.correct_trade` insere nova linha com
  `correction_of = <trade_id original>`; a original permanece
  intacta. O mesmo padrão vale para contexto e avaliação
  (`correction_of` nas respectivas tabelas).

**Encadeamento de hashes (correção 2; redefinido na segunda
revisão, pendência 1).** O hash individual sozinho NÃO prova que
o histórico não foi adulterado: reescrever uma linha e recalcular
o seu hash passaria numa verificação por hash isolado, e a
contagem de linhas não detecta alteração de conteúdo com a mesma
quantidade de registros. Por isso cada linha append-only carrega
dois campos:

- `prev_hash`: o `record_hash` da linha anterior da MESMA
  tabela (gênese = 64 zeros para a primeira linha).
- `record_hash`: SHA-256 do JSON canônico de TODOS os campos
  persistidos da linha, EXCETO o próprio `record_hash`.

**Definição exata do JSON canônico (segunda revisão, pendência
1).** O JSON canônico de uma linha é o objeto com TODOS os seus
campos persistidos — chaves de negócio, campos de envelope
(`prev_hash`, `correction_of`, `created_at`) e a chave primária
(`trade_id`, `id` etc.) — com as chaves ordenadas
alfabeticamente, separadores compactos (`,` e `:` sem espaços),
datetimes em ISO-8601 UTC com `Z`, floats em `repr`, `None`
como `null`, e JSONs aninhados (`*_json`) em forma canônica
ordenada. `created_at` ENTRA no hash: ele é gerado por
`memory.py` (UTC agora) ANTES do cálculo do hash — nunca por
default do banco — de modo que o valor hashado é exatamente o
valor armazenado. A ÚNICA exclusão é o próprio `record_hash`,
que é a saída do cálculo: incluí-lo seria autorreferência
(seria preciso conhecer o hash para calcular o hash). Não há
nenhuma outra exclusão: cópias derivadas persistidas (ex.:
`total_return`, `profit_factor`, `expectancy`, `max_drawdown`,
`n_trades` em `evaluations`) entram no hash como qualquer
coluna — adulterar uma cópia também quebra a cadeia; a
consistência entre a cópia e o JSON de origem é conferida pela
verificação (passo 2 abaixo).

Alterar qualquer linha — inclusive SÓ a sua `created_at` —
quebra a cadeia a partir dela: o `record_hash` recalculado
difere do armazenado, e o `prev_hash` da linha seguinte deixa
de conferir. Apagar uma linha quebra a cadeia do mesmo modo (o
`prev_hash` da seguinte aponta para um hash que não existe
mais). A cadeia é por tabela (cada tabela tem a sua), o que
permite verificar e restaurar por tabela.

**Chave de ordenação da cadeia (terceira revisão, ponto 2;
redefinido na quarta revisão, ponto 3).** A verificação
percorre os registros numa ordem explícita e garantida — não na
"ordem de inserção" implícita do banco: cada tabela append-only
tem uma coluna de sequência monotônica `seq INTEGER NOT NULL
UNIQUE`, com a primeira linha em `seq = 1` e as seguintes em
`seq` consecutivo (1, 2, 3, ...). Isso vale para TODAS as
tabelas append-only, INCLUSIVE as tabelas de log
(`strategy_states`, `hypothesis_states`): nelas o `seq` é uma
coluna explícita, separada do `id`. O `id INTEGER PK
AUTOINCREMENT` é apenas um identificador interno e NUNCA é
usado para ordenar a cadeia: o AUTOINCREMENT garante
crescimento, não sequência sem lacunas — uma transação abortada
pode consumir um `id` e deixar uma lacuna, e lacunas de `id`
são possíveis e irrelevantes. O `seq` é atribuído DENTRO da
transação de append, como `max(seq) + 1` da tabela naquele
instante (sob o bloqueio de escrita da memória, dois appends
nunca recebem o mesmo `seq`), ANTES do cálculo do
`record_hash` — e ENTRA no JSON canônico como qualquer campo
persistido (é um campo com significado histórico: a posição da
linha na cadeia). `id` e `seq` vão, na prática, coincidir na
maioria das linhas, mas isso nunca é garantido nem usado:
nenhuma regra do desenho depende de `id` e `seq` coincidirem.
A ordem da cadeia é `seq` crescente; `prev_hash` da linha de
`seq = k` deve ser o `record_hash` da linha de `seq = k − 1`
(gênese: 64 zeros para `seq = 1`). O `rows` do checkpoint é o
`seq` máximo da tabela no instante do checkpoint.
**Violação de ordenação é falha de integridade:**
`seq` fora de sequência (salto, duplicata ou `seq` inicial
diferente de 1), `prev_hash` que não corresponde ao
`record_hash` da linha de `seq` imediatamente anterior, ou
`rows` do checkpoint diferente do `seq` máximo esperado —
qualquer um desses casos faz `verify_integrity()` emitir
veredito `falha`, e a memória entra em modo somente-leitura até
decisão humana (§3.6). A ordenação nunca é "corrigida" por
reescrita: não existe renumeração de `seq` nem reordenação de
linhas. O estado derivado de um log (estratégias, §4.2;
hipóteses, §2.16) é o `new_state` do evento de MAIOR `seq` —
nunca de maior `id`.

**Checkpoints externos e o procedimento `memory.checkpoint()`
(correção 2; redefinido na segunda revisão, pendência 2).** A
ponta de cada cadeia é ancorada FORA do banco, num manifesto
versionado no git: `docs/memory_checkpoints.json`. Cada entrada:

```json
{"checkpoint_id": "uuid", "created_at": "2026-12-06T23:00:00Z",
 "table": "trades", "last_row_id": "uuid-do-ultimo-trade",
 "last_record_hash": "sha256...", "rows": 379, "last_seq": 379,
 "integrity_report_id": "uuid-do-relatorio-que-verificou-esta-ponta"}
```

**Sem referência circular (quarta revisão, ponto 1).** A entrada
do manifesto registra SÓ o conteúdo do checkpoint — ela NÃO tem
campo de publicação (`git_commit`): o hash do commit que publica
o manifesto só existe depois que o commit é criado, e gravar
esse hash no arquivo versionado pelo próprio commit seria uma
referência circular (o conteúdo versionado mudaria depois do
commit que o contém). O vínculo "checkpoint X foi publicado no
commit Y" vive SÓ no espelho externo (`publication_commit`,
passo 5 abaixo), que não é versionado no git — escrever nele
depois do commit não altera o commit nem o conteúdo versionado.
A mensagem do commit contém o `checkpoint_id` (isso não é
circular: a mensagem nomeia o checkpoint, não embute o hash no
conteúdo versionado).

O checkpoint é escrito por `memory.checkpoint()`, e SÓ por ele,
nesta ordem, após cada lote de experimentos (ao fim da execução
do laboratório) e ao fim de cada fase:

1. `checkpoint()` adquire o bloqueio de escrita da memória.
   Nenhum append pode ocorrer durante a operação — appends
   tentados nesse intervalo aguardam o fim dela.
2. Roda `verify_integrity()`; se o veredito não for `ok`, NÃO
   escreve checkpoint (a falha é registrada e a memória entra
   em modo somente-leitura, §3.6).
3. Se `ok`, escreve as novas entradas PRIMEIRO no espelho
   externo `~/.orion-anchors/memory_checkpoints.json` (âncora
   independente, pendência 6 abaixo), uma por tabela
   append-only, com a ponta EXATAMENTE verificada no passo 2 —
   `last_row_id`, `last_record_hash`, `last_seq` e `rows` são os
   da ponta que a verificação acabou de validar — e registra o
   `integrity_report_id` do relatório que verificou aquela
   ponta. A entrada no espelho carrega ainda
   `publication_commit: null` (ainda não publicado — preenchido
   no passo 5, só no espelho). Se o espelho não puder ser escrito, o checkpoint é
   considerado FALHO e a operação aborta ANTES de tocar no
   manifesto — nada mudou, a memória continua operável, e a
   próxima execução de `checkpoint()` tenta de novo.
4. Escreve as MESMAS entradas no manifesto
   (`docs/memory_checkpoints.json`) — os mesmos campos de
   conteúdo, SEM o `publication_commit` (o manifesto nunca
   registra o commit que o publicou, ver acima). O manifesto
   nunca é reescrito: novas entradas são acrescentadas. Se a
   escrita do manifesto falhar, o espelho já tem entradas que o
   manifesto não tem — a recuperação é reconstruir o manifesto a
   partir do espelho (o espelho prevalece, ver abaixo), copiando
   só os campos de conteúdo.
5. Commita o manifesto no git (commit dedicado, só o
   manifesto; a mensagem do commit contém o `checkpoint_id`).
   Em seguida registra o vínculo de publicação — o hash do
   commit que acabou de ser criado — SÓ no espelho externo,
   preenchendo o `publication_commit` da entrada
   correspondente. O manifesto NÃO é tocado: a entrada do
   manifesto é imutável depois de escrita no passo 4, e o
   espelho não é versionado no git, de modo que escrever o hash
   do commit nele não altera o commit nem o conteúdo versionado
   — não há circularidade. O `publication_commit` é o ÚNICO
   campo mutável de uma entrada de checkpoint, e ele existe só
   no espelho (nunca no manifesto): ele não altera nenhum campo
   de conteúdo (tabela, `last_row_id`, `last_record_hash`,
   `last_seq`, `rows`, `integrity_report_id`), só o ponteiro de
   publicação; por isso não afeta a verificação de integridade.
   O arquivo de estado operacional (`checkpoint_state.json`,
   abaixo) registra o mesmo vínculo, como cópia de trabalho.
6. Libera o bloqueio.

**Falha parcial no checkpoint (terceira revisão, ponto 3).**
`checkpoint()` é uma operação em etapas, e o seu progresso é
registrado num arquivo de estado operacional,
`storage/memory/checkpoint_state.json` (fora do git, ao lado do
banco — é estado operacional, não fato histórico, e pode ser
reescrito): `checkpoint_id`, etapa alcançada (`verificado` |
`espelho_escrito` | `manifesto_escrito` | `commit_feito`),
lista de `checkpoint_id`s com commit pendente e o último erro,
se houver. Cada etapa é retomável: uma nova execução de
`checkpoint()` lê o arquivo de estado e retoma da etapa em que
a anterior parou, sem reescrever nada que já foi escrito (a
escrita de uma entrada é idempotente — reescrever a mesma
entrada, identificada por (`table`, `last_record_hash`), não
duplica nada).

- **Se o commit git falhar** (passo 5): o checkpoint CONTINUA
  VÁLIDO — espelho e manifesto contêm as mesmas entradas de
  conteúdo, e a validade do checkpoint não depende do commit: o commit é
  publicação, não validade. A pendência é registrada no arquivo
  de estado (o `publication_commit` da entrada no espelho permanece `null`, o que
  significa "publicação pendente") e a memória NÃO é bloqueada:
  appends continuam normalmente. A próxima execução de
  `checkpoint()` tenta PRIMEIRO o commit pendente (do mais
  antigo ao mais recente) e só depois escreve novas entradas.
  Um commit pendente nunca trava a memória indefinidamente: se
  o git ficar indisponível por muito tempo, os checkpoints
  continuam sendo escritos e espelhados, e a pendência fica
  visível no arquivo de estado e no relatório de integridade
  seguinte (como observação, não como falha).
- **Se a escrita do manifesto falhar** (passo 4): o espelho
  tem entradas que o manifesto não tem. A recuperação é
  reconstruir o manifesto a partir do espelho (escrever o
  arquivo do manifesto com os campos de conteúdo das entradas
  do espelho — sem o `publication_commit` — nenhuma entrada
  alterada) e retomar do passo 5.
- **Se a escrita do espelho falhar** (passo 3): nada foi
  escrito — abortar, liberar o bloqueio e tentar de novo na
  próxima execução. Nenhuma recuperação é necessária.
- **Precedência em caso de divergência:** quando manifesto e
  espelho divergem, o ESPELHO prevalece como registro do que
  foi checkpointado — ele é escrito primeiro, é append-only e
  está fora do repositório. O manifesto é reconstruído a partir
  dele. A divergência inversa (o manifesto ter entradas que o
  espelho não tem) é impossível por construção — se ocorrer, é
  edição manual ou adulteração: falha de integridade, decisão
  humana.

**Registros entre a verificação e a atualização do checkpoint:
não existem.** O bloqueio do passo 1 impede qualquer append
durante toda a operação, de modo que a ponta escrita no passo 3
é exatamente a ponta verificada no passo 2. Registros escritos
DEPOIS do checkpoint são legítimos e a ponta do banco avança
além dele — isso é esperado, não é divergência.

**Divergência legítima × adulteração.** A verificação NÃO
exige que a ponta atual seja igual ao checkpoint. Ela exige
que o PONTO do checkpoint esteja na cadeia: recalcula a cadeia
desde a gênese e confere que a linha de `seq` igual a `rows` do
checkpoint tem `record_hash` igual ao `last_record_hash` do
checkpoint. Se a cadeia é válida até esse ponto, tudo depois
dele são registros novos legítimos. É adulteração (falha) se:
a cadeia quebra em ou antes do ponto do checkpoint; `rows` do
banco é MENOR que `rows` do checkpoint (linhas sumiram); o
hash do checkpoint não aparece na cadeia; ou a ordenação por
`seq` está violada. Exceção: banco restaurado — a comparação
usa o checkpoint do backup, não o mais recente (§3.6,
pendência 3).

**Âncora externa independente (segunda revisão, pendência 6).**
O manifesto no git está fora do banco, mas dentro do mesmo
repositório — quem puder reescrever o histórico do git poderia
reescrever o manifesto junto. Por isso cada checkpoint tem uma
segunda âncora, fora do repositório:

- **Espelho externo:** `~/.orion-anchors/memory_checkpoints.json`,
  fora de `~/workspace/orion`, com os MESMOS campos de
  conteúdo do manifesto, MAIS o `publication_commit` (o vínculo
  de publicação, que existe SÓ no espelho — quarta revisão,
  ponto 1), atualizado na mesma operação `checkpoint()` (passo
  3 acima — o espelho é escrito ANTES do manifesto). O espelho
  é append-only: entradas nunca são removidas; a única edição
  permitida é o preenchimento do `publication_commit` depois
  do commit (passo 5). A verificação compara o arquivo do
  manifesto com o espelho (passo 4 abaixo) SÓ nos campos de
  conteúdo — um `publication_commit` nulo no espelho
  (publicação pendente, terceira revisão, ponto 3) NÃO é
  divergência, porque o manifesto nem tem esse campo. Se o
  manifesto estiver desatualizado em relação ao espelho, o
  espelho prevalece e o manifesto é reconstruído a partir dele
  (só os campos de conteúdo); se o manifesto tiver entradas que
  o espelho não tem, é falha de integridade. A reescrita do
  histórico do git é DETECTÁVEL por construção: se o manifesto
  perder uma entrada que o espelho ainda tem, a comparação
  falha.
- **Publicação nos relatórios de fase:** o hash do checkpoint
  mais recente de cada tabela é publicado em cada relatório de
  entrega de fase (documento entregue ao Kaua/Atlas, fora da
  máquina) — uma cópia em poder humano, fora do alcance de
  quem tem acesso ao repositório. Em caso de conflito entre
  manifesto e espelho, o hash publicado no último relatório de
  fase é o desempate, e a decisão é humana (Kaua/Atlas).
- **Higiene do git:** o manifesto só muda por commits
  dedicados (um commit = uma operação de checkpoint); nunca
  `amend` nem `rebase` sobre commits de manifesto já
  compartilhados. Um atacante teria de reescrever o banco, o
  manifesto no git, o espelho externo E os relatórios em poder
  humano — consistentemente — para falsificar um checkpoint sem
  deixar rastro.

**Verificação — `memory.verify_integrity() -> IntegrityReport`
(C10).** Procedimento, nesta ordem:

1. Para cada tabela append-only, percorre as linhas em ordem
   de `seq` crescente (chave de ordenação, §3.4) e confere que
   os `seq`s são consecutivos a partir de 1, sem saltos nem
   duplicatas (o `id` AUTOINCREMENT não é consultado — lacunas
   de `id` não são falha); recalcula `record_hash` a partir do JSON
   canônico de todos os campos persistidos exceto `record_hash`
   (inclui `created_at`, `prev_hash` e `seq`, §3.4); confere
   que `prev_hash` da linha de `seq = k` é o `record_hash` da
   linha de `seq = k − 1` (gênese = 64 zeros para `seq = 1`).
   Qualquer violação de ordenação é falha de integridade.
2. Confere as foreign keys (`PRAGMA foreign_key_check`) e
   confere que as cópias derivadas em `evaluations`
   (`total_return`, `profit_factor`, `expectancy`,
   `max_drawdown`, `n_trades`) são iguais aos valores de
   `metrics_json` — cópia divergente da fonte é falha, mesmo
   com a cadeia íntegra.
3. Para cada tabela, localiza o PONTO do checkpoint na cadeia:
   a linha de `seq` igual a `rows` do último checkpoint deve
   ter `record_hash` igual ao `last_record_hash` do checkpoint,
   e a cadeia deve ser válida até esse ponto; `rows` deve ser
   igual ao `seq` máximo da tabela no instante do checkpoint.
   Linhas após o ponto são registros novos legítimos (a ponta
   pode estar adiante do checkpoint). Falha se: a cadeia quebra
   em ou antes do ponto; `rows` do banco é menor que `rows` do
   checkpoint; o hash do checkpoint não aparece na cadeia; ou
   a ordenação por `seq` está violada. Exceção: banco
   restaurado — a comparação usa o checkpoint do backup, não o
   mais recente (§3.6, pendência 3).
4. Compara o arquivo do manifesto (`docs/memory_checkpoints.json`)
   com o espelho externo (`~/.orion-anchors/memory_checkpoints.json`)
   SÓ nos campos de conteúdo do checkpoint (o `publication_commit`
   existe só no espelho e é ignorado nesta comparação — quarta
   revisão, ponto 1): as entradas devem ser idênticas nesses
   campos. Um `publication_commit` nulo no espelho (publicação
   pendente, terceira revisão, ponto 3) NÃO é divergência — o
   commit pode estar atrasado em relação ao arquivo, e isso é
   registrado como pendência, não como falha. Se o manifesto
   estiver desatualizado em relação ao espelho, o espelho
   prevalece e o manifesto é reconstruído a partir dele (só os
   campos de conteúdo); se o manifesto tiver entradas que o
   espelho não tem, é falha de integridade (investigar antes de
   prosseguir; o hash publicado no último relatório de fase é o
   desempate).
5. Emite e persiste um `IntegrityReport` (`verdict` `ok` ou
   `falha`, com a lista de divergências). Em caso de falha, a
   memória entra em modo somente-leitura até decisão humana
   (Kaua/Atlas) — nenhum append novo é aceito sobre um histórico
   suspeito (§3.6).

### 3.5 Mapeamento tabelas ↔ contratos (correção 3)

Regra de completude: **nenhum campo de tabela sem contrato,
nenhum campo de contrato sem tabela.** Campos de envelope
(`record_hash`, `prev_hash`, `created_at`, `correction_of`)
pertencem à camada de persistência — o "envelope" de todo
registro append-only — e não a contratos de negócio; TODOS eles
(exceto o próprio `record_hash`) entram no cálculo do hash
(§3.4, segunda revisão, pendência 1). A coluna `seq` (§3.4,
terceira revisão, ponto 2; coluna explícita em TODAS as tabelas
append-only, inclusive nas de log, quarta revisão, ponto 3)
também pertence à camada de persistência e também entra no
hash. Campos marcados como
"derivado" são calculados por consulta, não armazenados duas
vezes. Duas exceções documentadas (não são órfãos):
`MarketBar`/`SeriesManifest` (C1) e `Signal` (C11) são
transitórios e não têm tabela — as barras vivem nos arquivos de
histórico + manifestos, os sinais são reconstruíveis (§2.12).

Nota (segunda revisão, pendência 4): `ExperimentRecord.status`
e `IntegrityReport.verdict` são fatos fixados no momento do
append e nunca mudam — não são estados que evoluem, portanto
não usam log de eventos. Só estados que EVOLUEM no tempo têm
log: estratégias (C13) e hipóteses (C15).

| Tabela | Contrato | Mapeamento campo a campo |
|---|---|---|
| `trades` | C3 `TradeRecord` | 1:1 em todos os campos de negócio; `fee_pct`/`slippage_bps` = `costs` achatado; envelope: `record_hash`, `prev_hash`, `correction_of`, `created_at` |
| `strategy_versions` | C12 `StrategyVersion` | 1:1 em todos os campos (`parameters_json` ↔ `parameters`, `required_indicators_json` ↔ `required_indicators`); sem campo de estado (§4.2); envelope: `record_hash`, `prev_hash`, `created_at` |
| `strategy_states` | C13 `StrategyState` | `id` ↔ `state_id` (identificador interno, sem significado de ordenação); `seq` = chave de ordenação da cadeia (§3.4); demais campos 1:1; envelope: `record_hash`, `prev_hash`, `created_at` |
| `contexts` | C2 `MarketContext` | 1:1 em todos os campos; envelope: `record_hash`, `prev_hash`, `correction_of`, `created_at` |
| `evaluations` | C4 `EvaluationRecord` | 1:1 em todos os campos (inclui `experiment_id`, `warm_up`, `min_warm_up`, `periods_per_year`); `metrics_json` ↔ `Metrics` (todos os campos); `bootstrap_json` ↔ `BootstrapResult`; `fee_pct`/`slippage_bps` = `costs` achatado; `total_return`, `profit_factor`, `expectancy`, `max_drawdown`, `n_trades` = cópias derivadas de `metrics_json` (consulta rápida — nunca fonte de verdade); envelope: `record_hash`, `prev_hash`, `correction_of`, `created_at` |
| `hypotheses` | C5 `HypothesisRecord` | 1:1 em todos os campos; `approval_criteria_json` ↔ `approval_criteria`; `experiment_ids` = DERIVADO (consulta reversa em `experiments.hypothesis_id`), não é coluna; SEM campo de estado (derivado de `hypothesis_states`, §2.16); envelope: `record_hash`, `prev_hash`, `created_at` |
| `hypothesis_states` | C15 `HypothesisState` | `id` ↔ `state_id` (identificador interno, sem significado de ordenação); `seq` = chave de ordenação da cadeia (§3.4); demais campos 1:1; envelope: `record_hash`, `prev_hash`, `created_at` |
| `experiments` | C8 `ExperimentRecord` | 1:1 em todos os campos; `costs_json` ↔ `costs`; `result_summary_json` ↔ `result_summary`; envelope: `record_hash`, `prev_hash`, `created_at` |
| `learnings` | C5 `LearningRecord` | 1:1 em todos os campos; `evidence_refs_json` ↔ `evidence_refs`; envelope: `record_hash`, `prev_hash`, `created_at` |
| `recommendations` | C6 `RecommendationRecord` | 1:1 em todos os campos; `evidence_json` ↔ `evidence_summary`; envelope: `record_hash`, `prev_hash`, `created_at` |
| `approvals` | C7 `ApprovalRecord` | 1:1 em todos os campos; `evidence_refs_json` ↔ `evidence_refs`; envelope: `record_hash`, `prev_hash`, `created_at` |
| `performance` | C14 `PerformanceSnapshot` | 1:1 em todos os campos; envelope: `record_hash`, `prev_hash`, `created_at` |
| `analysis_reports` | C9 `AnalysisReport` | 1:1 em todos os campos; `findings_json` ↔ `findings`; `evaluation_ids_json` ↔ `evaluation_ids`; envelope: `record_hash`, `prev_hash`, `created_at` |
| `integrity_reports` | C10 `IntegrityReport` | 1:1 em todos os campos; `tables_json` ↔ `tables`; `mismatches_json` ↔ `mismatches`; envelope: `record_hash`, `prev_hash`, `created_at` |
| `schema_meta` | — (infraestrutura, §3.1) | `key`/`value` = versão de esquema e metadados de migração; não é fato de negócio |
| — (sem tabela) | C1 `MarketBar`, `SeriesManifest` | Transitórios: barras vivem nos arquivos de histórico + manifestos JSON, não no banco de memória |
| — (sem tabela) | C11 `Signal` | Transitório: reconstruível a partir de estratégia + indicadores + `git_commit` (§2.12) |

Verificação da Fase 2: teste automatizado que compara o
esquema real do SQLite com esta tabela (toda coluna mapeada,
todo campo de contrato coberto) — divergência é falha de teste.

### 3.6 Backup, restauração e verificação periódica (correção 5)

O SQLite vive em `storage/`, fora do git (§3.1). Sem backup, a
perda do arquivo é a perda de toda a memória. Política:

**Backup (snapshots).**
- Modo WAL (§3.1) com `PRAGMA synchronous = FULL`. Antes de
  cada snapshot, executar `PRAGMA wal_checkpoint(TRUNCATE)` para
  obter um arquivo consistente (sem `-wal` pendente).
- Destino: `storage/memory/backups/orion_memory_AAAAMMDD-HHMMSS.sqlite`
  (fora do git, dentro de `storage/`).
- Frequência: após cada lote de experimentos e, no mínimo, uma
  vez por dia em uso. O snapshot é tirado IMEDIATAMENTE APÓS o
  checkpointing, como parte do mesmo fluxo pós-lote: verificar
  (`verify_integrity()`) → checkpoint (`memory.checkpoint()`:
  manifesto + espelho + commit) → snapshot. Assim, todo backup
  nasce vinculado ao checkpoint que corresponde exatamente à
  sua ponta.
- Retenção: os últimos 30 snapshots diários + um snapshot por
  entrega de fase, guardado indefinidamente.
- Todo backup é verificado ANTES de ser declarado bom: cópia
  aberta em modo somente-leitura, `PRAGMA integrity_check` +
  `verify_integrity()` completo (§3.4). Backup que falha na
  verificação é descartado e registrado.
- **Vínculo backup ↔ checkpoint (segunda revisão, pendência
  3).** Cada snapshot tem um sidecar ao lado dele,
  `orion_memory_AAAAMMDD-HHMMSS.checkpoint.json`, que registra
  o checkpoint vigente no momento do snapshot: `backup_id`,
  `created_at`, `checkpoint_id`, por tabela (`last_row_id`,
  `last_record_hash`, `rows`), `integrity_report_id`. O sidecar
  registra SÓ o conteúdo do checkpoint (quarta revisão, ponto
  1): o vínculo de publicação (qual commit publicou aquele
  checkpoint) não vive no sidecar — ele é consultado no espelho
  externo (`publication_commit`), se necessário. O sidecar é a prova de qual checkpoint aquele
  backup corresponde — um backup anterior ao último checkpoint
  do manifesto continua verificável contra o SEU checkpoint.

**Restauração.**
1. Parar todos os escritores do núcleo.
2. Preservar o arquivo corrompido/suspeito (renomear, nunca
   apagar — ele é evidência).
3. Copiar o backup bom mais recente sobre o arquivo vivo.
4. Rodar `PRAGMA integrity_check` + `verify_integrity()` e
   comparar a ponta com o checkpoint registrado no SIDECAR
   daquele backup — NÃO com o último checkpoint do manifesto
   no git. Um backup anterior ao último checkpoint estará
   legitimamente atrás dele; isso NÃO é falha. A ponta
   restaurada deve ser EXATAMENTE igual à ponta do sidecar
   (o snapshot foi tirado logo após o checkpointing). Se
   divergir, tentar o backup anterior. Se o checkpoint do
   sidecar não existir no manifesto em disco, conferir no
   espelho externo (§3.4) — o espelho prevalece; um
   `publication_commit` nulo no espelho (publicação pendente, terceira revisão,
   ponto 3) não é divergência. Se o manifesto tiver entradas
   que o espelho não tem, NÃO retomar — decisão humana
   (Kaua/Atlas).
5. Após a restauração bem-sucedida e ANTES de retomar os
   appends, escrever um checkpoint pós-restauração
   (`restored_from_backup` = `backup_id`, com referência ao
   registro de restauração) capturando a ponta restaurada, e
   atualizar manifesto + espelho + commit. Sem isso, as
   verificações seguintes comparariam o banco restaurado com
   entradas de checkpoint posteriores à restauração, que se
   referem a linhas que não existem mais.
6. Registrar a restauração em `docs/memory_restores.md`
   (versionado no git): data, backup usado, motivo, resultado da
   verificação. A restauração NÃO pode ser registrada dentro do
   banco restaurado — o registro vive fora dele.

**Verificação periódica.**
- `verify_integrity()` roda após cada execução do laboratório
  e, no mínimo, uma vez por semana; cada execução persiste um
  `IntegrityReport` (C10). Após cada execução do laboratório,
  o fluxo é `memory.checkpoint()` (verificação + checkpoint +
  espelho + commit, §3.4) e em seguida o snapshot de backup.
- Em caso de falha, a memória entra em modo somente-leitura até
  decisão humana (Kaua/Atlas) — nenhum append novo é aceito
  sobre um histórico suspeito.

**Falha durante gravações.**
- Um append = uma transação (`BEGIN IMMEDIATE` ... `COMMIT`);
  qualquer erro faz `ROLLBACK` — nunca há meia-gravação
  confirmada.
- WAL + `synchronous = FULL`: uma gravação interrompida (queda
  de energia, processo morto) é descartada na reabertura; o
  registro parcial não entra na cadeia.
- Se o arquivo ficar corrompido mesmo assim, a cadeia de hashes
  detecta (o hash do registro parcial não confere) e o caminho é
  a restauração (§3.6), nunca a "correção" manual de linhas.

## 4. Estrutura da biblioteca de estratégias

### 4.1 Registro

Uma estratégia só existe no núcleo quando registrada em
`strategy_versions` com todos os campos obrigatórios:

| Campo | Conteúdo | Exemplo (TrendRSI v1) |
|---|---|---|
| `strategy_name` | identificador curto, único | `trend_rsi` |
| `version` | versão semântica | `v1.0.0` |
| `rule_text` | regra exata, em texto | "BUY: EMA9 > EMA21 e 30 < RSI14 < 70 e volume_ratio >= 0,5; SELL: EMA9 < EMA21; NaN -> WAIT" |
| `parameters_json` | parâmetros fixos | `{"ema_fast": 9, "ema_slow": 21, "rsi_period": 14, "rsi_low": 30, "rsi_high": 70, "min_volume_ratio": 0.5}` |
| `required_indicators_json` | colunas exigidas | `["ema9", "ema21", "rsi14", "volume_ratio"]` |
| `signal_fn` | função de sinais (referência, sem copiar o código) | `strategies.trend_rsi.generate_signals` |
| `warm_up_lookback` | maior lookback da regra | 21 (EMA21) |
| `git_commit` | commit do código no registro | `12d78c6` (ou posterior) |

Não há campo de estado nesta tabela (correção 1): o estado atual
de uma versão é derivado exclusivamente do log `strategy_states`
(§4.2). O contrato correspondente é C12 `StrategyVersion` (§2.13).

Funções (especificação): `library.registrar(version:
StrategyVersion) -> None` (recusa duplicata de
`(strategy_name, version)`); `library.obter(name, version) ->
StrategyVersion`; `library.listar(status=None) -> list` (o filtro
por estado usa o estado DERIVADO do log, §4.2); `library.estado_atual(name, version) -> str`.

### 4.2 Os 5 estados e as transições

Estados: `NOVA`, `EM INVESTIGACAO`, `VALIDADA`, `REPROVADA`,
`EM MONITORAMENTO`.

**O estado é um fato derivado, não um campo (correção 1).** Não
existe coluna de estado em `strategy_versions` e nenhuma
função atualiza estado em lugar nenhum: uma mudança de estado
é um EVENTO append-only em `strategy_states` (contrato C13
`StrategyState`, §2.14), sempre com `approval_id`. O estado
atual de uma versão é definido como o `new_state` do evento de
maior `seq` para aquele (`strategy_name`, `version`); sem
eventos, a versão não tem estado (registro incompleto — o
registro inicial sempre cria o primeiro evento, §4.4).
Função (especificação): `library.mudar_estado(name, version,
new_state, approval_id) -> StrategyState` — valida a transição
permitida, insere o evento e devolve o evento; nunca altera
linha existente.

Transições permitidas (todas exigem `ApprovalRecord`):

```text
NOVA -> EM INVESTIGACAO   (há sinais interessantes, faltam evidências)
NOVA -> REPROVADA         (falhou nos critérios sem chegar a investigar)
EM INVESTIGACAO -> VALIDADA      (passou em todos os critérios pré-definidos, §4.3)
EM INVESTIGACAO -> REPROVADA    (falhou em qualquer critério)
VALIDADA -> EM MONITORAMENTO     (entra em acompanhamento contínuo)
EM MONITORAMENTO -> VALIDADA     (volta a VALIDADA após revisão, sem mudar a versão)
EM MONITORAMENTO -> REPROVADA    (perdeu a validade — ex.: mercado mudou)
VALIDADA -> REPROVADA            (perdeu a validade)
REPROVADA -> (nenhuma)          (estado final; nova tentativa exige NOVA VERSÃO)
```

Regras: `REPROVADA` é final para aquela versão; `VALIDADA` pode
perder a validade; nenhuma transição é automática (o motor de
aprendizado propõe, a governança aprova); nenhuma classificação
significa garantia de lucro.

### 4.3 Critérios de aprovação (VALIDADA)

Critérios pré-definidos, todos obrigatórios, medidos no segmento
de desenvolvimento (nunca no holdout sem autorização):

| Critério | Limiar | Fonte |
|---|---|---|
| Expectância líquida | > 0 por trade | `metrics.expectancy` |
| Profit Factor | > 1,2 | `metrics.profit_factor` |
| Walk-forward | ≥ 20 trades no teste; média dos testes > 0; maioria das janelas lucrativa | `walk_forward_lab` summary |
| R1 | p ajustado por Bonferroni (família `2m`) < 0,05 (1000 sims, sementes fixas); p bruto e Holm reportados como sensibilidade | `r1_pvalue` |
| Bootstrap | IC 90% FIXO com limite inferior > 0 (≥ 12 meses); IC no nível `1 − 0,05/(2m)` reportado como sensibilidade | `block_bootstrap_expectancy` |
| Calmar | > 0 | `metrics.calmar_ratio` |
| Custos | viável após fee 0,1%/lado + 5 bps | `Costs` da avaliação |
| Regimes | avaliado por regime (tendência/consolidação) | `analyzer` por `MarketContext` |
| Amostra | ≥ 20 trades no teste | `metrics.n_trades` |
| Múltiplas tentativas | família de `2m` valores-p (`m` combinações × 2 testes) declarada antes; Bonferroni/Holm aplicados aos valores-p (binomial complementar E R1); ICs de Wilson no nível `1 − 0,05/(2m)` | `family_m` |

O valor-p binomial é métrica complementar (ressalva do Atlas) e
NÃO aprova estratégias.

**Procedimento de correção por múltiplas tentativas (terceira
revisão, ponto 1; família redefinida na quarta revisão, ponto
2 — detalhamento em §5.7).** A família controlada é de `2m`
valores-p: cada combinação contribui com DOIS testes — o
valor-p binomial complementar E o valor-p R1 — e `m` é o
número de combinações da rodada, declarado antes de rodar.
Para cada valor-p: `p_adj = min(1, p·2m)` (Bonferroni), com
Holm calculado sobre o conjunto completo dos `2m` valores-p
brutos ordenados, como verificação secundária. O critério de
aprovação usa o valor AJUSTADO: o R1 só conta como evidência
se `p_adj < 0,05`. O valor-p bruto e o Holm são registrados
junto (sensibilidade) — nunca substituem o ajustado na
decisão. Os intervalos de confiança de Wilson (`win_rate_ci`,
§2.4) usam o nível `1 − 0,05/(2m)`. O bootstrap é a exceção
declarada: o seu IC de aprovação é FIXO em 90% (nível
especificado na EXP-0 e usado na EXP-1 e na EXP-2), com limite
inferior > 0; o IC no nível ajustado `1 − 0,05/(2m)` é
calculado e registrado como sensibilidade, não como critério.
Motivo: o bootstrap estima a distribuição amostral da
expectância de UMA estratégia; a correção por família já é
carregada pelos valores-p (R1 e binomial) — ajustar também o
nível do bootstrap contaria a família duas vezes.
**Coerência com o executado:** na EXP-1, o Bonferroni (m = 14)
foi aplicado só aos binomiais e os valores-p R1 foram
registrados brutos (menor: 0,1528, BTC 1d TrendRSI); sob a
regra nova (família de 28 valores-p), os valores-p R1
ajustados da EXP-1 são todos 1,0000 (0,1528 × 28 = 4,2784 →
`min(1, ·)` = 1,0) e os binomiais ajustados continuam 1,0000
(já eram 1,0000 com m = 14; multiplicar por 2m só pode
aumentá-los, com teto em 1,0). Na EXP-2 (m = 1, família de 2
valores-p) o R1 ajustado é `min(1, 0,7433 × 2)` = 1,0000
(antes: 0,7433 com m = 1) e o binomial continua 1,0000 —
nenhum veredito muda, porque nenhuma estratégia foi aprovada
em nenhuma das duas. Os números registrados permanecem como
foram executados; a regra nova vale para as aprovações
futuras. A aprovação é registrada em `strategy_states` com o
`approval_id` e as referências das avaliações que a sustentam.

### 4.4 Registro inicial (semente da Fase 2 — sem modificar o código)

As três estratégias existentes entram na biblioteca com o estado
atual, exatamente como estão nos registros de 06/12/2026. O
registro de cada uma cria a linha em `strategy_versions` (sem
campo de estado) E o primeiro evento em `strategy_states`
(`old_state = None`, `new_state` = estado atual, `approval_id`
= aprovação da semente, registrada em `approvals` com escopo
`nova_versao`).

**Coerência de escopos (segunda revisão, pendência 5).** O
registro inicial é UM ÚNICO ATO, coberto por UM ÚNICO
`ApprovalRecord` de escopo `nova_versao`: esse escopo autoriza
a criação da linha da versão E, atomicamente no mesmo ato, o
seu primeiro evento de estado (`old_state = None`). O estado
inicial faz parte da criação da versão — não é uma "transição",
porque não há estado anterior do qual transitar. Se qualquer
parte do ato falhar, nenhuma das duas linhas é persistida
(transação única). Transições POSTERIORES (qualquer evento com
`old_state` diferente de `None`) usam o escopo
`mudanca_estado_estrategia` (§2.7, §4.2), cada uma com o seu
próprio `ApprovalRecord`. Não há contradição entre os dois
escopos: `nova_versao` = criação + estado inicial;
`mudanca_estado_estrategia` = toda mudança de estado posterior.

| Nome / versão | Estado | Justificativa (evidência existente) |
|---|---|---|
| `trend_rsi` / `v1.0.0` | `REPROVADA` | EXP-1: dev −53,64%, PF 0,79, 379 trades, expectância −0,17%, R1 p = 0,5055, bootstrap IC 90% [−0,36%, +0,03%] |
| `macd` / `v1.0.0` | `EM INVESTIGACAO` | EXP-1: dev +48,27%, PF 1,31, 72 trades, expectância +0,73%, R1 p = 0,2517; WF 53 trades, PF 1,70, 2/6 janelas; bootstrap [−0,59%, +2,14%] — sem vantagem demonstrada |
| `trend_rsi_breakout` / `v2.0.0` | `REPROVADA` | EXP-2: 224 trades, −44,31%, PF 0,73, expectância −0,23%, R1 p = 0,7433; WF 163 trades, PF 0,82, 2/6 janelas |

A V2 permanece registrada como hipótese testada e refutada — é
aprendizado, não lixo. Nenhuma das três é alterada: o registro
aponta para o código existente (`strategies/trend_rsi.py`,
`strategies/macd.py`, `strategies/trend_rsi_breakout.py`).

## 5. Regras de versionamento e integridade

### 5.1 Versionamento de estratégias

- Versão = `v<major>.<minor>.<patch>` (ex.: `v1.0.0`). Mudança
  de regra ou de parâmetro = nova versão; correção de bug na
  implementação da mesma regra = `patch` novo, com o bug
  documentado no registro.
- Nunca editar uma versão registrada: `strategy_versions` é
  append-only; o par (`strategy_name`, `version`) é único.
- O código da estratégia vive em `strategies/` e é versionado
  pelo git; o registro na biblioteca aponta o `git_commit`.

### 5.2 Versionamento do código e dos dados

- Todo `EvaluationRecord`, `TradeRecord` e `ExperimentRecord`
  carrega `git_commit` (D10). Resultado sem commit é inválido
  para auditoria.
- O esquema do SQLite é versionado (`PRAGMA user_version` +
  `schema_meta`); migrações append-only.
- `pandas_version` e `python_version` são campos obrigatórios
  de `EvaluationRecord` (o snapshot de 2 anos não os tinha — a
  lacuna não se repete).

### 5.3 Sem lookahead

- Indicadores são causais: `compute_all` usa só dados até a
  linha; sinais usam a linha anterior quando há cruzamento
  (`macd.py` usa `shift(1)`).
- Sinal na linha `i` executa no close da linha `i+1`
  (`backtest._run`).
- Warm-up: `warm_up` = maior lookback (piso 35; 200 se
  SMA200/EMA200; mínimo de laboratório `LAB_MIN_WARM_UP = 200`);
  candles de warm-up nunca são pontuados; a tolerância de
  igualdade de indicadores é 1e-6, comprovada por
  `indicators/warmup.py` (não assumida).
- Contexto: só linhas `<= as_of`; estatísticas de referência
  com janelas expansivas (§2.2).

### 5.4 Separação dev / validação / holdout

- Desenvolvimento: 24 meses; holdout: últimos 12 meses;
  warm-up: 250 candles antes do desenvolvimento
  (`split_development`, plano §2.2).
- **2 anos não bastam (terceira revisão, ponto 4).** A divisão
  acima exige 24 + 12 = 36 meses de histórico MAIS 250 candles
  de warm-up antes do desenvolvimento — cerca de 4 anos de
  coleta. Um histórico de 2 anos (730 dias) não comporta a
  divisão: faltariam os 12 meses de holdout. Por isso a coleta
  de referência é `period="4y"` e todos os exemplos deste
  documento usam `period="4y"` (§2.1, §2.8, §8.1). O histórico
  de 2 anos existe como referência legada (EXP-0 e reavaliação
  de 2 anos) e NÃO sustenta a divisão dev/holdout.
- O holdout é default-deny (D5): o adaptador A7 recusa leitura
  sem `ApprovalRecord` de escopo `abertura_holdout`; toda
  tentativa é registrada em `approvals` (permitida ou negada).
- Validação ≠ holdout: a validação do lab usa o desenvolvimento
  (walk-forward lab); o holdout só é tocado uma vez, com
  autorização, para validar um candidato que cumpriu os
  critérios (§4.3).

### 5.5 Não misturar bases de proventos

- Todo `MarketBar` carrega `proventos` (`n/a` cripto,
  `price_only` Brapi, `adjusted` Yahoo).
- Comparações de retorno entre séries só valem dentro da mesma
  base; qualquer agregação que cruze `price_only` com
  `adjusted` deve declarar a diferença no relatório.
- PETR4/VALE3 = `price_only`; HGLG11/MXRF11 = `adjusted`.

### 5.6 Tabela central de anualização (D8)

| Série | `periods_per_year` |
|---|---|
| BTC 1h | 8760 |
| BTC 1d | 365 |
| ETH 1d | 365 |
| PETR4 1d | 252 |
| VALE3 1d | 252 |
| HGLG11 1d | 252 |
| MXRF11 1d | 252 |

Regra: `compute_metrics` recebe o ppy desta tabela (via
`EvaluationRecord.periods_per_year`), nunca de literal no
código do núcleo. O snapshot antigo de 2 anos usou 252 para
cripto diário — os valores dele não são importados.

### 5.7 Controle de múltiplas tentativas (redefinido na terceira revisão, ponto 1; família redefinida na quarta revisão, ponto 2)

Regra de aprovação e sensibilidade, sem contradição com §4.3:

- **Qual família é controlada.** `m` é o número de
  combinações da rodada, declarado ANTES de rodar (todas as
  combinações avaliadas, incluindo descartadas). Adicionar
  combinação depois exige recontar `m` e recorrigir tudo. A
  família controlada tem tamanho **`m' = 2m`**: cada
  combinação contribui com DOIS valores-p — o binomial
  complementar E o R1 — e os dois entram na mesma família,
  porque os dois alimentam a mesma decisão de aprovação. A
  alternativa (duas famílias separadas, uma para os binomiais
  e outra para os R1, cada uma controlada a 0,05) foi
  descartada: ela deixaria a probabilidade de falso positivo
  da rodada chegar a ~1 − (1 − 0,05)² ≈ 0,0975, quase o dobro
  do nível declarado. Com uma única família de `2m` testes, a
  probabilidade de qualquer falso positivo na rodada fica ≤
  0,05. `family_m` (C4, C8) continua registrando `m` (nº de
  combinações); o tamanho da família controlada, `2m`, é
  derivável dele.
- **Valores-p (decisão):** Bonferroni (`p_adj = min(1, p·2m)`)
  aplicado a TODOS os valores-p da rodada — o valor-p binomial
  complementar E o valor-p R1 de cada combinação — e Holm
  calculado sobre o conjunto completo dos `2m` valores-p
  brutos ordenados, como verificação secundária. O critério de
  aprovação usa o valor AJUSTADO: o R1 só é evidência a favor
  se `p_adj < 0,05`. O valor-p bruto e o Holm são registrados
  junto (sensibilidade). O valor-p binomial ajustado continua
  complementar (ressalva do Atlas) e NÃO aprova estratégias,
  sozinho ou corrigido.
- **Intervalos de confiança de Wilson (decisão):** o
  `win_rate_ci` (§2.4) é reportado no nível `1 − 0,05/(2m)` —
  é o IC associado a um valor-p da família, e por isso carrega
  a mesma correção. O nível é derivável do `family_m`
  registrado (`1 − 0,05/(2m)`), por isso não precisa de campo
  próprio no contrato.
- **Bootstrap (decisão com nível FIXO):** o IC de aprovação do
  bootstrap é FIXO em 90% (nível especificado na EXP-0 e usado
  na EXP-1 e na EXP-2), com limite inferior > 0 e mínimo de 12
  meses de entrada. O IC no nível ajustado `1 − 0,05/(2m)` é
  calculado pelo laboratório e registrado como SENSIBILIDADE
  (no `result_summary` do `ExperimentRecord` e no
  `AnalysisReport`), nunca como critério de aprovação. Motivo:
  o bootstrap estima a distribuição amostral da expectância de
  uma estratégia; a correção por família já é carregada pelos
  valores-p (R1 e binomial) — ajustar também o nível do
  bootstrap contaria a família duas vezes.
- **O que é regra e o que é sensibilidade:** aprovação = R1 com
  `p_adj < 0,05` + bootstrap IC 90% com limite inferior > 0 +
  demais critérios da §4.3. Sensibilidade (registrada, nunca
  decisória) = valor-p R1 bruto, Holm, IC de bootstrap no nível
  `1 − 0,05/(2m)`, e a reavaliação com a família ampliada (ex.:
  m = 15 na EXP-2 — a variante m = 1 somada à família m = 14
  da EXP-1 — família controlada de 30 valores-p). O
  `EvaluationRecord.bootstrap` (§2.4) guarda o IC 90% de
  aprovação; o IC ajustado vive no relatório de análise, não
  no registro de avaliação.
- Toda hipótese testada é registrada em `hypotheses` e
  `experiments`, inclusive as refutadas.
- **Coerência com o executado:** na EXP-1 o Bonferroni (m = 14)
  foi aplicado só aos binomiais e os valores-p R1 foram
  registrados brutos; sob a regra nova (família de 28
  valores-p), todos os valores-p R1 ajustados da EXP-1 são
  1,0000 (menor bruto 0,1528 × 28 = 4,2784) e os binomiais
  ajustados continuam 1,0000 (já eram 1,0000 com m = 14;
  multiplicar por 2m só pode aumentá-los, com teto em 1,0).
  Na EXP-2 (m = 1, família de 2 valores-p) o R1 ajustado é
  `min(1, 0,7433 × 2)` = 1,0000 (antes: 0,7433 com m = 1) e o
  binomial continua 1,0000. Nenhum veredito muda; os números
  permanecem como foram executados.

### 5.8 Real × simulado

- `TradeRecord.origin` é obrigatório: `simulada` ou `real`.
- Consultas de desempenho filtram por `origin`; nenhuma
  métrica mistura as duas origens sem declarar.
- Operações reais não existem no projeto (nenhuma corretora
  conectada); o campo existe para o futuro, com autorização.

### 5.9 Reprodutibilidade

- Mesma entrada + mesma configuração + mesma semente =
  resultado idêntico (G0).
- Sementes fixas e registradas: R1 (base 42; V2 com offset
  +1000 no EXP-2), bootstrap (seed 7 no EXP-2; padrão 0).
- Legacy: `scripts/legacy_check.py` reproduz o snapshot
  histórico (14/14, tolerância relativa 1e-9 no capital final);
  o modo legacy nunca se mistura com o modo lab.

## 6. Plano de integração por adaptadores

Um adaptador por fonte. O adaptador traduz a API existente para
os contratos da §2, sem alterar o módulo de origem. Nenhum
adaptador executa experimento por conta própria — ele só é chamado
pelo laboratório ou pelo coletor.

| # | Adaptador | Fonte existente (não modificada) | O que entrega ao núcleo |
|---|---|---|---|
| A1 | `adapters/history.py` | `data/history.py`: `load_history(source, symbol, timeframe, period)` → `(df, manifest)`; `fetch_coinbase_history`, `fetch_b3_history` | `list[MarketBar]` + `SeriesManifest`. Regra: `period="4y"` só entrega o desenvolvimento (truncado em `dev_end_idx`); o holdout passa pela porta D5. |
| A2 | `adapters/indicators.py` | `indicators/compute.py`: `compute_all(df, min_rows=35)` → df + 11 colunas (`ema9`, `ema21`, `rsi14`, `macd`, `macd_signal`, `macd_hist`, `volume_sma20`, `volume_ratio`, `obv`, `vwap`, `volume_zero`); `indicators/trend.py`: ADX(14) (`adx`, `plus_di`, `minus_di`) — fora do `compute_all`, só para contexto/diagnóstico | DataFrame com indicadores + `warnings` (ex.: `volume_zero`); ADX separado, com origem declarada. |
| A3 | `adapters/strategies.py` | `strategies/trend_rsi.py::generate_signals` (exige `ema9, ema21, rsi14, volume_ratio`), `strategies/macd.py::generate_signals` (exige `macd, macd_signal`), `strategies/trend_rsi_breakout.py::generate_signals` (Donchian 20) | Série de `Signal` (C11, §2.12: `BUY`/`SELL`/`WAIT`) + verificação de indicadores exigidos (falta → erro, nunca WAIT silencioso). |
| A4 | `adapters/backtest.py` | `strategies/backtest.py`: `run_backtest(df, initial_capital=10000.0, fee_pct=0.0, slippage_bps=0.0, warm_up=0, min_warm_up=None)`; `evaluate_strategy(..., split=0.7, ...)` → `{"full", "in_sample", "out_sample"}` | `list[TradeRecord]` (mapeamento 1:1 da §2.3) + resultado bruto do backtest (equity MTM separada da liquidação: `final_capital_mark_to_market`, `final_capital`, `liquidation_cost`). |
| A5 | `adapters/walkforward.py` | `strategies/walkforward.py`: `walk_forward(...)` e `walk_forward_lab(df, signal_fn, train_size, test_size, warm_up=200, min_warm_up=200)` → `{"windows", "summary", "warm_up"}` | Janelas + `summary` (chaves: `n_windows`, `test_total_trades`, `test_mean_return`, `test_median_return`, `test_profitable_windows`, `test_pooled_win_rate`, `test_pooled_profit_factor`). No lab, `train` é `None` e os indicadores são recalculados por janela. |
| A6 | `adapters/statistics.py` | `strategies/metrics.py`: `compute_metrics(result, periods_per_year, risk_free_rate)`; `strategies/r1.py`: `generate_random_entries(n_rows, durations, seed)`, `r1_pvalue(...)`; `strategies/bootstrap.py`: `block_bootstrap_expectancy(trade_returns, entry_months, n_resamples=10000, seed=0, ci=0.90)` (mínimo 12 meses) | `Metrics` (§2.4), valor-p R1 bruto e ajustado por Bonferroni (família `2m`, §5.7), bootstrap IC 90% (aprovação) + IC no nível `1 − 0,05/(2m)` (sensibilidade), Bonferroni/Holm. |
| A7 | `adapters/holdout.py` | `strategies/holdout.py`: `split_development(df, warm_up=250, dev_months=24, holdout_months=12)` → `(dev_start_idx, dev_end_idx)`; `prepare_segment(df, start, end, warm_up)`; `holdout_split(df, warm_up, holdout_frac=0.4)` | Segmentos de desenvolvimento (único uso padrão). **Porta default-deny (D5):** qualquer acesso a linhas `>= dev_end_idx` exige `ApprovalRecord` de escopo `abertura_holdout`; sem ele, `PermissionError` e registro da tentativa negada. |
| A8 | risco | `risk/` (`limits.py`, `guards.py`, `manager.py`, `sizing.py`) | **NÃO EXISTE na Fase 2.** Nenhum adaptador. `RiskLimits` (1%/trade, perda diária 2%, SL 2%, TP 4%, exposição 100%, drawdown 10%, máx. 3 posições) consta só como referência documental (§1.4). Ativação exige autorização formal separada do Atlas. |

Ordem de construção (Fase 2, a autorizar): A1 → A2 → A3 → A4 →
A5 → A6 → A7. Cada adaptador é entregue com testes contra os
resultados já conhecidos (ex.: A4 deve reproduzir o backtest
legado 14/14 antes de ser aceito).

## 7. Dependências

### 7.1 O que cada módulo precisa

| Módulo | Depende de (módulo) | Depende de (existente) | Não pode depender de |
|---|---|---|---|
| 1. Coletor | — | A1 (`load_history`, manifestos) | estratégias, memória (só entrega dados) |
| 2. Contextualizador | 1. Coletor (via C1) | A2 (`compute_all`, ADX) | biblioteca, seletor, lab |
| 3. Registro de operações | 4. Memória (append) | A4 (trades do backtest) | seletor, motor de aprendizado |
| 4. Memória central | — (só `contracts.py` + `sqlite3`) | — | qualquer outro módulo do núcleo (ela é a base) |
| 5. Biblioteca | 4. Memória (leitura/escrita de versões e eventos de estado); 10. Governança (aprovações) | A3 (referência às `generate_signals`) | lab, seletor, motor |
| 6. Analisador | 4. Memória (leituras); 2. Contextualizador (via C2) | A6 (`compute_metrics`) | lab (não executa validação), seletor |
| 7. Motor de aprendizado | 6. Analisador; 4. Memória (leitura + append de hipótese) | — | lab (não testa), biblioteca (não muda estado), `risk/` |
| 8. Laboratório | 5. Biblioteca (versão a validar); A4/A5/A6/A7; 4. Memória (append de avaliação/experimento) | backtest, walk-forward, R1, bootstrap, holdout | seletor, motor (não formula hipótese) |
| 9. Seletor | 2. Contextualizador; 5. Biblioteca (só VALIDADA/EM MONITORAMENTO); 4. Memória (avaliações) | — | lab (não valida), motor, `risk/` |
| 10. Governança | 4. Memória (log de aprovações) | — | `risk/` (D6), estratégias (não altera regra) |

### 7.2 Regras de dependência

- **Direção única:** adaptadores → módulos existentes; módulos
  do núcleo → contratos; ninguém importa internals de outro
  módulo. `core/contracts.py` não importa nada do núcleo.
- **A memória não depende de ninguém** (só de `sqlite3` e dos
  contratos): se a memória cair, nada funciona — por isso ela é
  a primeira a ser construída e testada na Fase 2.
- **O laboratório é o único que chama backtest/WF/R1/bootstrap.**
  Analisador e seletor só leem resultados já registrados.
- **O motor de aprendizado nunca escreve em `strategy_versions`
  nem em `trades`.** Ele só propõe (`HypothesisRecord`).
- **Nenhum módulo importa `scripts/`.** Scripts de experimento
  são ferramentas de execução, não dependências.

## 8. Fluxos de dados

### 8.1 F1 — Ingestão (coletor → contexto → memória)

1. `market.carregar_serie("BTC", "1h", period="4y")` → A1 chama
   `load_history("coinbase", "BTC", "1h", "4y")` → `(df, manifest)`.
2. A1 converte cada linha em `MarketBar` (com `source` e
   `proventos` do manifesto) e devolve `list[MarketBar]` +
   `SeriesManifest` (35.039 barras no caso do BTC 1h 4y).
3. `context.classificar(bars, as_of)` → A2 calcula `compute_all`
   (e ADX separado) só até `as_of` → `MarketContext`
   (`regime`, `adx14`, `realized_vol_20`, `volume_ratio`).
4. `memory.append_context(ctx)` persiste o contexto (append-only).
5. Nenhum dado é alterado: gaps não são preenchidos, candles
   incompletos já foram descartados na coleta.

### 8.2 F2 — Avaliação de uma estratégia existente

1. `lab.avaliar` recebe (`strategy_name`, `version`, `symbol`,
   `timeframe`, `segment="desenvolvimento"`, `costs`,
   `family_m` declarado antes).
2. A7 (`split_development`) entrega o desenvolvimento truncado
   em `dev_end_idx` (o holdout nunca entra no DataFrame).
3. A2 calcula os indicadores; A3 gera os sinais
   (`generate_signals` da versão registrada).
4. A4 roda `run_backtest` (ou `evaluate_strategy` 70/30) com
   `warm_up=250`, `min_warm_up=200`, `fee_pct=0.001`,
   `slippage_bps=5.0` → trades + equity (MTM separada).
5. A5 roda `walk_forward_lab` (treino 4320/teste 2160 no BTC 1h;
   250/125 no diário) → janelas + resumo.
6. A6 calcula `compute_metrics` (ppy da tabela §5.6), R1
   (1000 sims, `generate_random_entries` com pegada duração+1)
   e bootstrap (10000 resamples, IC 90%, mínimo 12 meses);
   aplica Bonferroni/Holm aos valores-p (binomial e R1) com o
   `family_m` declarado (família controlada de `2m` valores-p, §5.7); registra o IC de bootstrap no
   nível `1 − 0,05/(2m)` como sensibilidade e os ICs de Wilson no
   nível `1 − 0,05/(2m)`.
7. `lab` monta o `EvaluationRecord` (com `git_commit`,
   `pandas_version`, `python_version`) e
   `memory.append_evaluation(ev)` persiste.
8. A4 converte cada trade em `TradeRecord` e
   `operations.registrar_trade` persiste cada um (origem
   `simulada`).

### 8.3 F3 — Ciclo de aprendizado

1. `analyzer` lê `EvaluationRecord`s e `MarketContext`s da
   memória e produz `AnalysisReport` (comparação por regime,
   ativo e versão; descritivo, sem veredito).
2. `learning` formula `HypothesisRecord` (sem campo de estado;
   o estado é derivado do log, §2.16), com `preregistered_at` =
   agora e critérios de aprovação/descarte definidos, e
   `memory.append_hypothesis` persiste o registro JUNTO com o
   primeiro evento em `hypothesis_states` (`old_state = None`,
   `new_state = "proposta"`) — um único ato do motor, sem
   `ApprovalRecord` (uma proposta não é uma decisão).
3. A governança registra a proposta (sem aprovar execução).
4. Com aprovação, `lab` executa o experimento (fluxo F2) e
   registra `ExperimentRecord` + `EvaluationRecord`.
5. `analyzer` compara o resultado com os critérios
   pré-registrados; `learning` muda o estado da hipótese
   (`confirmada` ou `refutada`) por NOVO EVENTO em
   `hypothesis_states` (contrato C15, §2.16), com
   `ApprovalRecord` de escopo `mudanca_estado_hipotese` (§2.7)
   e as avaliações como evidência — o registro original não
   muda — e escreve um `LearningRecord` com as evidências.
6. Se confirmada, a biblioteca pode criar uma NOVA VERSÃO da
   estratégia (nunca editar a antiga) — só com `ApprovalRecord`.
7. O próximo ciclo lê a memória atualizada (o aprendizado
   alimenta o ciclo seguinte).

### 8.4 F4 — Seleção e recomendação

1. `context.classificar(bars, as_of)` → `MarketContext` atual.
2. `selector.recomendar` lê da biblioteca só estratégias com
   estado (derivado do log, §4.2) `VALIDADA` ou `EM MONITORAMENTO` e suas avaliações.
3. Para cada candidata, verifica os critérios da §4.3 naquele
   regime; sem evidência suficiente em nenhum regime, a ação é
   `ficar_de_fora` (padrão, D7).
4. Emite `RecommendationRecord` (`simular` | `recomendar` |
   `ficar_de_fora`) com `evidence_summary` e `risk_note`.
5. `memory.append_recommendation(rec)` persiste. A recomendação
   NÃO executa nada: `simular` alimenta o fluxo F2; `recomendar`
   é uma sugestão registrada; operação real exige `ApprovalRecord`
   de escopo `operacao_real` (§2.7) — uma aprovação de fase não
   satisfaz esse escopo (não-transitividade, §1.4).

## 9. Riscos arquiteturais

| # | Risco | Consequência | Mitigação no desenho | Residual |
|---|---|---|---|---|
| R1 | Aprender com ruído (múltiplas tentativas acham "vantagem" por acaso) | Estratégia ruim vira VALIDADA | Pré-registro obrigatório (§2.5); família de `2m` valores-p declarada antes; Bonferroni/Holm (§5.7); R1 e bootstrap como evidência principal; valor-p binomial só complementar | Baixo — exige disciplina de processo, não só de código |
| R2 | Lookahead via contexto ou warm-up | Resultados inflados, invalidados no holdout | Indicadores causais; warm-up 1e-6 comprovado (§5.3); contexto só até `as_of`, janelas expansivas (§2.2) | Baixo |
| R3 | Contaminação do holdout | Perda da única validação limpa | Porta default-deny no A7 (D5); truncamento antes de qualquer cálculo; log de tentativas | Baixo — o risco é humano (alguém com acesso direto ao arquivo); mitigado por o holdout viver fora do git e por auditoria de acesso na Fase 2 |
| R4 | Quebra da imutabilidade (apagar/reescrever resultado ruim) | Histórico não confiável | Append-only + triggers + encadeamento de hashes cobrindo TODOS os campos persistidos, inclusive `created_at` (§3.4, pendência 1); checkpoints com procedimento `memory.checkpoint()` sob bloqueio (§3.4, pendência 2); âncora externa independente — espelho fora do repositório + hash publicado nos relatórios de fase (§3.4, pendência 6); verificação periódica e modo somente-leitura em caso de falha (§3.6) | Baixo |
| R5 | Mistura de bases de proventos (`price_only` × `adjusted`) | Comparações inválidas entre ativos | Campo `proventos` obrigatório em `MarketBar` (§5.5); agregações declaram a base | Baixo |
| R6 | Erro de anualização (ppy=252 no cripto diário, como no snapshot antigo) | CAGR/Sharpe/Sortino subestimados ~20% | Tabela central única (§5.6); `periods_per_year` obrigatório em `EvaluationRecord` | Baixo |
| R7 | HARKing (hipótese criada depois de ver o resultado) | Falso aprendizado | `preregistered_at` anterior a qualquer experimento (§2.5); hipótese sem pré-registro é inválida por construção | Médio — depende do relógio e do processo de registro |
| R8 | Amostra pequena com conclusão forte | Validar estratégia com 2–3 trades | Critério de amostra ≥ 20 trades (§4.3); motor não conclui com poucas operações (§1.1); bootstrap exige ≥ 12 meses | Baixo |
| R9 | Acoplamento com o módulo `risk` não aprovado | Governança passar a depender de mecanismo não autorizado | A8 inexistente; governança não importa `risk/` (§1.4); ativação exige autorização formal separada | Baixo |
| R10 | Deriva de esquema (mudança no modelo quebra registros antigos) | Perda de histórico | `PRAGMA user_version` + migrações append-only (§3.1); nunca editar migração antiga | Baixo |
| R11 | Fonte de dados instável (Yahoo 429, Brapi sem token) | Coleta falha ou incompleta | Cadeia cache → primária → fallback → erro (`data/collector.py`); `source` e `manifest_ref` registrados em cada barra; falha de coleta não gera dado sintético | Médio — depende de serviços terceiros |
| R12 | Seletor superconfiante em regime raro | Recomendar onde não há evidência | Padrão `ficar_de_fora` (D7); só VALIDADA/EM MONITORAMENTO; evidência por regime exigida (§4.3) | Baixo |
| R13 | Complexidade do núcleo superar o benefício | 10 módulos virarem burocracia | Adaptadores isolam a complexidade; cada módulo tem uma única responsabilidade (§1.2); a Fase 2 entrega módulo a módulo, com testes | Médio — revisar na entrega de cada fase |

## 10. O que a Fase 1 NÃO autoriza

Lista explícita — nada abaixo está autorizado por este documento:

- Implementar qualquer módulo do núcleo (`core/*.py`,
  `core/adapters/*.py`, memória, motor de aprendizado, seletor,
  laboratório, biblioteca).
- Alterar qualquer estratégia existente (`trend_rsi.py`,
  `macd.py`, `trend_rsi_breakout.py`) ou seus parâmetros.
- Executar novos backtests, walk-forwards, R1, bootstraps ou
  experimentos.
- Abrir, listar, ler ou usar o holdout (`storage/history_4y/`
  além de confirmar que a pasta existe).
- Ativar o módulo `risk` (`limits.py`, `guards.py`,
  `manager.py`, `sizing.py`) em qualquer decisão do núcleo.
- Executar operações reais ou conectar corretoras/exchanges.
- Usar Binance API ou CCXT.
- Criar novas estratégias ou variantes.
- Nenhuma implementação da Fase 2 começa sem nova autorização
  expressa do Kaua — este entregável é só o desenho.

## 11. Checklist de cobertura do escopo do Atlas

| Item do escopo (Atlas, Fase 1) | Coberto em |
|---|---|
| Arquitetura técnica detalhada do núcleo | §1 |
| Contratos de comunicação entre módulos | §2 (com exemplos concretos em §2.1 e §2.8) |
| Modelo de dados da memória central | §3 |
| Estrutura da biblioteca de estratégias | §4 |
| Regras de versionamento e integridade | §5 |
| Plano de integração por adaptadores | §6 |
| Decisões técnicas justificadas (adendo) | §0 |
| Dependências (adendo) | §7 |
| Fluxos de dados (adendo) | §8 |
| Exemplos de contratos (adendo) | §2.1, §2.8 |
| Riscos arquiteturais (adendo) | §9 |
| Não implementar memória, motor ou seletor | §10 |
| 5 cuidados do Atlas | Cabeçalho + §1.4, §5.4, §5.5, §5.6, §6 (A8) |
| Git + estado original antes de implementar | Cabeçalho (commit `12d78c6`, 106 arquivos) |
| Correção 1 (Atlas): estado derivado só do log `strategy_states`, sem campo mutável | §3.2 (tabela `strategy_versions` sem `status`), §3.3, §3.4, §4.1, §4.2, §4.4 |
| Correção 2 (Atlas): encadeamento de hashes + checkpoints externos | §0 (D4), §3.2 (`prev_hash` em todas as tabelas append-only), §3.4, §3.6, §9 (R4) |
| Correção 3 (Atlas): contratos C8–C14 + mapeamento tabelas ↔ contratos | §2.9–§2.15, §3.5 |
| Correção 4 (Atlas): imutabilidade real (tuplas + `FrozenDict`) | §0 (D3), §2 (regra + `FrozenDict`), §2.1, §2.5, §2.6, §2.7 |
| Correção 5 (Atlas): backup, restauração e verificação periódica | §3.6 (e §3.4 para checkpoints) |
| Correção 6 (Atlas): escopos e não-transitividade das aprovações | §1.1 (princípio 4), §1.4, §2.7, §8.4 (F4) |
| Pendência 1 (2ª revisão, Atlas): hash inclui TODOS os campos persistidos, inclusive `created_at`; definição exata do JSON canônico; única exclusão justificada = `record_hash` | §0 (D4), §3.4 (definição do JSON canônico), §3.5 (envelope incluído no hash) |
| Pendência 2 (2ª revisão, Atlas): procedimento `memory.checkpoint()` — quando, por quem, bloqueio de escrita, `integrity_report_id`, divergência legítima × adulteração | §3.4 (procedimento do checkpoint + verificação passos 3–4), §3.6 (verificação periódica) |
| Pendência 3 (2ª revisão, Atlas): backup vinculado ao checkpoint vigente (sidecar); restauração verifica contra o SEU checkpoint; checkpoint pós-restauração | §3.6 (backup + restauração), §3.4 (exceção do banco restaurado) |
| Pendência 4 (2ª revisão, Atlas): estado de hipótese derivado só do log `hypothesis_states` (C15), mesmo padrão das estratégias | §2.5 (C5 sem `status`), §2.16 (C15), §3.2 (tabela `hypothesis_states`), §3.3, §3.5, §8.3 (F3 passos 2 e 5) |
| Pendência 5 (2ª revisão, Atlas): escopos coerentes — `nova_versao` cobre registro inicial (versão + primeiro evento) atomicamente; transições posteriores usam `mudanca_estado_estrategia` | §2.7 (taxonomia), §4.4 |
| Pendência 6 (2ª revisão, Atlas): âncora externa independente — espelho fora do repositório + hash publicado nos relatórios de fase; reescrita do git detectável | §0 (D4), §3.4 (âncora externa + verificação passo 4), §3.6 (restauração com espelho), §9 (R4) |
| Ponto 1 (3ª revisão, Atlas): correção estatística coerente — Bonferroni/Holm aos valores-p binomiais E R1 (aprovação com p ajustado < 0,05); bootstrap IC 90% fixo para aprovação, IC ajustado por m como sensibilidade; ICs de Wilson no nível 1 − 0,05/m | §4.3 (tabela de critérios + procedimento), §5.7 (redefinido), §6 (A6), §8.2 (F2 passo 6) |
| Ponto 2 (3ª revisão, Atlas): chave de ordenação explícita da cadeia — `seq` monotônico por tabela (`id` nas tabelas de log), atribuído na transação de append, incluído no hash; violação de ordenação = falha de integridade | §3.2 (regra geral), §3.4 (chave de ordenação + verificação passos 1 e 3), §3.5 (envelope) |
| Ponto 3 (3ª revisão, Atlas): falha parcial no checkpoint — operação em etapas com estado registrado, espelho escrito antes do manifesto, espelho prevalece em divergência, commit pendente não bloqueia a memória | §3.4 (procedimento `checkpoint()` + verificação passo 4 + âncora externa), §3.6 (restauração passo 4) |
| Ponto 4 (3ª revisão, Atlas): período de dados — exemplos corrigidos para period="4y"; 2 anos não bastam para 24 meses de desenvolvimento + 12 meses de holdout + 250 candles de warm-up | §2.1, §2.8 (exemplos), §5.4 (nota explícita), §8.1 (F1 passos 1–2) |
| Ponto 1 (4ª revisão, Atlas): checkpoint Git sem referência circular — manifesto versionado registra só o conteúdo do checkpoint, sem `git_commit`; vínculo de publicação (`publication_commit`) só no espelho externo, fora do git; verificação passo 4 compara só os campos de conteúdo; sidecar sem `git_commit` | §3.4 (exemplo de entrada, procedimento `checkpoint()` passos 3–5, falha parcial, âncora externa, verificação passo 4), §3.6 (sidecar, restauração passo 4) |
| Ponto 2 (4ª revisão, Atlas): família estatística = `2m` valores-p (binomial + R1 por combinação), uma única família controlada a 0,05; Bonferroni `p_adj = min(1, p·2m)`, Holm sobre os `2m` valores-p; Wilson e bootstrap-sensibilidade no nível `1 − 0,05/(2m)` (substitui o nível `1 − 0,05/m` da 3ª revisão); recálculo EXP-1 (R1 ajustados 1,0000; binomiais 1,0000) e EXP-2 (R1 ajustado 1,0000) sem mudança de veredito | §4.3 (tabela de critérios + procedimento), §5.7 (redefinido), §6 (A6), §8.2 (F2 passo 6), §9 (R1) |
| Ponto 3 (4ª revisão, Atlas): `seq` explícito em TODAS as tabelas append-only, inclusive nas tabelas de log; `id` AUTOINCREMENT é só identificador interno, sem significado de ordenação (lacunas de `id` não são falha); estado derivado do evento de maior `seq` | §2.14 (C13), §2.16 (C15), §3.2 (tabelas + regra geral), §3.3, §3.4 (chave de ordenação + verificação passo 1), §3.5 (mapeamento), §4.2 |
