# Relatório de execução — Correções C1 e I1 da Fase 2 (Luffy)

**Data:** 07/12/2026. **Autorização:** Kauã (execução dos passos 1–4
do `docs/PLANO_CORRECOES_FASE2.md` + A1, autorizado em separado
em 07/12/2026). **Passo 5 (A1) EXECUTADO** — ver §4 e §5.

**Origem:** relatório do Luffy (DeepSeek), `docs/REVISAO_LUFFY_FASE2.md`
(commit `4050a28`), parecer APROVADO COM RESSALVAS; ordem de
execução do Atlas (07/12/2026).

---

## 1. O que foi alterado

### Passo 1 — Correção documental (commit `a2a88f9`)

- `docs/RESUMO_TECNICO.md` (linhas 607–614): banco real corrigido
  de "2 relatórios de integridade (11 linhas, verificação de
  07/12/2026 01:16 UTC)" para "3 relatórios de integridade
  (12 linhas, verificação de 07/12/2026 14:35 UTC, sem persistir)",
  com a explicação da contagem 11→12 (a verificação das 01:16
  contou 11 linhas antes de persistir o próprio relatório, seq 3 —
  é a observação do IntegrityReport, não uma inconsistência).
- Commit separado, só o documento. Nenhum código tocado.

### Passos 2–3 — Código (commit deste relatório)

**`core/memory.py`** — +46/−1 linhas, só 4 pontos:

| Local | Mudança |
|---|---|
| `__init__`, linha 590 | `self._column_affinities: dict = {}` — cache de afinidade por tabela |
| `_column_affinity()` (novo), linhas 715–734 | Lê `PRAGMA table_info(<tabela>)`, reduz à afinidade SQLite (`INT` → INTEGER; `REAL`/`FLOA`/`DOUB` → REAL), com cache por tabela |
| `_append()`, linhas 787–806 | Coerção por afinidade ANTES do hash: REAL `int` → `float`; INTEGER `float` integral → `int`, `float` não-integral → `ValueError` |
| `_run_checks()`, linha 1452 | `row['fkey']` → `row['parent']` (I1, uma linha) |

Nenhum outro comportamento alterado. Nada em `risk/`,
`strategies/`, `indicators/`, `data/`, backtest, walk-forward, R1,
bootstrap ou coleta. Nenhuma estratégia alterada. O banco real não
foi migrado: as 12 linhas atuais usam tipos consistentes
(verificadas `ok`); a correção só afeta appends futuros.

**`tests/test_core_corrections.py`** (novo, 6 testes):

- `TestC1Normalization` (5 testes): `int` em coluna REAL
  (`entry_price=100` → armazenado `100.0`, verify `ok`); `int`
  em `adx14` (`MarketContext(adx14=30)` → `30.0`, verify `ok`);
  `float` integral em INTEGER (`n_trades=10.0` → `10`, verify
  `ok`); `float` não-integral em INTEGER (`n_trades=10.5` →
  `ValueError`, 0 linhas); `int` em custos REAL (`fee_pct=0`,
  `slippage_bps=5` → `0.0`/`5.0`, verify `ok`).
- `TestI1OrphanFK` (1 teste): FK órfã persistida (versão apagada
  com trigger de DELETE removido e `PRAGMA foreign_keys=OFF`) →
  `verify_integrity()` devolve `verdict="falha"`,
  `read_only=True`, sem exceção; mismatch `FK: trades.<rowid>
  referencia strategy_versions inexistente`.

---

## 2. Resultados dos testes

| Conjunto | Resultado |
|---|---|
| Testes direcionados (novos) | **6/6 OK** (0,041 s) |
| Fase 2 (6 arquivos originais `test_core_*.py`) | **84/84 OK** (0,566 s) |
| Suíte completa | **383/383 OK** (3,174 s) — 377 anteriores + 6 novos |
| Legacy (`scripts/legacy_check.py`) | **14/14** dentro da tolerância |

### Logs anexados

- `storage/reports/correcoes_fase2_2026-12-07/testes_direcionados.txt`
- `storage/reports/correcoes_fase2_2026-12-07/testes_84.txt`
- `storage/reports/correcoes_fase2_2026-12-07/testes_completos.txt`
- `storage/reports/correcoes_fase2_2026-12-07/legacy.txt`

(`storage/` é ignorado pelo Git; os logs não são versionados.)

---

## 3. Achado durante a reprodução — teste flaky pré-existente

Na primeira execução da suíte completa (383 testes), 1 falha:
`test_tamper_prev_hash_breaks_chain`
(`tests/test_core_memory.py`, `TestIntegrityAtlas1`) — esperava
`verdict="falha"`, obteve `"ok"`.

**Investigação (não é regressão das correções):**

- O teste adultera `prev_hash` da seq 2 com
  `UPDATE approvals SET prev_hash='f' || substr(prev_hash, 2)`.
  Se o `record_hash` da seq 1 já começa com `'f'`, a adulteração
  é uma operação nula (o valor não muda) e a verificação retorna
  `"ok"` corretamente.
- Correlação provada em 40 execuções do teste isolado: em TODOS
  os 3 casos com `verdict="ok"`, o hash começava com `'f'`; nos
  37 casos com `"falha"`, não começava.
- **Baseline sem as correções** (código original, via `git stash`):
  **10 falhas em 100 execuções** do mesmo teste isolado — a
  flakiness existe no código original, com taxa ≈ 1/16, como
  previsto pelo mecanismo.
- A suíte completa foi então re-executada e passou **383/383**.

**Não corrigido:** a tarefa proíbe ajustar testes existentes para
fazer passar, e a correção do teste (ex.: adulterar para um valor
que nunca coincide, como `'0' || substr(...)` com verificação de
diferença) é uma mudança de teste fora do escopo autorizado.
Registrado aqui como limitação conhecida, para decisão futura.

---

## 4. Banco real — intacto

Verificação somente-leitura (`verify_integrity(persist=False)`,
07/12/2026 14:41:41 UTC, após todas as alterações):

```
veredicto: ok | linhas verificadas: 12
strategy_versions 3 | strategy_states 3 | approvals 3 | integrity_reports 3
```

Nenhuma escrita no banco real em nenhum passo, exceto a do
próprio A1 (relatório de integridade seq 4 persistido pela
verificação do checkpoint, como prevê o §3.6).

### A1 — primeiro checkpoint (executado 07/12/2026 14:44 UTC)

Checkpoint `56ac1d25-0aee-4df9-9eef-c5fc643ba2bd`, publicado no
commit `7512d42`; manifesto × espelho conferidos e iguais no
conteúdo; `publication_commit` só no espelho. Verificação
pós-checkpoint (somente-leitura): `ok`, **13 linhas** (3 versões +
3 estados + 3 aprovações + 4 relatórios). Hashes da ponta em
`docs/PLANO_CORRECOES_FASE2.md` §5.

---

## 5. Pendente

- **I2/I3** — proposta técnica curta em
  `docs/PLANO_CORRECOES_FASE2.md` §6 (aprovação vinculada a ação
  específica e consumida uma única vez; `phase_id` no lugar de
  `evidence_contains`). Não implementado, por decisão do Atlas.
- **Reauditoria do Luffy** — o auditor se dispôs a reauditar o
  pacote corrigido quando os artefatos forem reenviados.
- **Teste flaky** `test_tamper_prev_hash_breaks_chain` (ver §3) —
  aguardando decisão sobre corrigir o teste.

Fase 3 continua bloqueada até decisão do Atlas + autorização do
Kauã, mesmo após estas correções.

---

## 6. Limitações conhecidas

- A coerção por afinidade cobre os tipos declarados `REAL` e
  `INTEGER` do DDL atual; tipos numpy (`np.int64` não é subclasse
  de `int`) não são coagidos — fora do escopo, nenhum append do
  projeto usa numpy.
- `float('inf')` em coluna INTEGER é rejeitado (não é integral);
  em REAL continua aceito, como antes.
- O cache de afinidades é por instância de `Memory`; o esquema
  não muda durante a vida da instância.
- A verificação de integridade do banco real foi feita com
  `persist=False` (sem persistir relatório), para não alterar o
  banco fora do A1.
