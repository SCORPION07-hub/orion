# Fase 3 — Inventário consolidado e deduplicado de defeitos do ORION

**Status:** inventário final da Fase 3 — status de todas as linhas atualizados
para o estado de conclusão (ver "Estado final" abaixo).
**Data:** 11/12/2026. **Branch:** `fase3-etapa1`.
**HEAD no início do trabalho:** `176f836`; **HEAD ao concluir o inventário:**
`8abc76f` ("execução das 14 erratas B5 no banco real (W1-A)") — ver §5.4.
**Escopo:** todos os defeitos conhecidos do ORION reunidos numa única tabela,
deduplicada, com severidade, status e onda de execução proposta.

**Estado final (atualizado em 11/12/2026, HEAD `4f82da1`):** Fase 3 concluída.
Das 120 linhas: **118 CORRIGIDO** + **I-33 corrigido em código** (execução
literal pendente de dados forward, decisão D-X26; Fase 4 não autorizada) +
**I-38 fora de escopo decidido** (P-44/D-X4/D-X17); **0 não corrigido**.
Vereditos linha a linha conforme a 2ª re-auditoria independente
(`docs/FASE3_REAUDITORIA_FINAL_2.md` §1), que não encontrou mascaramento.
Nota de contagem: o resumo da re-auditoria anuncia "119 CORRIGIDO" contando o
I-33 entre os corrigidos; o detalhamento por linha é 118 + I-33 + I-38 = 120.
Nota de integridade deste arquivo: a versão commitada continha um marcador
literal de truncamento cortando a seção de convenções; o texto perdido não é
recuperável do repositório, e o bullet de Status abaixo foi reescrito por
completo nesta atualização, sem inventar o conteúdo ausente.

## Fontes (nesta ordem)

| Código | Documento |
|---|---|
| D | `docs/DIAGNOSTICO_ATUALIZACAO_ORION.md` — os 63 problemas (11 bloqueadores, 31 importantes, 21 menores) |
| A | `docs/AUDITORIA_CONSOLIDACAO_ORION.md` — os 112 problemas (§2.1: 12 bloqueadores, 73 importantes, 27 menores; 76 conhecidos + 36 novos; Entrega 6 lista os 36) |
| PL | `docs/PLANO_ATUALIZACAO_ORION.md` §1 (tabela-mestre dos 63) e §3 (critérios objetivos) |
| R | `docs/REVISAO_INTEGRADA_ETAPA3.md` — E1–E17 (§6.2), F-R1-1–F-R1-7 (§3.7), D-01–D-34 / D-R3-1 / D-R3-2 / X6 (§1, §6) |
| DE | `docs/DECISOES_FASE3_EXECUCAO.md` — decisões P-01–P-52 e D-X1–D-X4 (Debi, sob autorização geral do Kauã 10/12/2026 19:09; NÃO são aprovações do Atlas) |
| F1 | Relatórios da Etapa 1 em `docs/FASE3_ETAPA1_*.md` + `git log` da branch (o que já foi corrigido e o que está em execução) |

## Convenções

- **Uma linha por defeito.** O mesmo defeito citado em 2+ documentos é uma
  única linha, com todas as fontes listadas. A granularidade de base é a
  tabela §2.1 da auditoria (112 linhas), **exceto** 4 fusões da auditoria
  que foram desfeitas porque os itens fundidos têm status, severidade ou
  onda diferentes (ver §5.1): I-01 → 4 linhas, I-02 → 3, I-34 → 2,
  I-58 → 2. Total: **120 linhas**.
- **ID:** o id da auditoria (B-/I-/M-) quando a linha é uma linha da
  auditoria; o id original (63 ou E) quando a linha é um desdobramento de
  uma fusão da auditoria. A coluna "Corresponde a" dá o mapeamento completo.
- **Severidade:** a consolidada da auditoria (§2.1). Quando difere da do
  diagnóstico, a severidade original vai entre parênteses.
- **Status (final, 11/12/2026):** **CORRIGIDO** / **CORRIGIDO EM CÓDIGO /
  EXECUÇÃO PENDENTE** (só I-33) / **FORA DE ESCOPO DECIDIDO** (só I-38).
  "CORRIGIDO" significa código commitado (e, quando aplicável, dados
  remediados) com testes/regressão, verificado item a item na 2ª
  re-auditoria independente. Os status provisórios do snapshot original
  foram substituídos pelo veredito final, preservando o detalhe de evidência
  já registrado em cada célula.
## 2. Tabela-mestre (120 linhas)

### Wave 1 — Bloqueadores e itens corrigidos na Etapa 1 (16 linhas) — 16/16 CORRIGIDO

| ID | Título curto | Fonte(s) | Corresponde a | Sev. | Status | Onda | P-xx |
|---|---|---|---|---|---|---|---|
| B-01 | Motor afirma vantagem sem IC; hipóteses motoras sem citar o IC | D §2/§5; A B-01; R §2; PL §3.3 | B5, B5b | Bloq. | **CORRIGIDO** (Etapa 1; verificado na 2ª re-auditoria) — código `d353461` (_verdict exige IC positivo + R1; _global_confidence sem `or 0`; `bootstrap_eval_detailed`; hipóteses citam o IC) + 14 erratas executadas `8abc76f` (seq 29–42, relatório consolidado `beb6cd36…`, integridade ok, one-shot); as 2 revisões B5b vivem como findings do relatório (hipóteses em si não tocadas, 17) | 1 | P-03, P-04, P-34, P-52, D-X2, D-X3 (id E-B5-13 nos docs, pendente) |
| B-02 | Holdout lido sem `open_holdout`; testes e script do freeze fora do inventário | D H1; A B-02; R E12 | H1, E12 | Bloq. | **CORRIGIDO** (verificado na 2ª re-auditoria) — registro da época: análise `a04d51b`; fechamento pendente | 1 | P-38, P-12 |
| B-03 | Descritor do experimento não cobre N/m/WF | R §6.2 E1; A B-03 | E1 | Bloq. | **CORRIGIDO** (Etapa 1; verificado na 2ª re-auditoria) — `c1843be` (descritor com `r1_n_sims`, `r1_seed_base`, `bootstrap_n_resamples`, `bootstrap_seed`, `wf_train_size`, `wf_test_size`, `family_m`) | 1 | P-21 |
| B-04 | Critério WF do seletor exige exatamente 6 janelas | D SEL-1; A B-04; R E14 | SEL-1 | Bloq. | **CORRIGIDO** (verificado na 2ª re-auditoria) — registro da época: análise `4125173`; reparo pendente | 1 | P-17 |
| B-05 | Piso do R1 torna o marco A7 insatisfazível (m ≥ 6) | D A7-1; A B-05; R §3 | A7-1 | Bloq. | **CORRIGIDO** (verificado na 2ª re-auditoria) — registro da época: análise `4125173`; N pendente | 1 | P-13, P-14 |
| B-06 | Família de múltiplas tentativas não é única (m, 2m, F-R1-1–F-R1-7) | D FAM-1; A B-06; R §3.5/§3.7 | FAM-1, E8, F-R1-1–F-R1-7 | Bloq. | **CORRIGIDO** (verificado na 2ª re-auditoria) — registro da época: análise `4125173`; livro-razão U17 pendente | 1 | P-15, P-16, P-24 |
| B-07 | Reprovação disjuntiva R1–R4 não existe em código | D SEL-2; A B-07 | SEL-2 | Bloq. | **CORRIGIDO** (verificado na 2ª re-auditoria) — registro da época: análise `4125173`; `check_criteria_forward` pendente | 1 | P-18, P-19, P-27 |
| B-08 | Gates do Luffy sem efeito; Fase 4 bloqueada por gate morto | D G-LUFFY; A B-08 | G-LUFFY | Bloq. | **CORRIGIDO** (verificado na 2ª re-auditoria) — registro da época: substituição documental `4955b58`; depende de P-01 | 1 | P-01 |
| B-09 | Fase 4 sem base no repositório | D F4-BASE; A B-09 | F4-BASE | Bloq. | **CORRIGIDO** (verificado na 2ª re-auditoria) — registro da época: desenho `4298274`; criação pendente | 1 | P-02, P-06–P-10 |
| B-11 | `-0.0` e `np.timedelta64` quebram a cadeia de hashes | D N1, N2; A B-11 | N1, N2 | Bloq. | **CORRIGIDO** (Etapa 1; verificado na 2ª re-auditoria) — `10c2516` (+8 testes) | 1 | — |
| B-12 | Não existe mecanismo de correção para aprendizados (B5 sem remediação) | A B-12; D §5 | faceta de B5 (S1-24, SEC5-01) | Bloq. | **CORRIGIDO** (verificado na 2ª re-auditoria) — registro da época: mecanismo = pacote de erratas executado `8abc76f`; falta o mecanismo genérico (`correct_learning` / correção de aprendizados futuros) | 1 | P-03, P-04 |
| I13 | `bootstrap_eval` engole qualquer `ValueError` em `None`, sem motivo | D I13; A I-02 | I13 | Imp. | **CORRIGIDO** (Etapa 1; verificado na 2ª re-auditoria) — `d353461`: `bootstrap_eval_detailed` com causas tipadas (`adapters.py:247-303`); `lab.py:425` usa `bootstrap_eval`, que delega e levanta erro de entrada | 1 | P-04 (critério substituto) |
| I15 | `_global_confidence` converte `None` em 0 (`or 0`) | D I15; A I-02 | I15 | Imp. | **CORRIGIDO** (Etapa 1; verificado na 2ª re-auditoria) — `d353461` (sem `or 0` em `engine.py`) | 1 | — |
| PF-None | PF `None` = "com evidência de vantagem" | D PF-None; A I-01 | PF-None | Imp. | **CORRIGIDO** (Etapa 1; verificado na 2ª re-auditoria) — `d353461`: `_verdict` exige IC positivo + R1 corrigido < 0,05; PF `None` sozinho nunca é vantagem | 1 | P-19 (tratamento de `inf`/`None`) |
| EVO-1 | Evolução propõe a partir de "sem evidência" | D EVO-1; A I-34 | EVO-1 | Bloq. | **CORRIGIDO** (Etapa 1; verificado na 2ª re-auditoria) — `09b2b02` (filtro exige evidência positiva); **ressalva:** o gate pós-erratas NÃO passou — ver EVO-ERRATA | 1 | — |
| EVO-ERRATA | Evolução sem consciência de errata: ainda propõe a partir dos originais seq 4 e 5, já corrigidos | F1 `FASE3_ETAPA1_B5_ERRATAS_EXECUCAO.md` §5–§6 | NOVO (descoberto na execução, 11/12/2026) — não está nos 63, na auditoria nem em E1–E17 | Imp. | **CORRIGIDO** (verificado na 2ª re-auditoria) — registro da época: correção de código pendente (pular aprendizados com errata `errata_de:` correspondente); até lá, `propose_from_learnings` gera 2 propostas sem fundamento | 1 | — (decisão de desenho pendente) |

### Wave 2 — Importantes (50 linhas) — 50/50 CORRIGIDO

| ID | Título curto | Fonte(s) | Corresponde a | Sev. | Status | Onda | P-xx |
|---|---|---|---|---|---|---|---|
| PF-3 | PF com 3 semânticas divergentes (`inf` / `None` / `inf`) | D PF-3; A I-01 | PF-3 | Imp. | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 2 | P-19 |
| SEL-PF | PF de regime do seletor ≠ PF do regime do motor (1,28 vs 1,12) | D SEL-PF; A I-01 | SEL-PF | Imp. | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 2 | P-19 |
| I14 | Monitor e relatórios não explicam os `null`s de bootstrap | D I14; A I-02 | I14 | Imp. | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 2 | P-32 |
| EVO-2 | Evolução sem checagem de amostra por regime nem IC | D EVO-2; A I-34 | EVO-2 | Imp. | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 2 | P-33 (parcial) |
| I-19 | Testes de regressão exigidos pelo plano (B5/FAM-1/M13/BORDA) não existem | D M13, BORDA; A I-19 | M13, BORDA | Imp. | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 2 | — |
| I-22 | Atestação da âncora desatualizada; "âncora externa" é espelho local | D D2/I7, M10; A I-22 | D2/I7, M10 | Imp. | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 2 | P-43 |
| I-03 | Snapshot sem avaliação inventa `max_drawdown=0.0` | D MON-1; A I-03 | MON-1 | Imp. (menor no D) | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 2 | P-45 (parcial) |
| I-06 | Mesma lógica copiada em 3+ lugares; legados vivos | D DUP; A I-06 | DUP | Imp. | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 2 | P-50 |
| I-07 | Código morto e placeholders (`data/stooq.py` etc.) | D MORTO; A I-07 | MORTO | Imp. | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 2 | — |
| I-09 | `risk/` órfão do núcleo, sem dono nem ativação | A I-09; D §6 | extra (S1-14, SEC5-09; "D6" = D §6, ver §5.5) | Imp. | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 2 | — |
| I-10 | `r1_eval` sem `try` em `lab.py`; falha no R1 aborta o experimento | A I-10 | extra (S1-15; nuance de I13) | Imp. | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 2 | P-13 (associada) |
| I-13 | RELATORIO_FASE3 omite o B5 e diverge do banco em um número | A I-13; R D-32 | extra (D-32) | Imp. | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 2 | P-51(a) |
| I-14 | RESPOSTA cita B5 como "plano §3.1" em 8 ocorrências; critério está na §3.3 | A I-14; R §2.3 | extra | Imp. | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 2 | P-04 (parcial) |
| I-15 | RESPOSTA:988 — distribuição de n lista 26 valores somando 781; banco tem 25 somando 779 | A I-15; R D-R3-2 | extra (D-R3-2) | Imp. | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 2 | P-51(c) |
| I-16 | RESPOSTA:1130 contém `[truncated 6019 chars]` — seção cortada | A I-16; R D-R3-1 | extra (D-R3-1) | Imp. | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 2 | P-51(c) |
| I-17 | RESPOSTA contradiz a si mesma: 11 vs 17 ocorrências §6.1/§6.2 | A I-17; R X6/D3 | extra (X6/D3) | Imp. | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 2 | P-05 |
| I-20 | Volume zero real entra no backtest sem registro | D Q1; A I-20 | Q1 | Imp. | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 2 | P-39, P-41 |
| I-21 | `data_manifest` não persistido; base de proventos fora do banco | D T1; A I-21 | T1 | Imp. | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 2 | — |
| I-24 | `verify_integrity` dá `ok` com mismatches recuperáveis | D VERIF-OK; A I-24 | VERIF-OK (+NOVO-1) | Imp. (menor no D) | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 2 | — |
| I-25 | Governança de experimentos declarada, não imposta na gravação | D G1; A I-25 | G1 | Imp. | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 2 | P-11 |
| I-26 | Nunca houve backup nem restore real (A3/A4) | A I-26; D §6 | extra (A3/A4) | Imp. | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 2 | — |
| I-30 | EXP-1 original não tem hipótese pré-registrada no banco | A I-30 | extra (S3-05) | Imp. | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 2 | — |
| I-40 | Linha de regime herda IC/R1/WF globais | D SEL-MIX; A I-40 | SEL-MIX | Imp. | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 2 | P-33 |
| I-41 | Ordenação em `recommend` só segura por invariante implícita | D M12; A I-41 | M12 | Imp. | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 2 | — |
| I-42 | Hipótese nula do binomial (50%) metodologicamente inadequada | D BIN-1; A I-42 | BIN-1 | Imp. | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 2 | P-26 |
| I-43 | Aritmética do WF errada p/ B3/FIIs + perda metodológica dos blocos | D WF-1; A I-43 | WF-1 | Imp. | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 2 | P-19 |
| I-44 | Aprendizados globais com 2 trades; `learn()` sem mínimo global | D SAMP-1; A I-44 | SAMP-1 | Imp. | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 2 | P-28–P-31, P-35–P-37 |
| I-45 | Sensibilidade a custos (A6) só existe no desenho | D COST-1; A I-45 | COST-1 | Imp. | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 2 | P-20, P-27 |
| I-46 | Fallback troca timeframe silenciosamente | D Q2; A I-46 | Q2 | Imp. | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 2 | — |
| I-47 | Dependências sem pin nem lock | D DEP; A I-47 | DEP (+NOVO-3: versões reais `numpy==1.26.4`/`pandas==2.1.4`, não 2.5.5/3.1.2) | Imp. | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 2 | — |
| I-48 | Testes fracos ou ausentes por módulo | D TEST-FRACO; A I-48 | TEST-FRACO | Imp. | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 2 | — |
| I-49 | `fetch_all` em toda chamada + gargalo em `record_contexts` (8,3 s) | D PERF; A I-49 | PERF | Imp. | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 2 | — |
| I-50 | `verify_integrity` O(n), sem índices além de PK/`seq` | D IDX; A I-50 | IDX | Imp. | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 2 | — |
| I-51 | Funções longas / god class | D GOD; A I-51 | GOD | Imp. | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 2 | — |
| I-52 | WF das 1d (250/125) é override só de script, invisível ao lab | R E2; A I-52 | E2 | Imp. | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 2 | P-22 |
| I-53 | SEL-1 opção B: arredondamento não decidido; fração não-monotônica | R E3; A I-53 | E3 (+NOVO-4: `ceil` só na resposta da Debi) | Imp. | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 2 | P-17 |
| I-54 | 4 janelas exigem n ≥ 1.000 linhas; 1d B3 no limite | R E4; A I-54 | E4 | Imp. | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 2 | P-17, P-22 |
| I-55 | A6 (custos ×1,5) aplicado literalmente a B3 triplica a taxa | R E5; A I-55 | E5 | Imp. | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 2 | P-19, P-20 |
| I-56 | A11 autocontraditória (conjuntivo com válvula de escape) | R E6; A I-56 | E6 | Imp. | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 2 | P-19 |
| I-57 | R3 omite `n_months`; R4 não define blocos "sem avaliação" | R E7; A I-57 | E7 | Imp. | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 2 | P-19 |
| I-59 | Plano ordena SEL-2 antes de COST-1; DH-F4.5 no gate errado | R E10; A I-59 | E10 | Imp. | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 2 | P-27 |
| I-60 | Seletor não lê `r1_n_sims`; sem gate de atomicidade | R E11; A I-60 | E11 (+NOVO-5: `r1_n_sims` já persistido) | Imp. | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 2 | P-23 |
| I-61 | Holm só existe em scripts; nunca sobre R1 nem 2m | R E13; A I-61 | E13, F-R1-3 | Imp. | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 2 | P-25 |
| I-62 | Testes do seletor não distinguem `== 6` de `>= 6` | R E14; A I-62 | E14 | Imp. | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 2 | P-17 |
| I-63 | Testes do coletor não veem Q2 | R E15; A I-63 | E15 | Imp. | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 2 | — |
| I-64 | Teste de regressão do lab só cobre BTC 1h; WF 1d sem oráculo | R E16; A I-64 | E16 | Imp. | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 2 | P-22, P-38 |
| I-65 | A10: benchmark líquido vs B&H bruto não declarado na tabela decisória | R E17; A I-65 | E17 | Imp. | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 2 | P-19 |
| I-66 | A4 (efeito mínimo 0,2%/trade) não implementado em código | A I-66; R §6.4 | extra (A4) | Imp. | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 2 | P-19, P-29 |
| I-68 | Documentos desatualizados que contradizem o código | D DOCS; A I-68 | DOCS | Imp. | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 2 | P-05, P-51(a) |
| E9 | A2 aceita 12 meses esparsos; cobertura prometida não garantida | R E9; A I-58 | E9 (com NMONTHS, ver Wave 3) | Imp. | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 2 | P-19 |

### Wave 3 — Menores (18 linhas) — 18/18 CORRIGIDO

| ID | Título curto | Fonte(s) | Corresponde a | Sev. | Status | Onda | P-xx |
|---|---|---|---|---|---|---|---|
| PF-inf | PF `inf` passa no critério 2 | D PF-inf; A I-01 | PF-inf | Menor | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 3 | P-19 |
| NMONTHS | `n_months`: docstring vs código ("12 meses completos" vs qualquer mês com ≥1 trade) | D NMONTHS; A I-58 | NMONTHS (com E9, ver Wave 2) | Menor | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 3 | — |
| M-01 | Convenção de contagem nunca declarada; manifesto delta sem `coverage` | D D6, M6/D8; A M-01 | D6, M6/D8 | Menor (D6 era Imp. no D) | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 3 | — |
| M-02 | Guarda A4 depende de fcntl/flock; sem fcntl devolve `True` | D FLOCK; A M-02 | FLOCK | Menor | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 3 | — |
| M-10 | Motivo do critério 1 não distingue "bootstrap ausente" de "IC ≤ 0" | D M11; A M-10 | M11 | Menor (Imp. no D) | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 3 | — |
| M-13 | Manifesto duplicado, sem `publication_commit` | D M4; A M-13 | M4 | Menor | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 3 | P-43 (parcial) |
| M-14 | `clear_read_only` sem registro no banco | D CLEAR-RO; A M-14 | CLEAR-RO | Menor | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 3 | — |
| M-15 | Token Brapi via env em query string | D TOKEN-QS; A M-15 | TOKEN-QS | Menor | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 3 | — |
| M-16 | `set` não congelado em `_freeze_value` | D SET-FREEZE; A M-16 | SET-FREEZE | Menor | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 3 | — |
| M-17 | Imports não usados | D UNUSED-IMPORTS; A M-17 | UNUSED-IMPORTS | Menor | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 3 | — |
| M-18 | Caminhos absolutos no código | D ABS-PATH; A M-18 | ABS-PATH | Menor | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 3 | — |
| M-19 | `.gitignore` não cobre `evidencias/`, `*.sqlite` fora de `storage/`, `*.log` | D GITIGNORE; A M-19 | GITIGNORE | Menor | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 3 | P-07 (parcial) |
| M-20 | `learning/engine.py` não usa `FrozenDict` | D NO-FROZENDICT; A M-20 | NO-FROZENDICT | Menor | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 3 | — |
| M-21 | Scripts one-shot/demo commitados | D ONE-SHOT; A M-21 | ONE-SHOT | Menor | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 3 | P-38 (parcial) |
| M-22 | Testes concorrentes dependem de `time.sleep` | D SLEEPS; A M-22 | SLEEPS | Menor | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 3 | — |
| M-23 | Docstring do R1 não diz "unilateral" | D R1-DOC; A M-23 | R1-DOC | Menor | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 3 | — |
| M-26 | `win_rate_ci` (Wilson) existe mas nunca é lido por seletor/motor | A M-26 | extra (S4-17) | Menor | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 3 | — |
| M-27 | Calmar mistura MTM com liquidação (efeito medido ~0,15%) | A M-27 | extra (S4-17) | Menor | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 3 | — |

### Wave 4 — Novos da auditoria (36 linhas) — 34 CORRIGIDO + I-33 em código + I-38 fora de escopo

| ID | Título curto | Fonte(s) | Corresponde a | Sev. | Status | Onda | P-xx |
|---|---|---|---|---|---|---|---|
| B-10 | Restore verifica o backup DEPOIS de copiá-lo sobre o banco vivo | A B-10 | NOVO | Bloq. | **CORRIGIDO** (verificado na 2ª re-auditoria) — **tensão de esquema, ver §5.6**: é o único bloqueador novo; por severidade pertenceria à Wave 1 | 4 | — |
| I-04 | Docstrings de pacote falsas/desatualizadas | A I-04 | NOVO | Imp. | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 4 | — |
| I-05 | `periods_per_year_for` com universo hardcoded; rejeita extensões (ETH 1h, M1) | A I-05 | NOVO | Imp. | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 4 | — |
| I-08 | `dashboard/` continua sem painel visual | A I-08 | NOVO | Imp. | **CORRIGIDO** (verificado na 2ª re-auditoria) — painel construído fora da Fase 3 (Central de Controle Visual, commit `4af852c`: `dashboard/app.py` + 7 páginas, base desta branch); a auditoria foi feita em HEAD `104bc33`, anterior ao painel | 4 | — |
| I-11 | `reports/` usado por um único chamador e sem teste próprio | A I-11 | NOVO | Imp. | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 4 | — |
| I-12 | README desatualizado em números, estrutura e objetivo | A I-12 | NOVO | Imp. | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 4 | — |
| I-18 | Documentos de auditoria e propostas não estão versionados (untracked) | A I-18 | NOVO | Imp. | **CORRIGIDO** (verificado na 2ª re-auditoria) — commitados em `4af852c` (87 arquivos em `docs/` versionados, incl. auditoria, revisão e propostas V2.x); restam untracked só `docs/DIAGNOSTICO_FMP_MCP.md` (fora do escopo da auditoria) e arquivos do painel | 4 | — |
| I-23 | Manifestos de histórico sem hash de arquivo; carga não verifica o CSV | A I-23 | NOVO | Imp. | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 4 | — |
| I-27 | Relatório legado de 2 anos com `warm_up=0` diverge do relatório do lab; MACD muda de sinal | A I-27 | NOVO | Imp. | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 4 | — |
| I-28 | Resultado do MACD no walk-forward depende de uma única janela (PF 134,50) | A I-28 | NOVO | Imp. | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 4 | — |
| I-29 | "MACD venceu por perder menos" é falso por trade | A I-29 | NOVO | Imp. | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 4 | — |
| I-31 | Backtest não verifica continuidade temporal (gaps) nem candles incompletos | A I-31; D GAPS | NOVO (contém GAPS, dos 63) | Imp. (GAPS era menor no D) | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 4 | — |
| I-32 | `volume_ratio` distorcido pelos próprios volumes zero (via SMA20) | A I-32 | NOVO | Imp. | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 4 | — |
| I-33 | A evolução (Nível 2) nunca executou no banco real | A I-33 | NOVO | Imp. | **CORRIGIDO EM CÓDIGO / EXECUÇÃO PENDENTE** — execução literal pendente de dados forward (D-X26; Fase 4 não autorizada); julgamento em `docs/FASE3_REAUDITORIA_FINAL_2.md` §5(f) | 4 | — |
| I-35 | Limite de drawdown do risk é neutralizado na demo (DD 58,43% com limite de 10%) | A I-35 | NOVO | Imp. | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 4 | — |
| I-36 | Hipóteses motoras paradas em `proposta` desde 08/12/2026; critérios inexequíveis | A I-36 | NOVO | Imp. | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 4 | — |
| I-37 | Monitor nunca conseguiu detectar degradação em dados reais | A I-37; D MON-2 | NOVO (contém MON-2, dos 63) | Imp. (MON-2 era menor no D) | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 4 | P-45 (parcial) |
| I-38 | Não há adaptação a regime: o sistema só registra, não adapta | A I-38 | NOVO | Imp. | **FORA DE ESCOPO DECIDIDO** — P-44/D-X4/D-X17: adaptação a regime é o upgrade U10, não defeito desta fase | 4 | — |
| I-39 | Veto a estratégia reprovada é por convenção; estado desconhecido (`None`) passa como aprovado | A I-39 | NOVO | Imp. | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 4 | — |
| I-67 | Ordem de fontes B3 invertida entre collector e history; proventos sem marcação; B&H bruto | A I-67; D PROV | NOVO (contém PROV, dos 63) | Imp. (PROV era menor no D) | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 4 | P-40 (proventos) |
| I-69 | Cobertura do bootstrap mensal nunca foi demonstrada pelo projeto | A I-69 | NOVO (parcial; hipótese testada, sem falha catastrófica demonstrada) | Imp. | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 4 | — |
| I-70 | Warm-up: comprovado onde há histórico; inexequível nas séries curtas; a prova não é portão | A I-70 | NOVO (parcial) | Imp. | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 4 | — |
| I-71 | Vazamento na fronteira do holdout via `verify_warmup` — segundo toque no holdout | A I-71 | NOVO | Imp. | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 4 | P-38 (parcial) |
| I-72 | Reprodutibilidade: ambiente sem lockfile; HEAD atual ≠ commit registrado nas avaliações | A I-72 | NOVO (parcial) | Imp. | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 4 | — |
| I-73 | Família efetiva maior que m=15: olhares exploratórios não contabilizados | A I-73 | NOVO (hipótese, não quantificada) | Imp. | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 4 | P-15, P-24 (parcial) |
| M-03 | Append-only vale contra SQL via triggers, não contra acesso ao arquivo | A M-03 | NOVO (nuance) | Menor | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 4 | — |
| M-04 | `config/settings.py` carrega a janela 11h–17h do Analisador BTC v1 | A M-04 | NOVO | Menor | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 4 | — |
| M-05 | Arquivo estranho `=0.85` na raiz do repo | A M-05 | NOVO | Menor | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 4 | — |
| M-06 | Defaults de custo zero no motor são armadilha silenciosa | A M-06 | NOVO (risco futuro; nenhum resultado afetado) | Menor | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 4 | — |
| M-07 | `donchian_period` da V2 mutável fora da biblioteca | A M-07 | NOVO | Menor | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 4 | — |
| M-08 | Caso-limite de liquidação: BUY na última linha gera trade de duração zero (0 ocorrências) | A M-08 | NOVO (0 ocorrências) | Menor | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 4 | — |
| M-09 | `warm_up_lookback` registrado (21/26) menor que o warm-up real (200/250); decorativo | A M-09 | NOVO | Menor | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 4 | — |
| M-11 | Terceiro regime (`indefinido`) nunca ocorreu em dados reais | A M-11 | NOVO | Menor | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 4 | — |
| M-12 | Limites de risco são valores arbitrários não validados | A M-12 | NOVO | Menor | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 4 | — |
| M-24 | `verify_integrity()` escreve no banco ao verificar (efeito colateral) | A M-24 | NOVO | Menor | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 4 | — |
| M-25 | Custo de N=100.000 medido 156,8 s vs 92,2 s alegados; ~290 s/rodada, não 220 s | A M-25 | NOVO (divergência de medição; não muda a recomendação) | Menor | **CORRIGIDO** — verificado na 2ª re-auditoria (`docs/FASE3_REAUDITORIA_FINAL_2.md` §1) | 4 | P-13 (contexto) |

## 3. Os 36 novos da auditoria (lista separada — Entrega 6)

1 bloqueador, 24 importantes, 11 menores. Todos na Wave 4, exceto I-08 e
I-18, já resolvidos nesta branch (ver tabela).

| ID | Título | Sev. |
|---|---|---|
| B-10 | Restore verifica o backup DEPOIS de copiá-lo sobre o banco vivo | Bloq. |
| I-04 | Docstrings de pacote falsas/desatualizadas | Imp. |
| I-05 | `periods_per_year_for` com universo hardcoded; rejeita extensões | Imp. |
| I-08 | `dashboard/` continua sem painel visual — **CORRIGIDO nesta branch (`4af852c`)** | Imp. |
| I-11 | `reports/` usado por um único chamador e sem teste próprio | Imp. |
| I-12 | README desatualizado em números, estrutura e objetivo | Imp. |
| I-18 | Documentos de auditoria e propostas não estão versionados — **CORRIGIDO nesta branch (`4af852c`)** | Imp. |
| I-23 | Manifestos de histórico sem hash; carga não verifica o CSV | Imp. |
| I-27 | Relatório legado de 2 anos com `warm_up=0`; MACD muda de sinal | Imp. |
| I-28 | WF do MACD depende de uma única janela (PF 134,50) | Imp. |
| I-29 | "MACD venceu por perder menos" é falso por trade | Imp. |
| I-31 | Backtest não verifica gaps/continuidade — contém GAPS (63) | Imp. |
| I-32 | `volume_ratio` distorcido pelos volumes zero (via SMA20) | Imp. |
| I-33 | A evolução (Nível 2) nunca executou no banco real | Imp. |
| I-35 | Limite de drawdown neutralizado na demo (DD 58,43% com limite de 10%) | Imp. |
| I-36 | Hipóteses motoras paradas em `proposta`; critérios inexequíveis | Imp. |
| I-37 | Monitor nunca detectou degradação em dados reais — contém MON-2 (63) | Imp. |
| I-38 | Não há adaptação a regime: só registra, não adapta | Imp. |
| I-39 | Veto por convenção; estado desconhecido (`None`) passa como aprovado | Imp. |
| I-67 | Ordem de fontes B3 invertida; proventos sem marcação; B&H bruto — contém PROV (63) | Imp. |
| I-69 | Cobertura do bootstrap mensal nunca demonstrada | Imp. |
| I-70 | Warm-up: comprovado onde há histórico; inexequível nas séries curtas; não é portão | Imp. |
| I-71 | Vazamento na fronteira do holdout via `verify_warmup` (segundo toque) | Imp. |
| I-72 | Reprodutibilidade: sem lockfile; HEAD ≠ commit registrado | Imp. |
| I-73 | Família efetiva maior que m=15 (hipótese) | Imp. |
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

**Os novos que mais mudam o quadro** (auditoria, Entrega 6): I-71 (segundo
toque no holdout — o holdout não é mais pristine); I-27 (dois relatórios
publicados discordam e o MACD muda de sinal); I-28 (o único "INVESTIGAR"
repousa numa janela e em 3 trades); I-33/I-37 (o ciclo de aprendizado nunca
operou de verdade); I-69 (o IC, critério que deveria substituir o B5, nunca
teve cobertura validada); B-10 (o primeiro restore real pode destruir o
banco vivo).

## 4. Reconciliação da contagem — por que não fecha em 63 + 36 + E

A fórmula de referência da tarefa é **63 + 36 + (E1–E17 não sobrepostos) =
63 + 36 + 15 = 114**, assumindo que só E9 e E12 se sobrepõem aos 63.
O inventário tem **120 linhas**. Diferença: **+6**, explicada item a item
(nenhum fechamento forçado):

| Passo | Ajuste | Acumulado |
|---|---|---|
| Fórmula de referência (63 + 36 + 15) | — | 114 |
| E não sobrepostos são **14**, não 15: **E8** também se sobrepõe — está dentro de FAM-1 (B-06), além de E9 (NMONTHS, I-58) e E12 (H1, B-02) | −1 | 113 |
| Os 63 itens ocupam **52 linhas**, não 63: 8 fusões da auditoria (19 itens em 8 linhas) — B5+B5b (B-01), N1+N2 (B-11), PF-3+PF-inf+SEL-PF+PF-None (I-01), I13+I14+I15 (I-02), EVO-1+EVO-2 (I-34), M13+BORDA (I-19), D2/I7+M10 (I-22), D6+M6/D8 (M-01) | −11 | 102 |
| 4 fusões desfeitas neste inventário (ver §5.1): I-01 → 4 linhas, I-02 → 3, I-34 → 2, I-58 → 2 | +7 | 109 |
| 3 das 36 linhas "novas" já estavam contadas entre as 52 linhas dos 63: I-31 (GAPS), I-37 (MON-2), I-67 (PROV) | −3 | 106 |
| **13 linhas "conhecidas" da auditoria que não pertencem nem aos 63 nem a E1–E17** (ver §5.4): B-12, I-09, I-10, I-13, I-14, I-15, I-16, I-17, I-26, I-30, I-66, M-26, M-27 | +13 | 119 |
| **EVO-ERRATA**: defeito novo descoberto na execução das erratas B5 (11/12/2026), fora de todas as fontes anteriores | +1 | **120** |

Checagem cruzada: 112 linhas da auditoria + 7 desdobramentos + 1
EVO-ERRATA = 120. ✓

## 5. Ambiguidade de dedup resolvidas com julgamento (registradas)

### 5.1 Fusões da auditoria desfeitas (4)

A auditoria funde itens distintos numa linha de apresentação. Desfiz as 4
fusões em que os itens têm **status, severidade ou onda diferentes** — uma
linha única não poderia carregar dois status:

- **I-01 → PF-3, PF-inf, SEL-PF, PF-None.** PF-None está corrigido (via
  `_verdict`, `d353461`); PF-3 e SEL-PF são importantes (Wave 2); PF-inf é
  menor (Wave 3). Quatro defeitos distintos, quatro correções distintas.
- **I-02 → I13, I14, I15.** I13 e I15 estão corrigidos (`d353461`); I14
  (monitor sem seção de bootstrap) não está e depende de decisão (P-32).
- **I-34 → EVO-1, EVO-2.** EVO-1 corrigido (`09b2b02`, bloqueador, Wave 1);
  EVO-2 pendente (importante, Wave 2).
- **I-58 → NMONTHS, E9.** NMONTHS é docstring vs código (menor, Wave 3);
  E9 é o portão de cobertura A2 (importante, Wave 2, decisão P-19).

### 5.2 Fusões da auditoria mantidas (7)

Mantidas porque os itens compartilham status, onda e correção:

- **B-01 (B5+B5b):** mesmo commit de código (`d353461`) e mesmo pacote de
  remediação (`8abc76f`); ambos CORRIGIDOS.
- **B-11 (N1+N2):** mesmo commit (`10c2516`), ambos CORRIGIDOS.
- **I-19 (M13+BORDA):** mesma natureza (testes de regressão ausentes),
  mesma onda.
- **I-22 (D2/I7+M10):** mesma correção (atestação da âncora + nome correto).
- **M-01 (D6+M6/D8):** mesma correção (`CONVENCOES_CONTAGEM.md`, parte da
  F4-BASE).
- **B-02 (H1+E12):** mesmo trabalho (fechamento do holdout, Wave 1).
- **B-06 (FAM-1+E8+F-R1-1–F-R1-7):** E8 e F-R1-1–F-R1-7 são facetas da
  correção da família (livro-razão U17, regra R-FAM); nenhum vira linha
  própria.

### 5.3 "E1 dentro dos 63" — não é

A tarefa citava como exemplo "E1 era bloqueador técnico da fase B". E1
**não** é um dos 63: ele vem da revisão integrada (§6.2), onde é classificado
como "bloqueador técnico da Etapa 4 / fase B". A frase descreve a
classificação, não a pertinência aos 63. E1 está neste inventário como linha
própria (B-03) e já está CORRIGIDO (`c1843be`).

### 5.4 As 13 linhas "extras" (conhecidas, mas fora dos 63 e de E1–E17)

A auditoria as classifica como "conhecidas" porque já existiam em outros
documentos — mas nenhuma é um dos 63 nem um E. Incluídas como linhas
próprias porque são defeitos reais com correção própria:

| Linha | Proveniência |
|---|---|
| B-12 | Diagnóstico §5 ("nenhuma errata existe") + S5 SEC5-01 — faceta de B5 sem id próprio nos 63 |
| I-09 | Diagnóstico §6 (`risk/` isolado, sem ativação) + S1-14/SEC5-09 |
| I-10 | S1-15 — nuance de I13 (o contraste "r1_eval propaga o erro" virou defeito próprio) |
| I-13 | Revisão D-32 (RELATORIO_FASE3 §5.3, MACD ETH 1d 1/3) |
| I-14 | Revisão §2.3 (critério B5 na §3.3, não §3.1) |
| I-15 | Revisão D-R3-2 (distribuição de n) |
| I-16 | Revisão D-R3-1 (seção cortada) |
| I-17 | Revisão X6/D3 (11 vs 17 ocorrências) |
| I-26 | Diagnóstico §6 (A3/A4: backup/restore confirmados no código, nunca exercidos) |
| I-30 | S3-05 (EXP-1 sem hipótese pré-registrada) |
| I-66 | Revisão §6.4 (A4 não implementado) |
| M-26, M-27 | S4-17 (`win_rate_ci` não lido; Calmar MTM vs liquidação) |

### 5.5 I-09: o "(D6)" da auditoria

A etiqueta "(D6)" em I-09 não corresponde a nenhum D-06 da revisão (o D-06
da revisão é "N do R1"). A leitura adotada: **D §6** — o diagnóstico §6
registra o `risk/` isolado e sem ativação como "verificado e correto"; a
auditoria reenquadra o mesmo fato como defeito (órfão, sem dono). Referência
não totalmente resolvida; registrada como interpretação.

### 5.6 B-10 na Wave 4, apesar de bloqueador

O esquema de ondas da tarefa põe todos os novos da auditoria na Wave 4.
B-10 (restore destrutivo) é bloqueador — por severidade, pertenceria à
Wave 1. Mantido na Wave 4 por fidelidade ao esquema, com a tensão registrada:
**recomenda-se puxá-lo para a Wave 1** (decisão do coordenador/Kauã; não
decidida aqui).

### 5.7 I-31, I-37 e I-67 na Wave 4, apesar de conterem itens dos 63

As três linhas são "novas" pela auditoria, mas contêm GAPS, MON-2 e PROV
(dos 63). Mantidas na Wave 4 seguindo a classificação da auditoria; o item
dos 63 está registrado na coluna "Corresponde a" de cada uma.

### 5.8 NOVO-1–NOVO-6 (auditoria §6.10) não viram linhas

São nuances integradas a linhas existentes: NOVO-1 → I-24, NOVO-2 → M-25,
NOVO-3 → I-47, NOVO-4 → I-53, NOVO-5 → I-60, NOVO-6 → M-24. Nenhum é um
defeito independente.

### 5.9 Severidades divergentes (auditoria vs diagnóstico)

Adotada a severidade consolidada da auditoria. Divergências: MON-1
(menor → importante, I-03), M11 (importante → menor, M-10), VERIF-OK
(menor → importante, I-24), M10 (menor → importante, dentro de I-22),
GAPS (menor → importante, dentro de I-31), PROV (menor → importante,
dentro de I-67), D6 (importante → menor, dentro de M-01).

### 5.10 I-08 e I-18 resolvidos nesta branch

A auditoria foi feita em HEAD `104bc33`, onde `dashboard/` só tinha
`__init__.py` e os docs estavam untracked. A base desta branch (`4af852c`)
trouxe o painel (Central de Controle Visual) e commitou os docs. Marcar
I-08/I-18 como "A CORRIGIR na Wave 4" seria falso; estão CORRIGIDOS, com a
ressalva registrada na tabela.

### 5.11 Imprecisão da auditoria §2.1 (registrada, não corrigida aqui)

Os cabeçalhos da §2.1 dizem "Importantes (68)" e "Menores (25)", mas as
tabelas vão até I-73 e M-27 (12+73+27=112). O total 112 está certo; os
cabeçalhos estão desatualizados (a própria verificação da Debi já havia
apontado a linha 65 desatualizada).

## 6. Notas e pendências fora da tabela

- **Falha pré-existente da suíte (`test_structure` × `streamlit`) — sem
  linha.** A regressão final da Etapa 1 (`ecc2572`) termina com 1 falha:
  `test_structure` rejeita `streamlit`/`plotly` no `requirements.txt`
  (adicionados pelo painel, `4af852c`). Não é um dos 63, nem dos 36, nem
  E1–E17 — por isso não virou linha. Decidida por **D-X1** (admitir
  `streamlit`/`plotly` como dependências do painel). Registrado aqui para
  não se perder.
- **Trabalho não commitado na branch ao concluir este inventário.**
  `git status` mostra modificações não commitadas em `core/`, `learning/`,
  `strategies/` e `tests/` (família, sensibilidade a custos, PF — trabalho
  da Wave 1 em curso pelo coordenador) e arquivos novos
  (`learning/sensitivity.py`, `tests/test_learning_family.py`,
  `test_learning_sensitivity.py`, `test_pf_semantica.py`). Nenhum deles foi
  verificado aqui; os status acima refletem **apenas o estado commitado**.
  Este inventário não toca nesses arquivos e o commit desta tarefa inclui
  **só** `docs/FASE3_INVENTARIO_CONSOLIDADO.md`.
- **HEAD moveu durante o trabalho:** de `176f836` (decisões P-01–P-52) para
  `8abc76f` (execução das 14 erratas B5). O status de B-01 reflete o HEAD
  final.
- **Upgrades U01–U20 não estão neste inventário.** Não são defeitos; todos
  seguem não iniciados (auditoria §6.9). As partes atadas a correções
  (U17→FAM-1, U03→COST-1, U04→SEL-MIX, U12→PERF) aparecem via decisões P.
- **Limites respeitados:** holdout (`storage/history_4y/`) nunca lido;
  banco só consultado via documentos (nenhuma escrita; a única escrita no
  banco real no período foi a execução das erratas, por outra tarefa,
  commit `8abc76f`); nenhum código alterado por esta tarefa.
