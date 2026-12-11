# Fase 3 — Etapa 1: Regressão final (Especialista 5)

Data: 2026-12-10 (medição 23:31–23:33 UTC).
Branch: `fase3-etapa1`. HEAD vigente: `ecc2572` ("B5: pacote de
erratas preparado (NÃO EXECUTAR sem P-03+P-04)").
Baseline de referência: `docs/FASE3_ETAPA1_BASELINE_TESTES.md`
(HEAD 4af852c limpo: 580 descobertos, 578 executados, 577
aprovados, 1 falha pré-existente em `test_structure`).

## 1. Estado da branch antes da medição

- `git log --oneline -15`: HEAD `ecc2572`; commits da Etapa 1
  após o baseline: `09dc8b5` (N1/N2 estado inicial),
  `09b2b02` (EVO-1), `c1843be` (E1), `10c2516` (N1/N2 código),
  `18a707d` (baseline deste especialista), `a04d51b` (H1 análise),
  `4955b58` (G-LUFFY), `4298274` (F4-BASE), `d353461` (B5 motor),
  `4125173` (A7-1/FAM-1/SEL-1/SEL-2 análises),
  `ecc2572` (B5 pacote de erratas).
- `git status --short`: árvore limpa de trabalho não commitado.
  Só os 2 arquivos untracked pré-existentes do painel
  (`dashboard/SPACE_BUILD.md`, `dashboard/space_data.json`) —
  nada de código ou teste pendente. Ninguém mais mexeu no código
  durante a medição; nada foi commitado por este especialista
  além deste relatório.

## 2. Suíte completa — regressão final

Mesmo comando e mesma exclusão do baseline: runner
`/tmp/run_baseline_etapa1.py` (equivalente a
`.venv/bin/python -m unittest discover -s tests`, removendo os 2
testes do holdout antes de executar). Início 23:31:05 UTC, HEAD
`ecc2572`.

Os 2 testes excluídos (nunca executados — `storage/history_4y/`
nunca lido):

- `test_learning_lab.TestRegressaoExp1Exp2.test_regressao_exp1_exp2`
- `test_exp2_breakout.TestBreakoutOnRealData.test_v2_buy_subset_of_v1_buy`

| Métrica | Baseline (4af852c) | Regressão final (ecc2572) | Diferença |
|---|---|---|---|
| Total descoberto | 580 | **622** | **+42** |
| Excluídos (holdout) | 2 | 2 | 0 |
| Executados | 578 | **620** | **+42** |
| Aprovados | 577 | **619** | **+42** |
| Falhas | 1 | **1** | 0 |
| Erros | 0 | **0** | 0 |
| Skipped / unexpected success | 0 / 0 | 0 / 0 | 0 |
| Duração | 26,3 s | **27,3 s** | +1,0 s |
| Resultado | FAILED (failures=1) | **FAILED (failures=1)** | — |

### Reconciliação dos +42 testes (cada um conferido por contagem)

| Origem | Arquivo | Contagem |
|---|---|---|
| N1/N2 (código, `10c2516`) | `tests/test_core_fase3_n1_n2.py` (novo) | +8 |
| E1 (`c1843be`) | `tests/test_learning_lab.py`: 18 → 25 `def test_` | +7 |
| EVO-1 (`09b2b02`) | `tests/test_learning_evolution.py`: 12 → 13 `def test_` | +1 |
| B5 (`d353461`) | `tests/test_b5_regressao.py` (novo) | +26 |
| B5 (ajustes por desenho) | `tests/test_learning_engine.py`: 19 → 19 (só fixtures) | 0 |
| **Total** | | **+42** |

Detalhe do +1 do EVO-1: `test_media_e_alta_geram_proposta` foi
substituído por `test_evolucao_recusa_sem_evidencia` e
`test_media_com_evidencia_gera_proposta` foi adicionado (líquido
+1). Os commits de análise (H1, G-LUFFY, F4-BASE, A7-1/FAM-1/
SEL-1/SEL-2, pacote B5) não adicionam testes — só documentos e
scripts. **Todos os 42 testes novos passam.**

### Única falha — a mesma pré-existente do baseline

`test_structure.TestStructure.test_requirements_minimal_and_no_banned_deps`
(`tests/test_structure.py:62`): `'streamlit' unexpectedly found in
'requirements.txt'` (`streamlit==1.68.0`, `plotly==7.2.0`,
adicionados pelo commit 4af852c do painel). **Declaro
explicitamente: a única falha da regressão final é a mesma falha
pré-existente do baseline.** Nenhuma correção da Etapa 1 a
introduziu e nenhuma a removeu; continua pendente de decisão
(atualizar o teste para admitir o painel ou separar as
dependências do painel). Nenhum outro teste falha ou erra.

Log completo: `/tmp/regressao_final_etapa1.log`.

## 3. Integridade do banco — `verify_integrity()` em cópia /tmp

Cópia de `storage/memory/orion_memory.sqlite` (+
`checkpoint_state.json`, manifesto e espelho copiados) em
`/tmp/orion-regfinal/`; verificação com
`verify_integrity(persist=False)` — nenhuma escrita nem na
cópia. Script: `/tmp/verify_regfinal.py`, log:
`/tmp/verify_regfinal.log`.

| Métrica | Valor |
|---|---|
| Veredito | **ok** |
| Linhas verificadas (`rows_checked`) | **21.923** (append-only) |
| Cadeia de hashes (`chain_ok`) | True |
| Checkpoint (`checkpoint_ok`) | True |
| Divergências (`mismatches`) | **0** |
| Tabelas | 17 |
| Total de linhas (todas as tabelas) | **21.927** |
| Total append-only | 21.923 (diferença: 2 `schema_meta` + 2 `sqlite_sequence`) |

Contagem por tabela: `contexts` 21.014, `trades` 779,
`learnings` 28, `hypotheses` 17, `hypothesis_states` 17,
`experiments` 15, `evaluations` 15, `performance` 15,
`recommendations` 7, `integrity_reports` 7, `approvals` 3,
`strategy_versions` 3, `strategy_states` 3,
`approval_consumptions` 0, `analysis_reports` 0,
`schema_meta` 2, `sqlite_sequence` 2.

Banco real **não tocado**: sha256
`223ea6d6e5c237ebb79941bd48e5a523230f75ce23860664fa9ba8e46fdfc891`
idêntico antes e depois de todas as medições, igual ao valor
registrado pelo commit N1/N2 (`09dc8b5`); mtime preservado em
8 dez 02:30. A cópia também manteve o mesmo sha após a
verificação (`persist=False`).

## 4. Red-green do B5 — `tests/test_b5_regressao.py` (26 testes)

Verde no HEAD (`ecc2572`, medição direta): **26/26 OK**
(3,9 s). Os 26 testes pousaram depois do baseline; verificação
red-green feita em worktree detached `/tmp/orion-rg-b5`
(base `ecc2572`, `.venv` por symlink, cópia de `storage/`).

**Vermelho** — só `learning/engine.py` revertido para o pai do
B5 (`4298274`), mantidos os testes novos e `adapters.py` novo
(necessário para importar `bootstrap_eval_detailed` /
`BootstrapEntradaInvalida`):

- Arquivo inteiro: **25 falhas + 4 erros** em 26 testes
  (a soma passa de 26 porque `test_os_14` e a matriz usam
  `subTest` — cada subcaso conta separadamente).
- Amostra mínima exigida, falha **comportamental** (não erro de
  importação):
  - `test_aprendizado_sem_bootstrap_nao_afirma_vantagem`
    (`_verdict` com IC ausente): o motor antigo afirma
    `"com evidência de vantagem"` para 4 trades, expectância
    13,12%, PF 2,68, R1 p=0,73, **sem bootstrap/IC** — o teste
    exige `"sem intervalo de confiança"` + `"sem evidência de
    vantagem"` + confiança `"baixa"`. FALHOU sem a correção.
  - `test_os_14_passam_a_sem_evidencia` (replay dos 14):
    **14/14 subTestes falharam** sem a correção — o motor
    antigo afirma vantagem em cada um dos 14 (ex.: seq 28,
    MACD MXRF11 1d, 2 trades, EV 4,80%, PF 3,15, R1 p=0,78:
    `"com evidência de vantagem"`).

**Verde** — `engine.py` restaurado para `ecc2572`:
26/26 OK, e os 2 testes da amostra OK individualmente.
Worktree devolvido limpo (só o symlink `.venv` untracked).

## 5. Veredito

**Regressão final: NÃO PASSOU apenas pela falha pré-existente
de `test_structure` (streamlit no `requirements.txt`), que já
existia no baseline e não é da Etapa 1.**

Todo o resto passou:

- 620 executados, 619 aprovados, 0 erros — os 42 testes novos
  (N1/N2 8, E1 7, EVO-1 +1 líquido, B5 26) passam todos.
- Red-green verificado nesta regressão para o B5 (amostra
  mínima + arquivo inteiro); EVO-1, E1 e N1/N2 já verificados
  no baseline (`docs/FASE3_ETAPA1_BASELINE_TESTES.md` §5).
- `verify_integrity()` na cópia /tmp do banco real: **ok**,
  21.923 linhas append-only verificadas, 0 divergências,
  cadeia e checkpoint íntegros; banco real intacto
  (sha256 inalterado).
- Holdout nunca lido: os 2 testes de regressão que leem
  `storage/history_4y/` foram excluídos em todas as medições.

Bloqueio restante para "suíte 100% verde": decidir o conflito
`test_structure` × `streamlit` no `requirements.txt` (§2).
Fora isso, a Etapa 1 está regressivamente íntegra.

## 6. Artefatos

- Este relatório: `docs/FASE3_ETAPA1_REGRESSAO_FINAL.md`
  (commitado; só este arquivo).
- Logs: `/tmp/regressao_final_etapa1.log` (suíte),
  `/tmp/verify_regfinal.log` (integridade).
- Scripts: `/tmp/run_baseline_etapa1.py` (runner com exclusão
  dos 2 testes do holdout), `/tmp/verify_regfinal.py`.
- Worktrees temporários: `/tmp/orion-baseline-4af852c`,
  `/tmp/orion-rg`, `/tmp/orion-rg2`, `/tmp/orion-rg-b5` —
  podem ser removidos com `git worktree remove` após a revisão
  do Atlas.
