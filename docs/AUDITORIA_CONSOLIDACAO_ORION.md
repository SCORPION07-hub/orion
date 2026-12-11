# AUDITORIA E CONSOLIDAÇÃO DO ORION — Relatório Final

**Operação de Auditoria e Consolidação do ORION**
**Data:** 10/12/2026 · **HEAD auditado:** `104bc33` (`104bc33abd17a723663e1dcb663dacd09fc47271`)
**Repositório:** `~/workspace/orion`
**Natureza:** exclusivamente diagnóstica e de consolidação. Nenhum arquivo existente
foi modificado, nenhuma migração executada, nenhum commit feito, nenhum código
implementado, nenhum acesso ao holdout (`storage/history_4y/`) em nenhuma hipótese.
O banco real foi lido apenas em `mode=ro`; reproduções foram feitas sobre cópias
em `/tmp/audit_consolidacao/`.

> **VERSÃO COMPLETA — 6 de 6 seções.** Este relatório foi montado com todas as
> seções de especialistas: Seção 1 (código/arquitetura/testes/docs), Seção 2
> (banco/dados), Seção 3 (estratégias/backtests), Seção 4 (rigor científico),
> Seção 5 (aprendizado/risco) e Seção 6 (revisão dos problemas conhecidos).
> Nenhum bloco "EM CURSO" permanece. A montagem foi feita por ordem de aceleração
> (Kauã, 10/12/2026) em duas passadas: a primeira com 5 seções e esta, final,
> com a Seção 4 integrada.

## Escopo

Auditoria completa do ORION em HEAD `104bc33`: código-fonte, arquitetura, testes,
documentação, banco de dados (`storage/memory/orion_memory.sqlite`), integridade dos
registros, dados de mercado (2 anos), estratégias, hipóteses, backtests, aprendizado,
adaptação, gestão de risco e re-verificação item a item dos 63 problemas conhecidos
da Etapa 1, dos 20 upgrades (U01–U20), dos problemas A3/A7/A4/A10 e E1–E17, das
7 fragilidades estatísticas (F-R1-1–F-R1-7), das 12 decisões do Atlas e das 52
decisões pendentes (P-01–P-52).

## Restrições cumpridas

- Nenhum arquivo existente modificado; nenhum commit; nenhuma migração.
- Banco real somente em `mode=ro` (ou via API de backup para cópias em `/tmp`).
- `storage/history_4y/` (holdout) não foi lido, listado nem usado em nenhuma hipótese
  por nenhum especialista — os nomes de arquivos dele que aparecem neste relatório
  vêm apenas de referências em código-fonte e documentos.
- O único arquivo novo criado dentro do repositório por esta operação é este relatório
  (`docs/AUDITORIA_CONSOLIDACAO_ORION.md`), não commitado.

## Método

Seis rascunhos de especialistas, lidos integralmente e consolidados nesta passada:

| Seção | Especialista | Rascunho | Conteúdo |
|---|---|---|---|
| S1 | Especialista 1 | `/tmp/audit_consolidacao/sec1_codigo_arquitetura.md` | Código, arquitetura, testes, docs — 29 itens (S1-01–S1-29) |
| S2 | Especialista 2 | `/tmp/audit_consolidacao/sec2_banco_dados.md` | Banco, integridade, dados — 14 problemas (P-01–P-14) |
| S3 | Especialista 3 | `/tmp/audit_consolidacao/sec3_estrategias_backtests.md` | Estratégias, hipóteses, backtests — 14 itens (S3-01–S3-14) |
| S4 | Especialista 4 | `/tmp/audit_consolidacao/sec4_rigor_cientifico.md` | Rigor científico e estatístico — 17 achados (S4-01–S4-17); veredito: o ORION hoje NÃO consegue identificar vantagem estatística |
| S5 | Especialista 5 | `/tmp/audit_consolidacao/sec5_aprendizado_risco.md` | Aprendizado, adaptação, risco — B5 + SEC5-01–SEC5-14 |
| S6 | Especialista 6 | `/tmp/audit_consolidacao/sec6_problemas_conhecidos.md` | Problemas conhecidos — 63 problemas, 20 upgrades, A3/A7/A4/A10, E1–E17, F-R1-1–F-R1-7, 12 decisões do Atlas, P-01–P-52, NOVO-1–NOVO-6 |

**Regras de consolidação aplicadas.** (1) Deduplicação: o mesmo problema citado por
vários especialistas aparece uma única vez, com todas as evidências reunidas e
referências cruzadas às seções de origem. (2) Classificação única de gravidade:
bloqueador / importante / menor — quando dois rascunhos divergiram na gravidade,
a divergência está registrada no Apêndice A e a classificação consolidada indicada.
(3) Nenhum número que não esteja nos rascunhos ou que não tenha sido conferido
nesta passada. (4) Quando dois rascunhos divergem num número, a divergência está
registrada explicitamente (Apêndice A) em vez de resolvida silenciosamente.
(5) "Fato verificado" = trecho de código, saída de comando ou número reproduzido,
sempre com `arquivo:linha`. Hipótese é marcada como tal.

**Convenção de IDs consolidados.** Cada problema consolidado recebe um ID próprio:
**B-01–B-12** (bloqueadores), **I-01–I-68** (importantes), **M-01–M-25** (menores).
A tabela consolidada (§2.1) traz, para cada um, a seção de origem e o ID conhecido
correspondente (B#, A#, E#, I#, U#, H#, P-#, F-R1-#) quando houver, ou **NOVO**.

## Veredito em uma frase

O ORION tem um motor de backtest causal e verificado, uma memória íntegra e um
seletor que acerta ao ficar de fora — mas **nenhuma estratégia tem evidência de
vantagem, o motor de aprendizado afirma vantagem sem intervalo de confiança
(B5, intacto), a identidade de experimento não cobre os parâmetros que mudam o
resultado (E1), o gate do holdout não é imposto na camada de dados (H1), e
nenhum dos 63 problemas conhecidos foi corrigido**: entre o HEAD da Etapa 1
(`417559d`) e o HEAD atual (`104bc33`), só 3 arquivos mudaram — todos
documentação, zero código. Veredito científico da Seção 4: **o ORION hoje NÃO
consegue identificar vantagem estatística** — a cadeia detectora está quebrada em
três elos independentes (o teste de significância não pode passar com N=1.000;
o motor ignora a incerteza; não existe validação fora da amostra). O que ele
consegue, com rigor, é *rejeitar* — e ficar de fora.

---

# Entrega 1 — Estado real do ORION

## 1.1 O que o ORION é hoje (verificado)

- **Código:** arquitetura modular real — `config/`, `core/` (contratos C1–C15,
  memória append-only com hash chain, governança, biblioteca), `data/` (coleta,
  histórico, 4 fontes), `indicators/` (11 colunas), `strategies/` (3 estratégias,
  backtest causal, walk-forward, R1, bootstrap), `learning/` (lab, motor, seletor,
  evolução, monitor, simulação), `risk/` (órfão — ver B-09/I-09), `dashboard/`
  (inexistente — só uma docstring), `reports/` (só `cycle.py`), `scripts/` (13).
- **Testes:** **580 testes, 0 falhas, 0 skips, 25,9 s** (`.venv/bin/python -m unittest
  discover -s tests`; contagem por arquivo soma 580 métodos — confere com o runner).
- **Banco:** `storage/memory/orion_memory.sqlite`, 8.187.904 bytes, 1.999 páginas,
  journal WAL, `user_version` 1. **21.927 linhas em 17 tabelas; 21.923 nas 15
  append-only.** Contagens: contexts 21.014; hypotheses 17; experiments 15;
  evaluations 15; trades 779; learnings 28; recommendations 7 (todas `ficar_de_fora`);
  strategy_versions 3; integrity_reports 7; analysis_reports 0; approval_consumptions 0.
  Última escrita: 08/12/2026 02:30 (checkpoint `67a164b8`). Nada escrito depois.
- **Integridade:** `PRAGMA integrity_check` = `ok`; `foreign_key_check` vazio;
  `verify_integrity(persist=False)` sobre cópia: verdict `ok`, 21.923 linhas,
  `chain_ok=True`, `checkpoint_ok=True`, **0 mismatches de hash**. Triggers
  anti-UPDATE/DELETE presentes nas 15 tabelas append-only (30 triggers).
- **Dados de mercado (2 anos, `storage/history/`):** 7 arquivos, todos conferidos
  linha a linha, sem duplicatas de timestamp, sem OHLC inválido, sem close NaN,
  sem volume negativo: BTC 1h 17.519 linhas (Coinbase), BTC 1d 729, ETH 1d 729,
  HGLG11/MXRF11 1d 498 cada (Yahoo, `adjusted` = retorno total), PETR4/VALE3 1d
  496 cada (Brapi, `price_only` = só preço). Origem e horário registrados em cada
  manifesto; gaps de B3/FIIs documentados (9 gaps / 12 períodos faltantes).
- **Janela usada:** tudo o que foi avaliado está na janela de desenvolvimento
  (dez/2023–dez/2025). Contextos BTC 1h 17.544 (2023-12-06T20:00Z a 2025-12-06T19:00Z);
  nenhum trade com `entry_time` após 2025-12-06; nenhum contexto com `as_of` após
  2025-12-06T19:00Z. Os 20 contextos "após 2025-12-06" são as horas 01:00–19:00 de
  06/12/2025, dentro do dev — não é vazamento.
- **Estratégias:** só 3 existem no código — TrendRSI v1.0.0 (**REPROVADA**),
  MACD v1.0.0 (**EM INVESTIGACAO**), TrendRSI-Breakout v2.0.0 (**REPROVADA**).
  15 avaliações, todas `segmento=desenvolvimento`, `walk_forward_lab`,
  `fee_pct=0,001`, `slippage_bps=5`, `warm_up=250`, `r1_n_sims=1000`,
  `family_m=14` (exceto EXP-2, `m=1`).
- **Resultados (15 avaliações, desenvolvimento):** nenhum R1 p-valor < 0,05 nem
  antes da correção (menor: 0,1528, TrendRSI BTC 1d); após a correção do seletor
  (`p×2m`) todos os corrigidos são 1,0. Nenhum bootstrap IC 90% tem limite inferior
  > 0 (os 6 existentes; os outros 9 são `NULL`). 12 das 15 avaliações têm < 30
  trades. **Nenhuma célula passa nos 8 critérios conjuntivos do seletor: 7/7
  `ficar_de_fora`.** O candidato mais próximo, MACD BTC 1h, falha em 4 critérios
  (expectância/IC, R1 p=0,2517 → corrigido 1,0, WF 2/6, drawdown 36,5% ≥ 30%).
- **O MACD BTC 1h (único "INVESTIGAR"):** +48,27%, PF 1,31, 72 trades — mas
  top 3 vencedores = 37,9% do lucro bruto (top 5 = 52,5%); **sem o top 3, o P&L é
  −R$ 2.913** (de +R$ 4.827 com eles); walk-forward depende de uma única janela
  (01/09–30/11/2024: +47,28%, PF 134,50); mediana das janelas −3,15%; 4 das 6
  janelas negativas. Underperforma o B&H do período (+104,38%) em 56 pp.
- **TrendRSI BTC 1h:** 379 trades, −53,64%, PF 0,79 — perdeu 53,6% num período em
  que comprar-e-segurar ganhou 104,4% (underperformance de 158 pp). V2: 224 trades,
  −44,31%, PF 0,73 — hipótese refutada nos próprios critérios pré-registrados.
- **Governança:** `open_holdout` existe e é testado (13 testes, incluindo consumo
  único e corrida concorrente), mas **nenhum código de produção o chama**. Nenhuma
  aprovação de escopo `ativacao_risco` ou `operacao_real`; `approval_consumptions` = 0.
  Nenhum caminho código→corretora→ordem em lugar nenhum.
- **Ciclo de aprendizado:** existe como código (`learning/simulation.py:run_cycle`),
  mas **nunca rodou sobre dados reais** — só em testes sintéticos (3 testes). A única
  execução real foi a primeira carga da Fase 3 (08/12/2026), que não chamou
  `evolution.propose_from_learnings()` nem `write_monitoring_report()` nem `run_cycle()`.

## 1.2 O que o ORION não é hoje

- **Não tem nenhuma estratégia validada:** 0 `VALIDADA` em `strategy_states`;
  0 hipóteses além de `proposta`; 0 avaliações em segmento `validacao`;
  0 snapshots de performance além de 1 por combinação (o monitor nunca pôde
  detectar degradação em dados reais).
- **Não aprende de fato:** o aprendizado é registro, não adaptação — nenhum
  parâmetro, sinal, limite ou tamanho de posição varia por regime; a evolução
  nunca executou no banco real; o ciclo de vida da hipótese não tem transição
  (nenhum código escreve `em_validacao`/`confirmada`/`refutada`).
- **Não tem risco integrado:** `risk/` é órfão por decisão documentada (D6);
  a única presença de risco na decisão é o `risk_note` do seletor, que apenas
  relata o `max_drawdown` histórico.
- **Não tem painel:** `dashboard/` é só uma docstring; `requirements.txt` mantém
  Streamlit comentado e um teste **proíbe** Streamlit em requirements.
- **Não tem backup:** `storage/memory/backups/` não existe; `docs/memory_restores.md`
  não existe; nunca houve backup nem restore real — o banco (8,2 MB, 21.923 linhas)
  existe numa única cópia, sem nenhuma cópia verificada fora da VM.
- **Não tem Fase 4:** não existem `storage/forward/`, `evidencias/`,
  `docs/CONVENCOES_CONTAGEM.md`, `scripts/montar_pacote.py`,
  `scripts/verificar_pacote.py`; nenhum `segment="forward"` no código.

## 1.3 O que mudou desde a Etapa 1: nada em código

`git diff --stat 417559d..HEAD`: só 3 arquivos mudaram — todos documentação
(`docs/DIAGNOSTICO_ATUALIZACAO_ORION.md`, `docs/PLANO_ATUALIZACAO_ORION.md`,
`docs/RESPOSTA_ATLAS_ETAPA3.md`); `git diff --name-only 417559d..HEAD -- '*.py'`
é vazio. Consequência: **toda evidência de código da Etapa 1 continua válida por
construção**. O que mudou foi o registro: 3 documentos novos e a revisão integrada.
**Nenhum dos 63 problemas está corrigido. Nenhum foi agravado por mudança de código.
62 confirmados; 1 com divergência de medição (DEP — ver Apêndice A).**

## 1.4 Pendências que esta auditoria não resolveu

- **O experimento de 90% de acerto permanece NÃO IDENTIFICADO.** Busca executada
  pelo Especialista 3 (10/12/2026): banco (maior `win_rate` é 75,0%, MACD HGLG11 1d,
  4 trades; nenhuma avaliação ≥ 85%); 5 relatórios JSON em `storage/reports/`;
  `grep -rni "90%"` em docs/scripts/strategies/learning/core/reports (todas as
  ocorrências são "IC 90%" ou o próprio item pendente). O Atlas já havia consultado
  o histórico disponível sem identificar ativo, estratégia, timeframe, período ou
  contagem de trades. A menção em `PLANO_EXPERIMENTOS.md §3` a "PETR4 TrendRSI 100%
  fora da amostra com 1 trade" **não foi localizada** nos artefatos verificados —
  no relatório legado, o out-of-sample do PETR4 TrendRSI tem 2 trades e 50% de acerto.
  Candidatos próximos, todos descartáveis: Analisador BTC 54% em 30 dias (fora do
  ORION); ORION com 100% só em amostras de 1–2 trades. **Não inventar os dados;
  a pendência continua com o Atlas.**
  **Veredito (Wave 2c, 11/12/2026 — decisão do coordenador):
  ENCERRADO — o experimento não existe: busca exaustiva Wave 2b,
  10/12/2026 (docs/FASE3_EXPERIMENTO_90_PROVA.md). A busca do
  Especialista 3 (acima) e a busca exaustiva da Wave 2b convergem;
  a pendência de "localizar" está fechada.**
- **Alegação de Kauã ("resolveu o problema das estratégias") — não verificada.**
  Nenhum traço no repositório: nenhum commit em `strategies/` ou `learning/` após
  08/12/2026, nenhuma avaliação/hipótese no banco após 08/12/2026, nenhuma
  estratégia nova além das 3 inventariadas. Sem registro, sem verificação.
- **Split do holdout (8.761 linhas BTC 1h): não verificável sem ler
  `storage/history_4y/`** — não foi verificado por nenhum especialista.
- **Conteúdo do zip `pacote-fase3-luffy`:** o zip não está no repositório e a cópia
  do pacote não foi reaberta nesta operação (a Etapa 1 contou 19 entradas
  `history_4y/`; o Especialista 6 recontou 19 por extração em `/tmp` — ver S6).

---

# Entrega 2 — Problemas encontrados, com evidências

## 2.1 Tabela consolidada (112 problemas)

**Legenda:** Origem = seções dos rascunhos (S1/S2/S3/S5/S6) e IDs originais.
**Novo** = não localizado na Etapa 1 (`docs/DIAGNOSTICO_ATUALIZACAO_ORION.md`) nem
na revisão integrada (`docs/REVISAO_INTEGRADA_ETAPA3.md`) nas buscas feitas pelos
especialistas. **Conhecido** = cita o ID da Etapa 1 / revisão integrada / plano.
"Conhecido + nuance nova" = base conhecida, com evidência ou nuance nova apurada
nesta operação.

### Bloqueadores (12)

| ID | Título | Origem | Novo / conhecido |
|---|---|---|---|
| B-01 | Motor afirma "com evidência de vantagem" sem IC (B5) | S1-02, S5 (B5), S6 (B5, B5b), S4-03 | Conhecido — B5, B5b |
| B-02 | Gate do holdout não é imposto na camada de dados (H1) | S1-01, S2 P-01, S6 (H1, E12), S4-14 | Conhecido — H1, E12 (+ 2 caminhos novos; + toque S4-12, ver I-71) |
| B-03 | Identidade de experimento não cobre parâmetros metodológicos (E1) | S1-03, S3-01, S6 (E1), S4-02 | Conhecido — E1 |
| B-04 | Critério WF do seletor inalcançável para séries 1d (SEL-1) | S1-04, S3-09, S6 (SEL-1, E14), S4-04 | Conhecido — SEL-1 |
| B-05 | Piso do R1 torna o marco A7 insatisfazível para m ≥ 6 (A7-1) | S1-05, S6 (A7-1), S4-01 | Conhecido — A7-1 |
| B-06 | Família de múltiplas tentativas não é única (FAM-1) | S6 (FAM-1, E8, F-R1-1–F-R1-7), S4-05 | Conhecido — FAM-1 |
| B-07 | Reprovação R1–R4 não existe em código (SEL-2) | S6 (SEL-2) | Conhecido — SEL-2 |
| B-08 | Gates do Luffy sem efeito; Fase 4 bloqueada por gate morto (G-LUFFY) | S6 (G-LUFFY) | Conhecido — G-LUFFY |
| B-09 | Fase 4 sem base no repositório (F4-BASE) | S6 (F4-BASE) | Conhecido — F4-BASE |
| B-10 | Restore verifica o backup DEPOIS de copiá-lo sobre o banco vivo | S2 P-02 | **NOVO** |
| B-11 | `-0.0` quebra a cadeia de hashes (N1) | S2 P-03, S6 (N1) | Conhecido — N1 |
| B-12 | Não existe mecanismo de correção para aprendizados (B5 sem remediação) | S5 SEC5-01, S1-24 | Conhecido — S1-24 (+ formulação nova SEC5-01) |

### Importantes (68)

| ID | Título | Origem | Novo / conhecido |
|---|---|---|---|
| I-01 | Três definições de profit factor divergem; `inf` passa no corte (PF-3, PF-inf, SEL-PF, PF-None) | S1-06, S6 (PF-3, PF-inf, SEL-PF), S5 SEC5-11, SEC5-12 | Conhecido — PF-3, PF-inf, SEL-PF |
| I-02 | Bootstrap sem motivo distinguível; monitor não consegue reportá-lo; `None` vira 0 (I13, I14, I15) | S1-07, S6 (I13, I14, I15), S3-08, S4-07 | Conhecido — I13, I14, I15 |
| I-03 | Snapshot sem avaliação registra `max_drawdown=0.0` (MON-1) | S1-08, S6 (MON-1) | Conhecido — MON-1 |
| I-04 | Docstrings de pacote falsas/desatualizadas | S1-09 | **NOVO** |
| I-05 | `periods_per_year_for` com universo hardcoded; rejeita extensões (ETH 1h, M1) | S1-10 | **NOVO** |
| I-06 | Mesma lógica copiada em 3+ lugares; legados vivos (DUP) | S1-11, S1-28, S6 (DUP) | Conhecido — DUP |
| I-07 | Código morto e placeholders (`data/stooq.py` etc.) | S1-12, S6 (MORTO) | Conhecido — MORTO |
| I-08 | `dashboard/` continua sem painel visual | S1-13 | **NOVO** (constatação; fato conhecido do desenho) |
| I-09 | `risk/` órfão do núcleo, sem dono nem ativação (D6) | S1-14, S5 SEC5-09 | Conhecido — D6 |
| I-10 | `r1_eval` sem `try` em `lab.py`; falha no R1 aborta o experimento | S1-15 | Conhecido em parte (nuance nova) |
| I-11 | `reports/` usado por um único chamador e sem teste próprio | S1-16 | **NOVO** |
| I-12 | README desatualizado em números, estrutura e objetivo | S1-17 | **NOVO** |
| I-13 | RELATORIO_FASE3 omite o B5 e diverge do banco em um número | S1-18, S6 (D-32) | Conhecido em parte (omissão do B5 nova) |
| I-14 | RESPOSTA cita B5 como "plano §3.1" em 8 ocorrências; critério está na §3.3 | S1-19 | Conhecido |
| I-15 | RESPOSTA:988 — distribuição de n lista 26 valores somando 781; banco tem 25 somando 779 | S1-20 | Conhecido — D-R3-2 |
| I-16 | RESPOSTA:1130 contém `[truncated 6019 chars]` — seção cortada | S1-21 | Conhecido — D-R3-1 |
| I-17 | RESPOSTA contradiz a si mesma: 11 vs 17 ocorrências §6.1/§6.2 | S1-22, S6 (§c.9) | Conhecido — X6/D3 |
| I-18 | Documentos de auditoria e propostas não estão versionados (untracked) | S1-23 | **NOVO** |
| I-19 | Testes de regressão exigidos pelo plano (B5/FAM-1/M13/BORDA) não existem | S1-25, S6 (M13, BORDA) | Conhecido em parte (ausência constatada nova) |
| I-20 | Volume zero real entra no backtest sem registro (Q1) | S2 P-05, S6 (Q1) | Conhecido — Q1 |
| I-21 | `data_manifest` não é persistido; base de proventos não vai para o banco (T1) | S2 P-06, S6 (T1) | Conhecido — T1 |
| I-22 | Atestação da âncora desatualizada; "âncora externa" é espelho local (D2/I7, M10) | S2 P-07, S6 (D2/I7, M10) | Conhecido — D2, I7, M10 |
| I-23 | Manifestos de histórico sem hash de arquivo; carga não verifica o CSV | S2 P-09 | **NOVO** |
| I-24 | `verify_integrity` dá `ok` com manifesto ausente/divergente (VERIF-OK) | S2 P-10, S6 (VERIF-OK, NOVO-1) | Conhecido — VERIF-OK (+ mecanismo novo NOVO-1) |
| I-25 | Governança de experimentos declarada, não imposta na gravação (G1) | S2 P-12, S6 (G1) | Conhecido — G1 |
| I-26 | Nunca houve backup nem restore real (A3/A4) | S2 P-14, S6 (A3/A4) | Conhecido — A3, A4 |
| I-27 | Relatório legado de 2 anos com `warm_up=0` diverge do relatório do lab; MACD muda de sinal | S3-02 | **NOVO** |
| I-28 | Resultado do MACD no walk-forward depende de uma única janela (PF 134,50) | S3-03 | **NOVO** |
| I-29 | "MACD venceu por perder menos" é falso por trade | S3-04 | **NOVO** |
| I-30 | EXP-1 original não tem hipótese pré-registrada no banco | S3-05 | Conhecido-parcial |
| I-31 | Backtest não verifica continuidade temporal (gaps) nem candles incompletos | S3-06, S6 (GAPS) | **NOVO** |
| I-32 | `volume_ratio` distorcido pelos próprios volumes zero (via SMA20) | S3-07 | **NOVO** |
| I-33 | A evolução (Nível 2) nunca executou no banco real | S5 SEC5-02 | **NOVO** |
| I-34 | A evolução propõe investigações a partir de "sem evidência" (EVO-1, EVO-2) | S5 SEC5-03, S6 (EVO-1, EVO-2) | Conhecido — EVO-1, EVO-2 |
| I-35 | Limite de drawdown do risk é neutralizado na demo (DD 58,43% com limite de 10%) | S5 SEC5-04 | **NOVO** |
| I-36 | Hipóteses motoras paradas em `proposta` desde 08/12/2026; critérios inexequíveis | S5 SEC5-05 | **NOVO** |
| I-37 | Monitor nunca conseguiu detectar degradação em dados reais (MON-2) | S5 SEC5-06, S6 (MON-2) | **NOVO** (MON-2 conhecido) |
| I-38 | Não há adaptação a regime: o sistema só registra, não adapta | S5 SEC5-07 | **NOVO** |
| I-39 | Veto a estratégia reprovada é por convenção; estado desconhecido (`None`) passa como aprovado | S5 SEC5-08 | **NOVO** |
| I-40 | Linha de regime herda IC/R1/WF globais (SEL-MIX) | S6 (SEL-MIX), S4-13 | Conhecido — SEL-MIX |
| I-41 | Ordenação em `recommend` só segura por invariante implícita (M12) | S6 (M12) | Conhecido — M12 |
| I-42 | Hipótese nula do binomial (50%) metodologicamente inadequada (BIN-1) | S6 (BIN-1), S4-06 | Conhecido — BIN-1 (+ nulo correto medido, S4-06) |
| I-43 | Aritmética do WF errada p/ B3/FIIs + perda metodológica dos blocos (WF-1) | S6 (WF-1) | Conhecido — WF-1 |
| I-44 | Aprendizados globais com 2 trades; `learn()` sem mínimo global (SAMP-1) | S6 (SAMP-1), S4-09 | Conhecido — SAMP-1 |
| I-45 | Sensibilidade a custos (A6) só existe no desenho (COST-1) | S6 (COST-1), S4-10 | Conhecido — COST-1 |
| I-46 | Fallback troca timeframe silenciosamente (Q2) | S6 (Q2, E15) | Conhecido — Q2 |
| I-47 | Dependências sem pin nem lock (DEP) | S6 (DEP, NOVO-3) | Conhecido — DEP |
| I-48 | Testes fracos ou ausentes por módulo (TEST-FRACO) | S6 (TEST-FRACO) | Conhecido — TEST-FRACO |
| I-49 | `fetch_all` em toda chamada + gargalo em `record_contexts` (PERF) | S6 (PERF) | Conhecido — PERF |
| I-50 | `verify_integrity` O(n), sem índices além de PK/`seq` (IDX) | S6 (IDX) | Conhecido — IDX |
| I-51 | Funções longas / god class (GOD) | S6 (GOD) | Conhecido — GOD |
| I-52 | Override WF 250/125 só em script; default único 4320/2160 (E2) | S6 (E2) | Conhecido — E2 |
| I-53 | SEL-1 opção B: arredondamento `ceil` não demonstrado na decisão do Atlas; não-monotonicidade (E3) | S6 (E3, NOVO-4) | Conhecido — E3 |
| I-54 | 4 janelas exigem n ≥ 1.000 linhas; 1d B3 no limite (E4) | S6 (E4) | Conhecido — E4 |
| I-55 | A6 (custos 1,5×) aplicado literalmente a B3 triplica a taxa (E5) | S6 (E5) | Conhecido — E5 |
| I-56 | A11: aprovação por regime com ≥ 10 trades, abaixo do padrão de 30 (E6) | S6 (E6) | Conhecido — E6 |
| I-57 | R3/R4 com casos indefinidos (E7) | S6 (E7) | Conhecido — E7 |
| I-58 | `n_months` conta rótulos, não cobertura (E9, NMONTHS) | S6 (E9, NMONTHS), S4-07 | Conhecido — E9 |
| I-59 | Plano ordena SEL-2 antes de COST-1, embora A6 exija COST-1 (E10) | S6 (E10) | Conhecido — E10 |
| I-60 | Seletor não lê `r1_n_sims`; sem gate de atomicidade (E11) | S6 (E11, NOVO-5) | Conhecido — E11 |
| I-61 | Holm só existe em scripts; nunca sobre R1 nem 2m (E13, F-R1-3) | S6 (E13, F-R1-3) | Conhecido — E13 |
| I-62 | Testes do seletor não distinguem `== 6` de `>= 6` (E14) | S6 (E14) | Conhecido — E14 |
| I-63 | Testes do coletor não veem Q2 (E15) | S6 (E15) | Conhecido — E15 |
| I-64 | Teste de regressão do lab só cobre BTC 1h; valores WF 1d sem oráculo (E16) | S6 (E16) | Conhecido — E16 |
| I-65 | A10: benchmark líquido vs B&H bruto não declarado na tabela decisória (E17) | S6 (E17, §c.5) | Conhecido — E17 |
| I-66 | A4 (efeito mínimo 0,2%/trade) não implementado em código | S6 (§c.4) | Conhecido — A4 |
| I-67 | Ordem de fontes B3 invertida entre collector e history; proventos sem marcação comparável; B&H bruto | S1-26, S6 (PROV), S3-11 | **NOVO** (S1-26; PROV conhecido) |
| I-68 | Documentos desatualizados que contradizem o código (DOCS) | S6 (DOCS) | Conhecido — DOCS |
| I-69 | Cobertura do bootstrap mensal nunca foi demonstrada pelo projeto | S4-08 | **NOVO** (parcial; hipótese testada, sem falha catastrófica demonstrada) |
| I-70 | Warm-up: comprovado onde há histórico; inexequível nas séries curtas; a prova não é portão | S4-11 | **NOVO** (parcial) |
| I-71 | Vazamento na fronteira do holdout via `verify_warmup` — segundo toque no holdout | S4-12 | **NOVO** |
| I-72 | Reprodutibilidade: ambiente sem lockfile; HEAD atual ≠ commit registrado nas avaliações | S4-15 | **NOVO** (parcial) |
| I-73 | Família efetiva maior que m=15: olhares exploratórios não contabilizados | S4-16 | **NOVO** (hipótese, não quantificada) |

### Menores (25)

| ID | Título | Origem | Novo / conhecido |
|---|---|---|---|
| M-01 | Convenção de contagem nunca declarada (D6; checkpoint delta sem `coverage`) | S2 P-08, S6 (D6, M6/D8) | Conhecido — D6 |
| M-02 | Guarda A4 depende de fcntl/flock; sem fcntl, devolve `True` sem guarda | S2 P-11, S6 (FLOCK) | Conhecido — FLOCK |
| M-03 | Append-only vale contra SQL via triggers, não contra acesso ao arquivo | S2 P-13 | **NOVO** (nuance) |
| M-04 | `config/settings.py` carrega a janela 11h–17h do Analisador BTC v1 | S1-27 | **NOVO** |
| M-05 | Arquivo estranho `=0.85` na raiz do repo | S1-29 | **NOVO** |
| M-06 | Defaults de custo zero no motor são armadilha silenciosa | S3-10 | **NOVO** (risco futuro; nenhum resultado afetado) |
| M-07 | `donchian_period` da V2 mutável fora da biblioteca | S3-12 | **NOVO** |
| M-08 | Caso-limite de liquidação: BUY na última linha gera trade de duração zero | S3-13 | **NOVO** (0 ocorrências) |
| M-09 | `warm_up_lookback` registrado (21/26) menor que o warm-up real (200/250); decorativo | S3-14 | **NOVO** |
| M-10 | Motivo do critério de expectância confunde três causas distintas (M11) | S5 SEC5-10, S6 (M11) | Conhecido — M11 |
| M-11 | Terceiro regime (`indefinido`) nunca ocorreu em dados reais | S5 SEC5-13 | **NOVO** |
| M-12 | Limites de risco são valores arbitrários não validados | S5 SEC5-14 | **NOVO** |
| M-13 | Manifesto duplicado, sem `publication_commit` (M4) | S6 (M4) | Conhecido — M4 |
| M-14 | `clear_read_only` sem registro no banco (CLEAR-RO) | S6 (CLEAR-RO) | Conhecido — CLEAR-RO |
| M-15 | Token Brapi via env em query string (TOKEN-QS) | S6 (TOKEN-QS) | Conhecido — TOKEN-QS |
| M-16 | `set` não congelado em `_freeze_value` (SET-FREEZE) | S6 (SET-FREEZE) | Conhecido — SET-FREEZE |
| M-17 | Imports não usados (UNUSED-IMPORTS) | S6 (UNUSED-IMPORTS) | Conhecido — UNUSED-IMPORTS |
| M-18 | Caminhos absolutos no código (ABS-PATH) | S6 (ABS-PATH) | Conhecido — ABS-PATH |
| M-19 | `.gitignore` não cobre `evidencias/`, `*.sqlite` fora de `storage/`, `*.log` | S6 (GITIGNORE) | Conhecido — GITIGNORE |
| M-20 | `learning/engine.py` não usa `FrozenDict` (NO-FROZENDICT) | S6 (NO-FROZENDICT) | Conhecido — NO-FROZENDICT |
| M-21 | Scripts one-shot/demo commitados (ONE-SHOT) | S6 (ONE-SHOT) | Conhecido — ONE-SHOT |
| M-22 | Testes concorrentes dependem de `time.sleep` (SLEEPS) | S6 (SLEEPS) | Conhecido — SLEEPS |
| M-23 | Docstring do R1 não diz "unilateral" (R1-DOC) | S6 (R1-DOC) | Conhecido — R1-DOC |
| M-24 | `verify_integrity()` escreve no banco ao verificar (efeito colateral) | S6 (NOVO-6) | **NOVO** |
| M-25 | Custo de N=100.000 medido 156,8 s vs 92,2 s alegados; ~290 s/rodada, não 220 s | S6 (NOVO-2) | **NOVO** (divergência de medição; não muda a recomendação) |
| M-26 | `win_rate_ci` (Wilson) existe mas nunca é lido por seletor/motor | S4-17 | Conhecido |
| M-27 | Calmar mistura MTM com liquidação (efeito medido ~0,15%) | S4-17 | Conhecido (documentado no código) |

## 2.2 Bloqueadores — detalhamento com evidências

**B-01 — B5: o motor afirma vantagem sem IC (S1-02, S5, S6, S4-03).**
`learning/engine.py:153-162` — `_verdict(expectancy, profit_factor)` devolve
`"com evidência de vantagem"` quando `expectancy > 0 and (profit_factor is None or > 1)`,
sem receber nem ler o bootstrap. `_global_confidence` (`:208-225`) usa
`(_bootstrap_ci_low(ev) or 0) > 0` (`:220`), tratando IC ausente como 0 (I15).
No banco: 14 aprendizados "com evidência de vantagem", **todos** com R1 p bruto
> 0,05 (mín. 0,1528, máx. 0,7842) e corrigido = 1,0 em todos; 6/14 sem bootstrap
e 8/14 com limite inferior do IC < 0; **0/14 com IC positivo**. Dois têm confiança
`media` (MACD BTC 1h global e consolidação) — e foram exatamente esses que geraram
as hipóteses motoras (B5b). Subclasse A (bootstrap `None`): seq 12, 16, 23, 25, 26, 28.
Subclasse B (IC negativo): seq 4, 5, 6, 10, 11, 13, 14, 15. As 14 erratas da
revisão integrada conferem número por número com o banco, mas existem só no papel:
`correction_of` NULL em 100% de trades/evaluations/contexts, `learnings` nem tem a
coluna, `analysis_reports` = 0, nenhum statement contém "errata". O critério objetivo
do plano (§3.3, item 2) exige `SELECT COUNT(*) FROM learnings WHERE statement LIKE
'%errata B5%'` = 14 — hoje é **0**. Nenhum aprendizado novo com o defeito surgiu
depois da Fase 3 (o banco continua com 28 aprendizados; nada mais rodou). A3 é o
critério que o B5 viola: "expectância > 0 **E** IC 90% com `ci_low > 0`" (Fase 4
§8.1) — o seletor já implementa a perna do IC (`selector.py:208-215`, falha fechado,
correto); o motor não. **Divergência entre rascunhos:** S4 registra o menor R1
bruto como **0,1434** (TrendRSI BTC 1d); S3, S5 e S6 registram **0,1528** para a
mesma avaliação — ver Apêndice A.

**B-02 — H1: o gate do holdout não é imposto na camada de dados (S1-01, S2 P-01, S6, S4-14).**
`data/history.py:218-222` (`_history_dir`) e `:267-286` (`load_history(..., period="4y")`)
leem `storage/history_4y/` sem nenhuma checagem de aprovação; `load_history` é
exportado em `data/__init__.py:10-16`. `grep -rn "open_holdout"` mostra **zero
chamadores em código de produção** — só testes. Chamadores reais de `period="4y"`:
`scripts/primeira_carga_fase3.py:241`, `scripts/reevaluate_lab.py:148`,
`scripts/diagnose_macd_1h.py:172`, `scripts/diagnose_regime.py:68,127`,
**`scripts/run_exp2.py:271, 273` (NOVO — não consta na lista H1 da Etapa 1)**,
`tests/test_learning_lab.py:460`, **`tests/test_exp2_breakout.py:94` (NOVO)**.
`primeira_carga_fase3.py:241-246` carrega o arquivo 4y inteiro (incluindo as linhas
do holdout) em memória e só depois trunca com `split_development`. Agravante
estrutural: o próprio `open_holdout` recebe o `df` 4y já carregado pelo chamador —
mesmo o caminho "correto" exige que o chamador já tenha o holdout em memória; a
governança é sobre o *ato de avaliar*, nunca sobre o *acesso aos dados*.
**Atenuação verificada:** nenhum trade/contexto usa dados após 2025-12-06T19:00Z —
não é vazamento consumado nos registros; é defeito de governança. Decisão pendente
(Atlas, H1 opção A): destino dos testes de regressão que leem o 4y continua em
aberto, e o script do freeze (Fase 4 §4.1.1, que lerá os manifestos de
`storage/history_4y/`) é um caminho novo de leitura criado pela própria fase A,
fora do inventário H1 — o script ainda não existe. **Segundo toque (S4-12, ver
I-71):** `verify_warmup` mede o erro nas últimas 200 linhas da série de 4 anos —
dentro do holdout. O holdout não é mais pristine.

**B-03 — E1: identidade de experimento não cobre parâmetros metodológicos (S1-03, S3-01, S6, S4-02).**
`learning/lab.py:152-170` (`_descriptor`) inclui só `hypothesis_id, segment,
method, fee_pct, slippage_bps, warm_up, git_commit, data_manifest`. **Faltam**
`r1_n_sims`, `family_m`, `wf_train_size`, `wf_test_size`, `bootstrap_n_resamples`,
`r1_seed_base`, `bootstrap_seed`, `r1_seed_offset` — todos existem em `LabConfig`
(lab.py:118-142) e são persistidos em `EvaluationRecord`/`ExperimentRecord`, mas
não entram no hash. Consequência: reexecutar com N=10.000 em vez de N=1.000 levanta
`DuplicateExperimentError` (lab.py:360-365) em vez de registrar um novo experimento.
As decisões 4 e 5 do Atlas (N e alfa) e a FAM-1 (m=15) **não são executáveis** via
`run_experiment` sem corrigir o descritor. Agravante verificado por S3: as 15
avaliações trazem `git_commit=4439311...`, **não o HEAD atual `104bc33`** — como
`git_commit` entra no descritor, reexecutar hoje geraria **novos** `experiment_id`s
(não recusas); a guarda de duplicata não protege contra duplicação entre commits e
a identidade não ancora o experimento ao código auditado. A Fase 4 §4.5.2 promete
estender o descritor forward com `forward_run_id` + sha256 — e também não inclui
WF/N/`family_m`.

**B-04 — SEL-1: critério WF inalcançável para 1d (S1-04, S3-09, S6, S4-04).**
`learning/selector.py:33-34` — `MIN_WF_WINDOWS = 6`, `MIN_WF_WINDOWS_PF_GT_1 = 4`;
o critério é `wf_windows == MIN_WF_WINDOWS` (igualdade exata, conferido nesta
passada em `selector.py:242`), não `>=`. Banco: **todas** as 12 combinações 1d têm
`wf_windows` 2 ou 3 (ex.: ETH 1d MACD 1/3, PETR4 0/2); só BTC 1h chega a 6 janelas.
Logo nenhuma combinação 1d pode satisfazer o critério 4, qualquer que seja o
desempenho — o seletor 7/7 "ficar de fora" é, para 1d, parcialmente estrutural, não
só evidencial. No sentido oposto: o segmento de 4 anos produz **14** janelas para
BTC 1h e também reprovaria, por `14 != 6`. S4 re-derivou a aritmética: o "6" é
exatamente o número de janelas que cabem em ~17.530 linhas (250 + 4320 + 6×2160) —
não há justificativa estatística para 6: é o comprimento da série de BTC 1h. Para
1d, 6 janelas exigiriam 1.250 linhas (~5 anos de pregões). A opção SEL-1B do Atlas
(≥ 4 janelas e ≥ 2/3) resolve o `== 6`, mas a fração efetiva é não-monotônica:
4 janelas → 100% (4/4); 5 → 80%; 6 → 67%; 14 → 71% (10/14). Sob a opção B, as
células 1d com 2–3 janelas **continuariam** inelegíveis pelo piso de ≥ 4 janelas.

**B-05 — A7-1: piso do R1 torna o marco A7 insatisfazível para m ≥ 6 (S1-05, S6, S4-01).**
`strategies/r1.py:84-90` + `LabConfig.r1_n_sims = 1000`: piso do p-valor bruto
1/1001; corrigido Bonferroni `min(1, p·2m)` com m=14 dá mínimo 0,0280, acima do
alfa A7 de 0,01. S4 re-derivou independentemente (binomial exato, sem aproximação):

| N | piso `1/(N+1)` | `p_corr` mínimo (m=15) | k_max 12m | k_max 24m | Potência 12m (p_corr verd. 0,006) |
|---|---|---|---|---|---|
| 1.000 | 0,000999 | **0,02997** | **−1 (nenhum)** | 0 | **0,000** |
| 10.000 | 0,000100 | 0,00300 | 2 | 12 | 0,677 |
| 100.000 | 0,000010 | 0,00030 | 32 | 132 | 0,995 |

N mínimo que torna 12m satisfazível com m=15: **N=3.000**. Teto de m a 12m: m ≤ 5
com N=1.000, m ≤ 50 com N=10.000, m ≤ 500 com N=100.000. Com N=1.000 o erro-padrão
de Monte Carlo de um p bruto ~0,15 é ~0,0113 — os p-valores históricos têm ruído de
~1 ponto percentual só de simulação. E mesmo com N=100.000, P(passar | exatamente
no limiar) ≈ 0,45 — veredito de fronteira continua sendo uma moeda. A correção
(N=10.000) está decidida pelo Atlas mas **não implementada** — e, quando for,
esbarra em B-03. A revisão integrada recomenda N=100.000; o custo medido por S6
(156,8 s na maior série; ~290 s/rodada) é maior que os 220 s alegados (ver M-25),
mas a recomendação se mantém.

**B-06 — FAM-1: família de múltiplas tentativas não é única (S6, S4-05).**
Banco: 14 avaliações `family_m=14`, V2 `m=1` (`experiments` seq 3);
`scripts/reevaluate_lab.py:230` binomial ×14; `run_exp2.py:208` R1 bruto como
critério; `learning/engine.py:42,261` e `evolution.py:43` citam "R1 corrigido" sem
calculá-lo. Fragilidades F-R1-1–F-R1-7 confirmadas: F-R1-1 (`run_exp2.py:206-209`
usa R1 bruto como critério — aprovaria um bruto de 0,04 que deveria reprovar);
F-R1-2 (binomial corrigido por ×m, não ×2m; IC corrigido usa o mesmo fator pela
metade); F-R1-3 (Holm só sobre os 14 binomiais, nunca sobre 2m=28); F-R1-4 (motor
e evolução citam R1 corrigido sem avaliá-lo — é o mecanismo que permitiu o B5);
F-R1-5 (derivação de seed acopla N: `lab.py:377`, semente `base + offset·N + i` —
para TrendRSI, offset 0, N=10.000 contém as 1.000 simulações de N=1.000; para MACD,
offset 1, mudar N troca o fluxo inteiro); F-R1-6 (o "+1" do p-valor é viés conhecido
de ~1/N; o piso não é removível — mesmo com N=100.000, menor `p_corr` com m=15 é
0,0003, não 0; documentar, não corrigir); F-R1-7 (`n_rows` reais: BTC 1h 17.544,
1d 731, B3 1d 502 — os valores da correção, não 17.280/502–512 da resposta à §15).
Impacto histórico de todos: nulo (menor binomial bruto 0,3125 → 1,0 sob ×14/×28/×30;
menor R1 bruto 0,1528 → 1,0). **Hipótese nova (S4-16, ver I-73):** a família
efetiva é > 15 por olhares exploratórios não contabilizados.

**B-07 — SEL-2: reprovação R1–R4 não existe em código (S6).**
`learning/selector.py`: `check_criteria` só devolve `aprovada`/`sem_evidencia`;
nenhum `check_criteria_forward`; grep `reprovar` em `learning/*.py` = 0 ocorrências.
A10 como critério forward não está implementado; A4 não está implementado em código
(grep `0.002|MIN_EXPECTANCY` em `selector.py` = 0 — ver I-66). Decisão 7 do Atlas
(SEL-2 via `evidence_summary`, sem ampliar C6) contestada como insuficiente: nenhum
marcador legível por máquina exigido; `action="ficar_de_fora"` +
`evidence_summary.decision="reprovar"` continua indistinguível de inconclusivo para
consumidores que leem só `action`.

**B-08 — G-LUFFY: gates do Luffy sem efeito (S6).**
`docs/FASE4_ARQUITETURA_TECNICA.md`: 9 menções a "Luffy"; `docs/RELATORIO_FASE3.md`: 1.
Nenhum documento atualizado para a auditoria do Atlas. O Luffy saiu definitivamente
em 08/12/2026; a auditoria passou ao Atlas. O gate do veredito do Luffy na
arquitetura da Fase 4 (§9.1, decisão #2) fica sem efeito. Ressalva: o Atlas audita
decisões que ele próprio propôs; a independência repousa só em Kauã.

**B-09 — F4-BASE: Fase 4 sem base no repositório (S6, S4-14).**
Não existem `storage/forward/`, `evidencias/`, `docs/CONVENCOES_CONTAGEM.md`,
`scripts/montar_pacote.py`, `scripts/verificar_pacote.py`; nenhum `segment="forward"`
no código; `.gitignore` sem exceção para forward. Validação fora da amostra é só
plano: split 70/30 existe em código (`strategies/backtest.py:evaluate_strategy`)
mas **nunca foi usado** nas 15 avaliações; walk-forward é validação interna, não
fora da amostra; forward/paper (FASE4 §4.4–§4.5) com primeiro marco decisório só aos
**12 meses de coleta** — "durante um ano, o resultado honesto mais provável é
`inconclusivo` para quase tudo". O plano da Fase 4 spot fica em suspenso sob o novo
objetivo (opções binárias, 09/12/2026).

**B-10 — P-02: restore verifica o backup DEPOIS de copiá-lo sobre o banco vivo (S2, NOVO).**
`core/memory.py:2101-2260` (`restore()`): o único `shutil.copy2` está em `:2140`
(passo 3), **antes** de qualquer verificação do conteúdo do backup. A verificação
(passo 4: `integrity_check` + `_run_checks` contra o checkpoint do sidecar) só
acontece depois da cópia. Se a verificação falhar, o `except BaseException`
(l. ~2240) apenas fecha a conexão e re-levanta — **não há rollback automático**
para o arquivo `.suspect-<stamp>.sqlite`. O arquivo vivo passa a ser a cópia
não-verificada até intervenção humana manual. Agravante: a verificação do passo 4
compara a ponta restaurada com o **sidecar do próprio backup** — se backup **e**
sidecar forem adulterados de forma consistente (os hashes não têm chave, qualquer
um com o código os recalcula), a verificação passa. Em contraste, `backup()`
(`memory.py:2017-2076`) está correto: verifica a cópia **antes** de declará-la boa
e a apaga se a verificação falhar. **Nunca houve restore real**, então o defeito é
latente — mas o primeiro restore real seria também o primeiro teste do caminho
(ver I-26).

**B-11 — P-03/N1: `-0.0` quebra a cadeia de hashes (S2, S6).**
Reprodução (cópia em `/tmp`): `PerformanceSnapshot(total_return=-0.0)` → append OK
→ SQLite grava `-0.0` como `0.0` em REAL → `verify_integrity` = `falha`,
`chain_ok=False`, `record_hash divergente em seq=16`. Causa: `_normalize`
(`core/memory.py:792-846`) devolve o float sem normalizar `-0.0` → `0.0`, e
`canonical_json` (`core/contracts.py:152-169`) distingue os dois. **Não ocorreu no
banco real** (cadeia íntegra; 0 ocorrências de `-0.0` exato como número JSON em
todas as colunas `*_json`). Mas floats negativos próximos de zero são rotina nas
métricas — um único append com `-0.0` numa coluna REAL trava a memória em
somente-leitura (`verify_integrity` falha → `_set_read_only(True)`, `memory.py:1744`).

**B-12 — SEC5-01/S1-24: não existe mecanismo de correção para aprendizados (S5, S1).**
`core/memory.py:123-124`: `_CORRECTION_TABLES = ("trades", "contexts", "evaluations")`
— `learnings` **não tem coluna `correction_of`** (schema: `seq, learning_id, title,
statement, evidence_refs_json, confidence, record_hash, prev_hash, created_at`) e
**não existe `correct_learning`** (só `correct_trade`, `memory.py:1052`). Mesmo com
a correção do `_verdict`, os 14 registros falsos permaneceriam como "verdade" no
banco sem nenhum marcador de superação — a única saída seria append de um novo
aprendizado com statement diferente, sem vínculo com o original. A imutabilidade,
aqui, protege o erro. O critério do plano §3.3 item 2 exigia "`correction_of`
preenchido nos 14 registros de correção" — impossível sem ALTER TABLE (que a decisão
§10.1 nº 18 proíbe) ou sem redefinir o critério para citação em `evidence_refs`.
Classificação consolidada: **bloqueador** (S5); S1-24 classificava como importante
— ver Apêndice A.

## 2.3 Importantes — detalhamento por tema

### Motor, veredito e métricas

**I-01 — PF divergente (S1-06, S6, S5).** Três definições: `strategies/metrics.py:89-100`
devolve `inf` sem perdas; `learning/engine.py:63-88` (`_cell`) devolve `None` no
mesmo caso, embora a docstring afirme "a mesma definição de
`strategies/metrics.profit_factor`" — **falso**; `learning/selector.py:100-113`
(`_regime_stats`) devolve `inf`. No seletor, `selector.py:218-222`:
`profit_factor is not None and profit_factor > MIN_PROFIT_FACTOR` — `inf > 1,2` é
`True`, logo uma célula sem nenhuma perda observada passa o critério 2 como se
tivesse PF alto (PF-inf). O motor (`engine._verdict`) trata `PF is None` como
vantagem (PF-None). SEL-PF: o PF de regime do seletor soma **retornos percentuais**
(`selector.py:100-113`) enquanto o `_cell` do motor usa **PnL em moeda** — valores
medidos na Etapa 1 (1,28 vs 1,12 em consolidação) não re-medidos, cálculo idêntico
por construção. SEC5-12: `_verdict` trata "sem perdas" como evidência mesmo com
amostra mínima — uma célula de regime com 5 trades todos vencedores seria registrada
como "com evidência de vantagem" com confiança `baixa`. Nenhum caso assim existe no
banco atual (todos os 14 B5 têm PF numérico).

**I-02 — Bootstrap sem motivo, sem reporte, `None` vira 0 (S1-07, S6, S3-08, S4-07).**
`learning/adapters.py:194-219` (`bootstrap_eval`) captura `ValueError` e devolve
`None` — 4 causas distintas (< 12 meses; tamanhos diferentes; `ci` inválido; sem
trades) viram o mesmo `None` indistinguível (I13). `core/contracts.py:605-619`
(`PerformanceSnapshot`) **não tem campo de bootstrap**; `learning/monitor.py:247-303`
não o reporta e `reports/cycle.py` tem zero menções a bootstrap (I14). No banco,
bootstrap `NULL` em 9/15 avaliações (60%) — todos os MACD 1d, TrendRSI PETR4/VALE3.
`_global_confidence` converte `None` em 0 com `or 0` (`engine.py:220`, I15). S4-07
adiciona: 12 trades de +1%, 1 por mês, 12 meses distintos → **IC = [0,01; 0,01]** —
colapso exato no valor observado; 12 meses com 1 trade cada, espalhados por 4 anos,
passam A2 sem 12 meses de exposição (ver I-58).

**I-03 — MON-1 (S1-08, S6).** `learning/monitor.py:100-108` (ramo sem avaliação:
demais campos `None`, só `max_drawdown=0.0`; S6 cita `:124`). Dado inventado num
sistema que promete "nunca inventar dado". Menor impacto prático hoje —
`detect_degradation` compara snapshots. **Divergência de gravidade:** S1 classifica
como importante; S6 como menor — ver Apêndice A. Classificação consolidada:
importante.

**I-40 — SEL-MIX (S6, S4-13).** `learning/selector.py:148-179`: `bootstrap_ci_low/high`
vêm do `bootstrap_json` da avaliação global; não existe bootstrap por regime em
lugar nenhum. S4-13: diagnóstico de regime existe
(`storage/reports/diagnostico_regime_2026-12-06.json`, veredito "inconclusivo"):
MACD BTC 1h — tendência 17 trades, +1,59%/trade; consolidação 55 trades, +0,47%.
TrendRSI BTC 1h — tendência 94 trades, −0,55%; consolidação 285 trades, −0,05%.
Há diferença descritiva por regime, mas **nenhuma célula tem bootstrap próprio**
(13/13 células "sem evidência (sem IC próprio)"). A11 (expectância > 0 em ≥ 2
regimes com ≥ 10 trades) não pode ser avaliada com IC por regime. O período de
desenvolvimento (2024–2026, forte tendência de alta em BTC) é exatamente o regime
em que um viés de alta seria confundido com edge — hipótese, não fato.

**I-41 — M12 (S6).** `learning/selector.py:348-350`: sort por `bootstrap_ci_low`
sem guarda; só chegam aprovadas (critério 1 exige `ci_low > 0`). Seguro por
invariante implícita, não por construção.

**I-42 — BIN-1 (S6, S4-06).** `strategies/metrics.py:222` (`binomial_pvalue`,
`p0=0,5`, unilateral); docstring já o rotula "métrica complementar (ressalva do
Atlas)". O seletor nunca o lê — correto. **Nulo correto medido por S4 (reprodução
2y, 200 simulações R1 por caso, mesmos custos e durações):** a taxa de acerto de
entradas aleatórias **não** é 0,5 — BTC 1h TrendRSI 0,369 (observada 0,257); BTC 1h
MACD 0,428 (observada 0,351); BTC 1d TrendRSI 0,392 (observada 0,222); PETR4 1d
TrendRSI 0,652 (observada 0,667). O p0=0,5 erra de −0,13 a +0,15 conforme o caso —
simultaneamente anticonservador num caso e conservador noutro. Nulo correto para
spot: a taxa de acerto sob entradas aleatórias com as mesmas durações e custos (a
média R1) — ou abandonar o binomial para spot. Para binárias, o nulo correto já
está estabelecido na V2.2 (§2.7): `p0(q) = 1/(1+q)` por nível de payout. Os
p-valores binomiais históricos não mudam nenhum veredito (todos corrigem para 1,0).

**I-43 — WF-1 (S6).** Doc afirma "≈48 anos para 1d" (`docs/FASE4_ARQUITETURA_TECNICA.md:576`):
17.530 linhas / 365 = 48,0 anos, mas / 252 pregões = **69,6 anos** p/ B3/FIIs.
`strategies/walkforward.py:150-156` recalcula indicadores por janela; blocos A8
repartem trades de um único backtest global.

**I-44 — SAMP-1 (S6, S4-09).** Banco: 12/15 combinações com < 30 trades; MACD
MXRF11/PETR4 globais com **2 trades** (evaluations seq 9 e 15, `n_trades=2`).
`learn()` sem piso global (grep por mínimo em `learning/engine.py:learn` = nenhum).
Piso de regime (5) > piso global (0) — inversão intacta. S4-09: o fundamento anterior
(piso 10, via binomial ×30) foi descartado por proibição expressa de Kauã — sem o
binomial, não resta âncora derivada para 10 **nem para 5**: pisos 5 e 10 são idênticos
no global histórico (9 sobreviventes; nenhum n global entre 5 e 9). O 5 reusa o piso
de regime já existente e elimina a inversão. **O piso 5 é convenção defensável, não
resultado estatístico.** O argumento a favor de *algum* piso é real e medido
(REVISAO §4.2.3: nos 6 casos n=2–4, o maior trade representa 41–99% do |PnL|).

**I-45 — COST-1 (S6, S4-10).** Nenhuma função de sensibilidade: grep `sensibil` em
`learning/lab.py`, `learning/selector.py`, `strategies/backtest.py` = 0. `LabConfig`
custo único fixo (`lab.py:114-115`). S4-10 (reprodução 2y, warm-up 250): o MACD BTC
1h **inverte o sinal da expectância** ao aplicar custos — custo zero: +0,16%,
PF 1,03; 0,1% + 5 bps: −0,14%, PF 0,87; B3 proposta (0,03% + 10 bps): −0,10%,
PF 0,89; ×1,5: −0,29%, PF 0,80. O edge bruto (+0,16%/trade) é menor que o custo de
ida-e-volta (~0,30%). No banco (desenvolvimento 4y), o mesmo MACD BTC 1h é +0,73%
líquido: a conclusão depende da janela, não só dos custos. A sensibilidade relevante
é custo-zero vs custo-real, não a escolha entre as duas propostas.

**I-66 — A4 não implementado (S6).** Definição (Fase 4 §8.1): "expectância ≥ 0,2%
por trade" — piso de materialidade econômica (custo ida-volta ~0,3%). Status: proposta
com justificativa; decisão humana pendente. **A4 não está implementado em código.**
Efeito medido por S6 (banco): as 14 expectâncias dos aprendizados "com evidência"
são **todas ≥ 0,35%** (0,35% a 13,12%) — **todas passam A4**. Ou seja: **A4 não
resgataria nem reprovaria nenhum dos 14**; o filtro que falha nos 14 é **A3** (IC),
não A4. A4 é ortogonal ao B5.

**I-65 — A10/E17 (S6).** `strategies/metrics.py:312-314` — `outperformance_diluted =
total_return` (líquido) − `buy_hold_diluted` (bruto de custos). Uma estratégia que
replica exatamente o B&H nos períodos investidos **reprova** A10 pelo valor dos custos
(~0,30% por trade ida-volta). O §4.5.5 da Fase 4 declara o benchmark "bruto de
custos", mas a tabela §8.1 — o artefato que vira código — não diz isso. O defeito é
documental, não numérico (a assimetria é conservadora por construção). A10 como
critério forward não está implementado (SEL-2 não existe).

### Identidade, registro e reprodutibilidade

**I-19 — Testes de regressão ausentes (S1-25, S6).** `ls tests/ | grep -i "b5|family"` —
vazio. Não existem `tests/test_b5_regressao.py` (9 testes exigidos pelo plano §3.3
item 1, incluindo determinismo do bootstrap seed 7/10.000 resamples e matriz exaustiva
de `_verdict`) nem `tests/test_learning_family.py` (`test_family_m_unico_por_janela`,
`test_recorrecao_revoga_significancia`, `test_r1_bruto_nunca_decide` — plano §3.1
FAM-1). Os testes existentes de bootstrap (`tests/test_exp0_bootstrap.py:28`) fixam
só seed 42 / 200 resamples em sintético (M13). `grep congelamento|truncamento` em
`tests/` = 0 ocorrências (BORDA).

**I-48 — TEST-FRACO (S6).** `learning/simulation.py` 214 linhas / **3 testes**; contagem
estática total **580** `def test_` (reproduzido). `reports/cycle.py` só via monitor
(ver I-11).

**I-62 — E14 (S6).** `tests/test_learning_selector.py:181-193`: `_good_cell` com
`"wf_windows": 6, "wf_windows_pf_gt_1": 5`; nenhum teste com `wf_windows` em {7, 14}
nem ≠ 6 que devesse passar. A suíte 580/580 não distingue `== 6` de `>= 6`.

**I-64 — E16 (S6).** `tests/test_learning_lab.py:444` (`test_regressao_exp1_exp2` —
só BTC 1h) com `assertEqual(out["wf_windows"], 6)` (`:497`); nenhum teste reexecuta
série 1d com override 250/125. Valores WF 2–3 das 12 combinações 1d no banco não
têm oráculo em teste.

**I-72 — S4-15: reprodutibilidade (NOVO, parcial).** O que funciona: cada avaliação
registra `git_commit`, `pandas_version`, `python_version`, `r1_seed`, `r1_n_sims`,
`family_m`, `warm_up`, `fee_pct`, `slippage_bps` (banco: pandas 3.1.2, python 3.12.3,
1 commit distinto `4439311…`, `r1_n_sims=1000` em todas). As 15 reproduções R1
N=1.000 foram reproduzidas exatamente (15/15, diferença 0,0). O que falta:
`requirements.txt` sem pin e **sem lockfile** — o ambiente não é reproduzível por
construção (ver I-47); o commit registrado (`4439311`) é ancestral do HEAD atual
(`104bc33`) e o descritor inclui `git_commit` (B-03): os 15 experimentos **não são
reexecutáveis com a mesma identidade** no HEAD atual; o manifesto de dados só
alimenta o uuid5 da identidade — `ExperimentRecord`/`EvaluationRecord` não têm
campo de manifesto persistido (ver I-21).

**I-21 — T1: `data_manifest` não persistido (S2, S6).** `learning/lab.py:333-340` usa
o manifesto só para a identidade uuid5 do experimento. **Não existe coluna de
manifesto** em `experiments` nem em `evaluations`; 0 ocorrências de "manifest" nessas
tabelas. `MarketBar.manifest_ref`/`SeriesManifest` (C1) nunca construídos fora de
testes. `git_commit` uniforme `44393115…` é insuficiente sem hash/fonte dos dados.
Consequência adicional: a base de proventos (Yahoo ajustado = retorno total vs Brapi
= só preço) está no manifesto do arquivo, mas **não** no registro da avaliação —
impossível distinguir, pelo banco, uma avaliação sobre retorno total de uma sobre
só preço. Impossível reconstruir exatamente quais dados geraram uma avaliação sem
confiar no `git_commit` + arquivos atuais.

**I-23 — P-09: manifestos sem hash; carga não verifica o CSV (S2, NOVO).**
`save_history` (`data/history.py:225-265`) grava `rows`, `period_start`, `period_end`,
`quality` — mas **nenhum sha256 do CSV**. `load_history` (`:268-284`) lê o CSV e o
JSON e **não confere** `manifest["rows"]` vs linhas lidas, nem hash algum. Uma edição
silenciosa do CSV (ou troca do arquivo) não é detectada na carga; todos os backtests
e os 21.014 contextos derivam desses CSVs sem verificação de integridade na leitura.
(O manifesto de 4 anos tem o mesmo formato — o problema vale para o holdout também,
mas não foi verificado lá.)

### Dados de mercado

**I-20 — Q1/P-05: volume zero real entra no backtest sem registro (S2, S6).**
`storage/history/coinbase/BTC_1h.csv` tem **10 candles com volume 0**, OHLC repetido
(flat), em dois blocos: 2025-10-25 16:00–20:00 UTC (5 candles, 111600,61) e
2026-05-08 02:00–06:00 UTC (5 candles). Consequência no banco: **5 contextos com
`volume_ratio=0`** (BTC 1h, 2025-10-25 16:00–20:00Z) — o bloco de out/2025 está
dentro da janela de desenvolvimento e entrou no backtest. `data/history.py:156-157,
201-202`: `validate_history`/`clean_history` só descartam volume **< 0**; não há
campo de volume zero no manifesto (`quality` só conta `dropped_negative_volume: 0`).
A sinalização existe só em `indicators/validation.py:62-69` (warning em `df.attrs`)
e **nada lê esses warnings**; TrendRSI bloqueia BUY com ratio 0, mas SELL (só EMA)
não depende de volume. Detecção de revisão de candle / divergência entre fontes:
**inexistente** (U05).

**I-32 — S3-07: `volume_ratio` distorcido pelos volumes zero (S3, NOVO).**
`indicators/volume.py:volume_ratio` = `volume / SMA20(volume)`; a SMA inclui as
barras de volume zero. Barras zero **reduzem** o denominador e **inflam** o
`volume_ratio` das barras vizinhas, facilitando o gate `volume_ratio ≥ 0,5` do
TrendRSI/V2 justamente após dados inconsistentes. O gate em si funciona no caso
direto (volume 0 → ratio 0 → WAIT), mas a contaminação via SMA é real. Limiar 0,5
é leniente, o que limita o dano.

**I-31 — S3-06: backtest não verifica gaps/continuidade (S3, S6 GAPS).**
`strategies/backtest.py:_validate` (linhas ~115-140): verifica close sem NaN e > 0,
timestamps ordenados e únicos, sinais válidos, símbolo/fonte únicos. **Não verifica
intervalos regulares.** Um gap faz o sinal da linha `i` executar no fechamento de
`i+1`, que pode estar horas/dias depois — silenciosamente. Inconsistência OHLC é só
`warning` (`validation.py`), e o backtest usa `close`/`high` sem checar. Não foi
possível verificar independentemente a alegação de "0 gaps" do BTC 1h
(`PLANO_EXPERIMENTOS.md:339`) sem acessar `storage/history_4y/` — fica como **não
verificado por esta seção**, não como fato. GAPS: `data/history.py:163-171` detecta
gaps (truncados em 10) e o lab não lê qualidade (grep `quality` em `learning/lab.py` = 0).

**I-67 — Ordem de fontes B3 invertida; proventos sem marcação comparável (S1-26, S6 PROV, S3-11).**
`data/collector.py:36-43` (Yahoo primária → Brapi fallback) vs
`data/history.py:fetch_b3_history` (Brapi primária → Yahoo fallback). A inversão muda
o tratamento de proventos: Brapi = `price_only` (dividendos ignorados — subestima
retorno total de FIIs), Yahoo ajustado = `adjusted` (retorno total). O mesmo ativo pode
ter séries com tratamentos diferentes conforme o caminho de coleta. O manifesto registra
a fonte e o tratamento, o que mitiga — mas nada impede as duas séries coexistirem para
o mesmo ativo. PROV: séries Brapi (`price_only`) vs Yahoo (`adjusted`) sem marcação por
série no manifesto (`data/history.py:16,43-44`). S3-11: o B&H de referência é bruto
(sem custos) enquanto a estratégia é líquida — direção do viés: conservadora (faz a
estratégia parecer pior). Uma estratégia comprada em PETR4/VALE3 receberia dividendos
não contabilizados — retornos e B&H subestimados nessas duas células.

**I-46 — Q2: fallback troca timeframe silenciosamente (S6).** `data/collector.py:33-40`:
Yahoo falha → Brapi diário; o DF não carrega timeframe; `collect()` nem recebe
timeframe. I-63 (E15): `tests/test_data_collector.py:17-23,40-46` — DF mockado sem
coluna de timeframe; teste asserta só `source`, `cached`, `len(df)`. Q2 invisível por
construção.

### Aprendizado, evolução, monitor, seletor

**I-33 — SEC5-02: a evolução (Nível 2) nunca executou no banco real (S5, NOVO).**
`hypotheses` com título `Investigar: …` = **0**. `scripts/primeira_carga_fase3.py`
importa `context, engine, lab, monitor, selector` (linhas 50–54) — **não importa
`evolution`** — e `run_cycle()` nunca rodou sobre dados reais. Prova por reprodução:
ao executar `evolution.propose_from_learnings()` sobre a **cópia** do banco, ela
gera **8 propostas** — logo, se tivesse rodado no banco real, elas existiriam.

**I-34 — EVO-1/EVO-2/SEC5-03: a evolução propõe a partir de "sem evidência" (S5, S6).**
`learning/evolution.py:144-148`: filtro só por `confidence` em `media`/`alta`, sem
checar evidência. Banco: 6 aprendizados `media` "sem evidência". Na reprodução sobre
a cópia, das 8 propostas geradas, **6 partem de aprendizados negativos** (ex.:
`Investigar: trend_rsi v1.0.0 BTC 1h (global)` — expectância −0,17%, PF 0,79, "sem
evidência de vantagem" — com statement "o padrão observado (…sem evidência de
vantagem) se reproduz quando testado…"). EVO-2: critério "30 trades/célula" só em
texto (`_CRITERIA_SAMPLE`, `:44-48`); o n da célula nunca é verificado no código de
proposta; `_build_statement` copia o statement do aprendizado. **Divergência de
gravidade:** S6 classifica EVO-1 como bloqueador; S5 classifica SEC5-03 como
importante — ver Apêndice A. Classificação consolidada: importante (a evolução
nunca executou — ver I-33 — então o defeito é latente, não vivo).

**I-36 — SEC5-05: hipóteses motoras paradas em `proposta` (S5, NOVO).**
`hypotheses` origem `motor` = 2 (MACD BTC 1h global e consolidação, pré-registradas
2026-12-08T02:29:57Z — derivadas dos aprendizados B5 nº 1–2, ou seja, **de afirmações
falsas**). Critérios declarados: "expectância líquida > 0 com IC 90% do bootstrap
com limite inferior > 0 **em segmento de validação**; R1 p-valor corrigido < 0,05;
ao menos 30 trades". Mas **15/15 avaliações são segmento `desenvolvimento`** — não
existe nenhuma avaliação em `validacao`. Agravante estrutural: **não existe nenhuma
função de produção que transicione uma hipótese** — `append_hypothesis_state` só é
chamado com `new_state="proposta"` (`lab.py:236`, `engine.py:403`, `evolution.py:176`);
os estados `em_validacao`/`confirmada`/`refutada` existem no contrato
(`core/contracts.py:633`) mas nenhum código os escreve.

**I-37 — SEC5-06/MON-2: monitor nunca detectou degradação em dados reais (S5, S6).**
`performance` tem 15 linhas, **no máximo 1 snapshot por combinação**;
`learning/monitor.py:check_degradation` exige ≥ 2 snapshots e devolve "amostra
insuficiente para comparar" com menos. `write_monitoring_report` **nunca foi chamado**
pela primeira carga e **não existe nenhum `monitoramento_*.json`** em
`storage/reports/`. MON-2: `detect_degradation` (`monitor.py:133-211`) alerta só
sobre expectância/PF pontuais; 0 ocorrências de `ci`/`bootstrap`/`signific` no trecho.

**I-38 — SEC5-07: não há adaptação a regime (S5, NOVO).** O regime é classificado
(`learning/context.py`, só ADX(14), `ctx-v1`) e agregado
(`engine.aggregate_by_regime`) e anotado (`selector.recommend` registra
`regime_evidence`), mas **nada muda comportamento em função do regime**:
`strategies/` e `risk/` nunca recebem o regime; o seletor escolhe pela linha
**global**; nenhum parâmetro, sinal, limite ou tamanho de posição varia por regime.
A ideia de "aprender em cada operação e evoluir" não tem nenhum mecanismo de
feedback que altere decisões futuras — o aprendizado é registro, não adaptação.

**I-39 — SEC5-08: veto por convenção; `None` passa como aprovado (S5, NOVO, latente).**
`learning/selector.py:check_criteria` veta só quando `library_state == "REPROVADA"`;
`core/library.py:current_state` devolve `None` quando não há evento de estado.
Reprodução na cópia: célula sintética com números bons → `REPROVADA` =
`sem_evidencia`, mas **`None` = `aprovada`** e `VALIDADA` = `aprovada`. Hoje não é
alcançável pela API pública (`register_version` sempre grava o estado inicial e o
lab exige versão registrada), mas não há default-deny nem restrição no banco.

**I-35 — SEC5-04: drawdown neutralizado na demo (S5, NOVO).** Reexecução de
`scripts/risk_demo.py` (10/12/2026, saída idêntica à documentada): sem risk −76,33%,
377 trades, DD 79,04%; **com RiskManager: −55,57%, DD 58,43%, 461 trades (88 stops,
54 takes, 319 sinais), entradas bloqueadas `{'bloqueado: daily_loss': 11}`, 3 dias
bloqueados, 0 bloqueios por drawdown**. Causa: `risk_demo.py` chama
`mgr.reset_day(capital=equity)` **a cada virada de dia**, e `risk/manager.py:reset_day`
com `capital` informado **reinicia o pico (`peak_equity = capital`) e libera o
bloqueio por drawdown** — o limite de 10% passa a valer só contra a abertura do dia,
nunca contra o pico histórico. Em 2 anos, **zero bloqueios por drawdown** apesar de
um drawdown de 58,43% (5,8× o limite). O risco reduziu a perda, não criou vantagem —
e o número final continua catastrófico.

**I-09 — D6: `risk/` órfão (S1-14, S5 SEC5-09).** Só `scripts/risk_demo.py:25`,
`tests/test_risk_*.py` e `tests/test_exp0_g0.py:29` importam `risk/`. Nenhum módulo
de `core/`, `learning/`, `strategies/` ou `reports/` importa `risk/`.
`docs/FASE4_ARQUITETURA_TECNICA.md:60,89,118,651` confirma: "implementado, NÃO
aprovado — não integrado, não ativado". 41 testes de risco passam sobre um módulo
que nada no sistema usa. `core/governance.py:170-175` (`guard_ativacao_risco`) exige
escopo `ativacao_risco`; **0 aprovações** com esse escopo no banco. O risco é avaliado
**depois** da decisão, nunca antes — a única presença de risco na decisão é o
`risk_note` do seletor, que apenas relata o `max_drawdown` histórico.

### Estratégias e backtests

**I-27 — S3-02: relatório legado com `warm_up=0` (S3, NOVO).**
`scripts/reevaluate.py:114,117`: `evaluate_strategy(...)` e `walk_forward(...)`
**sem `warm_up`** → default `0`. Os indicadores são calculados do zero e **pontuados
desde a linha 0**, sem aquecimento. Comparação (`storage/reports/reevaluation_2026-12-06.json`
vs `reevaluation_lab_4y_2026-12-06.json`, BTC 1h): TrendRSI −76,33% (377 trades,
PF 0,61) vs −53,64% (379 trades, PF 0,79); **MACD −12,70% (74 trades, PF 0,90) vs
+48,27% (72 trades, PF 1,31)**. O MACD **muda de sinal** entre os dois relatórios.
O relatório do lab (warm-up 250, com `warmup_proof` de erro máx. 4,35×10⁻⁹) é o
metodologicamente correto; o legado é um artefato pré-correção que continua publicado
e citável sem marca de superseded. Não localizei nos docs consultados o registro de
que a causa da divergência é o `warm_up=0`.

**I-28 — S3-03: WF do MACD depende de 1 janela (S3, NOVO).** Janelas MACD BTC 1h
(retorno / trades / PF): −7,33%/8/0,61; **+47,28%/8/134,50**; −0,63%/6/0,94;
+24,13%/9/5,04; −5,68%/12/0,62; −9,36%/10/0,49. PF agregado 1,70 e média +8,07% vs
mediana −3,15%. A janela 2 (01/09–30/11/2024) contém o trade de +30,92%; sem ela, o
WF do MACD é negativo em 4 de 5 janelas restantes. O critério 4 do seletor (≥ 4 de 6
janelas com PF > 1) não é atendido (2/6) nem sob a SEL-1 opção B. O "INVESTIGAR" não
deve ser lido como "quase aprovado": é um veredito de inconsistência.

**I-29 — S3-04: "MACD venceu por perder menos" é falso por trade (S3, NOVO).**
Perda média por trade perdedor: MACD **−2,87%** vs TrendRSI **−1,25%**. O MACD perde
**mais que o dobro** por trade perdedor. O que é verdade: perde menos **no agregado**
(−R$ 15.619 vs −R$ 25.342) porque opera 5,3× menos; paga 65% menos taxas; ganha maior
por trade vencedor (+5,23% vs +2,60%) e acerta mais (44,4% vs 28,0%). Formulação
correta: "venceu por operar menos, segurar mais e ganhar maior quando acerta — não
por perder menos por operação". Afeta `DIAGNOSTICO_MACD_BTC1H.md` e
`RESUMO_TECNICO.md:403`. Não muda nenhum veredito, mas muda a hipótese a investigar.

**I-30 — S3-05: EXP-1 sem pré-registro no banco (S3, conhecido-parcial).**
17 hipóteses; 15 são "Replicação EXP-1/EXP-2" com `preregistered_at` em **08/12/2026**
(primeira carga) e `statement` do tipo "a reexecução reproduz n_trades=379 e
total_return=−0,5364 (tolerância 1e-9)" — **pré-registro da replicação, não do
experimento original**; 2 são hipóteses motoras criadas **após** os resultados. Nenhuma
`hypothesis_states` além de `None → proposta`. A EXP-1 (06/12) foi executada a partir
da metodologia descrita em `docs/PLANO_EXPERIMENTOS.md`, sem `HypothesisRecord`
anterior à execução. A EXP-2 é a exceção correta: `docs/HIPOTESE_VARIANTE_TRENDRSI_BREAKOUT.md`
(06/12/2026, aprovação do Atlas **antes** de qualquer teste, falsificadores
explícitos). Consequência: os vereditos da EXP-1 são válidos como **experimento
documentado e reproduzido**, mas não como experimento pré-registrado; a família
`m=14` foi declarada no plano, não num registro imutável anterior ao teste.

**I-70 — S4-11: warm-up (NOVO, parcial).** Reprodução 2y (`calc2.py`, `verify_warmup`,
tol 1e-6): BTC 1h warm-up 200 → erro máx 2,17e-07 ✓; 250 → 1,52e-08 ✓. BTC 1d
200 → 1,28e-07 ✓; 250 → 4,63e-09 ✓. **PETR4 1d (496 linhas): erro** — "Histórico
insuficiente para comprovar warm-up 250: a referência tem 296 linhas antes das
avaliadas, precisa de ao menos 500" (`warmup.py: warmup_error` exige
`n_history >= 2·warm_up`). Na série de 4 anos o histórico basta e a prova passa; no
arquivo de 2 anos ela é inexequível. Achado novo na forma: a comprovação depende do
comprimento da série e **não é um portão** — `reevaluate_lab.py:149` registra
`warmup_proof` e imprime, mas nada reprova se `ok=False`; se `verify_warmup` levantar
exceção, o script quebra em vez de registrar "não comprovado". OBV/VWAP são excluídos
da prova por serem indicadores de nível — correto como decisão, mas o VWAP nunca é
usado por nenhuma estratégia, então a exclusão não tem consequência prática.

**I-71 — S4-12: vazamento na fronteira do holdout via `verify_warmup` (NOVO).**
`scripts/reevaluate_lab.py:149` e `scripts/run_exp2.py:272` chamam
`verify_warmup(df, ...)` com `df` = **série completa de 4 anos**, **antes** de
`split_development` truncar no início do holdout. `indicators/warmup.py:verify_warmup`
→ `warmup_error`: a referência é `compute_all(df)` (série inteira) e o erro é medido
nas **últimas 200 linhas avaliadas** — que estão dentro do holdout (últimos 12 meses,
~8.760 linhas em 1h). O escalar `max_error` da prova de warm-up é calculado **a
partir de closes do holdout** e vai parar no relatório
(`reevaluation_lab_4y_2026-12-06.json`, `warmup_proof`). Isto contradiz o docstring
dos próprios scripts ("HOLDOUT FECHADO… nenhum dado do holdout entra na avaliação").
**Escopo preciso do dano: não contamina vereditos** — o escalar não alimenta nenhuma
decisão de estratégia, seletor ou motor; é decorativo. Mas é um **segundo toque no
holdout**, distinto da exceção histórica conhecida das 21.923 linhas, e invalida a
afirmação de fechamento total. `primeira_carga_fase3.py:240-246` e os scripts de
diagnóstico truncam **antes** de calcular indicadores — estão limpos neste ponto.

**I-69 — S4-08: cobertura do bootstrap nunca demonstrada (NOVO, parcial).**
O projeto nunca validou a cobertura do IC de 90% por simulação controlada. S4 testou
com DGP próprio (`calc1b.py`: retorno = μ + efeito-mês + ruído-trade; 24 meses × 15
trades; 120 réplicas; 1.000 resamples; IC percentílico como em `bootstrap.py`):
efeito-mês sd 0,00 → cobertura 0,933; 0,02 → 0,867; 0,05 → 0,883 (nominal 0,90;
largura média 0,0084 / 0,0152 / 0,0328). Leitura honesta: **não demonstrou falha
catastrófica** — com 120 réplicas o erro-padrão é ~0,03, então 0,867 está a ~1 EP do
nominal; o método parece aproximadamente calibrado neste DGP. Mas isto é **a**
simulação do Especialista 4, num DGP que ele escolheu, não uma validação do projeto —
e não cobre os casos reais de risco: trades que cruzam a fronteira do mês, durações
longas correlacionadas, meses com 1–2 trades. **Para o spot, a cobertura continua não
demonstrada**; a validação por simulação controlada é pré-requisito antes de usar o
IC como critério (A3). A divergência de cobertura do BB dia (0,888/0,908 vs 0,855) é
do escopo binário, já investigada na V2.2 §4.7 — herdada, sem re-abrir; 0,855 não pode
ser citado.

**I-73 — S4-16: família efetiva maior que m=15 (NOVO, hipótese).**
m=15 conta as combinações da EXP-1 + EXP-2. Mas o mesmo desenvolvimento foi olhado
outras vezes: EXP-0, diagnósticos (`diagnose_macd_1h`, `diagnose_regime` — o MACD BTC
1h foi diagnosticado *porque* parecia promissor), reavaliações (`reevaluate.py`,
`reevaluate_lab.py`), EXP-2 (variante criada após ver os resultados da EXP-1) e as
revisões Loide/Luffy/Atlas. Cada olhar que seleciona o que investigar *depois de ver
resultados* é uma tentativa não contada. A FASE4 §4.5.3 trata peeking só para o
forward; para o desenvolvimento não há regra de contagem de olhares. **Hipótese:**
a família efetiva é > 15 e o `p_corr` com m=15 é, portanto, um piso otimista. O
excedente não foi quantificado — não há registro de todos os olhares para contá-los.
Implicação: mesmo que um R1 futuro passe com m=15, a correção deveria ser lida como
mínima, não exata.

### Governança, integridade e âncora

**I-25 — G1/P-12: governança declarada, não imposta na gravação (S2, S6).**
Nenhum código de produção chama `require()`/`guard_*` fora de `core/`;
`learning/lab.py:run_experiment` e `learning/engine.py` gravam sem checar aprovação.
No plano do banco: nada em `_append` (`core/memory.py:868`) impõe aprovação — a
append-only garante imutabilidade, não autorização. Qualquer código pode gravar
experimento sem aprovação; a governança vive só em `library` e `open_holdout`.

**I-26 — A3/A4/P-14: nunca houve backup nem restore real (S2, S6).**
`storage/memory/backups/` **não existe**; `docs/memory_restores.md` **não existe**.
O código de backup (API online + verificação antes de declarar bom + retenção de 30
diários) existe e, no backup, está correto — mas **nunca foi executado em produção**.
O banco atual existe numa única cópia, sem nenhuma cópia verificada fora da VM.
Combinado com B-10, o primeiro restore real seria também o primeiro teste do caminho
— com o defeito de verificação tardia ainda presente.

**I-22 — D2/I7/M10/P-07: atestação da âncora desatualizada (S2, S6).**
`docs/PROVA_ANCORA_EXTERNA.md` lista **3 checkpoints** (até `cefd9c7b`, Fase 2) e
hashes `b66c5aee…` / `94c7032f…`. Estado atual: **4 checkpoints** (inclui `67a164b8`,
Fase 3); hashes atuais `91b2d120…` (manifesto) / `1686131d…` (espelho), medidos por
`sha256sum`. `scripts/verificar_ancora.py` retorna **OK (exit 0)** — a ferramenta
funciona; só o documento de atestação está desatualizado. Um terceiro que seguir o
procedimento do doc falha na comparação. Não existe **nenhum arquivo `.ots`** no repo
nem em `~/.orion-anchors/`: a "âncora externa" é só o espelho local na mesma VM, sem
carimbo de tempo externo (M10). Re-atestar exige: re-rodar o procedimento do doc para
os 4 checkpoints, atualizar os hashes no doc e, para ser âncora de fato, gerar o
carimbo OpenTimestamps (nunca gerado).

**I-24 — VERIF-OK/P-10: `verify_integrity` dá `ok` com manifesto ausente/divergente (S2, S6).**
Reprodução: ao rodar `verify_integrity(persist=False)` numa cópia com `manifest_path`
inexistente, o resultado foi `verdict: ok` com **27 mismatches** do tipo "checkpoint:
espelho tem entrada que o manifesto não tem (…) — o espelho prevalece; reconstruir o
manifesto". A regra está no código (`core/memory.py:1722-1732`): divergência
manifesto↔espelho é "recuperável" e não derruba o veredito se cadeia e ponto estiverem
íntegros. O mecanismo concreto é novo nesta reprodução: **manifesto ausente é tratado
como manifesto vazio, não como erro** — e o veredito continua `ok`. Um auditor que
leia só o veredito não percebe que a comparação de checkpoints não aconteceu. Com os
caminhos corretos, o mesmo comando dá `ok` com 0 mismatches — o problema é a semântica
do veredito, não o estado atual do banco. **Divergência de gravidade:** S2 classifica
como importante; S6 classifica VERIF-OK como menor — ver Apêndice A. Classificação
consolidada: importante. **Nuance:** S5 observou os mesmos 27 mismatches na sua
reprodução e os atribuiu a artefato da cópia (a cópia resolve o manifesto para `/tmp`,
onde ele não existe), verificando por leitura direta que manifesto e espelho são
idênticos (27 entradas, 4 checkpoints) — o que confirma que o defeito é a semântica
do veredito, não divergência real entre manifesto e espelho.

### Código, arquitetura e documentação

**I-04 — Docstrings falsas (S1-09, NOVO).** `learning/__init__.py` afirma "nenhum
deles toca em `core/`, `strategies/` ou `risk/`" e "leem e escrevem SOMENTE via
`core/memory`" — refutado pelos imports de `lab.py:39-53` e `adapters.py:14-15`.
`core/__init__.py` afirma que os módulos do desenho "são Fases 3+ e não existem
ainda" — a Fase 3 existe. Um leitor que confie nesses docstrings entende errado a
arquitetura e a direção das dependências (na realidade `learning/` depende de
`strategies/` e `indicators/`, não o contrário).

**I-05 — `periods_per_year_for` hardcoded (S1-10, NOVO).** `learning/adapters.py:36-53`
— só aceita `BTC 1h → 8760`, `BTC/ETH 1d → 365`, `PETR4/VALE3/HGLG11/MXRF11 1d → 252`;
qualquer outro par levanta `ValueError`. Efeito prático: `lab.run_experiment()`
(lab.py:372) falha para ETH 1h e para **qualquer** timeframe do novo objetivo de
opções binárias (M1, 5/10/15 min) — o núcleo spot não é reutilizável para o novo
objetivo sem alterar este adaptador (e o `LabConfig`, cujos `wf_train_size=4320/
wf_test_size=2160` também são calibrados só para BTC 1h).

**I-06 — DUP (S1-11, S1-28, S6).** `_simulated_trade_return` em
`learning/adapters.py:137`, `scripts/reevaluate_lab.py:136`, `scripts/run_exp2.py:112`;
`verdict` em `scripts/reevaluate.py:58`, `scripts/reevaluate_lab.py:97`,
`scripts/run_exp2.py:73`; `_fmt` em 6 scripts; `_now()` em 4 módulos de `learning/`;
`trend_rsi.py` vs `trend_rsi_breakout.py` duplicados; dois walk-forwards vivos
(`walk_forward` usado por scripts legados e `walk_forward_lab` usado pelo lab).
`evaluate_strategy` (split 70/30 legado, `backtest.py:274`) e `walk_forward` (legado,
`walkforward.py:27`) continuam vivos ao lado do modo lab, com semântica diferente
(treino só como aquecimento, `train=None` nas janelas) e sem marcação de qual é canônica.

**I-07 — Código morto (S1-12, S6 MORTO).** `data/stooq.py`: `data/collector.py:1-15`
importa só `brapi, cache, coinbase, storage, yahoo`; `grep -rn stooq` fora de
`data/stooq.py` só encontra `tests/test_data_stooq.py` (1 teste, com mock). O docstring
do collector declara Stooq "avaliado e descartado", mas o módulo permanece no pacote e
é testado — um teste verde sobre código que nenhuma rota de produção alcança.
Também: `data/coinbase.py:60` `fetch_price`; `dashboard/` só `__init__.py`; `reports/`
só `cycle.py`.

**I-08 — Dashboard ausente (S1-13, NOVO como constatação).** `dashboard/__init__.py`
contém só a docstring `"Painel de controle (Streamlit) — futuro."`; `requirements.txt`
mantém `# streamlit>=1.30` comentado e `tests/test_structure.py:62` **proíbe**
`streamlit` em requirements. Nenhum teste, nenhum módulo, nenhuma rota cobre dashboard.
O README lista `dashboard/ # painel Streamlit (futuro)` e a FASE1 previa painel.

**I-10 — `r1_eval` sem `try` (S1-15).** `learning/lab.py:393-401` chama `r1_eval(...)`
sem `try`; `r1_eval` (`adapters.py:164-193`) chama `generate_random_entries`, que
levanta `ValueError` se as durações não couberem. **Nuance verificada:** para trades
vindos de `run_backtest` isso não pode ocorrer — os trades nunca se sobrepõem, logo a
soma das pegadas cabe nas linhas avaliadas. O risco é latente (API pública + dados
futuros), não vivo. O desenho acerta em um ponto: o erro ocorre **antes** da transação,
logo não há escrita parcial. O custo é outro: em vez de registrar `r1_pvalue=None` com
motivo, o experimento inteiro é perdido.

**I-11 — `reports/` um só chamador (S1-16, NOVO).** `reports/cycle.py`
(`write_cycle_report`, com versionamento anti-sobrescrita) só é chamado por
`learning/monitor.py:17,303`. Cobertura só indireta via `test_learning_monitor.py`.
Funciona, mas é uma camada de um só uso sem teste unitário próprio.

**I-12 — README desatualizado (S1-17, NOVO).** Afirma "Testes: 25 no total", "53 no
total", "68 no total" — a suíte real tem **580**. A seção "Estrutura" marca `core/`,
`data/`, `indicators/`, `strategies/`, `risk/`, `dashboard/`, `reports/` como "(futuro)"
— todos existem (menos o painel). "Meta experimental: 80% e depois 90% de precisão"
contradiz o objetivo oficial atual. A Etapa 2 diz "B3/FIIs: Yahoo (primária, 1h) →
Brapi (fallback, diário)" — ordem que `history.py` inverte (I-67).

**I-13 — RELATORIO_FASE3 omite o B5 e diverge do banco (S1-18, S6 D-32).**
`grep -ci "b5" docs/RELATORIO_FASE3.md` = **0** — o relatório da Fase 3 não menciona
nenhuma vez o maior defeito conhecido do sistema que ele relata. Divergência
verificada por consulta `mode=ro`: `RELATORIO_FASE3.md:227` diz ETH 1d MACD WF **2/3**;
o banco (join evaluations×experiments) diz **1/3**. Conferi as outras 14 linhas da
tabela §5.3 — **todas as demais conferem** com o banco. Contagens §5 ("contexts 0 →
21.014; hypotheses 0 → 17; experiments 0 → 15; trades 0 → 779") **conferem** com o banco.

**I-14 — RESPOSTA §3.1→§3.3 (S1-19).** `docs/RESPOSTA_ATLAS_ETAPA3.md:38, 86, 100,
126, 569, 619, 631, 637` citam "plano §3.1" para B5/B5b. Verificado: `docs/PLANO_ATUALIZACAO_ORION.md`
§3.1 (linha 185) é "Cadeia estatística"; o critério B5 está na **§3.3 "Ciclo de
aprendizado" (linha ~819-830)**, item 2. As demais citações §3.1 do documento estão
corretas — o erro é específico a B5/B5b. A REVISAO_INTEGRADA registra a correção, mas
o arquivo em HEAD `104bc33` **não foi corrigido**.

**I-15 — RESPOSTA distribuição de n (S1-20).** Extração programática da linha 988: 26
valores, soma 781, seis 2s. Consulta `mode=ro` ao banco (células = combinação × regime
com ≥ 1 trade): **25 células, soma 779, cinco 2s** — exatamente a distribuição corrigida
que a REVISAO publica (D-R3-2). O erro é um "2" a mais na lista. Observação: a REVISAO
diz "cinco células com n = 2, não oito" — o arquivo tem **seis** 2s, não oito; a própria
frase de correção da revisão está imprecisa nesse detalhe (a distribuição corrigida que
ela publica está certa) — ver Apêndice A.

**I-16 — RESPOSTA cortada (S1-21).** `docs/RESPOSTA_ATLAS_ETAPA3.md:1130`, no meio da
§4.2/§5 da seção 3: `...[truncated 6019 chars]...`. O conteúdo perdido não é
recuperável do arquivo e não foi reconstruído (REVISAO §6 D-R3-1).

**I-17 — RESPOSTA 11 vs 17 (S1-22, S6).** `RESPOSTA:46` ("17 ocorrências no plano
apontam para seções sem esse número") vs `RESPOSTA:1899` e `:2218` ("11 ocorrências").
A REVISAO (§2.4, X6/D3) resolve como **17** e mapeia §6.1→§10.1 / §6.2→§10.2; o
arquivo em HEAD mantém as duas contagens. S6 confirmou por recontagem: o plano tem
**17 ocorrências** de "§6.1"/"§6.2" e **não existe seção §6.1** no plano (§6 é "Ordem
segura de implementação em fases", com subseções "Fase A–F"). O destino correto é
§10.1/§10.2 (ambos existem: `:1937` e `:1960`). O critério B5 está na **§3.3** do
plano (`:819`), não na §3.1.

**I-18 — Docs não versionados (S1-23, NOVO).** `git status --short` em HEAD `104bc33`:
untracked — `docs/REVISAO_INTEGRADA_ETAPA3.md`, `docs/PROPOSTA_ORION_OPCOES_BINARIAS*.md`
(4 arquivos), `docs/v2.1/`, `docs/v2.2/`. A própria revisão integrada que sustenta esta
operação e as propostas V2/V2.1/V2.2 **não estão em nenhum commit** — existem só no
working tree. Risco de perda/divergência (um `git clean` ou troca de máquina apaga o
trabalho). Não tocar sem autorização — só registrar.

**I-68 — DOCS (S6).** `docs/RELATORIO_FASE3.md:3` cabeçalho "aguardando auditoria final
(Debi)" vs §6 com auditoria final; `docs/PROVA_ANCORA_EXTERNA.md` desatualizada
(ver I-22); `docs/RESUMO_TECNICO.md:769` ainda "Fase 3 (…) não iniciada".

### Decisões de desenho e plano

**I-52 — E2 (S6).** Override 250/125 só em script (`scripts/primeira_carga_fase3.py:69-77`:
6 séries 1d com `(250,125)`); `LabConfig` default único 4320/2160 (`lab.py:123-124`); com
o default, 1d dá `method="backtest"`, `wf_windows=0` (`lab.py:200-202`).
`RELATORIO_FASE3.md` §3.2 resume "WF padrão 4320/2160" sem mencionar 250/125. Nenhum
documento congela 250/125.

**I-53 — E3 (S6, NOVO-4).** A decisão 6 do Atlas não especifica arredondamento — e o
documento da decisão **não está no repo** (só `RESPOSTA_ATLAS_ETAPA3.md`, que é a
resposta da Debi). O `ceil` **existe na resposta** (`RESPOSTA_ATLAS_ETAPA3.md:1470`:
`wf_windows_pf_gt_1 >= ceil(2/3 × wf_windows)`; `:2034` idem) — ou seja, a regra foi
escrita pela Debi na resposta, não demonstrada na decisão do Atlas. A não-monotonicidade
persiste: 4 janelas → 100% (4/4); 5 → 80%; 6 → 67%; 14 → 71% (10/14). P-17 continua
pendente (ratificação do `ceil` pelo Atlas).

**I-54 — E4 (S6).** WF 250/125, 4 janelas exigem n ≥ 1.000 linhas. 1d cripto 4 anos ≈
1.461 linhas → `(1461−250−250−125)/125+1 = 7` janelas; 1d B3 ≈ 1.008 pregões → 4
janelas (no limite). Com o default do lab (4320/2160), nenhuma 1d chega a 4 janelas
nunca (exigiria 13.210 linhas). A resposta §6 não distingue os dois casos.

**I-55 — E5 (S6).** A6 (`docs/FASE4_4.4_4.5_MOTOR_FORWARD_ESTATISTICA.md:645`): "taxa
0,15%/lado + 7,5 bps" = 1,5× dos custos de cripto (0,1%/5 bps). Custos forward B3/FIIs
0,05%/lado + 10 bps → 1,5× seria 0,075%/lado + 15 bps. Aplicado literalmente a B3,
triplica a taxa e reduz o slippage em 25%.

**I-56 — E6 (S6).** A11 (`docs/FASE4_ARQUITETURA_TECNICA.md:579`): "Todos os critérios
de aprovação são conjuntivos" (§8) vs "a aprovação — se ocorrer — é ROTULADA como
restrita àquele regime". Rótulo sustentado por ≥ 10 trades, abaixo do padrão de 30
por célula.

**I-57 — E7 (S6).** R3 (`:588`): "drawdown ≥ 50%, com n ≥ 30" — sem `n_months`
(R1/R2/R4 trazem "n ≥ 30 **e** n_months ≥ 12"). R4/A8 (`:576`): 2 blocos "sem
avaliação" → inconclusivo; R4 exige "0 de 4 blocos com PF > 1" — o caso 2 avaliados
(0 com PF > 1) + 2 sem avaliação não está definido.

**I-58 — E9/NMONTHS (S6, S4-07).** `strategies/bootstrap.py:47-51`: `n_months =
len(month_names)` — conta rótulos, não cobertura. 12 meses com 1 trade cada,
espalhados por 4 anos, passam A2. Fase 4 §4.2.6.2 promete cobertura que o portão não
garante. A docstring diz "12 meses completos", mas o código conta rótulos — e a
mensagem de erro (`:52-55`) repete "meses completos".

**I-59 — E10 (S6).** Plano §6 Fase B (`PLANO_ATUALIZACAO_ORION.md:1565-1575`): ordem
"SEL-2 (…); COST-1 + U03 (…)" — SEL-2 antes de COST-1, embora A6 exija a
sensibilidade que **é** COST-1/U03. DH-F4.5 é gate de entrada da **fase C**
(`:1608-1626`), uma fase depois de SEL-2 (fase B).

**I-60 — E11 (S6, NOVO-5).** `_latest_evaluations` (`learning/selector.py:56-76`) pega
a avaliação mais recente por combinação; o seletor **não lê `r1_n_sims`** (grep = 0
ocorrências em `selector.py`) e não há gate de atomicidade. **Nuance favorável
(NOVO-5):** `r1_n_sims` **já é persistido** por avaliação (`evaluations.r1_n_sims`,
schema verificado; todos = 1.000) — a correção não precisa de nova coluna, só do
gate/teste. Reduz o custo da correção E11 (P-23).

**I-61 — E13/F-R1-3 (S6).** `holm_adjust` só em `scripts/reevaluate_lab.py:297` e
`scripts/run_exp2.py:47`; nenhum código de `learning/` a chama; nenhum campo em
`EvaluationRecord`/`result_summary`. Holm só sobre os 14 binomiais; R1 nunca entram;
nunca sobre 2m=28.

**I-63 — E15 (S6).** Ver I-46: testes do coletor não veem Q2.

**I-47 — DEP (S6, NOVO-3).** `requirements.txt`: só `pandas>=2.0`, `numpy>=1.26`,
`requests>=2.31`; sem lock/pyproject/pytest. **Divergência de medição (NOVO-3):**
neste ambiente `numpy==1.26.4`, `pandas==2.1.4` (dentro dos pisos) — não `2.5.5`/
`3.1.2` como registrado na Etapa 1. O defeito (sem teto, sem lock) permanece; a
observação de majors acima do piso não se reproduz aqui — ver Apêndice A.

**I-49 — PERF (S6).** `fetch_all`: engine.py 7, selector.py 4, monitor.py 3,
evolution.py 4, context.py 2 ocorrências. Gargalo (`_as_utc_datetime` por escalar,
`learning/context.py:86-98`, 6,6 s de dedup) não re-executado nesta sessão — código
inalterado desde a medição da Etapa 1 (8,3 s p/ 0 novos).

**I-50 — IDX (S6).** grep `CREATE INDEX` em `core/memory.py` = 0 ocorrências.
`verify_integrity` O(n), sem índices além de PK/`seq`.

**I-51 — GOD (S6).** `core/memory.py` 2.257 linhas; `learning/lab.py` 474;
`learning/selector.py` 410; `strategies/backtest.py` 304 (`_run` ~119 linhas).

## 2.4 Menores — evidência resumida

| ID | Evidência |
|---|---|
| M-01 | `docs/CONVENCOES_CONTAGEM.md` **não existe**. Um auditor que conte todas as tabelas encontra 21.927; o número canônico das append-only é 21.923 (diferença: `schema_meta` 2 + `sqlite_sequence` 2). Agravante (M6/D8): o checkpoint é delta — o `67a164b8` cobre 10 tabelas, não 15; "15 tabelas" só vale cumulativamente (`cefd9c7b` tem 1 entrada). |
| M-02 | `core/memory.py:697-708` (`_try_exclusive_lock`): sem fcntl ou com `_lock_fd is None`, devolve `True` — a restauração prossegue sem guarda inter-processo. Nesta VM (Linux, fcntl presente) a guarda funciona. Não há evidência de escritor concorrente real. |
| M-03 | Triggers `BEFORE UPDATE/DELETE` existem nas 15 tabelas (30 triggers) e a única `UPDATE` do código é o `ON CONFLICT DO UPDATE` em `schema_meta` (fora do append-only, flag `read_only` — `memory.py:749`). Mas nada impede `DROP TRIGGER`, `DROP TABLE` ou `ALTER TABLE` por SQL, nem edição direta do arquivo — o controle real é a **detecção** pela cadeia de hashes, não a prevenção. `approvals` não tem coluna `phase_id` (11 colunas); a docstring em `memory.py:1137-1151` documenta que um `ALTER TABLE ADD COLUMN` quebraria a cadeia — por isso `action_id`/`phase_id` vão como marcadores em `evidence_refs_json`. |
| M-04 | `settings.py: WINDOW_START_HOUR=11, WINDOW_END_HOUR=17` ("Janela de operação usada no Analisador BTC v1"). Config de outro projeto dentro do config do ORION; `test_structure.py:37-38` fixa esses valores. |
| M-05 | Arquivo `=0.85` na raiz (30 bytes, criado 10/12/2026 20:30 UTC, conteúdo `=== win_rate search in DB ===`). A string não existe em nenhum arquivo do repo. Hipótese: outro agente em trabalho concorrente. Não removido — fora do escopo e sem autorização. |
| M-06 | `run_backtest(df, ..., fee_pct=0.0, slippage_bps=0.0)`, `evaluate_strategy`, `walk_forward`, `walk_forward_lab`: o padrão é custo zero. Todos os chamadores fora de testes passam `FEE=0,001/SLIP=5`; as 15 avaliações confirmam `fee_pct=0,001`. **Nenhum resultado publicado usou custo zero por engano.** Risco futuro. |
| M-07 | `strategies/trend_rsi_breakout.py:26`: `def generate_signals(df, donchian_period=DONCHIAN_PERIOD)`; o lab chama com o default 20 e `strategy_versions.parameters_json` registra 20 — mas nada impede um chamador de passar outro valor sem registro. Mesmo padrão, em menor grau, em `indicators/trend.py:macd(fast=12, slow=26, signal=9)` e `momentum.py:rsi(period=14)`. |
| M-08 | `backtest.py:_run`: BUY executado na última linha gera trade com `entry_idx == exit_idx` e retorno ≈ −taxas. Verificado no banco: 0 trades assim (779 trades). Comportamento defensável, mas contamina `n_trades`/`win_rate` no caso-limite. |
| M-09 | `strategy_versions`: `trend_rsi warm_up_lookback=21`, `macd=26`, `breakout=21`; o lab exige `min_warm_up=200` e usa 250. O campo não é usado pelo motor — sugere uma garantia que não existe. |
| M-10 | `learning/selector.py:208-215`: um único motivo "expectancia <= 0 ou limite inferior do bootstrap <= 0" cobre expectância ≤ 0, bootstrap ausente e IC ≤ 0. O seletor falha fechado corretamente (defeito só de diagnóstico). **Divergência de gravidade:** S6 classifica M11 como importante; S5 mantém menor, conforme decisão registrada na V2 (DV-16) — ver Apêndice A. Classificação consolidada: menor. |
| M-11 | 21.014 contextos: 10.682 consolidação, 10.332 tendência, **0 indefinido**. Como o warm-up é 250, o ADX(14) está sempre definido após o warm-up; o regime `indefinido` só existe em testes. Observação, não defeito. |
| M-12 | `risk/limits.py` declara os padrões como "iniciais conservadores, não regras universais" (1% por trade, 2% perda diária, SL 2%, TP 4%, drawdown 10%, exposição 100%). Nenhum foi aprovado pelo Atlas nem derivado de nenhuma análise; a demo os apresenta como "Limites usados (padrão)". |
| M-13 | Zip `pacote-fase3-luffy.zip`: `manifest.json` == `docs/memory_checkpoints.json` (10.918 b, `cmp` idêntico); `grep -c publication_commit` = 0 nos dois. |
| M-14 | `core/memory.py:752-763`; docstring admite: "Não há registro automático desta ação dentro do banco". |
| M-15 | `data/brapi.py:50-53` (`params["token"] = token`). |
| M-16 | `core/contracts.py:173-186`: ramos p/ `Mapping`, `list`, `tuple`, dataclass — nenhum p/ `set`. |
| M-17 | `core/contracts.py:23` importa `field`; grep `field(` no arquivo = 0 ocorrências. Demais casos herdados da Etapa 1 (pyflakes indisponível neste ambiente). |
| M-18 | `core/memory.py:610` (`Path.home() / ".orion-anchors"`); `scripts/collect_history_4y.py:39`. |
| M-19 | `.gitignore` atual: só `.venv/`, `.env`, `__pycache__/`, `*.py[cod]`, `storage/`, `*.csv`, `*.parquet`, `.vscode/`, `.DS_Store`. Nenhuma das três coberturas. |
| M-20 | grep `FrozenDict`: engine.py 0; lab.py 2; selector.py 3. |
| M-21 | `scripts/primeira_carga_fase3.py:60` (`REAL_DB = REPO / "storage" / "memory" / "orion_memory.sqlite"`) e `:213` (`Memory(db_path…)`) — escreve no banco real; `scripts/seed_library.py`, `scripts/risk_demo.py` presentes. |
| M-22 | `tests/test_core_backup_concurrent.py:68,77,112,118` (0,001–0,1 s); `tests/test_core_restore_concurrent.py:57,145,168` (0,05–0,3 s). |
| M-23 | `strategies/r1.py:84-86`: docstring "Valor-p do R1: (1 + simulações >= observado) / (1 + total)" — sem a palavra "unilateral". Cauda superior unilateral em si verificada e correta. |
| M-24 | Na reprodução N1: 1ª chamada `rows_checked=21923`; 2ª chamada (após 1 append) `rows_checked=21924` — cada verificação persiste um `IntegrityReport` (append-only, por desenho). Em cópia `/tmp` é inofensivo; no banco real, verificar **não** é operação só-leitura. |
| M-25 | `/tmp/audit_consolidacao/repro_r1_timing.py` (retornos/durações reais do banco mode=ro, closes sintéticos, 17.544 linhas): N=1.000 → 0,88 s (alegado 0,94 s); N=10.000 → 10,07 s (alegado 9,24 s); N=100.000 → **156,80 s** (alegado 92,2 s), +70%. Total da rodada estimado **~290 s, não 220 s**. Causa provável: throttling da VM compartilhada (1,5 CPU) e/ou closes sintéticos — não investigado além disso. **Não muda a recomendação** (N=100.000 continua custando minutos, não horas), mas o número 220 s/rodada não deve ser citado como medido. |
| M-26 | `strategies/metrics.py`: `win_rate_ci` (Wilson) existe; seletor/motor não o leem; só impresso como IC corrigido em `reevaluate_lab.py:310`. |
| M-27 | `metrics.py:calmar_ratio` docstring: numerador pós-liquidação, denominador drawdown MTM; efeito medido ~0,15% no cenário EXP-0. Conhecido, documentado no código. |

---

# Entrega 3 — Gravidade de cada problema

## 3.1 Contagem consolidada

| Gravidade | Total | Conhecidos | Novos | Novos como % |
|---|---|---|---|---|
| Bloqueador | **12** | 11 | 1 | 8% |
| Importante | **73** | 49 | 24 | 33% |
| Menor | **27** | 16 | 11 | 41% |
| **Total** | **112** | **76** | **36** | **32%** |

**Leitura.** Dos 112 problemas consolidados, 76 (68%) já eram conhecidos — e
**nenhum dos 63 problemas da Etapa 1 foi corrigido**: 62 confirmados sem ressalva,
1 com divergência de medição (DEP). Os 36 novos (32%) concentram-se nos importantes
(24): a maior parte é achado de código/dados que a Etapa 1 não cobriu (docstrings
falsas, `periods_per_year_for`, relatório legado com `warm_up=0`, evolução que
nunca rodou, drawdown neutralizado na demo, segundo toque no holdout via
`verify_warmup`, cobertura do bootstrap nunca demonstrada). Só 1 bloqueador novo
(B-10, restore) — os bloqueadores continuam sendo os conhecidos B5, H1, E1, SEL-1,
A7-1, FAM-1, SEL-2, G-LUFFY, F4-BASE e N1.

**Critério de gravidade aplicado.** Bloqueador: impede afirmar vantagem, executar a
próxima fase ou confiar no registro/na governança. Importante: muda vereditos,
regras ou a confiança nos números. Menor: documentação, higiene, sem impacto em
veredito. Quando dois rascunhos divergiram na gravidade do mesmo problema, a
classificação consolidada está na tabela e a divergência no Apêndice A (casos:
B-12, I-03, I-24, I-34, M-10).

## 3.2 Os 63 problemas da Etapa 1 — status final

**62 confirmados; 1 com divergência de medição (DEP/NOVO-3); 0 corrigidos;
0 agravados por mudança de código.** Bloqueadores 11/11 confirmados; importantes
31/31 confirmados; menores 21/21 confirmados. (Detalhe item a item na Seção 6.)

## 3.3 Os 20 upgrades U01–U20 — status final

**Nenhum dos 20 foi implementado; nenhum foi implementado silenciosamente; nenhum
se tornou desnecessário.** Todos continuam dependendo das correções (sobretudo B5)
e/ou de decisões humanas pendentes. (Detalhe na Seção 6.)

---

# Entrega 4 — Causas identificadas

As causas não são 112 acidentes independentes. Elas se agrupam em poucas raízes,
e é por isso que os mesmos defeitos reaparecem em módulos diferentes.

## 4.1 Causas-raiz (as que explicam vários problemas)

1. **Decisão por estimativa pontual, sem incerteza (B-01, I-01, I-02, I-34, I-40).**
   `_verdict` foi escrito sobre a premissa errada (PF/expectância pontual = evidência).
   O bootstrap existe no código mas não alimenta o veredicto; o R1 é citado mas não
   calculado no motor/evolução; o seletor herda IC/R1/WF globais para células de regime.
   É a causa do B5 e do cherry-picking estrutural (S4 §2): 14 aprendizados exibem o
   ponto estimado e omitem a incerteza.
2. **Governança como convenção, não como imposição técnica (B-02, I-25, B-12, I-71, I-39).**
   O holdout é protegido por um ato (`open_holdout`) que nenhum caminho de leitura
   atravessa; a gravação não checa aprovação; `learnings` não tem mecanismo de
   correção; o veto a reprovada é por convenção (`None` aprova). A proteção é social,
   não técnica — e o segundo toque no holdout (I-71) aconteceu exatamente por isso:
   um script chamou `verify_warmup` sobre a série completa antes do corte.
3. **Identidade subespecificada (B-03, I-21, I-72, B-06).** O descritor de experimento
   não inclui os parâmetros que definem o método; o manifesto de dados não é persistido;
   `family_m` é campo solto por chamada, sem livro-razão. Sem identidade, não há
   unicidade, reprodutibilidade executável nem contagem de família confiável.
4. **Critérios desenhados sobre o comprimento da série, não sobre estatística (B-04, B-05, I-44, I-58).**
   O "6" do walk-forward é o número de janelas que cabem em BTC 1h; o piso do R1 com
   N=1.000 torna o marco A7 insatisfazível; o piso de amostra (5) não tem fundamento
   derivado; `n_months` conta rótulos. Os números dos critérios vieram do que cabia
   nos dados, não do que a estatística exige.
5. **Código cresceu por scripts, não por módulos (I-06, I-10, I-46, I-63, I-64, I-19).**
   Lógica duplicada em scripts (`_simulated_trade_return`, `verdict`, `_fmt`), correção
   de múltiplas tentativas só nos scripts (não no núcleo), testes que não veem os
   defeitos (Q2 invisível por construção; `== 6` indistinguível de `>= 6`), testes de
   regressão exigidos pelo plano nunca criados. O núcleo e os scripts divergiram
   silenciosamente.
6. **Documentação escrita antes do código, nunca re-sincronizada (I-04, I-12, I-13–I-18, I-68).**
   Docstrings de pacote descrevem uma arquitetura que não existe; README com 25/53/68
   testes contra 580 reais; RELATORIO_FASE3 omite o B5; RESPOSTA com seção cortada,
   contagens contraditórias e citações de seção erradas; documentos de auditoria e
   propostas fora do versionamento. A documentação não é fonte confiável sobre o sistema.
7. **Operação contínua nunca aconteceu (I-33, I-36, I-37, I-26, I-38).** O ciclo
   (`run_cycle`) nunca rodou sobre dados reais; a evolução nunca executou; o monitor
   nunca teve 2 snapshots por combinação; nunca houve backup/restore real; nenhuma
   hipótese transitou de estado. Metade do sistema é código testado, nunca exercitado —
   e os defeitos latentes (I-34, I-35, I-39) só apareceriam na primeira operação real.

## 4.2 Causas por problema (resumo)

| Problema | Causa imediata |
|---|---|
| B-01 (B5) | `_verdict` não recebe bootstrap/R1; `_global_confidence` mascara `None` como 0 |
| B-02 (H1) | Leitura do holdout por caminho de arquivo, fora da governança |
| B-03 (E1) | Descritor com 8 chaves; parâmetros metodológicos fora do hash |
| B-04 (SEL-1) | `== 6` calibrado no comprimento de BTC 1h |
| B-05 (A7-1) | N=1.000 com correção ×2m; piso 1/1001 |
| B-06 (FAM-1) | Sem livro-razão; correção só no seletor, não nos scripts/núcleo |
| B-07 (SEL-2) | `check_criteria_forward` nunca implementado |
| B-08 (G-LUFFY) | Saída do auditor sem atualização dos documentos que o citam |
| B-09 (F4-BASE) | Fase 4 planejada, nunca iniciada; objetivo mudou para binárias |
| B-10 (P-02) | Ordem dos passos do restore: copiar antes de verificar |
| B-11 (N1) | `_normalize`/`canonical_json` divergem em `-0.0` vs `0.0` |
| B-12 (SEC5-01) | `learnings` fora de `_CORRECTION_TABLES`; sem `correct_learning` |
| I-27 (warm_up=0) | Script legado sem `warm_up`; default 0 no motor |
| I-28/I-29 | Concentração em 3 trades / 1 janela; diagnóstico com leitura errada do mecanismo |
| I-71 (S4-12) | `verify_warmup` chamado sobre a série completa antes do corte |
| I-35 (drawdown) | `reset_day(capital=…)` re-baseia o pico a cada dia |
| I-20/I-32 | Volume zero não contabilizado; SMA inclui barras zero |
| I-23/I-09 | Integridade verificada na escrita, nunca na leitura; risco por decisão, não por desenho |

---

# Entrega 5 — Riscos técnicos e estatísticos

## 5.1 Risco estatístico — o que pode ser afirmado, e o que não pode

**O ORION hoje NÃO consegue identificar vantagem estatística (S4).** A cadeia
detectora está quebrada em três elos independentes, qualquer um dos quais bastaria
para invalidar um veredito de vantagem: (1) o teste de significância não pode passar
(B-05: potência 0 com N=1.000, m=15); (2) o motor que transforma números em
afirmações ignora a incerteza (B-01: 14 falsos positivos documentados); (3) não
existe validação fora da amostra (B-09: nenhum forward, nenhum paper trade, nenhum
holdout aberto para um candidato).

**O que o ORION consegue hoje, com rigor: rejeitar — e ficar de fora.** O seletor
reprova todas as 15 combinações, e essa reprovação é correta dada a evidência:
nenhum IC positivo, nenhum R1 significativo, 9/15 avaliações sem IC (60%). A decisão
"ficar de fora" é a única decisão que os dados sustentam.

**Riscos estatísticos específicos:**

- **Falso positivo estrutural (B-01):** 14 aprendizados afirmam vantagem sem IC/R1.
  Qualquer decisão tomada a partir de `learnings` hoje herda afirmações falsas.
- **Família subcontada (B-06, I-73):** m=15 é o piso otimista; a família efetiva é
  > 15 por olhares exploratórios não contabilizados. Mesmo um R1 futuro que passe
  com m=15 deve ser lido como mínimo, não exato.
- **Nulo errado (I-42):** o binomial com p0=0,5 erra de −0,13 a +0,15 na taxa de
  acerto aleatória — anticonservador num caso, conservador noutro. Não deve ser usado
  nem como "métrica complementar" sem o rótulo do nulo errado.
- **IC sem cobertura demonstrada (I-69, I-02, I-58):** o bootstrap mensal nunca teve
  cobertura validada por simulação controlada; meses esparsos passam no portão A2 e
  o IC pode colapsar no valor observado ([0,01; 0,01] no caso reproduzido). Usar o IC
  como critério (A3) antes dessa validação é afirmar sobre um instrumento não calibrado.
- **Amostra sem poder (I-44, B-04):** 12/15 avaliações com < 30 trades; nenhuma célula
  1d pode passar no WF; o piso 5 é convenção, não resultado. Classes "negativa" vs
  "sem poder" não têm fronteira definida sem A4 (I-66).
- **Concentração (I-28, §1.1):** o único "INVESTIGAR" depende de 3 trades e 1 janela
  (PF 134,50). É um evento de cauda, não um padrão repetível demonstrado.
- **Custos invertem sinal (I-45):** o edge bruto do MACD BTC 1h (+0,16%/trade, 2y) é
  menor que o custo de ida-e-volta (~0,30%). Sem sensibilidade a custos, qualquer
  "vantagem" bruta é suspeita.
- **Regime sem incerteza (I-40):** nenhuma célula tem IC próprio; o desenvolvimento é
  dominado por tendência de alta em BTC — sem IC por célula e sem janela de baixa,
  não dá para separar "edge" de "beta do regime".
- **Veredito de fronteira é moeda (B-05):** mesmo com N=100.000, P(passar | exatamente
  no limiar) ≈ 0,45. É preciso documentar k e banda de fragilidade no A7.
- **Overfitting e viés de seleção (S4 §2):** cherry-picking estrutural no motor (B5);
  a V2 foi criada após ver a EXP-1 e testada no mesmo desenvolvimento com m=1 —
  seleção post-hoc com correção leniente (veredito já é DESCARTADA; a recorrigição
  não o muda).

## 5.2 Risco técnico — o que pode quebrar, vazar ou se perder

- **Holdout exposto por desenho (B-02, I-71):** a proteção é procedimental, não
  técnica; qualquer script novo lê o holdout sem consumir aprovação; já houve um
  segundo toque (I-71, decorativo, mas real). Cada toque adicional degrada o valor
  da única validação futura (R2). O holdout ainda serve para **uma** validação única
  de **um** candidato pré-declarado — nunca para varredura ou re-teste.
- **Restore destrutivo (B-10):** o primeiro restore real pode deixar uma cópia
  adulterada ou corrompida no lugar do banco vivo, sem rollback automático.
- **Trava da memória por `-0.0` (B-11):** um único append com `-0.0` numa coluna REAL
  trava a memória em somente-leitura. Latente, mas o gatilho é rotina (floats negativos
  próximos de zero).
- **Sem backup (I-26):** o banco existe numa única cópia. Perda da VM = perda do
  registro de 21.923 linhas, 4 checkpoints e todo o histórico de avaliações.
- **Dados sem verificação na leitura (I-23, I-20, I-31):** edição silenciosa de CSV,
  volume zero e gaps não são detectados na carga nem no backtest. Os 21.014 contextos
  derivam de CSVs cuja integridade nunca é conferida na leitura.
- **Documentos fora do versionamento (I-18):** a revisão integrada e as propostas
  V2/V2.1/V2.2 existem só no working tree. Um `git clean` apaga o trabalho.
- **Identidade que não ancora (B-03, I-72):** reexecução no HEAD atual gera novas
  identidades; sem lockfile, o ambiente não é reproduzível por construção.
- **Primeira operação real vai expor defeitos latentes (I-33–I-39, I-35):** evolução
  que propõe a partir de "sem evidência", drawdown neutralizado na demo, veto que
  deixa `None` aprovar, monitor sem 2 snapshots — todos só aparecem quando o ciclo
  rodar de verdade.
- **Dependências sem teto (I-47):** `pandas>=2.0`, `numpy>=1.26` sem lock. Uma
  instalação nova não garante o ambiente registrado (pandas 3.1.2).

## 5.3 Risco de interpretação — o que pode ser lido errado

- Dois relatórios publicados discordam sobre as mesmas estratégias (I-27: MACD −12,7%
  vs +48,3%). Qualquer conclusão extraída do relatório legado precisa ser revalidada
  contra o lab.
- RELATORIO_FASE3 omite o B5 (I-13): um leitor do relatório oficial da Fase 3 não
  fica sabendo do maior defeito do sistema.
- "MACD venceu por perder menos" é falso por trade (I-29): induz a investigar um
  mecanismo ("filtro de perdas") que não existe.
- `verify_integrity` dando `ok` com 27 mismatches (I-24): um auditor que leia só o
  veredito não percebe que a comparação de checkpoints não aconteceu.
- O experimento de 90% não existe nos registros (§1.4): qualquer afirmação de 90% de
  acerto sobre o ORION não tem fonte neste repositório.

---

# Entrega 6 — Problemas anteriormente desconhecidos

**36 problemas novos** (1 bloqueador, 24 importantes, 11 menores). Lista completa
com a evidência resumida — o detalhamento está na §2.2/§2.3/§2.4.

| ID | Título | Gravidade |
|---|---|---|
| B-10 | Restore verifica o backup DEPOIS de copiá-lo sobre o banco vivo | Bloqueador |
| I-04 | Docstrings de pacote falsas/desatualizadas | Importante |
| I-05 | `periods_per_year_for` com universo hardcoded; rejeita extensões | Importante |
| I-08 | `dashboard/` continua sem painel visual | Importante |
| I-11 | `reports/` usado por um único chamador e sem teste próprio | Importante |
| I-12 | README desatualizado em números, estrutura e objetivo | Importante |
| I-18 | Documentos de auditoria e propostas não estão versionados | Importante |
| I-23 | Manifestos de histórico sem hash; carga não verifica o CSV | Importante |
| I-27 | Relatório legado de 2 anos com `warm_up=0`; MACD muda de sinal | Importante |
| I-28 | WF do MACD depende de uma única janela (PF 134,50) | Importante |
| I-29 | "MACD venceu por perder menos" é falso por trade | Importante |
| I-31 | Backtest não verifica gaps/continuidade | Importante |
| I-32 | `volume_ratio` distorcido pelos volumes zero (via SMA20) | Importante |
| I-33 | A evolução (Nível 2) nunca executou no banco real | Importante |
| I-35 | Limite de drawdown neutralizado na demo (DD 58,43% com limite de 10%) | Importante |
| I-36 | Hipóteses motoras paradas em `proposta`; critérios inexequíveis | Importante |
| I-37 | Monitor nunca detectou degradação em dados reais | Importante |
| I-38 | Não há adaptação a regime: só registra, não adapta | Importante |
| I-39 | Veto por convenção; estado desconhecido (`None`) passa como aprovado | Importante |
| I-69 | Cobertura do bootstrap mensal nunca demonstrada | Importante |
| I-70 | Warm-up: comprovado onde há histórico; inexequível nas séries curtas; não é portão | Importante |
| I-71 | Vazamento na fronteira do holdout via `verify_warmup` (segundo toque) | Importante |
| I-72 | Reprodutibilidade: sem lockfile; HEAD ≠ commit registrado | Importante |
| I-73 | Família efetiva maior que m=15 (hipótese) | Importante |
| M-03 | Append-only vale contra SQL via triggers, não contra acesso ao arquivo | Menor |
| M-04 | Janela 11h–17h do Analisador BTC v1 em `config/settings.py` | Menor |
| M-05 | Arquivo estranho `=0.85` na raiz do repo | Menor |
| M-06 | Defaults de custo zero no motor (armadilha futura) | Menor |
| M-07 | `donchian_period` da V2 mutável fora da biblioteca | Menor |
| M-08 | Trade de duração zero no caso-limite (0 ocorrências) | Menor |
| M-09 | `warm_up_lookback` decorativo (21/26 vs 250 real) | Menor |
| M-11 | Regime `indefinido` nunca ocorreu em dados reais | Menor |
| M-12 | Limites de risco arbitrários não validados | Menor |
| M-24 | `verify_integrity()` escreve no banco ao verificar | Menor |
| M-25 | Custo de N=100.000 medido 156,8 s vs 92,2 s alegados | Menor |

**Os novos que mais mudam o quadro:** I-71 (segundo toque no holdout — o holdout não
é mais pristine, e a afirmação de fechamento total está invalidada); I-27 (dois
relatórios publicados discordam e o MACD muda de sinal entre eles); I-28 (o único
"INVESTIGAR" repousa numa janela e em 3 trades); I-33/I-37 (o ciclo de aprendizado
nunca operou de verdade — metade do sistema é código testado, nunca exercitado);
I-69 (o IC, que é o critério que deveria substituir o B5, nunca teve cobertura
validada); B-10 (o primeiro restore real pode destruir o banco vivo).

**Novos com nuance favorável (facilitam correções):** I-60/NOVO-5 (`r1_n_sims` já é
persistido — o gate de atomicidade não precisa de nova coluna); S4-08 (a cobertura
do bootstrap não demonstrou falha catastrófica no DGP testado — o método parece
aproximadamente calibrado, o que falta é a validação do projeto, não uma condenação
do método).

---

# Entrega 7 — O que está funcionando corretamente

Verificado no código e nos números, não reutilizado sem checar. Esta é a base sobre
a qual qualquer correção se apoia — não mexer aqui (ver Entrega 8).

1. **Suíte de testes: 580/580 passando, 0 skips, 25,9 s.** Contagem por arquivo soma
   580 métodos — confere com o runner. Nenhum teste escreveu fora de `/tmp`.
2. **Hash chain e integridade: íntegros.** `verify_integrity(persist=False)` sobre
   cópia: verdict `ok`, 21.923 linhas, `chain_ok`, `checkpoint_ok`, 0 mismatches de
   hash. A implementação recalcula o `record_hash` de cada linha a partir do JSON
   canônico e confere `prev_hash` e consecutividade de `seq` — verificação real, não
   cosmética.
3. **Checkpoint `67a164b8` íntegro.** 10/10 entradas conferem com o banco; manifesto e
   espelho idênticos exceto `publication_commit`; os 4 commits de publicação existem
   no git (`7512d427`, `ef000561`, `5c87a97f`, `df1328c9`).
4. **Backtest causal, sem lookahead.** Sinal da linha `i-1` executa no close da linha
   `i`; warm-up nunca pontuado; liquidação final paga custos; buy-and-hold medido a
   partir do close do warm-up. Indicadores causais (EMA `ewm(adjust=False)`, RSI de
   Wilder, MACD com `shift(1)`, V2 com `high.shift(1).rolling(20).max()`).
5. **Walk-forward lab causal.** Indicadores recalculados por janela; treino só como
   aquecimento (`train=None`); nenhuma posição carregada entre janelas; sem
   reotimização por janela.
6. **Warm-up comprovado para BTC** (erro ≤ 2,2e-07 a 200 linhas, ≤ 1,5e-08 a 250,
   tol 1e-6) e **diagnóstico de regime executado** com veredito honesto ("inconclusivo").
7. **Laboratório: atomicidade e identidade.** `run_experiment` valida tudo antes de
   escrever, persiste avaliação + experimento + trades numa única transação com
   re-cheque de duplicata dentro dela, e recusa segmento `holdout`. A duplicata por
   identidade é real (uuid5/sha256 do descritor canônico) — o problema é só o conteúdo
   do descritor (B-03), não o mecanismo.
8. **Governança R2 testada.** `open_holdout` tem 13 testes dedicados incluindo consumo
   único, vínculo a candidato, recusa de aprovação genérica/rejeitada e corrida
   concorrente (exatamente uma thread vence). O mecanismo funciona — o problema é que
   nada o usa (B-02).
9. **Contratos congelados C1–C15 respeitados no código.** `EvaluationRecord` já carrega
   `r1_n_sims`, `r1_seed`, `family_m`, `bootstrap`, `periods_per_year`;
   `ExperimentRecord` carrega `family_m` — os dados para corrigir B-03 já existem, só
   não entram no descritor.
10. **Seletor correto e conservador.** 8 critérios conjuntivos, biblioteca com
    precedência sobre números (REPROVADA nunca aprova), correção Bonferroni `p×2m`,
    piso de 30 trades, drawdown < 30%, custos > 0 obrigatórios, falha fechada (R1 ou
    `family_m` ausente → reprova). Resultado 7/7 `ficar_de_fora` é a saída correta
    para os números existentes. Reprodução independente sobre a cópia do banco devolve
    7/7 `ficar_de_fora`. O veto a `REPROVADA` funciona.
11. **Motor (mecânica de agregação).** `learn()` agrega corretamente por regime, deduz
    por título+statement, cita evidências que resolvem (0 órfãos), usa as métricas da
    avaliação para o global (PF em moeda) e nunca atribui confiança `alta` sem
    validação + IC positivo (0 `alta` no banco — correto).
12. **Qualidade de dados.** `data/history.validate/clean_history` descarta candle
    incompleto, duplicados, NaN, OHLC inconsistente e volume negativo, e reporta gaps
    sem preencher — nunca inventa dado. `indicators/validation.py` rejeita séries
    curtas/misturadas e sinaliza volume zero.
13. **R1 com encaixe garantido.** `generate_random_entries` usa composição aleatória
    uniforme dos intervalos livres — sempre encontra encaixe quando existe. R1 N=1.000
    reproduzido exatamente 15/15 (diferença 0,0). A matemática do R1 e do bootstrap
    está certa; o problema é o N (B-05) e a ausência de validação de cobertura (I-69).
14. **Custos aplicados corretamente onde importa.** Fórmula simétrica em `backtest.py:_run`,
    replicada identicamente no R1. Taxas totais conferem: TrendRSI BTC 1h R$ 5.585,43
    (379 trades), MACD R$ 1.961,16 (72). O TrendRSI seria lucrativo no bruto (+44,57%)
    e perde no líquido (−53,64%) — o custo é o divisor, e o motor o captura.
15. **Números de EXP-1/EXP-2 reproduzem exatamente.** `n_trades`, `total_return`, PF,
    R1 p e bootstrap CI das 3 avaliações principais conferem contra os relatórios JSON
    e contra recálculo a partir dos trades.
16. **Pré-registro funciona quando usado (EXP-2).** Hipótese documentada antes do teste,
    falsificadores explícitos, módulo separado sem tocar v1, família `m=1` declarada,
    execução conforme o pré-registro e veredito de descarte aplicado.
17. **Volume zero nunca gera BUY.** `vr = 0` quando volume é 0 → `vr >= 0,5` falso;
    NaN→WAIT. (Ressalva: I-32, distorção via SMA.)
18. **Long-only sem alavancagem, sem short, com liquidação final custeada.** Uma
    posição por vez; BUY repetido ignorado; SELL sem posição ignorado; liquidação final
    paga custos e aparece separada.
19. **Memória append-only e integridade.** Triggers anti-UPDATE/DELETE, cadeia de
    hashes verificada, checkpoints consistentes entre manifesto e espelho. Nenhuma
    escrita automática indevida. `backup()` (código) correto: API online, verificação
    antes de declarar bom, descarte automático de cópia inválida, sidecar com
    checkpoint. Restore preserva o suspeito (renomeia, nunca apaga) e recusa restore
    com escritor concorrente **antes** de tocar em arquivo.
20. **Governança (freios).** Escopos não-transitivos, `guard_ativacao_risco` e
    `guard_abertura_holdout` implementados; nenhuma ativação de risco nem abertura de
    holdout ocorreu (0 consumos). Nenhuma escrita automática de parâmetros, ativação
    de estratégia ou alteração silenciosa de critérios existe no código.
21. **Contextualizador.** `ctx-v1` é determinístico e puro (só ADX(14) classifica);
    deduplicação por `(symbol, timeframe, as_of)`; 21.014 contextos sem duplicatas.
22. **Relatório de ciclo com anti-sobrescrita.** `reports/cycle.py:_versioned` nunca
    sobrescreve um relatório existente.
23. **Sem caminho para execução real.** Nenhum import de corretora, ordem ou dinheiro
    em nenhum módulo; `risk/` inativo por decisão; seletor recomenda "ficar de fora".
24. **Dados 2y íntegros e bem documentados.** Contagens conferem, sem duplicatas/OHLC
    inválido/NaN/volume negativo; origem, horário e base de proventos registrados nos
    manifestos; gaps de B3/FIIs documentados.
25. **Janela de desenvolvimento respeitada nos registros.** Nenhum trade ou contexto
    usa dados após 2025-12-06T19:00Z.
26. **Normalização defensiva existe e funciona em parte.** NaN rejeitado no append,
    `np.datetime64` com conversão explícita, `bool`→`int`, datetimes→ISO UTC com `Z`.
    As lacunas são `-0.0` e `timedelta64` (B-11, I-02/P-04).

---

# Entrega 8 — O que precisa ser reconstruído

## 8.1 Reconstruir (a peça atual não serve ao propósito; corrigir por dentro não basta)

| Item | Problemas | Por quê reconstruir |
|---|---|---|
| **Proteção do holdout** | B-02, I-71 | O gate existe só na governança; a leitura passa por outro caminho. Não basta documentar "não chamar": é preciso um ponto único de leitura (ex.: `load_history` recusar `period="4y"` fora de uma sessão `open_holdout`, ou o diretório deixar de ser legível por caminho direto). Enquanto a leitura for um parâmetro público, a garantia é social, não técnica. Inclui decidir o destino dos testes de regressão e incluir o script do freeze no inventário H1. E registrar o segundo toque (I-71) como fato. |
| **Motor de aprendizado — veredicto e confiança** | B-01, B-12, I-01, I-02 | `_verdict` e `_global_confidence` foram escritos sobre a premissa errada. A correção exige novo vocabulário fechado, `bootstrap_eval_detailed` com status/motivo, as 14 erratas append-only e o mecanismo de correção para `learnings` — é reescrita do núcleo decisório do motor, não ajuste de parâmetro. |
| **Identidade de experimento** | B-03, I-21, I-72, B-06 | O descritor subespecifica a metodologia; incluir os parâmetros no hash muda a identidade de experimentos futuros (e exige decidir o que fazer com os 15 já registrados). É mudança de esquema de identidade, não correção de bug local. A identidade precisa versionar o método (N, m, WF, seeds, custos, commit, manifesto com hash) e a migração precisa preservar as 15 identidades históricas como fato. |
| **Critério do seletor para 1d / walk-forward** | B-04, I-52–I-54, I-57 | `MIN_WF_WINDOWS=6` com `==` é inalcançável para 1d e é artefato de comprimento de série. Ou o critério muda, ou os tamanhos de janela mudam, ou 1d sai do universo do seletor — qualquer caminho é decisão metodológica. Precisa ser substituído por regra proporcional congelada (opção B, com `ceil` e piso decididos explicitamente) **ou** pelo A8 de blocos trimestrais — com regressão sobre as avaliações históricas antes de congelar. |
| **Validação fora da amostra** | B-09, I-36, S4-14 | Não existe nada além de plano. Forward/paper precisa ser construído (FASE4 §4.4–§4.5) e o primeiro marco é 12 meses depois do início — não há atalho. Inclui o ciclo de vida da hipótese (transições `em_validacao`/`confirmada`/`refutada`) e o segmento `validacao` com dados. |
| **Bootstrap por célula de regime (U04)** | I-40, I-69 | Células herdam o IC global; sem bootstrap próprio, nenhuma afirmação por regime é possível. Requer desenho (e decide se o bloco continua sendo o mês) + validação de cobertura por simulação controlada antes de usar o IC como critério. |
| **Contagem de família / livro-razão (U17)** | B-06, I-73 | Sem livro-razão, `family_m` é campo solto por chamada, sem congelamento por janela e sem teto de m. A família efetiva (> 15) nem é observável hoje. |
| **Dashboard** | I-08 | Não existe nada para corrigir: é construção do zero (e depende de decisão sobre Streamlit, hoje proibido por teste). |
| **Documentos cortados/perdidos** | I-16 | O conteúdo de RESPOSTA:1130 (`[truncated 6019 chars]`) não é recuperável do arquivo — precisa ser reescrito a partir das fontes (§4.8 da REVISAO cobre os pontos em aberto) ou declarado perdido formalmente. |
| **Relatório legado de 2 anos** | I-27 | Não corrigir por edição: marcar `reevaluation_2026-12-06.json` / `REAVALIACAO_ESTRATEGIAS.md` como **superseded pelo relatório do lab** e, se necessário, regenerar com `warm_up=250` como experimento novo pré-registrado. Dois relatórios conflitantes publicados são pior que um ausente. |
| **Base de evidências para qualquer "INVESTIGAR" do MACD** | I-28, I-29 | O MACD não precisa de ajuste de parâmetro — precisa de **evidência nova**: validação em segmento de validação (as 2 hipóteses motoras já existem, com critérios de ≥ 30 trades e IC inferior > 0), porque o resultado atual depende de 3 trades e 1 janela. Ajustar parâmetro sobre o desenvolvimento seria overfitting. |
| **Operação contínua de verdade** | I-33, I-37, I-38 | `run_cycle()` nunca rodou sobre dados reais. Reconstruir o ciclo como rotina operacional (com `evolution` e `write_monitoring_report` incluídos) ou declarar formalmente que a Fase 3 não inclui operação contínua — hoje o relatório da Fase 3 descreve um ciclo que só existe em testes. Inclui a segunda rodada (2º snapshot por combinação) para que `check_degradation` deixe de ser inalcançável. |
| **Adaptação a regime** | I-38, I-40 | Hoje é só registro. Se a ambição é adaptar, é preciso desenhar (e pré-registrar) o que muda por regime — parâmetros, limites de risco, ou ao menos o veto por regime no seletor — porque nenhum desses mecanismos existe. Alternativa honesta: declarar que a Fase 3 não adapta, só registra, e remover "adaptação" das promessas da arquitetura. |
| **Integração do risco** | I-09, I-35 | Decidir (Atlas) se `risk/` vira mecanismo do núcleo (escopo `ativacao_risco`) ou permanece demo. Se virar, o seletor/lab precisam consultá-lo **antes** da decisão (sizing/stop/drawdown como critério), não depois; os limites padrão precisam ser validados, não herdados da demo. Se não virar, a Etapa 5 deve ser declarada descartada/arquivada, não "implementada". |
| **Verificação periódica + âncora externa real** | I-22, I-24 | Cadeia só verificada sob demanda; âncora manual já ficou desatualizada. Carimbo OpenTimestamps real (nunca gerado) + verificação periódica. |

## 8.2 Corrigir (a peça serve; o defeito é localizável)

| Item | Problemas | Correção |
|---|---|---|
| `-0.0` e `timedelta64` | B-11, P-04 | Normalizar `-0.0` → `0.0` em `_normalize`/`_canonical_value` (+ teste de regressão com append real); ramo `np.timedelta64` em `_canonical_value` (ou rejeição explícita). |
| Restore | B-10 | Verificar o backup **antes** de copiar (abrir a cópia em `mode=ro`, checar cadeia + sidecar + checkpoint no manifesto/espelho) e só então substituir o vivo; rollback automático para o `.suspect` em caso de falha pós-cópia. |
| `verify_integrity` | I-24, M-24 | Manifesto ausente/ilegível deve ser **erro**, não manifesto vazio; veredito `ok` não pode coexistir com mismatches sem um campo explícito de "atenção". Documentar que verificar persiste um `IntegrityReport`. |
| PF divergente / `inf` | I-01 | Unificar a definição canônica de PF (decidir `None` vs `inf` sem perdas) nos 3 lugares + endurecer o critério 2 para `inf`; unificar PF de regime (PnL em moeda); PF `None` só conta como positivo com amostra e IC. |
| Bootstrap sem motivo / snapshot sem bootstrap | I-02 | `bootstrap_eval_detailed` com `BootstrapOutcome` (status + motivo + n_months); monitor lê `evaluations` direto (saída recomendada em I14, sem mudar contrato congelado). |
| Monitor `max_drawdown=0.0` | I-03 | `None` no ramo sem avaliação. |
| Docstrings falsas | I-04 | Reescrever `learning/__init__.py` e `core/__init__.py` para a arquitetura real. |
| `periods_per_year_for` | I-05 | Tabela extensível (ou derivada do timeframe) em vez de `if` hardcoded; pré-requisito de qualquer timeframe novo. |
| Duplicações | I-06 | Extrair `_simulated_trade_return` / `verdict` / `_fmt` / `_now()` para módulo compartilhado; marcar `walk_forward`/`evaluate_strategy` como legados ou remover quando os scripts migrarem. |
| Stooq morto | I-07 | Remover `data/stooq.py` + teste, ou documentar por que fica. |
| `r1_eval` sem `try` | I-10 | Capturar `ValueError` de `generate_random_entries` no lab e registrar `r1_pvalue=None` com motivo, em vez de abortar o experimento. |
| README | I-12 | Atualizar contagens (580), estrutura real e objetivo atual; alinhar ordem de fontes com `history.py`. |
| Docs da Etapa 3 | I-13–I-17, I-68 | Citar B5 no RELATORIO_FASE3; corrigir WF ETH 1d MACD para 1/3; trocar §3.1→§3.3 nas 8 citações B5/B5b; corrigir a distribuição (remover um "2", soma 779); resolver 11 vs 17 (17); corrigir cabeçalho do RELATORIO_FASE3 e `RESUMO_TECNICO.md:769`. |
| Testes de regressão ausentes | I-19, I-48, I-62, I-64 | Criar `test_b5_regressao.py` (9 testes) e `test_learning_family.py` (3 testes) conforme o plano; teste com `wf_windows` em {7, 14}; teste 1d com override 250/125; mais testes para `simulation.py`. |
| Ordem de fontes B3 | I-67 | Decidir uma ordem canônica (collector × history) e alinhar os dois caminhos + documentar o tratamento de proventos resultante por ativo. |
| Docs não versionados | I-18 | Commitar REVISAO_INTEGRADA e propostas V2.x (decisão do Kauã — fora do escopo diagnóstico). |
| Volume zero | I-20, I-32 | `clean_history`/`validate_history`: contar e registrar `volume_zero` no manifesto; sinalizar (não só warning em `df.attrs`); excluir barras de volume zero da `volume_sma20` (ou usar a flag no gate). |
| Manifestos sem hash | I-23 | Gravar `sha256` do CSV em `save_history` e conferi-lo na carga; conferir `rows` do manifesto vs linhas lidas. |
| Governança de gravação | I-25 | Governança de gravação no `_append` (ou camada acima): experimento/avaliação sem aprovação não deveria ser persistível. |
| Backup real | I-26 | Executar o primeiro backup real verificado e registrar o procedimento. |
| Âncora | I-22 | Re-atestar: atualizar `docs/PROVA_ANCORA_EXTERNA.md` com o 4º checkpoint e os hashes atuais; gerar carimbo OpenTimestamps (`.ots`). |
| Convenção de contagem | M-01 | Criar `docs/CONVENCOES_CONTAGEM.md` (21.927 total vs 21.923 append-only; checkpoint delta). |
| Gaps | I-31 | Checagem de continuidade temporal (intervalo esperado por timeframe) em `backtest._validate` e `validation.validate`; erro explícito em gap acima de tolerância. |
| Custos | I-45, I-66, I-55 | Implementar sensibilidade a custos (A6/COST-1/U03); congelar custos B3 (decisão 9); confirmar A4 (0,2%/trade) antes do congelamento. |
| R1 bruto / binomial ×m | B-06 | Corrigir `run_exp2.py:206-209` e `reevaluate_lab.py:230,310` para o fator único 2m; Holm sobre 2m. |
| N do R1 | B-05 | Decidir N (recomendação: 100.000; Atlas propôs 10.000) e congelar **antes** de qualquer experimento novo, com regra de seed e documentação da limitação (k explícito, banda de fragilidade). |
| Alfa 0,01/0,04 | B-05 | Confirmar ou alterar antes do congelamento; implementar `check_criteria_forward` (SEL-2). |
| SAMP-1 piso 5 | I-44 | Decidir explicitamente como convenção (não como resultado), com a análise de sensibilidade registrada. |
| `verify_warmup` no holdout | I-71 | Chamar só sobre o desenvolvimento truncado; registrar o toque ocorrido como segundo toque no holdout. |
| Cobertura do bootstrap | I-69 | Validar por simulação controlada antes de usar o IC como critério; corrigir A2 para dois portões (12 meses distintos **e** cobertura mínima). |
| Reprodutibilidade | I-72, I-47 | Lockfile de dependências; persistir o manifesto (fonte, hash, cobertura) na avaliação. |
| Evolução | I-34 | `evolution.propose_from_learnings` deve filtrar pelo **veredicto** (só "com evidência de vantagem"), não só pela confiança — ou declarar explicitamente que propõe investigações de padrões negativos. |
| Seletor default-deny | I-39 | `check_criteria`: estado desconhecido/`None` (e qualquer estado fora do conjunto esperado) deve ser `sem_evidencia`, não aprovado. |
| Motivo do critério 1 | M-10 | Motivos distintos para expectância ≤ 0, bootstrap ausente e IC ≤ 0. |
| Drawdown da demo | I-35 | Decidir a semântica de `reset_day(capital=…)`: ou o re-base do pico exige aprovação explícita registrada, ou o limite de drawdown passa a ser medido contra o pico histórico. Reexecutar a demo após a decisão e republicar os números. |
| Diagnóstico MACD | I-29 | Corrigir a formulação ("operar menos e ganhar maior", não "perder menos") nos docs. |
| Custos zero default | M-06 | Tornar custos obrigatórios (sem default zero) nas funções do motor, ou fixar o default no padrão do lab (0,001/5). |
| Menores restantes | M-02–M-05, M-07–M-09, M-11–M-23, M-26, M-27 | Conforme §2.4 — correções locais, sem redesenho. |

## 8.3 Não mexer (está certo; qualquer "correção" aqui seria dano)

- Hash chain, checkpoint, backup/restore (código do backup), manifesto/espelho, append-only e imutabilidade histórica (nunca reescrever resultado; correção gera novo registro).
- Backtest causal, warm-up mínimo de 200 no modo lab, walk-forward lab por janela.
- Governança R2 como mecanismo (o que falta é usá-la, não mudá-la).
- Separação `storage/history/` (2y) vs `storage/history_4y/` (holdout) como diretórios.
- O seletor e o seu default ficar de fora; o laboratório (pré-registro, atomicidade, identidade determinística); os freios de governança; o contextualizador `ctx-v1`.
- O banco em si — nenhuma linha precisa ser reescrita, descartada ou "corrigida". As 21.923 linhas, os 4 checkpoints e o manifesto/espelho são confiáveis como estão.
- Os dados 2y não precisam ser recoletados — o defeito é a ausência de hash na carga (I-23) e de registro de volume zero (I-20), não os dados.
- Os 14 aprendizados B5 e as avaliações existentes não são invalidados como registros de integridade — são problema de critério estatístico, não de integridade de registro.

---

# Entrega 9 — Plano de correção priorizado

Ordem: bloquear o dano primeiro, depois corrigir o que impede a próxima fase,
depois o restante. Nenhum item desta lista autoriza execução por si só — cada fase
exige a autorização prevista no plano (em especial: a Fase 4 §4.1.3 / B0 continua
NÃO AUTORIZADA; o plano da Fase 4 spot está em suspenso sob o novo objetivo de
opções binárias). O plano da Etapa 3 (fases A–F, P-01–P-52) continua pendente como
um todo — ver Seção 6.

## Fase 0 — Contenção imediata (antes de qualquer experimento novo)

| # | Ação | Problemas | Pré-requisito |
|---|---|---|---|
| 0.1 | **Congelar novos experimentos** até B-03 (E1) e B-05 (N do R1) estarem decididos — qualquer experimento novo hoje nasce com identidade que não cobre o método | B-03, B-05 | Decisão do Kauã/Atlas |
| 0.2 | **Primeiro backup real verificado** do banco (fora da VM) + registrar o procedimento | I-26 | Nenhum (só executar) |
| 0.3 | **Marcar o relatório legado como superseded** (`reevaluation_2026-12-06.json`, `REAVALIACAO_ESTRATEGIAS.md`) | I-27 | Nenhum (documental) |
| 0.4 | **Registrar o segundo toque no holdout** (I-71) como fato no registro de governança; corrigir os dois scripts para chamar `verify_warmup` só sobre o desenvolvimento truncado | I-71, B-02 | Nenhum |
| 0.5 | **Versionar os documentos untracked** (REVISAO_INTEGRADA, propostas V2/V2.1/V2.2) | I-18 | Decisão do Kauã |

## Fase A — Correções que desbloqueiam a próxima fase (ordem do plano da Etapa 3: P-01–P-12 + autorização)

| # | Ação | Problemas |
|---|---|---|
| A.1 | Corrigir o descritor de identidade (incluir `r1_n_sims`, `family_m`, `wf_train_size`, `wf_test_size`, `bootstrap_n_resamples`, seeds, hash de dados no manifesto); decidir o tratamento de `git_commit` e das 15 identidades históricas | B-03 |
| A.2 | Congelar N do R1 (recomendação: 100.000; Atlas propôs 10.000) + alfa 0,01/0,04 + regra de seed + k explícito e banda de fragilidade | B-05 |
| A.3 | Corrigir `_verdict`/`_global_confidence` para exigir IC + R1; criar o mecanismo de correção para `learnings`; gravar as 14 erratas canônicas (sem reescrever originais) | B-01, B-12 |
| A.4 | Fechar o holdout no acesso aos dados (ponto único de leitura); decidir o destino dos testes de regressão; incluir o script do freeze no inventário H1 | B-02 |
| A.5 | Normalizar `-0.0` e `timedelta64`; teste de regressão com append real | B-11 |
| A.6 | Restore: verificar antes de copiar + rollback automático | B-10 |
| A.7 | Corrigir o critério WF (`== 6` → regra proporcional congelada ou A8) com regressão sobre as avaliações históricas | B-04 |
| A.8 | Unificar PF; `bootstrap_eval_detailed`; `verify_integrity` com manifesto ausente = erro | I-01, I-02, I-24 |
| A.9 | Criar os testes de regressão exigidos (B5/FAM-1/M13/BORDA, E14, E16) | I-19, I-62, I-64 |
| A.10 | Persistir `data_manifest` (ou hash) nas avaliações; hash de CSV na carga; registrar volume zero | I-21, I-23, I-20 |

## Fase B — Correções metodológicas e de registro

| # | Ação | Problemas |
|---|---|---|
| B.1 | Livro-razão da família (U17); fator único de correção 2m em seletor e scripts; Holm sobre 2m | B-06 |
| B.2 | Implementar `check_criteria_forward` (SEL-2) + A4 + A10 na tabela decisória + A6 (custos ×1,5) | B-07, I-66, I-65, I-45 |
| B.3 | Bootstrap por célula de regime (U04) + validação de cobertura por simulação controlada + A2 com dois portões | I-40, I-69, I-58 |
| B.4 | Decidir SAMP-1 (piso 5 como convenção, com sensibilidade) e SEL-1 opção B (`ceil` ratificado) | I-44, I-53 |
| B.5 | Governança de gravação; default-deny no seletor; motivos distintos no critério 1 | I-25, I-39, M-10 |
| B.6 | Re-atestar a âncora (4º checkpoint, hashes atuais, carimbo OpenTimestamps); criar `CONVENCOES_CONTAGEM.md` | I-22, M-01 |
| B.7 | Correções documentais da Etapa 3 (I-13–I-17, I-68, I-12, I-04) e alinhamento collector × history (I-67) | I-12–I-18, I-67, I-04 |
| B.8 | Gaps/continuidade no backtest; `volume_ratio` sem contaminação; custos zero sem default; `r1_eval` com `try` | I-31, I-32, M-06, I-10 |
| B.9 | Decidir o destino de `risk/` (integrar com `ativacao_risco` ou arquivar a Etapa 5); semântica de `reset_day` + republicar a demo | I-09, I-35 |
| B.10 | Operação contínua: `run_cycle()` sobre dados reais (com evolução e monitor), 2º snapshot por combinação | I-33, I-37, I-38 |

## Fase C — Validação e próximos passos

| # | Ação | Problemas |
|---|---|---|
| C.1 | Ciclo de vida da hipótese (transições + segmento `validacao`); as 2 hipóteses motoras só avançam após a correção do B5 | I-36 |
| C.2 | Construir forward/paper (FASE4 §4.4–§4.5); primeiro marco decisório aos 12 meses de coleta — sem atalho | B-09 |
| C.3 | Identificar o experimento de 90% (Atlas) — ativo, estratégia, timeframe, período, onde rodou — ou declará-lo inexistente nos registros | §1.4 |
| C.4 | Decidir as 52 pendências P-01–P-52 (ver Seção 6) e as 7 decisões contestadas do Atlas | Seção 6 |
| C.5 | Upgrades U01–U20, priorizados após B5 (ver Seção 6) | Seção 6 |

**O que NÃO entra neste plano:** nenhuma operação real; nenhuma corretora; nenhuma
ativação automática de estratégia; nenhuma alteração silenciosa de critérios; nenhuma
abertura de holdout fora de R2; nenhuma alegação de vantagem sem evidência. B0
continua NÃO AUTORIZADA.

---

# Entrega 10 — Critérios objetivos para aprovação da próxima fase

Nenhuma fase seguinte é aprovada enquanto **todos** os critérios abaixo não forem
satisfeitos e verificáveis por comando/consulta (não por afirmação em documento).
Os critérios do plano original (§3.3 item 2 para B5, §10.1/§10.2) continuam valendo
onde não conflitarem com esta lista — e onde conflitarem (ex.: o critério B5 exigir
`correction_of` em `learnings`, impossível sem ALTER TABLE), o conflito deve ser
resolvido explicitamente antes, não ignorado (ver B-12).

## Critérios de desbloqueio (todos obrigatórios)

| # | Critério (verificável) | Problemas |
|---|---|---|
| C-01 | `SELECT COUNT(*) FROM learnings WHERE statement LIKE '%errata B5%'` = **14**, com cada errata vinculada ao aprendizado original (ou critério redefinido e aprovado explicitamente, sem `correction_of`) | B-01, B-12 |
| C-02 | `_verdict` não afirma "com evidência de vantagem" sem `ci_low > 0` **e** R1 corrigido < 0,05 — demonstrado pela matriz exaustiva de `_verdict` em teste (`test_b5_regressao.py`, 9 testes do plano) | B-01, I-19 |
| C-03 | Reexecução do mesmo experimento com N, m ou WF diferentes gera **novo** `experiment_id` (não `DuplicateExperimentError`) — demonstrado por teste | B-03 |
| C-04 | N do R1 congelado (valor + alfa + regra de seed) em documento aprovado; `LabConfig.r1_n_sims` igual ao congelado; p-valor mínimo alcançável < alfa de 12 meses com m=15 | B-05 |
| C-05 | `load_history(period="4y")` fora de uma sessão `open_holdout` válida é **recusado pelo código** (não pela convenção) — demonstrado por teste | B-02 |
| C-06 | Backup real verificado existe fora da VM; restore testado numa cópia com verificação **antes** da cópia e rollback automático demonstrado | I-26, B-10 |
| C-07 | Append com `total_return=-0.0` não quebra a cadeia (`verify_integrity` = `ok` após o append) — teste de regressão | B-11 |
| C-08 | Nenhuma célula 1d é inelegível por construção: o critério WF passa a ser proporcional (ou por timeframe) e **todas** as 15 combinações históricas são reavaliadas contra o novo critério, com o resultado registrado | B-04 |
| C-09 | `verify_integrity` com manifesto ausente retorna erro (não `ok`); `ok` com mismatches é impossível sem campo explícito de "atenção" | I-24 |
| C-10 | Relatório legado marcado como superseded; nenhum documento vigente cita seus números como atuais | I-27 |

## Critérios de qualidade (todos obrigatórios)

| # | Critério (verificável) | Problemas |
|---|---|---|
| C-11 | Suíte de testes verde (580 + novos testes de regressão), incluindo `test_b5_regressao.py` e `test_learning_family.py` | I-19 |
| C-12 | PF com definição única nos 3 lugares; `inf` não passa no critério 2 — demonstrado por teste | I-01 |
| C-13 | Bootstrap com status/motivo distinguível (`bootstrap_eval_detailed`); 0 avaliações novas com `bootstrap_json NULL` sem motivo registrado | I-02 |
| C-14 | Cobertura do bootstrap validada por simulação controlada (relatório de validação com DGP, réplicas e cobertura medida vs nominal) | I-69 |
| C-15 | `data_manifest` (fonte + hash + cobertura) persistido por avaliação; CSV verificado por hash na carga | I-21, I-23 |
| C-16 | Documentos da Etapa 3 corrigidos: B5 citado no RELATORIO_FASE3; WF ETH 1d MACD = 1/3; §3.1→§3.3 nas 8 citações; distribuição soma 779; 17 (não 11); seção cortada reescrita ou declarada perdida | I-13–I-17 |
| C-17 | Documentos de auditoria e propostas versionados (nada de `docs/` relevante como untracked, salvo decisão explícita) | I-18 |
| C-18 | `run_cycle()` executado sobre dados reais (relatório de ciclo + 2º snapshot por combinação + `write_monitoring_report` existente) | I-33, I-37 |
| C-19 | Evolução filtrando por veredicto (0 propostas a partir de "sem evidência" numa reexecução sobre a cópia) | I-34 |
| C-20 | Seletor com default-deny (`None` → `sem_evidencia`) — demonstrado por teste | I-39 |

## Critérios de não-regressão (o que deve continuar verdadeiro)

| # | Critério | Verificação |
|---|---|---|
| C-21 | Cadeia de hashes íntegra (21.923 linhas, 0 mismatches) e checkpoint `67a164b8` conferindo | `verify_integrity(persist=False)` sobre cópia |
| C-22 | 7/7 `ficar_de_fora` enquanto nenhum IC positivo e nenhum R1 significativo existir | `recommend()` nos 7 pares |
| C-23 | Nenhum trade/contexto com dados após 2025-12-06T19:00Z; holdout sem novo toque além dos dois registrados (exceção histórica + I-71) | Consultas `mode=ro` + inventário H1 atualizado |
| C-24 | Nenhuma escrita no banco fora de transação; nenhuma alteração de critério sem aprovação registrada | Grep + `approvals`/`approval_consumptions` |
| C-25 | Nenhum número deste relatório alterado sem nova verificação — qualquer correção futura re-executa os comandos do Apêndice B | — |

**O que NÃO é critério de aprovação:** taxa de acerto (80%/90%/100%) — a meta é
vantagem estatística sustentável com risco controlado e resultados verificáveis, não
uma taxa prometida. Nenhum veredito de "vantagem" é válido sem IC positivo + R1
corrigido < 0,05 + validação fora da amostra.

---

# Seção 4 — Rigor científico e estatístico (Especialista 4 — integrada)

**Veredito: o ORION hoje NÃO consegue identificar vantagem estatística.**
Não por falta de um único teste, mas porque a cadeia inteira detectora está quebrada
em três elos independentes, qualquer um dos quais bastaria para invalidar um veredito
de vantagem: (1) o teste de significância não pode passar (B-05); (2) o motor que
transforma números em afirmações ignora a incerteza (B-01); (3) não existe validação
fora da amostra (B-09). O que o ORION consegue hoje, com rigor, é *rejeitar* — e
ficar de fora. O sistema é hoje um detector de ausência de evidência que funciona —
não um detector de vantagem. Para virar detector de vantagem falta, no mínimo: N do
R1 corrigido e congelado (B-05), correção do `_verdict` (B-01), identidade de
experimento que inclua os parâmetros metodológicos (B-03), e um marco forward
executado (B-09).

**Números que resumem o estado (banco, `mode=ro`, 10/12/2026):** 15 avaliações
(todas `desenvolvimento`); menor R1 bruto 0,1528 segundo S3/S5/S6 — **S4 registra
0,1434 para a mesma avaliação (TrendRSI BTC 1d), divergência registrada no
Apêndice A**; R1 corrigidos (×28 ou ×30) **15/15 = 1,0000**; bootstrap com IC 6/15,
sem IC 9/15 (60%); IC com `ci_low > 0` **0/15**; IC todo negativo 1/15 (TrendRSI
PETR4 1d: [−5,41%; −1,31%]); aprendizados "com evidência" 14/28, todos falsos pelo
critério corrigido; recomendações 7/7 `ficar_de_fora`; 779 trades (n por avaliação: 2 a 379).

**Método da seção.** Reproduções estatísticas em `/tmp/audit_consolidacao/work/`
(`calc1b.py`, `calc2.py`) com os dados de desenvolvimento de 2 anos em
`storage/history/` (2024-12-06 a 2026-12-06) — **não** com o segmento de 4 anos do
banco. Consequência explícita: os valores pontuais das reproduções (nº de trades,
expectâncias) diferem dos registrados no banco (que usam o desenvolvimento de 24
meses da série de 4 anos); os achados estruturais (fórmulas, contagens de janelas,
nulo do binomial, colapso do bootstrap, inversão de sinal por custos) não dependem
da janela e foram verificados nas duas. Onde um número vem do banco, a seção diz
"banco"; onde vem da reprodução em 2 anos, diz "reprodução 2y". As propostas
binárias são referência documental; o rigor delas não foi re-auditado aqui, exceto
onde um método é herdado do spot.

**Achados S4-01–S4-17** — todos integrados à tabela consolidada (§2.1) e detalhados
na §2.2/§2.3: S4-01→B-05, S4-02→B-03, S4-03→B-01, S4-04→B-04, S4-05→B-06,
S4-06→I-42, S4-07→I-02/I-58, S4-08→I-69, S4-09→I-44, S4-10→I-45, S4-11→I-70,
S4-12→I-71, S4-13→I-40, S4-14→B-02/B-09, S4-15→I-72, S4-16→I-73, S4-17→B-06/M-26/M-27.

**Vazamento de dados — auditoria dos caminhos (S4 §3).** Indicadores causais (EMA,
RSI, MACD, SMA20, OBV, VWAP); sinais causais (TrendRSI mesma linha; MACD com
`shift(1)`); backtest sem lookahead (sinal i−1 no close i; warm-up excluído);
`walk_forward_lab` sem vazamento entre janelas; `walk_forward` (não-lab) sem
vazamento *porque* os sinais são causais — mas o aquecimento é herdado da série
completa; `prepare_segment`/`split_development` por calendário, com truncamento a
cargo do chamador; volume zero tratado (TrendRSI exige `volume_ratio >= 0,5`).
**Única exceção: I-71** (`verify_warmup` sobre a série completa antes do corte, em
`reevaluate_lab.py:149` e `run_exp2.py:272`). Nenhum outro caminho de dado futuro
foi encontrado. O `evaluate_strategy` 70/30 existe mas não foi usado nas avaliações.

**Overfitting e viés de seleção (S4 §2).** Família declarada m=15; família efetiva
> 15 (I-73, hipótese). Seletor "ficar de fora": decisão correta. Cherry-picking:
sim, e documentado — no motor, não no seletor (B5). Não há evidência de
cherry-picking nos relatórios de reavaliação (listam as 14 combinações com vereditos,
inclusive desfavoráveis). A V2 foi criada após ver a EXP-1 e testada no mesmo
desenvolvimento com m=1 — seleção post-hoc com correção leniente; o diagnóstico já
a condena e a recorrigição não muda seu veredito (DESCARTADA, R1 bruto 0,7433).

---

# Seção 6 — Revisão dos problemas conhecidos (Especialista 6 — integrada)

## 6.1 Fato estrutural

Entre o HEAD da Etapa 1 (`417559d`) e o HEAD atual (`104bc33`), **só 3 arquivos
mudaram — todos documentação, zero código**. Consequência: toda evidência de código
da Etapa 1 continua válida por construção. A re-verificação re-executou as
reproduções consequentes (B5 no banco, N1, N2, R1/A7, E1, volume zero, timing do R1),
conferiu por grep as linhas citadas nos 63 itens e registrou onde a Etapa 1 ou a
revisão integrada divergem do estado atual.

**Contagem do banco hoje (mode=ro, reproduzido):** 17 tabelas, **21.927 linhas**
totais; 15 append-only somam **21.923**; `learnings` 28; `evaluations` 15;
`experiments` 15; `hypotheses` 17; `trades` 779; `contexts` 21.014;
`recommendations` 7 (todas `ficar_de_fora`); `integrity_reports` 7;
`analysis_reports` 0; `approval_consumptions` 0; `integrity_check` ok;
`foreign_key_check` vazio. Idêntico à Etapa 1.

## 6.2 Os 63 problemas — status

**62 confirmados; 1 com divergência de medição (DEP); 0 corrigidos; 0 agravados por
mudança de código.** Todos os 63 estão na tabela consolidada (§2.1) com seus IDs
originais e detalhados na §2.2/§2.3/§2.4. Resumo por grupo:

- **Bloqueadores (11/11 confirmados):** B5, B5b, EVO-1, FAM-1, SEL-1, SEL-2, A7-1,
  N1, H1, G-LUFFY, F4-BASE.
- **Importantes (31/31 confirmados):** I13, I15, PF-None, SEL-PF, SEL-MIX, M12, M11,
  I14, EVO-2, BIN-1, WF-1, SAMP-1, COST-1, D2/I7, D6, G1, Q1, Q2, T1, N2, MORTO,
  PF-3, DUP, DEP, TEST-FRACO, M13, BORDA, DOCS, PERF, IDX, GOD.
- **Menores (21/21 confirmados):** MON-1, MON-2, PF-inf, NMONTHS, M6/D8, M4, M10,
  CLEAR-RO, VERIF-OK, FLOCK, GAPS, PROV, TOKEN-QS, SET-FREEZE, UNUSED-IMPORTS,
  ABS-PATH, GITIGNORE, NO-FROZENDICT, ONE-SHOT, SLEEPS, R1-DOC.

## 6.3 B5 em detalhe — os 14 aprendizados (banco, mode=ro, reproduzido integralmente)

Todos os valores conferem com a Etapa 1 §5 **sem nenhuma divergência** (expectância,
PF, n, ci_low, meses, R1 p). Subclasse A (bootstrap `None`): seq 12, 16, 23, 25, 26,
28. Subclasse B (IC negativo): seq 4, 5, 6, 10, 11, 13, 14, 15. **Agravante
confirmado: R1 p > 0,05 nos 14** (0,1528–0,7842) e R1 p corrigido (Bonferroni ×2m,
m=14) = **1,0 em todos**.

| seq | Estratégia / símbolo / TF / escopo | Exp. | PF | n | Bootstrap | R1 p (bruto) | Conf. |
|---|---|---|---|---|---|---|---|
| 4 | macd BTC 1h (global) | 0,73% | 1,31 | 72 | ci_low **−0,0059**, 24 meses | 0,2517 | media |
| 5 | macd BTC 1h (consolidacao) | 0,47% | 1,12 | 55 | ci_low −0,0059 (global) | — | media |
| 6 | macd BTC 1h (tendencia) | 1,59% | 2,07 | 17 | ci_low −0,0059 (global) | — | baixa |
| 10 | trend_rsi BTC 1d (global) | 5,80% | 2,05 | 16 | ci_low **−0,0171**, 14 meses | 0,1528 | baixa |
| 11 | trend_rsi BTC 1d (consolidacao) | 7,04% | 2,41 | 14 | ci_low −0,0171 (global) | — | baixa |
| 12 | macd BTC 1d (global) | 13,12% | 2,68 | 4 | **None** (4 meses) | 0,7283 | baixa |
| 13 | trend_rsi ETH 1d (global) | 3,81% | 1,32 | 16 | ci_low **−0,0455**, 14 meses | 0,3457 | baixa |
| 14 | trend_rsi ETH 1d (tendencia) | 3,91% | 2,14 | 5 | ci_low −0,0455 (global) | — | baixa |
| 15 | trend_rsi ETH 1d (consolidacao) | 3,76% | 1,21 | 11 | ci_low −0,0455 (global) | — | baixa |
| 16 | macd ETH 1d (global) | 11,24% | 2,77 | 4 | **None** (4 meses) | 0,4246 | baixa |
| 23 | trend_rsi HGLG11 1d (global) | 0,39% | 1,39 | 13 | **None** (11 meses) | 0,5624 | baixa |
| 25 | macd HGLG11 1d (global) | 1,25% | 3,21 | 4 | **None** (4 meses) | 0,5564 | baixa |
| 26 | trend_rsi MXRF11 1d (global) | 0,35% | 1,45 | 13 | **None** (11 meses) | 0,6364 | baixa |
| 28 | macd MXRF11 1d (global) | 4,80% | 3,15 | 2 | **None** (2 meses) | 0,7842 | baixa |

**Avaliações (15):** 9 com `bootstrap_json` NULL (60%); as 6 com IC têm **todos
`ci_low` negativos** (−0,0036; −0,0059; −0,0048; −0,0171; −0,0455; −0,0541). Nenhum
`ci_low > 0` no banco. Todos os R1 com `r1_n_sims=1000`; `family_m=14` exceto a V2
(`m=1`). **Hipóteses motoras (seq 16–17):** derivam de MACD BTC 1h (`ci_low`
−0,0059); textos hedged e critérios declarados exigem `ci_low > 0` e "R1 p-valor
corrigido < 0,05" — a premissa contradiz o critério. Seletor correto: 7/7
`ficar_de_fora`.

**As 14 erratas da revisão integrada corrigem de fato cada um?** Verificado contra o
banco: a tabela-resumo da revisão (`REVISAO_INTEGRADA_ETAPA3.md:586-605`) cita para
cada errata o `learning_id` curto, a subclasse e o `ci_low`/meses corretos — **os 14
conferem**. O veredito correto de todas é "sem evidência de vantagem". **Ressalva:**
as erratas existem só no documento — **nenhuma foi executada**.

## 6.4 A3, A7, A4, A10 — status

- **A3 (expectância + IC):** definição válida como desenho, violada na prática pelos
  14 aprendizados B5. A3 não está implementado como critério forward
  (`check_criteria_forward` não existe — ver B-07). Nenhuma decisão nova desde 09/12/2026.
- **A7 (marco de 12 meses e piso do R1):** insatisfazibilidade com N=1.000 confirmada
  por reprodução (ver B-05). Com N=10.000: m=14 → 0,00280; m=15 → 0,00300 (passa
  12m). Custo de N=100.000 reproduzido parcialmente, com divergência (ver M-25).
  Limitação residual formal (F-R1-6): mesmo com N=100.000, o menor `p_corr` com m=15
  é 0,0003, não 0 — o piso `1/(N+1)` é especificação, não artefato removível.
- **A4 (efeito mínimo 0,2%/trade):** proposta com justificativa; decisão humana
  pendente. Não implementado em código. As 14 expectâncias passam A4 — A4 é ortogonal
  ao B5 (ver I-66).
- **A10 (benchmark):** assimetria líquido-vs-bruto não declarada na tabela decisória
  (ver I-65). O cálculo atual está correto como descritivo.

## 6.5 E1–E17 — vereditos (todos confirmados; nenhum corrigido)

| ID | Veredito | Ponto central |
|---|---|---|
| E1 | Confirmado — bloqueador | Descritor com 8 chaves; N/m/WF fora do hash (ver B-03) |
| E2 | Confirmado | Override 250/125 só em script; default único 4320/2160 |
| E3 | Confirmado, com nuance (NOVO-4) | `ceil` existe na resposta da Debi, não (demonstrado) na decisão do Atlas |
| E4 | Confirmado | 4 janelas exigem n ≥ 1.000 linhas; 1d B3 no limite |
| E5 | Confirmado | A6 aplicado literalmente a B3 triplica a taxa |
| E6 | Confirmado | A11: aprovação por regime com ≥ 10 trades |
| E7 | Confirmado | R3/R4 com casos indefinidos |
| E8 | Confirmado | R1 ×2m vs binomial ×m — 2× mais conservador; impacto hoje nulo |
| E9 | Confirmado | `n_months` conta rótulos, não cobertura |
| E10 | Confirmado | Plano ordena SEL-2 antes de COST-1 |
| E11 | Confirmado, com nuance favorável (NOVO-5) | `r1_n_sims` já persistido — só falta o gate |
| E12 | Confirmado | Destino dos testes não decidido; script do freeze fora do inventário H1 |
| E13 | Confirmado | Holm só em scripts |
| E14 | Confirmado | Testes do seletor não distinguem `== 6` de `>= 6` |
| E15 | Confirmado | Testes do coletor não veem Q2 |
| E16 | Confirmado | Teste do lab só BTC 1h; WF 1d sem oráculo |
| E17 | Confirmado | A10: líquido vs bruto (ver I-65) |

**E1 continua sendo o bloqueador técnico mais grave da Etapa 4.**

## 6.6 As 7 fragilidades F-R1-1–F-R1-7 — continuam válidas

Todas confirmadas (ver B-06). F-R1-6 não é erro — é especificação a documentar.

## 6.7 As 12 decisões do Atlas — a contestação se sustenta?

**Contagem inalterada: 5 verificadas (1, 2, 5, 8, 10) e 7 contestadas (3, 4, 6, 7,
9, 11, 12).** Nenhuma decisão contestada foi resolvida por evidência nova desde
09/12/2026. O único movimento é documental: a decisão 11 ganhou uma solução
candidata (acessor mediado, revisão §5.5) e a decisão 4 ganhou recomendação de
N=100.000 (§3.4.4) — ambas aguardando decisão humana.

| # | Decisão | Veredito | Estado hoje |
|---|---|---|---|
| 1 | Atlas assume auditoria; Kaua autoridade final | VERIFICADA (com ressalva) | Sustenta-se. Ressalva intacta: Atlas audita decisões que ele próprio propôs. |
| 2 | B5 condicionada ao texto canônico; 14 erratas | VERIFICADA | Sustenta-se. Números conferem; pendência X5: corrigir o plano antes da fase A. |
| 3 | H1 opção A | CONTESTADA — parcial | Sustenta-se. E12 confirmado; script do freeze fora do inventário. |
| 4 | A7/R1: N 1.000→10.000; alfa 0,01/0,04 provisório | VERIFICADA na matemática; CONTESTADA na execução | Sustenta-se. E1 bloqueia a execução. Custo de N=100.000 maior que o alegado (M-25). |
| 5 | FAM-1: m=15 | VERIFICADA | Sustenta-se. Todos os p corrigidos permanecem 1,0. Ressalva E8 intacta. |
| 6 | SEL-1 opção B (≥ 4 e ≥ 2/3) | CONTESTADA | Sustenta-se. E3 e E4 confirmados. |
| 7 | SEL-2 via `evidence_summary`, sem ampliar C6 | CONTESTADA — insuficiente | Sustenta-se. Nenhum marcador legível por máquina exigido. |
| 8 | BIN-1 complementar, sem inventar nulo | VERIFICADA (com ressalva) | Sustenta-se. Ressalva E8 intacta. |
| 9 | Custos ~0,03% / 10 bps; proventos ajustados | CONTESTADA — parcial | Sustenta-se. Slippage de 10 bps continua sem fonte nem medição. |
| 10 | SAMP-1 sem congelar número arbitrário; sensibilidade | VERIFICADA (como processo) | Sustenta-se. Recomendação mudou para piso 5 (fundamento do 10 descartado). Pendência X2 intacta. |
| 11 | I14 preservar contrato; investigar sem leitura direta | CONTESTADA — insuficiente | Sustenta-se parcialmente — há progresso documental (solução (c)), nenhuma decisão humana a ratificou (P-32 pendente). |
| 12 | U05/U13: quarentena + OpenTimestamps primeira opção; limiares a calibrar | CONTESTADA — parcial | Sustenta-se. Nenhuma validação técnica de OpenTimestamps existe no repo. |

## 6.8 As 52 decisões P-01–P-52 — alguma foi decidida desde 09/12/2026?

**Não. Todas as 52 continuam pendentes — confirmado por três vias:** (1) Git: nenhum
commit após `104bc33` (2026-12-09 08:21); `git log --oneline --since="2026-12-09"`
vazio; `git status` só mostra os 4 documentos de opções binárias como untracked, que
tratam do **novo objetivo** e **não decidem nenhum item P-01–P-52**. (2) Código/banco:
zero `.py` alterados desde a Etapa 1; banco com os mesmos 28 aprendizados, 15
avaliações, 0 erratas, 0 `analysis_reports`, 0 `approval_consumptions`. (3) Documentos:
nenhum documento de decisão posterior a 09/12/2026 no repo.

**Trava resumida: fase A só pode começar após P-01–P-12 + autorização; fase B
bloqueada por E1 e P-13–P-27 — inalterado.**

## 6.9 Os 20 upgrades U01–U20 — todos não iniciados

| ID | Upgrade | Estado |
|---|---|---|
| U01 | Ciclo contínuo (gatilho por dado novo + delta) | não iniciado |
| U02 | Decomposição de P&L e concentração top-N no lab | não iniciado |
| U03 | Sensibilidade a custos automatizada | não iniciado |
| U04 | IC p/ PF + bootstrap por célula de regime | não iniciado |
| U05 | Detecção de revisão de candle, divergência entre fontes e volume zero | não iniciado |
| U06 | Poder estatístico por série | não iniciado |
| U07 | Placar de hipóteses + registro de erros | não iniciado |
| U08 | "Advogado do diabo" automático | não iniciado |
| U09 | Relatórios gerados a partir dos valores + diff por script | não iniciado |
| U10 | Regime: validar vol/volume como descritores | não iniciado |
| U11 | Monitor: limiares Fase 4 + painel + degradação com IC | não iniciado |
| U12 | Cache de indicadores/contextos por hash | não iniciado |
| U13 | Verificação periódica + carimbo externo OpenTimestamps | não iniciado |
| U14 | Correlação entre estratégias | não iniciado |
| U15 | Protocolo de expansão do universo com pré-registro | não iniciado |
| U16 | Sazonalidade/horário e eventos B3 | não iniciado |
| U17 | Livro-razão da família + alfa repartido | não iniciado |
| U18 | Drawdown por regime + B&H diluído por regime | não iniciado |
| U19 | Validação cruzada entre séries | não iniciado |
| U20 | Memória de erros recorrentes / modos de falha | não iniciado |

**Nota sobre U06/U04/U03:** a revisão integrada produziu o *conteúdo* analítico
(poder por série na §4.5; sensibilidade SAMP-1 na §4) — mas conteúdo em documento não
é implementação. O estado continua "não iniciado" em código.

## 6.10 Problemas adicionais da re-verificação (NOVO-1–NOVO-6)

| ID | Problema | Sev. | Estado nesta consolidação |
|---|---|---|---|
| NOVO-1 | `verify_integrity()` devolve `verdict='ok'` com 27 mismatches de checkpoint | menor | Integrado em I-24 |
| NOVO-2 | Custo de N=100.000 medido 156,8 s vs 92,2 s alegados; ~290 s/rodada, não 220 s | menor | M-25 |
| NOVO-3 | DEP: `numpy==1.26.4` / `pandas==2.1.4` — não `2.5.5`/`3.1.2` como registrado na Etapa 1 | menor | Integrado em I-47; ver Apêndice A |
| NOVO-4 | E3: o `ceil` existe na resposta da Debi, não (demonstrado) no texto da decisão do Atlas | menor (documental) | Integrado em I-53 |
| NOVO-5 | E11: `r1_n_sims` já é persistido — o gate não precisa de nova coluna | importante (facilitador) | Integrado em I-60 |
| NOVO-6 | `verify_integrity()` escreve no banco ao verificar | menor | M-24 |

**Não encontrado nesta re-verificação:** nenhum problema novo de código (nenhum
`.py` mudou desde a Etapa 1); nenhum aprendizado novo com o defeito B5; nenhum
upgrade implementado silenciosamente; nenhuma decisão P-01–P-52 tomada.

---

# Apêndice A — Divergências entre rascunhos (registradas, não resolvidas silenciosamente)

## A.1 Divergências numéricas

1. **Menor R1 bruto (TrendRSI BTC 1d).** S4 registra **0,1434** (tabela §(a) e §S4-05:
   "menor p bruto 0,143386 × 30 = 4,30 → 1,0"). S3 (tabela A.2), S5 (tabela B5) e S6
   (§c.1, seq 10) registram **0,1528** para a mesma avaliação. **Não resolvida aqui:**
   os dois valores não podem estar certos para o mesmo `r1_pvalue` no banco. O
   veredito não muda em nenhum dos dois casos (ambos corrigem para 1,0), mas o número
   0,1434 **não deve ser citado** até que a origem seja verificada por consulta direta
   ao banco. Cita-se 0,1528 (três fontes independentes, incluindo a tabela seq a seq
   da S6).
2. **Custo de N=100.000 (M-25).** S6 mediu 156,8 s na maior série vs 92,2 s alegados
   na revisão integrada (§3.4.3); total da rodada ~290 s, não 220 s. N=1.000 e N=10.000
   reproduzem dentro de ~9%. Causa provável (não investigada além disso): throttling
   da VM compartilhada (1,5 CPU) sob carga sustentada e/ou closes sintéticos. **Não
   muda a recomendação** (N=100.000 continua custando minutos, não horas).
3. **Versões de numpy/pandas (NOVO-3).** Etapa 1 registrou `numpy 2.5.5` / `pandas
   3.1.2` como instalados; S6 mediu neste ambiente `numpy==1.26.4` / `pandas==2.1.4`
   (dentro dos pisos `>=1.26`/`>=2.0`). S4 registra pandas **3.1.2** nas avaliações
   do banco (campo `pandas_version` persistido — é o ambiente da primeira carga, não
   o ambiente atual). Ou o ambiente da Etapa 1 era outro, ou as versões mudaram. O
   defeito (sem pin/lock) permanece intacto em qualquer dos casos.
4. **Distribuição de n — "cinco vs oito" (I-15).** A REVISAO diz "cinco células com
   n = 2, não oito" — o arquivo RESPOSTA tem **seis** 2s, não oito; a própria frase de
   correção da revisão está imprecisa nesse detalhe (a distribuição corrigida que ela
   publica — 25 células, soma 779, cinco 2s — está certa).
5. **Número de 2s e soma — acordo.** S1 e S6 concordam: RESPOSTA:988 tem 26 valores
   somando 781; o banco tem 25 células somando 779. Não é divergência — é confirmação
   independente.

## A.2 Divergências de enquadramento (mesmo fato, descrição diferente)

6. **SEL-1: `== 6` vs "≥ 6 janelas".** S1-04 descreve o critério como "≥ 6 janelas
   WF"; S3-09, S6 (SEL-1) e S4-04 mostram o código: `wf_windows == MIN_WF_WINDOWS`
   (`selector.py:242`, conferido nesta passada). A substância concorda (inalcançável
   para 1d); a formulação "≥ 6" é imprecisa — o código exige **exatamente** 6. Cita-se
   `== 6`.
7. **MON-1 — linha citada.** S1-08 cita `monitor.py:100-108`; S6 cita `:124`. Mesmo
   defeito (`max_drawdown=0.0` no ramo sem avaliação); a diferença é de linha, não de
   fato.
8. **Mismatches do `verify_integrity` — artefato ou defeito?** S5 observou 27
   mismatches espelho/manifesto na sua reprodução e os atribuiu a artefato da cópia
   (manifesto resolvido para `/tmp`); S6 (NOVO-1) e S2 (P-10) tratam os mesmos 27
   mismatches como confirmação do defeito VERIF-OK. **Conciliação:** as duas leituras
   são compatíveis — o manifesto e o espelho são idênticos por leitura direta dos
   arquivos (S5 verificou), e o defeito é a **semântica do veredito** (manifesto
   ausente tratado como vazio, `ok` com mismatches), não uma divergência real entre
   manifesto e espelho. Ver I-24.

## A.3 Divergências de gravidade (mesmo problema, classificação diferente)

| Problema | S1 | S2 | S3 | S5 | S6 | Classificação consolidada |
|---|---|---|---|---|---|---|
| B-12 (`learnings` sem correção) | importante (S1-24) | — | — | **bloqueador** (SEC5-01) | — | **Bloqueador** (impede a remediação do B5) |
| I-03 (MON-1) | importante | — | — | — | menor | **Importante** (dado inventado num sistema que promete nunca inventar dado) |
| I-24 (VERIF-OK) | — | importante (P-10) | — | — | menor | **Importante** (veredito enganoso para auditores) |
| I-34 (EVO-1) | — | — | — | importante (SEC5-03) | **bloqueador** (EVO-1) | **Importante** (a evolução nunca executou — defeito latente, não vivo) |
| M-10 (M11) | — | — | — | menor (SEC5-10, cf. DV-16) | importante (M11) | **Menor** (decisão registrada na V2, DV-16) |
| SEL-1 (B-04) | bloqueador | — | importante (S3-09) | — | bloqueador | **Bloqueador** |

## A.4 Números confirmados por mais de uma fonte (acordo registrado)

- Testes: 580/580, 0 falhas, 0 skips — S1 (runner) e S6 (contagem estática).
- Banco: 21.927 linhas totais / 21.923 append-only — S1, S2, S6.
- Contagens por tabela (contexts 21.014, trades 779, learnings 28, evaluations 15,
  experiments 15, hypotheses 17, recommendations 7) — S1, S2, S5, S6.
- 14 aprendizados B5, todos com R1 corrigido 1,0 e 0 IC positivos — S1, S5, S6, S4.
- WF: BTC 1h 6 janelas; 1d 2–3 janelas — S1, S3, S4, S6.
- Volume zero: 10 candles, 5 contextos — S2, S6.
- RELATORIO_FASE3:227 — ETH 1d MACD WF 2/3 no doc vs 1/3 no banco — S1 e S6 (D-32).
- 17 ocorrências §6.1/§6.2 no plano; destino correto §10.1/§10.2 — S1 e S6.

---

# Apêndice B — Mapa de arquivos verificados e comandos de verificação

## B.1 Arquivos verificados (por seção)

**S1 — código/arquitetura/testes/docs:** `core/contracts.py`, `core/memory.py`,
`core/governance.py`, `core/library.py`, `core/__init__.py`, `data/collector.py`,
`data/history.py`, `data/stooq.py`, `data/__init__.py`, `indicators/compute.py`,
`indicators/validation.py`, `indicators/warmup.py`, `strategies/backtest.py`,
`strategies/metrics.py`, `strategies/walkforward.py`, `strategies/r1.py`,
`strategies/bootstrap.py`, `strategies/holdout.py`, `strategies/trend_rsi.py`,
`strategies/macd.py`, `strategies/trend_rsi_breakout.py`, `learning/lab.py`,
`learning/engine.py`, `learning/selector.py`, `learning/adapters.py`,
`learning/monitor.py`, `learning/evolution.py`, `learning/simulation.py`,
`learning/__init__.py`, `risk/limits.py`, `risk/manager.py`, `risk/sizing.py`,
`risk/guards.py`, `dashboard/__init__.py`, `reports/cycle.py`, `config/settings.py`,
`config/assets.py`, `scripts/` (13), `README.md`, `requirements.txt`,
`docs/RELATORIO_FASE3.md`, `docs/RESPOSTA_ATLAS_ETAPA3.md`,
`docs/PLANO_ATUALIZACAO_ORION.md`, `docs/REVISAO_INTEGRADA_ETAPA3.md`,
`docs/DIAGNOSTICO_ATUALIZACAO_ORION.md`, `docs/FASE4_ARQUITETURA_TECNICA.md`,
`tests/` (55 arquivos).

**S2 — banco/dados:** `storage/memory/orion_memory.sqlite` (mode=ro),
`docs/memory_checkpoints.json`, `~/.orion-anchors/memory_checkpoints.json`,
`scripts/verificar_ancora.py`, `docs/PROVA_ANCORA_EXTERNA.md`,
`storage/history/*.csv` + manifestos JSON (7 arquivos), `core/memory.py`
(§§ backup/restore/verify/checkpoint/_append/triggers), `core/contracts.py`
(`_canonical_value`, `canonical_json`), `core/governance.py:223` (`open_holdout`),
`strategies/holdout.py:70` (`split_development`), `data/history.py:140-284`,
`indicators/validation.py:50-80`.

**S3 — estratégias/backtests:** `strategies/trend_rsi.py`, `strategies/macd.py`,
`strategies/trend_rsi_breakout.py`, `strategies/backtest.py`, `strategies/metrics.py`,
`strategies/walkforward.py`, `strategies/r1.py`, `strategies/bootstrap.py`,
`strategies/holdout.py`, `strategies/base.py`, `indicators/compute.py`,
`indicators/trend.py`, `indicators/momentum.py`, `indicators/volume.py`,
`indicators/validation.py`, `learning/lab.py`, `learning/adapters.py`,
`learning/selector.py`, `scripts/reevaluate.py`, `scripts/reevaluate_lab.py`,
`scripts/run_exp2.py`, `scripts/diagnose_macd_1h.py`, banco (mode=ro),
`storage/reports/reevaluation_2026-12-06.json`,
`storage/reports/reevaluation_lab_4y_2026-12-06.json`,
`storage/reports/exp2_2026-12-06.json`,
`storage/reports/diagnostico_macd_btc1h_2026-12-06.json`,
`docs/PLANO_EXPERIMENTOS.md`, `docs/RESUMO_TECNICO.md`,
`docs/RESPOSTA_ATLAS_ETAPA3.md`, `docs/DIAGNOSTICO_MACD_BTC1H.md`,
`docs/HIPOTESE_VARIANTE_TRENDRSI_BREAKOUT.md`, `docs/REVISAO_INTEGRADA_ETAPA3.md`.

**S4 — rigor científico:** `strategies/r1.py:84-90`, `strategies/metrics.py`,
`strategies/bootstrap.py`, `strategies/backtest.py`, `strategies/walkforward.py`,
`strategies/holdout.py`, `learning/engine.py`, `learning/selector.py`,
`learning/lab.py`, `learning/adapters.py`, `learning/evolution.py`,
`indicators/warmup.py`, `indicators/trend.py`, `indicators/momentum.py`,
`indicators/volume.py`, `scripts/reevaluate_lab.py`, `scripts/run_exp2.py`,
`scripts/reevaluate.py`, banco (mode=ro),
`storage/reports/diagnostico_regime_2026-12-06.json`,
`storage/reports/reevaluation_lab_4y_2026-12-06.json` (metadados, não os dados do
holdout), `docs/REVISAO_INTEGRADA_ETAPA3.md`, `docs/RESPOSTA_ATLAS_ETAPA3.md`,
`docs/RELATORIO_FASE3.md`, `docs/FASE4_4.4_4.5_MOTOR_FORWARD_ESTATISTICA.md`,
`docs/FASE4_ARQUITETURA_TECNICA.md`, `docs/PROPOSTA_ORION_OPCOES_BINARIAS_V2.2.md`
(§§2.7, 4.7 — só o herdado).

**S5 — aprendizado/risco:** `learning/` (2.433 linhas), `risk/` (382 linhas),
`core/memory.py`, `core/library.py`, `core/governance.py`,
`scripts/primeira_carga_fase3.py`, `scripts/risk_demo.py`, banco (mode=ro),
`docs/ARQUITETURA_NUCLEO_INTELIGENCIA.md:141-145`.

**S6 — problemas conhecidos:** `git diff --stat 417559d..HEAD`,
`docs/DIAGNOSTICO_ATUALIZACAO_ORION.md`, `docs/REVISAO_INTEGRADA_ETAPA3.md`,
`docs/FASE4_ARQUITETURA_TECNICA.md`, `docs/FASE4_4.4_4.5_MOTOR_FORWARD_ESTATISTICA.md`,
`docs/PLANO_ATUALIZACAO_ORION.md`, `docs/RELATORIO_FASE3.md`,
`docs/PROVA_ANCORA_EXTERNA.md`, `docs/RESUMO_TECNICO.md`, banco (mode=ro),
`storage/history/coinbase/BTC_1h.csv`, `pacote-fase3-luffy.zip` (recontagem das 19
entradas `history_4y/` por extração em `/tmp`).

## B.2 Comandos de verificação usados pelos especialistas

**Gerais:**
- `git rev-parse HEAD` → `104bc33abd17a723663e1dcb663dacd09fc47271`
- `git status --short` (antes e depois dos testes; untracked pré-existentes + `=0.85`)
- `git diff --stat 417559d..HEAD` (só 3 arquivos, todos documentação)
- `git diff --name-only 417559d..HEAD -- '*.py'` → vazio
- `git log --oneline --since="2026-12-09"` → vazio; `git log --since=2026-12-08` vazio para `strategies/` e `learning/`

**Testes:**
- `.venv/bin/python -m unittest discover -s tests` → **580 testes, OK, 0 falhas, 0 skips, 25,899 s** (log: `/tmp/audit_consolidacao/test_run.log`)
- `grep -c 'def test' tests/test_*.py` → soma 580
- Escopo learning/risk/library/governance: `Ran 178 tests in 20.903s — OK`
- `.venv/bin/python scripts/risk_demo.py` (10/12/2026) → reproduzido exatamente (sem risk −76,33%; com risk −55,57%, DD 58,43%, 461 trades, 0 bloqueios por drawdown)

**Banco (sempre `mode=ro` ou via API de backup para cópias em `/tmp`):**
- `PRAGMA integrity_check` → `ok`; `PRAGMA foreign_key_check` → vazio
- Contagem por tabela (SQL direto, `mode=ro`); contagens por símbolo/timeframe/regime
- Cópia por API de backup + `Memory(...).verify_integrity(persist=False)` → `ok`, 21.923 linhas, `chain_ok=True`, `checkpoint_ok=True`, 0 mismatches, 0,77 s
- Conferência do checkpoint `67a164b8` entrada a entrada vs `MAX(seq)`/`record_hash`
- `diff` manifesto vs espelho (idênticos exceto `publication_commit`); `sha256sum` dos dois; `python3 scripts/verificar_ancora.py … --repo .` → OK, exit 0
- Reprodução N1: `PerformanceSnapshot(total_return=-0.0)` em cópia → armazenado `0.0` → `verify_integrity` = `falha`, `record_hash divergente em seq=16`
- Reprodução N2: `canonical_json({'x': np.timedelta64(5,'D')})` → `TypeError`
- Reprodução P-10/VERIF-OK: `verify_integrity(persist=False)` com `manifest_path` inexistente → `verdict: ok` com 27 mismatches de checkpoint
- Reprodução R1 timing: `/tmp/audit_consolidacao/repro_r1_timing.py` → N=1.000: 0,88 s; N=10.000: 10,07 s; N=100.000: 156,80 s (log: `r1_n100k.log`)
- Reproduções S5 sobre cópia: `evidence_table` + `check_criteria` nas 15 combinações; `recommend()` nos 7 pares → 7/7 `ficar_de_fora`; `propose_from_learnings()` → 8 propostas (6 a partir de aprendizados negativos); scripts `/tmp/audit_consolidacao/q1.py`–`q7.py`
- Reproduções S4: `/tmp/audit_consolidacao/work/calc1b.py` (A7, bootstrap cobertura, IC colapso, WF) e `calc2.py` (BIN-1 nulo, custos 2y, warm-up)

**Dados de mercado:**
- Contagem de linhas dos 7 CSVs + checagem de volume zero/negativo, OHLC inválido, duplicatas, close NaN (Python `csv`; `awk -F, '$7==0'` para volume zero)
- `git check-ignore` / `git ls-files storage/` (vazio) / `ls` de `storage/memory/backups/` (inexistente) / `docs/CONVENCOES_CONTAGEM.md` e `docs/memory_restores.md` (inexistentes) / busca por `*.ots` (nenhum)

**Greps (reproduzidos):**
- `grep -rn "open_holdout"` (zero chamadores em produção); `grep -rn "load_history(period=\"4y\")"` e `split_development` em `scripts/`, `tests/`, `data/`, `strategies/`
- `grep -rn "from risk|import risk"`; `grep -rn stooq`; `grep -c "b5" docs/RELATORIO_FASE3.md` (= 0)
- `grep -rn "90%"` em `docs/`, `scripts/`, `strategies/`, `learning/`, `core/`, `storage/reports/` (só "IC 90%" / item pendente)
- `grep "sensibil"`, `grep "require(|guard_"`, `grep "quality"`, `grep "r1_n_sims"` em `selector.py` (= 0), `grep "reprovar"` em `learning/*.py` (= 0), `grep "CREATE INDEX"` em `core/memory.py` (= 0), `grep "field("` em `contracts.py` (= 0), `grep -c "bootstrap" learning/monitor.py reports/cycle.py` (= 0 e 0), `grep "congelamento|truncamento"` em `tests/` (= 0), `grep "divergencia|revisao.*candle"` em `data/` (= 0), `grep "poder|statistical_power"` (= 0), `grep "top_n|concentra"` (= 0)

**Limites explícitos desta auditoria:** cobertura de linhas não medida (sem `coverage`
instalado/rodado); scripts de coleta (rede) não executados; experimentos não
reexecutados; holdout não acessado nem para contar linhas; concorrência real (A4 sob
escritores simultâneos) não reproduzida; restauração real nunca executada (P-02 é
análise de código); split do holdout (8.761 linhas BTC 1h) não verificável sem ler
`storage/history_4y/`; conteúdo do zip `pacote-fase3-luffy` não reaberto nesta operação
além da recontagem das 19 entradas `history_4y/` (S6); custos B3 (emolumentos ~0,03%)
aceitos como herdados da revisão, não re-verificados por fonte externa (S6).

---

*Fim do relatório. Montado em 10/12/2026 a partir dos rascunhos das Seções 1, 2, 3,
4, 5 e 6 em `/tmp/audit_consolidacao/`. Nenhum arquivo existente foi modificado;
nenhum commit foi feito; o holdout não foi acessado. Este arquivo
(`docs/AUDITORIA_CONSOLIDACAO_ORION.md`) é o único arquivo novo criado dentro do
repositório por esta operação e não está commitado.*
