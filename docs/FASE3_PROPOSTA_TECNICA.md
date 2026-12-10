# ORION — Fase 3: proposta técnica (Missão 01: diagnóstico e arquitetura)

**Missão:** Fase 3, Missão 01 — diagnóstico e arquitetura técnica.
**Autorização:** diagnóstico, planejamento e documentação APENAS.
Nenhum código foi modificado nesta missão. Nenhum dado foi alterado.
Holdout fechado. Nenhuma operação real. Nenhuma estratégia alterada.
**Estado:** PROPOSTA — aguardando revisão do Atlas e decisão do Kauã.
Nenhuma implementação está autorizada por este documento.

**Base desta proposta:** a arquitetura do Núcleo de Inteligência
aprovada pelo Kauã em 06/12/2026 (`docs/ARQUITETURA_NUCLEO_INTELIGENCIA.md`),
o desenho técnico da Fase 1 (`docs/FASE1_DESENHO_TECNICO.md`) e o
estado real do código e do banco em 07/12/2026 (commit `ad50932`,
suíte 446/446, checkpoint `cefd9c7b`).

## Revisões (Missão 01 — revisão, 07/12/2026)

A arquitetura foi aprovada em princípio. Quatro ajustes foram
incorporados a esta revisão; nenhum deles muda a estrutura
(seis módulos isolados em `learning/`, sem tocar em `core/`, sem
tabelas novas, sem `risk/`, seletor só recomenda, evolução só
propõe, sem holdout, sem operação real):

1. **Amostragem (§7.2, §8, §9, §10):** o mínimo de 30 trades por
   regime NÃO é exigido para aprovar uma estratégia globalmente.
   Ele só vale para afirmações específicas sobre aquele regime.
   A aprovação global exige ≥ 30 trades no total.
2. **Regimes (Anexo A, §1.4, §4.3, §9 3.1):** especificação
   matemática congelada do contexto `ctx-v1` — fórmulas de ADX,
   volatilidade realizada e volume, limites, casos de borda e
   regra de congelamento. Nenhum ajuste posterior baseado nos
   resultados.
3. **Reexecução (§6, §9 3.2–3.3, §10):** EXP-1 e EXP-2 são
   reexecutados SOMENTE nos segmentos de desenvolvimento
   autorizados. Os resultados antigos são referência de regressão,
   não validação independente. O holdout permanece fechado e o
   laboratório recusa o segmento `holdout` nesta fase.
4. **Integridade (§6, §8, §9 3.2, §10):** identidade determinística
   de experimento (sem duplicatas em reexecuções), persistência
   atômica do ciclo (avaliação + experimento + trades numa só
   transação) e testes de falha entre gravações (recuperação e
   integridade verificadas).

---

## 1. Diagnóstico da arquitetura atual

### 1.1 O que existe (verificado no código e no banco)

| Camada | Estado | Linhas |
|---|---|---|
| `core/` (contracts, memory, governance, library) | Completo, testado, auditado (Fase 2) | 3.441 |
| `strategies/` (backtest, walk-forward, R1, bootstrap, holdout, 3 estratégias) | Completo para avaliação; sem integração em laboratório | 1.266 |
| `indicators/` (EMA, MACD, RSI, volume, OBV, VWAP, ADX) | Completo; ADX existe mas NÃO está no `compute_all` | 402 |
| `data/` (Coinbase, Yahoo, Brapi, cache, coleta) | Completo; 7 séries (2 e 4 anos) coletadas | 791 |
| `risk/` (limites, sizing, guards, manager) | Implementado, **NÃO aprovado**, não integrado | 412 |
| `dashboard/`, `reports/` | Placeholders (1 linha cada) | — |
| `config/` | Listas de ativos e parâmetros | 37 |
| `scripts/` (coleta, reavaliação, diagnósticos, seed, âncora) | Ferramentas ad hoc, sem módulo de orquestração | 2.267 |
| `tests/` | 48 arquivos, **446 testes, todos ok** | — |

### 1.2 O que a memória central já oferece (e nunca foi usado)

A Fase 2 entregou 15 tabelas append-only com cadeia de hashes,
checkpoint, backup/restauração e governança — e os métodos de escrita
para TODOS os registros do ciclo de aprendizado já existem:
`append_trade`, `append_evaluation`, `append_context`,
`append_hypothesis`, `append_hypothesis_state`,
`append_recommendation`, `append_learning`, `append_experiment`,
`append_analysis_report`, `append_performance_snapshot`.

**Mas o banco real nunca recebeu um registro de aprendizado:**
`contexts`, `hypotheses`, `experiments`, `trades`, `evaluations`,
`learnings`, `recommendations`, `performance` e `analysis_reports`
têm **0 linhas**. Só existem versões/estados/aprovações (3 cada) e
relatórios de integridade (6). Ou seja: o cofre está pronto e vazio.
A Fase 3 não precisa construir armazenamento — precisa construir
os **escritores** (os módulos que alimentam a memória) e os
**leitores** (os módulos que aprendem com ela).

### 1.3 O que as estratégias atuais significam para o aprendizado

As 3 estratégias registradas estão assim:

| Estratégia | Estado | Evidência (desenvolvimento) |
|---|---|---|
| TrendRSI v1.0.0 | REPROVADA | EXP-1: −53,64%, PF 0,79, R1 p = 0,5055 |
| MACD v1.0.0 | EM INVESTIGAÇÃO | EXP-1: +48,27%, PF 1,31, R1 p = 0,2517 — sem vantagem |
| TrendRSI-Breakout V2 | REPROVADA | EXP-2: −44,31%, PF 0,73, R1 p = 0,7433 |

**Consequência direta:** o sistema de aprendizado começa com
**zero estratégias validadas**. O seletor, no início, só poderá
recomendar "ficar de fora" — e isso é o comportamento CORRETO, não
um defeito. Qualquer proposta que prometa seleção útil no curto
prazo, com este universo, é desonesta. O valor da Fase 3 no início
é estrutural (registrar, medir, comparar com rigor), não preditivo.

### 1.4 O que o diagnóstico de regime já provou (e não provou)

O diagnóstico pré-registrado de 06/12/2026 (`scripts/diagnose_regime.py`)
usou ADX(14) com limiar 25 para separar tendência/consolidação e
concluiu:
- ADX na entrada **não prevê** o resultado (MACD: inconclusivo;
  TrendRSI: não apoiado);
- o regime DURANTE a operação separa resultados, mas é informação
  ex post (parcialmente tautológica);
- a mediana de volatilidade usada era in-sample.

**Consequência:** o detector de regimes da Fase 3 deve ser um
**contextualizador descritivo** (registra em que condição cada
resultado ocorreu), NÃO um filtro de entrada preditivo. Construir
um filtro "só opera se ADX > 25" seria aprender errado — os dados
já refutaram essa hipótese. O regime serve para construir a tabela
de evidências (estratégia × regime), não para decidir entradas.
A definição formal e congelada do regime está no **Anexo A**.

### 1.5 Lacunas (o que NÃO existe)

1. **Motor de aprendizado:** nenhum código lê avaliações/trades e
   produz aprendizados ou hipóteses.
2. **Laboratório:** backtest, walk-forward, R1 e bootstrap existem
   como funções soltas; não há uma interface única que receba uma
   hipótese pré-registrada e devolva uma avaliação registrada.
3. **Detector de regimes:** ADX existe como função; não há módulo
   que classifique o mercado e grave `MarketContext`.
4. **Seletor:** não existe.
5. **Monitoramento:** `dashboard/` e `reports/` são placeholders;
   não há snapshots de desempenho nem detecção de degradação.
6. **Evolução:** nenhum código propõe hipóteses ou melhorias
   (o contrato `RecommendationRecord` existe, sem escritor).
7. **Integração das estratégias:** a biblioteca registra as 3
   estratégias (seed da Fase 2), mas nada as alimenta com
   avaliações novas — o ciclo está aberto nas duas pontas.

### 1.6 Reconciliação de fases (ponto para o Atlas confirmar)

O plano aprovado em 06/12/2026 previa 8 fases (0–7), onde a
"Fase 3" era "integração das estratégias". Essa integração JÁ
aconteceu dentro da Fase 2 (biblioteca + seed das 3 estratégias,
com aprovação vinculada e consumo único). Esta proposta trata a
nova **Fase 3** como o sistema de aprendizado — correspondente às
antigas fases 4–7 (ciclo de aprendizado, laboratório, seletor,
simulação contínua). Se o Atlas preferir manter a numeração
original, as sub-etapas abaixo (3.1–3.7) passam a ser as fases
4–7. A numeração não muda o conteúdo; a decisão é dele.

---

## 2. Componentes que podem ser reutilizados

Nada do que existe é jogado fora. Reutilização, por componente:

| Componente | Reuso na Fase 3 | Como |
|---|---|---|
| `core/memory.py` | Total | Escritas e leituras do ciclo, sem nenhuma mudança de esquema |
| `core/contracts.py` (C1–C15) | Total | Todos os registros do ciclo já têm contrato e validação |
| `core/governance.py` | Total | Autorização de aberturas, fases e ações; `open_holdout()` (R2) é o mecanismo quando o holdout for autorizado |
| `core/library.py` | Total | Registro e estados das estratégias; novas versões passam por aqui |
| `strategies/backtest.py` | Total, via adaptador | `run_backtest`, `evaluate_strategy` — sem mudar a semântica |
| `strategies/walkforward.py` | Total, via adaptador | `walk_forward_lab` |
| `strategies/r1.py` | Total | `generate_random_entries`, `r1_pvalue` (gerador corrigido) |
| `strategies/bootstrap.py` | Total | `block_bootstrap_expectancy` |
| `strategies/metrics.py` | Total | Sharpe, Sortino, PF, expectância, drawdown, Wilson, CAGR/Calmar |
| `strategies/holdout.py` | Total | `split_development`, `holdout_split`, `prepare_segment` |
| `indicators/trend.py::adx` | Total | ADX(14) para o contextualizador (não entra no `compute_all`) |
| `indicators/compute.py` | Total, sem mudança | `compute_all` continua como está — as estratégias não mudam |
| `data/` (coleta, cache) | Total | Novas coletas usam o mesmo coletor; nada de fonte nova sem necessidade |
| `risk/` | **NÃO reutilizar nesta fase** | Implementado mas NÃO aprovado; a Fase 3 não ativa risco. Seletor e monitor consideram risco só como métrica (drawdown, exposição), não como mecanismo |
| `scripts/reevaluate_lab.py`, `diagnose_regime.py`, `run_exp2.py` | Como referência e como teste de regressão | Os resultados conhecidos (EXP-1/EXP-2) viram o padrão-ouro da primeira rodada do laboratório |
| Metodologia EXP-0/EXP-1 (`docs/PLANO_EXPERIMENTOS.md`) | Total | Família 2m, Bonferroni/Holm, bootstrap 90%, R1, warm-up 250 — é a metodologia do laboratório |

---

## 3. Componentes novos necessários

Seis módulos novos, num pacote novo `learning/` (justificativa na
§4). Nenhum deles toca em `core/`:

| # | Módulo novo | Responsabilidade única |
|---|---|---|
| 1 | `learning/context.py` — Contextualizador | Classificar o regime de cada instante e gravar `MarketContext` |
| 2 | `learning/lab.py` — Laboratório de validação | Executar UMA hipótese pré-registrada e registrar avaliação + experimento |
| 3 | `learning/engine.py` — Motor de aprendizado | Agregar avaliações/trades em aprendizados e hipóteses |
| 4 | `learning/selector.py` — Seletor inteligente | Montar a tabela de evidências e emitir recomendações (nunca ordens) |
| 5 | `learning/monitor.py` — Monitoramento | Snapshots de desempenho e detecção de degradação |
| 6 | `learning/evolution.py` — Sistema de evolução | Propor hipóteses e melhorias a partir de evidências |

Mais dois artefatos, sem código de produção novo:
- `learning/adapters.py` — adaptadores finos que chamam as funções
  existentes (backtest, WF, R1, bootstrap) e traduzem o resultado
  para os contratos da memória, sem mudar as funções originais.
- `reports/` (primeiro uso real do placeholder) — relatórios
  textuais/JSON do ciclo em `storage/reports/`; o painel visual
  (Streamlit) fica para depois do monitoramento, como sub-etapa
  opcional.

---

## 4. Arquitetura proposta e comunicação entre módulos

### 4.1 Princípios

1. **O `core/` é o núcleo confiável e não muda.** Memória,
   contratos, governança e biblioteca já foram auditados; a Fase 3
   só os USA (leituras e appends). Qualquer mudança em `core/`
   exigiria nova auditoria — o desenho evita isso.
2. **Pacote novo `learning/` isolado.** Todo código novo vive em
   `learning/`; ele importa `core` e `strategies`, nunca o
   contrário. Um defeito no aprendizado não corrompe a memória.
3. **A memória é a única fonte de verdade do aprendizado.** Os
   módulos não guardam estado próprio entre execuções: tudo que o
   sistema "sabe" está nas 15 tabelas. Apagou o `learning/`? A
   memória continua íntegra e o aprendizado pode ser refeito.
4. **O seletor não opera.** Ele emite `RecommendationRecord`
   (`simular` | `recomendar` | `ficar_de_fora`). Não há caminho de
   código do seletor para nenhuma corretora, e não haverá.
5. **Autonomia em níveis (do desenho aprovado):** Nível 1
   (registro e estatística automáticos) nas sub-etapas 3.1–3.5;
   Nível 2 (propostas) na 3.6; Nível 3 (mudanças controladas)
   nunca automático — sempre com autorização humana.

### 4.2 Diagrama de comunicação

```
                    ┌─────────────────┐
                    │   data/ (coleta)│
                    └────────┬────────┘
                             │ séries OHLCV
                             ▼
              ┌──────────────────────────────┐
              │ learning/context.py          │
              │ regime + volatilidade + vol. │
              └──────────────┬───────────────┘
                             │ MarketContext (append)
                             ▼
   ┌───────────────────────────────────────────────────┐
   │ core/memory.py — 15 tabelas append-only (Fase 2)  │
   │ contexts · trades · evaluations · hypotheses ·    │
   │ experiments · learnings · recommendations ·       │
   │ performance · analysis_reports · library · gov.   │
   └───────────────────────────────────────────────────┘
        ▲  append/read   ▲  append/read   ▲  append/read
        │                │                │
┌───────┴───────┐ ┌──────┴───────┐ ┌──────┴────────┐
│ learning/lab  │ │ learning/    │ │ learning/     │
│ (backtest, WF,│ │ engine       │ │ selector      │
│  R1, bootstrap)│ │ (agrega →    │ │ (tabela de    │
└───────┬───────┘ │  hipóteses)  │ │  evidências)  │
        │         └──────┬───────┘ └──────┬────────┘
        │                │  HypothesisRecord
        │                ▼                │ RecommendationRecord
        │         ┌─────────────┐         ▼
        └────────▶│ learning/   │   ┌──────────┐
                  │ evolution   │   │ learning/│
                  │ (propõe,    │   │ monitor  │
                  │  não muda)  │   │ (snapshot│
                  └─────────────┘   │  + alerta)│
                                    └──────────┘
   Todos os módulos leem/escrevem SÓ via core/memory.
   Nenhum módulo escreve no outro. Nenhum módulo toca em risk/.
```

### 4.3 Contratos entre módulos (resumo)

- **Contexto:** `learning/context.py` recebe um DataFrame e
  devolve `MarketContext` (regime, adx14, realized_vol_20,
  volume_ratio, warm_up_rows, features_version=`ctx-v1`),
  calculado exatamente conforme o **Anexo A**.
- **Laboratório:** recebe `HypothesisRecord` (pré-registrada) +
  série + configuração de custos; devolve `EvaluationRecord` +
  `ExperimentRecord` (ambos persistidos atomicamente na mesma
  transação lógica: se a avaliação falha, nada é registrado).
- **Motor:** lê `evaluations` + `trades` + `contexts`; devolve
  `LearningRecord` (com `evidence_refs` apontando as avaliações) e
  `HypothesisRecord` novas (origem `motor`).
- **Seletor:** lê `evaluations` + `contexts` (+ `strategy_states`
  via `library`); devolve `RecommendationRecord`.
- **Monitor:** lê `evaluations`/`trades` ao longo do tempo; devolve
  `PerformanceSnapshot` + relatório de degradação.
- **Evolução:** lê `learnings` + `evaluations`; devolve
  `HypothesisRecord` (origem `motor`, estado inicial "proposta" no
  log `hypothesis_states`).

---

## 5. Fluxo completo de aprendizado

O ciclo da missão (Observar → Analisar → Simular → Avaliar →
Registrar → Aprender → Validar → Propor evolução), instanciado:

1. **Observar** — `data/collector` traz a série (ou usa o histórico
   existente); `learning/context.py` classifica cada instante
   (regime, volatilidade, volume) e grava `MarketContext`.
2. **Analisar** — o motor consulta a biblioteca (`library`) e as
   avaliações existentes: o que já se sabe sobre cada estratégia,
   em cada regime, com qual amostra.
3. **Simular** — o laboratório executa a hipótese pré-registrada
   sobre a série (backtest + walk-forward), sempre com custos
   (0,1% por lado + 5 bps slippage) e warm-up correto. Nada é
   "operado": é simulação registrada.
4. **Avaliar** — métricas (expectância, PF, drawdown, Sharpe,
   Sortino, Calmar, Wilson) + R1 (comparação com entradas
   aleatórias) + bootstrap em blocos (IC 90% da expectância).
5. **Registrar** — avaliação + experimento + trades (cada trade
   com estratégia/versão, contexto, custos e resultado) vão para a
   memória, com hashes e cadeia. O que não foi registrado, não
   aconteceu.
6. **Aprender** — o motor agrega: por (estratégia, regime), qual a
   expectância, o PF e o tamanho da amostra; identifica padrões
   (ex.: "TrendRSI perde em consolidação, 252 trades, 15% de
   acerto" — fato já conhecido do diagnóstico) e grava
   `LearningRecord` com confiança (baixa/média/alta) e evidências.
7. **Validar** — toda hipótese nova do motor passa pelo laboratório
   em dados que NÃO foram usados para formulá-la (validação
   fora-da-amostra da hipótese, não só do backtest). Sem validação,
   a hipótese não vira recomendação.
8. **Propor evolução** — a evolução transforma aprendizados
   validados em propostas: uma nova hipótese, um novo experimento
   ou uma nova versão de estratégia — sempre como PROPOSTA
   (registro), nunca como mudança. A criação da versão passa por
   `library.register_version` com aprovação humana, como na Fase 2.

O ciclo se repete; cada volta deixa a memória maior e o seletor
mais informado. **O ciclo nunca decide operar sozinho.**

---

## 6. Estrutura de dados necessária

**Nenhuma tabela nova.** As 15 tabelas da Fase 2 já cobrem o ciclo
inteiro. O que muda é o CONTEÚDO (de 0 linhas para registros reais)
e as leituras (consultas novas, sem mudar o esquema):

| Dado do ciclo | Onde vive (tabela existente) |
|---|---|
| Contexto de mercado por instante | `contexts` (`MarketContext`) |
| Operação simulada (com contexto e custos) | `trades` (`TradeRecord`, `origin="simulada"`) |
| Avaliação de uma hipótese | `evaluations` (`EvaluationRecord` + `Metrics`) |
| Execução de um experimento | `experiments` (`ExperimentRecord`, com `family_m`) |
| Hipótese (pré-registrada) e seu estado | `hypotheses` + `hypothesis_states` |
| Aprendizado (com evidências e confiança) | `learnings` (`LearningRecord`) |
| Recomendação do seletor | `recommendations` (`RecommendationRecord`) |
| Desempenho ao longo do tempo | `performance` (`PerformanceSnapshot`) |
| Análise descritiva | `analysis_reports` (`AnalysisReport`) |

**Tabela de evidências do seletor: é uma VISÃO derivada, não uma
tabela.** Ela é calculada por consulta sobre `evaluations` +
`contexts` (agregação por estratégia × regime) a cada uso. Não
armazenar a tabela evita que ela divirja dos dados de origem.

**Primeira carga (sub-etapa 3.3):** a memória tem 0 avaliações,
mas os resultados EXP-1/EXP-2 existem nos relatórios. A primeira
rodada do laboratório **re-executa** essas avaliações pelo novo
caminho (não importa os números antigos) **somente nos segmentos
de desenvolvimento autorizados** — os mesmos 24 meses usados em
EXP-1/EXP-2. Os resultados antigos servem como **referência de
regressão** (o laboratório precisa reproduzir os valores conhecidos
dentro da tolerância), **não como validação independente**: uma
reexecução não valida a estratégia, só prova que o laboratório
está correto. O holdout permanece fechado: o laboratório recusa
o segmento `holdout` nesta fase, e nenhuma reexecução o toca.

**Sem duplicatas (revisão 4):** uma reexecução não pode criar
registros duplicados. Cada experimento tem uma identidade
determinística: o hash canônico do descritor
(hipótese + segmento + método + custos + commit git + manifesto
dos dados). Antes de gravar, dentro da mesma transação, o
laboratório verifica se já existe um experimento com essa
identidade — se existir, a reexecução é recusada (ou devolve o
registro existente, sem escrever nada). Avaliação, experimento e
trades de um mesmo ciclo são persistidos numa **única transação**
(`memory.transaction()`, com rollback em caso de erro) — ou tudo
é gravado, ou nada é. Falha no meio do ciclo nunca deixa registro
parcial (ver os testes na §10).

**Regra de imutabilidade mantida:** correção = novo registro com
`correction_of`; nada é apagado ou reescrito. Novas tabelas, se um
dia forem necessárias, exigem emenda a este desenho + nova
auditoria (o checkpoint cobre o esquema).

---

## 7. Métodos estatísticos e critérios de validação

### 7.1 Métodos (reutilizados da metodologia EXP-0/EXP-1)

- **Backtest long-only** com execução no fechamento do candle
  seguinte ao sinal, custos 0,1%/lado + 5 bps slippage, warm-up
  250 (mínimo 200 no lab).
- **Walk-forward** em 6 janelas (treino/teste), com PF e média por
  janela — consistência entre janelas, não só o total.
- **R1** (entradas aleatórias, gerador corrigido): o resultado
  precisa superar o acaso; p-valor da família controlada.
- **Bootstrap em blocos** (mínimo 12 meses de entradas): IC 90%
  da expectância; o limite inferior precisa ser > 0.
- **Métricas:** expectância, Profit Factor, drawdown máximo,
  Sharpe, Sortino, Calmar, CAGR, intervalo de Wilson.
- **Família de tentativas 2m** (binomial + R1 por combinação):
  Bonferroni e Holm a 0,05; o teste binomial de 50% é só métrica
  complementar e NÃO aprova nada (ressalva do Atlas).

### 7.2 Critérios de aprovação de uma estratégia (para o seletor)

Todos conjuntivos (todos precisam passar; a disjunção foi um ponto
pendente da Fase 1 e aqui se decide: **conjuntivo**):

1. Expectância líquida > 0 com IC 90% do bootstrap com limite
   inferior > 0.
2. Profit Factor > 1,2 (margem, não só > 1).
3. R1 p-valor < 0,05 após correção da família.
4. Walk-forward: PF > 1 em ao menos 4 das 6 janelas.
5. Drawdown máximo < 30% (ou o limite de risco vigente, se menor).
6. Amostra mínima global: **≥ 30 trades no total** (para a
   aprovação global da estratégia).
7. Custos já incluídos em todos os números (líquido, não bruto).
8. **Afirmação sobre um regime específico: ≥ 30 trades NAQUELA
   célula (estratégia × regime).** O mínimo por regime só é
   exigido quando há uma afirmação sobre o desempenho naquele
   regime. Sem 30 trades na célula, o seletor pode aprovar a
   estratégia globalmente (se os demais critérios passarem), mas
   NÃO pode afirmar nada sobre o regime — a recomendação sai sem
   qualificação por regime, e a célula é marcada "sem evidência".

Menos que isso = **SEM EVIDÊNCIA** → o seletor recomenda
`ficar_de_fora`. Os critérios valem para qualquer estratégia,
inclusive as atuais: hoje, nenhuma passa — o que é consistente
com EXP-1/EXP-2.

### 7.3 Critérios para uma hipótese do motor ser aceita

- Afirmação falseável e pré-registrada (antes de qualquer teste).
- Critérios de aprovação/descarte declarados junto (campo
  `approval_criteria` do contrato).
- Validação em dados não usados na formulação.
- Efeito reproduzível na re-execução (mesmo seed, mesmo resultado).

---

## 8. Controles contra overfitting, vazamento e falsas descobertas

| Risco | Controle (onde vive) |
|---|---|
| Lookahead (usar o futuro) | Warm-up e execução no candle seguinte (backtest); o laboratório rejeita séries sem warm-up suficiente; indicadores só usam dados até o instante da decisão |
| Overfitting por ajuste de parâmetros | Parâmetros são fixos por versão; o laboratório NÃO otimiza; nova variante = nova hipótese pré-registrada, não ajuste |
| Falsas descobertas por tentativas múltiplas | Família 2m com Bonferroni/Holm; TODAS as hipóteses testadas são registradas (inclusive as descartadas) — não existe "tentativa invisível" |
| Vazamento dev → validação | Segmentos separados por calendário (24 dev + 12 holdout + warm-up); o laboratório registra o `segment` de cada experimento; experimento sem segmento declarado é recusado |
| Holdout parcialmente exposto | O holdout NÃO é a validação principal: a validação primária é forward/paper (dados novos, após o pré-registro). O holdout só é consultado como checagem secundária, com `open_holdout()` (R2) e aprovação específica |
| Viés de seleção (só mostrar o que deu certo) | Aprendizados e experimentos falhos são registrados com o mesmo peso; o motor agrega TODAS as avaliações, não só as positivas |
| Misturar real e simulado | `TradeRecord.origin` distingue; o seletor e o monitor nunca misturam as duas populações |
| Amostra pequena parecendo padrão | Mínimo de 30 trades para a aprovação global; mínimo de 30 trades por célula SOMENTE para afirmações sobre aquele regime (§7.2, item 8); confiança "alta" exige amostra grande + validação independente; abaixo disso, o aprendizado nasce com confiança "baixa" e sem recomendação |
| Degradação silenciosa | Monitor compara janelas rolantes com a linha de base; queda de expectância ou drawdown além do limite gera alerta (relatório, não ação automática) |
| Reexecução criando duplicatas ou registro parcial | Identidade determinística de experimento (hash do descritor canônico) verificada antes de gravar; avaliação + experimento + trades numa única transação com rollback; `verify_integrity()` após cada falha simulada (§6, §10) |
| O motor "aprender" uma coincidência | Toda hipótese do motor precisa de validação fora-da-amostra antes de virar recomendação; o aprendizado é agregado (padrão em muitas operações), nunca memorizado (operação isolada) |
| Reescrita do passado | Append-only + hash + checkpoint (Fase 2); correção = novo registro |

---

## 9. Plano de implementação dividido em etapas

Cada sub-etapa: implementação + testes + relatório + aprovação
antes da próxima. Nenhuma sub-etapa autoriza operações reais,
abertura do holdout, ativação do risco ou mudança em estratégias.

### 3.1 — Contextualizador (regime)
- **Escopo:** `learning/context.py`: ADX(14) + volatilidade
  realizada (20) + volume_ratio → `MarketContext`, gravado na
  memória. `features_version="ctx-v1"`, calculado exatamente
  conforme o **Anexo A** (especificação congelada). Não muda
  `compute_all`.
- **Depende de:** nada novo (ADX existe; contrato existe).
- **Aprovação:** contextos gravados para as 7 séries; regimes
  reproduzíveis (mesma série, mesmo resultado); teste com série
  sintética de tendência e de consolidação; os critérios conferem
  com o Anexo A — qualquer desvio exige nova versão (`ctx-v2`)
  com aprovação, nunca ajuste silencioso.

### 3.2 — Laboratório de validação
- **Escopo:** `learning/lab.py` + `learning/adapters.py`: uma
  função que recebe hipótese pré-registrada + série + custos e
  executa backtest + WF + R1 + bootstrap, registrando
  `EvaluationRecord` + `ExperimentRecord` (e os trades) **numa
  única transação**, com identidade determinística de experimento
  (sem duplicatas em reexecuções). Recusa experimento sem
  hipótese pré-registrada, sem segmento, ou com segmento
  `holdout` (nesta fase).
- **Depende de:** 3.1 (contexto para vincular trades a regimes).
- **Aprovação:** re-executa EXP-1/EXP-2 **somente no segmento de
  desenvolvimento** e reproduz os valores conhecidos dentro da
  tolerância (prova de regressão — não validação); um experimento
  sem pré-registro é recusado; uma falha no meio não deixa
  registro parcial; uma reexecução do mesmo experimento é
  recusada como duplicata; após falha simulada, `verify_integrity`
  continua ok.

### 3.3 — Ciclo de aprendizado (motor, primeira carga)
- **Escopo:** `learning/engine.py`: agrega avaliações + trades +
  contextos em `LearningRecord` (com evidências e confiança) e
  gera `HypothesisRecord` (origem `motor`). Primeira carga: as
  avaliações re-executadas em 3.2 (só desenvolvimento).
- **Depende de:** 3.2.
- **Aprovação:** aprendizados reproduzem os fatos conhecidos
  (ex.: TrendRSI em consolidação é perdedor, com os números do
  diagnóstico); **nenhuma hipótese sobre um regime é gerada com
  menos de 30 trades na célula** (a regra dos 30 por regime só
  vale para afirmações sobre o regime — §7.2, item 8); hipóteses
  globais exigem ≥ 30 trades no total; confiança "alta" nunca
  aparece sem validação.

### 3.4 — Seletor inteligente
- **Escopo:** `learning/selector.py`: tabela de evidências
  (derivada, por estratégia × regime) + `RecommendationRecord`.
  Regra: sem todos os critérios da §7.2 → `ficar_de_fora`.
- **Depende de:** 3.3.
- **Aprovação:** com os dados atuais, o seletor recomenda
  `ficar_de_fora` para todas as combinações (o resultado correto);
  teste com dados sintéticos onde uma estratégia fictícia passa em
  todos os critérios → o seletor a recomenda (prova de que a
  regra funciona nos dois sentidos).

### 3.5 — Monitoramento
- **Escopo:** `learning/monitor.py` + primeiro uso real de
  `reports/`: `PerformanceSnapshot` por período + detecção de
  degradação (expectância rolante vs. linha de base, drawdown) +
  relatório textual/JSON em `storage/reports/`.
- **Depende de:** 3.4 (usa as recomendações como linha de base).
- **Aprovação:** degradação sintética é detectada; sem dados
  novos, o monitor não inventa alertas; o painel visual fica fora
  desta sub-etapa (só relatório).

### 3.6 — Sistema de evolução (Nível 2)
- **Escopo:** `learning/evolution.py`: transforma aprendizados
  validados em propostas (`HypothesisRecord` novas + sugestão de
  experimento). Só propõe; nada é criado, validado ou registrado
  como versão sem aprovação humana.
- **Depende de:** 3.3–3.5.
- **Aprovação:** as propostas citam as evidências que as geraram;
  nenhuma proposta altera estratégia, parâmetro ou estado; o
  humano pode rejeitar sem deixar resíduo.

### 3.7 — Simulação contínua
- **Escopo:** laço de simulação (paper): novas séries (ou novos
  dados das mesmas fontes) passam por observar → simular →
  avaliar → registrar, periodicamente, com `origin="simulada"` e
  sem tocar no holdout sem autorização específica. É a operação
  contínua do ciclo, não um módulo novo grande — é a orquestração
  das sub-etapas anteriores.
- **Depende de:** 3.1–3.6.
- **Aprovação:** uma rodada completa do ciclo com dados novos
  (forward) sem erros, com todos os registros na memória e o
  seletor atualizado; o laço NÃO abre o holdout sozinho.

---

## 10. Testes e critérios objetivos de aprovação de cada etapa

Regra geral (herdada da Fase 2): cada sub-etapa entrega testes
unitários + teste de integração com a memória real (temporária) +
relatório, e só avança com aprovação.

| Sub-etapa | Testes exigidos | Critério objetivo |
|---|---|---|
| 3.1 | Regime em série sintética de tendência e de consolidação; reprodutibilidade; `features_version` gravada | 100% dos testes; regimes conferem com o esperado nas sintéticas; contextos verificáveis na cadeia |
| 3.2 | Regressão EXP-1/EXP-2 dentro da tolerância (só desenvolvimento); recusa sem pré-registro; recusa sem segmento; **recusa do segmento `holdout`**; falha sem registro parcial; **reexecução do mesmo experimento recusada como duplicata**; **falha simulada entre gravações** (erro lançado entre appends → rollback total, `verify_integrity` ok, zero linhas parciais); **reexecução concorrente** do mesmo experimento (duas threads → exatamente um registro) | 100% dos testes; valores reproduzidos; suíte completa ok; cadeia íntegra após cada falha |
| 3.3 | Agregação confere com o diagnóstico conhecido; **hipótese sobre regime só com ≥ 30 trades na célula**; hipótese global com ≥ 30 no total; confiança nunca "alta" sem validação | 100% dos testes; aprendizados com evidências apontando avaliações reais |
| 3.4 | `ficar_de_fora` com os dados atuais; recomendação com dados sintéticos favoráveis; nunca recomenda estratégia REPROVADA; **estratégia aprovada globalmente com < 30 trades num regime NÃO gera afirmação sobre esse regime** (célula "sem evidência") | 100% dos testes; as duas direções provadas |
| 3.5 | Degradação sintética detectada; sem alerta sem dados; snapshot íntegro na cadeia | 100% dos testes; relatório gerado e legível |
| 3.6 | Proposta cita evidências; nada é alterado; rejeição humana sem resíduo | 100% dos testes; zero efeitos colaterais |
| 3.7 | Rodada forward completa; registros íntegros; seletor atualizado; holdout NÃO tocado | 100% dos testes; suíte completa ok; banco real verificado somente-leitura |

Em todas: suíte completa sem regressão; banco real verificado
somente-leitura; checkpoint após cada sub-etapa aprovada.

---

## 11. Riscos técnicos e limitações

1. **O universo é pequeno e sem vencedor.** 7 séries, 3
   estratégias, zero validadas. O sistema passará muito tempo
   dizendo "ficar de fora". Isso é correto — mas é preciso alinhar
   a expectativa: a Fase 3 constrói a CAPACIDADE de aprender, não
   um sinal de operação.
2. **Regimes podem não generalizar.** A evidência atual (ADX não
   prevê resultado) sugere que a segmentação por regime pode ter
   pouco poder. Se a tabela de evidências por regime ficar vazia
   de conclusões, o seletor continuará global — e o relatório
   dirá isso, sem inventar regime útil.
3. **Holdout parcialmente exposto.** A validação forte depende de
   dados futuros (forward/paper), que ainda não existem. Até lá,
   as conclusões são limitadas ao desenvolvimento.
4. **O motor só aprende com o que foi avaliado.** Sem novas
   avaliações (novas estratégias ou novos dados), o aprendizado
   estagna. A evolução depende de hipóteses humanas ou do motor —
   e o motor só propõe a partir do que já viu.
5. **Custo computacional baixo, mas não zero.** Backtests em 35 mil
   linhas são rápidos; o bootstrap em blocos e o R1 com milhares
   de simulações são os gargalos (segundos a minutos por
   avaliação). A simulação contínua precisa de limite de
   frequência (ex.: rodada diária, não por candle).
6. **Risco de complexidade acidental.** Seis módulos novos + um
   pacote novo é o tamanho certo; mais que isso (fila, serviço,
   banco novo) seria sobre-engenharia. O desenho recusa
   deliberadamente: banco novo, fila de tarefas, serviço contínuo
   e painel visual nesta fase.
7. **Dependência de dados externos.** Yahoo instável (429),
   Brapi sem token só libera 4 ativos. A coleta para a simulação
   contínua precisa do mesmo tratamento de erros e fontes
   alternativas da Etapa 2.
8. **Aprovação humana como gargalo.** Nível 2/3 exige Atlas/Kauã
   para cada nova versão. É intencional (segurança), mas significa
   que o ciclo não anda sozinho.

---

## 12. Estimativa de complexidade e dependências

Estimativa em esforço relativo (1 unidade ≈ o esforço de uma
etapa média da Fase 2, ex.: correções C1/I1). Sem promessa de
prazo em dias — o ritmo depende das aprovações entre etapas.

| Sub-etapa | Complexidade | Linhas novas (código + testes, estimado) | Dependências |
|---|---|---|---|
| 3.1 Contextualizador | Baixa | ~250 | ADX existente; contrato `MarketContext` |
| 3.2 Laboratório | Média | ~500 | backtest, WF, R1, bootstrap, métricas |
| 3.3 Motor (1ª carga) | Média-alta | ~600 | 3.2; avaliações re-executadas |
| 3.4 Seletor | Média | ~400 | 3.3; critérios da §7.2 |
| 3.5 Monitoramento | Média | ~450 | 3.4; `reports/` |
| 3.6 Evolução | Média | ~350 | 3.3–3.5 |
| 3.7 Simulação contínua | Média (orquestração) | ~300 | 3.1–3.6; coletor |
| **Total** | | **~2.850** | |

**Dependências externas:** nenhuma nova. Python, pandas, numpy e
SQLite (já usados). Nenhum serviço pago, nenhuma API nova, nenhum
pacote de ML — o "aprendizado" aqui é estatístico e baseado em
regras explícitas, não é um modelo de machine learning treinado.
Se um dia fizer sentido um modelo (ex.: classificador de regime),
isso será uma proposta separada, com desenho próprio — não entra
nesta fase.

**Dependências de decisão (fora do código):** confirmação da
renumeração de fases (§1.6); definição de quem aprova cada
sub-etapa (Atlas, como nas fases anteriores); frequência da
simulação contínua (proposta: diária, a decidir); e o texto
integral da terceira auditoria do Luffy, que não estava neste
chat — se ela contém achados sobre a Fase 2 que afetem este
desenho, eles precisam ser incorporados antes da implementação.

---

## Decisões que esta proposta pede ao Atlas e ao Kauã

1. Confirmar a renumeração (§1.6): a nova Fase 3 cobre as antigas
   fases 4–7, em sub-etapas 3.1–3.7.
2. Confirmar o critério conjuntivo da §7.2 (todos os critérios
   precisam passar).
3. Confirmar o pacote novo `learning/` isolado do `core/`.
4. Confirmar que nenhuma tabela nova é criada nesta fase.
5. Confirmar que `risk/` continua fora de escopo (não ativado).
6. Confirmar a primeira carga por re-execução (3.2/3.3), não por
   importação dos números antigos.
7. Autorizar (ou não) o início da sub-etapa 3.1 — a implementação
   só começa com autorização específica por sub-etapa.
8. Confirmar a especificação congelada do contexto (Anexo A).

---

## Anexo A — Especificação congelada do contexto (`ctx-v1`)

Esta é a definição formal das regras de regime, volatilidade e
volume. **Ela está congelada antes de qualquer teste.** Nenhum
limite, fórmula ou período abaixo pode ser ajustado com base nos
resultados. Qualquer mudança exige nova versão (`ctx-v2`),
aprovação, e os contextos antigos continuam válidos sob `ctx-v1`
(a versão está gravada em cada linha de `contexts`).

### A.1 Fontes (código existente, sem mudança)

- ADX: `indicators/trend.py::adx` (Wilder, período 14).
- Volatilidade realizada: mesma fórmula de
  `scripts/diagnose_regime.py` (log-retornos, janela 20).
- Volume: `indicators/volume.py::volume_ratio` (volume / SMA 20).

### A.2 ADX(14) — fórmulas

Com `H`, `L`, `C` as séries de máxima, mínima e fechamento, e
`prev_*` o valor do candle anterior:

- `TR = max(H − L, |H − C_prev|, |L − C_prev|)`
- `up = H − H_prev`; `down = L_prev − L`
- `+DM = up` se `up > down` e `up > 0`, senão `0`
- `−DM = down` se `down > up` e `down > 0`, senão `0`
- Suavização de Wilder: média móvel exponencial com
  `alpha = 1/14`, `adjust=False`, `min_periods=14`, aplicada a
  `TR`, `+DM` e `−DM` → `TR_s`, `+DM_s`, `−DM_s`
- `+DI = 100 · +DM_s / TR_s`; `−DI = 100 · −DM_s / TR_s`
- `DX = 100 · |+DI − −DI| / (+DI + −DI)`
- `ADX =` suavização de Wilder de `DX` (mesmo `alpha`)

O ADX é `NaN` até haver dados suficientes para as duas
suavizações (na prática, os primeiros ~28 candles).

### A.3 Regra do regime

Sobre o ADX(14) no instante classificado (`as_of`):

| Condição | `regime` |
|---|---|
| `adx14` é `NaN` (dados insuficientes) | `indefinido` |
| `adx14 > 25,0` | `tendencia` |
| `adx14 ≤ 25,0` | `consolidacao` |

O limiar **25,0** é o mesmo usado no diagnóstico de 06/12/2026
e no docstring de `adx`. O regime é definido SOMENTE pelo ADX.
Volatilidade e volume NÃO participam da classificação — são
características registradas, não portas de decisão.

### A.4 Volatilidade realizada (20 períodos)

- `logret_t = ln(C_t / C_{t-1})`
- `realized_vol_20 = desvio-padrão amostral (ddof=1) dos últimos
  20 log-retornos`
- `None` quando há menos de 20 log-retornos disponíveis.

### A.5 Volume

- `volume_ratio = volume / SMA(volume, 20)`, onde SMA é a média
  móvel simples de 20 períodos do volume.
- `None` quando a SMA é 0 ou indefinida (divisão por zero vira
  `None`, nunca infinito). Volume zero com SMA válida dá razão 0.

### A.6 Aquecimento e casos de borda

- O contexto é calculado sobre o segmento já aquecido (regra de
  warm-up do laboratório, 250 candles); `warm_up_rows` registra
  quantas linhas foram usadas para aquecer.
- Se a série for curta demais para qualquer característica, a
  linha de contexto é gravada com `None` na característica e
  `regime = indefinido` quando o ADX é `None`. Nunca se inventa
  valor.
- **Rejeitado explicitamente:** a divisão de volatilidade pela
  mediana in-sample usada no diagnóstico (`vol_median`) NÃO faz
  parte do `ctx-v1`. Ela era in-sample e não é uma regra de
  classificação.

### A.7 Regra de congelamento

- Este anexo é a especificação. O contextualizador (3.1) deve
  implementar exatamente estas fórmulas e limites, e os testes
  de 3.1 conferem a saída contra esta especificação.
- Mudança de qualquer limite, período ou fórmula = nova
  `features_version` (`ctx-v2`), com aprovação e registro do
  motivo. Contextos antigos não são reescritos.
- Nenhum limite pode ser ajustado depois de ver os resultados
  dos testes. Se um limite se mostrar inadequado, o caminho é
  propor `ctx-v2` com justificativa — nunca editar `ctx-v1`.
