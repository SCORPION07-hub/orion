# Relatório de execução — Correções I2/I3 (Atlas, 07/12/2026)

**Autorização:** Atlas, conforme decisão do Kauã (07/12/2026) —
"ORION — AUTORIZAÇÃO E DIRETRIZES PARA CORREÇÕES I2/I3".
**Escopo autorizado:** somente I2 e I3. Nada de Fase 3, A3, A4,
estratégias, indicadores, experimentos, holdout, risco ou operações
reais. **Status:** executado, aguardando revisão do Atlas.

## 1. O que foi corrigido

### I2 — Aprovação vinculada à ação + uso único

- `ApprovalRecord` (C7) ganhou `action_id` e `phase_id`
  (`core/contracts.py`).
- Formato determinístico do vínculo (documentado em
  `core/library.py::_check_approval`):
  - registro: `nova_versao:<nome>:<versao>`
  - transição: `mudanca_estado_estrategia:<nome>:<versao>:<novo_estado>`
- `_check_approval` exige: aprovação existente, aprovada, com o
  escopo exato, com `action_id` EXATAMENTE igual ao da ação, e
  ainda não consumida. Em caso positivo, CONSOME a aprovação.
- Consumo: nova tabela append-only `approval_consumptions`
  (`seq`, `approval_id`, `consumed_by`, `consumed_at`,
  `record_hash`, `prev_hash`, `created_at`), encadeada por hash,
  com triggers anti-UPDATE/DELETE e cobertura em verificação e
  checkpoint (entra em `APPEND_TABLES`). Segunda tentativa com o
  mesmo `approval_id` é recusada com `ValueError`.
- Atomicidade: o consumo acontece DENTRO da transação da ação
  autorizada. Em `register_version`, a checagem de duplicata passou
  a ocorrer ANTES do consumo (uma duplicata não gasta a aprovação).
  Em `change_state`, todas as validações que podem falhar
  (versão, estado atual, transição permitida) acontecem ANTES do
  consumo; a transição inválida não gasta a aprovação.
- `scripts/seed_library.py`: as aprovações da semente passam a
  nascer com `action_id` da versão e `phase_id="Fase 2"`.

### I3 — `phase_id` explícito, igualdade exata

- `governance.authorize(..., action_id=..., phase_id=...)`.
- `guard_fase` casa `phase_id == phase` por igualdade exata:
  "Fase 2" não autoriza "Fase 20" nem "pré-Fase 2".
- O parâmetro `evidence_contains` (substring) foi REMOVIDO de
  `has_approval` e de `require`: a validação de fase nunca mais
  usa substring. É uma quebra de API interna — não há chamadores
  externos; os únicos chamadores eram os guards e os testes,
  todos atualizados.

## 2. Decisão de desenho — por que não há coluna nova em `approvals`

A proposta original (§6.2 do plano) sugeria uma coluna `phase_id`
em `approvals`. **Verificado empiricamente que isso quebraria a
cadeia do banco real:** `ALTER TABLE approvals ADD COLUMN
phase_id TEXT` faz `_check_chain` recalcular o hash incluindo
`"phase_id": null` nas linhas antigas, e o hash armazenado (sem a
chave) diverge — `verdict="falha"` (prova em `/tmp/test_alter2.py`:
antes `ok`, depois `falha`, "record_hash divergente em seq=1").
Reescrever as linhas antigas violaria o append-only.

Solução adotada: `action_id`/`phase_id` são serializados como
marcadores reservados em `evidence_refs_json` (`"action:<id>"` /
`"phase:<id>"`) — cobertos pelo `record_hash` da própria aprovação
(à prova de adulteração), sem migração e sem tocar na história.
`get_approval` reconstrói os campos a partir dos marcadores e os
exclui de `evidence_refs` (round-trip limpo, testado).

Consequência: as 3 aprovações da semente no banco real não têm
vínculo — e, por desenho, NÃO autorizam operações novas. Nenhum
registro de consumo retroativo foi escrito no banco real (não era
necessário: sem vínculo, elas já são inertes para operações novas).

## 3. Decisão de escopo — consumo só no caminho por `approval_id`

O consumo único aplica-se às autorizações de ação específica via
`library._check_approval` (registro e transição de versão). Os
guards por escopo (`require`/`guard_fase`/`guard_abertura_holdout`
etc.) NÃO consomem: eles verificam a existência de uma aprovação
de escopo, sem identificar qual aprovação — e o trabalho de uma
fase abrange muitas chamadas, não um ato único. A exigência de
`phase_id` exato já fecha o buraco do I3 nesses guards. Esta
fronteira está documentada aqui para revisão do Atlas: se ele
quiser uso único também para `abertura_holdout` (cuja descrição
em §2.7 já fala em "uma única leitura"), isso é um trabalho
separado, com semântica própria a definir.

## 4. Arquivos modificados

| Arquivo | Mudança |
|---|---|
| `core/contracts.py` | C7: `action_id`, `phase_id` (default `None`) |
| `core/memory.py` | DDL `approval_consumptions`; `APPEND_TABLES`; `EXPECTED_COLUMNS`; `_PK`; `append_approval` (marcadores); `get_approval` (parse); `has_approval` (exato, sem substring); `consume_approval`; `is_approval_consumed` |
| `core/governance.py` | `authorize(..., action_id, phase_id)`; `require(..., phase_id, action_id)`; `guard_fase` por `phase_id` exato |
| `core/library.py` | `_check_approval` com vínculo + consumo; `register_version` e `change_state` com consumo atômico |
| `scripts/seed_library.py` | Semente com `action_id`/`phase_id` |
| `tests/test_core_i2_i3.py` | NOVO: 15 testes (10 obrigatórios do Atlas + 5 de mecanismo) |
| `tests/test_core_governance.py` | Atualizado para `phase_id` (3 testes) |
| `tests/test_core_library.py` | Ajudante `_approve` com `action_id`; todos os registros/transições com vínculo |
| `tests/test_core_checkpoint.py` | Contagens de entradas do manifesto por `len(APPEND_TABLES)` (14→15 tabelas) |

## 5. Testes

Novos (`tests/test_core_i2_i3.py`, 15 testes, todos OK):

1. Aprovação válida autoriza a ação correspondente (+ consumo auditável).
2. A mesma aprovação não autoriza uma segunda ação.
3. Aprovação de uma ação não autoriza outra do mesmo escopo (e a recusa não a consome).
4. Aprovação consumida não pode ser reutilizada (segundo `consume_approval` levanta `ValueError`).
5. Fase 2 não corresponde a Fase 20.
6. Fase 2 não corresponde a pré-Fase 2.
7. Aprovação antiga sem `phase_id`/`action_id` não autoriza operação nova.
8. Tentativas negadas ficam registradas sem corromper a memória.
9. Integridade da cadeia permanece válida (inclui `approval_consumptions` na verificação).
10. Não-transitividade de escopo preservada.
+ 5 de mecanismo: consumo atômico com falha (duplicata/transição inválida não gasta a aprovação); `change_state` consome; round-trip dos vínculos; `has_approval` com `action_id`.

Reprodução:

```
suíte completa: Ran 404 tests — OK (389 + 15 novos)
legacy:        Ran 1 test — OK (14/14)
```

Esclarecimento (Atlas, 07/12/2026): o "1 test" do legacy é UM
método de teste (`tests/test_exp0_legacy.py::
test_reproduces_snapshot_within_tolerance`), que executa
`legacy_check.compare_all()` — 14 comparações (7 ativos × 2
estratégias, TrendRSI e MACD), cada uma com ~10 checagens de
métrica (retorno, drawdown, PF, win rate, expectância, nº de
trades, capital final, walk-forward). A suíte antiga FOI executada;
"Ran 1 test" é a contagem de métodos do unittest, não de
verificações. Todas as 14 comparações passaram.

Logs: `storage/reports/i2_i3_2026-12-07/testes_completos.txt`,
`storage/reports/i2_i3_2026-12-07/legacy.txt`.

## 6. Verificação do banco real (somente-leitura)

```
veredicto: ok | linhas: 13 | chain_ok: True | checkpoint_ok: True
approvals 3 | approval_consumptions 0 | strategy_versions 3
strategy_states 3 | integrity_reports 4
3 aprovações da semente: action_id None, phase_id None, não consumidas
```

Nenhuma linha de negócio foi alterada. A abertura do banco com o
código novo criou a tabela vazia `approval_consumptions` (+ triggers)
via `_init_schema` — só DDL, 0 linhas. As 3 aprovações legadas não
autorizam operações novas (sem vínculo), conforme a autorização.

## 7. Limitações conhecidas e riscos restantes

- Guards por escopo (`require`) não consomem aprovações — ver §3.
  Decisão documentada, não esquecimento.
- `evidence_contains` removido: qualquer código fora do núcleo que
  o usasse quebra (não há — verificado por grep em `core/`,
  `scripts/`, `tests/`).
- `np.datetime64` continua sem teste dedicado (fora do escopo
  autorizado).
- A3 (backup com escrita concorrente) e A4 (restauração com
  escritor externo) continuam pendentes de prova.
- Fase 2 NÃO está concluída: falta revisão do Atlas + reauditoria
  do Luffy + decisão expressa do Kauã sobre a Fase 3.
- O próximo checkpoint (A1 já executado) incluirá a 15ª tabela
  (`approval_consumptions`, 0 linhas, hash de gênese) — a
  verificação com o manifesto atual (14 tabelas) não a exige, e o
  `verify_integrity` do banco real continua `ok`.
