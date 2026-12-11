# Fase 3 Etapa 2 (W1-B1) — Núcleo estatístico A: execução

**Status:** implementado e testado. **Data:** 10/12/2026.
**Autor:** Debi (Especialista W1-B1 — núcleo estatístico A).
**Branch:** `fase3-etapa1` (sem push). **Decisões aplicadas:**
P-13 (N=100.000), P-14 (alfa 0,01/0,04), P-15 (R-FAM + U17),
P-16 (fator 2m), P-22 (E2), P-23 (E11), P-24 (tetos de m),
P-25 (Holm), P-27 (COST-1 antes de SEL-2 — ordem, sem código
aqui), P-08 (vocabulário `forward`). **Escopo:** A7-1, FAM-1/U17,
E11, E2, Holm, WF-1 e vocabulário `forward`. Nada fora disso foi
tocado; nenhum experimento forward foi executado; nenhuma coleta;
holdout nunca lido; banco real nunca escrito (testes só em cópias
`/tmp` via `tempfile`).

Método: red-green por item — os testes novos foram escritos
primeiro (falharam por `ImportError`), depois o código, até
verde. Ver `git log` da branch para os commits pequenos.

## 1. A7-1 (P-13/P-14)

- `strategies/r1.py`: `DEFAULT_N_SIMS = 100000` (antes 1.000);
  docstring atualizada; novos auxiliares puros `piso_r1`,
  `r1_pvalue_corrigido` (Bonferroni ×2m; o bruto nunca decide),
  `m_max_por_marco` (P-24) e `k_max_no_limiar`; constantes
  `ALPHA_12M = 0,01`, `ALPHA_24M = 0,04`, `FAMILY_FACTOR = 2`.
- `learning/lab.py`: `LabConfig.r1_n_sims` default 100.000.
- Limitação formal de resolução (§3.4.5 da revisão) documentada
  no docstring de `strategies/r1.py` e na linha A7 da tabela §8.1
  de `docs/FASE4_ARQUITETURA_TECNICA.md`: regra k ≤ 32 (12m) /
  k ≤ 132 (24m) com N=100.000 e m=15; k parte do veredito;
  P(passar | no limiar) ≈ 0,45–0,48; banda de fragilidade
  12m k ∈ [25, 32], 24m k ∈ [110, 132]; N e alfa não mudam depois
  de observar resultados.
- Teste: `tests/test_exp0_r1.py::TestA7Piso` (4 testes) — o piso
  medido pelo próprio `r1_pvalue` é 1/100001; menor corrigido
  m=14 = 28/100001 < 0,01 e < 0,04 (m=15: 30/100001); tetos
  500/2.000 (N=100.000) e 50/200 (N=10.000, referência);
  k_max 32/132 (N=100.000) e 2/12 (N=10.000).

## 2. FAM-1/U17 (P-15/P-16/P-24)

- Regra R-FAM implementada como código: m=14 nos registros
  históricos e nas erratas (fato gravado, nunca reescrito); m=15
  para decisões futuras e para a janela histórica como um todo;
  mesmo fator 2m para R1 e binomial (P-16).
- `core/memory.py` (só DDL + métodos): tabela nova `family_ledger`
  (U17), append-only com o rigor da Fase 2 — `seq`, cadeia de
  hashes, triggers anti-UPDATE/DELETE (via `APPEND_TABLES`),
  cobertura por `verify_integrity()` e `checkpoint()`; colunas em
  `EXPECTED_COLUMNS` e `_PK`. Eventos: `declaracao |
  congelamento | crescimento_m | recorrigicao | revogacao`;
  `supersedes_seq` cita o evento anterior; `m_max_12m/m_max_24m`
  (tetos por marco dado o N); `factor` registrado por evento (2m);
  `p_bruto/p_corr_antes/p_corr_depois/alfa` nos eventos de
  recorrigição/revogação. Métodos: `append_family_ledger_event`,
  `latest_family_ledger`, `family_ledger_events`.
- `learning/lab.py`: `declare_family_window` (uma declaração por
  janela; segunda é recusada), `record_family_growth` (crescimento
  + recorrigição + revogação append-only quando a significância se
  perde; crescer além do teto de 12m é recusado),
  `family_m_vigente`, `validate_family_against_ledger` e wiring em
  `run_experiment(window_id=...)` — valida `family_m` e N contra
  o livro-razão ANTES de qualquer cálculo (falha fechada; janela
  sem declaração recusa).
- `learning/adapters.py` (só validação de família; o mapeamento
  do binomial NÃO foi tocado): `validate_family_m_unique`.
- Testes: `tests/test_learning_family.py` — `TestFamilyLedger`
  (tetos registrados, segunda declaração recusada, teto recusado,
  append-only por trigger), `TestFamilyMUnicoPorJanela` (duas
  combinações recebem o mesmo `family_m`; divergente recusado
  antes de gravar; janela sem declaração recusa),
  `TestRecorrecaoRevogaSignificancia` (p bruto 0,0017: ×28 =
  0,0476 < 0,05; ×30 = 0,051 ≥ 0,05 → revogação; original
  intacto por `record_hash`; cadeia `supersedes_seq`;
  `verify_integrity()` ok; sem perda não revoga),
  `TestR1BrutoNuncaDecide` (F-R1-1: bruto 0,04 reprova;
  `r1_passou` com falha fechada; summary traz corrigido e Holm).

## 3. E11 (P-23)

- `learning/lab.py::validate_evaluation_set`: gate de atomicidade
  — N do R1 único no conjunto (mistura recusa decisão, falha
  fechada), `family_m` único, e conferência com o livro-razão
  quando `window_id` é dado. Devolve o N comum.
- **Pendente (fora do meu escopo de arquivos):** a chamada do
  gate dentro de `learning/selector.py` (`check_criteria` /
  `check_criteria_forward`) — eu NÃO posso tocar em
  `selector.py`. O gate existe e é testado no lab; a fiação no
  seletor pertence ao dono de SEL-2. Até lá, o seletor NÃO recusa
  conjuntos mistos sozinho.
- Testes: `TestAtomicidadeE11` (4 testes, incluindo
  `run_experiment` com N divergente do livro-razão recusado sem
  gravar nada).

## 4. E2 (P-22)

- `strategies/walkforward.py`: constantes `WF_1H = (4320, 2160)`
  e `WF_1D = (250, 125)` + `wf_sizes_for(timeframe)`.
- `learning/lab.py`: `LabConfig` ganha `wf_1h_*`/`wf_1d_*`
  (congelados); `wf_train_size`/`wf_test_size` None = usar o par
  congelado do timeframe (um valor explícito continua sendo o
  tamanho efetivo — é o que `learning/simulation.py` e os testes
  de simulação usam em dados sintéticos). Descritor e
  `result_summary` registram os pares congelados E os tamanhos
  efetivos. Mudar o congelamento produz experimento novo.
- `docs/RELATORIO_FASE3.md` §3.2 corrigido (R1 100.000; WF por
  timeframe; livro-razão; corrigido/Holm no resumo; vocabulário
  `forward`).
- **Decisão de implementação registrada:** o congelamento é
  registrado, não imposto por recusa em `run_experiment` — impor
  recusa quebraria `learning/simulation.py` (fora do meu escopo),
  que passa tamanhos pequenos por job em dados sintéticos. Se o
  Atlas quiser a recusa, ela deve entrar junto com a revisão de
  `simulation.py`.
- Testes: `TestForwardVocabularioE2` em `test_learning_lab.py`
  (1d resolve (250,125); 1h resolve (4320,2160)); literais do
  descritor em `TestDeterminismo`/`TestIdentidadeE1` atualizados
  (N=100.000 + 4 chaves novas).

## 5. Holm (P-25)

- `learning/lab.py::holm_adjusted_pvalues` (envolve
  `strategies.metrics.holm_adjust`) e `r1_pvalue_holm` no
  `result_summary` e no retorno de `run_experiment`: Holm sobre
  os R1 p-valores das avaliações do mesmo segmento e mesma
  família já registradas, mais este experimento. Bonferroni
  (`r1_pvalue_corrigido`) continua decisivo; Holm nunca decide.
- **Limitação declarada:** o Holm registrado é o da família
  PARCIAL até aqui (a família cresce até o fechamento da janela;
  o Holm definitivo é recalculado no fechamento) e cobre só os
  R1 p-valores — o binomial fica fora por ser métrica
  complementar (BIN-1). Isso responde parcialmente a F-R1-3 (o
  Holm sobre os 2m valores-p exigiria a família binomial, que
  não existe no lab por decisão BIN-1).
- Testes: `TestHolmReportado` (helper confere com `metrics`;
  primeiro registro Holm == bruto; segundo registro confere
  com `holm_adjust([p1, p2])`).

## 6. WF-1

- `strategies/walkforward.py`: `rows_needed_for_windows`,
  `wf_arithmetic_by_market` e docstring com a aritmética por
  mercado (17.530 linhas; 2,00 anos BTC 1h; 48,0 anos 1d cripto;
  69,6 anos 1d B3) e a perda metodológica dos blocos (blocos
  repartem trades de um único backtest global — testam
  consistência do RESULTADO, não do PROCESSO DE GERAÇÃO DE
  SINAL; A8 é substituto parcial do WF, nunca equivalente).
- `docs/FASE4_ARQUITETURA_TECNICA.md` §8.1 A8 corrigido (69,6
  anos para B3; perda dos blocos declarada). Não há mais "48
  anos" sem qualificador de mercado sustentando o valor errado.
- Testes: `TestWF1Arithmetic` em
  `tests/test_strategies_walkforward.py` (4 testes, incluindo
  17.280 sem warm-up — o valor errado da resposta à §15,
  F-R1-7).

## 7. Vocabulário `forward` (P-08)

- `learning/lab.py`: `_ALLOWED_SEGMENTS` inclui `"forward"`;
  validação extraída para `_validate_segment`. Só definição/
  aceitação do valor: nenhum experimento forward foi executado
  e nenhuma coleta existe. Teste:
  `test_forward_e_vocabulario_aceito` (forward aceito; holdout
  e inválido recusados).

## 8. Custo da mudança de default

O default N=100.000 deixa cada `run_experiment` com trades
~4 s mais lento no R1 (medido: 7 trades sintéticos, 4,2 s).
A suíte completa ficou mais lenta que o baseline da Etapa 1
(26,3 s) — ver §9. Nenhum teste foi "acelerado" com N pequeno
por default: os testes do lab exercem o default novo; só os
testes de família/Holm usam `r1_n_sims=100` explícito com
janela declarada no mesmo N.

## 9. Verificação

- Testes novos: `tests/test_exp0_r1.py::TestA7Piso` (4),
  `tests/test_learning_family.py` (18),
  `tests/test_strategies_walkforward.py::TestWF1Arithmetic` (4),
  `tests/test_learning_lab.py::TestForwardVocabularioE2` (3).
- Testes afetados atualizados: literais do descritor em
  `test_learning_lab.py` (`TestDeterminismo`,
  `TestIdentidadeE1`); contagem de tabelas em
  `test_learning_monitor.py` (15 → 16, pela tabela nova U17).
- Suíte completa (runner `/tmp/run_baseline_etapa1.py`, os 2
  testes do holdout excluídos antes de executar, nunca
  executados): **686 testes, 216,9 s, 2 falhas** — (a)
  `test_structure` (streamlit, PRÉ-EXISTENTE no baseline da
  Etapa 1, D-X1, fora do meu escopo); (b) contagem de tabelas
  no monitor (15 vs 16 — causada pela tabela nova U17, corrigida
  no teste após a rodada e re-verificada isoladamente; a
  re-rodada completa confirmou só a falha pré-existente).
  Erros 0, skipped 0.
- Banco real nunca escrito; holdout nunca lido; `git diff`
  restrito aos arquivos autorizados; sem push.

## 10. Pendências deixadas (não são defeitos meus — são limites de escopo)

1. Fiação do gate E11 em `learning/selector.py` (dono: SEL-2).
2. Recusa de WF fora do congelamento em `run_experiment`
   (exigiria revisar `learning/simulation.py`).
3. Holm definitivo da janela no fechamento (recalcular sobre a
   família completa; hoje o registrado é o parcial até aqui).
4. Holm sobre os 2m valores-p (F-R1-3) — bloqueado por BIN-1
   (binomial complementar, sem família no lab).
