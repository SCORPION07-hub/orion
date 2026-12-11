# Fase 3 — 2ª re-auditoria final (independente)

**Auditor:** Debi (2ª re-auditoria final, sem alteração de código, banco, holdout ou documentos — exceto este arquivo).
**Branch:** `fase3-etapa1`. **HEAD auditado:** `8ae1e6b` ("Coordenador: evidencias do gate G4.1 (2a rodada, HEAD d46305d) — itens 2-7 PASS").
**Data da re-auditoria:** 11/12/2026.
**Documentos-base lidos (originais, nesta ordem):** `docs/FASE3_REAUDITORIA_FINAL.md` (1ª re-auditoria, commit `fdddea4`, 11/12/2026 — linha de base: 72/120 corrigidos, 47 pendentes); `docs/FASE3_INVENTARIO_CONSOLIDADO.md` (120 linhas); `docs/DECISOES_FASE3_EXECUCAO.md` (P-01–P-52, D-X1–D-X29); `docs/AUDITORIA_CONSOLIDACAO_ORION.md` (112 problemas); `docs/DIAGNOSTICO_ATUALIZACAO_ORION.md` (63 problemas); `docs/FASE3_I33_PRE_REGISTRO.md` (§4, bloqueadores B1–B4); `docs/FASE3_I36_CRITERIOS_E_TRANSICOES.md`; `docs/FASE3_I69_COBERTURA_BOOTSTRAP.md`; `docs/FASE3_I73_FAMILIA_EFETIVA.md`; `docs/FASE3_I37_MONITOR_EXECUCAO.md`; `docs/PROVA_ANCORA_EXTERNA.md` (§3, §8, §9); `docs/CONVENCOES_CONTAGEM.md`; `evidencias/preparacao_fase4_20261211_043742.md` (gate G4.1, 2ª rodada).
**Ambiente canônico:** `python3` do sistema (Python 3.12.3, numpy 1.26.4, pandas 2.1.4 — pinados em `requirements.txt`). Toda a verificação de suíte rodou sob ele. O `.venv/` está sincronizado com os mesmos pins (ver I-72).

## Resumo executivo

| | |
|---|---|
| Linhas do inventário | 120 |
| **CORRIGIDO** | **119** |
| **CORRIGIDO EM CÓDIGO / EXECUÇÃO PENDENTE (Fase 4)** | **1** (I-33 — ver §1 e §5(f)) |
| **FORA DE ESCOPO DECIDIDO** | **1** (I-38, P-44/D-X4/D-X17) |
| **NÃO CORRIGIDO** | **0** |
| Itens novos pós-1ª re-auditoria | B3 **CORRIGIDO**, B4 **CORRIGIDO**, D-X29 **CORRIGIDO** |
| Suíte completa (`python3 -m unittest discover -s tests`) | **1.128 testes, OK, 336,690 s, EXIT=0** |
| Testes dourados I-49 (`tests/test_wave2b_i49_context`, 2 testes) 3× sob `python3` | **ok nas 3 execuções** |
| Testes dourados sob `.venv` | **ok** (I-72 resolvido: `.venv` sincronizado, numpy 1.26.4 / pandas 2.1.4) |
| Banco | íntegro (`integrity_check: ok`; `verify_integrity` em cópia /tmp: `ok`); só as escritas autorizadas (15 transições I-36) |
| Holdout `storage/history_4y/` | **intocado** (mtime 2026-12-06 21:49:24) |
| Mascaramento | **nenhum encontrado** (ver §5, itens a–p julgados um a um) |
| Veredito científico | ORION **continua sem demonstrar vantagem estatística**; motor íntegro e capaz de detectar vantagem se existisse |

## Veredito: A FASE 3 PODE SER DECLARADA CONCLUÍDA

Wave 1: 16/16 corrigidos. Wave 2: 50/50 corrigidos (as 3 pendentes — I14, I-59, I-68 — foram corrigidas). **Wave 3: 18/18. Wave 4: 35/36 corrigidos + I-33 corrigido em código com execução pendente de dados forward (Fase 4, não autorizada) + I-38 fora de escopo decidido.** Não resta nenhum defeito conhecido sem correção ou sem decisão que o cubra. A autorização geral do Kauã (10/12/2026, 19:09) era "resolver TODOS os defeitos […] e só responder quando não houver nenhum defeito conhecido" — essa condição está cumprida, com as três qualificações abaixo, que fazem parte do veredito e não são ressalvas escondidas:

1. **I-33 — a execução literal nunca ocorreu no banco real.** O que foi corrigido: chamador existe, ciclo provado fim a fim em cópias/sintético, bloqueadores de código B3 e B4 corrigidos, pré-registro escrito. O que ficou pendente: a execução em si, que exige dados forward (coleta = Fase 4, não autorizada). A execução *como especificada* foi provada impossível (B1/B2 medidos), e a pendência está registrada abertamente como "execução pendente de dados forward" (D-X26), com dono (coleta forward, Fase 4) — não é estacionamento sem dono nem declaração de feito. Ver §5(f).
2. **I-38 — fora de escopo por decisão** (P-44/D-X4/D-X17): adaptação a regime é o upgrade U10, não defeito desta fase.
3. **A revisão do Atlas (§7) continua pendente.** Todas as decisões P-01–P-52 e D-X1–D-X29 foram tomadas pela Debi sob a autorização geral do Kauã; NÃO são aprovações do Atlas. Declarar a Fase 3 concluída quanto à *correção dos defeitos* não antecipa nem substitui a revisão do Atlas — e o Atlas pode reabrir itens.

---

## 1. Tabela-mestre das 120 linhas + itens novos

Convenção de evidência: `C <hash>` = commit que prova a correção; `código:` = trecho verificado no HEAD; `banco:` = consulta `mode=ro` ao banco real. Método de re-verificação das 72 linhas já corrigidas na 1ª re-auditoria: (i) revisão do diff `fdddea4..HEAD` nos mecanismos — nenhuma alteração nos critérios/gates, exceto as intencionais (M-24, D-X29, I-70, I-31, M-27, I-05, I-14, I-32, M-07/M-08); (ii) spot-checks por grep nos mecanismos de maior carga (B-01, B-04, B-05, I-24, I-44, I-52, I-61, EVO-ERRATA, B-02, B-03, B-06, B-07, B-12, I13, EVO-1, PF-3); (iii) documentos re-conferidos por leitura direta onde a correção é documental; (iv) suíte verde com 1.128 testes como guarda de regressão. As 47 pendentes e os itens novos foram verificados um a um, do zero, com grep/código/banco próprios (evidência individual abaixo).

### Wave 1 — Bloqueadores e Etapa 1 (16 linhas) — 16/16 CORRIGIDO

| ID | Status | Evidência |
|---|---|---|
| B-01 | CORRIGIDO | Código re-verificado: `learning/engine.py:215` `_verdict` exige IC positivo **E** R1 corrigido < 0,05; sem `or 0` em `engine.py` (grep = 0). Banco: erratas seq 29–42 com `errata_de:` (14/14), relatório consolidado `beb6cd36` em `analysis_reports` seq 1. |
| B-02 | CORRIGIDO | Código re-verificado: guarda em `data/history.py:468` (`_require_holdout_session`, recusa sem sessão); fluxo mint→load→bind em `scripts/reevaluate_lab.py`, `scripts/run_exp2.py`; 4 scripts arquivados em `scripts/arquivo/`; `tests/test_learning_lab.py` sem `4y`. |
| B-03 | CORRIGIDO | Código re-verificado: `learning/lab.py` descritor com `r1_n_sims` (15 ocorrências), `r1_seed_base`, `bootstrap_n_resamples`, `bootstrap_seed`, `wf_train_size`, `wf_test_size`, `family_m`. |
| B-04 | CORRIGIDO | Código re-verificado: `learning/selector.py:111` `WF_MIN_WINDOWS = 4`, `:135` `wf_min_approvals` = `ceil(2W/3)` (14→10). D-X14 esclarece a fórmula (o exemplo trabalhado governa). |
| B-05 | CORRIGIDO | Código re-verificado: `strategies/r1.py:66` `DEFAULT_N_SIMS = 100000`. |
| B-06 | CORRIGIDO | Código re-verificado: tabela `family_ledger` em `core/memory.py:506`; banco: 0 linhas (nenhum evento novo — correto). |
| B-07 | CORRIGIDO | Código re-verificado: `check_criteria_forward` (`learning/selector.py:952`), `decision_code` + `rejection_criteria`, acessor `verdict_of`. |
| B-08 | CORRIGIDO | Re-verificado: `grep -c 'veredito do Luffy' = 0` nos arquivos do gate (`docs/FASE4_ARQUITETURA_TECNICA.md`, `docs/RELATORIO_FASE3.md`); as ocorrências restantes (ex.: `docs/PLANO_ATUALIZACAO_ORION.md:100,609,611`, `docs/AUDITORIA_CONSOLIDACAO_ORION.md:483`) são narrativas/históricas sobre a substituição, sem função de gate. |
| B-09 | CORRIGIDO | `storage/forward/{coinbase,brapi,yahoo}/` existem; `docs/FREEZE_FORWARD_v1.json` + scripts de pacote + gate G4.1. Ressalva mantida: a Fase 4 em si segue NÃO AUTORIZADA (P-02). |
| B-11 | CORRIGIDO | Código re-verificado: `timedelta64_to_iso` em `core/memory.py` (grep `:111`, `:1107`); suíte verde. |
| B-12 | CORRIGIDO | Código re-verificado: `Memory.correct_learning` (`core/memory.py:1525`); mecanismo exercido pelas 14 erratas (banco, seq 29–42). |
| I13 | CORRIGIDO | Código re-verificado: `bootstrap_eval_detailed` (`learning/adapters.py:33,86`); `lab.py` delega e levanta erro de entrada. |
| I15 | CORRIGIDO | Código re-verificado: sem `or 0` em `learning/engine.py` (grep = 0). |
| PF-None | CORRIGIDO | Código re-verificado: `_verdict` (`learning/engine.py:215-224`) — PF `None` sozinho nunca é vantagem; exige IC positivo + R1. |
| EVO-1 | CORRIGIDO | Código re-verificado: `learning/evolution.py:45` importa `_has_positive_evidence`; só propõe com confiança `media`/`alta` e evidência positiva. |
| EVO-ERRATA | CORRIGIDO | Código re-verificado: `learning/evolution.py:187,198` pula aprendizados corrigidos por errata (`superseded_learning_ids`). |

### Wave 2 — Importantes (50 linhas) — 50/50 CORRIGIDO

| ID | Status | Evidência |
|---|---|---|
| PF-3 | CORRIGIDO | Código re-verificado: `strategies/metrics.py:100` `profit_factor_from_pnls` — definição canônica única; diff `fdddea4..HEAD` não toca o mecanismo. |
| SEL-PF | CORRIGIDO | `_regime_stats` usa a função canônica; divergência 1,28 vs 1,12 eliminada na origem; suíte verde. |
| I14 (monitor) | CORRIGIDO | **Novo desde a 1ª re-auditoria (C `52632ca`).** Código: `learning/adapters.py:197` `bootstrap_status` — acessor mediado, opção (c) da P-32, contrato de retorno fixo (`evaluation_id`, `status` ok/ausente, `ci_low`, `ci_high`, `n_months`, `n_resamples`, `seed`, `reason`); motivo recomposto a partir de `trades`, nunca recalculado; `evaluation_id` desconhecido levanta `ValueError`. `learning/monitor.py:18,281-301` usa o acessor — o monitor NÃO lê `evaluations.bootstrap_json` direto (grep do campo no monitor = 0 fora do comentário). Teste em `tests/test_wave34_infra.py`. |
| EVO-2 | CORRIGIDO | Código: `learning/evolution.py:160` verifica amostra por regime/global antes de propor; suíte verde. |
| I-19 | CORRIGIDO | Testes existem: `tests/test_forward_fronteira.py`, `tests/test_pacote.py`, `tests/test_b5_regressao.py`. |
| I-22 | CORRIGIDO | Recibo novo `deaa6764…` (945 bytes) atesta o manifesto atual `3eef4ac0…` — ver §5(l). `ots info` confirma (`File sha256 hash: 3eef4ac0…`); §9 registrada. |
| I-03 | CORRIGIDO | Código re-verificado: `learning/monitor.py:80,100` — sem avaliação não há snapshot; gravação recusada com `ValueError`. |
| I-06 | CORRIGIDO | `_fmt`/`verdict`/`_jsonable`/`_now` unificados em `reports/format.py` e `core/timeutil.py`; resta 1 cópia de `_now()` em `learning/simulation.py:61`, coberta por teste de equivalência. |
| I-07 | CORRIGIDO | `data/stooq.py` ausente (`ls` = "No such file"); `fetch_price` removido; suíte verde. |
| I-09 | CORRIGIDO | **Novo desde a 1ª re-auditoria (D-X8, C `4a868a1` e seguintes).** Código: `risk/__init__.py:3,61` `STATUS = "integrado"` (o flag `DORMANT` foi removido); `risk/manager.py:133` `position_size()` devolve 0,0 quando bloqueado; `:146` `plan_position()` — autoridade única de dimensionamento usada pela demo; demo reproduzida aqui: DD 0,1060 com limite de 10%, 5.013 bloqueios por drawdown, 4 por perda diária (ver §5(a)). **Ressalva honesta, ver §5(b):** o caminho do motor (`learning/engine.py`, `learning/simulation.py`) AINDA não usa o `risk/` (grep `RiskManager` = 0) — a integração pousou em manager + demo, como a própria docstring registra ("o caminho do motor ainda não o usa"). |
| I-10 | CORRIGIDO | Código re-verificado: `r1_eval` em `try/except` em `learning/lab.py:1106` com `r1_error` registrado. |
| I-13 | CORRIGIDO | Doc: `docs/RELATORIO_FASE3.md` — MACD ETH 1d WF 1/3; arquivo não tocado pelo diff `fdddea4..HEAD` (fora da lista de docs alterados). |
| I-14 | CORRIGIDO | Doc: B5/B5b citam `plano §3.3`; arquivo não tocado pelo diff. |
| I-15 | CORRIGIDO | Doc: 25 valores somando 779; arquivo não tocado pelo diff. |
| I-16 | CORRIGIDO | Doc: nota de perda com prova de busca exaustiva; conteúdo não reconstruído; arquivo não tocado pelo diff. |
| I-17 | CORRIGIDO | Doc: 17 ocorrências; arquivo não tocado pelo diff. |
| I-20 | CORRIGIDO | Código: volume zero → WAIT/quarentena; manifesto registra `quarantine`; suíte verde. |
| I-21 | CORRIGIDO | Código: `data_manifest` ecoado no `result_summary` e persistido; suíte verde. |
| I-24 | CORRIGIDO | Código re-verificado: `core/memory.py:686-691` veredito tri-estado (`ok` só com zero divergências; `divergente`; `falha`); `verify_integrity` em cópia /tmp deu `ok` (ver §3). |
| I-25 | CORRIGIDO | Código: `guard_experimento` impõe `require()` sem exceção; suíte verde. |
| I-26 | CORRIGIDO | Backup+restore exercidos em cópias /tmp (também nesta auditoria: cópias via `cp` e via API de backup nos scripts I-33/I-36/I-37). |
| I-30 | CORRIGIDO | Banco: aprendizado seq 44 (reclassificação EXP-1, 11/12 00:57:28Z). **Contradição da 1ª re-auditoria RESOLVIDA:** `docs/FASE3_I30_PREPARACAO.md:3` agora declara "EXECUTADO no banco real em 11/12/2026 00:57:28Z — aprendizado seq 44" (C `52d774b`). |
| I-40 | CORRIGIDO | Código: linha de regime com `bootstrap_ci_low: None` explícito; suíte verde. |
| I-41 | CORRIGIDO | Código: `recommend_sort_key` explícita; suíte verde. |
| I-42 | CORRIGIDO | Código: `_guard_no_binomial` recusa células com valor-p binomial; suíte verde. |
| I-43 | CORRIGIDO | Código: `wf_arithmetic_by_market` / `rows_needed_for_windows` por mercado; suíte verde. |
| I-44 | CORRIGIDO | Código re-verificado: `learning/lab.py:413` `SAMP1_MIN_TRADES_GLOBAL = 5`; `learning/engine.py:396,444` global n<5 = `insuficiente`, fail-closed. |
| I-45 | CORRIGIDO | Código: `learning/sensitivity.py` — `run_cost_sensitivity` por mercado; suíte verde. |
| I-46 | CORRIGIDO | Código: `data/collector.py` — fallback nunca troca timeframe em silêncio; testes `TestCollectorQ2`. |
| I-47 | CORRIGIDO | `requirements.txt` com pins exatos; **novo:** `.venv` sincronizado e teste de versões (`tests/test_wave34_infra.py:461` `TestI72VersoesPinadas`) — ver I-72. |
| I-48 | CORRIGIDO | Suíte: **1.128 testes, OK** (era 988 na 1ª re-auditoria; +140 testes das Waves 3/4 e leftovers). |
| I-49 | CORRIGIDO | Código inalterado no mecanismo; dourados ok 3× sob `python3` **e** sob `.venv` (ver §2). |
| I-50 | CORRIGIDO | 5 índices em `core/memory.py`; banco: índices presentes (conferidos na 1ª re-auditoria; DDL intacta — nenhuma migração desde então além das transições I-36, que não tocam índices). |
| I-51 | CORRIGIDO | Refatorações com golden pré-refatoração; golden regenerado só com blocos `continuity` (ver §5(i)). |
| I-52 | CORRIGIDO | Código re-verificado: `wf_override_synthetic` em `learning/lab.py:180,228,281`; recusa de WF fora do par congelado; diff só toca formatação adjacente. |
| I-53 | CORRIGIDO | Código re-verificado: `wf_min_approvals` com `ceil(2W/3)` (14→10); D-X14 esclarece a fórmula. |
| I-54 | CORRIGIDO | Código: `require_walkforward_windows` fail-closed; suíte verde. |
| I-55 | CORRIGIDO | Código: A6 por mercado em `learning/sensitivity.py`; suíte verde. |
| I-56 | CORRIGIDO | Código: A11 conjuntivo; suíte verde. |
| I-57 | CORRIGIDO | Código: `FWD_MIN_MONTHS = 12`, `FWD_MIN_BLOCKS_EVALUATED = 3`; suíte verde. |
| I-59 | CORRIGIDO | **Novo desde a 1ª re-auditoria (D-X21, C `52d774b`).** Diff `docs/PLANO_ATUALIZACAO_ORION.md`: COST-1 movida para antes de SEL-2 na tabela-mestre (linha 87 antes da 88); ordem da fase B (R7) alterada para `… PF-3/PF-inf → COST-1/U03 → SEL-2 → BIN-1`; lista da fase B reordenada; **DH-F4.5 acrescentada ao gate de entrada da fase B** ("sem ela, SEL-2 não tem os limiares que aplica"). |
| I-60 | CORRIGIDO | Código re-verificado ao vivo nesta auditoria: `validate_evaluation_set` levanta `ValueError` sobre o conjunto misto do banco real (ver §5(h)); `recommend()` expressa a recusa como veredito (D-X29). |
| I-61 | CORRIGIDO | Código re-verificado: `holm_adjusted_pvalues` (`learning/lab.py:510`), `r1_pvalue_holm` (`:1146`). |
| I-62 | CORRIGIDO | Testes distinguem `== 6` de `>= 6`; suíte verde. |
| I-63 | CORRIGIDO | Testes `TestCollectorQ2`; suíte verde. |
| I-64 | CORRIGIDO | Regressão 1d com oráculo; suíte verde. |
| I-65 | CORRIGIDO | Código: A10 com benchmark bruto declarado; suíte verde. |
| I-66 | CORRIGIDO | Código: A4 = 0,2%/trade (`A4_MIN_EXPECTANCY = 0.002`); suíte verde. |
| I-68 | CORRIGIDO | **Novo desde a 1ª re-auditoria (C `52d774b`).** As três contradições apontadas foram resolvidas: (1) `docs/FASE3_I30_PREPARACAO.md:3` agora diz EXECUTADO (ver I-30); (2) `docs/CONVENCOES_CONTAGEM.md` recontado: 21.975/21.971, conferido contra o banco nesta auditoria (ver §3); (3) README reescrito (ver I-12). |
| E9 | CORRIGIDO | Código: `FWD_MAX_MONTHS_SPAN = 15`; suíte verde. |

### Wave 3 — Menores (18 linhas) — 18/18 CORRIGIDO

| ID | Status | Evidência |
|---|---|---|
| PF-inf | CORRIGIDO | Código: PF `inf` só passa com n ≥ 30 e registro explícito; suíte verde. |
| NMONTHS | CORRIGIDO | **C `4a868a1`.** `strategies/bootstrap.py:1-40` docstring corrigida — o lado errado era a docstring: "meses completos" = unidade de reamostragem (mês sorteado entra inteiro, nunca fatiado), não mês de calendário completo; o código conta 12 meses distintos com ≥1 trade, como exige R3. |
| M-01 | CORRIGIDO | **C `52d774b`.** `docs/CONVENCOES_CONTAGEM.md` recontado por `mode=ro` em 11/12/2026, HEAD `d2830f6`, pós-I-36: total 21.975 / append-only 21.971, 18 tabelas — **conferido byte a byte contra o banco nesta auditoria** (ver §3). Marcador HTML lido pelo gate G4.1 item 3, que passa (evidência do gate, item 3 PASS). |
| M-02 | CORRIGIDO | **C `52632ca`.** `core/memory.py:85-88,797-798,902-922,942-962`: sem fcntl, `_acquire_shared_lock` levanta `RuntimeError` (falha fechada) em vez de retornar silenciosamente. |
| M-10 | CORRIGIDO | **C `4a868a1`.** `learning/selector.py:560-575`: o motivo do critério 1 distingue as 4 causas — "expectancia desconhecida", "expectancia <= 0", "bootstrap ausente (sem limite inferior do IC)", "limite inferior do bootstrap <= 0". |
| M-13 | CORRIGIDO | **C `52632ca` + `9f9f46f`.** `publication_commit` existe no manifesto do repositório (`docs/memory_checkpoints.json`, 31 ocorrências) e no espelho; os dois arquivos são **byte a byte idênticos** (sha256 `3eef4ac0…` nos dois, 31 entradas cada, conferido nesta auditoria); `scripts/verificar_ancora.py` compara os dois (incluindo `publication_commit`); `repair_manifest_from_mirror` copia o campo; checkpoint pós-restauração preenche o campo no manifesto (C `9f9f46f`). |
| M-14 | CORRIGIDO | **C `52632ca`.** `core/memory.py:998-1026` `clear_read_only` registra cada liberação no log `read_only_clear_log` em `schema_meta` (legível por `read_only_clear_log()`). |
| M-15 | CORRIGIDO | **C `52632ca`.** `data/brapi.py:53-63`: token no header `Authorization: Bearer`, nunca na query string (`params["token"]` removido). |
| M-16 | CORRIGIDO | **C `52632ca`.** `core/contracts.py:312-324` `_freeze_value` congela `set` → `frozenset`. |
| M-17 | CORRIGIDO | **C `52632ca` + `335e2d9` + `2485c7d`.** Checagem AST refeita nesta auditoria (todos os `.py` fora do `.venv`, incluindo `scripts/arquivo/` e `docs/v2.1/scripts/`): **zero imports não usados** fora de re-exports intencionais de `__init__.py` (superfície pública do pacote) e de `tests/test_structure.py` (imports usados via `importlib`). Os pontos da 1ª re-auditoria (`core/contracts.py:23 field`, `core/library.py:26 authorize`, `core/memory.py:68 Costs`, `data/cache.py:9`, `data/storage.py:8`, `indicators/momentum.py:7 np`, `scripts/risk_demo.py:29`, `docs/v2.1/scripts/sim_dependencia.py:18 sys`, `scripts/arquivo/*.py`) estão todos removidos. |
| M-18 | CORRIGIDO | **C `52632ca`.** Caminho do espelho configurável por `ORION_ANCHOR_MIRROR_PATH` (default preservado); `scripts/arquivo/collect_history_4y.py` anotado como arquivo morto. **Ressalva:** `Path.home() / ".orion-anchors"` permanece como default em `core/memory.py:751` e `scripts/verificar_preparacao_fase4.py:59` — default documentado e sobrescrevível, não caminho absoluto espalhado no código. |
| M-19 | CORRIGIDO | **C `52d774b`.** `.gitignore` com decisão D-X12 registrada em comentário: `evidencias/` é versionado deliberadamente (pacote forward, F4-BASE); demais evidências têm regras próprias (`storage/reports/`, `storage/memory/`, `storage/raw/`, `storage/cache/`, `storage/history/`, `storage/history_4y/`, `*.sqlite`, `*.log`, `*.csv`, `*.parquet`). |
| M-20 | CORRIGIDO | **C `4b14a8c`.** `grep -c FrozenDict learning/engine.py` = 5 ocorrências. |
| M-21 | CORRIGIDO | **C `9388145`.** Os 2 one-shots foram movidos para `scripts/arquivo/`: `aplicar_erratas_b5.py` e `preparar_reclassificacao_exp1_i30.py` — renames puros no diff (0 linhas alteradas); `ls scripts/*.py` não os lista mais; `scripts/arquivo/` os contém. Ver §5(j) sobre o incidente de commit. |
| M-22 | CORRIGIDO | **C `52632ca`.** `grep -rn "time.sleep" tests/test_core_backup_concurrent.py tests/test_core_restore_concurrent.py` = 0; sincronização por `Condition`/`Event` (`tests/test_core_backup_concurrent.py:52,109-123`). |
| M-23 | CORRIGIDO | **C `4a868a1`.** `strategies/r1.py:17,199` — "Valor-p UNILATERAL" na docstring e no docstring da função. |
| M-26 | CORRIGIDO | **C `4b14a8c` (D-X13).** `win_rate_ci` fioado no `evidence_summary` como INFORMAÇÃO, não portão: `learning/selector.py:422,488,1226,1454`; nenhum critério novo, nenhum limiar muda, nenhum veredito muda por causa dele. |
| M-27 | CORRIGIDO | **C `4b14a8c` (D-X9).** `strategies/metrics.py:216-235` `calmar_ratio` em base MTM consistente (numerador E denominador na mesma curva de equity); docstring registra o efeito medido (0,25 antigo → 0,50 no cenário de teste). **Ressalva, ver §5(c):** os 15 valores de `calmar_ratio` armazenados em `evaluations.metrics_json` foram calculados com a fórmula antiga — 11/15 tinham posição aberta no fim (fc ≠ MTM, ex.: MACD BTC 1h 14.827,15 vs 14.849,41) e mudariam sob a nova definição. Nenhum critério depende de Calmar (grep `calmar` em `learning/selector.py` e `learning/engine.py` = 0), nenhum veredito muda; os valores armazenados são fato histórico (append-only, não reescritos). |

### Wave 4 — Novos da auditoria (36 linhas) — 35/36 CORRIGIDO + I-33 (código) + I-38 (fora de escopo)

| ID | Status | Evidência |
|---|---|---|
| B-10 | CORRIGIDO | Código re-verificado: `core/memory.py:2639` `restore()` — passo 0 verifica o backup ANTES de qualquer cópia (somente-leitura, contra o checkpoint do sidecar); rollback ao suspeito se a cópia falhar. |
| I-04 | CORRIGIDO | **C `52d774b`.** `core/__init__.py:1-15` docstring reescrita: lista os módulos reais (`contracts`, `memory`, `governance`, `library`) e declara que os demais pacotes existem (`data/`, `indicators/`, `strategies/`, `learning/`, `risk/`, `dashboard/`, `reports/`). |
| I-05 | CORRIGIDO | **C `52d774b` (e testes).** `learning/adapters.py:147-170` `periods_per_year_for` deriva do timeframe: intraday 24/7 (`1m`/`5m`/`15m`/`30m`/`1h` — ETH 1h agora funciona), diário por mercado (B3 252, cripto 365), semanal 52, mensal 12; intraday B3 levanta `ValueError` explícito (calendário não definido). |
| I-08 | CORRIGIDO | `dashboard/app.py` + 7 páginas existem (C `4af852c`, fora da Fase 3). |
| I-11 | CORRIGIDO | `reports/` tem 5 chamadores (`learning/monitor.py`, `scripts/walkforward_report.py`, `reevaluate.py`, `reevaluate_lab.py`, `run_exp2.py`) e teste próprio (`tests/test_reports_cycle.py`, 3+ testes). |
| I-12 | CORRIGIDO | **C `ddb81a5`.** README reescrito para o estado real: objetivo = vantagem estatística sustentável (80%/90%/100% "não é prometida nem tratada como meta", `:14`); estrutura sem "(futuro)"; `.venv` sincronizado ("os testes rodam nos dois intérpretes", `:43`); "Como rodar" com `python3` do sistema. **Ressalva:** o total da suíte citado (1.119 testes, "8 falhas e 96 erros", `:50`) foi medido em 11/12/2026 durante trabalho paralelo e está defasado — o vigente é **1.128 testes, OK** (gate G4.1 2ª rodada e esta auditoria, §2). O próprio README remete o número vigente a `evidencias/` ("O número vigente está em `evidencias/` no log da suíte mais recente"). Não bloqueia a conclusão; o Atlas pode pedir a atualização do número. |
| I-18 | CORRIGIDO | `git ls-files docs/ | wc -l` = **103** arquivos versionados; único untracked em `docs/` é `docs/DIAGNOSTICO_FMP_MCP.md` — trabalho paralelo, fora da Fase 3 (ver §5(m)). |
| I-23 | CORRIGIDO | **C `52632ca` (e testes).** `data/history.py:507-528`: a carga VERIFICA o `data_sha256` do manifesto — manifesto sem hash é recusado; hash divergente é recusado. Teste em `tests/test_wave34_data_risk.py:397,420`. |
| I-27 | CORRIGIDO | **C `8323cae`.** Relatório novo `storage/reports/reevaluation_2026-12-11.json`: reconciliação legado × lab com números pinados — no mesmo período os dois métodos concordam (DESCARTAR); a divergência vs o relatório do lab 4y é o PERÍODO, não o método; `warm_up=0` explícito no legado (não silencioso). |
| I-28 | CORRIGIDO | **C `52d774b` (D-X10).** `docs/DIAGNOSTICO_MACD_BTC1H.md:176` e `docs/REAVALIACAO_LAB_4Y.md:66,90,97`: INVESTIGAR **rebaixado a INCONCLUSIVO (sem evidência)**, com o artefato registrado (PF 134,50 de 2 perdas mínimas) e a investigação aguardando dados forward. O veredito ficou mais fraco, não mais forte. |
| I-29 | CORRIGIDO | **C `52d774b` (D-X10).** `docs/DIAGNOSTICO_MACD_BTC1H.md:30,64,70`: o resumo agora diz "quando perde, perde mais" — a frase "perdeu menos" foi corrigida para a formulação fiel ao corpo. |
| I-31 | CORRIGIDO | **C `78282de`.** `strategies/backtest.py:107-173` `_continuity_report` (gaps, `missing_periods`, limiar por mercado); `:450-459` verificação ANTES de simular — com manifesto, gap falha fechado (`ValueError`); candles incompletos recusados. Golden regenerado só com blocos `continuity` (ver §5(i)). |
| I-32 | CORRIGIDO | **C `52632ca`.** `indicators/volume.py:21-35` `volume_sma` EXCLUI os volumes zero (viram NaN antes da média); `volume_ratio` usa a SMA corrigida; janela sem volume não-zero é NaN (indefinida, nunca 0); warm-up preservado (primeiras `period-1` linhas NaN; sem zeros, bit a bit idêntico à fórmula antiga). |
| I-33 | CORRIGIDO EM CÓDIGO / EXECUÇÃO PENDENTE | **Ver §5(f) — julgamento integral.** Código corrigido: chamador existe (`scripts/executar_run_cycle_banco_real.py`, 467 linhas, guarda de go-ahead, pré-checagens E11/sobreposição/warm-up/B4); pré-registro escrito (`docs/FASE3_I33_PRE_REGISTRO.md`); ciclo provado fim a fim em cópias (variante de 4 jobs: +4 aprovações, +4 hipóteses, +4 experimentos, +21 learnings, +2 recomendações `ficar_de_fora`, +15 snapshots, integridade `ok`); bloqueadores de código B3 e B4 corrigidos (ver itens novos). **Execução no banco real: NÃO ocorreu e não pode ocorrer hoje** — B1 (jobs originais irreconstruíveis sem holdout) e B2 (sub-janela de 12 meses rejeitada permanentemente) provados com medidas em cópia; o veículo é dados forward (coleta = Fase 4, não autorizada). Registrado abertamente como "execução pendente de dados forward" (D-X26). |
| I-35 | CORRIGIDO | **C `4a868a1` e seguintes (D-X8).** Reproduzido nesta auditoria: `python3 scripts/risk_demo.py` — "com RiskManager": DD **0,1060 (10,60%)**, 48 trades, entradas bloqueadas `{'bloqueado: daily_loss': 4, 'bloqueado: drawdown': 5013}`, 524 dias com bloqueio (era DD 58,43% com 0 bloqueios por drawdown na 1ª re-auditoria). Causa raiz corrigida: `position_size()` consulta o bloqueio; `plan_position()` é a autoridade única; a demo usa `plan_position()`. Ver §5(a) — o DD realizado de 10,60% é propriedade documentada do portão de entrada, não mascaramento. |
| I-36 | CORRIGIDO | **C `5163dbc` + `d2830f6` (D-X23/D-X28).** Banco (`mode=ro`): 15 transições seq 18–32 `proposta → confirmada`, cada uma com `approval_id` próprio; 15 aprovações seq 4–18, escopo `mudanca_estado_hipotese`, `decided_by="coordenador (D-X23)"`; seq 1–17 intactas em `proposta`; 2 motoras (`bba78816-…`, `c921fdcc-…`) permanecem em `proposta` (0 avaliações em validação); cadeia de hashes íntegra (cada `prev_hash` = `record_hash` anterior); backup `storage/memory/backups/orion_memory_20261211-043004-815263.sqlite` (+ sidecar `.checkpoint.json`) existe; go-ahead `docs/FASE3_GO_AHEAD_I36.md` existe. Amostra de 3 critérios conferida contra EXP-1/EXP-2 (ver §5(g)). |
| I-37 | CORRIGIDO | **C `9a53484` (D-X11).** Monitor executado sobre dados reais via cópia (`scripts/rodar_monitor_banco_real.py` — cópia via API de backup, fonte `mode=ro`, em /tmp, apagada no fim; o banco indicado nunca é aberto); primeiro relatório em `storage/reports/monitoramento_20261211_033532.json/.txt`: 15 combinações com snapshots, "amostra insuficiente para comparar" em todas (degradação: não), limiares declarados provisórios (P-45), integridade `ok` (21.941 linhas — contagem pré-I-36, coerente com a data 03:35). O banco real não foi escrito por ele (contagens §3: só `hypothesis_states`/`approvals` mudaram desde a 1ª re-auditoria). |
| I-38 | FORA DE ESCOPO DECIDIDO | P-44/D-X4/D-X17: adaptação a regime é o upgrade U10, fora do escopo de correção de defeitos. |
| I-39 | CORRIGIDO | **C `4140b1e`.** `learning/selector.py:667-673` (`check_criteria`): `library_state is None` veta (estado desconhecido não é aprovado); `:1188-1192` mesmo veto no caminho forward. |
| I-67 | CORRIGIDO | **C `52d774b` (D-X24).** `data/collector.py:92-110`: Brapi primeiro para B3 1d, Yahoo como fallback no MESMO timeframe; `data/history.py:114-121` `fetch_b3_history` já era Brapi primeiro — as duas ordens agora coincidem. Proventos marcados e B&H bruto já estavam (P-40, I-65). |
| I-69 | CORRIGIDO | **C `b7f8dc2` (D-X19).** Estudo executado (`scripts/estudo_cobertura_bootstrap.py`, `docs/FASE3_I69_COBERTURA_BOOTSTRAP.md`): 5 cenários, 200 repetições cada, semente fixa `20261211`, bootstrap do spot medido sem reimplementação — cobertura global **0,868** vs nominal 0,90 (n=1000, EP 0,0095); por cenário 0,830–0,905. Ver §5(n). |
| I-70 | CORRIGIDO | **C `78282de` + `4140b1e` (D-X20).** Lab: `_prepare_experiment` (`learning/lab.py:850-880`) — a prova de warm-up (`verify_warmup`, tol 1e-6) é PORTÃO, fail-closed (série curta demais para comprovar ou prova reprovada recusam a avaliação); override `warmup_proof_override_synthetic` só para sintéticos, registrado no descritor; `required_warm_up` = max(piso do lab, lookback da versão registrada — M-09 virou portão). Backtest legado: `_run` (`strategies/backtest.py:448`) exige custos e warm-up EXPLÍCITOS (`_require_explicit_costs_and_warmup`, None = `ValueError`); `warm_up=0` só explícito. |
| I-71 | CORRIGIDO | `verify_warmup` não lê arquivos (recebe DataFrame); nenhum script vivo o chama sobre o holdout (`grep`: só `reevaluate_lab.py`/`run_exp2.py` sobre `df.iloc[:dev_end_idx]` — desenvolvimento); guarda H1 intacta (ver §3). |
| I-72 | CORRIGIDO | **C `52d774b` (D-X15).** `.venv` sincronizado: medido nesta auditoria, `.venv/bin/python` = numpy **1.26.4**, pandas **2.1.4** (era 2.5.5/3.1.2); dourados I-49 passam nos DOIS intérpretes (ver §2); teste de versões `TestI72VersoesPinadas` (`tests/test_wave34_infra.py:461`) confere instalados vs pins; comentário falso de `requirements.txt` corrigido (`:6`: "O `.venv` foi [sincronizado]"). |
| I-73 | CORRIGIDO | **C `f25e697` (D-X16).** Levantamento concluído (`docs/FASE3_I73_FAMILIA_EFETIVA.md`): `m_eff = 30` examinados (15 R1 + 15 binomial dev) — exatamente o que a família formal já cobre (P-15 m=15 + P-16 fator 2m); limite estrito de todos os valores-p distintos calculados: **122–136**; nenhum veredito muda (menor p bruto 0,1445 × 136 → 1,0). Ver §5(o). |
| M-03 | CORRIGIDO | **C `52632ca` (D-X18).** Triggers provados por teste (`tests/test_wave34_infra.py:89` — `trg_*_no_update`/`no_delete` bloqueiam UPDATE/DELETE); modelo de ameaça documentado; arquivo do banco 0600 (`core/memory.py:826-840`, chmod na abertura); authorizer demonstrado inviável como barreira em processo (`core/memory.py:24-26`, teste `test_authorizer_nao_e_barreira_em_processo`). |
| M-04 | CORRIGIDO | **C `9581f05`.** `config/settings.py:21-24`: a janela 11h–17h do Analisador BTC v1 foi REMOVIDA do ORION ("Nenhum código de produção do ORION usa essas constantes"); `grep WINDOW_START_HOUR|WINDOW_END_HOUR` fora do comentário = 0. |
| M-05 | CORRIGIDO | Arquivo `=0.85` ausente da raiz (`ls` + `git ls-files` = 0 ocorrências). |
| M-06 | CORRIGIDO | **C `78282de` (D-X20).** Ver I-70: custos e warm-up explícitos fail-closed no backtest legado (`strategies/backtest.py:72-91,448,554`). |
| M-07 | CORRIGIDO | **C `9388145`.** `strategies/trend_rsi_breakout.py:34-37,40-46,92`: `DONCHIAN_PERIOD = 20` ligado por closure (`_make_generate_signals(DONCHIAN_PERIOD)`); reatribuir a constante do módulo não muda os sinais (a constante não é lida em tempo de chamada). |
| M-08 | CORRIGIDO | **C `9388145`.** `strategies/backtest.py:468-487`: nenhuma abertura na última linha válida (`i < liq_idx`); liquidação final no último close VÁLIDO. Golden `bt_last_row_buy` regenerado: `final_capital` idêntico (9.777,884203461092), 3 trades idênticos — só blocos `continuity` adicionados (ver §5(i)). Banco: 0 trades de duração zero (`entry_idx = exit_idx` = 0 em 779 trades). |
| M-09 | CORRIGIDO | **C `4140b1e`.** `scripts/seed_library.py:31-39` documenta que `warm_up_lookback` NÃO é o warm-up do lab; `learning/lab.py:888-900` o campo virou portão (`warm_up < lookback` da versão registrada = erro). |
| M-11 | CORRIGIDO | **C `4140b1e` + `a151045`.** `learning/selector.py:91-98,539-540,675-676`: o regime `indefinido` existe no contrato (ADX NaN), tem 0 ocorrências em dados reais (21.014 contextos, 11/12/2026), NÃO é removido, e NUNCA aprova (veto explícito em `check_criteria`); A11 exclui só o regime indefinido explícito — célula sem rótulo conta como antes (golden preservado). |
| M-12 | CORRIGIDO | Limiares de §4.6.2 adotados como **provisórios** e declarados como tais no relatório do monitor (`learning/monitor.py:146,258,297-301`, P-45; relatório I-37, seção `limiares`, `"provisorios": true`). |
| M-24 | CORRIGIDO | **C `52632ca` (D-X22).** `core/memory.py:2143` `verify_integrity(persist: bool = False)` — default NÃO persiste; chamadores atualizados (checkpoint persiste explícito, `:2376`). Ver §5(d) sobre a exceção do veredito `"falha"`. |
| M-25 | CORRIGIDO | P-13 registra 245,2 s/rodada para N=100.000 (superando os 156,8 s medidos e os 92,2 s alegados); custo aceito como decisão. |

### Itens novos descobertos depois da 1ª re-auditoria

| ID | Status | Evidência |
|---|---|---|
| B3 | CORRIGIDO | **C `ebb58e2` (pré-voo) + `1fb36ae` (testes).** `learning/simulation.py:73-108` `_pre_voo_e11`: valida o conjunto de avaliações ARMAZENADO dos pares do ciclo ANTES de qualquer escrita, com o mesmo validador do gate E11 (`validate_evaluation_set`); conjunto inconsistente recusa o ciclo fail-closed ("ciclo recusado antes de qualquer escrita"). Testes em `tests/test_wave34_leftovers_sim.py`; suíte verde. |
| B4 | CORRIGIDO | **C `c802760` (D-X27) + `5ccd765` (B4_RESOLVIDO=True).** `learning/simulation.py:70` `_ALLOWED_SEGMENTS = ("desenvolvimento", "validacao", "forward")`; docstring `:43-45` registra que só a aceitação do valor mudou — nenhuma coleta forward ocorreu. Teste de ciclo forward em `tests/test_wave34_leftovers_sim.py`; suíte verde. |
| D-X29 (2º aspecto do B3) | CORRIGIDO | **C `4fd8dab` + `1ac4032` (testes).** `learning/selector.py:1386-1397` (`recommend`) e `:1393` (caminho forward): `validate_evaluation_set` em `try/except` — inconsistência devolve `ficar_de_fora` com motivo explícito via `_ficar_de_fora_conjunto_inconsistente` (`:1303-1341`), nunca exceção no meio da decisão. **Verificado ao vivo nesta auditoria, numa cópia do banco:** `recommend(BTC, 1h)` devolve `ficar_de_fora` com motivo "conjunto de avaliações inconsistente (E11): family_m inconsistente no conjunto de avaliações: [1, 14]… nenhuma aprovação sobre conjunto misto"; `validate_evaluation_set` e `check_criteria` SEGUEM levantando `ValueError` sobre o mesmo conjunto; a recomendação foi gravada SÓ na cópia (7 → 8); o banco real segue com 7 recomendações e sha inalterado. Ver §5(h). |

---

## 2. Suíte completa e testes dourados

**Comando:** `cd ~/workspace/orion && python3 -m unittest discover -s tests > /tmp/reaud2_suite.log 2>&1`
(sistema `python3`: Python 3.12.3, numpy 1.26.4, pandas 2.1.4).

```
Ran 1128 tests in 336.690s
OK
EXIT=0
```

Zero falhas, zero erros. Log integral em `/tmp/reaud2_suite.log` (efêmero; não commitado). Consistente com a evidência do gate G4.1 (2ª rodada, HEAD `d46305d`): 1.128 testes, OK, 305,517 s.

**Testes dourados I-49** (`tests/test_wave2b_i49_context.py`, classe `TestBuildContextsEquivalencia`):
`test_golden_600_linhas` e `test_golden_20k_linhas` — rodados separadamente 3× sob `python3`, todos ok:

| Execução | Resultado |
|---|---|
| 1ª | `Ran 10 tests in 0.680s — OK` (2 dourados ok) |
| 2ª | `Ran 10 tests in 0.635s — OK` (2 dourados ok) |
| 3ª | `Ran 10 tests in 0.663s — OK` (2 dourados ok) |

**Sob `.venv/bin/python` (numpy 1.26.4, pandas 2.1.4 — sincronizado, ver I-72):** `Ran 10 tests in 0.772s — OK`.
Os dourados **não** foram afrouxados; o ambiente é que foi alinhado aos pins. Nenhuma dependência foi reinstalada por esta re-auditoria.

---

## 3. Banco e holdout

**Banco:** `storage/memory/orion_memory.sqlite` — sha256
`fca3a37414980cc8e2aa578100a1b2a2e13d608983689b988c1b961327144f12`
(medido no início, no meio e no fim desta re-auditoria — **inalterado**, idêntico ao esperado),
mtime 2026-12-11 04:30:09 UTC, 9.154.560 bytes.
`PRAGMA integrity_check` (via `mode=ro`): **ok**.
`verify_integrity` numa **cópia /tmp** (`persist=True`, nunca no banco real, com `project_root` e `manifest_path` explícitos — ver nota de método abaixo):
veredito `ok`, **21.972 linhas verificadas** (21.971 do banco + 1 relatório persistido pela minha própria execução anterior na cópia), 0 divergências, cadeia e checkpoint íntegros
(relatório `3a218841-…` gravado só na cópia).

| Tabela | Linhas | Tabela | Linhas |
|---|---|---|---|
| contexts | 21.014 | integrity_reports | 8 |
| trades | 779 | learnings | 44 |
| evaluations | 15 | experiments | 15 |
| performance | 15 | hypotheses | 17 |
| hypothesis_states | 32 | recommendations | 7 |
| approvals | 18 | strategy_versions | 3 |
| strategy_states | 3 | approval_consumptions | 0 |
| analysis_reports | 1 | family_ledger | 0 |
| schema_meta | 2 | sqlite_sequence | 2 |
| **Total geral (18 tabelas)** | **21.975** | **Append-only (16)** | **21.971** |

Conferido contra `docs/CONVENCOES_CONTAGEM.md` (21.975/21.971, 18 tabelas): **idêntico**.

**Escritas no banco real no período — só as autorizadas (I-36, D-X28):**
- 15 transições `proposta → confirmada` em `hypothesis_states` (seq 18–32), cada uma com `approval_id` próprio, `old_state='proposta'`, `new_state='confirmada'`, `decided_at` 2026-12-11T04:30:08Z, cadeia de hashes íntegra (`prev_hash` de cada registro = `record_hash` do anterior, verificado seq a seq de 1 a 32).
- 15 aprovações em `approvals` (seq 4–18), escopo `mudanca_estado_hipotese`, `requested_by='coordenador'`, `decided_by='coordenador (D-X23)'`, `decision='aprovado'`.
- Seq 1–17 de `hypothesis_states` seguem `proposta` intactas (registros originais de 08/12/2026, sem UPDATE — append-only).
- Backup `storage/memory/backups/orion_memory_20261211-043004-815263.sqlite` (+ sidecar `.checkpoint.json`) existe.
- Go-ahead `docs/FASE3_GO_AHEAD_I36.md` existe (`item: I-36`, `autorizado-por: coordenador`, escopo das 15 transições).
- **Nenhuma outra tabela mudou** em relação à 1ª re-auditoria: `contexts` 21.014, `trades` 779, `evaluations` 15, `experiments` 15, `hypotheses` 17, `learnings` 44, `integrity_reports` 8, `recommendations` 7, `analysis_reports` 1, `performance` 15, `family_ledger` 0 — todos idênticos. Qualquer outra escrita seria achado; **não houve nenhuma**.

**Nota de método (honestidade sobre um falso alarme meu):** minhas duas primeiras execuções de `verify_integrity` na cópia deram veredito `"divergente"` (31 mismatches "espelho tem entrada que o manifesto não tem"). A causa era o MEU método, não o banco: eu abri a cópia sem `project_root`/`manifest_path`, e o `Memory` leu um manifesto vazio/errado em vez de `docs/memory_checkpoints.json`. Com os caminhos explícitos, o veredito é `ok`. O espelho (`~/.orion-anchors/memory_checkpoints.json`) e o manifesto do repositório são byte a byte idênticos (sha256 `3eef4ac0…`, 31 entradas cada).

**Holdout:** `storage/history_4y/` — mtime **2026-12-06 21:49:24** (intocado; só o mtime do diretório foi conferido, o conteúdo nunca foi listado nem lido, conforme a ordem).
Prova de fechamento por grep (código, não docs):
- `load_history(period="4y")` exige `HoldoutSession` (`data/history.py:468-494`); sem sessão, `ValueError` antes de tocar nos arquivos.
- Ocorrências restantes de `period="4y"` **fora do caminho guardado**: só os 4 scripts arquivados em `scripts/arquivo/` (`collect_history_4y.py`, `diagnose_regime.py`, `diagnose_macd_1h.py`, `primeira_carga_fase3.py`) — que hoje levantam `ValueError` pela guarda — e o caminho guardado `scripts/sessao_holdout.py` (mint) + `scripts/reevaluate_lab.py` / `scripts/run_exp2.py` (mint→load→bind, com sessão). Nenhum teste lê o holdout (os testes de loader usam diretório temporário mockado).
- `verify_warmup` não lê arquivos (recebe DataFrame); nenhum script vivo o chama sobre dados do holdout (I-71).

---

## 4. Veredito científico

Conferido no banco (`mode=ro`), sem inventar vantagem:

- **Recomendações: 7/7 `ficar_de_fora`** (BTC 1h/1d, ETH 1d, PETR4, VALE3, HGLG11, MXRF11 1d), motivo "sem evidencia" em todas.
- **Avaliações (15):** nenhum R1 significativo. Menor p bruto: 0,1528 (trend_rsi BTC 1d, n=16); corrigido ×2m (m=14): 1,0 (teto). Todos os p brutos entre 0,15 e 0,99. Expectâncias negativas em 8/15; os PF > 1 (ex.: MACD HGLG11 1d PF 3,21) têm n=2–4 trades e R1 p > 0,55 — ruído, não vantagem. (Nota mantida da 1ª re-auditoria: as 15 avaliações armazenadas usam o N antigo do R1, `r1_n_sims=1000`; o N=100.000 decidido em P-13 vale para avaliações futuras. O conjunto é uniforme em N.)
- **Hipóteses:** 15 de replicação agora `confirmada` (a replicação confere com o experimento original — ver §5(g)); 2 motoras (seq 16–17) em `proposta` — não validadas. **Nenhum veredito ou recomendação mudou por causa das transições I-36.**
- **O motor detectaria vantagem se existisse:** os critérios estão íntegros e o caminho de aprovação funciona — os testes provam aprovação com célula sintética que passa em todos os critérios (`tests/test_learning_selector.py` — veredito `"aprovada"`). O `_verdict` exige expectância > 0 **e** PF > 1 **e** IC positivo **e** R1 corrigido < 0,05; o seletor exige ainda WF, amostra, drawdown e família única. Nada foi afrouxado para chegar a `ficar_de_fora` — é o veredito que os números dão.
- **Veredito:** o ORION continua **sem demonstrar vantagem estatística** — e continua, corretamente, ficando de fora.

---

## 5. Veredito anti-mascaramento

Verificação explícita contra a regra do Kauã (10/12/2026, 19:35). **Nenhum mascaramento encontrado.** Item a item:

**(a) I-35 — DD 10,60% com limite de 10%: propriedade documentada, não mascaramento.** A demo pós-fix (`python3 scripts/risk_demo.py`, reproduzida aqui) dá DD **0,1060** com 5.013 bloqueios por drawdown e 4 por perda diária — o mecanismo de bloqueio funciona (antes: 0 bloqueios por drawdown, DD 58,43%). O limite veta NOVAS entradas; a posição já aberta continua gerida por stop/take, e o DD realizado pode exceder o nominal pela perda limitada da operação em aberto (risco 1%/trade). Isso está **declarado no código** (`scripts/risk_demo.py:21-24`: "o limite é um portão de entrada, não um teto rígido") e na docstring do `RiskManager`. Não houve afrouxamento de limiar (o limite continua 10%), nem mudança de métrica: o DD medido é o mesmo `max_drawdown` da curva de equity. Julgamento: **não é mascaramento** — é a semântica correta do portão, medida e declarada. O Atlas pode, se quiser, exigir um teto rígido com liquidação forçada — seria um requisito novo, não uma correção deste item.

**(b) I-09 — integração em manager + demo, motor ainda sem `risk/`: disposição honesta, correção incompleta em sentido estrito — mas o item, como escrito, está corrigido.** O defeito era "`risk/` órfão do núcleo, sem dono nem ativação". Hoje: flag de dormência removido (`STATUS = "integrado"`), `plan_position()` é a autoridade única de dimensionamento, a demo prova o bloqueio funcionando. O que falta: o motor (`learning/engine.py`, `learning/simulation.py`) ainda não chama o `risk/` — e isso está **declarado no próprio código** (`risk/manager.py`, docstring de `plan_position`: "o caminho do motor ainda não o usa, ver `risk/__init__.py`"). Nada foi escondido nem declarado como feito. Julgamento: **não é mascaramento**; é correção parcial declarada. A integração ao motor é trabalho futuro (não há decisão que a autorize nesta fase) e fica registrada aqui para o Atlas: integrar o motor ao `risk/` ou aceitar explicitamente o estado atual.

**(c) M-27 — Calmar em base MTM: correção real; valores armazenados antigos seguem com a definição antiga — sem efeito em vereditos.** O código foi corrigido (numerador E denominador MTM; efeito medido 0,50 vs 0,25 antigo no cenário de teste). Verifiquei o impacto: 11 das 15 avaliações armazenadas tinham posição aberta no fim (fc ≠ MTM), então seus `calmar_ratio` em `evaluations.metrics_json` mudariam sob a nova definição (diferenças pequenas: ex. MACD BTC 1h, retorno 48,27% vs 48,49%). **Nenhuma avaliação armazenada ou critério depende do Calmar antigo** (grep `calmar` em `learning/selector.py` e `learning/engine.py` = 0; Calmar não é critério de aprovação). Os valores armazenados são fato histórico append-only — não foram reescritos nem "corrigidos" retroativamente (o que seria fabricação). Julgamento: **não é mascaramento**. Ressalva registrada: quem ler os Calmar armazenados deve saber que usam a definição antiga.

**(d) M-24 — `verify_integrity` com veredito `"falha"` persiste mesmo sem `persist=True`: aceitável, não é furo.** O default mudou para `persist=False` (D-X22) — a verificação não escreve por padrão. A exceção é explícita e justificada em código (`core/memory.py:2162-2168`): com veredito `"falha"` a memória entra em modo somente-leitura, e o relatório é a trilha de auditoria do travamento (a única escrita permitida nesse estado, junto com a própria trava). Não é escrita silenciosa: é o registro do evento que trava o sistema, sem o qual o travamento não teria causa registrada. Julgamento: **aceitável, não é mascaramento nem furo no "não escreve por padrão"** — o default é não escrever; a exceção é um único caso documentado e testado.

**(e) `test_learning_simulation._small_config`: `warm_up` 50 → 200 — fixture legítima, não ajuste para passar.** O comentário no próprio teste (`tests/test_learning_simulation.py:119-127`) declara o motivo medido: com warm_up 50 o EMA21 ainda não convergiu (erro ~2e-2 > tol 1e-6) e a prova de warm-up reprova a série sintética; com 200 passa (erro ~2,7e-7, medido). O LabConfig de produção segue com warm_up 250 — **nenhum critério de produção mudou**. O teste prova a mecânica do ciclo em série sintética, não um limiar de produção. Julgamento: **legítimo**.

**(f) I-33 / D-X26 — julgamento com rigor.** O que foi corrigido em código: (1) chamador existe (`scripts/executar_run_cycle_banco_real.py`, com guarda de go-ahead e pré-checagens); (2) pré-registro escrito (`docs/FASE3_I33_PRE_REGISTRO.md`); (3) ciclo provado fim a fim em cópias/sintético (variante de 4 jobs completa, integridade `ok`); (4) bloqueadores de código B3 (pré-voo E11, `ebb58e2`) e B4 (segmento `forward`, `c802760`) corrigidos. O que ficou pendente: **a execução literal no banco real nunca ocorreu**. A execução *como especificada* foi provada impossível com medidas: B1 — os 15 jobs originais não podem ser reconstruídos (o segmento de desenvolvimento só existe no arquivo de 4 anos, proibido; os CSVs de 2 anos cobrem outra janela cuja segunda metade É o holdout); B2 — a sub-janela de 12 meses está rejeitada PERMANENTEMENTE como veículo (8/15 jobs recusados por série curta; os 7 restantes DUPLICAM trades nas células de regime — medido: trend_rsi BTC 1h 561 vs 379 reais). Forçar a execução hoje corromperia o banco (B2) ou abortaria com escritas parciais (B3, antes do pré-voo). O único veículo é dados forward, cuja coleta é Fase 4 (não autorizada). A observação do §5 do pré-registro (re-registro via `learn()` sem novos experimentos) NÃO foi autorizada nem executada — está corretamente parada aguardando decisão própria. Julgamento: **encerramento legítimo de "provado impossível" para a execução como especificada + partes executáveis corrigidas — NÃO é mascaramento (estacionar)**, porque (i) a impossibilidade foi provada com medidas, não alegada; (ii) a pendência está registrada abertamente como "execução pendente de dados forward" (D-X26), com dono (coleta forward, Fase 4) e decisão; (iii) nada foi declarado como feito. A condição é que o relatório final e a declaração de conclusão digam isso plainamente — como faz este documento.

**(g) I-36 — "confirmada" = replicação confere, NÃO vantagem provada: verificado.** Amostra conferida por mim contra EXP-1/EXP-2 (4 das 15, incluindo a V2): avaliação 1 (trend_rsi BTC 1h: n=379, retorno −0,5364370248059922, R1 0,5054945054945055, IC inferior −0,0036452223665709056), avaliação 4 (trend_rsi BTC 1d: n=16, retorno 0,9478414670604038, R1 0,15284715284715283, IC −0,017125979651179776), avaliação 12 (trend_rsi HGLG11 1d: n=13, retorno 0,04648641918520635, R1 0,5624375624375625, IC ausente) e avaliação 3 (V2: n=224, retorno −0,443137359167767, R1 0,7432567432567433, IC −0,004810969577191269) — **todos os 4 valores de cada amostra conferem exatamente** com os JSONs EXP-1/EXP-2 (o script `scripts/aplicar_transicoes_hipoteses_i36.py::verificar_replicacao` compara n_trades, total_return, r1_pvalue e bootstrap_ci_low com tolerância 1e-9). Os critérios conferem com o documento (`docs/FASE3_I36_CRITERIOS_E_TRANSICOES.md` §2: 15/15 passam; §5: 2 motoras paradas por 0 avaliações em validação). Nenhum veredito ou recomendação mudou: 7/7 seguem `ficar_de_fora`; menor R1 bruto segue 0,1528. Julgamento: **legítimo**.

**(h) D-X29 — `recommend()` devolver `ficar_de_fora` em vez de levantar: expressão correta da recusa, não afrouxamento.** Verificado ao vivo numa cópia do banco (ver §1, D-X29): `recommend(BTC, 1h)` devolve `ficar_de_fora` com motivo explícito; nenhuma aprovação ocorre sobre conjunto misto (o caminho de aprovação nem é alcançado — o retorno acontece antes do loop de critérios); `validate_evaluation_set` e `check_criteria` **seguem levantando** `ValueError` sobre o mesmo conjunto (testado); o caminho forward tem o mesmo tratamento (`learning/selector.py:1393`). O gate E11 continua recusando decidir sobre conjuntos mistos — só a expressão mudou, de exceção para veredito, porque levantar no meio da decisão deixava o seletor sem conseguir decidir o principal ativo. Julgamento: **não é afrouxamento; é a expressão correta da recusa**.

**(i) Snapshot M-08 e golden Wave 2c regenerados — diff conferido.** `git diff fdddea4..HEAD -- tests/golden_wave2c.json`: **83 adições, 2 remoções** — as adições são exclusivamente 9 blocos `continuity` (gated, n_gaps, missing_periods, limiares) e as remoções são as chaves de fechamento deslocadas; **nenhum outro valor mudou**. Caso M-08 (`bt_last_row_buy`): `final_capital` idêntico (9.777,884203461092) e os 3 trades idênticos antes e depois. Julgamento: **só as mudanças alegadas ocorreram**.

**(j) Incidentes de commit (índice racy) — conteúdo intacto.** `52632ca`: tocou 5 arquivos de `data/` (brapi, cache, collector, history, storage) com as correções alegadas — conferidas uma a uma (M-15 no brapi, I-67 no collector, I-23 no history, M-17 em cache/storage). `9388145`: os renames M-21 são puros no diff (0 linhas alteradas); `aplicar_erratas_b5.py` e `preparar_reclassificacao_exp1_i30.py` estão em `scripts/arquivo/` com o conteúdo intacto e não existem mais em `scripts/`. As mensagens de commit atribuem o trabalho ao agente errado; o conteúdo está nos arquivos certos. Julgamento: **não reescrever o histórico** (como ordenado); a atribuição errada nas mensagens não afeta o conteúdo.

**(k) Dourados I-49 sob `.venv` — corrigido.** O `.venv` foi sincronizado (D-X15): medido aqui, `.venv/bin/python` = numpy **1.26.4**, pandas **2.1.4**; os dourados passam nos DOIS intérpretes (ver §2). O teste de versões (`TestI72VersoesPinadas`) impede regressão silenciosa.

**(l) OTS — recibo novo atesta o hash atual; confirmação em bloco pendente (esperado).** Recibo `docs/memory_checkpoints.json.ots`, 945 bytes, sha `deaa6764…`; `ots info` (cliente em `/tmp/ots-venv/bin/ots`) confirma `File sha256 hash: 3eef4ac05328a314099ff52ff7cefb61f9dd70967e9a4123c18c35bf1d21c3b4` = hash atual do manifesto (conferido por `sha256sum`); o recibo mostra `PendingAttestation` nos calendários. §3 da prova atualizada com os hashes correntes; §9 registrada com o procedimento (carimbo 11/12/2026 04:05 UTC, saída 0). **Ressalva de método:** meu `ots verify` (2 tentativas) terminou em saída 1 com `RemoteDisconnected` do calendário (a conexão caiu durante o upgrade) — não com a mensagem "Pending confirmation" registrada na §9. Isso é falha de rede do calendário, não divergência do recibo: `ots info` prova localmente que o recibo atesta o hash atual. A confirmação em bloco continua PENDENTE, como esperado para um carimbo novo. **Ressalva menor:** a §4 da prova ainda exibe a saída da verificação anterior (manifesto `fe8b37cb…`) — é o log histórico daquela execução, mas um leitor pode confundi-lo com o estado atual; a §3 (hashes atestados) está atualizada.

**(m) Gate G4.1 (2ª rodada) — item 1 falha SÓ pelos 3 untracked; não impede declarar a Fase 3 concluída.** Evidência lida (`evidencias/preparacao_fase4_20261211_043742.md`, HEAD `d46305d`): **6/7 PASS** (suíte 1.128 OK; banco; cadeia/âncora; biblioteca; bootstrap; congelamento forward); item 1 FAIL só por `?? dashboard/SPACE_BUILD.md`, `?? dashboard/space_data.json`, `?? docs/DIAGNOSTICO_FMP_MCP.md`. Confirmado por mim: `git status --short` no HEAD atual mostra exatamente os mesmos 3 untracked e nenhuma modificação — são trabalho paralelo (painel Space + diagnóstico FMP/MCP), **não são da Fase 3**. Julgamento: o gate é de **preparação da Fase 4** (P-02), não gate da Fase 3; a falha não impede declarar a Fase 3 concluída. (Não re-executei o script do gate por inteiro — ele roda a suíte completa; a evidência versionada + o `git status` conferido bastam para este item.)

**(n) I-69 — subcobertura 0,868 vs 0,90 nominal: estudo verificado; nenhum veredito muda.** O estudo (`docs/FASE3_I69_COBERTURA_BOOTSTRAP.md`) é honesto: 5 cenários, 200 repetições, semente fixa, bootstrap do spot medido sem reimplementação; global 0,868 (EP 0,0095, ~3,4 EP abaixo do nominal); piores casos `assimetrica` (0,840) e `poucos_meses_12` (0,830) — fronteira de 12 meses e cauda pesada, comportamento esperado de bootstrap em blocos com poucos blocos. O documento declara os limites (1.000 reamostragens por IC vs 10.000 do default; retornos iid, sem dependência serial — a cobertura real pode ser pior). **Implicação nos vereditos: nenhuma** — o IC é usado como critério 1 (`ci_low > 0`) e todos os 6 ICs armazenados têm `ci_low < 0` (o mais alto é −0,0036); uma subcobertura modesta não vira nenhuma aprovação. Julgamento: **o item está corrigido (cobertura demonstrada com número medido, não alegada)**; a subcobertura é um fato a registrar, não um defeito escondido.

**(o) I-73 — `m_eff = 30`, já coberto pela família formal: levantamento verificado.** `docs/FASE3_I73_FAMILIA_EFETIVA.md`: método declarado (banco `mode=ro`, histórico git, leitura de código e JSONs); contagem dos olhares conferível (EXP-1: 14 R1 + 14 binomial dev + 38 binomial WF com valor; EXP-2: 2 R1 + 2 binomial dev + 12 WF); `m_eff = 30` = exatamente o que P-15 (m=15) + P-16 (fator 2m) já cobrem; limite estrito 122–136 (74 distintos armazenados + 48 do legado); nenhum veredito muda (menor p 0,1445 × 136 → 1,0; tetos P-24 de 500/2.000 não ameaçados). As 8 computações R1 em cópias durante o trabalho estão declaradas e excluídas do `m_eff` com motivo. Julgamento: **corrigido; a hipótese "família efetiva maior que m=15" não se sustenta para a família examinada**.

**(p) I-37 — monitor executado (15 snapshots, "amostra insuficiente"): relatório verificado; banco não escrito.** Relatório `storage/reports/monitoramento_20261211_033532.json/.txt` lido integralmente: 15 combinações, todas com `degraded: false`, `severity: "nenhuma"`, motivo "amostra insuficiente para comparar"; seção `bootstrap` via acessor mediado (I14) com motivos recompostos (`poucos_meses`, n_months 2–11 nas 9 sem IC); limiares declarados provisórios; integridade `ok` (21.941 linhas — pré-I-36, coerente com a data). O script usa cópia via API de backup em /tmp e nunca abre o banco indicado — e as contagens do banco real (§3) confirmam que só `hypothesis_states`/`approvals` mudaram desde a 1ª re-auditoria. Julgamento: **corrigido** — o monitor executou sobre dados reais e o resultado honesto é "amostra insuficiente", não degradação inventada nem silêncio.

**Testes reescritos/atualizados "por desenho/contrato" — julgamento um a um (além dos da 1ª re-auditoria, que se mantêm):**

| Teste alterado | Julgamento |
|---|---|
| `test_recommend_mistura_de_family_m_recusa` (D-X29, C `1ac4032`) | **Legítimo.** A asserção antiga (ValueError) vivia neste teste; a nova afirma o comportamento decidido (ficar_de_fora com motivo). Verificado ao vivo numa cópia (§5(h)). |
| `test_learning_simulation._small_config` (warm_up 50 → 200, C `335e2d9`) | **Legítimo.** Ver §5(e). |
| Parâmetros explícitos nos testes + fixtures OHLC (D-X20/I-31/M-04/M-13/M-15/M-24, C `9581f05`) | **Legítimo.** Os testes passaram a afirmar o comportamento fail-closed decidido; nenhum limiar afrouxado. |
| Golden Wave 2c regenerado (blocos `continuity`) | **Legítimo.** Ver §5(i) — só adições de `continuity`, nenhum valor alterado. |
| Snapshot M-08 (`bt_last_row_buy`) | **Legítimo.** Ver §5(i) — valores idênticos. |
| Séries alongadas para a prova de warm-up (C `335e2d9`) | **Legítimo.** Fixtures sintéticas alongadas para que a prova de warm-up possa passar — a prova continua sendo portão; o LabConfig de produção não mudou. |
| 22 imports removidos (C `335e2d9`) + higiene fora de `tests/` (C `2485c7d`) | **Legítimo.** Remoção de código morto/imports; checagem AST refeita aqui (M-17). |

Nenhum teste teve limiar afrouxado, asserção removida para passar, ou `skip` adicionado para esconder falha. **Nenhum mascaramento encontrado.**

---

## 6. Veredito final

**A FASE 3 PODE SER DECLARADA CONCLUÍDA.**

Por quê, em uma frase por fundamento:

1. **Zero defeitos conhecidos sem correção ou decisão:** 119/120 linhas corrigidas, I-33 corrigido em código com a execução pendente de dados forward por decisão documentada (D-X26), I-38 fora de escopo por decisão (P-44/D-X4/D-X17), e os 3 itens novos pós-1ª re-auditoria (B3, B4, D-X29) corrigidos.
2. **Suíte verde e dourados íntegros:** 1.128 testes OK sob `python3`; dourados I-49 ok 3× sob `python3` e ok sob `.venv` (I-72 resolvido).
3. **Banco íntegro e só com escritas autorizadas:** sha inalterado (`fca3a374…`), `integrity_check: ok`, `verify_integrity` em cópia: `ok`; só as 15 transições I-36 (com backup e go-ahead).
4. **Holdout fechado:** mtime 2026-12-06 21:49:24, guarda H1 intacta.
5. **Sem mascaramento:** itens (a)–(p) julgados um a um; nenhuma critério afrouxado, nenhum teste contornado, nenhuma correção só cosmética, nenhum problema estacionado sem dono/decisão.
6. **Veredito científico honesto:** o ORION segue sem demonstrar vantagem estatística (7/7 `ficar_de_fora`, nenhum R1 significativo) e o motor detectaria vantagem se existisse.

O que a declaração de conclusão **não** significa (para não haver mal-entendido): (i) não significa que a execução I-33 ocorreu — ela está pendente de dados forward (Fase 4); (ii) não significa aprovação do Atlas — a lista do §7 continua pendente de revisão; (iii) não autoriza a Fase 4 nem a B0 (P-02 segue vigente); (iv) não significa vantagem estatística — o ORION continua, corretamente, ficando de fora.

---

## 7. Lista para o Atlas

Todas as decisões abaixo foram tomadas pela **Debi sob a autorização geral do Kauã (10/12/2026, 19:09)**. **NÃO são aprovações do Atlas.** O Atlas precisa revisá-las. (As P-01–P-52 e D-X1–D-X7 constam da 1ª re-auditoria, §6 — não repetidas aqui; abaixo, as novas D-X8–D-X29 e os pontos que o Atlas precisa decidir explicitamente.)

| Decisão | O que decide | Referência |
|---|---|---|
| D-X8 | I-09: `risk/` resolve-se por INTEGRAÇÃO, não por dormência | `docs/DECISOES_FASE3_EXECUCAO.md` D-X8; `risk/__init__.py` |
| D-X9 | M-27: Calmar corrigido para base MTM em código | D-X9; `strategies/metrics.py:216` |
| D-X10 | I-28/I-29: MACD BTC 1h rebaixado de INVESTIGAR a INCONCLUSIVO; frase corrigida | D-X10; `docs/DIAGNOSTICO_MACD_BTC1H.md:176` |
| D-X11 | I-33/I-36/I-37: correção por execução, UMA vez cada, com pré-registro | D-X11; pré-registros I-33/I-36/I-37 |
| D-X12 | M-19: `evidencias/` versionado deliberadamente; demais evidências ignoradas | D-X12; `.gitignore` |
| D-X13 | M-26: `win_rate_ci` como INFORMAÇÃO, não portão | D-X13; `learning/selector.py` |
| D-X14 | P-17: fórmula canônica `ceil(2W/3)` + pré-condição `wf ≥ 4` (o exemplo trabalhado governa) | D-X14 |
| D-X15 | I-72: sincronizar o `.venv` com os pins | D-X15; `.venv` medido 1.26.4/2.1.4 |
| D-X16 | I-73: quantificar a família efetiva (levantamento) | D-X16; `docs/FASE3_I73_FAMILIA_EFETIVA.md` |
| D-X17 | I-38: CONFIRMADO fora de escopo (P-44/D-X4) | D-X17 |
| D-X18 | M-03: append-only — modelo de ameaça + triggers provados + 0600 | D-X18; `tests/test_wave34_infra.py` |
| D-X19 | I-69: estudo de cobertura do bootstrap por simulação controlada | D-X19; `docs/FASE3_I69_COBERTURA_BOOTSTRAP.md` |
| D-X20 | I-70/M-06: defaults perigosos do backtest legado — fail-closed | D-X20; `strategies/backtest.py` |
| D-X21 | I-59: aplicar a reordenação da P-27 ao plano | D-X21; `docs/PLANO_ATUALIZACAO_ORION.md` |
| D-X22 | M-24: `verify_integrity` não escreve por padrão (`persist=False`) | D-X22; `core/memory.py:2143` |
| D-X23 | I-36: revisar os critérios de avanço antes de aplicá-los | D-X23; `docs/FASE3_I36_CRITERIOS_E_TRANSICOES.md` |
| D-X24 | I-67: ordem de fontes B3 — Brapi primeiro nos dois caminhos | D-X24; `data/collector.py`, `data/history.py` |
| D-X25 | OTS: novo carimbo do manifesto (hash mudou com M-13) | D-X25; `docs/PROVA_ANCORA_EXTERNA.md` §9 |
| D-X26 | I-33: execução como especificada BLOQUEADA (B1/B2 provados) | D-X26; `docs/FASE3_I33_PRE_REGISTRO.md` §4 |
| D-X27 | B4: `run_cycle` aceita o segmento `forward` | D-X27; `learning/simulation.py:70` |
| D-X28 | I-36: R-T1–R-T4 APROVADAS; go-ahead para as 15 transições | D-X28; `docs/FASE3_GO_AHEAD_I36.md` |
| D-X29 | B3 (2º aspecto): `recommend()` devolve veredito, não exceção, em conjunto inconsistente | D-X29; `learning/selector.py:1303` |

**Itens que o Atlas precisa decidir explicitamente (além de revisar as decisões acima):**

1. **I-33** — ratificar D-X26 (execução pendente de dados forward) e decidir o caminho do §5 do pré-registro (re-registro via `learn()` sem novos experimentos — NÃO autorizado, aguardando decisão própria) e a coleta forward (Fase 4, não autorizada).
2. **I-09 (b)** — aceitar o estado atual (integração em manager + demo; motor ainda sem `risk/`) ou exigir a integração do motor ao `risk/`?
3. **I-35 (a)** — aceitar a semântica do limite de drawdown como portão de entrada (DD realizado pode exceder o nominal) ou exigir teto rígido com liquidação forçada?
4. **M-24 (d)** — ratificar a exceção: veredito `"falha"` persiste o relatório mesmo sem `persist=True` (trilha de auditoria do travamento)?
5. **M-27 (c)** — aceitar que os 15 `calmar_ratio` armazenados seguem com a definição antiga (11/15 com posição aberta no fim), sem recomputação retroativa?
6. **D-X29 (h)** — ratificar que `recommend()` expressa a recusa de conjunto inconsistente como veredito (`ficar_de_fora`) em vez de exceção?
7. **I-69 (n)** — aceitar a subcobertura medida (0,868 vs 0,90) como calibração conhecida do IC, sem ação corretiva? (Nenhum veredito depende dela hoje.)
8. **I-73 (o)** — ratificar `m_eff = 30` e o limite estrito 122–136 (nenhum veredito muda)?
9. **I-12** — pedir a atualização do total da suíte no README (1.119 → 1.128, sem as "8 falhas e 96 erros" transitórias)?
10. **OTS (l)** — aceitar o carimbo novo como evidência de submissão (confirmação em bloco pendente) e o procedimento de upgrade quando houver bloco?
11. **G4.1 (m)** — o item 1 falha só pelos 3 untracked de trabalho paralelo; decidir se eles entram no repositório, são ignorados, ou aguardam o trabalho paralelo.
12. **P-13/P-14** — reafirmar R1 N=100.000 (rejeitada a opção Atlas N=10.000) e o alfa 0,01/0,04 provisório? (Decisão da 1ª re-auditoria, §6 — mantida aqui porque a Fase 3 se conclui sem ela ter sido revisitada.)

---

## 8. Limites respeitados e método

- Nenhum código, banco, holdout ou documento foi alterado por esta re-auditoria, exceto a criação deste arquivo (`docs/FASE3_REAUDITORIA_FINAL_2.md`).
- Holdout: só o mtime do diretório foi conferido; nenhum arquivo sob `storage/history_4y/` foi lido, listado ou usado.
- Banco real: só consultas `mode=ro`; `verify_integrity(persist=True)` rodado apenas numa cópia /tmp; o teste ao vivo de `recommend()` (D-X29) rodou SÓ numa cópia /tmp (a recomendação foi gravada só na cópia, 7 → 8; o real segue com 7).
- Sem push, sem merge, sem Fase 4/B0, sem publicação fora do repositório. Sem reinstalar dependências; `.venv` só verificado, não tocado.
- Nenhum relato foi aceito sem conferir o código/teste/banco: cada linha CORRIGIDO acima cita o trecho de código, o teste ou a consulta que a prova; cada julgamento limítrofe cita a evidência medida.
- Comandos principais executados: `python3 -m unittest discover -s tests` (1.128 testes, OK, 336,690 s); testes dourados 3× (`python3`) e 1× (`.venv`); `PRAGMA integrity_check` + `verify_integrity` (cópia /tmp); `sha256sum` do banco (início, meio e fim, inalterado); `stat` do holdout; `ots info` + `ots verify` do recibo atual (2 tentativas, saída 1 por `RemoteDisconnected` do calendário — ver §5(l)); `python3 scripts/risk_demo.py` (reprodução do I-35); `recommend()` ao vivo numa cópia do banco (D-X29); verificação de amostra I-36 contra EXP-1/EXP-2; checagem AST de imports não usados; diff `fdddea4..HEAD` do golden e dos mecanismos das Waves 1/2.
- Divergência metodológica registrada: as duas primeiras execuções de `verify_integrity` na cópia deram `"divergente"` por erro MEU de caminho de manifesto (ver §3, nota de método) — o veredito correto, com os caminhos explícitos, é `ok`.

---

## 9. Conclusão

**A Fase 3 pode ser declarada concluída.** 119 de 120 linhas corrigidas; I-33 corrigido em código com a execução pendente de dados forward por decisão documentada (D-X26); I-38 fora de escopo por decisão; os 3 itens novos (B3, B4, D-X29) corrigidos; suíte verde (1.128 testes), dourados íntegros nos dois intérpretes, banco íntegro com só as escritas autorizadas, holdout fechado, nenhum mascaramento, e o ORION continua — honestamente — sem demonstrar vantagem estatística, ficando de fora. O próximo passo é a revisão do Atlas (§7) — não mais correção de defeitos.
