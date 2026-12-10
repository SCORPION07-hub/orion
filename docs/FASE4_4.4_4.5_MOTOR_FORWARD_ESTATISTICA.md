# Fase 4 — Motor forward e estatística: desenho técnico (contribuição)

**Escopo deste texto:** seções 4.4 (motor de validação forward), 4.1 (correção B5),
4.5 (laboratório de comparação), amostras insuficientes, critérios quantitativos
de aceitação e reprodutibilidade — para integração em
`docs/FASE4_ARQUITETURA_TECNICA.md`.
**Natureza:** SOMENTE desenho e documentação. Nenhuma implementação, nenhuma
alteração de código, nenhum acesso ao holdout, nenhuma escrita no banco real,
nenhum commit.
**Base verificada:** HEAD `cf581c1`; suíte 580/580; `docs/DIAGNOSTICO_FASE3.md`
(lido integralmente, esp. Q4 e Q5); `learning/lab.py`, `engine.py`,
`selector.py`, `simulation.py`, `adapters.py`, `context.py`;
`strategies/backtest.py`, `bootstrap.py`, `walkforward.py`;
`core/contracts.py` (C1–C15); `docs/FASE3_PROPOSTA_TECNICA.md` §7.1–§7.2 e §8.
Leitura somente-leitura do banco real em 08/12/2026: 15 avaliações, todas em
segmento `desenvolvimento`; 9 com `bootstrap_json` NULL; 14 aprendizados com
"com evidência de vantagem"; 779 trades.

**Pressuposto a confirmar no 4.1 (discrepância observada, não resolvida aqui):**
a missão declara o histórico de 4 anos terminando em 2026-12-04/06, mas a
leitura ro do banco mostra último contexto em `2025-12-06T19:00:00Z` e último
trade com entrada em `2025-12-02`. O desenho usa o fim de histórico declarado
pela missão como corte forward; o 4.1 DEVE confirmar o corte exato (último
candle congelado por símbolo/timeframe) antes da primeira coleta ao vivo, e
registrá-lo em `forward_runs`. Nada neste desenho depende do valor exato do
corte, só da sua confirmação prévia.

---

## 4.1 Correção B5 — o motor nunca afirma vantagem sem intervalo de confiança

### 4.1.1 Diagnóstico (resumo do verificado, não reargumentado)

- `strategies/bootstrap.py`: `MIN_MONTHS = 12`; abaixo disso levanta
  `ValueError` ("erro explícito", por especificação). Nunca retorna `None`.
- `learning/adapters.py::bootstrap_eval` (linhas 194–219): captura **qualquer**
  `ValueError` e devolve `None` em silêncio, sem motivo e sem `n_months`.
  As causas "sem trades" e "< 12 meses" são indistinguíveis; um erro de
  programação (listas com tamanhos diferentes) seria reclassificado como
  falta de evidência (I13).
- `learning/engine.py::_verdict` (linhas 153–162): decide "com evidência de
  vantagem" só com expectância > 0 e PF > 1 — **ignora o bootstrap**.
- `learning/engine.py::_global_confidence` (linha 220): `(_bootstrap_ci_low(ev)
  or 0) > 0` — `None` convertido em zero (I15). Além disso, confiança `"media"`
  é o default para n ≥ 30 mesmo com `ci_low` negativo ou ausente.
- `learning/selector.py` critério 1 já falha fechado corretamente
  (`ci_low is not None and ci_low > 0`); o motor não. As duas camadas
  discordam sobre o que `None` significa.
- Consequência real (banco, só leitura): 9/15 combinações com bootstrap NULL;
  nenhuma das 6 com IC tem `ci_low > 0`; 6 aprendizados globais afirmam
  "com evidência de vantagem" com bootstrap `None` (ex.: MACD BTC 1d, 4 trades,
  expectância 13,12%, PF 2,68); 14 aprendizados no total contêm a frase.

### 4.1.2 Desenho exato da correção

**Regra-mãe (fail-closed):** `None` = ausência de evidência, não zero, não
neutro, não aprovação. Nenhum texto pode afirmar "evidência de vantagem" sem
IC; nenhum código pode converter ausência em número.

**(a) `strategies/bootstrap.py` — erros tipados (compatível com o existente).**

- Criar duas subclasses de `ValueError` (o `ValueError` genérico continua
  sendo capturável como antes, então nenhum chamador existente quebra):
  - `BootstrapMesesInsuficientes(ValueError)` — levantado quando
    `n_months < MIN_MONTHS`. Carrega `n_months` como atributo.
  - `BootstrapEntradaInvalida(ValueError)` — levantado quando as listas são
    vazias ou têm tamanhos diferentes, ou `ci` fora de (0, 1).
- A mensagem de cada erro continua humana e inclui os números
  (`n_months` recebido, tamanhos recebidos). Nenhuma outra mudança de
  comportamento: seed 7, 10.000 resamples, IC 90%, blocos por mês de entrada.

**(b) `learning/adapters.py` — distinguir as causas, sem silêncio.**

- Nova função `bootstrap_eval_detailed(trade_returns, entry_months, seed=7,
  n_resamples=10000, ci=0.90) -> BootstrapOutcome`, onde `BootstrapOutcome`
  é um dataclass congelado novo (em `core/contracts.py`, aditivo, ver (f)):
  - `status: str` — um de `"ok" | "sem_trades" | "poucos_meses" |
    "entrada_invalida"`;
  - `n_months: int` — meses distintos de entrada observados (0 sem trades);
  - `reason: str` — texto canônico, ex. `"poucos_meses: n_months=4 < 12"`,
    `"sem_trades: n_trades=0"`;
  - `result: BootstrapResult | None` — preenchido só quando `status == "ok"`.
- `bootstrap_eval` (a atual) é MANTIDA como wrapper fino
  (`detailed(...).result`) para os chamadores e testes existentes, marcada
  em docstring como "não usar em código novo: não distingue as causas".
  O laboratório passa a chamar `bootstrap_eval_detailed`.
- `bootstrap_eval_detailed` NUNCA engole `BootstrapEntradaInvalida` em
  `None`: erro de entrada é erro de programação e deve levantar — o
  experimento falha antes de gravar (rollback, como qualquer erro
  pré-transação no lab). Só `sem_trades` e `poucos_meses` produzem
  `BootstrapOutcome` com `result=None`.
- Rejeitada: classificar a causa por casamento de string da mensagem do
  `ValueError` — frágil a reescrita de texto; a tipagem do erro é o contrato.

**(c) `learning/lab.py` — persistir o motivo, sem tocar nos contratos
congelados.**

- `run_experiment` usa `bootstrap_eval_detailed` e estende o
  `result_summary` do `ExperimentRecord` com três chaves novas (extensão de
  `_SUMMARY_KEYS`, que é constante de código, não contrato):
  `bootstrap_status`, `bootstrap_n_months`, `bootstrap_reason`.
  `EvaluationRecord.bootstrap` continua `None` quando ausente (o NULL no
  banco é preservado como ausência, não convertido).
- Justificativa da escolha: estender `EvaluationRecord` com campos novos
  exigiria migração de contrato e re-hashing de linhas; o `result_summary`
  já é o lugar onde o laboratório registra fatos por experimento, já é lido
  pelo seletor via `evidence_table` (que faz join com `experiments`), e
  linhas antigas simplesmente não têm as chaves (ausência explícita, tratada
  como `status` desconhecido — ver (g) sobre o passado).
- O `evidence_table` do seletor passa a expor `bootstrap_status`,
  `bootstrap_n_months` e `bootstrap_reason` por linha (herdados do resumo
  do experimento da avaliação mais recente).

**(d) `learning/engine.py::_verdict` — recebe o status do bootstrap.**

- Nova assinatura: `_verdict(expectancy, profit_factor, bootstrap_status,
  ci_low)` — os dois últimos são OBRIGATÓRIOS na chamada (sem default que
  permita esquecer); `bootstrap_status=None` (ausência) é tratado como
  "sem IC", nunca como vantagem.
- Vocabulário fechado de três veredictos (strings exatas, congeladas):
  1. `"com evidência de vantagem"` — SOMENTE se expectância > 0 E
     (PF > 1 ou PF indefinido por ausência de perdas) E
     `bootstrap_status == "ok"` E `ci_low > 0`.
  2. `"sem intervalo de confiança"` — estimativas pontuais positivas
     (expectância > 0 e PF > 1), mas `bootstrap_status != "ok"`.
     O statement OBRIGATORIAMENTE inclui o motivo, ex.:
     `"... — sem intervalo de confiança (bootstrap ausente:
     poucos_meses, n_months=4)"`.
  3. `"sem evidência de vantagem"` — todos os demais casos (expectância
     ≤ 0, ou PF ≤ 1, ou `status == "ok"` com `ci_low <= 0`).
     Quando `status == "ok"` e `ci_low <= 0`, o statement registra
     `"IC 90% inclui zero ou é negativo (ci_low=-0,0059)"` — é evidência
     fraca/negativa, não ausência.
- `_has_positive_evidence` continua a casar EXATAMENTE a string 1 — após
  a correção, nenhum aprendizado com bootstrap ausente gera hipótese
  motora, porque o texto 2 não contém a string 1.
- Rejeitada: quarto veredicto "evidência parcial" — criaria uma zona
  cinzenta que o seletor e o motor interpretariam de formas diferentes;
  três valores bastam e cada um tem consequência única (1 → elegível a
  hipótese; 2 → aguardar mais dados; 3 → sem vantagem afirmável).

**(e) `learning/engine.py::_global_confidence` — remover o `or 0`.**

- Eliminar `(_bootstrap_ci_low(ev) or 0)`. Checagem explícita:
  `ci_low is not None and ci_low > 0`, com `status == "ok"` exigido junto
  (o `ci_low` só existe quando há bootstrap; a checagem dupla é defesa
  contra dessincronia entre `bootstrap_json` e `result_summary`).
- Nova escala (coerente com o veredicto):
  - `"alta"`: n ≥ 30 E avaliação em segmento `validacao` (ou `forward`,
    §4.4) E bootstrap `ok` com `ci_low > 0`. Inalterada na forma, agora
    com a checagem explícita.
  - `"media"`: n ≥ 30 E bootstrap `ok` com `ci_low > 0` (sem validação
    independente). MUDANÇA deliberada: antes, `"media"` era o default
    para n ≥ 30 mesmo com `ci_low` negativo ou ausente (ex.: MACD BTC 1h,
    `ci_low = -0,0059`, confiança `media`).
  - `"baixa"`: todo o resto (n < 30, bootstrap ausente, `ci_low <= 0`).
- Aprendizados por regime (células): a confiança NUNCA passa de `"media"`,
  e `"media"` numa célula exige n_célula ≥ 30 E bootstrap **global** da
  combinação `ok` com `ci_low > 0`. O statement da célula declara
  explicitamente `"IC global da combinação; sem IC próprio da célula"`,
  porque o bootstrap é global, não por regime. Nunca `"alta"` em célula
  (não há validação por célula).
- `propose_hypotheses`: sem mudança de lógica — o gate já é o texto do
  aprendizado — mas o texto da hipótese passa a citar o IC
  (`"IC 90% [ci_low, ci_high]"`), e `APPROVAL_CRITERIA` já o exige.
  Hipótese motora só nasce de aprendizado com veredicto 1.

**(f) Contratos — o que muda e o que NÃO muda.**

- ADITIVO (novo, sem tocar nos existentes): `BootstrapOutcome` em
  `core/contracts.py` (status, n_months, reason, result). É um tipo de
  transporte do adaptador, não uma linha de banco — não entra na cadeia
  de hashes nem no manifesto.
- NÃO muda: `BootstrapResult`, `EvaluationRecord`, `LearningRecord`,
  `HypothesisRecord`, `ExperimentRecord`, `TradeRecord`, `Metrics`.
  Nenhum campo novo em tabela existente; nenhuma migração; nenhum
  re-hash de linha antiga.
- NOVO (tabela append-only, ver §4.4.6): `forward_runs` e
  `forward_decisions` são da Fase 4 e seguem o mesmo padrão das 15
  tabelas (cadeia de hashes, checkpoint, manifesto — e re-atestação da
  âncora na publicação, lição D2/I7).

**(g) Os 6 aprendizados antigos incorretos — correção append-only.**

- NUNCA reescrever, apagar ou editar as linhas existentes (memória
  append-only, cadeia de hashes). Os 14 aprendizados com "com evidência
  de vantagem" (6 globais + 8 de célula, contagem verificada em 08/12/2026)
  permanecem como registro histórico do erro.
- Correção em duas peças, escritas UMA VEZ por script dedicado do 4.1
  (com aprovação humana prévia do texto — ver "decisão humana" nº 3):
  1. **Um `LearningRecord` de correção por aprendizado afetado** (14 no
     total, ou 6 globais + células agrupadas por combinação — decidir no
     4.1 e registrar a escolha; o desenho recomenda 1 por aprendizado,
     título `"<título original> — correção B5"`), com:
     - `statement` canônico: `"CORREÇÃO B5 — o aprendizado '<título>'
       (<data>) afirmava 'com evidência de vantagem' sem intervalo de
       confiança (bootstrap ausente: <motivo>, n_months=<k>). Veredicto
       corrigido: '<veredicto 2 ou 3>'. Esta correção não apaga o
       registro original."`;
     - `evidence_refs` = os mesmos `evaluation_id` do aprendizado
       original (não referenciar `learning_id`: o contrato define
       `evidence_refs` como evaluation/trade ids);
     - `confidence = "baixa"` (uma correção não é evidência de vantagem).
  2. **Um `AnalysisReport` consolidado** (C9) com a tabela completa:
     aprendizado, n_trades, expectância, PF, `bootstrap_status`,
     `n_months`, veredicto corrigido — o documento humano-legível da
     correção, com `evaluation_ids` de todas as avaliações afetadas.
- Efeito colateral previsto e DESEJADO: após a correção, a próxima
  execução de `learn()` gera aprendizados com o mesmo título mas
  statement corrigido (a deduplicação é por par título+statement, e o
  statement muda) — ou seja, o motor passa a registrar a leitura
  correta sem apagar a antiga. O script do 4.1 NÃO deve depender disso:
  ele escreve as correções explicitamente, uma vez, e o relatório
  registra que as correções foram escritas pelo script (não pelo motor).
- Estados de biblioteca NÃO mudam por causa do B5: TrendRSI e V2
  continuam REPROVADAS, MACD continua EM INVESTIGACAO. A correção muda
  texto e confiança, não estado.
- `reports/cycle.py` e `learning/monitor.py` passam a incluir seção de
  bootstrap (I14): combinações sem IC listadas com meses e motivo, em
  todo relatório de monitoramento. O relatório que omite os NULLs está
  incompleto por desenho.

**(h) Testes de regressão exigidos (4.1 não está concluído sem eles).**

1. Determinismo do bootstrap (M13): fixture sintética fixa; duas
   execuções em processos separados (subprocess) com seed 7 e 10.000
   resamples produzem IC idêntico bit a bit; valores golden fixados no
   teste (não só "duas execuções são iguais entre si").
2. `bootstrap_eval_detailed` distingue as causas: vazio → `sem_trades`,
   `n_months=0`; 4 meses → `poucos_meses`, `n_months=4`; 12+ meses →
   `ok` com `result` preenchido; listas de tamanhos diferentes →
   LEVANTA `BootstrapEntradaInvalida` (não `None`).
3. Matriz de `_verdict`: (positivo, PF>1, ok, ci_low>0) → 1;
   (positivo, PF>1, poucos_meses, None) → 2 com motivo no statement;
   (positivo, PF>1, ok, ci_low<0) → 3; (positivo, PF indefinido sem
   perdas, ok, ci_low>0) → 1; (positivo, PF>1, status None) → 2, nunca 1.
4. `_global_confidence`: n≥30 + bootstrap ausente → `"baixa"` (não
   `"media"`); n≥30 + `ci_low<0` → `"baixa"`; validação + ok +
   ci_low>0 → `"alta"`; n≥30 + ok + ci_low>0 sem validação → `"media"`.
5. `learn()` fim a fim sobre fixture com < 12 meses: nenhum statement
   contém "com evidência de vantagem"; o statement contém
   "sem intervalo de confiança" + `n_months`.
6. `propose_hypotheses`: aprendizado com veredicto 2 não gera hipótese;
   hipótese gerada a partir de veredicto 1 cita o IC no statement.
7. Correção append-only: `verify_integrity()` passa antes e depois do
   script de correção; contagem das linhas originais inalterada; registros
   de correção com títulos distintos presentes; nenhuma linha antiga com
   hash alterado.
8. Seletor (M11/M12): motivo do critério 1 distingue "bootstrap ausente
   (<motivo>, n_months=<k>)" de "ci_low ≤ 0 (valor)"; a ordenação em
   `recommend` usa chave segura (`ci_low` se não-`None`, senão
   `-inf`) ou garante explicitamente que só linhas aprovadas chegam
   ali (todas com `ci_low > 0` pelo critério 1).
9. Suíte completa 580/580 continua passando. **Atenção:** testes
   existentes que afirmam `"media"` para n≥30 sem bootstrap positivo
   MUDAM de resultado esperado por desenho — o 4.1 deve enumerar cada
   teste alterado e o motivo, em vez de ajustar o teste em silêncio.
   Nenhum ajuste de teste sem justificativa registrada no relatório do 4.1.

---

## 4.4 Motor de validação forward

### 4.4.1 Princípio central: forward é reavaliação em lote sobre dados congelados, não um motor ao vivo separado

- O "motor forward" NÃO é um segundo motor de execução. É o MESMO
  laboratório (`learning/lab.py::run_experiment`, mesmo `run_backtest`,
  mesmo `walk_forward_lab`, mesmo R1, mesmo bootstrap) aplicado a uma série
  congelada coletada ao vivo.
- A única parte "ao vivo" é a **coleta** (acrescentar candles fechados).
  A avaliação acontece em **rodadas mensais sobre snapshots congelados**.
- Alternativa rejeitada — motor de sinais em streaming (gerar sinal no
  fechamento do candle e simular a execução em tempo real): criaria um
  segundo caminho de execução com semântica própria, divergiria do backtest
  em casos de borda (posição aberta no corte, warm-up, liquidação) e não
  seria reproduzível por terceiros sem re-executar o tempo real. O preço
  dessa escolha é explícito: não há "sinal forward ao vivo" fora das
  rodadas mensais — e isso é correto, porque o ORION só analisa e não
  opera; não existe urgência de sinal.
- Consequência: todo o desenho abaixo é sobre **coleta, congelamento,
  janelas e leitura dos resultados** — a matemática de avaliação é a da
  Fase 3, sem alteração.

### 4.4.2 Coleta ao vivo e congelamento

- **Início:** só a partir da confirmação do corte (§4.1, pressuposto).
  Nenhum candle anterior ao corte entra na série forward como dado
  avaliado; os últimos 250 candles anteriores ao corte servem SÓ de
  warm-up (ver §4.4.3).
- **Cadência:** BTC 1h — anexar a cada hora, após o fechamento do candle;
  1d (BTC, ETH, B3, FIIs) — anexar uma vez ao dia, após o fechamento.
  Um candle só entra na série depois de fechado; candle incompleto é
  excluído (usar `data/history.py::detect_incomplete_candles`, já
  existente) e a exclusão é registrada em `forward_runs` — nunca
  preenchido por interpolação.
- **Fontes:** os mesmos coletores da Fase 1/3 (Coinbase para cripto,
  Yahoo/Brapi/Stooq para B3/FIIs). Nenhuma fonte nova nesta fase.
  Cada coleta registra fonte, símbolo, timeframe e instante da coleta.
- **Congelamento:** cada rodada mensal congela a série acumulada num CSV
  imutável `forward_<symbol>_<timeframe>_<period_start>_<period_end>_exec<N>.csv`
  com `sha256` registrado. O CSV congelado — não a API — é a fonte da
  verdade da avaliação. Re-coletar da API NÃO é método de reprodução
  (APIs mudam, expiram e corrigem dados retroativamente).
- **Gaps e volume zero:** gaps (falha de coleta, feriado, suspensão) são
  registrados em `forward_runs` com início/fim e causa; nunca preenchidos.
  Volume zero é sinalizado como inconsistência (regra Atlas, Fase 2) e
  a rodada registra quantos candles têm volume zero; se > 5% dos candles
  da janela, a rodada é marcada `qualidade: degradada` e o relatório
  explica o impacto — sem descartar a janela em silêncio.
- **Nova tabela `forward_runs` (append-only):** uma linha por coleta
  (ou por lote de coleta), com `run_id`, símbolo, timeframe, fonte,
  `period_start`, `period_end`, nº de candles, `sha256` do CSV congelado,
  gaps (JSON), nº de candles com volume zero, `collected_at`, `git_commit`.
  Justificativa: a proveniência da coleta não tem casa hoje — o
  `data_manifest` é por experimento, e vários experimentos partilham uma
  coleta. Sem essa tabela, um terceiro não consegue verificar de onde veio
  cada candle. A tabela entra no checkpoint/manifesto (15 → 17 tabelas
  com `forward_decisions`, §4.4.8) e exige re-atestação da âncora na
  publicação (lição D2/I7).

### 4.4.3 Warm-up, lookahead e a regra de execução

- **Regra de execução: IDENTICA ao backtest.** Sinal no candle `i`
  executa no fechamento de `i+1` (`strategies/backtest.py`, sem lookahead).
  Nenhuma outra regra. Justificativa: é a regra já validada (EXP-0),
  é a que o seletor e o motor conhecem, e qualquer divergência forward
  vs. backtest destruiria a comparabilidade dev/forward.
  Como a avaliação é em lote sobre a série congelada, a regra é herdada
  automaticamente por reuso de `run_backtest` — não há código novo de
  execução para auditar.
- **Warm-up:** 250 candles (mínimo 200 no modo lab), idêntico ao lab.
  Os 250 primeiros candles da série forward são warm-up APENAS se a série
  começar do zero — mas a série forward NÃO começa do zero:
  - **Semeadura do warm-up a partir da cauda do histórico congelado:**
    os últimos 250 candles anteriores ao corte forward (da série histórica
    já congelada) são anexados como warm-up da primeira janela forward.
    São usados SÓ para calcular indicadores (ADX 14, vol 20, SMA 20) —
    nunca pontuados, nunca contam trades, nunca entram em métricas.
    Isso NÃO é lookahead: são candles estritamente anteriores ao corte.
  - Consequência prática: BTC 1h pode ser avaliado desde a primeira semana
    forward; símbolos 1d também (o warm-up semeado evita esperar 250
    dias). Sem a semeadura, 1d ficaria 250 dias sem nenhuma avaliação —
    inaceitável e desnecessário.
  - **Teste de borda obrigatório (4.1):** nenhum trade com `entry_idx`
    dentro da região semeada; nenhum contexto gravado para candles da
    região semeada; a fronteira corte/warm-up é verificada por asserção
    em cada rodada (primeiro `entry_time` avaliado > corte). Um off-by-one
    aqui é vazamento — é o teste mais importante do 4.4.
- **Contextos ctx-v1:** consumidos sem alteração — `learning/context.py`
  com `FEATURES_VERSION = "ctx-v1"` (ADX 14 Wilder, limiar 25, vol
  realizada 20 log-retornos, volume/SMA20). Contextos calculados sobre a
  série forward (warm-up semeado incluído no cálculo, excluído do
  registro, como em `build_contexts`: uma linha por linha após o warm-up).
  Deduplicação existente por (símbolo, timeframe, `as_of`) impede
  duplicatas entre rodadas. Regime classificado pela mesma regra
  (`> 25` tendência, `<= 25` consolidação, NaN indefinido). Vol e volume
  continuam características registradas, não portas de decisão.
- **Custos:** 0,1% por lado + 5 bps slippage, idênticos ao backtest e ao
  lab. Nenhum custo novo (spread ao vivo, financiamento) é modelado —
  registrado como limitação: o forward valida a estratégia, não a
  corretora.

### 4.4.4 Entradas, saídas e posição aberta no corte

- **Trades:** long-only, sem alavancagem, sem short — idêntico ao
  backtest. Cada trade vira `TradeRecord` com `origin="simulada"`,
  `experiment_id` do snapshot, `context_id` pela `entry_idx`.
- **Posição aberta no corte da janela:** o backtest liquida no último
  close (com custos). O forward em lote faz o mesmo — MAS com duas
  proteções, porque snapshots se sucedem:
  1. O trade de liquidação forçada do corte é um `TradeRecord` normal
     (não existe campo de flag no contrato, e o contrato não muda);
     a flag vive no `result_summary` do experimento, chaves novas
     `corte_liquidacao_forcada: true|false` e
     `corte_liquidacao_entry_time` (ou null). O relatório de
     monitoramento a exibe sempre que verdadeira.
  2. **Agregação com escopo no experimento mais recente (mudança
     obrigatória do 4.1):** snapshots sucessivos reescrevem o trade
     final (o que era liquidação forçada no snapshot k pode fechar
     naturalmente no snapshot k+1). Por isso, para segmento `forward`,
     `aggregate_by_regime` e o seletor consideram SOMENTE os trades do
     experimento forward MAIS RECENTE por combinação — nunca a união de
     todos os snapshots. Os trades de snapshots antigos permanecem no
     banco como trilha de auditoria do que se sabia em cada rodada
     (não são apagados, não são recontados). A agregação de
     desenvolvimento permanece inalterada (um experimento por combinação
     lá; o escopo por experimento mais recente é generalizável sem mudar
     o resultado dev).
  - Alternativa rejeitada — janelas disjuntas mensais (cada mês avaliado
    separado, sem acumular): fragmentaria a amostra (nenhum mês 1d teria
    30 trades), inviabilizaria o bootstrap (meses acumulados são a
    unidade) e criaria dezenas de micro-experimentos sem poder
    estatístico. A acumulação com escopo no snapshot mais recente é o
    desenho correto.
  - Alternativa rejeitada — não liquidar no corte e carregar posição
    aberta entre snapshots como estado: exigiria estado de posição fora
    da tabela de trades, um segundo caminho de simulação incremental, e
    quebraria o reuso de `run_backtest`. A liquidação hipotética no corte
    é uma convenção de medição, declarada no relatório — não uma
    operação.
- **Períodos sem sinais:** uma rodada sem trades é um resultado VÁLIDO e
  é registrada como experimento (`status="executado"`, `n_trades=0`,
  métricas nulas, R1 `None`, bootstrap `sem_trades`). Nunca omitida,
  nunca pulada — janelas silenciosas contam para a família (§4.5) e
  para o denominador das estatísticas de blocos. Omitir janelas sem
  sinais seria cherry-picking por omissão.
- **Métricas:** as mesmas do lab (`compute_metrics`): expectância, PF,
  Sharpe, Sortino, drawdown, Wilson, CAGR/Calmar, `buy_and_hold_diluted`
  e `outperformance_diluted`. O relatório forward SEMPRE mostra
  `outperformance_diluted` (a referência correta — §4.5.4) ao lado do
  retorno total.

### 4.4.5 Cadência das rodadas e estágios de evidência

- **Rodadas mensais** (primeira rodada: 1 mês após o corte; depois, todo
  mês, sobre a série acumulada). Cada rodada: congela CSV → registra
  `forward_runs` → roda `run_experiment` por hipótese pré-registrada com
  `segment="forward"` → motor → seletor forward (§4.4.8) → snapshot de
  monitor → relatório.
- As rodadas mensais são **descritivas** até os marcos de decisão (§4.5.3):
  nenhuma decisão de aprovar/reprovar é tomada fora dos marcos de 12 e 24
  meses. O relatório mensal rotula seus p-valores como "não decisórios".
- **Estágios de evidência forward** (o que o sistema pode afirmar):
  - **F0 — sem dados** (0 trades): nada se afirma — nem "a estratégia
    não funciona". Veredicto: `sem dados`.
  - **F1 — amostra insuficiente** (1–29 trades): estimativas pontuais
    com `n` explícito; nenhum veredicto de vantagem/desvantagem; nenhuma
    hipótese; seletor `ficar_de_fora`.
  - **F2 — amostra mínima, sem IC** (≥ 30 trades, < 12 meses): PF, R1
    (computável, mas de poder baixo — o relatório diz isso) e drawdown
    podem ser relatados; bootstrap `poucos_meses` com `n_months`;
    veredicto do motor: `"sem intervalo de confiança"`; não aprova, não
    reprova por falta de IC.
  - **F3 — IC disponível** (≥ 30 trades, ≥ 12 meses): todos os critérios
    de §4.6 se aplicam; aprovação e reprovação passam a ser possíveis.
- **Falta de evidência vs. evidência negativa** (distinção de desenho,
  não de retórica): falta de evidência = bootstrap ausente, n < 30, ou IC
  largo cruzando zero com amostra pequena → `inconclusivo`. Evidência
  negativa = IC disponível com `ci_high < 0`, ou PF < 0,8 com n ≥ 30 e
  ≥ 12 meses, ou falha consistente entre blocos (§4.6, critérios R1–R4)
  → `reprovar`. O estado de cada combinação no relatório forward é um
  dos três: `inconclusivo` (default), `aprovado_para_validacao_adicional`,
  `reprovado` — e `inconclusivo` é o default fail-closed.

### 4.4.6 Tabelas: reutilizar com marcador de segmento; duas tabelas novas

- **Reutilizar (sem nova tabela):** `evaluations`, `experiments`, `trades`,
  `contexts` — com `segment="forward"`. Justificativa: o contrato já
  prevê `segment` como string; o lab já valida segmentos; o seletor já
  toma a avaliação mais recente; a cadeia de hashes já cobre as linhas.
  Criar tabelas paralelas (`forward_evaluations`, ...) duplicaria toda a
  maquinaria de contratos, hashes e checkpoints para zero ganho — e
  quebraria as leituras existentes do motor e do monitor.
- **Extensão de vocabulário (emenda de contrato, a aprovar):**
  `segment` passa a aceitar `"forward"` além de `"desenvolvimento" |
  "validacao" | "holdout"`. É aditivo: nenhuma linha antiga muda.
  O lab passa a aceitar `"forward"` em `_ALLOWED_SEGMENTS` (com as
  mesmas validações: hipótese pré-registrada, warm-up, identidade).
  O holdout continua recusado em todos os caminhos.
- **Tabelas novas (duas, append-only, com hash e checkpoint):**
  1. `forward_runs` — proveniência da coleta (§4.4.2).
  2. `forward_decisions` — decisões do seletor forward (§4.4.8).
  Justificativa: nenhuma das duas tem casa nas tabelas existentes
  (coleta não é experimento; decisão proposta não é recomendação de
  operação). Todo o resto reusa o existente.

### 4.4.7 O que o motor consome dos contextos ctx-v1

- O motor (`engine.learn`) não muda de estrutura: agrega avaliações +
  trades + contextos. No forward, as entradas são as avaliações com
  `segment="forward"` e os trades do experimento forward mais recente
  (§4.4.4). Os contextos entram exatamente como hoje: regime por trade
  via `context_id`, células por regime, `sem_contexto` contado à parte.
- Regras herdadas sem mudança: aprendizado por regime exige ≥ 5 trades na
  célula; hipótese por regime exige ≥ 30 na célula; hipótese global exige
  ≥ 30 no total; confiança `"alta"` exige validação independente — e
  **forward conta como validação independente** para fins de confiança
  (é dado não usado na formulação), desde que com bootstrap `ok` e
  `ci_low > 0`.
- O motor NUNCA propõe hipótese a partir de veredicto 2
  ("sem intervalo de confiança") — §4.1(d).

### 4.4.8 Seletor forward (4.8) — interface mínima neste desenho

- Função nova `check_criteria_forward(cell)` em `learning/selector.py`,
  separada de `check_criteria` (o seletor dev NÃO muda): mesma estrutura
  de 8 critérios, com o critério 4 (walk-forward) substituído pela
  estabilidade entre blocos (§4.6, C6) e os limiares de §4.6.
  `evidence_table` ganha filtro `segment="forward"` (avaliação forward
  mais recente por combinação).
- Resultados possíveis (vocabulário fechado, distinto do seletor dev):
  `aprovar_para_validacao_adicional` | `reprovar` | `ficar_de_fora`
  (este último cobre `inconclusivo` e `amostra insuficiente`).
- **Sem aprovação automática:** o seletor forward PROPÕE; a decisão só
  produz efeito (ex.: mudança de estado na biblioteca) mediante
  `ApprovalRecord` humano com `action_id` explícito. A proposta é
  registrada em `forward_decisions` com `proposed_by="motor"`,
  `approved_by=NULL` até a decisão humana, `criteria_json` com os 8
  critérios e valores, `window` (período forward avaliado) e
  `evaluation_ids`. Uma proposta sem `approved_by` não autoriza nada.
- `aprovar_para_validacao_adicional` NÃO significa "operar", "ativar
  risco" ou "validada": significa que a combinação passou nos portões
  forward e segue para validação adicional (a definir pela governança —
  ex.: paper trading estendido, revisão do Atlas). Nenhum caminho de
  código liga essa decisão a corretora, ordem ou ativação automática
  de parâmetros (parâmetros continuam congelados por versão).

---

## 4.5 Laboratório de comparação

### 4.5.1 Períodos e condições comparáveis

- **Unidade de comparação:** (símbolo, timeframe, janela forward).
  Duas hipóteses só são comparáveis sobre a MESMA janela congelada
  (mesmo `period_start`/`period_end`, mesmas linhas, mesmos custos,
  mesmo warm-up semeado, mesmo `git_commit`). A janela é identificada
  pelo `forward_runs.run_id` e pelo `sha256` do CSV.
- **Proibido comparar:** janelas de comprimentos diferentes (n e
  `n_months` diferentes distorcem PF, R1 e bootstrap); combinações
  avaliadas em janelas diferentes; forward vs. desenvolvimento como
  se fossem o mesmo teste (o desenvolvimento é enviesado por seleção —
  as estratégias foram escolhidas olhando para ele; o forward não).
  O relatório de comparação lista, por linha, a janela — sem janela
  comum, sem tabela comparativa.
- **Regimes:** a comparação por regime usa as mesmas células ctx-v1 e
  o mesmo mínimo de 30 trades por célula para afirmar qualquer coisa
  sobre um regime. A mistura de regimes da janela (fração de trades
  por regime) é sempre reportada ao lado do resultado global — um
  resultado global dirigido por um único regime é visível, não oculto.

### 4.5.2 Identidade determinística de experimento forward

- **Reaproveitar o UUID5** (`learning/lab.py`, namespace
  `LEARNING_NAMESPACE`, `experiment_identity` = sha256 do JSON canônico
  do descritor). O descritor ganha `segment="forward"` e o
  `data_manifest` passa a incluir `forward_run_id`, `period_start`,
  `period_end` e `sha256_csv` — além dos campos atuais (símbolo,
  timeframe, rows). Como `hypothesis_id` + `segment` + manifesto
  diferem dos experimentos dev, NÃO há colisão com os 15 experimentos
  existentes.
- **Reexecução idêntica** → `DuplicateExperimentError` (idempotente, como
  hoje, com rechecagem dentro da transação). Uma nova rodada mensal tem
  manifesto diferente (janela maior) → novo `experiment_id`, por desenho.
- **Prevenção de duplicatas na coleta:** `forward_runs` rejeita
  (símbolo, timeframe, `period_start`, `period_end`, `sha256`) repetido.
  A coleta que re-anexa candles já presentes é detectada pela
  deduplicação de contextos por `as_of` e pelo `sha256` do CSV.

### 4.5.3 Múltiplas comparações e o problema do olhar sequencial

- **Família única forward:** `m` = número de combinações
  (estratégia, versão, símbolo, timeframe) com ao menos uma avaliação
  forward na janela. A família é DECLARADA ANTES da janela fechar, no
  livro-razão da família (registro append-only: qual hipótese entrou,
  quando, com qual `family_m`). Se uma combinação nova é adicionada
  depois, `m` cresce e TODOS os p-valores são recorrigidos com o novo
  `m` — uma significância anterior pode ser revogada; o relatório
  registra a revogação quando ocorrer.
- **Correção:** Bonferroni com a convenção da Fase 3, mantida para
  comparabilidade: `p_corrigido = min(1, p_bruto * 2 * m)` (fator 2 =
  binomial + R1 por combinação), alfa 0,05. Holm é reportado como
  análise secundária (transparência), mas a DECISÃO usa Bonferroni —
  o mais conservador e o pré-registrado. O binomial de 50% continua
  só métrica complementar e NÃO aprova nada (ressalva do Atlas).
- **Olhares sequenciais (peeking):** reavaliar a mesma hipótese todo mês
  sobre dados acumulados NÃO cria membros novos da família (é o mesmo
  teste com mais dados), mas olhar todo mês e decidir no primeiro mês
  "bom" inflaria o erro tipo I. Regra pré-registrada, simples e
  defensável:
  - **Olhares decisórios só em 12 e 24 meses** de forward (dois marcos).
  - Alfa repartido por Bonferroni entre os marcos: **0,01 aos 12 meses,
    0,04 aos 24 meses** (soma 0,05). Ou seja: aos 12 meses, aprovar exige
    `p_corrigido < 0,01`; aos 24, `p_corrigido < 0,04`.
  - Rodadas mensais fora dos marcos são **descritivas**: p-valores
    exibidos com o rótulo "não decisório", nenhuma decisão tomada.
- Alternativa rejeitada — alfa-spending de O'Brien-Fleming ou
  Pocock: mais eficiente estatisticamente, mas introduz maquinaria
  (função de gasto, contagem de informação) que ninguém na equipe opera
  hoje e que seria difícil de auditar; a repartição 0,01/0,04 é
  aritmética trivial e verificável à mão. Se a Fase 5 quiser, troca-se
  a repartição por função de gasto — com pré-registro antes da janela.

### 4.5.4 Controle de seleção oportunista (cherry-picking)

- **Todas as janelas avaliadas são registradas**, inclusive as de 0
  trades (§4.4.4) e as desfavoráveis. Não existe "tentativa invisível":
  o livro-razão da família + `forward_runs` + `experiments` permitem
  reconstruir tudo o que foi testado.
- **Janelas com fronteiras fixas:** meses corridos (rodadas mensais) e
  marcos de decisão fixos (12/24 meses). Nenhuma escolha post-hoc de
  "começar a janela depois daquele drawdown" ou "terminar antes daquela
  queda". Qualquer janela fora do calendário pré-registrado é
  `exploratória` e não alimenta decisão.
- **Parâmetros congelados:** nenhuma alteração de parâmetro após ver
  dados forward. Nova variante = nova hipótese pré-registrada + novo
  membro da família (`m` cresce). Ajustar parâmetro no dado forward e
  re-testar na mesma janela é overfitting e é proibido por desenho
  (o lab não otimiza; não há caminho de código para isso).
- **Relatório completo:** o relatório de comparação lista TODAS as
  combinações avaliadas na janela, não só as vencedoras, com os 8
  critérios e o motivo de cada falha (lição I14).

### 4.5.5 Referências adequadas de comparação

1. **Buy-and-hold diluído** (referência primária de mercado): o
   `buy_and_hold_diluted` já calculado por `compute_metrics` — o B&H
   ponderado pelo tempo em mercado. Comparar com B&H bruto seria
   favorecer a estratégia (ela não está sempre comprada). Critério:
   `outperformance_diluted > 0` (§4.6, C8).
2. **Entradas aleatórias R1 forward** (referência de acaso): mesmo
   gerador corrigido, mesmas durações observadas, mesmos closes da
   janela forward, mesmos custos, `r1_seed_base = 42` + offset por
   estratégia, 1.000 simulações. O R1 forward responde "a estratégia
   bate entradas aleatórias nestes dados?" — com a ressalva de poder
   baixo em amostras pequenas (§4.4.5, F2).
3. **Ficar de fora (caixa)** (referência nula): retorno 0, drawdown 0.
   A estratégia precisa bater o caixa — não só o B&H — para justificar
   qualquer exposição ao risco. É o piso implícito nos critérios de
   expectância e PF.
4. **Rejeitado como referência: o desempenho em desenvolvimento.**
   O dev foi usado para formular e selecionar as hipóteses; usá-lo como
   benchmark do forward é comparar o presente com o passado que o
   escolheu (viés de seleção). O dev serve para formular, o forward
   para validar — nunca os dois como comparadores.

---

## 4.6 Critérios QUANTITATIVOS de aceitação (pré-registrados antes dos experimentos)

Aplicam-se no marco decisório (12 ou 24 meses), por combinação, sobre a
avaliação forward mais recente. **Todos os critérios de aprovação são
conjuntivos.** `ficar_de_fora` (inconclusivo) é o default; aprovação e
reprovação são exceções que exigem evidência positiva ou negativa.

### 4.6.1 Aprovar para validação adicional — todos obrigatórios

| # | Critério | Limite | Justificativa |
|---|---|---|---|
| A1 | Amostra global forward | n_trades ≥ 30 | Precedente Fase 3 (§7.2 crit. 6). Abaixo de 30, PF e expectância são dominados por 1–2 trades; o erro-padrão da expectância (~σ/√n) é grande demais para qualquer afirmação. |
| A2 | Cobertura temporal | n_months ≥ 12 | Portão do bootstrap (MIN_MONTHS=12). Precedente Fase 3: 9/15 combinações sem IC tinham 2–11 meses. Sem 12 meses não há IC — e sem IC não há aprovação (B5). |
| A3 | Expectância + IC | expectância > 0 E IC 90% com ci_low > 0 | Precedente Fase 3 (§7.2 crit. 1). É o critério que o B5 protege: a estimativa pontual positiva sem IC não vale nada. |
| A4 | Relevância econômica | expectância ≥ 0,2% por trade | Piso de materialidade: o custo de ida-e-volta é ~0,3% (0,1%/lado + 5 bps/lado). Um edge líquido médio abaixo de 0,2%/trade não sobrevive a um aumento moderado de custos nem a erro de execução não modelado. Abaixo disso, mesmo com ci_low > 0, o ganho é estatístico mas não econômico. |
| A5 | Profit Factor | PF > 1,2 | Precedente Fase 3 (§7.2 crit. 2): margem, não só > 1. |
| A6 | Robustez a custos | PF > 1,0 com custos ×1,5 (taxa 0,15%/lado + 7,5 bps) | Teste de estresse: a aprovação não pode depender da hipótese exata de custos. Se o edge some com +50% de custos, ele é frágil. (Sensibilidade calculada na rodada decisória, sem re-testar hipóteses.) |
| A7 | R1 corrigido | p_corrigido < 0,01 (marco 12m) ou < 0,04 (marco 24m), com p_corrigido = min(1, p_bruto × 2m) | Precedente Fase 3 (§7.2 crit. 3) + repartição de alfa entre os dois marcos (§4.5.3). m = família forward declarada. |
| A8 | Estabilidade entre blocos | PF > 1 em ≥ 3 dos 4 blocos trimestrais da janela, cada bloco com ≥ 5 trades | SUBSTITUI o walk-forward 4/6 da Fase 3 no forward. Justificativa aritmética: o WF da Fase 3 (treino 4320 + teste 2160, 6 janelas) exige ~17.530 linhas — ≈ 2 anos para BTC 1h e ≈ 48 anos para 1d. É inviável como critério forward. Os 4 blocos trimestrais testam a mesma coisa que o WF testava (consistência no tempo, não só no total), com blocos de calendário fixos. Blocos com < 5 trades são "sem avaliação" (não contam nem a favor nem contra); se ≥ 2 blocos forem sem avaliação, o critério é inconclusivo, não aprovado. |
| A9 | Drawdown | drawdown máximo < 30% | Precedente Fase 3 (§7.2 crit. 5). Nota de interface: o módulo de risco (Etapa 5) tem circuito de drawdown de 10% — em operação real ele limitaria antes; o seletor não muda por isso, mas o relatório forward registra os dois números. |
| A10 | Referência de mercado | outperformance_diluted > 0 | A estratégia precisa bater o B&H diluído (§4.5.5). Sem isso, comprar e segurar (diluído pelo tempo fora do mercado) seria melhor. |
| A11 | Estabilidade entre regimes | expectância > 0 em ≥ 2 regimes com ≥ 10 trades cada | Anti-concentração: impede aprovar um resultado global dirigido por um único regime. Se só um regime tem ≥ 10 trades, a aprovação — se ocorrer — é ROTULADA como restrita àquele regime, não global (o seletor registra `regime_evidence` e o escopo no `forward_decisions`). Precedente: §7.2 item 8 (30 trades por célula para afirmação de regime); aqui o limiar é 10 para o teste de estabilidade, não 30, porque é um teste de não-concentração, não uma afirmação sobre o regime. |
| A12 | Custos incluídos | todos os números líquidos (fee + slippage) | Precedente Fase 3 (§7.2 crit. 7). Nenhum número bruto alimenta decisão. |

### 4.6.2 Reprovar — basta UM, desde que em estágio F3 (IC disponível)

| # | Critério | Limite | Justificativa |
|---|---|---|---|
| R1 | IC todo negativo | ci_high < 0, com n ≥ 30 e n_months ≥ 12 | Evidência negativa direta: o intervalo inteiro está abaixo de zero. É o espelho do critério A3. |
| R2 | PF claramente negativo | PF < 0,8, com n ≥ 30 e n_months ≥ 12 | Simétrico ao A5 com margem: abaixo de 0,8 o edge negativo não é ruído de amostra pequena. |
| R3 | Drawdown catastrófico | drawdown ≥ 50%, com n ≥ 30 | Acima de qualquer tolerância (o limite de aprovação é 30%); uma estratégia que perde metade do capital no forward não é candidata, qualquer que seja o resto. |
| R4 | Falha consistente no tempo | 0 de 4 blocos com PF > 1 E expectância < 0, com n ≥ 30 e n_months ≥ 12 | Espelho do A8: falha em todos os blocos é evidência contra, não azar de um trimestre ruim. |

### 4.6.3 Inconclusivo (`ficar_de_fora`) — todo o resto

- Estágios F0–F2 (antes dos 12 meses ou sem IC): sempre inconclusivo,
  qualquer que seja a estimativa pontual.
- Em F3: IC cruzando zero (`ci_low ≤ 0 ≤ ci_high`); PF em [0,8; 1,2];
  R1 sem significância após correção; blocos mistos (1–2 de 4 com PF > 1);
  drawdown em [30%, 50%); `outperformance_diluted ≤ 0` com o resto
  passando (falha A10 sem evidência negativa — inconclusivo, não reprovado).
- **Regra de desempate:** em dúvida entre `inconclusivo` e `reprovar`,
  fica `inconclusivo` — a reprovação exige um dos critérios R1–R4
  preenchido integralmente. Em dúvida entre `inconclusivo` e aprovar,
  fica `inconclusivo` — a aprovação exige TODOS os A1–A12.

### 4.6.4 O que NÃO é critério (rejeitado explicitamente)

- Desempenho em desenvolvimento: não aprova nem reprova no forward
  (§4.5.5 item 4).
- Taxa de acerto (win rate) isolada: não há limiar de win rate; uma
  estratégia pode ter win rate baixo e PF alto (e vice-versa). O Wilson
  da win rate é reportado, não decisório.
- Sharpe/Sortino/Calmar/CAGR: reportados, não decisórios nesta fase —
  são monotônicos com os critérios acima na maioria dos casos e
  adicionariam portões sem poder adicional. Podem virar critérios na
  Fase 5, com pré-registro.
- "A estratégia já foi reprovada no dev, logo reprovar no forward":
  proibido — o forward é independente; uma estratégia reprovada no dev
  que passe em A1–A12 no forward segue para validação adicional (o
  estado na biblioteca só muda por decisão humana, §4.4.8).

---

## 4.7 Reprodutibilidade

### 4.7.1 Determinismo

- Seeds fixas, herdadas da Fase 3: R1 `seed_base = 42` (+ offset por
  estratégia), 1.000 simulações; bootstrap `seed = 7`, 10.000 resamples,
  IC 90%. Nenhuma aleatoriedade sem seed; nenhum relógio de parede
  dentro do cálculo (`as_of` só carimba registros).
- Identidade determinística: mesmo descritor canônico → mesmo
  `experiment_id` (UUID5) e mesmos números. A reprodução é verificada
  por igualdade de `experiment_id` + métricas até a 4ª casa decimal +
  IC do bootstrap.
- Teste de regressão de determinismo do bootstrap (M13, §4.1(h) item 1):
  valores golden fixados + duas execuções em processos separados.

### 4.7.2 Versionamento por execução — nunca sobrescrever (lição D5)

- Todo artefato de execução leva sufixo de execução: CSVs congelados
  `..._exec<N>.csv`; JSONs de avaliação
  `forward_eval_<experiment_id>_exec<N>.json`; logs de suíte em
  `evidencias/` versionados com o hash do commit testado (lição D12).
  O erro D5 (2ª execução sobrescrevendo a 1ª, com `ja_existia: 15/15`)
  não se repete: o script de rodada FALHA se o artefato-alvo já existe
  com conteúdo diferente, em vez de sobrescrever.
- Cada rodada emite um manifesto (`forward_manifesto_<run_id>.json`) com:
  `git_commit`, `sha256` de cada CSV congelado, `experiment_id` de cada
  experimento, `n_trades`, hashes das linhas gravadas (via checkpoint),
  e o `publication_commit`. O manifesto é o que o auditor verifica —
  não a prosa do relatório (lição Q3/D3: todo arquivo citado num
  relatório existe no pacote, ou o relatório diz onde está e por quê).

### 4.7.3 Como um terceiro reproduz uma avaliação forward

1. Clonar o repositório no `git_commit` registrado na avaliação
   (`EvaluationRecord.git_commit`).
2. Obter os CSVs congelados da janela (hashes no manifesto da rodada;
   o binário `.sqlite` NÃO é necessário para reproduzir os números —
   só para verificar a cadeia de hashes, que usa cópia + `PRAGMA
   integrity_check` + `verify_integrity()`).
3. Rodar o script de reprodução (a criar no 4.1,
   `scripts/reproduzir_forward.py --run-id <id>`): reexecuta
   `run_experiment` com o mesmo descritor sobre os CSVs congelados.
4. Comparar: `experiment_id` deve ser idêntico (UUID5); métricas até a
   4ª casa; IC do bootstrap idêntico. Divergência em qualquer um dos
   três = reprodução falhou, e o relatório diz qual dos três divergiu.
5. Limitações declaradas: a reprodução exige os CSVs congelados (a API
   não é fonte de reprodução, §4.4.2); exige o `requirements.txt` +
   venv documentado no README do pacote (lição M2); e os testes que
   leem o holdout NÃO fazem parte do pacote forward (lição I6 — o
   holdout não é distribuído com o forward).

---

## 4.8 Três maiores riscos desta parte (motor forward + estatística)

1. **Amostras forward pequenas por muito tempo — e a pressão para baixar
   a barra.** O primeiro marco decisório é só aos 12 meses de forward
   (para 1d, ainda com poucos trades: ~250 candles de warm-up semeado
   resolvem o início, mas a acumulação de trades é lenta). Durante um
   ano, o resultado honesto mais provável é `inconclusivo` para quase
   tudo. O risco não é técnico — é de governança: a pressão para
   "aproveitar" um F2 promissor, afrouxar A2 ou decidir fora dos marcos.
   Mitigação de desenho: os marcos e os limiares estão pré-registrados
   aqui, antes de qualquer dado; mudá-los depois exige decisão humana
   registrada com justificativa — não ajuste silencioso.
2. **Vazamento na fronteira warm-up/corte.** A semeadura do warm-up com
   a cauda do histórico é correta, mas um off-by-one (pontuar um candle
   semeado, registrar contexto dele, ou usar um candle futuro no
   indicador da fronteira) é lookahead silencioso — e o erro favoreceria
   a estratégia, não a puniria. Mitigação: asserção de fronteira em
   cada rodada + teste de borda dedicado (§4.4.3). É o teste mais
   importante do 4.4; sem ele, nenhum número forward é confiável.
3. **Reincidência do padrão B5 por outra via: prosa divergindo do
   seletor.** A correção fecha `_verdict` e `_global_confidence`, mas o
   motor continua gerando texto (statements, hipóteses, relatórios) e
   qualquer texto novo pode voltar a afirmar mais do que os números
   sustentam — agora, por exemplo, via confiança de célula de regime
   ou via relatório de monitoramento. Mitigação: vocabulário fechado de
   veredictos (§4.1(d)), seção obrigatória de bootstrap em todo
   relatório (I14) e o teste fim a fim que proíbe a string "com
   evidência de vantagem" sem IC (§4.1(h) item 5). Ainda assim, revisão
   humana do texto gerado continua necessária a cada rodada.

## 4.9 O que depende de decisão humana (não decidir neste desenho)

1. **Emenda de contrato:** aceitar `"forward"` como valor de `segment`
   e as chaves novas em `result_summary` (`bootstrap_status`,
   `bootstrap_n_months`, `bootstrap_reason`, `corte_liquidacao_forcada`,
   `corte_liquidacao_entry_time`) + as tabelas `forward_runs` e
   `forward_decisions`.
2. **Calendário decisório e limiares:** aprovar os marcos 12/24 meses, a
   repartição de alfa 0,01/0,04, a substituição do WF 4/6 pela
   estabilidade entre blocos (A8/R4) e os pisos A4 (0,2%/trade) e A6
   (custos ×1,5). São os números que mais admitem discordância
   legítima — e que, uma vez aprovados, não mudam sem registro.
3. **Texto da correção B5:** aprovar o texto canônico das 14 correções
   (§4.1(g)) e autorizar o script one-shot do 4.1 a escrevê-las.
4. **Início da coleta:** confirmar o corte exato por símbolo/timeframe
   (discrepância do pressuposto, §4.1) e autorizar a primeira coleta ao
   vivo (quais símbolos/timeframes primeiro; recomendação deste desenho:
   todos os que já têm série histórica, começando por BTC 1h, que
   acumula mais rápido — a coleta em si não decide nada).
5. **Destino de `aprovar_para_validacao_adicional`:** definir o que é a
   "validação adicional" (paper estendido? revisão do Atlas? novo
   experimento?) — fora do escopo deste desenho, mas sem ela a decisão
   do seletor forward não tem consequência operacional definida.
