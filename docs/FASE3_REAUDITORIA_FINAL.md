# Fase 3 — Re-auditoria final (independente)

**Auditor:** Debi (re-auditoria final, sem alteração de código, banco, holdout ou documentos — exceto este arquivo).
**Branch:** `fase3-etapa1`. **HEAD auditado:** `edf4653` ("Wave 2c (leftover I-06/I-68)").
**Data da re-auditoria:** 11/12/2026.
**Documentos-base lidos:** `docs/FASE3_INVENTARIO_CONSOLIDADO.md` (120 linhas),
`docs/DECISOES_FASE3_EXECUCAO.md` (P-01–P-52, D-X1–D-X7, esclarecimento P-35, regra anti-mascaramento),
`docs/AUDITORIA_CONSOLIDACAO_ORION.md` (112 problemas),
`docs/DIAGNOSTICO_ATUALIZACAO_ORION.md` (63 problemas).
**Ambiente canônico:** `python3` do sistema (Python 3.12.3, numpy 1.26.4, pandas 2.1.4 — pinados em `requirements.txt`).
Toda a verificação de suíte rodou sob ele. O `.venv/` está desalinhado (numpy 2.5.5, pandas 3.1.2) — ver I-72.

## Resumo executivo

| | |
|---|---|
| Linhas do inventário | 120 |
| **CORRIGIDO** | **72** |
| **NÃO CORRIGIDO** | **47** |
| **FORA DE ESCOPO DECIDIDO** | **1** (I-38, P-44/D-X4) |
| Suíte completa (`python3 -m unittest discover -s tests`) | **988 testes, OK, 254,063 s, EXIT=0** |
| Testes dourados I-49 (2 testes, 3× sob `python3`) | **ok nas 3 execuções** |
| Testes dourados sob `.venv` | **2 falhas** (SHA diverge — ponto flutuante, última casa) |
| Banco | íntegro (`integrity_check: ok`); só escritas autorizadas |
| Holdout `storage/history_4y/` | **intocado** (mtime 2026-12-06 21:49:24) |
| Mascaramento | **nenhum encontrado** (ver §5) — com 2 disposições limítrofes para o Atlas ratificar (I-09, M-27) |
| Veredito científico | ORION **continua sem demonstrar vantagem estatística**; motor íntegro e capaz de detectar vantagem se existisse |

## Veredito: A FASE 3 NÃO PODE SER DECLARADA CONCLUÍDA

Wave 1: 16/16 corrigidos. Wave 2: 46/50 corrigidos. **Wave 3: 2/18. Wave 4: 8/36.**
Faltam 47 linhas não corrigidas (incluindo 1 bloqueador novo da auditoria? Não — B-10 foi corrigido;
o bloqueador restante é nenhum: todos os bloqueadores das Waves 1–2 estão corrigidos; os pendentes são
23 importantes e 24 menores, entre eles itens com evidência fresca de defeito ativo — I-35, o limite de
drawdown segue neutralizado na demo, reproduzido nesta re-auditoria: DD 58,43% com limite de 10%).
A autorização geral do Kauã (10/12/2026, 19:09) era "resolver TODOS os defeitos […] e só responder quando
não houver nenhum defeito conhecido". Há 47 defeitos conhecidos não corrigidos. O trabalho das Waves 3 e 4
não foi executado. **A Fase 3 não está concluída.**

O que ESTÁ concluído e pode ser declarado: Waves 1 e 2 (bloqueadores e importantes do núcleo estatístico),
com suíte verde, banco íntegro, holdout fechado e sem mascaramento detectado.

---

## 1. Tabela-mestre das 120 linhas

Convenção de evidência: `C <hash>` = commit que prova a correção; `código:` = trecho verificado no HEAD;
`banco:` = consulta `mode=ro` ao banco real. "NÃO CORRIGIDO" inclui os casos parciais (a parcialidade está na nota).

### Wave 1 — Bloqueadores e Etapa 1 (16 linhas)

| ID | Status | Evidência |
|---|---|---|
| B-01 | CORRIGIDO | Código: `learning/engine.py:213` `_verdict` exige IC positivo **E** R1 corrigido < 0,05; sem `or 0`. Banco: erratas seq 29–42 com `errata_de:` (14/14), relatório consolidado `beb6cd36` em `analysis_reports` seq 1. |
| B-02 | CORRIGIDO | Código: guarda em `data/history.py:468` (`_require_holdout_session`, recusa sem sessão); fluxo mint→load→bind em `scripts/reevaluate_lab.py:163`, `scripts/run_exp2.py:315`; 4 scripts arquivados em `scripts/arquivo/` com README "NÃO EXECUTAR"; `tests/test_learning_lab.py` sem nenhuma ocorrência de `4y`; `tests/test_h1_guard.py` verde (suíte OK). |
| B-03 | CORRIGIDO | Código: `learning/lab.py:230` `_descriptor` com `r1_n_sims`, `r1_seed_base`, `bootstrap_n_resamples`, `bootstrap_seed`, `wf_train_size`, `wf_test_size`, `family_m` (C `c1843be`). |
| B-04 | CORRIGIDO | Código: `learning/selector.py:96` `WF_MIN_WINDOWS = 4` + `wf_min_approvals` = `ceil(2W/3)` (14→10); testes `tests/test_learning_selector.py:624,648` (C `30e69e5`). Ressalva: o texto da P-17 escreve `max(4, ceil(2W/3))`, mas o exemplo trabalhado da própria decisão ("3/4 em W=4") e o código usam `ceil(2W/3)` com a pré-condição separada — o código segue o exemplo, não a fórmula ambígua. |
| B-05 | CORRIGIDO | Código: `strategies/r1.py:63` `DEFAULT_N_SIMS = 100000`; `learning/lab.py:526,604` usa o default (C `d3593e2`, P-13/P-14). |
| B-06 | CORRIGIDO | Código: tabela `family_ledger` criada (`core/memory.py:497`); regra R-FAM documentada em `learning/lab.py:40` (m=14 histórico, m=15 futuro); `family_m_vigente` em `learning/lab.py:542` (C `90c5595`). Banco: `family_ledger` 0 linhas (nenhum evento novo registrado — correto, nenhuma decisão nova de família ocorreu). |
| B-07 | CORRIGIDO | Código: `check_criteria_forward` (`learning/selector.py:885`), `decision_code` + `rejection_criteria` (`:959-978`), acessor `verdict_of` (`:984`) (C `30e69e5` + `33ebad9`). |
| B-08 | CORRIGIDO | Documental: C `d103966` aplica as 10 substituições G1–G9 (Atlas auditor, NÃO VERIFICADO preservado); `grep -c 'veredito do Luffy' = 0` nos arquivos do gate. |
| B-09 | CORRIGIDO | Infraestrutura criada em C `4e69417`: `storage/forward/{coinbase,brapi,yahoo}/`, `docs/FREEZE_FORWARD_v1.json` (gerado só da tabela publicada, sem ler manifestos), scripts de pacote + gate G4.1. Ressalva: a Fase 4 em si segue NÃO AUTORIZADA (P-02) — corrigido aqui é a *base*, não a fase. |
| B-11 | CORRIGIDO | Código: `core/memory.py:993-1013` (`timedelta64_to_iso`, `-0.0`→`0.0`); 8 testes em `tests/test_core_fase3_n1_n2.py` (C `10c2516`). |
| B-12 | CORRIGIDO | Código: `Memory.correct_learning` (`core/memory.py:1412`) — append de novo registro com vínculo; testes em `tests/test_core_wave2a_memory.py:373` (C `3cc3bfc`); mecanismo exercido pelas 14 erratas (banco, seq 29–42). |
| I13 | CORRIGIDO | Código: `bootstrap_eval_detailed` com causas tipadas (`learning/adapters.py:247-303`); `lab.py:425` delega e levanta erro de entrada (C `d353461`). |
| I15 | CORRIGIDO | Código: sem `or 0` em `learning/engine.py` (C `d353461`). |
| PF-None | CORRIGIDO | Código: `_verdict` — PF `None` sozinho nunca é vantagem; exige IC positivo + R1 (C `d353461`). |
| EVO-1 | CORRIGIDO | Código: `learning/evolution.py:136` `propose_from_learnings` só propõe com confiança `media`/`alta` **e** evidência positiva (`_has_positive_evidence`); `baixa` ignorada (C `09b2b02`). |
| EVO-ERRATA | CORRIGIDO | Código: `learning/evolution.py:155-164` pula aprendizados corrigidos por errata (`superseded_learning_ids`) e os próprios registros de errata; testes em C `33ebad9`/`9fad0eb`. |

### Wave 2 — Importantes (50 linhas)

| ID | Status | Evidência |
|---|---|---|
| PF-3 | CORRIGIDO | Código: `strategies/metrics.py:98` `profit_factor_from_pnls` — definição canônica única (PnL em moeda; `None` sem trades; `inf` sem perdas); usada por engine, selector e metrics (C `abe7fbc`). |
| SEL-PF | CORRIGIDO | Código: `_regime_stats` usa a função canônica (C `5e37c45` + `33ebad9`); divergência 1,28 vs 1,12 eliminada na origem (soma de `return_net` trocada por PnL em moeda). |
| I14 (monitor) | NÃO CORRIGIDO | Nenhuma implementação do acessor mediado (P-32): `grep bootstrap learning/monitor.py` = 0 ocorrências; nenhuma menção a P-32 em código. A decisão existe (P-32, opção (c)), a implementação não. |
| EVO-2 | CORRIGIDO | Código: `learning/evolution.py:160` verifica amostra por regime/global nos trades antes de propor e cita o IC descritivamente (C `33ebad9`, P-33). |
| I-19 | CORRIGIDO | Testes: `tests/test_forward_fronteira.py` (BORDA/fronteira), `tests/test_pacote.py` (M13/truncamento), `tests/test_b5_regressao.py` (B5) (C `1c9bee8`). |
| I-22 | CORRIGIDO | Atestação regenerada (C `bd5c239`); carimbo OTS do manifesto atual em §8 de `docs/PROVA_ANCORA_EXTERNA.md` (C `e3e268f`); recibo `docs/memory_checkpoints.json.ots` contém o hash do manifesto atual (`fe8b37cb…`, conferido byte a byte nesta re-auditoria); `ots verify` rodado aqui: 2 calendários com transação Bitcoin aguardando 6 confirmações, 2 pendentes — carimbo real, confirmação em curso (esperado para carimbo recém-criado). |
| I-03 | CORRIGIDO | Código: `learning/monitor.py:72` — sem avaliação não há snapshot; gravação recusada com `ValueError` (C `472bd28`). |
| I-06 | CORRIGIDO | C `c025e7e` + `edf4653`: `_fmt`/`verdict`/`_jsonable`/`_now` unificados em `reports/format.py` e `core/timeutil.py`; cópias removidas de `reevaluate_lab.py`/`run_exp2.py`; equivalência provada em `tests/test_wave2c_i06_i68_leftover.py`. Ressalva: resta **1 cópia** de `_now()` em `learning/simulation.py:61`, coberta por teste de equivalência (`tests/test_wave2c_higiene.py:158`). |
| I-07 | CORRIGIDO | `data/stooq.py` removido; `coinbase.fetch_price`, `schemas.empty_df`, `storage.list_stored`, `Memory.append_integrity_report`, `RiskManager.stop_price/take_price` removidos (C `c025e7e`; `grep fetch_price data/` = 0). |
| I-09 | NÃO CORRIGIDO | `risk/__init__.py:52` declara `DORMANT = True` / `STATUS = "dormente"` com justificativa e condições de ativação (C `c025e7e`). Julgamento: declarar dormente **não integra nem ativa** o módulo — continua órfão, sem dono e sem ativação. É disposição documentada, não correção da causa raiz. Cabe ao Atlas ratificar a dormência como resolução ou exigir integração/remoção. |
| I-10 | CORRIGIDO | Código: `learning/lab.py:1017` `r1_eval` em `try/except` com `r1_error` registrado no resumo; experimento não aborta (C `b852649`). |
| I-13 | CORRIGIDO | Doc: `docs/RELATORIO_FASE3.md:238,256` — MACD ETH 1d WF **1/3** (era 2/3), conferido contra o banco (C `ff0f996`, P-51(a)). |
| I-14 (RESPOSTA) | CORRIGIDO | Doc: B5/B5b citam `plano §3.3` (ex.: `docs/RESPOSTA_ATLAS_ETAPA3.md:89,103,129`); zero ocorrências de "B5 … §3.1"; as 8 ocorrências restantes de "plano §3.1" são referências legítimas a itens da §3.1 (A7-1, FAM-1, SEL-1…) (C `ff0f996`, P-51). |
| I-15 | CORRIGIDO | Doc: `docs/RESPOSTA_ATLAS_ETAPA3.md:994` — 25 valores somando 779 (era 26/781); soma conferida nesta re-auditoria: 779 (C `ff0f996`). |
| I-16 | CORRIGIDO | Doc: `docs/RESPOSTA_ATLAS_ETAPA3.md:1138` — nota de perda com prova de busca exaustiva (1 único commit do arquivo, `104bc33`; sem stash/branch alternativo); conteúdo **não reconstruído** (C `ff0f996`). Enquadramento legítimo de "provado impossível" pela regra anti-mascaramento. |
| I-17 | CORRIGIDO | Doc: `docs/RESPOSTA_ATLAS_ETAPA3.md:1917,2236` — 17 ocorrências (era "11"), contagem verificada por grep (13 × §6.1 + 4 × §6.2) (C `ff0f996`). |
| I-20 | CORRIGIDO | Código: `strategies/trend_rsi.py:37-41` e `trend_rsi_breakout.py`/`macd.py` — volume zero → WAIT/quarentena (BUY e SELL); manifesto registra `quarantine` (`data/history.py:334`) (C `6645857` + `d2be878` + `bb7bc3c`, P-39). |
| I-21 | CORRIGIDO | Código: `data_manifest` ecoado no `result_summary` (`learning/lab.py:1171-1177`: `manifest_sha256`, símbolo, fonte, timeframe, proventos, linhas, `data_manifest` completo) e persistido via `experiments.result_summary_json` (C `6645857` + `bdb4222`, T1). |
| I-24 | CORRIGIDO | Código: `core/memory.py:2005` `verify_integrity` com veredito tri-estado — `ok` só com zero divergências; `divergente` (recuperável, checkpoint recusa rodar); `falha` (modo somente-leitura) (C `3cc3bfc`). |
| I-25 | CORRIGIDO | Código: `guard_experimento` impõe `require()` sem exceção em `learning/lab.py:757` (C `54618bb`, P-11). |
| I-26 | CORRIGIDO | Backup+restore exercidos de verdade em cópias /tmp (hashes e contagens na evidência do commit); nunca sobre o banco vivo (C `3cc3bfc`). |
| I-30 | CORRIGIDO | Banco: aprendizado seq 44 ("Reclassificação I-30 — EXP-1 original: exploratória…", criado 2026-12-11T00:57:28Z, `evidence_refs` com `auditoria:I-30` + 15 `experiment_id`s). **Ressalva grave:** `docs/FASE3_I30_PREPARACAO.md:3` ainda declara "PREPARADO, NÃO EXECUTADO" — o documento contradiz o banco. A execução não foi registrada no documento. |
| I-40 | CORRIGIDO | Código: linha de regime com `bootstrap_ci_low: None` explícito, nunca o global herdado (`learning/selector.py:466-470`); IC/R1/WF/drawdown não herdados (C `33ebad9`, SEL-MIX). |
| I-41 | CORRIGIDO | Código: `recommend_sort_key` explícita — CI desc, PF desc, desempate léxico (`learning/selector.py:1008`) (C `33ebad9`, M12). |
| I-42 | CORRIGIDO | Código: `_guard_no_binomial` recusa células com valor-p binomial (`learning/selector.py:148-160`); binomial só como métrica complementar (C `abe7fbc`, P-26). |
| I-43 | CORRIGIDO | Código: `wf_arithmetic_by_market` / `rows_needed_for_windows` por mercado (BTC 1h 2,00 anos; 1d cripto 48,0; 1d B3 69,6) (C `d3593e2`, WF-1). |
| I-44 | CORRIGIDO | Código: piso global 5 em `classify_evidence` (`learning/lab.py`); global n<5 = `insuficiente`, fail-closed, sem gravar; células gated pelo global (`learning/engine.py:394,458`) (C `b852649` + `d2be878`, P-28/P-30/P-31/P-35). |
| I-45 | CORRIGIDO | Código: `learning/sensitivity.py` — `run_cost_sensitivity` (base, ×1,5, zero) por mercado (C `6326a4a`, COST-1/U03). |
| I-46 | CORRIGIDO | Código: `data/collector.py:10` — fallback nunca troca timeframe em silêncio (fail-closed, salvo pedido explícito registrado); testes `TestCollectorQ2` (C `ff374d7`, Q2). |
| I-47 | CORRIGIDO | `requirements.txt` com pins exatos (`pandas==2.1.4`, `numpy==1.26.4`, `requests==2.31.0`, `streamlit==1.68.0`, `plotly==7.2.0`) (C `fae3595`). Ressalva: o comentário do arquivo diz que "os testes rodam" no `.venv` — falso no ambiente canônico (ver I-72). |
| I-48 | CORRIGIDO | 74 arquivos de teste, 988 testes, todos os módulos com testes (core 34, data 33, indicators 33, strategies 41, learning 21, risk 9, reports 10, dashboard 2, config 10 arquivos que os mencionam); suíte verde (C `abe85b1` e Waves 2a–2c). |
| I-49 | CORRIGIDO | Código: `record_contexts` com lookup indexado, `build_contexts` vetorizado, `_freeze_value` com caminho rápido (C `3cc3bfc` + `ecd58e1`); goldens idênticos (ver §2). Medido nesta re-auditoria (20k linhas, sintético): `build_contexts` 0,37 s; `record_contexts` 2,00 s (1ª vez) / 0,40 s (dedup) — o gargalo de 8,3 s não existe mais. Ressalva: `fetch_all` residual permanece em `monitor.py`, `selector.py` e `simulation.py` (fora do gargalo medido). |
| I-50 | CORRIGIDO | 5 índices novos em `core/memory.py`; banco: `idx_approvals_scope_decision`, `idx_contexts_symbol_timeframe_version_asof`, `idx_family_ledger_window_seq`, `idx_hypothesis_states_hypothesis_seq`, `idx_strategy_states_name_version_seq` (C `3cc3bfc`). |
| I-51 | CORRIGIDO | `backtest._run` 158→61 linhas (`_Position`, `_summarize`); `check_criteria_forward` 282→62 linhas (`_criterios_aprovacao_forward`, `_criterios_reprovacao_forward`); equivalência por golden pré-refatoração (`tests/golden_wave2c.json`) (C `abe85b1` + `c025e7e`). |
| I-52 | CORRIGIDO | Código: `_prepare_experiment` recusa tamanhos WF fora do par congelado sem `wf_override_synthetic=True` (`learning/lab.py:794-815`); override registrado no descritor e no resumo (C `bdb4222` + `99e6ff2`, D-X6). |
| I-53 | CORRIGIDO | Código: `wf_min_approvals` com `ceil(2W/3)` (14→10); testes `tests/test_learning_selector.py:624,648` (C `9fad0eb`, P-17). |
| I-54 | CORRIGIDO | Código: `require_walkforward_windows` fail-closed (`data/history.py:420`) — recusa série curta com os números medidos; mínimo nunca afrouxado (C `6645857`, E4). |
| I-55 | CORRIGIDO | Código: A6 por mercado (`learning/sensitivity.py:12-17,76-78`) — cripto 0,1%/lado + 5 bps; B3/FIIs 0,05%/lado + 10 bps; estresse ×1,5 por mercado, nunca os números literais de cripto em B3 (C `6326a4a`, E5/P-19). |
| I-56 | CORRIGIDO | Código: A11 conjuntivo (`learning/selector.py:780`) — "um regime só não aprova", sem válvula de escape (C `30e69e5`, E6/P-19). |
| I-57 | CORRIGIDO | Código: R3 com `n_months ≥ 12` (`FWD_MIN_MONTHS = 12`) e R4 sobre blocos avaliados (`FWD_MIN_BLOCKS_EVALUATED = 3`, bloco < 5 trades = "sem avaliação") (`learning/selector.py:112-120`) (C `30e69e5`, E7/P-19). |
| I-59 | NÃO CORRIGIDO | A decisão P-27 (COST-1/A6 antes de SEL-2; DH-F4.5 no portão de entrada da fase B) foi registrada mas **não aplicada ao plano**: `docs/PLANO_ATUALIZACAO_ORION.md:87` (SEL-2) continua antes de `:89` (COST-1) na tabela-mestre; nenhum commit 8abc76f..edf4653 reordena o plano (só P-05 e G-LUFFY o tocam). Nota: o caminho vivo desta ordenação é a Fase 4 (não autorizada, P-02) — o que não dispensa aplicar a reordenação documental decidida; fica para o Atlas decidir se a reordenação do plano Fase 4 é trabalho desta fase ou da Fase 4. |
| I-60 | CORRIGIDO | Código: `validate_evaluation_set` (`learning/lab.py:652`) — N único no conjunto, `family_m` único, conferência contra o livro-razão com `window_id`; mistura de Ns recusa decisão (C `90c5595` + `33ebad9`, E11/P-23). |
| I-61 | CORRIGIDO | Código: Holm no lab — `holm_adjusted_pvalues` (`learning/lab.py:494`), `r1_pvalue_holm` no `result_summary`; estendido aos 28 valores-p em `reevaluate_lab.py` (C `90c5595` + `34775fb`, P-25). |
| I-62 | CORRIGIDO | Testes distinguem `== 6` de `>= 6` (`tests/test_learning_selector.py`, C `9fad0eb`). |
| I-63 | CORRIGIDO | Testes `TestCollectorQ2` em `tests/test_data_collector.py:62-112` — fallback com timeframe divergente falha fechado (C `ff374d7`). |
| I-64 | CORRIGIDO | Regressão 1d com oráculo: fixture diária sintética, TrendRSI 12 trades/0,52837, MACD 7/−0,19350, 3 janelas WF (`tests/test_learning_lab_wave2a.py:342`) (C `b852649`). |
| I-65 | CORRIGIDO | Código: A10 com benchmark **bruto** declarado (`learning/selector.py:766`) — "a estratégia líquida precisa bater o B&H diluído bruto" (C `30e69e5`, E17/P-19). |
| I-66 | CORRIGIDO | Código: A4 = 0,2%/trade (`A4_MIN_EXPECTANCY = 0.002`, `learning/lab.py:402`) com `a4_passou` no `result_summary` e no retorno de `run_experiment` (C `b852649`, P-29). |
| I-68 | NÃO CORRIGIDO | Parcial: P-51 corrigiu RELATORIO_FASE3/RESPOSTA (C `ff0f996`); desenho técnico corrigido em C `edf4653` (refs a `append_integrity_report`). **Persistem contradições documento × código/banco:** `docs/FASE3_I30_PREPARACAO.md:3` ("NÃO EXECUTADO") vs. aprendizado seq 44 no banco (executado 11/12 00:57:28Z); `docs/CONVENCOES_CONTAGEM.md` com instantâneo defasado (21.943/21.939 vs. 21.945/21.941 medidos hoje — ver M-01); README desatualizado (ver I-12). |
| E9 | CORRIGIDO | Código: A2 contra meses esparsos — `FWD_MAX_MONTHS_SPAN = 15` (12 meses em no máximo 15) (`learning/selector.py:112`) (P-19). |

### Wave 3 — Menores (18 linhas)

| ID | Status | Evidência |
|---|---|---|
| PF-inf | CORRIGIDO | Código: PF `inf` só passa no critério 2 com n ≥ 30 e registro explícito (`MIN_TRADES_PF_INF = 30`, `learning/selector.py:101,535-548,691-700`) (C `30e69e5`, P-19). |
| NMONTHS | NÃO CORRIGIDO | `strategies/bootstrap.py:11` docstring diz "12 meses completos" e o código conta meses distintos com ≥ 1 trade (`n_months = len(month_names)`); a divergência docstring × código persiste. |
| M-01 | CORRIGIDO | `docs/CONVENCOES_CONTAGEM.md` declara a convenção (18 tabelas; total 21.943 / append-only 21.939; `coverage` no manifesto delta). **Ressalva:** o instantâneo está defasado — o banco hoje tem 21.945 totais / 21.941 append-only (learnings 44, `integrity_reports` 8); a regra do próprio documento ("recontar a cada checkpoint") não foi cumprida após as escritas seq 43–44; o gate G4.1 item 3 (`scripts/verificar_preparacao_fase4.py:178-195`) falha com a divergência atual. |
| M-02 | NÃO CORRIGIDO | `core/memory.py:838-841` — sem fcntl, `_acquire_shared_lock` retorna silenciosamente (guarda inexistente); o comentário (`:755`) registra a limitação, não a corrige. (No Linux atual o fcntl existe; o defeito morde em Windows.) |
| M-10 | NÃO CORRIGIDO | `learning/selector.py:527-530` — motivo único "expectancia <= 0 ou limite inferior do bootstrap <= 0": não distingue "bootstrap ausente" de "IC ≤ 0". |
| M-13 | NÃO CORRIGIDO | Parcial: `publication_commit` existe no espelho (`~/.orion-anchors/memory_checkpoints.json`, 31 ocorrências) e é conferido por `scripts/verificar_ancora.py`, mas o manifesto do repositório (`docs/memory_checkpoints.json`) continua sem o campo e a duplicação manifesto × espelho persiste. |
| M-14 | NÃO CORRIGIDO | `core/memory.py:916-925` `clear_read_only` — a docstring declara que "não há registro automático desta ação dentro do banco". Sem registro, como exigido. |
| M-15 | NÃO CORRIGIDO | `data/brapi.py:53` — `params["token"] = token` (token segue na query string). |
| M-16 | NÃO CORRIGIDO | `core/contracts.py:302` `_freeze_value` não tem ramo para `set` — um `set` cai no `return value` sem congelar. |
| M-17 | NÃO CORRIGIDO | Parcial: higiene removeu alguns imports, mas restam não usados (checagem AST nesta re-auditoria): `core/contracts.py:23` (`field`), `core/library.py:26` (`authorize`), `core/memory.py:68` (`Costs`), `data/cache.py:9` e `data/storage.py:8` (`Path`), `indicators/momentum.py:7` (`np`), `scripts/risk_demo.py:29` (`evaluate_strategy`), `docs/v2.1/scripts/sim_dependencia.py:18` (`sys`), `scripts/arquivo/*.py` (`pd`, `subprocess`). (Re-exports de `__init__.py` não contados — são intencionais.) |
| M-18 | NÃO CORRIGIDO | `core/memory.py:743` — `Path.home() / ".orion-anchors"` (caminho absoluto) persiste; `scripts/arquivo/collect_history_4y.py:39` idem (arquivado). |
| M-19 | NÃO CORRIGIDO | Parcial: `.gitignore` agora cobre `*.sqlite` e `*.log` (C `4e69417`), mas `evidencias/` continua sem regra própria — e a decisão F4-BASE **versiona** `evidencias/` de forward deliberadamente, invertendo o sentido do defeito sem decisão que o cubra. |
| M-20 | NÃO CORRIGIDO | `grep FrozenDict learning/engine.py` = 0 ocorrências. |
| M-21 | NÃO CORRIGIDO | Parcial: 4 scripts arquivados em `scripts/arquivo/` (C `34775fb`), mas 2 one-shots executados seguem commitados em `scripts/`: `aplicar_erratas_b5.py` e `preparar_reclassificacao_exp1_i30.py`. |
| M-22 | NÃO CORRIGIDO | 7 ocorrências de `time.sleep` permanecem em `tests/test_core_backup_concurrent.py` e `tests/test_core_restore_concurrent.py`. |
| M-23 | NÃO CORRIGIDO | `grep -rn unilateral strategies/r1.py` = 0 ocorrências — a docstring do R1 continua sem dizer "unilateral". |
| M-26 | NÃO CORRIGIDO | `win_rate_ci` (Wilson) é calculado e ecoado (`strategies/walkforward.py:192`, `learning/adapters.py:150`), mas continua sem leitura por seletor/motor (`grep win_rate_ci learning/selector.py learning/engine.py` = 0). |
| M-27 | NÃO CORRIGIDO | A mistura persiste no cálculo (`strategies/metrics.py:214` `calmar_ratio` — numerador pós-liquidação, denominador MTM); a docstring a declara como "convenção documentada a pedido do Atlas" com efeito medido ~0,15%. Julgamento: documentar a mistura não a corrige; se o Atlas aceita a convenção, o item fecha por decisão dele — não por correção. |

### Wave 4 — Novos da auditoria (36 linhas)

| ID | Status | Evidência |
|---|---|---|
| B-10 | CORRIGIDO | Código: `restore()` verifica o backup ANTES de qualquer cópia (passo 0, somente-leitura, contra o checkpoint do sidecar) e recusa backup corrompido sem tocar no vivo; rollback ao suspeito se a cópia falhar (C `3cc3bfc`, D-X5 — puxado para a frente da Wave 2). |
| I-04 | NÃO CORRIGIDO | `core/__init__.py:1-10` continua com docstring falsa/desatualizada ("os demais módulos […] são Fases 3+ e não existem ainda", "o módulo `risk` NÃO é integrado") — os módulos existem há fases. |
| I-05 | NÃO CORRIGIDO | `learning/adapters.py:116-133` `periods_per_year_for` — universo hardcoded (BTC 1h; BTC/ETH 1d; B3/FIIs 1d); qualquer outro par levanta `ValueError` (ETH 1h, M1 rejeitados). |
| I-08 | CORRIGIDO | `dashboard/app.py` + 7 páginas (`dashboard/pages/2_Mercado.py` … `8_Sobre.py`) existem e funcionam (C `4af852c`, Central de Controle Visual — fora da Fase 3). |
| I-11 | CORRIGIDO | `reports/` agora tem 5 chamadores (`learning/monitor.py`, `scripts/walkforward_report.py`, `reevaluate.py`, `reevaluate_lab.py`, `run_exp2.py`) e teste próprio (`tests/test_reports_cycle.py`). |
| I-12 | NÃO CORRIGIDO | `README.md` (127 linhas) desatualizado: estrutura marcada "(futuro)" para módulos que existem (`core/`, `data/`, `indicators/`, `strategies/`, `risk/`, `dashboard/`, `reports/`); contagem de testes "68 no total" (a suíte tem 988); "Como rodar" manda criar `.venv` + `pip install` (contradiz o ambiente canônico `python3` do sistema); objetivo segue "80%/90% de precisão" (objetivo atual: vantagem estatística sustentável). |
| I-18 | CORRIGIDO | 96 arquivos em `docs/` versionados (`git ls-files docs/ | wc -l` = 96); único untracked é `docs/DIAGNOSTICO_FMP_MCP.md`, fora do escopo da auditoria (C `4af852c`). |
| I-23 | NÃO CORRIGIDO | Parcial: o manifesto grava `data_sha256` do CSV na escrita (`data/history.py:332`), mas **nenhuma carga verifica o hash** (`grep data_sha256` fora da escrita = 0 ocorrências; `load_history` não confere). |
| I-27 | NÃO CORRIGIDO | O relatório legado `scripts/reevaluate.py` segue existindo e usando o caminho legado (`evaluate_strategy`, `walk_forward` com default `warm_up=0` em `strategies/backtest.py:297,361`); nenhuma reconciliação com o relatório do lab foi feita; a divergência do MACD não foi resolvida. |
| I-28 | NÃO CORRIGIDO | A fragilidade está documentada (`docs/DIAGNOSTICO_MACD_BTC1H.md:161` — PF 134,50 "artefato de 2 perdas mínimas"), mas o veredito INVESTIGAR continua apoiado na mesma janela única (`docs/REAVALIACAO_LAB_4Y.md:66,90`); nenhuma reavaliação com mais janelas foi feita — e não pode ser sem holdout/forward (não autorizados). Sem dono/decisão. |
| I-29 | NÃO CORRIGIDO | A frase contestada permanece no resumo do diagnóstico (`docs/DIAGNOSTICO_MACD_BTC1H.md:29,62` — "perdeu menos"); a ressalva por trade existe no corpo ("quando perde, perde mais"), mas a afirmação do resumo não foi corrigida. |
| I-31 | NÃO CORRIGIDO | `grep -i gap strategies/backtest.py learning/lab.py` = 0 — o backtest continua sem verificar continuidade temporal (gaps) nem candles incompletos. |
| I-32 | NÃO CORRIGIDO | `indicators/volume.py:13-20` — `volume_sma` é média simples incluindo os volumes zero; `volume_ratio` segue distorcido por eles. (Mitigação parcial: `trend_rsi.py` bloqueia sinais sobre volume zero — o indicador em si não foi corrigido.) |
| I-33 | NÃO CORRIGIDO | `run_cycle` não tem chamador fora de `learning/simulation.py` e dos testes (`grep run_cycle` = 0 em `scripts/`); a evolução (Nível 2) nunca executou no banco real; o banco não tem nenhuma hipótese de origem do motor (as 17 são da replicação Fase 2 + 2 motoras). Executá-la é operação, não correção de código — exige decisão; sem dono. |
| I-35 | NÃO CORRIGIDO | **Evidência fresca desta re-auditoria:** `python3 scripts/risk_demo.py` (11/12/2026) reproduz o defeito — "com RiskManager": DD **0,5843 (58,43%)** com limite de 10%; entradas bloqueadas só por `daily_loss` (11). Causa raiz: `position_size()` (`risk/manager.py:133`) não consulta o bloqueio por drawdown (`_blocked_drawdown`/`allow_new_trade`); nenhum chamador fora de `manager.py` consulta `allow_new_trade`/`.blocked` — o bloqueio por drawdown é código morto na prática. |
| I-36 | NÃO CORRIGIDO | Banco: as 17 hipóteses seguem em estado `proposta` desde 08/12/2026 (`hypothesis_states` seq 1–17, `new_state='proposta'`); nenhuma avançou; critérios inexequíveis não revisados. |
| I-37 | NÃO CORRIGIDO | O monitor existe em código (`check_degradation`, `learning/monitor.py:206`), mas nunca executou sobre dados reais: nenhum relatório de monitoramento em `storage/reports/`; nenhum script/cron o chama. |
| I-38 | FORA DE ESCOPO DECIDIDO | Adaptação a regime é o upgrade U10 — P-44: "U10 é upgrade, fora do escopo de correção de defeitos"; D-X4: upgrades como itens independentes estão fora desta ordem. Não é defeito corrigível nesta fase; volta quando (e se) o estudo for autorizado. |
| I-39 | NÃO CORRIGIDO | `learning/selector.py:1074` (forward) e `check_criteria` (`:124`) só vetam `state == "REPROVADA"`; estado desconhecido (`None`) segue para os critérios e pode ser aprovado. |
| I-67 | NÃO CORRIGIDO | Parcial: proventos agora marcados (`PROVENTOS_*`, manifesto `comparability`, P-40) e B&H bruto declarado (A10, I-65). **Mas a ordem de fontes segue invertida:** `data/collector.py:92` usa Yahoo primária → Brapi fallback; `data/history.py:107` `fetch_b3_history` usa Brapi primeiro → Yahoo fallback. |
| I-69 | NÃO CORRIGIDO | Nenhum estudo de cobertura do bootstrap por simulação controlada foi implementado; a auditoria registra a hipótese testada (S4) sem falha catastrófica, mas a cobertura do IC de 90% continua não demonstrada para o spot. |
| I-70 | NÃO CORRIGIDO | `grep verify_warmup/required_warm_up learning/lab.py strategies/backtest.py` = 0 — a prova de warm-up não é portão em nenhuma avaliação; `warm_up=0` segue como default do backtest legado. |
| I-71 | CORRIGIDO | Via H1: a guarda em `data/history.py:468` bloqueia qualquer carga `period="4y"` sem sessão — o segundo toque no holdout não pode mais ocorrer; `verify_warmup` não lê arquivos (recebe DataFrame) e nenhum script vivo o chama sobre dados do holdout. |
| I-72 | NÃO CORRIGIDO | Achado registrado por ordem desta tarefa (não corrigir): `.venv` desalinhado — numpy 2.5.5 / pandas 3.1.2 medidos aqui, contra os pins `numpy==1.26.4` / `pandas==2.1.4` do ambiente canônico; os 2 testes dourados I-49 falham SÓ sob o `.venv` (ver §2). Sem lockfile; HEAD atual ≠ commit registrado nas avaliações antigas (as 15 avaliações do banco registram N=1000 e `git_commit` da época). |
| I-73 | NÃO CORRIGIDO | Hipótese não quantificada; nenhum levantamento de olhares exploratórios foi feito; o livro-razão (U17) registra só os eventos formais. Sem dono/decisão. |
| M-03 | NÃO CORRIGIDO | Triggers `trg_*_no_update`/`no_delete` existem (`core/memory.py:787-793`), mas o append-only continua valendo só contra SQL — acesso direto ao arquivo não tem barreira. Limitação estrutural, sem correção aplicada. |
| M-04 | NÃO CORRIGIDO | `config/settings.py:23-24` — `WINDOW_START_HOUR = 11`, `WINDOW_END_HOUR = 17` (janela do Analisador BTC v1) seguem carregados. |
| M-05 | CORRIGIDO | Arquivo `=0.85` ausente da raiz do repositório (`ls` + `git ls-files` = 0 ocorrências; nunca foi versionado — removido fora do git, sem commit que o registre). |
| M-06 | NÃO CORRIGIDO | `strategies/backtest.py:297,361` — `run_backtest`/`_run` mantêm defaults `fee_pct=0.0`, `slippage_bps=0.0` (custo zero silencioso para quem chama o backtest direto; o lab usa `LabConfig` com custos, mas a armadilha persiste). |
| M-07 | NÃO CORRIGIDO | `strategies/trend_rsi_breakout.py:30,33` — `DONCHIAN_PERIOD = 20` como default de parâmetro de `generate_signals`; qualquer chamador pode passar outro valor ou reatribuir a constante — mutável fora da biblioteca. |
| M-08 | NÃO CORRIGIDO | Caso-limite segue possível no código: BUY na última linha abre posição liquidada no mesmo close (`strategies/backtest.py:330-355`); 0 ocorrências medidas (auditoria), nenhuma guarda adicionada. |
| M-09 | NÃO CORRIGIDO | `warm_up_lookback` segue decorativo: `scripts/seed_library.py:68,88,112` fixa 21/26 enquanto o warm-up real é 200/250. |
| M-11 | NÃO CORRIGIDO | Terceiro regime (`indefinido`) segue definido (`learning/selector.py:87`) e sem ocorrência em dados reais; nenhuma decisão de remoção ou tratamento. |
| M-12 | CORRIGIDO | Limiares de §4.6.2 adotados como **provisórios** e declarados como tais no relatório do monitor (`learning/monitor.py:146,258,297-301`, P-45, C `472bd28`). |
| M-24 | NÃO CORRIGIDO | `verify_integrity(persist=True)` segue o default (`core/memory.py:2005`) — a verificação escreve o relatório no banco que verifica. Documentado como intencional ("única escrita permitida em modo somente-leitura"), não alterado. O procedimento desta re-auditoria usou cópia /tmp para `persist=True` e `mode=ro` no banco real. |
| M-25 | CORRIGIDO | Divergência de medição resolvida por nova medição autoritativa: P-13 registra **245,2 s/rodada** para N=100.000 (superando os 156,8 s medidos e os 92,2 s alegados); custo aceito como decisão. |

### Divergências desta re-auditoria em relação ao status declarado no inventário

1. **PF-inf** — o inventário (HEAD `8abc76f`) o listava "A CORRIGIR na Wave 3"; foi corrigido depois, em Wave 1 (C `30e69e5`). Não é discordância de mérito, é avanço posterior.
2. **I-30** — o commit de preparação (`7f03b47`) diz "PREPARADO, NÃO EXECUTADO", mas o banco tem a seq 44 executada (11/12 00:57:28Z). O documento de preparação não foi atualizado após a execução — discordo do documento, não do banco.
3. **I-09** — o inventário o listava "A CORRIGIR na Wave 2"; a "correção" aplicada foi declarar o módulo dormente. Discordo de que isso seja correção da causa raiz (ver tabela).
4. **M-01** — o inventário o listava "A CORRIGIR na Wave 3"; a convenção foi declarada (corrigido), mas o instantâneo está defasado em +2 linhas e o gate G4.1 item 3 diverge hoje.
5. **I-59** — a decisão P-27 existe, mas a reordenação não foi aplicada ao plano. O inventário não declarava status diferente; registro a pendência aqui.
6. **I-72** — o inventário o listava "A CORRIGIDO" em parte? Não — "A CORRIGIR na Wave 4". Confirmo pendente; a correção foi expressamente proibida nesta tarefa.

---

## 2. Suíte completa e testes dourados

**Comando:** `cd ~/workspace/orion && python3 -m unittest discover -s tests > /tmp/reauditoria_suite.log 2>&1`
(sistema `python3`: Python 3.12.3, numpy 1.26.4, pandas 2.1.4).

```
Ran 988 tests in 254.063s
OK
EXIT=0
```

Zero falhas, zero erros, zero skips reportados. Log integral em `/tmp/reauditoria_suite.log` (efêmero; não commitado).

**Testes dourados I-49** (`tests/test_wave2b_i49_context.py`, classe `TestBuildContextsEquivalencia`):
`test_golden_600_linhas` e `test_golden_20k_linhas` — rodados separadamente 3× sob `python3`:

| Execução | Resultado |
|---|---|
| 1ª | módulo: `Ran 10 tests in 0.997s — OK` (2 dourados ok) |
| 2ª | módulo: `Ran 10 tests in 0.878s — OK` (2 dourados ok) |
| 3ª | módulo: `Ran 10 tests in 0.842s — OK` (2 dourados ok) |

**Sob `.venv/bin/python` (numpy 2.5.5, pandas 3.1.2):** `Ran 10 tests — FAILED (failures=2)`.
Exemplo (`test_golden_600_linhas`): `AssertionError: '20d4f4b9…' != '5f4c25cf…'` — o SHA do contexto
diverge por diferença de ponto flutuante na última casa, exatamente o mecanismo já provado pelo coordenador.
O teste dourado **não** foi afrouxado; o ambiente é que está desalinhado (I-72). Nenhuma dependência foi
reinstalada por esta re-auditoria, conforme a ordem.

**Medição de desempenho I-49** (sintético, 20k linhas, `python3`): `build_contexts` 0,37 s;
`record_contexts` 2,00 s (1ª vez) / 0,40 s (dedup indexado). Gargalo de 8,3 s eliminado.

---

## 3. Banco e holdout

**Banco:** `storage/memory/orion_memory.sqlite` — sha256
`13a5a257e134d2c9737b4026c1065b06c487d320574ac27c73fc07a2f44c49ec`
(medido no início e no fim desta re-auditoria — **inalterado**),
mtime 2026-12-11 01:36:38 UTC, 9.138.176 bytes.
`PRAGMA integrity_check` (via `mode=ro`): **ok**.
`verify_integrity` numa **cópia /tmp** (`persist=True`, nunca no banco real):
veredito `ok`, 21.942 linhas verificadas, 0 divergências, cadeia e checkpoint íntegros
(relatório `b735010c-…` gravado só na cópia).

| Tabela | Linhas | Tabela | Linhas |
|---|---|---|---|
| contexts | 21.014 | integrity_reports | 8 |
| trades | 779 | learnings | 44 |
| evaluations | 15 | experiments | 15 |
| performance | 15 | hypotheses | 17 |
| hypothesis_states | 17 | recommendations | 7 |
| approvals | 3 | strategy_versions | 3 |
| strategy_states | 3 | approval_consumptions | 0 |
| analysis_reports | 1 | family_ledger | 0 |
| schema_meta | 2 | sqlite_sequence | 2 |
| **Total geral (18 tabelas)** | **21.945** | **Append-only (16)** | **21.941** |

**Escritas no banco real no período — só as autorizadas:**
- Erratas B5, seq 29–42 (14 registros, cada um com `errata_de:<learning_id>` + análise consolidada);
  originais seq 4, 5, 6, 10–16, 23, 25, 26, 28 **intactos** (amostra conferida: seq 4/5/6/26/28 mantêm o
  texto original "com evidência de vantagem" — a correção vive nos novos registros, nunca em UPDATE).
- H1, seq 43 ("Exceção das cargas passadas", P-38 opção A).
- I-30, seq 44 (reclassificação da EXP-1, criada 2026-12-11T00:57:28Z).
- `integrity_reports` seq 8 (`fac58afc-…`, 2026-12-11T01:36:38Z, veredito `ok`, 0 mismatches) — relatório da
  verificação do checkpoint `2ab07f8c`.
- `analysis_reports` seq 1 (`beb6cd36-…`, relatório consolidado das erratas B5, `symbol="CONSOLIDADO"`, P-52).
- DDL: tabela `family_ledger` (0 linhas) + coluna `evidence_class` em `learnings` (migração P-30).
  Observação: `evidence_class` está **NULL nas 44 linhas** do banco real — nenhum `learn()` executou no
  banco real após a migração (esperado: nenhuma nova rodada de aprendizado ocorreu).
- Checkpoint `2ab07f8c-e301-4200-bd33-38aebab1416f` presente em `docs/memory_checkpoints.json`
  (4 ocorrências) e em `storage/memory/checkpoint_state.json` (`stage: "commit_feito"`).
- Nenhuma outra tabela mudou: `contexts` 21.014, `trades` 779, `evaluations` 15, `experiments` 15,
  `hypotheses` 17 — todos da carga de 08/12/2026.

**Holdout:** `storage/history_4y/` — mtime **2026-12-06 21:49:24** (intocado; só o mtime do diretório foi
conferido, o conteúdo nunca foi listado nem lido, conforme a ordem).
Prova de fechamento por grep (código, não docs):
- `load_history(period="4y")` exige `HoldoutSession` (`data/history.py:468-494`); sem sessão, `ValueError`
  antes de tocar nos arquivos.
- Ocorrências restantes de `period="4y"` **fora do caminho guardado**: só os 4 scripts arquivados em
  `scripts/arquivo/` (`collect_history_4y.py`, `diagnose_regime.py`, `diagnose_macd_1h.py`,
  `primeira_carga_fase3.py`) — que hoje levantam `ValueError` pela guarda — e o caminho guardado
  `scripts/sessao_holdout.py` (mint) + `scripts/reevaluate_lab.py` / `scripts/run_exp2.py`
  (mint→load→bind, com sessão). Nenhum teste lê o holdout (`tests/test_learning_lab.py`: 0 ocorrências
  de `4y`; os testes de loader usam diretório temporário mockado).
- `verify_warmup` não lê arquivos (recebe DataFrame); nenhum script vivo o chama sobre dados do holdout (I-71).

---

## 4. Veredito científico

Conferido no banco (`mode=ro`), sem inventar vantagem:

- **Recomendações: 7/7 `ficar_de_fora`** (BTC 1h/1d, ETH 1d, PETR4, VALE3, HGLG11, MXRF11 1d).
- **Avaliações (15):** nenhum R1 significativo. Menor p bruto: 0,1528 (trend_rsi BTC 1d, n=16);
  corrigido ×2m (m=14): 1,0 (teto). Todos os p brutos entre 0,15 e 0,99. Expectâncias negativas em
  8/15; os PF > 1 (ex.: MACD HGLG11 1d PF 3,21) têm n=2–4 trades e R1 p > 0,55 — ruído, não vantagem.
  (Nota: as 15 avaliações armazenadas usam o N antigo do R1, `r1_n_sims=1000`; o N=100.000 decidido em
  P-13 vale para avaliações futuras. O conjunto é uniforme em N, então o gate E11 não o recusa — e o
  seletor decide `ficar_de_fora` sobre ele.)
- **Hipóteses motoras:** 2 (seq 16–17), revisadas (citam o IC), em estado `proposta` — não validadas.
- **O motor detectaria vantagem se existisse:** os critérios estão íntegros e o caminho de aprovação
  funciona — os testes provam aprovação com célula sintética que passa em todos os critérios
  (`tests/test_learning_selector.py:207,246,293,305` — veredito `"aprovada"`). O `_verdict` exige
  expectância > 0 **e** PF > 1 **e** IC positivo **e** R1 corrigido < 0,05; o seletor exige ainda WF,
  amostra, drawdown e família única. Nada foi afrouxado para chegar a `ficar_de_fora` — é o veredito
  que os números dão.
- **Veredito:** o ORION continua **sem demonstrar vantagem estatística** — e continua, corretamente,
  ficando de fora.

---

## 5. Veredito anti-mascaramento

Verificação explícita contra a regra do Kauã (10/12/2026, 19:35). **Nenhum mascaramento encontrado.**
Item a item:

**(a) Nenhum critério/limiar afrouxado para passar.** Todas as mudanças de critério conferidas contra
as decisões: P-13 N=100.000 (`strategies/r1.py:63`); P-16 2m (`_r1_corrigido`: `min(1, p·2·m)`);
P-17 b2 (`ceil(2W/3)` + pré-condição `wf ≥ 4` — ver ressalva de redação em B-04); P-19 (PF `inf` só com
n ≥ 30; A6 ×1,5 por mercado; A4 = 0,2%); P-28 piso 5 (global n<5 = `insuficiente`, fail-closed);
P-29 A4 (`0.002` em código); D-X6 recusa de WF não-congelado (implementada, não só registrada);
P-35 confiança derivada da classe (célula sem IC próprio sempre `baixa`; a opção (b) — exceção para
célula com IC herdado positivo + n≥30 + R1 significativo — foi **rejeitada** por contradizer a P-35).
Todas as mudanças vão na direção **mais rigorosa** (ou neutra), nunca mais frouxa.

**(b) Nenhum teste contornado.** Testes reescritos/atualizados "por desenho" ou "por contrato",
todos julgados:
| Teste alterado | Julgamento |
|---|---|
| `tests/test_structure.py` (D-X1): `streamlit`/`plotly` passam de proibidos a exigidos | **Legítimo.** Painel aprovado por Kauã (C `4af852c`); proibições de `binance`/`ccxt`/`yfinance` intactas. |
| `tests/test_learning_lab.py`, `test_learning_simulation.py`, `test_learning_sensitivity.py`, `test_learning_family.py` (D-X7): helpers passam a autorizar (`authorize(..., action_id="experimento:<id>")`) | **Legítimo.** O gate G1 passou a ser imposto; os 9 testes com `PermissionError` são o comportamento correto do gate, não regressão. |
| Regressão do lab reescrita com fixtures sintéticas (P-38, opção (ii)) | **Legítimo.** Exigido pelo limite duro (holdout fora da suíte); valores reais preservados como referência com hash no documento H1. |
| `tests/test_b5_regressao.py` (P-35): `_global_confidence` → `classify_evidence` + `confidence_for_evidence_class` | **Legítimo.** Mudança de comportamento decidida (P-35); as novas asserções são específicas (classes exatas), não mais frouxas. |
| `tests/test_data_stooq.py` removido (33 linhas) | **Legítimo.** Código morto removido junto (I-07). |
| Testes dourados I-49 | **Não tocados.** Falham só sob `.venv` desalinhado; passam 3× sob `python3`. |

Nenhum teste teve limiar afrouxado, asserção removida para passar, ou `skip` adicionado para esconder falha.

**(c) Nenhuma correção apenas cosmética sem causa raiz** — exceto as 2 disposições limítrofes abaixo,
que **não** conto como mascaramento (estão declaradas abertamente, não escondidas), mas que o Atlas
precisa ratificar ou rejeitar:
- **I-09:** `risk/` declarado dormente em vez de integrado/ativado.
- **M-27:** mistura MTM/liquidação no Calmar documentada como convenção (a pedido do Atlas) em vez de corrigida.

**(d) Nenhum problema estacionado em lista sem dono/decisão — com ressalva.** Os 47 pendentes estão
abertamente listados como "A CORRIGIR" nas Waves 3 e 4 do inventário (não declarados resolvidos) — isso
não é mascaramento. Mas a exigência da regra ("todo item pendente deve ter dono/decisão") **não está
cumprida** para as Waves 3 e 4: nenhum item dessas ondas tem dono ou decisão individual — só a atribuição
de onda. As exceções com decisão: I-38 (P-44/D-X4, fora de escopo), I-72 (correção proibida nesta tarefa,
registrado como achado). Os demais 45 pendentes aguardam a execução das Waves 3 e 4, ainda não iniciadas.

**Se mascaramento fosse encontrado, o trabalho não estaria concluído. Não foi encontrado mascaramento —
mas o trabalho tampouco está concluído, porque 47 defeitos conhecidos seguem sem correção (§1).**

---

## 6. Pontos para o Atlas revisar

Todas as decisões abaixo foram tomadas pela **Debi sob a autorização geral do Kauã (10/12/2026, 19:09)**.
**NÃO são aprovações do Atlas.** O Atlas precisa revisá-las.

| Decisão | O que decide | Referência |
|---|---|---|
| P-01 | Atlas como auditor; Kauã autoridade final; NÃO VERIFICADO preservado | `docs/DECISOES_FASE3_EXECUCAO.md` P-01; C `d103966` |
| P-02 | Fase 4 NÃO autorizada (só base preparatória) | P-02; C `4e69417` |
| P-03/P-04 | Textos canônicos das 14 erratas B5 + critério substituto + vínculo `errata_de:` | P-03/P-04; C `8abc76f`; `docs/B5_ERRATAS_CANONICAS.json` |
| P-05 | Mapa §6.1/§6.2 da revisão aplicado ao plano (17 ocorrências) | P-05; C `e9756c7` |
| P-06–P-10 | Base Fase 4: 7 instantes de congelamento da tabela publicada; exceção `.gitignore`; vocabulário `forward` aditivo; sem holdout no pacote; agendador adiado | P-06–P-10; C `4e69417` |
| P-11 | G1 sem exceção (`require()` em todo caminho de gravação) | P-11; C `54618bb` |
| P-12 | Script do freeze entra no inventário H1 (não existe ainda) | P-12 |
| P-13/P-14 | R1 N=100.000 (rejeitada a opção Atlas N=10.000); alfa 0,01/0,04 provisório | P-13/P-14; C `d3593e2` |
| P-15/P-16 | R-FAM: m=14 histórico, m=15 futuro; correção decisiva 2m (conservadora) | P-15/P-16; C `90c5595` |
| P-17 | SEL-1 opção (b2): `ceil(2W/3)` + pré-condição `wf ≥ 4` | P-17; C `30e69e5` |
| P-18 | SEL-2: reprovação via `evidence_summary` + marcador `decision_code`/`rejection_criteria` + `verdict_of` | P-18; C `30e69e5` |
| P-19 | Limiares A1–A12/R1–R4 com correções E5/E6/E7/E9/E17; PF `inf` não passa sozinho; A6 ×1,5; A4 0,2% | P-19; C `30e69e5`/`6326a4a` |
| P-20 | Custos B3/FIIs: emolumentos ~0,03%, slippage 10 bps (hipótese, com medição obrigatória antes do congelamento); proventos ajustados como default | P-20; `learning/sensitivity.py` |
| P-21/P-22 | Descritor estendido (E1); WF congelado por timeframe (E2) | P-21/P-22; C `c1843be`, `b852649` |
| P-23/P-24 | Gate E11 de atomicidade; tetos de m no livro-razão (500/2.000 com N=100k) | P-23/P-24; C `90c5595` |
| P-25 | Holm implementado no lab (Bonferroni continua decisivo) | P-25; C `90c5595` |
| P-26 | Binomial permanece só como métrica complementar; nenhum nulo alternativo proposto | P-26; C `abe7fbc` |
| P-27 | COST-1/A6 antes de SEL-2; DH-F4.5 no portão de entrada da fase B — **decidido, não aplicado ao plano** (ver I-59) | P-27 |
| P-28–P-31 | SAMP-1: piso global 5; A4 0,2%; `evidence_class` como campo; negativa sem exigir n ≥ 30 | P-28–P-31; C `b852649`/`3840337` |
| P-32 | I14: acessor mediado (c) — **decidido, não implementado** (ver I14) | P-32 |
| P-33 | IC de PF/por célula descritivo nesta rodada, não critério | P-33; C `33ebad9` |
| P-34 | Hipóteses motoras **revisadas**, não revogadas (exigem IC positivo? Não, nesta rodada) | P-34; relatório B5 `beb6cd36` |
| P-35 + esclarecimento | `baixa` para todas as classes não-positivas; célula sem IC próprio não gera hipótese motora; opção (b) rejeitada | P-35; C `d2be878`/`99e6ff2` |
| P-36/P-37 | Teste de entradas aleatórias por célula adiado; fase C pode usar o cálculo de poder da revisão §4.5 | P-36/P-37 |
| P-38 | H1 opção (A): cargas passadas como fato consumado + proibição de repetição; regressão reescrita com fixtures sintéticas | P-38; C `af6b553` |
| P-39–P-42 | Volume zero em quarentena; proventos ajustados como default + recusa de comparação; divergência → quarentena + decisão humana; limiares de salto ±30%/±25% provisórios | P-39–P-42; C `6645857` |
| P-43 | OpenTimestamps como primeira opção de âncora (validação executada; carimbo do manifesto atual criado, aguardando confirmação em bloco) | P-43; C `bd5c239`/`e3e268f` |
| P-44/P-47 | U10 (regime) e U16 (sazonalidade) adiados — upgrades fora do escopo | P-44/P-47 |
| P-45 | Limiares do monitor v1 (§4.6.2) adotados como **provisórios** | P-45; C `472bd28` |
| P-46 | Cada ativo novo exige decisão própria com pré-registro | P-46 |
| P-48/P-49 | Silêncio total até o primeiro veredito forward; envio ao auditor manual | P-48/P-49 |
| P-50 | NÃO fundir `trend_rsi.py` e `trend_rsi_breakout.py`; demais DUPs unificadas com testes de equivalência | P-50; C `c025e7e`/`edf4653` |
| P-51 | Correções documentais (I-13/I-14/I-15/I-16/I-17/D-33/E4/I-68) | P-51; C `ff0f996` |
| P-52 | `AnalysisReport` consolidado: `symbol="CONSOLIDADO"`, `timeframe="—"` | P-52 |
| D-X1 | `test_structure` admite `streamlit`/`plotly` (painel aprovado) | D-X1; C `e98a2e7` |
| D-X2 | `_verdict` exige IC positivo **E** R1 (mais rigoroso que a Fase 4 §4.1.3(d), que exigia só o IC) | D-X2; C `d353461` |
| D-X3 | Correção do identificador E-B5-13 (id do banco, não dos docs) | D-X3 |
| D-X4 | Upgrades U01–U20 fora do escopo, exceto partes atadas a correções (U17, U03, U04, U12) | D-X4 |
| D-X5 | B-10 puxado para a frente da Wave 2 (em vez da Wave 1, por conflito de edição em `core/memory.py`) | D-X5; C `3cc3bfc` |
| D-X6 | E2 imposto por recusa em `run_experiment` (override explícito só para sintéticos) | D-X6; C `bdb4222`/`99e6ff2` |
| D-X7 | Chamadores de produção autorizam a hipótese que executam (`simulation.py`, `sensitivity.py`) | D-X7; C `bdb4222`/`a3fb7c8` |

**Itens que o Atlas precisa decidir explicitamente (além de revisar as decisões acima):**
1. **I-09** — aceitar a dormência do `risk/` como resolução, ou exigir integração/remoção?
2. **M-27** — aceitar a mistura MTM/liquidação no Calmar como convenção documentada?
3. **I-59** — a reordenação do plano Fase 4 (P-27) é trabalho desta fase ou da Fase 4?
4. **I-14 (monitor)** — confirmar o acessor mediado (c) e autorizar sua implementação (decidido, não implementado).
5. **I-33/I-36/I-37** — autorizar a primeira execução da evolução no banco real? Avançar as hipóteses de `proposta`? Rodar o monitor sobre dados reais? (Hoje: nunca executaram.)
6. **I-35** — o limite de drawdown segue neutralizado na demo (DD 58,43% reproduzido aqui). Exigir a correção (consultar `allow_new_trade`/`.blocked` antes de abrir posição) antes de qualquer uso do `risk/`.
7. **I-28/I-29** — o veredito INVESTIGAR do MACD BTC 1h segue apoiado numa janela (PF 134,50) e a frase "perdeu menos" segue no resumo do diagnóstico. Manter INVESTIGAR, rebaixar, ou aguardar dados novos (holdout/forward)?
8. **Waves 3 e 4** — autorizar a execução (47 linhas pendentes, 23 importantes e 24 menores) e atribuir dono a cada uma, conforme a regra anti-mascaramento?

---

## 7. Limites respeitados e método

- Nenhum código, banco, holdout ou documento foi alterado por esta re-auditoria, exceto a criação
  deste arquivo (`docs/FASE3_REAUDITORIA_FINAL.md`).
- Holdout: só o mtime do diretório foi conferido; nenhum arquivo sob `storage/history_4y/` foi lido,
  listado ou usado.
- Banco real: só consultas `mode=ro`; `verify_integrity(persist=True)` rodado apenas numa cópia /tmp.
- Sem push, sem merge, sem Fase 4/B0, sem publicação fora do repositório.
- Nenhum relato de especialista foi aceito sem conferir o código/teste: cada linha CORRIGIDO acima
  cita o trecho de código ou o teste que a prova; cada NÃO CORRIGIDO cita o grep/código que mostra
  o defeito presente.
- Comandos principais executados: `python3 -m unittest discover -s tests` (988 testes, OK);
  testes dourados 3× (`python3` e `.venv`); `PRAGMA integrity_check` + `verify_integrity` (cópia /tmp);
  `sha256sum` do banco (início e fim, inalterado); `stat` do holdout; `ots verify` do recibo atual;
  `python3 scripts/risk_demo.py` (reprodução do I-35); medição I-49 (20k linhas sintéticas).

---

## 8. Conclusão

**A Fase 3 não pode ser declarada concluída.** 72 de 120 linhas corrigidas; 47 não corrigidas; 1 fora de
escopo decidido. Waves 1 e 2 estão concluídas com rigor (suíte verde, banco íntegro, holdout fechado,
critérios íntegros, sem mascaramento). Waves 3 e 4 não foram executadas. O próximo passo é a execução
das Waves 3 e 4 (com dono por item, conforme a regra anti-mascaramento) e a revisão do Atlas (§6) —
não a declaração de conclusão.
