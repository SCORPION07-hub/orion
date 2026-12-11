# Fase 3, Etapa 1 — W1-B2: Núcleo estatístico B (relatório de entrega)

**Especialista:** W1-B2 (COST-1/U03, SEL-1, PF-3/PF-inf, SEL-2, BIN-1).
**Ordem:** Kauã, 10/12/2026 19:09. **Branch:** `fase3-etapa1` (sem troca
de branch, sem push). **Base:** decisões P-17/P-18/P-19/P-20/P-26/P-27
de `docs/DECISOES_FASE3_EXECUCAO.md` (decisões da Debi sob autorização
geral — NÃO são aprovações do Atlas; revisão do Atlas pendente).
**Limites respeitados:** holdout (`storage/history_4y/`) nunca lido;
banco real nunca escrito; testes só em cópias `/tmp` e memórias
temporárias; `learning/lab.py` NÃO modificado; nenhum experimento
reexecutado gravando no banco real.

## 1. COST-1/U03 — sensibilidade a custos (feito antes de SEL-2, P-27)

**Arquivo novo:** `learning/sensitivity.py` (não modifica `lab.py`).

- Cenários: `base` (por mercado, P-20), `estresse_x1_5` (A6, ×1,5) e
  `zero` (congelado/zero). `run_cost_sensitivity()` roda o lab 3×
  com `LabConfig` distintos — três experimentos distintos, três ids;
  o cenário base mantém o mesmo `experiment_id` de uma execução
  isolada (identidade determinística cobre os custos).
- **E5:** o ×1,5 é aplicado separadamente a `fee_pct` e `slippage_bps`
  da versão de custos vigente de cada mercado. Base cripto 0,1%/lado +
  5 bps → estresse 0,15% + 7,5 bps; base B3/FIIs 0,05%/lado + 10 bps
  → estresse 0,075% + 15 bps.
- **P-20:** emolumentos ~0,03% (tabela B3); slippage 10 bps mantido
  como hipótese documentada; o passo de medição do spread médio
  observado está registrado como pendência pré-congelamento
  (`SPREAD_MEASUREMENT_PENDING`) — nenhum veredito desta rodada
  depende dessa medição.
- `a6_verdict()` usa a regra única de PF (`selector.pf_passes`):
  PF > 1 sob estresse; `inf` exige n ≥ 30; `None` nunca passa.
- **Teste:** `tests/test_learning_sensitivity.py::test_sensibilidade_custos_a6`
  (base mantém o id; 3 ids distintos; PF estresse ≤ base ≤ zero) +
  `test_custos_por_mercado_e5` + `test_veredito_dependente`.

### Medição nas 15 avaliações (cópia `/tmp`, somente leitura)

Script: `/tmp/w1b2_medicao_custos.py` (não versionado; cópia
`/tmp/orion_w1b2_medicao.sqlite`). O PF de cada avaliação foi
recomputado a partir dos retornos brutos gravados
(`pf_from_gross_returns`, aproximação linear declarada: cada trade
perde `2 × (fee + slippage)` por ida-e-volta). Sanidade: o recomputo
com os custos históricos (0,1%/5 bps) reproduz o PF gravado em
todas as 15 (diferença < 0,02).

**Resultado: 0/15 avaliações têm o veredito dependente do cenário**
(leitura base critério 2 vs. A6 sob estresse; o mesmo 0/15 vale para
o cruzamento de PF > 1 entre base e estresse).

| seq | avaliação | n | PF gravado | PF base | PF ×1,5 | PF zero |
|---|---|---|---|---|---|---|
| 1 | trend_rsi v1.0.0 BTC 1h | 379 | 0,7883 | 0,7888 | 0,6645 | 1,1537 |
| 2 | macd v1.0.0 BTC 1h | 72 | 1,3090 | 1,3095 | 1,2049 | 1,5557 |
| 3 | trend_rsi_breakout v2.0.0 BTC 1h | 224 | 0,7277 | 0,7282 | 0,6158 | 1,0466 |
| 4 | trend_rsi v1.0.0 BTC 1d | 16 | 2,0518 | 2,0521 | 1,9733 | 2,2268 |
| 5 | macd v1.0.0 BTC 1d | 4 | 2,6812 | 2,6814 | 2,6315 | 2,7858 |
| 6 | trend_rsi v1.0.0 ETH 1d | 16 | 1,3161 | 1,3162 | 1,2876 | 1,3765 |
| 7 | macd v1.0.0 ETH 1d | 4 | 2,7744 | 2,7746 | 2,7066 | 2,9191 |
| 8 | trend_rsi v1.0.0 PETR4 1d | 14 | 0,1894 | 0,1894 | 0,1798 | 0,2114 |
| 9 | macd v1.0.0 PETR4 1d | 2 | 0,0112 | 0,0112 | 0,0011 | 0,0323 |
| 10 | trend_rsi v1.0.0 VALE3 1d | 12 | 0,4572 | 0,4573 | 0,4386 | 0,4990 |
| 11 | macd v1.0.0 VALE3 1d | 4 | 0,6882 | 0,6883 | 0,6764 | 0,7129 |
| 12 | trend_rsi v1.0.0 HGLG11 1d | 13 | 1,3883 | 1,3890 | 1,2036 | 1,8845 |
| 13 | macd v1.0.0 HGLG11 1d | 4 | 3,2052 | 3,2068 | 2,8124 | 4,1823 |
| 14 | trend_rsi v1.0.0 MXRF11 1d | 13 | 1,4500 | 1,4510 | 1,2115 | 2,2112 |
| 15 | macd v1.0.0 MXRF11 1d | 2 | 3,1469 | 3,1474 | 3,0064 | 3,4619 |

Observações: (a) seq 2 (MACD BTC 1h, único PF > 1,2 com amostra
grande) passa o critério 2 na base (1,3095) e o A6 sob estresse
(1,2049) — robusto a custos; (b) seq 12/14 passam o critério 2 na
base mas têm n=13 < 30 — nenhuma aprovação decorre disso; (c) seq 1
cruza PF > 1 entre zero (1,1537) e base (0,7888) — os custos
invertem o sinal do edge, mas não o par critério-2/A6 (ambos
reprovam); (d) **as avaliações de B3/FIIs foram registradas com
custos de cripto (0,1%/5 bps), não com os custos B3 (0,05%/10 bps)**
— o total por lado coincide (0,15%), por isso o PF base-por-mercado
é idêntico ao gravado até a 4ª casa; o fato fica registrado para a
reexecução da fase B (o descritor cobre os custos, então a
reexecução com custos B3 será experimento novo, não correção
silenciosa).

## 2. SEL-1 (P-17, opção b2) — `learning/selector.py`

- Regra: pré-condição separada `wf_windows >= 4` + fração
  `wf_windows_pf_gt_1 >= ceil(2W/3)` (`wf_min_approvals()`).
  `floor` descartado (violaria os 2/3 declarados). W=14 → 10;
  W=4 → 3 (não 4/4 — o endurecimento não-intencional do caso
  pequeno foi removido). W=2–3 falha fechado por amostra
  insuficiente, nunca aprova.
- Motivos distinguem: WF ausente / janelas insuficientes /
  inconsistente.
- **Testes:** `test_wf_criterio_satisfazivel_segmento_4y` (14/14
  passa; 10/14 já basta), `test_wf_1d_4_anos_aplicavel` (W=4–7),
  `test_wf_falha_fechada_sem_janelas`, `test_wf_fracao_minima_respeitada`
  (9/14 não passa).

## 3. PF-3 + PF-inf (P-19) — semântica única de PF

- Definição canônica (documentada em `strategies/metrics.py`):
  sem trades → `None`; só lucros, sem perdas → `inf`; com lucros e
  perdas → ganhos/perdas em moeda. A mesma nas três funções:
  `metrics.profit_factor`, `engine._cell` (corrigido: devolvia
  `None` sem perdas — a docstring afirmava falsamente "mesma
  definição") e `selector._regime_stats` (já devolvia `inf`).
- PF `inf` NÃO passa sozinho no critério 2 (`selector.pf_passes`,
  reutilizado por A5, A6 e pela sensibilidade): exige n ≥ 30 e
  registro explícito de "sem perdas observadas" nos motivos. Com
  n < 30 o motivo distingue "PF infinito por ausência de perdas"
  de "PF > 1,2 medido".
- Registros já gravados NÃO foram reescritos: células com PF `None`
  por ausência de perdas passam a `inf` só em avaliações futuras.
  Efeito colateral conhecido: os statements do motor passam a
  mostrar "PF ∞" em vez de "PF n/d" nessas células (o `_verdict`
  não muda de comportamento — `inf > 1` já era tratado como
  positivo, igual ao `None` anterior).
- **Testes:** `tests/test_pf_semantica.py::test_pf_sem_perdas_unico`,
  `test_pf_sem_trades_none_em_todas`,
  `test_pf_com_perdas_igual_nas_tres`,
  `test_docstring_cell_nao_mente`; `test_learning_engine.py`
  atualizado por desenho (`test_profit_factor_inf_without_losses`,
  antes `..._none_without_losses`); `test_learning_selector.py`
  `test_pf_inf_nao_passa_sozinho`, `test_pf_inf_com_amostra_passa`,
  `test_pf_finito_corte_inalterado`.

## 4. SEL-2 (P-18) — `check_criteria_forward` em `learning/selector.py`

- `check_criteria_forward(cell, stage, milestone="12m")`: A1–A12
  conjuntivos para aprovar; R1–R4 disjuntivos para reprovar, só em
  F3; resto inconclusivo. `None` = sem dado para avaliar, nunca
  conta a favor nem contra. A7: `p_corr = min(1, p × 2m)` com alfa
  0,01 (12m) / 0,04 (24m).
- Correções E5/E6/E7/E9/E17 aplicadas: A6 por mercado
  (`profit_factor_stress`, sem linha → `None`, fail-closed);
  A11 conjuntivo, sem aprovação restrita; R3 com `n_months ≥ 12`;
  R4 sobre blocos avaliados (N ≥ 3; N ≤ 2 = `None`); A2 com dois
  portões (12 meses distintos E span ≤ 15 meses); A10 com benchmark
  bruto de custos declarado (assimetria intencional e conservadora).
- Mapeamento C6 sem ampliar o enum: `forward_decision_summary()`
  (aprovar → `recomendar`; reprovar/inconclusivo →
  `ficar_de_fora`) + marcador `decision_code` ∈
  {APROVAR, REPROVAR, INCONCLUSIVO} + `rejection_criteria`
  (só quando o veredito é reprovar — um R preenchido fora de F3
  não aparece como rejeição). Acessor único `verdict_of()`
  (sem marcador válido → INCONCLUSIVO, fail-closed; aceita
  `RecommendationRecord`, dict de `evidence_summary` ou o resumo).
- `recommend()` NÃO foi alterado: o caminho forward ainda não tem
  células forward na `evidence_table` (depende do cálculo de
  blocos A8/R4 e da extensão da tabela — fora deste escopo); o
  mapeamento foi testado via `forward_decision_summary` +
  `verdict_of`, sem mudar C6.
- **Testes** (`tests/test_learning_selector.py::TestSel2Forward`):
  os 4 de reprovação por critério (`test_forward_reprova_r1/r2/r3/r4`),
  `test_forward_r3_exige_n_months`,
  `test_forward_r4_exige_blocos_avaliados`,
  `test_forward_inconclusivo_em_duvida` (F2, IC cruzando zero, IC
  ausente), `test_forward_aprova_todos_a`,
  `test_forward_a2_meses_esparsos`, `test_forward_a2_sem_span_inconclusivo`,
  `test_forward_a11_conjuntivo`,
  `test_a6_sem_custos_estresse_falha_fechado`, `test_a6_por_mercado`,
  `test_reprovar_mapeado_sem_mudar_c6`,
  `test_verdict_of_fail_closed_sem_marcador`.

## 5. BIN-1 (P-26) — quarentena do binomial

- Rótulo canônico `BINOMIAL_LABEL` =
  "métrica complementar — nunca critério de aprovação" em
  `strategies/metrics.py` (constante + docstring de
  `binomial_pvalue`, com a limitação do nulo 50% e o exemplo
  60×+1%/40×−3%) + chave `win_rate_pvalue_label` no retorno de
  `compute_metrics`. O cálculo NÃO foi removido (compatibilidade
  com avaliações gravadas).
- Guarda de leitura: `_guard_no_binomial()` em
  `learning/selector.py` — `check_criteria` e
  `check_criteria_forward` recusam (ValueError) qualquer célula
  que carregue `win_rate_pvalue`/`binomial_pvalue`/`binomial`.
- **Nenhum nulo alternativo foi proposto** (P-26: o gap permanece
  aberto e documentado — inventar um seria adivinhar).
- **Testes:** `tests/test_strategies_metrics.py::TestBinomialQuarentena`
  (`test_binomial_nunca_decisorio` por inspeção AST das funções
  decisórias; `test_binomial_rotulado_complementar`) e
  `tests/test_learning_selector.py::TestBinomialGuarda`
  (`test_binomial_nunca_decisorio`, guarda em tempo de execução).
- **Fora do meu escopo (scripts/ proibido):** F-R1-1/F-R1-2 —
  `scripts/run_exp2.py` usa o R1 bruto e o binomial corrigido
  (×m, não ×2m) como critério, e `scripts/reevaluate_lab.py:230`
  corrige o binomial por ×14, não ×28. A quarentena acima não os
  alcança; os scripts históricos ficam como fato e a correção
  pertence a quem tem acesso a `scripts/`.

## 6. Testes e verificação

- Novos: `tests/test_pf_semantica.py` (4),
  `tests/test_learning_sensitivity.py` (3),
  `TestBinomialQuarentena` (2), `TestSel1WalkForward` (4),
  `TestPfInf` (3), `TestSel2Forward` (14), `TestBinomialGuarda` (1).
- Alterado por desenho: `test_learning_engine.py`
  (`test_profit_factor_inf_without_losses`).
- Comandos (todos em memória temporária / cópia `/tmp`):
  `python -m unittest tests.test_pf_semantica
  tests.test_learning_sensitivity tests.test_strategies_metrics
  tests.test_learning_selector tests.test_learning_engine` — **101
  testes, OK**.
- Suíte completa no fim (rodada 2×, excluindo os 2 testes que leem
  o holdout — ver abaixo): **686 testes, 2 falhas — ambas
  pré-existentes e fora do meu escopo, nenhuma causada por este
  trabalho**:
  1. `test_learning_monitor.TestWriteMonitoringReport.test_contem_contagens_e_veredicto_de_integridade`
     (`16 != 15`): o trabalho FAM-1/U17 de outro especialista
     acrescentou a 16ª tabela (`family_ledger`) a `APPEND_TABLES`
     em `core/memory.py`; o teste ainda espera 15. Eu não toquei
     em tabelas nem no monitor.
  2. `test_structure.TestStructure.test_requirements_minimal_and_no_banned_deps`
     (`streamlit`): o `requirements.txt` já traz `streamlit`/
     `plotly` do painel aprovado, e o teste ainda os proíbe — a
     decisão D-X1 (admitir `streamlit`/`plotly`) foi registrada
     mas o teste não foi atualizado. Eu não toquei em
     `requirements.txt` nem em `test_structure.py`.
  Na primeira rodada (683 testes) houve ainda 1 erro + a falha
  `test_experiment_id_estavel_entre_execucoes` — ambos
  desapareceram na segunda rodada: eram transitórios, da edição
  concorrente de `learning/lab.py` por outro especialista durante
  a execução (reprodução manual isolada do teste de identidade
  passa: id `0f851c30-…` nos dois lados).

### Exclusões da suíte (nunca executados)

- `tests.test_learning_lab.TestRegressaoExp1Exp2.test_regressao_exp1_exp2`
- `tests.test_exp2_breakout.TestBreakoutOnRealData.test_v2_buy_subset_of_v1_buy`

Ambos leem `load_history(..., period="4y")` — o holdout. (O
primeiro hoje falha por recusa H1, após mudança de outro
especialista em `data/history.py`; não é falha do meu trabalho.)
`verify_integrity()` em cópia `/tmp`: verdict `ok`, 21.938 linhas
verificadas, zero divergências. mtime do banco real inalterado
por este trabalho (só cópias foram lidas).

### Arquivos tocados (só os meus)

`learning/selector.py`, `learning/engine.py`,
`strategies/metrics.py`, `learning/sensitivity.py` (novo),
`tests/test_pf_semantica.py` (novo),
`tests/test_learning_sensitivity.py` (novo),
`tests/test_learning_selector.py`, `tests/test_learning_engine.py`,
`tests/test_strategies_metrics.py`, `docs/FASE3_ETAPA1_W1B2_RELATORIO.md`
(este arquivo). NÃO tocados: `learning/lab.py`, `core/memory.py`,
`strategies/r1.py`, `learning/adapters.py`, `learning/evolution.py`,
`scripts/`. Atenção: há modificações não commitadas de outros
especialistas na mesma árvore (`core/governance.py`,
`data/history.py`, `strategies/r1.py`, `strategies/walkforward.py`,
`learning/adapters.py`, `tests/test_exp0_r1.py`,
`tests/test_strategies_walkforward.py`) — o commit desta entrega
deve incluir SÓ os arquivos acima (`git add` nominal).

## 7. Pendências (não são defeitos desta entrega)

1. Medição do spread médio (P-20) antes do congelamento — sem ela,
   "10 bps é conservador" continua afirmação sem número.
2. Cálculo de blocos trimestrais A8/R4 em código (dependência de
   SEL-1 opção (d) / WF-1): `check_criteria_forward` recebe os
   blocos prontos na célula; ninguém os calcula ainda.
3. Extensão da `evidence_table` com os campos forward + ligação de
   `check_criteria_forward` ao `recommend()` (o mapeamento C6 está
   pronto; a fiação, não).
4. F-R1-1/F-R1-2 em `scripts/` (fora do escopo — ver §5).
5. Reexecução da fase B com custos B3 nas avaliações de B3/FIIs
   (hoje gravadas com custos de cripto — ver §1, observação (d)).
