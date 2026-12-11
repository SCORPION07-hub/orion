# Fase 3 — Etapa 1: Baseline de testes (Especialista 5)

Data: 2026-12-10 (medições entre 23:16 e 23:20 UTC).
Branch: `fase3-etapa1`. Método: medição, sem modificar código de
produção nem testes existentes. Nenhum teste que lê o holdout foi
executado em nenhuma medição deste relatório.

## 1. Os 2 testes que leem o holdout — identificados e excluídos

Confirmação por grep (não só pelo diagnóstico §2 H1): os únicos
testes que chamam `load_history(..., period="4y")` **sem patch**
— isto é, lendo o `storage/history_4y/` real — são:

| # | Teste excluído | Onde lê o holdout |
|---|---|---|
| 1 | `test_learning_lab.TestRegressaoExp1Exp2.test_regressao_exp1_exp2` | `tests/test_learning_lab.py:460` — `load_history("coinbase", "BTC", "1h", period="4y")` |
| 2 | `test_exp2_breakout.TestBreakoutOnRealData.test_v2_buy_subset_of_v1_buy` | `tests/test_exp2_breakout.py:94` — idem |

`data/history.py:268-271` confirma: `period='4y'` lê de
`storage/history_4y/<fonte>/`. Os demais usos de `period="4y"`
não tocam no holdout real: `tests/test_exp1_methodology.py`
(`TestHistory4YLoader`) faz patch de `HISTORY_4Y_DIR` para um
diretório temporário. `tests/test_core_holdout_access.py` usa
DataFrames sintéticos (não lê arquivos).

Exclusão: o comando padrão (`.venv/bin/python -m unittest discover
-s tests`) não tem opção de exclusão, então a medição usou o
runner `/tmp/run_baseline_etapa1.py`, que faz exatamente o mesmo
`discover` e remove os 2 IDs da suíte **antes de executar** (os
módulos são importados pelo discover, como no comando padrão, mas
os 2 métodos nunca são executados — `storage/history_4y/` nunca é
lido). O runner aborta se não encontrar exatamente os 2 testes.

## 2. Baseline oficial — HEAD 4af852c, árvore limpa (worktree /tmp)

Medido num worktree temporário em `/tmp/orion-baseline-4af852c`
(HEAD 4af852c detached, árvore limpa, `.venv` por symlink e cópia
de `storage/` — o banco real nunca foi tocado por esta medição).
Comando: `.venv/bin/python /tmp/run_baseline_etapa1.py
/tmp/orion-baseline-4af852c` (equivalente a `discover -s tests`
menos os 2 testes do §1). Início 23:17:38 UTC.

| Métrica | Valor |
|---|---|
| Total descoberto | **580** (= declarado; confere) |
| Excluídos (holdout, §1) | 2 |
| Executados | **578** |
| Aprovados | **577** |
| Falhas | **1** |
| Erros | **0** |
| Skipped / unexpected success | 0 / 0 |
| Duração | **26,3 s** |
| Resultado | FAILED (failures=1) |

Única falha (pré-existente no HEAD limpo, antes de qualquer
correção da Etapa 1):

- `test_structure.TestStructure.test_requirements_minimal_and_no_banned_deps`
  (`tests/test_structure.py:62`): `'streamlit' unexpectedly found in
  'pandas>=2.0\nnumpy>=1.26\nrequests>=2.31\nstreamlit==1.68.0\nplotly==7.2.0'`.
  Causa: o próprio commit 4af852c (painel Streamlit) adicionou
  `streamlit==1.68.0` e `plotly==7.2.0` ao `requirements.txt`,
  enquanto o teste proíbe `streamlit`. É um conflito entre o
  commit do painel e o teste de estrutura — não foi introduzido
  pela Etapa 1 e precisa de decisão (atualizar o teste para
  admitir o painel, ou separar as dependências do painel). Log
  completo: `/tmp/baseline_pristino_4af852c.log`.

## 3. Medição intermediária contaminada — árvore principal, 23:16 UTC

Uma primeira medição foi rodada na árvore principal (HEAD
4af852c) enquanto o especialista EVO-1 editava
`learning/evolution.py`, `learning/lab.py` e
`tests/test_learning_evolution.py` sem commitar. Resultado:
581 descobertos, 579 executados, 570 aprovados, **6 falhas +
3 erros**, 22,5 s — todos os 9 em
`test_learning_evolution.TestProposeFromLearnings` (o novo filtro
`_has_positive_evidence` já estava no código, mas as fixtures
dos testes ainda não estavam ajustadas). Essa medição **não é o
baseline**: ela mede um estado intermediário inconsistente.
Ela fica registrada aqui para não ser confundida com o baseline
do §2. Log: `/tmp/baseline_etapa1.log`.

## 4. Movimento do HEAD durante o trabalho

A branch avançou enquanto as medições rodavam (trabalho paralelo
dos demais especialistas). Baseline do §2 refere-se a 4af852c:

- `4af852c` — baseline oficial (árvore limpa).
- `09dc8b5` — N1/N2: registro do estado inicial + backup do banco
  (só `docs/FASE3_ETAPA1_ESTADO_INICIAL.md`; backup
  `orion_memory_20261210-231714-559636.sqlite`, banco real
  inalterado, sha256 `223ea6d6...` segundo o commit).
- `09b2b02` — EVO-1: evolução só propõe com evidência positiva.
- `c1843be` — E1 (P-21): descritor cobre parâmetros metodológicos.
- `10c2516` — N1/N2 (código): normaliza `-0.0` e trata
  `np.timedelta64` na canonização. **HEAD no fechamento deste
  relatório.**

B5: nenhum commit e nenhum teste novo até 10c2516
(`bootstrap_eval_detailed` inexistente; `_global_confidence`
existe em `learning/engine.py:208`, sem testes novos associados).

## 5. Verificação red-green (amostra) — worktrees /tmp, branch intacta

Todas as checagens reverteram **só o arquivo de produção**
(`git checkout <pai> -- <arquivo>`) num worktree detached,
mantendo os testes novos. Nenhuma alteração na branch.

### EVO-1 — `test_evolucao_recusa_sem_evidencia` (worktree /tmp/orion-rg, base c1843be)

- **Vermelho** (`learning/evolution.py` revertido para 09dc8b5):
  FALHA — o código antigo gera 7 propostas a partir de
  aprendizados "sem evidência de vantagem" (esperado: lista
  vazia). O teste realmente captura a correção.
- **Verde** (c1843be): 1/1 OK; classe `TestProposeFromLearnings`
  completa: **11/11 OK**.

### E1 — `TestIdentidadeE1`, 7 testes novos (worktree /tmp/orion-rg, base c1843be)

- **Vermelho** (`learning/lab.py` revertido para 09b2b02):
  **6 erros em 7** — `DuplicateExperimentError` ao reexecutar
  com N/m/WF/bootstrap/seed novos (exatamente os 6/7 afirmados
  no commit c1843be); só
  `test_identidade_sensivel_a_cada_campo_novo` passa sem a
  correção.
- **Verde** (c1843be): **7/7 OK**.

### N1/N2 — `tests/test_core_fase3_n1_n2.py`, 8 testes (worktree /tmp/orion-rg2, base 10c2516)

- **Vermelho** (`core/contracts.py` + `core/memory.py`
  revertidos para c1843be): **4 falhas + 4 erros em 8** — todos
  os 8 falham sem a correção, incluindo os dois citados na
  tarefa (`test_append_minus_zero_preserves_chain`,
  `test_canonical_value_timedelta64`).
- **Verde** (10c2516): **8/8 OK**.
- Observação menor: `test_timedelta64_nat_rejected` emite
  `DeprecationWarning` do NumPy sobre a unidade `'generic'` de
  timedelta (`tests/test_core_fase3_n1_n2.py:131`) — hoje é só
  aviso; versões futuras do NumPy vão transformar em erro.

## 6. Integridade do banco e do holdout

- O banco real (`storage/memory/orion_memory.sqlite`) **não foi
  escrito** por nenhuma medição: mtime preservado em
  8 dez 02:30, 8.187.904 bytes. Os testes usam bancos
  temporários; o baseline pristino rodou sobre uma **cópia** de
  `storage/` no worktree.
- `storage/history_4y/` nunca foi lido pelas medições (os 2
  testes do §1 foram excluídos antes da execução; nenhum outro
  teste lê o diretório sem patch).
- Artefatos SQLite `-shm`/`-wal` com mtime 23:16–23:17 e o backup
  `storage/memory/backups/orion_memory_20261210-231714-559636.sqlite`
  são do trabalho paralelo (backup criado pelo especialista
  N1/N2, commit 09dc8b5), não das medições deste relatório.
  O `-wal` estava com 0 bytes (nada pendente).
- `verify_integrity()` em cópia /tmp do banco fica para a
  regressão final (§7).

## 7. Pendências (regressão final, após follow-up)

1. Rodar a suíte completa novamente no HEAD vigente quando os
   demais terminarem (mesmo comando, mesmos 2 testes excluídos)
   + `verify_integrity()` numa cópia /tmp do banco, e comparar
   com o baseline do §2 — registrar em
   `docs/FASE3_ETAPA1_REGRESSAO_FINAL.md`.
2. B5 ainda sem testes novos — verificar red-green quando
   pousarem (depende de aprovação dos textos canônicos, Atlas
   §15).
3. Decisão pendente sobre a falha pré-existente
   `test_structure` × `streamlit` no `requirements.txt` (§2).
4. Worktrees temporários em `/tmp/orion-baseline-4af852c`,
   `/tmp/orion-rg`, `/tmp/orion-rg2` podem ser removidos após a
   regressão final (`git worktree remove`); logs em
   `/tmp/baseline_pristino_4af852c.log` e
   `/tmp/baseline_etapa1.log`.
