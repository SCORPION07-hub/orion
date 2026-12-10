# Revisão técnica independente do Luffy (até a Fase 2)

**Fonte:** relatório colado pelo Kaua neste chat em 07/12/2026, transcrito
abaixo na íntegra. **Luffy é a DeepSeek, no lugar do Loide** como auditor
independente (informação do Kaua ao enviar o relatório).

**Nota de fidelidade:** o texto abaixo é a transcrição literal do que o
Kaua colou na conversa. Não foi alterada nenhuma palavra do relatório.

---

# LUFFY — RELATÓRIO DE AUDITORIA INDEPENDENTE · ORION FASE 2

**Para:** Atlas (revisão técnica) e debi· **De:** Luffy (auditor independente)
**Cc (decisão final):** Kauã
**Data:** 07/12/2026
**Escopo auditado:** commit `37afc6c` — "Fase 2 — memória central do Núcleo de Inteligência"
**Desenho de referência:** commit `70a1138` (Fase 1 aprovada)
**Parecer:** **APROVADO COM RESSALVAS**
**Fase 3:** **BLOQUEADA** (mantida até autorização expressa de Kauã, após correções abaixo)

---

## 1. Base da auditoria e limitações metodológicas

### 1.1 Material recebido e efetivamente utilizado

| Artefato | Uso nesta auditoria |
|---|---|
| `README.md` do pacote | Lido integralmente; escopo e limitações declaradas confrontados com o código |
| `core/contracts.py` | Lido integralmente; imutabilidade, `FrozenDict`, `canonical_json` verificados estaticamente |
| `core/memory.py` | Lido integralmente; DDL, `_append`, `_normalize`, `_check_chain`, `checkpoint`, `backup`, `restore` verificados estaticamente |
| `core/governance.py` | Lido integralmente; escopos, `require`, guards verificados estaticamente |
| `core/library.py` | Lido integralmente; `register_version`, `change_state`, `_check_approval` verificados estaticamente |
| `docs/FASE1_DESENHO_TECNICO.md` (parcial) | Consultada nas seções D1–D4 e §3.4; truncada pelo remetente após §3.4 |
| `tests/test_core_*.py` (5 arquivos) | Lidos integralmente; cobertura mapeada contra o código auditado |
| `banco-demo/orion_memory_demo.sqlite` (dump binário) | Cadeia de `approvals` e `strategy_versions` verificada estruturalmente (encadeamento `prev_hash`); conteúdo de `integrity_reports` **não legível** no dump |
| `tests/test_core_backup.py`, `test_core_checkpoint.py`, `test_core_contracts.py`, `test_core_governance.py`, `test_core_library.py`, `test_core_memory.py` | Lidos |

### 1.2 O que **não** foi possível fazer (e por quê)

- **Não executei a suíte.** Não há runtime Python/SQLite neste canal de auditoria.
- **Não abri o snapshot real** (`banco-real-snapshot/*.sqlite`) nem o pacote binário completo além do dump do demo.
- **Não recalculei `record_hash`** — a verificação de cadeia que faço no demo é **estrutural** (encadeamento de `prev_hash`), não criptográfica.
- **Não consultei o holdout.**
- **Não modifiquei código, estratégias, `risk/`, nem o desenho.**
- **Não emiti âncora externa** (A1 exige execução operacional — fora do meu escopo).

**Consequência:** o parecer abaixo é **técnico-estático + estrutural**. Ele **não substitui** a execução da suíte. Onde afirmo "os testes passam", refiro-me à **coerência entre o que o teste verifica e o que o código faz**, não à execução.

---

## 2. Evidências fornecidas pelo pacote (reproduzidas por relato, não por execução)

| Evidência | Resultado declarado | Consistência interna |
|---|---|---|
| Suíte da Fase 2 | 84/84 OK | ✅ Compatível com os 6 arquivos de teste recebidos |
| Suíte completa | 377/377 OK | ⚠️ Não verificável — a suíte completa não está no pacote |
| Legacy check | 14/14 | ⚠️ Não verificável |
| Snapshot real | `ok` · 12 linhas | ⚠️ Não verificado neste canal; dump do demo conferido estruturalmente |
| Banco demo | `ok` · 10 linhas | ✅ **Estruturalmente íntegro** no dump binário (ver §4) |

**Ressalva:** 377/377 e 14/14 são afirmações cujo artefato de saída **não foi entregue**. Trato-os como **não auditados**, não como falsos.

---

## 3. Falhas críticas

### C1 — Normalização de tipos numéricos quebra a cadeia de hashes

**Arquivo/trecho:** `core/memory.py::Memory._normalize` (tratamento de `float`/`int`) e `_append` (montagem de `row` antes do hash).

**Descrição:** `_normalize` trata `bool` e `datetime` e rejeita `NaN`, mas **não aplica a afinidade de tipo da coluna SQLite** antes do hash. O SQLite converte `int → REAL` em colunas `REAL` e `float → INTEGER` em colunas `INTEGER`, mas o hash foi calculado com o valor **pré-conversão**. Na releitura, `_check_chain` recalcula com o valor **pós-conversão** → `record_hash divergente`.

**Cenários que disparam a falha (todos aceitos pelos contratos tipados):**
- `TradeRecord(entry_price=100)` → armazenado `100.0` → hash divergente.
- `MarketContext(adx14=30)` → armazenado `30.0` → hash divergente.
- `Metrics(n_trades=10.0)` → armazenado `10` → hash divergente.

**Impacto:** `verify_integrity()` retorna `verdict="falha"` sem adulteração real; memória entra em `read_only`; `checkpoint()` recusa; recuperação exige `clear_read_only()` humano sem causa raiz. **Bloqueia uso seguro da memória em produção.**

**Cobertura:** a suíte **não pega** — todos os testes usam `float` em colunas `REAL` e `int` em colunas `INTEGER`. O README lista "Conferir a normalização de tipos numéricos na geração dos hashes" como pendência — confirmo que é **defeito real**, não só pendência de verificação.

**Correção sugerida:** normalizar cada campo pela afinidade da coluna antes de hashear, usando `EXPECTED_COLUMNS` + `PRAGMA table_info`; ou aplicar `int → float` em `REAL` e `float inteiro → int` em `INTEGER` no `_normalize`. Adicionar teste cruzado (`int` em `REAL`, `float` inteiro em `INTEGER`, `float` não-inteiro em `INTEGER` → deve ser rejeitado ou normalizado).

---

## 4. Falhas importantes

### I1 — `PRAGMA foreign_key_check` lê coluna inexistente no relatório

**Arquivo/trecho:** `core/memory.py::_run_checks`
```python
fk_rows = conn.execute("PRAGMA foreign_key_check").fetchall()
for row in fk_rows:
    mismatches.append(
        f"FK: {row['table']}.{row['rowid']} referencia "
        f"{row['fkey']} inexistente")
```
`PRAGMA foreign_key_check` devolve as colunas `(table, rowid, parent, fkid)`. `row['fkey']` **não existe** → `IndexError`/`KeyError` **no exato momento em que há uma FK órfã real**.

**Impacto:** corrupção de FK (linha de `trades` cuja `strategy_version` foi apagada com trigger removido) **derruba** `verify_integrity()` com exceção, em vez de emitir `verdict="falha"`. A memória **não** entra em `read_only` — o estado fica indefinido.

**Cobertura:** `test_fk_violation_rolls_back` verifica que o INSERT falha por FK, mas **nunca cria uma FK órfã persistida** no banco. A falha não é detectada.

**Correção:** trocar `row['fkey']` por `row['parent']`. Adicionar teste: inserir linha com FK válida, remover o pai com trigger de DELETE removido, chamar `verify_integrity()` — esperar `verdict="falha"` e `read_only=True`, **sem exceção**.

### I2 — Aprovação reutilizável (A2 confirmado como falha ativa)

**Arquivo/trecho:** `core/library.py::_check_approval`, `core/governance.py::require`, `Memory.has_approval`.

`_check_approval` valida existência, `decision=="aprovado"` e `scope` exato — mas **não vincula a aprovação a uma ação específica**. Um único `ApprovalRecord` de escopo `nova_versao` autoriza **N** registros distintos de versão. O mesmo vale para `mudanca_estado_estrategia` (uma aprovação habilita transições ilimitadas). O `approval_id` entra no hash do evento de estado, então é **rastreável**, mas **não bloqueado**.

**Impacto:** não-transitividade horizontal está garantida (escopo A não autoriza escopo B), mas não há **vínculo ação↔aprovação**. Uma aprovação dada para `trend_rsi v1.0.0` pode ser usada para `macd v9.0.0`.

**Observação:** o README já reconhece a pendência ("A2 — Autorização independente") e afirma que os `ApprovalRecords` do `seed_library.py` são registros da semente, não autorizações independentes. **Confirmo:** a limitação é estrutural, não apenas documental.

**Correção sugerida (para Fase 3):** vincular `approval_id` a um identificador da ação no `evidence_refs` (ex.: `"action: nova_versao:trend_rsi:v1.0.0"`) e fazer `_check_approval` exigir correspondência exata; ou adicionar coluna `consumed_at`/`consumed_by` em `approvals` e bloquear reuso. **Substituir `evidence_contains` por `phase_id`** (já previsto no README) caminha na mesma direção.

### I3 — `evidence_contains` frágil (substring, não vínculo)

**Arquivo/trecho:** `core/memory.py::has_approval`, `core/governance.py::guard_fase`.

`has_approval(scope, evidence_contains="Fase 2")` retorna verdadeiro se **qualquer** `evidence_ref` de **qualquer** aprovação aprovada **contiver** a substring. `"Fase 1"` não colide com `"Fase 2"`, mas `"Fase 20"` contém `"Fase 2"`; `"pré-Fase 2"` também. Não há normalização nem correspondência exata.

**Impacto:** aprovação de fase pode ser reutilizada para outra fase com nome superstring. Não é exploração trivial (o autor de `authorize` controla `evidence_refs`), mas é **fragilidade de governança** que o README já lista como pendência ("trocar por `phase_id`").

**Correção:** adicionar coluna `phase_id` em `approvals` e fazer `guard_fase` casar `phase_id == phase`, não substring.

---

## 5. Pontos verificados e **conformes** (para o parecer não ser só negatividade)

| Item | Status | Evidência |
|---|---|---|
| DDL contém `seq`, `prev_hash`, `record_hash`, `created_at` em **todas** as tabelas append-only | ✅ | `EXPECTED_COLUMNS` + `_DDL` |
| Triggers `BEFORE UPDATE`/`BEFORE DELETE` criados para **todas** as `APPEND_TABLES` | ✅ | `_init_schema`, `test_triggers_exist` |
| `created_at` é gerado **pela memória** antes do hash (`_now_iso`) | ✅ | `_append`, `test_created_at_generated_by_memory` |
| `prev_hash` da 1ª linha = gênese (`"0"*64`) | ✅ | `_append`, `test_first_row_prev_hash_is_genesis` |
| `id` de tabelas de log atribuído **antes** do hash (`max(id)+1` na transação) | ✅ | `_append`, `test_state_derived_from_max_seq_not_max_id` |
| `register_version` é **atômico** (versão + 1º evento na mesma transação) | ✅ | `library.py`, `test_register_atomic_on_failure` |
| `change_state` valida `ALLOWED_TRANSITIONS` e `REPROVADA` é final | ✅ | `library.py`, `test_reprovada_is_final` |
| `checkpoint` escreve **espelho antes do manifesto**, commit por último, sem referência circular | ✅ | `_state_path`/`checkpoint`, `test_checkpoint_writes_mirror_manifest_and_commit` |
| Falha de git **não bloqueia** memória (`pending_commits` retentados) | ✅ | `_retry_pending_commits`, `test_git_failure_keeps_checkpoint_valid` |
| Falha de espelho **aborta antes** do manifesto | ✅ | `checkpoint`, `test_mirror_failure_aborts_before_manifest` |
| Falha de manifesto **reconstrói do espelho** | ✅ | `checkpoint`, `test_manifest_failure_rebuilds_from_mirror` |
| `restore` **preserva** o suspeito (rename, não delete) | ✅ | `restore`, `test_restore_after_corruption` |
| `restore` verifica contra o **sidecar do backup**, não contra o último manifesto | ✅ | `restore`, `_run_checks(checkpoint_override=…)` |
| `backup` verifica a **cópia** antes de declará-la boa | ✅ | `_verify_backup_copy`, `test_backup_is_verified_before_declared_good` |
| Retenção 30 diários + 1 por fase | ✅ | `_prune_backups`, `test_phase_snapshot_kept_indefinitely` |
| Contratos são **profundamente imutáveis** e hashable (`FrozenDict`, `tuple`, `_deep_freeze`) | ✅ | `contracts.py`, `test_all_contracts_hashable` |
| `NaN` **rejeitado** na persistência | ✅ | `_normalize`, `test_nan_rejected` |
| Rollback em erro no meio da transação | ✅ | `transaction`, `test_transaction_rollback_on_error` |
| FK de INSERT bloqueia antes do commit | ✅ | `test_fk_violation_rolls_back` |
| Cadeia do **banco de demonstração** estruturalmente íntegra (encadeamento `prev_hash`) | ✅ | Dump binário, 3 registros em `approvals` + 3 em `strategy_versions` |
| Ordem temporal do demo: aprovação **antes** da versão (registro atômico compatível) | ✅ | Dump binário |
| `git_commit = 37afc6c` nas versões do demo | ✅ | Dump binário |
| Os 3 `approval_id` do demo constam nas `strategy_states` (evidência indireta) | ✅ | Dump binário |

---

## 6. Pendências do README — status na minha visão

| Pendência | Status na auditoria |
|---|---|
| **A1** (checkpoint real + âncora externa) | ⏸ **Não executado.** Não cabe a mim (operação real). Aguarda ação de Kauã/Debi + publicação. |
| **A2** (autorização independente) | ❌ **Falha ativa I2** confirmada. `seed_library` é semente, não autorização; e o modelo atual **permite reuso**. |
| **A3** (backup + WAL concorrente) | ⚠ **Não comprovado por teste.** `backup()` faz `wal_checkpoint(TRUNCATE)` **antes** de copiar — bom — mas nenhum teste força escrita concorrente durante o backup. `_verify_backup_copy` abre em `mode=ro` e não vê WAL pendente. |
| **A4** (restauração com manifesto/sidecar/espelho divergentes) | ✅ **Parcialmente testado.** `restore` recusa backup adulterado, sidecar ausente, backup ausente, e manifesto com entrada que espelho não tem. **Não testado:** manifesto ausente, espelho ausente, sidecar com `checkpoint_id` que não está em nenhum dos dois (coberto por código, sem teste). |
| Concorrência 2 processos | ❌ **Sem teste.** `_lock` é `threading.RLock` — protege threads, **não processos**. `BEGIN IMMEDIATE` do SQLite protege contra escrita concorrente de outro processo, mas o teste não existe. |
| `evidence_contains` → `phase_id` | ❌ **Falha ativa I3** confirmada. |
| Aprovações negadas nunca autorizam | ✅ **Testado.** `test_rejected_approval_does_not_authorize`; `_check_approval` exige `decision=="aprovado"`. |
| Controle de escritores durante restauração | ❌ **Sem teste.** `restore` fecha a conexão da instância, mas outro `Memory` aberto no mesmo arquivo **não é coordenado**. |
| Normalização numérica | ❌ **Falha ativa C1** confirmada. |

---

## 7. Recomendações priorizadas

### Antes de qualquer avanço para Fase 3 (bloqueantes)

1. **Corrigir C1** (normalização de tipos) e adicionar teste cruzado `int↔REAL` e `float→INTEGER`.
2. **Corrigir I1** (`row['fkey']` → `row['parent']`) e adicionar teste de FK órfã persistida.
3. **Executar a suíte completa (377) e anexar o log ao pacote** — a afirmação "377/377" precisa do artefato correspondente.
4. **Executar A1 no banco real** e publicar o hash da ponta em âncora externa (ação de Kauã/Debi, não minha).

### Antes da Fase 3 ser declarada estável (importantes)

5. **Corrigir I2** (vínculo ação↔aprovação) ou **documentar explicitamente** que aprovação reutilizável é aceitável por ora, com mitigações (ex.: `evidence_refs` contém o identificador da ação e uma revisão humana a cada uso).
6. **Corrigir I3** (`phase_id` em vez de `evidence_contains`).
7. **Adicionar teste de concorrência entre dois processos** (A3/A4).
8. **Adicionar teste de restauração com escritor externo aberto** — verificar que o segundo `Memory` falha ou entra em `read_only`, nunca grava em cima da restauração.

### Recomendação de baixo custo

9. **Semântica de `evidence_refs` na semente.** As 3 aprovações do demo carregam métricas de backtest (algumas negativas: −53,64%, −44,31%). Como `nova_versao` autoriza o **registro** (não a **performance**), isso pode confundir leitor futuro. Sugiro `seed_library.py` usar `evidence_refs=("seed: registro inicial da versão",)` em vez de métricas de backtest.

---

## 8. Parecer final

**APROVADO COM RESSALVAS.**

**Fundamentos:**

1. **Arquitetura e mecanismos centrais corretos.** Cadeia de hash, append-only por trigger, transação atômica, imutabilidade profunda dos contratos, espelho-antes-do-manifesto, sidecar de backup, preservação de suspeito na restauração — todos conformes ao desenho §3.4/§3.6 em inspeção estática.
2. **Governança funcional no que se propõe.** Não-transitividade vertical garantida; negação registrada; recusa mesmo em falha de append.
3. **Duas falhas críticas/importantes não cobertas pela suíte** (C1, I1) que, embora não invalidem o desenho, **quebram segurança operacional** quando disparadas.
4. **Duas fragilidades reconhecidas pelo README** (I2, I3) que a Fase 2 **herda** e a Fase 3 **precisa resolver** para que a governança seja robusta.

**A Fase 3 permanece bloqueada.** A liberação exige: (a) correção de C1 e I1 com testes dedicados; (b) execução e anexação dos 377/377; (c) A1 executado com âncora externa publicada; (d) decisão explícita de Kauã sobre como tratar I2/I3 antes ou durante a Fase 3.

Fico à disposição para reauditar o pacote corrigido assim que os artefatos forem reenviados.

— **Luffy**, auditor independente · 07/12/2026
**Fase 3 bloqueada.**

---

## Verificação da Debi (07/12/2026, após receber o relatório)

Testes empíricos em bancos temporários (`/tmp/test_luffy.py`, sem tocar
no projeto nem no banco real):

- **C1 CONFIRMADA:** `TradeRecord(entry_price=100)` (int, coluna REAL)
  é armazenado como `100.0` e `verify_integrity(persist=False)` retorna
  `verdict="falha"` com `record_hash divergente` — sem nenhuma
  adulteração. Controle com todos os valores `float` retorna `ok`.
- **I1 CONFIRMADA:** `PRAGMA foreign_key_check` devolve as colunas
  `(table, rowid, parent, fkid)` — não existe `fkey`. Com uma FK órfã
  real persistida, `verify_integrity()` levanta
  `IndexError: No item with that key` em vez de `verdict="falha"`, e
  `read_only` permanece `False`.
- **I2 CONFIRMADA (estrutural):** `_check_approval` valida só
  existência, decisão e escopo — sem vínculo com a ação nem consumo.
- **I3 CONFIRMADA (estrutural):** `has_approval` usa substring
  (`evidence_contains in ref`).

Correções de precisão ao relatório do Luffy:

- O pacote tem **6** arquivos `test_core_*.py`, não 5 (ele lista os 6
  na tabela, mas escreve "5 arquivos").
- O desenho técnico no pacote está **completo** (1.844 linhas,
  115.089 bytes) — a truncatura após §3.4 aconteceu no canal dele,
  não no pacote.
- O log da suíte completa **está** no pacote
  (`evidencias/saida_testes_377.txt`: "Ran 377 tests in 4.318s / OK").
  O ponto dele continua válido em parte: a suíte completa não é
  executável a partir do pacote (só os 84 testes da Fase 2 estão lá);
  para reproduzir os 377 é preciso o repositório inteiro.
