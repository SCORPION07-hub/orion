# Relatório da Fase 3 — Núcleo de Inteligência do ORION

**Status: implementação concluída, aguardando auditoria final (Debi).**
Data: 08/12/2026. Coordenador de implementação: subagente coordenador (revisado pela Debi).

## 1. Resumo

A Fase 3 construiu o núcleo de aprendizado do ORION em um pacote novo e
isolado (`learning/`), sem modificar `core/`, `strategies/`,
`indicators/`, `data/`, `risk/` ou qualquer dado histórico. As 7 subfases
foram implementadas, testadas e commitadas:

| Subfase | O que foi construído | Testes novos | Commit |
|---|---|---|---|
| 3.1 | `learning/context.py` — contextualizador ctx-v1 | 21 | `32a9f1f` |
| 3.2 | `learning/lab.py` + `learning/adapters.py` — laboratório | 18 | `b770378` |
| 3.3 | `learning/engine.py` — motor de aprendizado | 18+1 | `82c4f6f` |
| 3.4 | `learning/selector.py` — seletor inteligente | 32 | `f5d5838` |
| 3.5 | `learning/monitor.py` + `reports/cycle.py` — monitoramento | 29 | `3422626` |
| 3.6 | `learning/evolution.py` — evolução (Nível 2) | 12 | `c53f102` |
| 3.7 | `learning/simulation.py` — simulação contínua | 3 | `6ca0bfc` |
| — | Primeira carga (script + correções do motor/contexto/lab) | — | `4439311` |

**Suíte completa: 580/580 testes OK (446 da Fase 2 + 134 novos), 25 s.**
Legacy: 14/14 OK.

## 2. Arquitetura final

```
learning/
├── __init__.py        # pacote; nenhum acesso a core/strategies/risk além dos adaptadores
├── context.py         # 3.1 contextualizador (ctx-v1 congelado)
├── adapters.py        # 3.2 pontes para backtest/walkforward/r1/bootstrap/metrics
├── lab.py             # 3.2 laboratório de validação
├── engine.py          # 3.3 motor de aprendizado
├── selector.py        # 3.4 seletor inteligente (recomenda; não opera)
├── monitor.py         # 3.5 monitoramento e detecção de degradação
├── evolution.py       # 3.6 evolução Nível 2 (só propõe)
└── simulation.py      # 3.7 orquestração do ciclo completo
reports/cycle.py       # relatório textual/JSON por rodada (sem painel visual)
scripts/primeira_carga_fase3.py  # primeira carga: reexecução EXP-1/EXP-2 no dev
```

Princípios mantidos: nenhuma tabela nova; nenhuma estratégia alterada;
nenhuma operação real; o seletor só recomenda; a evolução só propõe;
o holdout nunca é aberto (o laboratório e a simulação recusam
`segment="holdout"` antes de qualquer trabalho); tudo que é simulado
tem `origin="simulada"`.

## 3. O que cada módulo faz (e as decisões de interface)

### 3.1 Contextualizador (`learning/context.py`, ctx-v1 congelado)
- ADX Wilder período 14 (suavização `ewm(alpha=1/14, adjust=False,
  min_periods=14)`); regime só pelo ADX: `> 25,0` → `tendencia`,
  `≤ 25,0` → `consolidacao`, NaN → `indefinido`.
- Volatilidade realizada: desvio-padrão amostral (ddof=1) dos
  log-retornos, janela 20; `None` com < 20 valores.
- `volume_ratio` = volume / SMA(volume, 20); `None` quando a SMA é 0
  ou indefinida (nunca infinito). Sem mediana in-sample.
- `compute_context_frame(df)` é pura; `build_contexts(df, symbol,
  timeframe, warm_up=250)` devolve um `MarketContext` por linha após
  o warm-up; `record_contexts(memory, ...)` grava com dedup por
  `(symbol, timeframe, as_of)` — **em uma única transação** (correção
  do coordenador: sem isso, 17.544 contextos de BTC 1h levavam ~4 min;
  com o lote, a primeira carga inteira levou 24 s).

### 3.2 Laboratório (`learning/lab.py`, `learning/adapters.py`)
- `LabConfig`: custos 0,1%/lado + 5 bps slippage, warm-up 250
  (mínimo 200), capital inicial 10.000, R1 100.000 simulações/seed 42
  (A7-1, Fase 3 Etapa 2, P-13 — antes 1.000),
  bootstrap 10.000 resamples/seed 7, WF congelado por timeframe
  (E2, P-22): 1h (4320, 2160) e 1d (250, 125) — registrados no
  descritor e no `result_summary` (`wf_1h_*`/`wf_1d_*`).
  O livro-razão da família (U17, `family_ledger`) é a única fonte
  de verdade do `m` por janela (R-FAM: m=14 nos registros
  históricos, m=15 para decisões futuras); o `result_summary`
  traz ainda o R1 corrigido ×2m (decisivo) e o Holm reportado
  (nunca decisório).
- Identidade determinística: `experiment_id = uuid5(namespace,
  sha256(canonical_json(descritor)))`; descritor = hipótese + segmento
  + método + custos + commit git + manifesto dos dados.
  Reexecução do mesmo experimento é recusada como
  `DuplicateExperimentError`.
- `register_hypothesis` registra a hipótese pré-registrada (estado
  inicial `"proposta"`). `run_experiment` valida antes de escrever
  (segmento ∈ {desenvolvimento, validacao}, hipótese registrada e
  pré-registrada, warm-up, versão registrada, duplicata) e persiste
  experimento + avaliação + trades numa **única** `memory.transaction()`,
  com rechecagem de duplicata dentro da transação.
- Pré-registro endurecido (correção do coordenador): a data que vale é
  a **registrada na memória** (`stored["preregistered_at"]`), não a do
  objeto recebido — o chamador não pode retroagir o pré-registro com
  objeto forjado.
- Segmento "forward" aceito no vocabulário (P-08, emenda aditiva) —
  só a definição/aceitação do valor; nenhum experimento forward é
  executado e nenhuma coleta forward existe nesta fase.
- `r1_eval` devolve o p-valor **bruto** (a correção é do seletor);
  seeds `base + offset·n_sims + i`. `bootstrap_eval` devolve `None`
  com < 12 meses. `metrics_from_result` e `trades_to_records`
  (`origin="simulada"`) ligam o laboratório às APIs existentes.

### 3.3 Motor de aprendizado (`learning/engine.py`)
- `aggregate_by_regime`: agrega trades por célula (regime × combinação);
  trades sem contexto vão para `sem_contexto`, fora das células.
- `learn()`: aprendizado global + por regime com ≥ 5 trades; confiança
  `"alta"` só com n ≥ 30 **e** bootstrap `ci_low > 0` **e** avaliação em
  `validacao`, senão teto `"media"`; n < 30 → `"baixa"`. Dedup por
  título + statement.
- `propose_hypotheses()`: só de aprendizados media/alta com evidência
  positiva; hipótese de regime só com ≥ 30 trades na célula; hipótese
  global só com ≥ 30 trades no total.
- **Correção do coordenador (PF em moeda):** o PF da avaliação
  (`strategies/metrics.profit_factor`) usa PnL em moeda
  (`exit_capital − entry_capital`, composto), enquanto a agregação do
  motor somava retornos percentuais — o aprendizado citava PF 0,81 vs
  avaliação 0,79 (TrendRSI BTC 1h) e 1,46 vs 1,31 (MACD). Agora o PF
  das células é calculado a partir do PnL em moeda, e o aprendizado
  **global** usa sempre as métricas da avaliação de referência. Teste
  de regressão em `tests/test_learning_engine.py`
  (`TestPfConsistency`): com capital composto, PF por soma de retornos
  2,00 vs PF em moeda 1,82 — o aprendizado cita 1,82.

### 3.4 Seletor (`learning/selector.py`)
- `evidence_table`: visão **derivada** (consulta, não tabela). Linha
  global = avaliação mais recente por combinação; linhas por regime
  com n/expectância/PF/win_rate dos trades; R1/bootstrap/WF herdados
  da global.
- `check_criteria`: 8 critérios conjuntivos da §7.2 (expectância > 0
  com IC 90% bootstrap inferior > 0; PF > 1,2; R1 p corrigido
  `min(1, p·2·family_m) < 0,05`; WF PF > 1 em ≥ 4/6 janelas; drawdown
  < 30%; ≥ 30 trades no total para aprovação global; custos incluídos;
  ≥ 30 trades por célula só para afirmações sobre aquele regime).
  `REPROVADA` na biblioteca força `sem_evidencia`.
- `recommend`: aprovadas ordenadas por bootstrap `ci_low` desc,
  desempate PF desc; `VALIDADA` → `recomendar`, demais estados →
  `simular`, nenhuma → `ficar_de_fora`. Célula < 30 trades →
  `regime_evidence: "sem evidencia"`.
- **Com os dados atuais: `ficar_de_fora` para tudo** (15 combinações,
  7 pares símbolo/timeframe) — nenhum critério é satisfeito.

### 3.5 Monitoramento (`learning/monitor.py`, `reports/cycle.py`)
- `snapshot_performance` a partir da avaliação mais recente (zerado
  sem avaliação); `detect_degradation` (regras v1: crítica se a
  expectância vira negativa ou o drawdown sobe +10 pp; atenção se
  PF < 1,0 com baseline > 1,2 ou a expectância cai > 50%);
  `write_monitoring_report` (nome `monitoramento_<AAAAMMDD_HHMMSS>`,
  com contagens das 15 tabelas e `verify_integrity(persist=False)`).
- `write_cycle_report` (JSON + TXT; versiona o nome `_2`, `_3`… em
  vez de sobrescrever). Sem painel visual nesta fase.

### 3.6 Evolução (`learning/evolution.py`, Nível 2)
- `propose_from_learnings`: só de aprendizados de confiança media/alta;
  statement falsificável no formato "Em <escopo>, <efeito> quando
  <condição>, medido por <métrica>"; critérios declarados (incl. ≥ 30
  por célula quando regime-específico); dedup por statement;
  `max_proposals` prioriza `"alta"`. **Só propõe; nada é alterado.**

### 3.7 Simulação contínua (`learning/simulation.py`)
- `run_cycle(memory, jobs, lab_config, as_of, report_dir)` orquestra:
  contextualizar → experimentar (laboratório) → aprender (motor) →
  propor (evolução) → recomendar (seletor) → monitorar (snapshots +
  relatório). Recusa `segment="holdout"` antes de qualquer trabalho;
  reexecução da mesma rodada não duplica experimentos.
- Testes: 3/3 (ciclo completo em série sintética, recusa de holdout
  sem nenhuma escrita, idempotência da segunda rodada).

## 4. Participação de subagentes e revisão do coordenador

Seis subagentes especialistas trabalharam em paralelo (contexto,
lab/estatística, motor/seletor, monitor/evolução, testes/qualidade).
**Nenhum trabalho entrou no produto sem revisão do coordenador:**
li o código de cada módulo e rodei seus testes eu mesmo. Aprovados
todos, com três correções minhas (descritas na §3): pré-registro
contra a linha armazenada (lab), lote em transação única
(contexto) e PF em moeda + métricas da avaliação no global (motor).
Nenhum subagente fez commit; todos os commits são do coordenador,
um por subfase.

## 5. Primeira carga — reexecução de EXP-1/EXP-2 no desenvolvimento

Script: `scripts/primeira_carga_fase3.py` (uso:
`.venv/bin/python scripts/primeira_carga_fase3.py [--db PATH]
[--no-checkpoint]`; o padrão é o banco real). Fluxo: pré-verificação
→ 7 séries (truncadas no holdout) → contextos → hipóteses de
REPLICAÇÃO (origem `"humano"`) → reexecução EXP-1/EXP-2 só no dev
com comparação de regressão a 1e-9 (aborta em qualquer divergência)
→ `engine.learn()` + `propose_hypotheses()` → seletor → monitor →
pós-verificação → checkpoint.

### 5.1 Ensaio em banco temporário (07/12/2026)
Banco `~/workspace/.orion-test-tmp/ensaio-carga/orion_memory.sqlite`
(semeado com `scripts/seed_library.py`, git_commit='37afc6c').
Sucesso em 24 s; segunda execução no mesmo banco provou idempotência
(15/15 experimentos `ja_existia=True`, 0 contextos/aprendizados/
hipóteses novos, +7 recomendações e +15 snapshots por rodada, por
desenho). Relatório:
`storage/reports/primeira_carga_fase3_2026-12-08_ensaio.json`.

Bug encontrado no ensaio e corrigido antes da carga real: o script
chamava `recommend()` uma vez por combinação (15 vezes, duplicando
por par) — corrigido para uma vez por (símbolo, timeframe) = 7
recomendações. Também corrigidos: a chave do JSON EXP-2
(`"TrendRSI-Breakout V2"`) e a função `_manifest_segmento` apagada
acidentalmente por uma edição (corpo órfão após `return` — restaurada).

### 5.2 Carga no banco real (08/12/2026)
- Pré-verificação: **15 linhas** (3 approvals, 3 versões, 3 estados,
  6 relatórios de integridade), `verify_integrity()` = **ok**
  (chain_ok, checkpoint_ok).
- **15 experimentos, zero erros de regressão** (todos os n_trades,
  total_return, R1 e bootstrap dentro de 1e-9 dos valores de EXP-1/EXP-2).
- Pós-verificação: **ok, 21.922 linhas**; checkpoint
  **`67a164b8-38a1-45bb-8b3c-1407e0c0214d`**, publicação
  `df1328c9a1e4dd1d3d00d79d4e876b31edc96fb2`.
- Âncora externa verificada: **OK** (manifesto × espelho iguais;
  as 4 publicações existem no git log).
- Verificação pós-checkpoint: ok, 21.923 linhas (a +1 é o relatório
  da própria verificação — comportamento documentado da memória).
- Relatório: `storage/reports/primeira_carga_fase3_2026-12-08.json`.

Contagens (antes → depois): contexts 0 → 21.014; hypotheses 0 → 17;
hypothesis_states 0 → 17; experiments 0 → 15; trades 0 → 779;
evaluations 0 → 15; learnings 0 → 28; recommendations 0 → 7;
performance 0 → 15. Intocados: approvals 3, versions 3, states 3
(e approval_consumptions continua 0 — as 3 aprovações da semente não
têm vínculo e não autorizam operações novas, como na Fase 2).

### 5.3 Resultados reexecutados (desenvolvimento, custos 0,1% + 5 bps, warm-up 250)

| Combinação | Trades | Retorno total | PF | R1 p | WF (PF>1) |
|---|---:|---:|---:|---:|---:|
| BTC 1h TrendRSI | 379 | −0,536437 | 0,7883 | 0,5055 | 1/6 |
| BTC 1h MACD | 72 | +0,482715 | 1,3090 | 0,2517 | 2/6 |
| BTC 1h TrendRSI-Breakout V2 | 224 | −0,443137 | 0,7277 | 0,7433 | 2/6 |
| BTC 1d TrendRSI | 16 | +0,947841 | 2,0518 | 0,1528 | 2/3 |
| BTC 1d MACD | 4 | +0,488206 | 2,6812 | 0,7283 | 2/3 |
| ETH 1d TrendRSI | 16 | +0,340843 | 1,3161 | 0,3457 | 2/3 |
| ETH 1d MACD | 4 | +0,441894 | 2,7744 | 0,4246 | 1/3 |
| PETR4 TrendRSI | 14 | −0,409661 | 0,1894 | 0,9940 | 0/2 |
| PETR4 MACD | 2 | −0,127133 | 0,0112 | 0,6144 | 0/2 |
| VALE3 TrendRSI | 12 | −0,202757 | 0,4572 | 0,7692 | 1/2 |
| VALE3 MACD | 4 | −0,095299 | 0,6882 | 0,4256 | 1/2 |
| HGLG11 TrendRSI | 13 | +0,046486 | 1,3883 | 0,5624 | 2/2 |
| HGLG11 MACD | 4 | +0,049602 | 3,2052 | 0,5564 | 1/2 |
| MXRF11 TrendRSI | 13 | +0,041520 | 1,4500 | 0,6364 | 2/2 |
| MXRF11 MACD | 2 | +0,090269 | 3,1469 | 0,7842 | 2/2 |

**28 aprendizados; 2 hipóteses motoras** — MACD BTC 1h global e MACD
BTC 1h em consolidação (as únicas com evidência positiva e ≥ 30
trades). Propor validação é a postura científica correta: EXP-1
deixou o MACD em INVESTIGAÇÃO; nenhuma estratégia foi aprovada.
**Seletor: 7/7 `ficar_de_fora`.** O ORION continua sem estratégia
aprovada para gerar sinais de operação.

> **Nota de correção (Wave 2a, 10/12/2026 — I-13/D-32):** (1) a linha
> MACD ETH 1d dizia WF **2/3**; o banco diz **1/3** (`experiments`
> seq 7, `result_summary_json`: `wf_windows_pf_gt_1 = 1` — verificado
> no banco real, `mode=ro`; as outras 14 linhas conferem coluna a
> coluna). Nenhum veredito muda. (2) Esta seção, escrita em
> 08/12/2026, omite o B5: 14 dos 28 aprendizados citados aqui foram
> corrigidos pelo pacote de erratas B5 executado em 11/12/2026
> (commit `8abc76f`, `docs/B5_ERRATAS_CANONICAS.json`,
> `docs/FASE3_ETAPA1_B5_ERRATAS_EXECUCAO.md`) — os 14 afirmavam
> "com evidência de vantagem" sem IC positivo — e a premissa das 2
> hipóteses motoras (MACD BTC 1h, IC negativo) foi revisada (B5b).
> Leia esta seção com o pacote de erratas: "únicas com evidência
> positiva" era o veredicto do motor antes da correção, não o
> veredicto corrigido.

## 6. Auditoria final (coordenador)

- Suíte completa: **580/580 OK**, legacy 14/14.
- Banco real (somente leitura): veredicto **ok**, 21.923 linhas,
  chain_ok, checkpoint_ok; âncora externa **OK**.
- `git diff 8f36eca..HEAD`: **nenhuma** alteração em `core/`,
  `strategies/`, `indicators/`, `data/`, `risk/`, `dashboard/` ou
  `config/` — só `learning/`, `reports/`, `scripts/primeira_carga_fase3.py`,
  `tests/` e `docs/memory_checkpoints.json` (manifesto do checkpoint).
- Nenhuma chamada a `open_holdout` em `learning/` ou no script;
  nenhum uso de `risk/`; nenhum teste abre o banco real (só
  menções em docstrings); "holdout" em `learning/` aparece apenas
  em recusas e na documentação da limitação forward.
- Integridade: todos os aprendizados/hipóteses/recomendações têm
  `evidence_refs` reais; cadeia de hashes íntegra em todas as
  verificações (ensaio, carga, pós-checkpoint, auditoria).

## 7. Desvios do plano com justificativa

1. **PF do motor em moeda** (§3.3): o plano não especificava a base do
   PF na agregação; a divergência foi encontrada no ensaio e corrigida
   para a base da avaliação (fonte autoritativa), com teste de regressão.
2. **`record_contexts` em lote** (§3.1): sem isso a primeira carga era
   inviável em tempo (~4 min só para BTC 1h); mesma semântica, uma
   transação por lote.
3. **Pré-registro contra a linha armazenada** (§3.2): endurecimento de
   segurança metodológica; sem mudança de API.
4. **Recomendações por par, não por combinação** (§5.1): bug do script
   de carga, corrigido antes da carga real.
5. **Sem painel visual** (§3.5): conforme o plano — só JSON + TXT.

## 8. Limitações conhecidas e recomendações

1. **Rodada forward real pendente (3.7):** a simulação contínua está
   implementada e testada (sintético + desenvolvimento), mas não há
   dados novos para uma rodada forward — o histórico de 4 anos termina
   no período do holdout (dev dez/2023–dez/2025, holdout
   dez/2025–dez/2026), e coletar dados "novos" agora cairia na janela
   do holdout. A primeira rodada ao vivo aguarda dados posteriores ao
   fim da janela do holdout.
2. **Nenhuma estratégia aprovada:** o seletor recomenda
   `ficar_de_fora` para tudo; as 2 hipóteses motoras (MACD BTC 1h)
   propõem validação, não operação. A variante experimental com
   hipótese pré-registrada continua dependendo de autorização do
   Atlas/Kaua.
3. **Holdout parcialmente exposto** (herdado da Fase 2): novas
   validações devem ser forward/paper; o holdout continua fechado.
4. **Bootstrap com < 12 meses devolve `None`:** combinações com poucos
   meses avaliados não têm IC — comportamento declarado no plano.
5. **R1 corrigido no seletor, não no lab:** o lab devolve o p-valor
   bruto; a correção Bonferroni/Holm (família 2m) é aplicada no
   `check_criteria`. Documentado nas interfaces.
6. **Monitoramento v1:** detecção de degradação com regras simples
   (expectância, PF, drawdown); sem painel visual.
7. **Próxima auditoria:** a Fase 3 aguarda auditoria do Atlas
   (nova revisão; o veredito anterior do Luffy, NÃO VERIFICADO,
   permanece até ela) antes de qualquer declaração de conclusão —
   como na Fase 2.
   **Ressalva registrada:** o Atlas audita decisões que ele próprio
   propôs; não há auditor independente neste ciclo — a independência
   repousa em Kaua como autoridade final.
   *(Errata documental G-LUFFY, 10/12/2026, decisão P-01: o Luffy
   saiu da operação em 08/12/2026; o texto original dizia
   "auditoria independente (Luffy)".)*
