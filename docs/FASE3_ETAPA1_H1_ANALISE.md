# H1 — Análise para fechamento (Fase 3, Etapa 1)

**Status:** EXECUTADO — 10/12/2026 (Especialista W1-C, Fase 3). Decisão
P-38 aplicada: opção A + testes reescritos com fixtures sintéticas
(opção ii). Nenhum script, teste ou função foi alterado para
escrevê-lo — exceto a implementação registrada no §8/§9 abaixo.
**BLOQUEADO POR DECISÃO: P-38 (DH-§8.3)** — nenhuma das opções abaixo
foi decidida; nada aqui autoriza alterar código.

**Data:** 10/12/2026. **Autor:** Especialista 4 (Etapa 1 da Fase 3).
**Repositório:** `~/workspace/orion`, branch `fase3-etapa1`, HEAD
`4af852c` (+ commit EVO-1 `09b2b02`).

**Fontes:** `docs/DIAGNOSTICO_ATUALIZACAO_ORION.md` §2 (H1) e §8 item 3;
`docs/PLANO_ATUALIZACAO_ORION.md` §6 fases C (C4) e D, §8 DH-§8.3
(DH-D.1); `docs/REVISAO_INTEGRADA_ETAPA3.md` §6.8 decisão 3
(CONTESTADA-parcial), §7 P-38 e P-12, D-24. Inventário verificado por
`grep` neste HEAD (não herdado sem checagem).

**Regra de método deste documento:** o inventário lista *referências a
caminhos* (`history_4y/`, `period="4y"`) no código — nunca o conteúdo
dos arquivos do holdout. Nenhum CSV ou manifesto de
`storage/history_4y/` foi lido para escrevê-lo.

---

## 1. O problema (H1, resumo)

`scripts/primeira_carga_fase3.py:240-244` carrega `period="4y"` e chama
`split_development` direto — sem `open_holdout`, sem aprovação, sem
consumo. Esse é o caminho que gerou as 21.923 linhas do banco. O
"holdout fechado" não se sustenta nesse caminho: a governança de acesso
(`core/governance.py:223`, `open_holdout`) é contornada pelo próprio
pipeline de carga. Agravante (diagnóstico §2 H1, não re-verificado
aqui): o zip `pacote-fase3-luffy.zip` contém 19 entradas
`storage/history_4y/` (7 CSVs + 7 JSONs + resto).

A decisão 3 do Atlas (opção A: cargas passadas como fato histórico +
proibição de repetição) foi julgada **CONTESTADA-parcial** pela revisão
integrada (§6.8): a opção A é sólida para o passado, mas **o destino
dos testes não foi decidido** (delegado à implementação — E12) e **o
script do freeze ficou fora do inventário H1** (E12). A decisão fecha o
passado e deixa o futuro em aberto na metade que o plano exigia
decidir. Este documento prepara exatamente essa metade.

---

## 2. Inventário completo dos leitores de `history_4y/`

Verificado por `grep -rn "history_4y|period=\"4y\"|\"4y\"" scripts/
tests/ strategies/ diagnose_*.py data/ learning/ core/` neste HEAD.
Critério de inclusão: o código **lê séries** de `storage/history_4y/`
(CSV) ou chama `load_history(..., period="4y")` / `split_development`
sobre elas. Leitores de **manifesto apenas** não existem hoje (ver §5).

### 2.1 Leitores reais de séries (8 pontos, 6 arquivos)

| # | Arquivo:linha | O que faz | Papel |
|---|---|---|---|
| 1 | `scripts/primeira_carga_fase3.py:240-244` | `load_history(..., period="4y")` + `split_development` direto, sem `open_holdout` | **O caminho que gerou as 21.923 linhas.** Script one-shot (ONE-SHOT, diagnóstico §4). Nunca deve ser reexecutado; qualquer reexecução seria uma nova carga sem sessão. |
| 2 | `scripts/reevaluate_lab.py:148,154` | `load_history("coinbase"/..., period="4y")` + `split_development` | Reavaliação com a metodologia corrigida (plano §2). Lê o holdout inteiro e divide o desenvolvimento sem sessão. |
| 3 | `scripts/run_exp2.py:271,273` | `load_history("coinbase", "BTC", "1h", period="4y")` + `split_development` | EXP-2 (encerrada). Lê o holdout inteiro para reexecutar o experimento. |
| 4 | `scripts/diagnose_regime.py:68,127` | `load_history(..., period="4y")` + `split_development` (2 chamadas) | Diagnóstico de regime. Script de análise, não de carga. |
| 5 | `scripts/diagnose_macd_1h.py:172-173` | `load_history("coinbase", "BTC", "1h", period="4y")` + `split_development` | Diagnóstico do MACD BTC 1h. Script de análise. |
| 6 | `scripts/collect_history_4y.py:79,93,107,131` | Coleta com `period="4y"` (escreve CSV + manifesto em `storage/history_4y/`) + `split_development` | **Escritor** do holdout, não só leitor. É o único caminho legítimo de *criação* dos arquivos — e também lê/divide sem sessão. |
| 7 | `tests/test_learning_lab.py:596` | `test_regressao_exp1_exp2` — `load_history("coinbase", "BTC", "1h", period="4y")` + `split_development` + `run_experiment` no segmento dev | **Teste de regressão 1 de 2.** Ver §3. |
| 8 | `tests/test_exp2_breakout.py:94` | `TestBreakoutOnRealData.test_v2_buy_subset_of_v1_buy` — `load_history("coinbase", "BTC", "1h", period="4y")` + `split_development` | **Teste de regressão 2 de 2.** Ver §3. |

### 2.2 Falsos positivos — citados pelo grep, NÃO são leitores do holdout

| Arquivo:linha | Por que não conta |
|---|---|
| `tests/test_exp1_methodology.py:274-286` (`TestHistory4YLoader`) | Usa DataFrame sintético (`_ohlc(10)`) em diretório temporário, com `HISTORY_4Y_DIR` mockado por `patch.object`. Testa o *loader*, nunca toca nos arquivos reais. Não precisa de decisão. |
| `tests/test_exp1_collection.py:19-20` | Só importa o módulo `scripts/collect_history_4y.py` por `importlib` para testar `parse`/`trim`. Não executa carga nem leitura. |
| `tests/test_core_holdout_access.py` | Testa o próprio `open_holdout` com DataFrame sintético. É a guarda, não um contorno. |

### 2.3 Infraestrutura — o caminho de carga e o caminho guardado

| Arquivo:linha | Papel |
|---|---|
| `data/history.py:217-222` (`_history_dir`) | `period == "4y"` resolve para `HISTORY_4Y_DIR` (`storage/history_4y/`). **Ponto único de resolução de caminho** — é aqui que um guarda deve viver (ver §4). |
| `data/history.py:271` (`load_history`) | Lê CSV + manifesto. Hoje aceita `period="4y"` de qualquer chamador, sem exigir sessão. |
| `strategies/holdout.py:70` (`split_development`) | Função pública/importável (`strategies/__init__.py:9`). Qualquer módulo pode dividir a série sem passar pela governança. |
| `core/governance.py:223` (`open_holdout`) | **O caminho guardado, já existente e quase sem uso:** valida candidato `estrategia:simbolo:timeframe`, exige aprovação de escopo `abertura_holdout` vinculada à ação exata, verifica os dados antes de consumir, consome a aprovação em transação única (uso único) e emite a sessão com `dev_start_idx`/`dev_end_idx`. Hoje só é chamado em `tests/test_core_holdout_access.py` — nenhum script de produção o chama. |
| `core/governance.py:230` | Docstring que registra o problema: antes de `open_holdout`, "não existia ponto de abertura imposto". |

### 2.4 Contagem de fechamento

- Leitores reais de séries: **6 arquivos, 8 pontos de leitura**
  (§2.1). Destes, **4 são scripts de análise/reavaliação**
  (`reevaluate_lab`, `run_exp2`, `diagnose_regime`,
  `diagnose_macd_1h`), **1 é a carga one-shot** (`primeira_carga_fase3`),
  **1 é o coletor/escritor** (`collect_history_4y`) e **2 são testes de
  regressão** (§3).
- Nenhum leitor de manifesto-apenas existe hoje; o script do freeze
  (§5) seria o primeiro — e ainda não existe.

---

## 3. Os 2 testes de regressão que leem o holdout

### 3.1 `tests/test_learning_lab.py:596` — `test_regressao_exp1_exp2`

- **O que faz:** carrega BTC 1h 4y real, divide o desenvolvimento
  (24 meses, warm-up 250), roda `run_experiment` para 3 combinações
  (`trend_rsi v1.0.0`, `macd v1.0.0`, `trend_rsi_breakout v2.0.0`) e
  confere contagens esperadas de experimentos (família 14/0, 14/1, 1/1
  — valores a confirmar no corpo do teste, linhas 600-630).
- **Valor que guarda:** a reprodutibilidade numérica de EXP-1/EXP-2
  sobre os dados reais — é a única prova viva de que o lab reproduz
  os resultados que geraram o banco.
- **Custo de manter lendo o holdout:** a suíte depende de arquivos
  reais presentes; sem `storage/history_4y/` o teste falha com
  `FileNotFoundError` (é um dos 9 erros medidos no diagnóstico §6:
  571/580 numa cópia sem `storage/`).

### 3.2 `tests/test_exp2_breakout.py:94` — `test_v2_buy_subset_of_v1_buy`

- **O que faz:** carrega BTC 1h 4y real, divide o desenvolvimento,
  calcula sinais V1 e V2 e afirma a propriedade estrutural do filtro
  Donchian: todo BUY do V2 é BUY do V1, V2 tem menos BUYs, SELL
  idêntico.
- **Valor que guarda:** uma propriedade **estrutural** (não numérica)
  sobre dados reais — o filtro só remove sinais, nunca cria.
- **Custo de manter lendo o holdout:** o mesmo do §3.1; e a
  propriedade, por ser estrutural, é em princípio reproduzível em
  dados sintéticos (ver §4.2, opção ii).

---

## 4. Análise das 3 opções para os 2 testes (D-24 / P-38)

Nenhuma opção é recomendada aqui como decisão — a decisão é de
Kaua/Atlas (P-38). A análise abaixo é o insumo técnico para decidir.

### Opção (i) — Manter sob sessão com aprovação

- **Desenho:** os 2 testes passam a rodar dentro de uma sessão
  `open_holdout` — aprovação de escopo `abertura_holdout`, vinculada
  ao candidato (`trend_rsi:BTC:1h` / `macd:BTC:1h` /
  `trend_rsi_breakout:BTC:1h`), criada como fixture do teste e
  consumida na execução. O `load_history(period="4y")` dentro do
  teste só aceita rodar com a sessão ativa (ver §6).
- **Preserva:** o valor integral dos 2 testes, sem reescrita — mesmos
  dados, mesmas asserções, mesma prova de reprodutibilidade.
- **Custos e problemas:**
  - Aprovação é de **uso único**: cada execução da suíte consumiria
    aprovações. A fixture teria de criar a aprovação por execução
    (banco temporário do teste — viável, `make_memory` já existe),
    mas isso transforma um ato de governança (aprovação humana,
    vinculada, registrada na cadeia) num artefato descartável de
    teste. O sentido da aprovação — um humano autorizando *aquela*
    abertura — se esvazia.
  - A suíte continua dependendo dos arquivos reais: sem
    `storage/history_4y/` os testes falham (ou precisam ser pulados
    com `skip` — e um `skip` silencioso esconde a perda da prova).
  - Cada execução lê o holdout de novo: o "fechado" passa a significar
    "lido sob sessão a cada rodada da suíte", o que é formalmente
    correto mas multiplica os toques no holdout.
- **Gate de saída associado (plano §6 fase D):**
  `test_load_4y_sem_sessao_recusado` passa; `grep -rn
  "period=\"4y\"|history_4y" scripts/ tests/ strategies/` lista zero
  ocorrências fora do caminho guardado.

### Opção (ii) — Reescrever com fixtures sintéticas

- **Desenho:** os 2 testes passam a gerar séries sintéticas
  determinísticas (seed fixo) com as propriedades necessárias:
  para `test_regressao_exp1_exp2`, uma série com trades suficientes
  para exercitar o lab; para `test_v2_buy_subset_of_v1_buy`, uma
  série em que o filtro Donchian remove ao menos um BUY sem criar
  nenhum. As asserções passam de **valores** (contagens 14/0 etc.)
  para **propriedades** (o lab roda e grava; V2 ⊆ V1 em BUY).
- **Preserva:** a propriedade estrutural (§3.2) e o exercício do
  caminho lab/seletor. A suíte fica hermética: roda sem nenhum dado
  real, em qualquer máquina.
- **Perde:** a prova de reprodutibilidade numérica de EXP-1/EXP-2
  sobre os dados reais (§3.1). Os números 14/0, 14/1, 1/1 deixam de
  ser verificados por teste — passam a viver só no relatório
  congelado (ver opção iii, que pode ser combinada como registro).
- **Custos:** reescrita dos 2 testes + construção das fixtures
  (esforço médio; o precedente existe:
  `test_exp1_methodology.py:274-286` já testa o loader 4y com
  DataFrame sintético em diretório temporário).
- **Risco:** a fixture sintética pode ser "dócil demais" — passar
  sempre e nunca detectar uma regressão real do lab. Mitigação:
  a fixture deve ser construída para exercer os ramos (warm-up,
  divisão dev/holdout, sinais BUY/SELL/WAIT) e o teste deve afirmar
  as propriedades, não só "não quebrou".

### Opção (iii) — Remover e substituir por hashes + relatório

- **Desenho:** os 2 testes são removidos da suíte. Em seu lugar:
  (a) um relatório congelado (`docs/` ou `evidencias/`) com os
  valores esperados da última execução válida (contagens EXP-1/EXP-2
  e a propriedade V2 ⊆ V1), o log bruto dessa execução e o `sha256`
  dos arquivos `storage/history_4y/` lidos; (b) um teste leve que
  **não lê os dados** e só verifica que os hashes correntes dos
  arquivos conferem com os registrados — se um arquivo mudar, o
  teste falha e a prova é invalidada, sem nunca abrir o conteúdo.
- **Preserva:** a evidência de que os resultados foram reproduzidos
  naqueles arquivos, e a detecção de adulteração dos arquivos.
- **Perde:** a regressão viva — nenhuma mudança futura no lab será
  detectada por esses testes. A reprodutibilidade passa a ser uma
  afirmação histórica, não uma verificação contínua.
- **Custos:** baixo (remoção + relatório + teste de hash).
- **Risco:** o relatório congelado envelhece — se o lab mudar
  legitimamente, os valores congelados ficam obsoletos sem que nada
  avise. Mitigação: o relatório declara a revisão do código a que se
  refere (commit) e a regra de invalidação (qualquer mudança em
  `learning/lab.py`, `strategies/` ou nos dados invalida o relatório
  até nova execução sob sessão).

### Comparação

| Critério | (i) Sessão | (ii) Fixtures | (iii) Hashes + relatório |
|---|---|---|---|
| Prova de reprodutibilidade numérica | Sim, viva | Não | Sim, congelada |
| Propriedade estrutural V2 ⊆ V1 | Sim | Sim | Não (só registrada) |
| Suíte hermética (sem dados reais) | Não | Sim | Sim |
| Toques no holdout por rodada | 2 leituras | 0 | 0 (só hash) |
| Esvazia o sentido da aprovação? | Sim, parcialmente | Não | Não |
| Esforço | Baixo-médio | Médio | Baixo |
| Risco de falsa segurança | Baixo | Médio (fixture dócil) | Alto (relatório envelhece) |

**Combinação possível (a registrar na decisão, não a assumir):**
(ii) + (iii) — reescrever os testes com fixtures sintéticas para a
regressão viva **e** congelar o relatório com hashes da última
execução real. É a única combinação que mantém regressão viva sem
tocar no holdout e sem perder a prova histórica. A decisão P-38 pode
escolher a combinação, não só uma opção pura.

---

## 5. O caso do script do freeze (P-12)

**Fato verificado neste HEAD: não existe nenhum script de freeze no
repositório.** Busca por `*freeze*` em `scripts/` e por `FREEZE` em
`scripts/`/`data/`/`strategies/`/`core/` retorna zero arquivos — só
`docs/FASE4_ARQUITETURA_TECNICA.md` menciona o freeze (§4.2.1.2,
§10.1, Anexo D). O "script do freeze" é, portanto, um leitor **a ser
criado** pela Fase A, não um leitor existente a inventariar — e é
exatamente por isso que ele ficou fora do inventário H1 original
(E12, revisão §6.8 decisão 3).

**O que o script fará (FASE4 §4.2.1.2, §10.1):** gerar
`docs/FREEZE_FORWARD_v1.json` a partir dos manifestos JSON de
`storage/history_4y/` — campo `period_end` por série — nunca digitado
à mão. Os 7 instantes já estão publicados na tabela da §4.2.1.2
(BTC 1h 2026-12-06T20:00:00Z; BTC 1d e ETH 1d 2026-12-05T00:00:00Z;
PETR4 e VALE3 2026-12-04T03:00:00Z; HGLG11 e MXRF11
2026-12-04T13:00:00Z). O script deve **conferir** esses valores
contra os manifestos, não descobri-los.

**O problema de governança (P-12):** o desenho DH-A.2 do plano (§8)
exige o `period_end` **dos manifestos de `storage/history_4y/`** —
ou seja, a própria Fase A cria um caminho novo de leitura do holdout
ao mesmo tempo em que a Fase D fecha os caminhos antigos. Sem decisão,
a Fase A nasceria violando a regra que a Fase D impõe.

**Duas formas de enquadrar o script (a decidir em P-12):**

- **(a) Sessão com aprovação:** o script do freeze roda sob
  `open_holdout` como qualquer abertura — aprovação vinculada,
  consumo único, registro na cadeia. Coerente com a regra geral,
  mas desproporcional: o script lê só metadados (7 JSONs de
  manifesto), nunca séries; consumir uma aprovação de abertura de
  holdout para ler metadados confunde "abrir o holdout" (avaliar
  estratégias nele) com "ler o carimbo de fim dos arquivos".
- **(b) Leitura só de manifestos, sem séries:** o script usa um
  leitor restrito (`load_manifest_4y`, a criar) que só abre os
  arquivos `*.json` de `storage/history_4y/<fonte>/`, extrai
  `period_end` (+ `symbol`, `timeframe`, `rows`,
  `collected_at`) e **recusa-se a abrir qualquer CSV** — por
  construção (o leitor não recebe caminho de CSV; um teste de
  regressão afirma que o script nunca chama `load_history` nem
  abre `*.csv` sob `history_4y/`). O script falha fechado se
  qualquer `period_end` divergir da tabela publicada na FASE4
  §4.2.1.2. Nenhuma aprovação é consumida, porque nenhuma série é
  avaliada — mas o toque fica registrado: o script grava no
  próprio `FREEZE_FORWARD_v1.json` o `sha256` de cada manifesto
  lido, a data/hora e o operador.
- **O que P-12 precisa decidir:** (a) ou (b) — e, se (b), registrar
  explicitamente que "leitura de manifesto ≠ abertura do holdout",
  com a fronteira testada (o teste de regressão acima). Se (a),
  registrar qual aprovação/candidato cobre o freeze e quem a emite.

**Nota de método:** os valores `period_end` acima foram citados da
tabela publicada em `docs/FASE4_ARQUITETURA_TECNICA.md` §4.2.1.2 —
**não** lidos dos manifestos de `storage/history_4y/` (proibido nesta
tarefa). A conferência script × manifesto é trabalho da
implementação, após P-12.

---

## 6. Desenho do caminho guardado (para aplicar após P-38)

Nada abaixo foi implementado. É o desenho a executar quando DH-§8.3
for decidida.

1. **Ponto de estrangulamento único — `data/history.py`:**
   `load_history(..., period="4y")` passa a exigir uma sessão válida
   (`HoldoutSession`, emitida por `open_holdout`) ou levanta
   `ValueError`. O `period="2y"` não muda. Um novo
   `load_manifest_4y(...)` (só JSON, sem CSV) é o único leitor de
   metadados — usado pelo script do freeze conforme P-12.
2. **Sessão carrega a divisão:** `open_holdout` já calcula
   `dev_start_idx`/`dev_end_idx` — os scripts passam a receber o
   segmento da sessão, em vez de chamar `split_development` direto
   sobre o DataFrame inteiro. `strategies/holdout.py` continua
   público para testes e para o próprio `open_holdout`, mas os
   scripts de produção deixam de importá-lo.
3. **Ordem de migração (após P-38):** (1) guarda em `load_history`
   + teste `test_load_4y_sem_sessao_recusado`; (2) migrar os 4
   scripts de análise/reavaliação (§2.1, itens 2–5) para o caminho
   guardado — ou marcá-los como arquivados, conforme a opção
   escolhida para o passado; (3) aplicar a opção decidida aos 2
   testes (§4); (4) `primeira_carga_fase3.py` vai para
   `scripts/arquivo/` com guarda de reexecução (ONE-SHOT) e
   `collect_history_4y.py` passa a exigir sessão para a divisão —
   a coleta em si (escrita) é ato separado da avaliação.
4. **Gate de saída (plano §6 fase D):** `test_load_4y_sem_sessao_recusado`
   passa; `grep -rn "period=\"4y\"|history_4y" scripts/ tests/
   strategies/` lista zero ocorrências fora do caminho guardado;
   suíte completa passa; `verify_integrity()` = `ok`.
5. **Reversão:** o revert de H1 reabre o caminho de carga — por isso
   só é feito junto com um registro append-only declarando a
   reabertura temporária e o motivo; nunca silenciosamente
   (plano §6 fase D, rollback).

---

## 7. O que falta decidir (P-38 + P-12)

| Decisão | Decisor | Pergunta exata |
|---|---|---|
| P-38 (DH-§8.3) | Kauã/Atlas | Cargas passadas: **opção A** (fato consumado + proibição de repetição) ou **opção B** (`open_holdout` exigido em todo script que leia 4 anos, sem validação retroativa)? |
| P-38 / D-24 (DH-§8.3) | Kauã/Atlas | Destino dos 2 testes de regressão (§3): **(i)** sessão com aprovação, **(ii)** fixtures sintéticas, **(iii)** remoção + hashes/relatório — ou combinação (ii)+(iii)? |
| P-12 (E12) | Kauã/Atlas | O script do freeze (§5, ainda inexistente) entra no inventário H1 como **(a)** sessão com aprovação ou **(b)** leitura só de manifestos, sem séries? |

Sem essas três respostas, nenhum arquivo listado no §2 pode ser
alterado — e este documento é o máximo que a Etapa 1 pode entregar
sobre H1.

---

## 8. Execução de P-38 (10/12/2026, Especialista W1-C)

**Decisão aplicada:** P-38 opção **A** + testes opção **(ii)**
(fixtures sintéticas), conforme `docs/DECISOES_FASE3_EXECUCAO.md`
(decisão da Debi sob a autorização geral do Kauã de 10/12/2026,
19:09 — NÃO é aprovação do Atlas).

**O que foi feito:**

1. **Registro append-only da exceção** (ver §9).
2. **Caminho guardado:** `data/history.py:load_history(period="4y")`
   exige `HoldoutSession` de `open_holdout` (ou levanta
   `ValueError` antes de tocar nos arquivos); a sessão é validada
   por `core.governance.session_covers` (só vale para a série do
   candidato declarado). `strategies/holdout.py:dev_segment_from_session`
   devolve o desenvolvimento a partir dos índices da sessão — o
   chamador não divide a série por conta própria. Exceção
   documentada: diretório mockado (testes do loader, dados
   sintéticos em /tmp) não é o holdout e não exige sessão
   (`tests/test_exp1_methodology.py:TestHistory4YLoader`, §2.2).
3. **Testes reescritos (opção ii):**
   `tests/test_learning_lab.py::test_regressao_exp1_exp2` e
   `tests/test_exp2_breakout.py::test_v2_buy_subset_of_v1_buy` usam
   a fixture sintética determinística
   `tests/fixture_sintetica.py` (BTC 1h, seed 7) e preservam os
   caminhos de código (divisão, aquecimento, lab, sinais). Novos
   testes da guarda: `tests/test_h1_guard.py`
   (inclui `test_load_4y_sem_sessao_recusado`, gate da fase D).
4. **Valores reais congelados abaixo (opção iii, como registro):**
   não são mais verificados por teste vivo.

### 8.1 Valores reais da regressão EXP-1/EXP-2 (congelados)

Última execução válida sobre os dados reais (BTC 1h, segmento de
desenvolvimento de 24 meses, warm-up 250). Fontes:
`storage/reports/reevaluation_lab_4y_2026-12-06.json` (BTC 1h) e
`storage/reports/exp2_2026-12-06.json` (BTC 1h) — valores citados
no teste antes da reescrita.

| Estratégia | n_trades | total_return | family_m | r1_seed_offset | wf_windows |
|---|---|---|---|---|---|
| trend_rsi v1.0.0 | 379 | -0.5364370248059922 | 14 | 0 | 6 |
| macd v1.0.0 | 72 | 0.4827148154098846 | 14 | 1 | 6 |
| trend_rsi_breakout v2.0.0 | 224 | -0.443137359167767 | 1 | 1 | 6 |

Propriedade estrutural (BTC 1h, desenvolvimento): todo BUY do V2 é
BUY do v1; V2 tem menos BUYs; SELL idêntico.

**Hash de referência (sha256 do JSON canônico dos valores acima,
chaves ordenadas):**
`1475f4a016cb32928e492ee31c27ce99261e3921c723c86a493fe36d6a4077e5`

### 8.2 Leituras restantes de `history_4y`/`period="4y"` (grep pós-execução)

A guarda em `load_history` neutraliza os chamadores antigos: sem
sessão, eles levantam `ValueError` (falha fechada) em vez de ler o
holdout. Restam ocorrências literais fora do caminho guardado nos
scripts de análise/reavaliação e no coletor/carga one-shot — eles
NÃO foram migrados nem arquivados nesta tarefa (fora do escopo de
arquivos do Especialista W1-C); a migração/arquivamento deles é
trabalho pendente do coordenador. Verificação por
`grep -rn 'history_4y\|period="4y"' scripts/ tests/ strategies/`
na entrega do W1-C.

> **Adendo Wave 2a, 10/12/2026 (I-68):** o texto acima descreve o
> estado na entrega do W1-C e NÃO foi reescrito. O trabalho pendente
> que ele descrevia foi executado na Wave 2a: `run_exp2.py` e
> `reevaluate_lab.py` foram migrados para o caminho guardado
> (`HoldoutSession` validada, `scripts/sessao_holdout.py`) com
> correção do F-R1-1/F-R1-2; `collect_history_4y.py`,
> `diagnose_regime.py`, `diagnose_macd_1h.py` e
> `primeira_carga_fase3.py` foram arquivados em `scripts/arquivo/`
> (ver `scripts/arquivo/README.md`). O grep por chamadas
> não-guardadas zera (teste `tests/test_wave2a_h1_r1.py`). Lacuna
> residual: `open_holdout` exige o DataFrame para mintar a sessão,
> mas carregar o DataFrame exige sessão — os scripts migrados ficam
> guardados-fechados (recusam rodar sem sessão) até que Kauã/Atlas
> autorizem uma cerimônia de abertura.

## 9. Registro da exceção (P-38, opção A)

- **LearningRecord:** `ae6ec2a0-9163-4ea0-912d-6472fc0a56ee`
- **Título:** "H1 — Exceção das cargas passadas (P-38, opção A)"
- **Confiança:** alta. **Evidências:**
  `docs/FASE3_ETAPA1_H1_ANALISE.md`,
  `docs/DECISOES_FASE3_EXECUCAO.md (P-38)`,
  `docs/PLANO_ATUALIZACAO_ORION.md §6 fase D (H1)`.
- **Estado do banco no registro:** 17 tabelas, 21.942 linhas totais,
  21.938 linhas append-only (15 tabelas). Após o registro: learnings
  42 → 43 (21.943 totais / 21.939 append-only).
- **Efeito colateral registrado:** ao abrir o banco com o código
  vigente, a DDL do livro-razão (U17, W1-B1) criou a tabela vazia
  `family_ledger` (0 linhas) — 18 tabelas a partir deste registro.
  Nenhuma outra linha foi alterada; `verify_integrity()` = `ok`
  (verificado numa cópia, `persist=False`).
- **Reversão:** só com novo registro append-only declarando a
  reabertura temporária e o motivo; nunca silenciosamente (§6.5).
