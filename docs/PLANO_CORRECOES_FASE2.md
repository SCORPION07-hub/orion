# Plano de correções da Fase 2 — PREPARAÇÃO (não executar sem autorização)

**Data:** 07/12/2026. **Status:** documento de preparação.
**Nenhum código foi alterado para escrevê-lo.**
**Execução condicionada à autorização expressa do Kauã** (ordem do
Atlas em 07/12/2026).

**Origem:** relatório do Luffy (DeepSeek, auditor independente,
`docs/REVISAO_LUFFY_FASE2.md`, commit `4050a28`), parecer
**APROVADO COM RESSALVAS**, Fase 3 bloqueada; resposta do Atlas ao
relatório (07/12/2026) com a ordem de execução; verificação
empírica da Debi (`/tmp/test_luffy.py`, bancos temporários).

**Ordem do Atlas (07/12/2026):**

1. Correção documental (11 → 12 registros + evidência do banco
   real). Pode ser preparada sem alterar o código.
2. C1: normalização numérica antes da geração dos hashes + testes.
3. I1: `row['fkey']` → `row['parent']` + teste de FK órfã.
4. Reprodução: testes direcionados + 84 da Fase 2 + suíte de 377,
   com logs anexados.
5. A1: primeiro checkpoint real + âncora externa. **Exige
   autorização específica do Kauã.**
6. I2/I3: **não implementar agora** — apresentar proposta técnica
   curta para aprovação do Kauã (ver §6).

**Limites (Atlas):** nada de Fase 3, nada de holdout, nada de
operações reais, nada de ativação do `risk/`, não reescrever
componentes fora das correções.

---

## 1. Correção documental — PRONTA PARA APLICAR (não aplicada)

**Arquivo:** `docs/RESUMO_TECNICO.md`, linhas 607–611 (seção Fase 2).

**Texto atual (errado):**

> - Banco real (`storage/memory/orion_memory.sqlite`, fora do Git):
>   3 versões, 3 estados, 3 aprovações, 2 relatórios de integridade
>   (11 linhas conferidas na verificação de 07/12/2026 01:16 UTC:
>   0 divergências, cadeia íntegra, verdict `ok`).

**Texto corrigido (a aplicar após autorização):**

> - Banco real (`storage/memory/orion_memory.sqlite`, fora do Git):
>   3 versões, 3 estados, 3 aprovações, 3 relatórios de integridade
>   (12 linhas conferidas na verificação de 07/12/2026 14:35 UTC,
>   sem persistir: 0 divergências, cadeia íntegra, verdict `ok`).
>   A verificação das 01:16 UTC contou 11 linhas (9 de negócio + 2
>   relatórios) antes de persistir o próprio relatório (seq 3) — é
>   a observação do IntegrityReport que não verifica a própria
>   linha, não uma inconsistência.

**Evidência anexa (banco real, verificação somente-leitura,
`verify_integrity(persist=False)`, 07/12/2026 14:35:20 UTC):**

```
veredicto: ok | linhas verificadas: 12
strategy_versions 3 | strategy_states 3 | approvals 3 | integrity_reports 3
```

**Verificação feita antes de redigir este plano:** o trecho acima é
a única ocorrência de "11 linhas" / "2 relatórios" em
`RESUMO_TECNICO.md` (grep em 07/12/2026). Nenhum outro documento
do pacote precisa desta correção. Aplicação prevista: editar o
trecho, commitar só o documento, sem tocar em código.

---

## 2. C1 — Normalização de tipos numéricos (bloqueante)

**Defeito (confirmado empiricamente pela Debi):** `_normalize`
(`core/memory.py:681`) trata `bool` → `int`, `datetime` → ISO e
rejeita `NaN`, mas **não aplica a afinidade de tipo da coluna
SQLite antes do hash**. `_append` calcula `record_hash` com o
valor pré-conversão; o SQLite converte na inserção (`int 100` →
`REAL 100.0`; `float 10.0` → `INTEGER 10`); `_check_chain`
recalcula com o valor pós-conversão → `record_hash divergente` →
`verdict="falha"` + `read_only`, **sem nenhuma adulteração**.

Prova executada (`/tmp/test_luffy.py`, bancos temporários):

```
TradeRecord(entry_price=100)  -> armazenado 100.0 (real)
  -> verdict="falha" ("record_hash divergente em seq=1")
TradeRecord(entry_price=100.0) -> verdict="ok" (controle)
```

`canonical_json` usa `repr` para floats (`100` ≠ `100.0` como
texto), por isso a divergência é determinística.

**Colunas afetadas (levantadas por `PRAGMA table_info` em
07/12/2026):**

| Tabela | Colunas REAL | Colunas INTEGER (números) |
|---|---|---|
| `trades` | `entry_price`, `exit_price`, `return_net`, `return_gross`, `fees`, `entry_capital`, `exit_capital`, `fee_pct`, `slippage_bps` | `entry_idx`, `exit_idx` |
| `contexts` | `adx14`, `realized_vol_20`, `volume_ratio` | `warm_up_rows` |
| `evaluations` | `fee_pct`, `slippage_bps`, `total_return`, `profit_factor`, `expectancy`, `max_drawdown`, `r1_pvalue` | `warm_up`, `min_warm_up`, `periods_per_year`, `n_trades`, `r1_n_sims`, `r1_seed`, `family_m` |
| `performance` | `total_return`, `profit_factor`, `expectancy`, `max_drawdown`, `calmar` | `n_trades` |
| `strategy_versions` | — | `warm_up_lookback` |
| `experiments` | — | `family_m` |
| demais | — | `seq`, `id` (envelope, já inteiros) |

**Desenho da correção (a implementar após autorização):**

1. Em `_append`, antes do hash, normalizar cada campo pela
   afinidade da coluna de destino, obtida por
   `PRAGMA table_info(<tabela>)` (cache por tabela na instância):
   - coluna `REAL`: `int` → `float(v)`; `float` mantido;
     `bool` já vira `int` em `_normalize` e depois `float`.
   - coluna `INTEGER`: `float` integral → `int(v)`; `float`
     não-integral → `ValueError` (rejeitar, como o NaN);
     `int` mantido.
   - demais tipos sem mudança.
2. Manter a rejeição de `NaN` e a regra de `inf` (aceito, REAL).
3. A normalização acontece **antes** do hash, no mesmo ponto em
   que `_normalize` já roda — a verificação recalcula sobre os
   valores armazenados, que passam a ser idênticos aos hashados.
4. Não migrar o banco real: as 12 linhas atuais usam tipos
   consistentes (verificadas `ok`); a correção só afeta appends
   futuros. Registrar isso no relatório de execução.

**Testes novos (a criar em `tests/test_core_memory.py` ou arquivo
próprio):**

- `int` em coluna `REAL` (`entry_price=100`) → append + verify `ok`.
- `float` integral em coluna `INTEGER` (`n_trades=10.0`) → `ok`.
- `float` não-integral em coluna `INTEGER` → `ValueError`.
- `MarketContext(adx14=30)` (int) → `ok` (cenário do Luffy).
- Regressão: nenhum teste existente muda de comportamento.

**Critério de aceite:** novos testes passam; suíte completa 377/377;
legacy 14/14; `verify_integrity()` do banco real continua `ok`.

---

## 3. I1 — `row['fkey']` → `row['parent']` (bloqueante)

**Defeito (confirmado empiricamente pela Debi):**
`PRAGMA foreign_key_check` devolve as colunas
`(table, rowid, parent, fkid)` — **não existe `fkey`**.
`_run_checks` (`core/memory.py:1403–1407`) lê `row['fkey']` e,
com uma FK órfã real persistida, `verify_integrity()` levanta
`IndexError: No item with that key` em vez de `verdict="falha"`,
e a memória **não** entra em `read_only` (ficou `False` no teste).

**Desenho da correção (a implementar após autorização):**

1. Uma linha: trocar `row['fkey']` por `row['parent']` na mensagem
   de mismatch (o `rowid` e a `table` já estão corretos).
2. Nenhuma outra mudança no `_run_checks`.

**Teste novo (a criar):**

- Inserir versão + trade com FK válida; remover o trigger de
  DELETE da tabela pai; desligar a imposição de FK
  (`PRAGMA foreign_keys=OFF`); apagar a linha pai; religar
  (`PRAGMA foreign_keys=ON`); chamar `verify_integrity()` e
  esperar `verdict="falha"`, `read_only=True`, **sem exceção**.
  (Procedimento já executado manualmente pela Debi em
  `/tmp/test_luffy.py` — o teste o reproduz de forma estável.)

**Critério de aceite:** teste passa; suíte completa 377/377;
legacy 14/14.

---

## 4. Reprodução — plano de execução (após 1–3)

1. Rodar os testes novos direcionados (C1 + I1).
2. Rodar os 84 testes da Fase 2 (`python -m unittest discover -s tests`
   filtrado aos 6 arquivos `test_core_*.py` — ou a suíte completa,
   que os inclui).
3. Rodar a suíte completa (377 testes) + `legacy_check` (14/14).
4. Anexar os logs: saída dos testes direcionados, saída dos 84,
   saída dos 377 e do legacy, num novo `evidencias/` do pacote
   corrigido (o log 377/377 atual já está no pacote enviado, mas
   será regenerado após as correções).

**Critério de aceite:** 377/377, legacy 14/14, zero falhas novas.

---

## 5. A1 — Primeiro checkpoint real (EXECUTADO em 07/12/2026)

**Autorização:** específica do Kauã (07/12/2026, "Sim, inclui o
A1"). **Executado em 07/12/2026 14:44 UTC.**

1. `verify_integrity()` no banco real: `ok` (persistiu o
   relatório seq 4, como prevê o §3.6).
2. `checkpoint()` executado: `ok: True`, `pending: False`.
3. Âncora externa publicada (camada 2): manifesto
   `docs/memory_checkpoints.json` (commit `7512d42`,
   `checkpoint 56ac1d25-0aee-4df9-9eef-c5fc643ba2bd`), espelho
   `~/.orion-anchors/memory_checkpoints.json` com
   `publication_commit: 7512d42779f71d1d9a69825103c3cc47804acffe`
   (só no espelho — sem referência circular; manifesto × espelho
   conferidos e iguais no conteúdo).
4. Hashes da ponta (verificáveis por terceiros a partir do
   manifesto):

| Tabela | Linhas | `last_seq` | `last_record_hash` |
|---|---|---|---|
| `approvals` | 3 | 3 | `ece03b06a335740bff4d62b639d075580936513c3cec3cec7e9759c26afc97de` |
| `strategy_versions` | 3 | 3 | `29a10cc5b3cb5063c06167f7378da12d946648d2d4bbedbb436fbc5239857beb` |
| `strategy_states` | 3 | 3 | `2570ebe12c8d0a5d67443e45db41033b45f57d929139e1dde480b65fe5631886` |
| `integrity_reports` | 4 | 4 | `f03b599eb876266f0ceaa7057b0a7e8836b2a1a682e0bacd32c489521fee1ae8` |

Verificação pós-checkpoint (somente-leitura): `ok`, **13 linhas**
(3 versões + 3 estados + 3 aprovações + 4 relatórios).
`integrity_report_id` do checkpoint:
`24ac8513-1229-4a60-9e90-48f72387a781`.

**Critério de aceite cumprido:** checkpoint válido, manifesto ×
espelho conformes, hash publicado e reproduzível por terceiros.

---

## 6. I2/I3 — Proposta técnica curta (NÃO implementar agora)

Decisão técnica do Atlas (07/12/2026): **I2** — a aprovação deve
ser vinculada a uma ação específica e consumida uma única vez
(uma aprovação para registrar uma versão não pode autorizar outra
versão). **I3** — substituir `evidence_contains` por `phase_id`,
com correspondência exata.

### 6.1 I2 — vínculo ação↔aprovação + consumo único

**Proposta (para aprovação do Kauã):**

- Cada `ApprovalRecord` passa a carregar um identificador da ação
  que autoriza, ex.: `"nova_versao:trend_rsi:v1.0.0"`, registrado
  em `evidence_refs` com o prefixo `action:` e exigido por
  correspondência exata em `_check_approval` (não substring).
- Consumo único: ao usar uma aprovação, registrar o consumo
  (`consumed_at` + `consumed_by` — novo registro append-only ou
  colunas em `approvals`; a decidir na implementação, sem
  reescrever o histórico). Segunda tentativa de uso com o mesmo
  `approval_id` é recusada com `ValueError`.
- **Migração do banco real:** as 3 aprovações existentes (seed)
  não têm vínculo de ação. Proposta: marcá-las como consumidas
  pelas 3 versões já registradas (vínculo explícito e retroativo
  documentado), sem alterar as linhas — o vínculo é registrado
  como novos registros, nunca por edição.
- Arquivos a alterar: `core/contracts.py` (C7, se o campo for
  para o contrato), `core/memory.py` (`_check_approval` é em
  `library.py`; consumo em `memory.py`), `core/library.py`,
  `core/governance.py` (se o `require` precisar do vínculo).
- Testes: reuso da mesma aprovação em segunda versão → recusa;
  aprovação com ação divergente → recusa; consumo registrado e
  auditável.

**Ponto para decisão do Kauã:** o consumo único torna cada
aprovação descartável — aprovar uma nova versão passa a exigir
sempre um `ApprovalRecord` novo. É o comportamento desejado?

### 6.2 I3 — `phase_id` no lugar de `evidence_contains`

**Proposta (para aprovação do Kauã):**

- Nova coluna `phase_id TEXT` em `approvals` (ex.: `"Fase 2"`).
- `guard_fase` passa a casar `phase_id == phase` (exato), e
  `has_approval` mantém `evidence_contains` só como legado
  documentado (ou é removido — a decidir na implementação).
- **Migração:** as aprovações existentes ficam com `phase_id`
  NULL; `guard_fase` trata NULL como "sem vínculo de fase"
  (não autoriza por si só). Novas aprovações passam a exigir
  `phase_id`.
- Arquivos a alterar: `core/memory.py` (DDL + `has_approval`),
  `core/governance.py` (`guard_fase`), `core/contracts.py` (C7).
- Testes: `"Fase 20"` não casa com `"Fase 2"`; `"pré-Fase 2"`
  não casa; `phase_id` exato casa.

**Ponto para decisão do Kauã:** aprovar as duas propostas juntas
ou separadas? A implementação de I2/I3 só começa após esta
aprovação — e, por decisão do Atlas, depois das correções C1/I1.

---

## 7. Depois da autorização — sequência de execução

1. Aplicar §1 (correção documental) e commitar só o documento.
2. Implementar §2 (C1) + testes; rodar testes direcionados.
3. Implementar §3 (I1) + teste; rodar testes direcionados.
4. Executar §4 (reprodução completa) e anexar os logs.
5. Executar §5 (A1) — **somente com a autorização específica**.
6. Apresentar o relatório de execução ao Atlas e ao Kauã, com os
   artefatos, e aguardar decisão sobre §6 (I2/I3) e sobre a
   reauditoria do Luffy.
7. Fase 3 continua bloqueada até decisão do Atlas + autorização do
   Kauã, mesmo após as correções.

**O que este plano NÃO autoriza:** qualquer alteração de código
antes da autorização; abertura do holdout; ativação do `risk/`;
novas estratégias; reescrita de componentes fora de C1/I1.

---

*Documento de preparação. Nenhum código foi alterado para
escrevê-lo. Última verificação do banco real em 07/12/2026
14:35 UTC: `ok`, 12 linhas.*
