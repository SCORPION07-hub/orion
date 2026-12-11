# Resposta à revisão da Etapa 3 pelo Atlas — os 5 itens da §15

> **RASCUNHO — preparação, NÃO AUTORIZA EXECUÇÃO.** Documento de resposta ao
> documento do Atlas "DECISÕES TÉCNICAS DO ATLAS — Revisão da Etapa 3 — Proposta
> para aprovação" (09/12/2026, status PROPOSTA — NÃO AUTORIZA EXECUÇÃO).
> Contém os 5 itens que a §15 do documento do Atlas exige antes de qualquer
> implementação: (1) as 14 erratas B5, (2) os cálculos R1/A7 com N=10.000,
> (3) a calibração de SAMP-1, (4) os impactos sobre avaliações históricas e
> (5) os conflitos com o plano original. **Nada aqui foi implementado:** nenhum
> código, teste ou dado foi alterado para escrevê-lo, nenhum commit foi feito, o
> banco real não foi escrito e o holdout não foi aberto. Cálculos em `/tmp`
> (recomputação R1) e leituras do banco real somente em `mode=ro`.
>
> **Base:** `docs/DIAGNOSTICO_ATUALIZACAO_ORION.md` (commit `4471584`),
> `docs/PLANO_ATUALIZACAO_ORION.md` (commit `eb128c9`),
> `docs/FASE4_ARQUITETURA_TECNICA.md`, `docs/RELATORIO_FASE3.md`.
> **Texto integral do documento do Atlas:** conferido a partir da mensagem
> repassada por Kauã em 09/12/2026 — as 12 decisões conferem com o texto
> integral. Se houver versão diferente no ChatGPT, re-conferir antes do envio.
>
> **Nenhuma decisão humana é tomada neste documento.** Onde o Atlas deixou algo
> em aberto, o item fica marcado como "aguarda aprovação de Kauã/Atlas".
> Recomendações são marcadas como RECOMENDAÇÃO, não decisão.

## Resumo executivo — os 5 itens em uma linha cada

| # | Item da §15 do Atlas | Veredito |
|---|---|---|
| 1 | 14 erratas B5 | 14 erratas redigidas (E-B5-01 a E-B5-14), texto canônico proposto; 2 hipóteses motoras propostas para **revisão** (não revogação). Texto só vale após aprovação. |
| 2 | R1/A7 com N=10.000 | **A7 volta a ser satisfazível nos dois marcos com m=15** (mínimo corrigido 0,0030 < 0,01 e < 0,04). **Nenhum R1 histórico muda de conclusão** (recomputação real das 15 avaliações; todos os corrigidos = 1,0). Resta limitação de resolução no limiar (k ≤ 2) — proposta P1 (N=100.000) ou P2 (documentar). |
| 3 | Calibração SAMP-1 | Sensibilidade dos pisos 0/5/10/15/20/30; 4 classes definidas sem sobreposição; **piso 10 RECOMENDADO** (9/15 globais; primeiro n em que significância corrigida é matematicamente possível). Recomendação, não decisão. |
| 4 | Impactos históricos | **Nenhum veredito histórico muda; nenhum número histórico muda.** Só registros novos append-only (14 erratas + relatórios) e reinterpretações documentadas. |
| 5 | Conflitos plano × Atlas | **1 conflito real parcial (I14)**, 1 sequenciamento (SAMP-1), 10 sem conflito. |

## Correções e achados do coordenador na montagem

1. **Errata B5 — vínculo da correção (X5):** o rascunho das erratas e o critério
   do plano §3.3 exigiam `correction_of` preenchido nos registros de correção —
   mas `learnings` **não tem essa coluna** (esquema conferido). O vínculo deve ir
   em `evidence_refs_json` (marcador `errata_de:<learning_id>`) e/ou no
   `AnalysisReport`. Corrigido no fecho da §1; a prova de execução deve ser
   ajustada antes do script one-shot.
2. **Divergência relatório × banco (WF):** `RELATORIO_FASE3.md` §5.3 diz MACD ETH
   1d WF **2/3**; o banco diz **1/3**. Não muda nenhum veredito; a registrar e
   corrigir como correção de documento/dado derivado, sem tocar na avaliação.
3. **Referências §6.1/§6.2 no plano (X6):** 17 ocorrências no plano apontam para
   seções sem esse número — conferido por grep pela Debi na revisão. As da série A
   (ex.: "§6.2 A1") devem apontar para §10.2; as da série "nº N" (ex.: "§6.1 nº 7")
   apontam para a **§10.1** (mesmo número, conteúdo casa item a item – ver revisão
   §2.4). [Correção Wave 2a, 10/12/2026 (I-17/X6): o texto anterior sugeria a lista
   R1–R7 no início da §6, que tem só 7 itens – mas as referências citam nº 8, 9, 10,
   11, 12 e 16, para os quais não existe R8–R16.] Corrigir a numeração ou as
   referências em revisão documental do plano.
4. **Recomputação R1 re-executada pelo coordenador:** o script de recomputação
   foi rodado novamente e reproduziu os mesmos 15 p-valores (só os tempos
   diferiram). O JSON original foi restaurado.

## O que fica aguardando aprovação de Kauã/Atlas (depois deste documento)

- O texto integral das 14 erratas (E-B5-01 a E-B5-14) e a escolha revisão vs.
  revogação das 2 hipóteses motoras.
- N=10.000 (com a limitação k ≤ 2 documentada) ou N=100.000 (P1); e a
  recalibração antes do congelamento.
- O valor final do piso SAMP-1 (recomendação: 10) e o efeito mínimo A4.
- A autorização para iniciar a Fase 4 (o documento do Atlas é PROPOSTA e não
  autoriza execução) — sem ela, o gate de entrada da fase A não passa.

---

# 1. As 14 erratas B5 (texto canônico proposto)


**Status: RASCUNHO — PROPOSTA, NÃO APROVADA.** Trabalho de preparação, não de implementação.
Nada foi alterado para escrevê-lo: nenhum código, teste, dado ou banco foi modificado, nenhum
commit foi feito, o holdout não foi aberto, nenhum script de errata foi executado.

**Decisão do Atlas (09/12/2026, status PROPOSTA — NÃO AUTORIZA EXECUÇÃO):** correção B5 aprovada
condicionada ao texto canônico; 14 erratas individuais para revisão antes de qualquer script
one-shot; preservar os 14 registros originais; criar 14 erratas append-only; revogar as
alegações de vantagem sem evidência; revisar as 2 hipóteses motoras derivadas de evidência
comprometida; não apagar nada.

**Este texto só vale após aprovação de Kauã/Atlas.** Até lá, nenhum aprendizado muda de estado,
nenhuma hipótese muda de texto e nenhuma citação dos 14 aprendizados como evidência passa a ser
válida. A aprovação do texto é a decisão humana DH-§8 nº 2 / F4-§9.5 nº 12 (pré-aprovar o texto
canônico das 14 erratas).

**Fontes e verificação.** Valores copiados de `docs/DIAGNOSTICO_ATUALIZACAO_ORION.md` §5 (tabela
verificada no banco) e `docs/PLANO_ATUALIZACAO_ORION.md` Apêndice A e §3.3 (B5, B5b).
Conferência adicional feita neste trabalho, banco real somente em `mode=ro`: os 14 statements
originais foram lidos literalmente da tabela `learnings` e reproduzidos entre aspas abaixo sem
alteração; os valores de bootstrap (`ci_low`, `n_months`) e R1 p foram conferidos na tabela
`evaluations`; os `learning_id`s e as avaliações de origem (`evidence_refs_json`) foram
conferidos linha a linha. **Nenhum valor divergiu da tabela do diagnóstico §5.**
Repositório: `~/workspace/orion`, HEAD `eb128c9`. Data deste rascunho: 09/12/2026.

## Convenções usadas nas 14 erratas

- **Subclasse A (bootstrap `None` — ausência de IC):** seq 12, 16, 23, 25, 26, 28. O bootstrap
  é `None` porque os trades cobrem menos de 12 meses (`MIN_MONTHS`); os meses foram
  recalculados a partir de `trades.entry_time` no diagnóstico §5. Não existe intervalo de
  confiança — nem positivo, nem negativo. Veredicto correto: **"sem evidência de vantagem —
  sem intervalo de confiança"** (vocabulário fechado do plano §3.3, item 1(d): `"sem intervalo
  de confiança"`).
- **Subclasse B (IC negativo):** seq 4, 5, 6, 10, 11, 13, 14, 15. Existe IC 90% do bootstrap e
  o limite inferior (`ci_low`) é negativo: o intervalo inclui zero e valores negativos, o que
  contradiz diretamente a afirmação de vantagem. Veredicto correto: **"sem evidência de
  vantagem"** — o IC 90% inclui zero/negativo.
- **Agravante comum aos 14:** R1 p (bruto) > 0,05 em todos os 14 (0,15–0,78). O veredicto
  original ignorou o bootstrap **e** o R1. R1 p corrigido (Bonferroni, fórmula do diagnóstico
  §6: `min(1, p·2·family_m)`, com `family_m = 14`): **1,0 em todos os 14** (qualquer p bruto
  ≥ 0,04 já corrige para 1,0 com m = 14). O valor corrigido é cálculo derivado da fórmula
  declarada, não valor armazenado — por isso vem marcado como "corrigido (derivado)".
- **Células de regime (seq 5, 6, 11, 14, 15):** não têm avaliação própria nem bootstrap próprio
  — herdam o bootstrap e o R1 p da avaliação global da mesma combinação (mesmo
  `evaluation_id` em `evidence_refs_json`; ver SEL-MIX, diagnóstico §3). O statement original
  da célula sequer cita R1 p. A errata registra o R1 p herdado e o marca como tal.
- **O que cada errata revoga:** a alegação "com evidência de vantagem" do statement original
  e qualquer derivação dela (citação do aprendizado como evidência, uso como base de hipótese
  ou de proposta de evolução, e qualquer leitura de "vantagem demonstrada" a partir de
  expectância e PF pontuais). Os números pontuais (expectância, PF, n) **não** são revogados
  como medidas descritivas do backtest de desenvolvimento — o que é revogado é a inferência
  de vantagem. O registro original é preservado intacto.
- **Causa registrada em cada errata (igual nas 14):** `learning/engine.py:153–162` (`_verdict`
  só usa expectância e PF); `:220` (`or 0` em `_global_confidence`); `learning/adapters.py:
  194–219` (`bootstrap_eval` engole `ValueError` em `None` sem motivo/`n_months`).
- **Execução prevista (não executada aqui):** um novo `LearningRecord` de correção por
  aprendizado afetado, vinculado ao original em `evidence_refs_json` (marcador `errata_de:<learning_id>`), mais um `AnalysisReport`
  consolidado citando os 14 `learning_id`s (critério objetivo do plano §3.3, item 2).

---

## Errata E-B5-01 — seq 4

- **Identificação:** seq 4 · `learning_id` `213ce6d1-66b3-4178-9093-bb01fe4197e8` ·
  macd v1.0.0 · BTC · 1h · global · confiança original: `media` · avaliação de origem
  (`evidence_refs_json`): `80a997d5-fb9f-4be5-a448-616cc201a9bc` · **Subclasse B (IC negativo)**.
- **Statement original (citado literalmente):** "macd v1.0.0 em BTC 1h (desenvolvimento): 72 trades, expectância 0,73%, PF 1,31, R1 p=0,25 — com evidência de vantagem"
- **O que estava errado:** a afirmação "com evidência de vantagem" foi emitida a partir de
  expectância 0,73% e PF 1,31 (72 trades), sem considerar o intervalo de confiança nem o R1.
  O bootstrap 90% existe e tem limite inferior **ci_low −0,0059** (24 meses; `ci_high`
  0,0214): o intervalo inclui zero e valores negativos, o que contradiz a afirmação de
  vantagem. R1 p (bruto) **0,25** > 0,05; R1 p corrigido (Bonferroni, m = 14, derivado) **1,0**.
  A confiança `media` também é indevida: `media` sem IC positivo é o default do bug
  (`_global_confidence`, `or 0`).
- **Texto de correção (canônico proposto):** "Errata B5 (errata_de
  `213ce6d1-66b3-4178-9093-bb01fe4197e8`): o aprendizado macd v1.0.0 em BTC 1h (global), 72
  trades, expectância 0,73%, PF 1,31, **não tem evidência de vantagem — sem evidência de
  vantagem**. O IC 90% do bootstrap tem limite inferior −0,0059 (24 meses) e inclui zero e
  valores negativos; R1 p = 0,25 (bruto), 1,0 corrigido (Bonferroni, m = 14). Expectância e PF
  pontuais positivos não demonstram vantagem sem intervalo de confiança positivo e sem R1
  significativo."
- **O que esta errata revoga:** a alegação "com evidência de vantagem" deste aprendizado e
  qualquer derivação dela — em particular, a premissa das 2 hipóteses motoras (MACD BTC 1h,
  `hypotheses` seq 16–17), que derivam deste aprendizado e do seq 5 (ver § "Hipóteses motoras"
  abaixo). Os valores descritivos (72 trades, expectância 0,73%, PF 1,31) permanecem como
  medidas do backtest de desenvolvimento, sem inferência de vantagem.

## Errata E-B5-02 — seq 5

- **Identificação:** seq 5 · `learning_id` `a05653f3-4cae-489c-909d-388f3bc36ae9` ·
  macd v1.0.0 · BTC · 1h · consolidacao · confiança original: `media` · avaliação de origem
  (`evidence_refs_json`): `80a997d5-fb9f-4be5-a448-616cc201a9bc` (a mesma do seq 4 — a célula
  não tem avaliação própria) · **Subclasse B (IC negativo, herdado do global)**.
- **Statement original (citado literalmente):** "macd v1.0.0 em BTC 1h (consolidacao): 55 trades, expectância 0,47%, PF 1,12 — com evidência de vantagem"
- **O que estava errado:** a afirmação "com evidência de vantagem" foi emitida a partir de
  expectância 0,47% e PF 1,12 (55 trades), sem IC próprio da célula: a célula herda o
  bootstrap global, cujo limite inferior é **ci_low −0,0059** (global, 24 meses) — negativo,
  contradizendo a afirmação. O statement sequer cita R1 p; o R1 p herdado da avaliação global
  é **0,25** (bruto), **1,0** corrigido (Bonferroni, m = 14, derivado). Agravante registrado no
  diagnóstico §3 (SEL-PF): o PF desta célula diverge entre camadas — 1,12 (motor) vs 1,28
  (seletor) — e o PF do seletor passa o corte 1,2 enquanto o do motor não passa. A confiança
  `media` é indevida pelo mesmo motivo do seq 4.
- **Texto de correção (canônico proposto):** "Errata B5 (errata_de
  `a05653f3-4cae-489c-909d-388f3bc36ae9`): o aprendizado macd v1.0.0 em BTC 1h
  (consolidacao), 55 trades, expectância 0,47%, PF 1,12, **não tem evidência de vantagem — sem
  evidência de vantagem**. A célula não tem IC próprio; o IC global herdado tem limite inferior
  −0,0059 e inclui zero e valores negativos; R1 p herdado = 0,25 (bruto), 1,0 corrigido
  (Bonferroni, m = 14). Expectância e PF pontuais positivos não demonstram vantagem sem
  intervalo de confiança positivo próprio da célula e sem R1 significativo."
- **O que esta errata revoga:** a alegação "com evidência de vantagem" deste aprendizado e
  qualquer derivação dela — em particular, a premissa da hipótese motora de consolidação
  (`hypotheses` seq 17), que deriva deste aprendizado (ver § "Hipóteses motoras" abaixo). Os
  valores descritivos (55 trades, expectância 0,47%, PF 1,12) permanecem como medidas do
  backtest de desenvolvimento, sem inferência de vantagem.

## Errata E-B5-03 — seq 6

- **Identificação:** seq 6 · `learning_id` `589a37db-4927-4ce2-8c3c-cad982ea89c9` ·
  macd v1.0.0 · BTC · 1h · tendencia · confiança original: `baixa` · avaliação de origem
  (`evidence_refs_json`): `80a997d5-fb9f-4be5-a448-616cc201a9bc` (a mesma do seq 4 — a célula
  não tem avaliação própria) · **Subclasse B (IC negativo, herdado do global)**.
- **Statement original (citado literalmente):** "macd v1.0.0 em BTC 1h (tendencia): 17 trades, expectância 1,59%, PF 2,07 — com evidência de vantagem"
- **O que estava errado:** a afirmação "com evidência de vantagem" foi emitida a partir de
  expectância 1,59% e PF 2,07 com apenas 17 trades, sem IC próprio da célula: a célula herda
  o bootstrap global, cujo limite inferior é **ci_low −0,0059** (global, 24 meses) — negativo,
  contradizendo a afirmação. O statement sequer cita R1 p; o R1 p herdado da avaliação global
  é **0,25** (bruto), **1,0** corrigido (Bonferroni, m = 14, derivado). Agravante registrado no
  diagnóstico §3 (SEL-PF): o PF desta célula diverge entre camadas — 2,07 (motor) vs 2,23
  (seletor). Amostra de 17 trades não sustenta, por si só, nenhuma afirmação de vantagem.
- **Texto de correção (canônico proposto):** "Errata B5 (errata_de
  `589a37db-4927-4ce2-8c3c-cad982ea89c9`): o aprendizado macd v1.0.0 em BTC 1h (tendencia), 17
  trades, expectância 1,59%, PF 2,07, **não tem evidência de vantagem — sem evidência de
  vantagem**. A célula não tem IC próprio; o IC global herdado tem limite inferior −0,0059 e
  inclui zero e valores negativos; R1 p herdado = 0,25 (bruto), 1,0 corrigido (Bonferroni,
  m = 14). Expectância e PF pontuais positivos, com 17 trades, não demonstram vantagem sem
  intervalo de confiança positivo próprio da célula e sem R1 significativo."
- **O que esta errata revoga:** a alegação "com evidência de vantagem" deste aprendizado e
  qualquer derivação dela. Os valores descritivos (17 trades, expectância 1,59%, PF 2,07)
  permanecem como medidas do backtest de desenvolvimento, sem inferência de vantagem.

## Errata E-B5-04 — seq 10

- **Identificação:** seq 10 · `learning_id` `14801a34-9480-4a97-9f57-6b2025b6dbea` ·
  trend_rsi v1.0.0 · BTC · 1d · global · confiança original: `baixa` · avaliação de origem
  (`evidence_refs_json`): `01640ba5-b9ce-47ac-b7cd-73b71d5e4a1f` · **Subclasse B (IC negativo)**.
- **Statement original (citado literalmente):** "trend_rsi v1.0.0 em BTC 1d (desenvolvimento): 16 trades, expectância 5,80%, PF 2,05, R1 p=0,15 — com evidência de vantagem"
- **O que estava errado:** a afirmação "com evidência de vantagem" foi emitida a partir de
  expectância 5,80% e PF 2,05 com apenas 16 trades, sem considerar o intervalo de confiança
  nem o R1. O bootstrap 90% existe e tem limite inferior **ci_low −0,0171** (14 meses;
  `ci_high` 0,1491): o intervalo inclui zero e valores negativos, o que contradiz a
  afirmação de vantagem — uma expectância pontual alta com 16 trades não é evidência. R1 p
  (bruto) **0,15** > 0,05; R1 p corrigido (Bonferroni, m = 14, derivado) **1,0**.
- **Texto de correção (canônico proposto):** "Errata B5 (errata_de
  `14801a34-9480-4a97-9f57-6b2025b6dbea`): o aprendizado trend_rsi v1.0.0 em BTC 1d (global),
  16 trades, expectância 5,80%, PF 2,05, **não tem evidência de vantagem — sem evidência de
  vantagem**. O IC 90% do bootstrap tem limite inferior −0,0171 (14 meses) e inclui zero e
  valores negativos; R1 p = 0,15 (bruto), 1,0 corrigido (Bonferroni, m = 14). Expectância e PF
  pontuais positivos, com 16 trades, não demonstram vantagem sem intervalo de confiança
  positivo e sem R1 significativo."
- **O que esta errata revoga:** a alegação "com evidência de vantagem" deste aprendizado e
  qualquer derivação dela. Os valores descritivos (16 trades, expectância 5,80%, PF 2,05)
  permanecem como medidas do backtest de desenvolvimento, sem inferência de vantagem.

## Errata E-B5-05 — seq 11

- **Identificação:** seq 11 · `learning_id` `418798c7-6b4d-4db3-9dea-e3a82d591e79` ·
  trend_rsi v1.0.0 · BTC · 1d · consolidacao · confiança original: `baixa` · avaliação de
  origem (`evidence_refs_json`): `01640ba5-b9ce-47ac-b7cd-73b71d5e4a1f` (a mesma do seq 10 — a
  célula não tem avaliação própria) · **Subclasse B (IC negativo, herdado do global)**.
- **Statement original (citado literalmente):** "trend_rsi v1.0.0 em BTC 1d (consolidacao): 14 trades, expectância 7,04%, PF 2,41 — com evidência de vantagem"
- **O que estava errado:** a afirmação "com evidência de vantagem" foi emitida a partir de
  expectância 7,04% e PF 2,41 com apenas 14 trades, sem IC próprio da célula: a célula herda
  o bootstrap global, cujo limite inferior é **ci_low −0,0171** (global, 14 meses) — negativo,
  contradizendo a afirmação. O statement sequer cita R1 p; o R1 p herdado da avaliação global
  é **0,15** (bruto), **1,0** corrigido (Bonferroni, m = 14, derivado).
- **Texto de correção (canônico proposto):** "Errata B5 (errata_de
  `418798c7-6b4d-4db3-9dea-e3a82d591e79`): o aprendizado trend_rsi v1.0.0 em BTC 1d
  (consolidacao), 14 trades, expectância 7,04%, PF 2,41, **não tem evidência de vantagem — sem
  evidência de vantagem**. A célula não tem IC próprio; o IC global herdado tem limite inferior
  −0,0171 e inclui zero e valores negativos; R1 p herdado = 0,15 (bruto), 1,0 corrigido
  (Bonferroni, m = 14). Expectância e PF pontuais positivos, com 14 trades, não demonstram
  vantagem sem intervalo de confiança positivo próprio da célula e sem R1 significativo."
- **O que esta errata revoga:** a alegação "com evidência de vantagem" deste aprendizado e
  qualquer derivação dela. Os valores descritivos (14 trades, expectância 7,04%, PF 2,41)
  permanecem como medidas do backtest de desenvolvimento, sem inferência de vantagem.

## Errata E-B5-06 — seq 12

- **Identificação:** seq 12 · `learning_id` `e4d6161e-84b8-4d5c-a6e8-ef9df3ebde42` ·
  macd v1.0.0 · BTC · 1d · global · confiança original: `baixa` · avaliação de origem
  (`evidence_refs_json`): `fb71b7ee-c4a5-498d-96b1-3440294ee774` · **Subclasse A (bootstrap
  `None` — ausência de IC)**.
- **Statement original (citado literalmente):** "macd v1.0.0 em BTC 1d (desenvolvimento): 4 trades, expectância 13,12%, PF 2,68, R1 p=0,73 — com evidência de vantagem"
- **O que estava errado:** a afirmação "com evidência de vantagem" foi emitida a partir de
  expectância 13,12% e PF 2,68 com apenas 4 trades — e **não existe intervalo de confiança**:
  bootstrap **`None`** porque os trades cobrem apenas **4 meses** (< 12, `MIN_MONTHS`). Não há
  IC positivo, negativo ou qualquer IC: a afirmação foi feita no vazio estatístico. R1 p
  (bruto) **0,73** > 0,05; R1 p corrigido (Bonferroni, m = 14, derivado) **1,0**. Uma
  expectância pontual de 13,12% com 4 trades não é evidência de nada.
- **Texto de correção (canônico proposto):** "Errata B5 (errata_de
  `e4d6161e-84b8-4d5c-a6e8-ef9df3ebde42`): o aprendizado macd v1.0.0 em BTC 1d (global), 4
  trades, expectância 13,12%, PF 2,68, **não tem evidência de vantagem — sem evidência de
  vantagem; sem intervalo de confiança**. O bootstrap é `None`: os trades cobrem apenas 4
  meses, abaixo do mínimo de 12 meses, e não existe IC; R1 p = 0,73 (bruto), 1,0 corrigido
  (Bonferroni, m = 14). Expectância e PF pontuais positivos, com 4 trades e sem IC, não
  demonstram vantagem."
- **O que esta errata revoga:** a alegação "com evidência de vantagem" deste aprendizado e
  qualquer derivação dela. Os valores descritivos (4 trades, expectância 13,12%, PF 2,68)
  permanecem como medidas do backtest de desenvolvimento, sem inferência de vantagem.

## Errata E-B5-07 — seq 13

- **Identificação:** seq 13 · `learning_id` `042a8a87-304f-433d-a98c-75c6a1fb9562` ·
  trend_rsi v1.0.0 · ETH · 1d · global · confiança original: `baixa` · avaliação de origem
  (`evidence_refs_json`): `dfdfe366-19b7-4c0a-a3ef-923faf1be1f3` · **Subclasse B (IC negativo)**.
- **Statement original (citado literalmente):** "trend_rsi v1.0.0 em ETH 1d (desenvolvimento): 16 trades, expectância 3,81%, PF 1,32, R1 p=0,35 — com evidência de vantagem"
- **O que estava errado:** a afirmação "com evidência de vantagem" foi emitida a partir de
  expectância 3,81% e PF 1,32 com apenas 16 trades, sem considerar o intervalo de confiança
  nem o R1. O bootstrap 90% existe e tem limite inferior **ci_low −0,0455** (14 meses;
  `ci_high` 0,1432): o intervalo inclui zero e valores negativos — e é o IC negativo mais
  largo dos 14 — o que contradiz a afirmação de vantagem. R1 p (bruto) **0,35** > 0,05; R1 p
  corrigido (Bonferroni, m = 14, derivado) **1,0**.
- **Texto de correção (canônico proposto):** "Errata B5 (errata_de
  `042a8a87-304f-433d-a98c-75c6a1fb9562`): o aprendizado trend_rsi v1.0.0 em ETH 1d (global),
  16 trades, expectância 3,81%, PF 1,32, **não tem evidência de vantagem — sem evidência de
  vantagem**. O IC 90% do bootstrap tem limite inferior −0,0455 (14 meses) e inclui zero e
  valores negativos; R1 p = 0,35 (bruto), 1,0 corrigido (Bonferroni, m = 14). Expectância e PF
  pontuais positivos, com 16 trades, não demonstram vantagem sem intervalo de confiança
  positivo e sem R1 significativo."
- **O que esta errata revoga:** a alegação "com evidência de vantagem" deste aprendizado e
  qualquer derivação dela. Os valores descritivos (16 trades, expectância 3,81%, PF 1,32)
  permanecem como medidas do backtest de desenvolvimento, sem inferência de vantagem.

## Errata E-B5-08 — seq 14

- **Identificação:** seq 14 · `learning_id` `42d2ddd7-0aff-41b5-b17a-deeb09c30d1a` ·
  trend_rsi v1.0.0 · ETH · 1d · tendencia · confiança original: `baixa` · avaliação de origem
  (`evidence_refs_json`): `dfdfe366-19b7-4c0a-a3ef-923faf1be1f3` (a mesma do seq 13 — a célula
  não tem avaliação própria) · **Subclasse B (IC negativo, herdado do global)**.
- **Statement original (citado literalmente):** "trend_rsi v1.0.0 em ETH 1d (tendencia): 5 trades, expectância 3,91%, PF 2,14 — com evidência de vantagem"
- **O que estava errado:** a afirmação "com evidência de vantagem" foi emitida a partir de
  expectância 3,91% e PF 2,14 com apenas 5 trades, sem IC próprio da célula: a célula herda o
  bootstrap global, cujo limite inferior é **ci_low −0,0455** (global, 14 meses) — negativo,
  contradizendo a afirmação. O statement sequer cita R1 p; o R1 p herdado da avaliação global
  é **0,35** (bruto), **1,0** corrigido (Bonferroni, m = 14, derivado). Amostra de 5 trades não
  sustenta, por si só, nenhuma afirmação de vantagem.
- **Texto de correção (canônico proposto):** "Errata B5 (errata_de
  `42d2ddd7-0aff-41b5-b17a-deeb09c30d1a`): o aprendizado trend_rsi v1.0.0 em ETH 1d
  (tendencia), 5 trades, expectância 3,91%, PF 2,14, **não tem evidência de vantagem — sem
  evidência de vantagem**. A célula não tem IC próprio; o IC global herdado tem limite inferior
  −0,0455 e inclui zero e valores negativos; R1 p herdado = 0,35 (bruto), 1,0 corrigido
  (Bonferroni, m = 14). Expectância e PF pontuais positivos, com 5 trades, não demonstram
  vantagem sem intervalo de confiança positivo próprio da célula e sem R1 significativo."
- **O que esta errata revoga:** a alegação "com evidência de vantagem" deste aprendizado e
  qualquer derivação dela. Os valores descritivos (5 trades, expectância 3,91%, PF 2,14)
  permanecem como medidas do backtest de desenvolvimento, sem inferência de vantagem.

## Errata E-B5-09 — seq 15

- **Identificação:** seq 15 · `learning_id` `0e5c301e-f135-4c51-b72e-c35b6954bdea` ·
  trend_rsi v1.0.0 · ETH · 1d · consolidacao · confiança original: `baixa` · avaliação de
  origem (`evidence_refs_json`): `dfdfe366-19b7-4c0a-a3ef-923faf1be1f3` (a mesma do seq 13 — a
  célula não tem avaliação própria) · **Subclasse B (IC negativo, herdado do global)**.
- **Statement original (citado literalmente):** "trend_rsi v1.0.0 em ETH 1d (consolidacao): 11 trades, expectância 3,76%, PF 1,21 — com evidência de vantagem"
- **O que estava errado:** a afirmação "com evidência de vantagem" foi emitida a partir de
  expectância 3,76% e PF 1,21 com apenas 11 trades, sem IC próprio da célula: a célula herda
  o bootstrap global, cujo limite inferior é **ci_low −0,0455** (global, 14 meses) — negativo,
  contradizendo a afirmação. O statement sequer cita R1 p; o R1 p herdado da avaliação global
  é **0,35** (bruto), **1,0** corrigido (Bonferroni, m = 14, derivado). PF 1,21 é o menor PF
  entre os 14 — a "vantagem" afirmada era, já nos números pontuais, a mais fraca do conjunto.
- **Texto de correção (canônico proposto):** "Errata B5 (errata_de
  `0e5c301e-f135-4c51-b72e-c35b6954bdea`): o aprendizado trend_rsi v1.0.0 em ETH 1d
  (consolidacao), 11 trades, expectância 3,76%, PF 1,21, **não tem evidência de vantagem — sem
  evidência de vantagem**. A célula não tem IC próprio; o IC global herdado tem limite inferior
  −0,0455 e inclui zero e valores negativos; R1 p herdado = 0,35 (bruto), 1,0 corrigido
  (Bonferroni, m = 14). Expectância e PF pontuais positivos, com 11 trades, não demonstram
  vantagem sem intervalo de confiança positivo próprio da célula e sem R1 significativo."
- **O que esta errata revoga:** a alegação "com evidência de vantagem" deste aprendizado e
  qualquer derivação dela. Os valores descritivos (11 trades, expectância 3,76%, PF 1,21)
  permanecem como medidas do backtest de desenvolvimento, sem inferência de vantagem.

## Errata E-B5-10 — seq 16

- **Identificação:** seq 16 · `learning_id` `06ba0c52-bfa8-4666-b88f-63ecafb7b455` ·
  macd v1.0.0 · ETH · 1d · global · confiança original: `baixa` · avaliação de origem
  (`evidence_refs_json`): `8b978bdf-4ef3-4365-b439-9df2e0021e31` · **Subclasse A (bootstrap
  `None` — ausência de IC)**.
- **Statement original (citado literalmente):** "macd v1.0.0 em ETH 1d (desenvolvimento): 4 trades, expectância 11,24%, PF 2,77, R1 p=0,42 — com evidência de vantagem"
- **O que estava errado:** a afirmação "com evidência de vantagem" foi emitida a partir de
  expectância 11,24% e PF 2,77 com apenas 4 trades — e **não existe intervalo de confiança**:
  bootstrap **`None`** porque os trades cobrem apenas **4 meses** (< 12, `MIN_MONTHS`). Não há
  IC positivo, negativo ou qualquer IC: a afirmação foi feita no vazio estatístico. R1 p
  (bruto) **0,42** > 0,05; R1 p corrigido (Bonferroni, m = 14, derivado) **1,0**. Uma
  expectância pontual de 11,24% com 4 trades não é evidência de nada.
- **Texto de correção (canônico proposto):** "Errata B5 (errata_de
  `06ba0c52-bfa8-4666-b88f-63ecafb7b455`): o aprendizado macd v1.0.0 em ETH 1d (global), 4
  trades, expectância 11,24%, PF 2,77, **não tem evidência de vantagem — sem evidência de
  vantagem; sem intervalo de confiança**. O bootstrap é `None`: os trades cobrem apenas 4
  meses, abaixo do mínimo de 12 meses, e não existe IC; R1 p = 0,42 (bruto), 1,0 corrigido
  (Bonferroni, m = 14). Expectância e PF pontuais positivos, com 4 trades e sem IC, não
  demonstram vantagem."
- **O que esta errata revoga:** a alegação "com evidência de vantagem" deste aprendizado e
  qualquer derivação dela. Os valores descritivos (4 trades, expectância 11,24%, PF 2,77)
  permanecem como medidas do backtest de desenvolvimento, sem inferência de vantagem.

## Errata E-B5-11 — seq 23

- **Identificação:** seq 23 · `learning_id` `1dd09e31-c3b5-4513-9fd5-2bf828f5c9f8` ·
  trend_rsi v1.0.0 · HGLG11 · 1d · global · confiança original: `baixa` · avaliação de origem
  (`evidence_refs_json`): `f4ea9977-775d-4025-b916-1e21bdb78b98` · **Subclasse A (bootstrap
  `None` — ausência de IC)**.
- **Statement original (citado literalmente):** "trend_rsi v1.0.0 em HGLG11 1d (desenvolvimento): 13 trades, expectância 0,39%, PF 1,39, R1 p=0,56 — com evidência de vantagem"
- **O que estava errado:** a afirmação "com evidência de vantagem" foi emitida a partir de
  expectância 0,39% e PF 1,39 (13 trades) — e **não existe intervalo de confiança**: bootstrap
  **`None`** porque os trades cobrem apenas **11 meses** (< 12, `MIN_MONTHS`) — o caso da
  subclasse A mais próximo do portão, e ainda assim abaixo dele. Não há IC positivo, negativo
  ou qualquer IC. R1 p (bruto) **0,56** > 0,05; R1 p corrigido (Bonferroni, m = 14, derivado)
  **1,0**. Uma expectância pontual de 0,39% — a segunda menor dos 14 — com 13 trades e sem IC
  não é evidência de vantagem.
- **Texto de correção (canônico proposto):** "Errata B5 (errata_de
  `1dd09e31-c3b5-4513-9fd5-2bf828f5c9f8`): o aprendizado trend_rsi v1.0.0 em HGLG11 1d (global),
  13 trades, expectância 0,39%, PF 1,39, **não tem evidência de vantagem — sem evidência de
  vantagem; sem intervalo de confiança**. O bootstrap é `None`: os trades cobrem apenas 11
  meses, abaixo do mínimo de 12 meses, e não existe IC; R1 p = 0,56 (bruto), 1,0 corrigido
  (Bonferroni, m = 14). Expectância e PF pontuais positivos, com 13 trades e sem IC, não
  demonstram vantagem."
- **O que esta errata revoga:** a alegação "com evidência de vantagem" deste aprendizado e
  qualquer derivação dela. Os valores descritivos (13 trades, expectância 0,39%, PF 1,39)
  permanecem como medidas do backtest de desenvolvimento, sem inferência de vantagem.

## Errata E-B5-12 — seq 25

- **Identificação:** seq 25 · `learning_id` `92259481-1d5c-41ec-8d26-bccd8fba4206` ·
  macd v1.0.0 · HGLG11 · 1d · global · confiança original: `baixa` · avaliação de origem
  (`evidence_refs_json`): `826016d2-cf9d-446f-9fd8-eae864029268` · **Subclasse A (bootstrap
  `None` — ausência de IC)**.
- **Statement original (citado literalmente):** "macd v1.0.0 em HGLG11 1d (desenvolvimento): 4 trades, expectância 1,25%, PF 3,21, R1 p=0,56 — com evidência de vantagem"
- **O que estava errado:** a afirmação "com evidência de vantagem" foi emitida a partir de
  expectância 1,25% e PF 3,21 com apenas 4 trades — e **não existe intervalo de confiança**:
  bootstrap **`None`** porque os trades cobrem apenas **4 meses** (< 12, `MIN_MONTHS`). Não há
  IC positivo, negativo ou qualquer IC: a afirmação foi feita no vazio estatístico. R1 p
  (bruto) **0,56** > 0,05; R1 p corrigido (Bonferroni, m = 14, derivado) **1,0**. PF 3,21 com 4
  trades é o PF mais alto dos 14 — e o que menos significa: com 4 trades, um único trade
  grande define o PF.
- **Texto de correção (canônico proposto):** "Errata B5 (errata_de
  `92259481-1d5c-41ec-8d26-bccd8fba4206`): o aprendizado macd v1.0.0 em HGLG11 1d (global), 4
  trades, expectância 1,25%, PF 3,21, **não tem evidência de vantagem — sem evidência de
  vantagem; sem intervalo de confiança**. O bootstrap é `None`: os trades cobrem apenas 4
  meses, abaixo do mínimo de 12 meses, e não existe IC; R1 p = 0,56 (bruto), 1,0 corrigido
  (Bonferroni, m = 14). Expectância e PF pontuais positivos, com 4 trades e sem IC, não
  demonstram vantagem."
- **O que esta errata revoga:** a alegação "com evidência de vantagem" deste aprendizado e
  qualquer derivação dela. Os valores descritivos (4 trades, expectância 1,25%, PF 3,21)
  permanecem como medidas do backtest de desenvolvimento, sem inferência de vantagem.

## Errata E-B5-13 — seq 26

- **Identificação:** seq 26 · `learning_id` `ac2fe96b-453a-403e-9bec-3b8ba6bcc9bb` ·
  trend_rsi v1.0.0 · MXRF11 · 1d · global · confiança original: `baixa` · avaliação de origem
  (`evidence_refs_json`): `f45dbb7e-3fa3-4c63-89bc-9173cc0945dd` · **Subclasse A (bootstrap
  `None` — ausência de IC)**.
- **Statement original (citado literalmente):** "trend_rsi v1.0.0 em MXRF11 1d (desenvolvimento): 13 trades, expectância 0,35%, PF 1,45, R1 p=0,64 — com evidência de vantagem"
- **O que estava errado:** a afirmação "com evidência de vantagem" foi emitida a partir de
  expectância 0,35% e PF 1,45 (13 trades) — e **não existe intervalo de confiança**: bootstrap
  **`None`** porque os trades cobrem apenas **11 meses** (< 12, `MIN_MONTHS`). Não há IC
  positivo, negativo ou qualquer IC. R1 p (bruto) **0,64** > 0,05; R1 p corrigido (Bonferroni,
  m = 14, derivado) **1,0**. Uma expectância pontual de 0,35% — a menor dos 14 — com 13 trades
  e sem IC não é evidência de vantagem.
- **Texto de correção (canônico proposto):** "Errata B5 (errata_de
  `ac2fe96b-453a-403e-9bec-3b8ba6bcc9bb`): o aprendizado trend_rsi v1.0.0 em MXRF11 1d (global),
  13 trades, expectância 0,35%, PF 1,45, **não tem evidência de vantagem — sem evidência de
  vantagem; sem intervalo de confiança**. O bootstrap é `None`: os trades cobrem apenas 11
  meses, abaixo do mínimo de 12 meses, e não existe IC; R1 p = 0,64 (bruto), 1,0 corrigido
  (Bonferroni, m = 14). Expectância e PF pontuais positivos, com 13 trades e sem IC, não
  demonstram vantagem."
- **O que esta errata revoga:** a alegação "com evidência de vantagem" deste aprendizado e
  qualquer derivação dela. Os valores descritivos (13 trades, expectância 0,35%, PF 1,45)
  permanecem como medidas do backtest de desenvolvimento, sem inferência de vantagem.

## Errata E-B5-14 — seq 28

- **Identificação:** seq 28 · `learning_id` `cbc86d03-1d4a-4cb0-9528-c12cdce3c078` ·
  macd v1.0.0 · MXRF11 · 1d · global · confiança original: `baixa` · avaliação de origem
  (`evidence_refs_json`): `0c78043b-cb36-4210-8615-051f7e063a0f` · **Subclasse A (bootstrap
  `None` — ausência de IC)**.
- **Statement original (citado literalmente):** "macd v1.0.0 em MXRF11 1d (desenvolvimento): 2 trades, expectância 4,80%, PF 3,15, R1 p=0,78 — com evidência de vantagem"
- **O que estava errado:** a afirmação "com evidência de vantagem" foi emitida a partir de
  expectância 4,80% e PF 3,15 com apenas **2 trades** — a menor amostra dos 14 — e **não
  existe intervalo de confiança**: bootstrap **`None`** porque os trades cobrem apenas **2
  meses** (< 12, `MIN_MONTHS`). Não há IC positivo, negativo ou qualquer IC: a afirmação foi
  feita no vazio estatístico. R1 p (bruto) **0,78** — o maior dos 14 — > 0,05; R1 p corrigido
  (Bonferroni, m = 14, derivado) **1,0**. Dois trades não sustentam nenhuma afirmação sobre
  uma estratégia.
- **Texto de correção (canônico proposto):** "Errata B5 (errata_de
  `cbc86d03-1d4a-4cb0-9528-c12cdce3c078`): o aprendizado macd v1.0.0 em MXRF11 1d (global), 2
  trades, expectância 4,80%, PF 3,15, **não tem evidência de vantagem — sem evidência de
  vantagem; sem intervalo de confiança**. O bootstrap é `None`: os trades cobrem apenas 2
  meses, abaixo do mínimo de 12 meses, e não existe IC; R1 p = 0,78 (bruto), 1,0 corrigido
  (Bonferroni, m = 14). Expectância e PF pontuais positivos, com 2 trades e sem IC, não
  demonstram vantagem."
- **O que esta errata revoga:** a alegação "com evidência de vantagem" deste aprendizado e
  qualquer derivação dela. Os valores descritivos (2 trades, expectância 4,80%, PF 3,15)
  permanecem como medidas do backtest de desenvolvimento, sem inferência de vantagem.

---

## Resumo das 14 erratas

| Errata | seq | learning_id (curto) | Subclasse | Veredicto correto |
|---|---|---|---|---|
| E-B5-01 | 4 | 213ce6d1… | B — IC negativo (ci_low −0,0059, 24 meses) | sem evidência de vantagem |
| E-B5-02 | 5 | a05653f3… | B — IC negativo herdado (ci_low −0,0059 global) | sem evidência de vantagem |
| E-B5-03 | 6 | 589a37db… | B — IC negativo herdado (ci_low −0,0059 global) | sem evidência de vantagem |
| E-B5-04 | 10 | 14801a34… | B — IC negativo (ci_low −0,0171, 14 meses) | sem evidência de vantagem |
| E-B5-05 | 11 | 418798c7… | B — IC negativo herdado (ci_low −0,0171 global) | sem evidência de vantagem |
| E-B5-06 | 12 | e4d6161e… | A — bootstrap `None` (4 meses) | sem evidência de vantagem; sem IC |
| E-B5-07 | 13 | 042a8a87… | B — IC negativo (ci_low −0,0455, 14 meses) | sem evidência de vantagem |
| E-B5-08 | 14 | 42d2ddd7… | B — IC negativo herdado (ci_low −0,0455 global) | sem evidência de vantagem |
| E-B5-09 | 15 | 0e5c301e… | B — IC negativo herdado (ci_low −0,0455 global) | sem evidência de vantagem |
| E-B5-10 | 16 | 06ba0c52… | A — bootstrap `None` (4 meses) | sem evidência de vantagem; sem IC |
| E-B5-11 | 23 | 1dd09e31… | A — bootstrap `None` (11 meses) | sem evidência de vantagem; sem IC |
| E-B5-12 | 25 | 92259481… | A — bootstrap `None` (4 meses) | sem evidência de vantagem; sem IC |
| E-B5-13 | 26 | ac2fe96b… | A — bootstrap `None` (11 meses) | sem evidência de vantagem; sem IC |
| E-B5-14 | 28 | cbc86d03… | A — bootstrap `None` (2 meses) | sem evidência de vantagem; sem IC |

Subclasse A: 6 erratas (seq 12, 16, 23, 25, 26, 28). Subclasse B: 8 erratas (seq 4, 5, 6, 10,
11, 13, 14, 15). Em todas as 14: R1 p (bruto) > 0,05 e R1 p corrigido (Bonferroni, m = 14,
derivado) = 1,0. Nenhum dos 14 aprendizados mantém a alegação "com evidência de vantagem".

---

## Revisão proposta das 2 hipóteses motoras (B5b)

### O que elas afirmam hoje (textos literais do banco, `hypotheses`, origem `motor`)

**Hipótese seq 16** — `hypothesis_id` `bba78816-0490-40ad-8636-13d4b80682ca` ·
título: "macd v1.0.0 BTC 1h (global): vantagem a validar" ·
statement: "macd v1.0.0 em BTC 1h (global): 72 trades, expectância 0,73%, PF 1,31 — hipótese: a
estratégia mantém expectância líquida positiva; validar em segmento de validação com ao menos
30 trades."

**Hipótese seq 17** — `hypothesis_id` `c921fdcc-b3d7-4bd7-9356-b8e8f9179f09` ·
título: "macd v1.0.0 BTC 1h (consolidacao): vantagem em consolidacao a validar" ·
statement: "macd v1.0.0 em BTC 1h (consolidacao): 55 trades em consolidacao, expectância 0,47%,
PF 1,12 — hipótese: a vantagem se mantém no regime consolidacao; validar em segmento de
validação com ao menos 30 trades na célula."

Critérios de aprovação declarados nas duas (idênticos, `approval_criteria_json`):
"expectância líquida > 0 com IC 90% do bootstrap com limite inferior > 0 em segmento de
validação", "R1 p-valor corrigido < 0,05", "ao menos 30 trades".

### Por que a premissa está comprometida

1. **Derivam de evidência revogada.** A seq 16 deriva do aprendizado seq 4 (errata E-B5-01) e
   a seq 17 deriva do aprendizado seq 5 (errata E-B5-02). Os dois aprendizados de origem tiveram
   a alegação "com evidência de vantagem" revogada por estas erratas.
2. **O IC de desenvolvimento é negativo e nunca foi citado.** O bootstrap da avaliação de
   origem (`80a997d5-fb9f-4be5-a448-616cc201a9bc`) tem **ci_low −0,0059** (24 meses; valor exato
   −0,005943…, `ci_high` 0,0214): o IC 90% inclui zero e valores negativos. Nem o título, nem o
   statement, nem os critérios citam esse valor. Quem lê a hipótese não vê o IC — e o texto
   ("vantagem a validar", "a vantagem se mantém") pressupõe uma vantagem que o desenvolvimento
   não demonstrou.
3. **A premissa contradiz o critério declarado pela própria hipótese.** Os critérios exigem
   `ci_low > 0` no segmento de validação — mas a evidência de desenvolvimento que motivou a
   hipótese tem `ci_low < 0`. A hipótese pede para validar em outro segmento aquilo que o
   segmento de origem já indica não ter.
4. **O R1 também não sustenta a premissa.** R1 p (bruto) da avaliação de origem: **0,25**;
   corrigido (Bonferroni, m = 14, derivado): **1,0** — muito acima do limiar 0,05 que a própria
   hipótese declara como critério.
5. **Agravante específico da seq 17 (consolidação):** a célula não tem IC próprio (SEL-MIX) —
   herda o IC global negativo — e o PF da célula diverge entre camadas: 1,12 (motor, citado na
   hipótese) vs 1,28 (seletor); o PF do seletor passa o corte 1,2 e o do motor não passa. A
   hipótese de regime é, portanto, a mais frágil das duas: afirma "vantagem no regime" sem
   nenhuma medida de incerteza do próprio regime.
6. **O que NÃO está errado nelas:** as hipóteses são hedged — propõem validação, não afirmam
   vantagem como fato — e os critérios que declaram são os corretos (`ci_low > 0`, R1 corrigido
   < 0,05, ≥ 30 trades). O defeito é a premissa omitida/falsa, não a forma de hipótese nem os
   critérios. O seletor, corretamente, não aprovou nada a partir delas (7/7 `ficar_de_fora`).

### Proposta: REVISÃO (manter como hipótese de investigação com premissa corrigida) — não revogação

**Proponho revisar as duas, mantendo-as como hipóteses de investigação, com a premissa
corrigida no texto.** Justificativa:

- **Revogar apagaria uma pergunta legítima e quebraria a rastreabilidade.** "O MACD em BTC 1h
  mantém expectância positiva fora da amostra?" continua sendo uma pergunta testável — e o
  MACD BTC 1h é, entre os 14, o caso com maior amostra (72 trades, 24 meses). Revogar a
  hipótese porque a evidência de desenvolvimento é fraca confundiria "sem evidência a favor"
  com "evidência contra": o IC negativo não prova que a estratégia perde, prova que o
  desenvolvimento não demonstrou vantagem. A pergunta pode ser testada; o que não pode é ser
  testada como se já tivesse apoio.
- **A revisão preserva o histórico e corrige o registro.** O texto original fica preservado
  (append-only, sem reescrita) e um novo registro de revisão, vinculado por referência aos `hypothesis_id`s em `evidence_refs_json`, carrega a premissa corrigida. Qualquer validação futura
  parte do texto corrigido, não do texto que omite o IC.
- **A revisão não autoriza nada.** As hipóteses revisadas não viram candidatas a aprovação, não
  geram experimento e não entram em validação sem novo pré-registro e nova autorização. O
  status proposto é "hipótese de investigação — premissa corrigida (sem evidência de
  desenvolvimento)": investigável, não endossada.
- **Alternativa considerada e rejeitada (para decisão de Kauã/Atlas):** revogar as duas
  hipóteses. Seria a escolha correta se o Atlas decidir que hipótese motora só pode existir
  com IC positivo no desenvolvimento (decisão nova, apontada no plano §3.3 B5b — "se o Atlas
  quiser que hipótese motora exija IC positivo para existir, isso é decisão nova a registrar").
  Se essa for a decisão, a revogação deve ser registrada como novo registro append-only
  citando os dois `hypothesis_id`s, nunca por DELETE/UPDATE — e as erratas E-B5-01/E-B5-02
  continuam válidas como estão. **A decisão final entre revisão e revogação é de Kauã/Atlas;
  este rascunho propõe revisão.**

### Rascunho do texto de revisão (canônico proposto, para cada hipótese)

**Revisão da hipótese seq 16 (texto proposto):** "Revisão B5b (referente a `hypothesis_id`
`bba78816-0490-40ad-8636-13d4b80682ca`, derivada do aprendizado seq 4, `learning_id`
`213ce6d1-66b3-4178-9093-bb01fe4197e8`, corrigido pela errata E-B5-01): hipótese de
investigação — premissa corrigida (sem evidência de desenvolvimento). Texto original
preservado. Correção da premissa: o desenvolvimento (macd v1.0.0 em BTC 1h, global, 72 trades,
expectância 0,73%, PF 1,31) **não demonstrou vantagem**: IC 90% do bootstrap com limite
inferior −0,0059 (24 meses), incluindo zero e valores negativos; R1 p = 0,25 (bruto), 1,0
corrigido (Bonferroni, m = 14). A pergunta 'a estratégia mantém expectância líquida positiva
fora da amostra?' permanece investigável, mas sem apoio do desenvolvimento. Qualquer validação
exige novo pré-registro e nova autorização, e só aprova se cumprir, no segmento de validação:
expectância líquida > 0 com IC 90% com limite inferior > 0, R1 p-valor corrigido < 0,05 e ao
menos 30 trades. Status: hipótese de investigação, não candidata a aprovação."

**Revisão da hipótese seq 17 (texto proposto):** "Revisão B5b (referente a `hypothesis_id`
`c921fdcc-b3d7-4bd7-9356-b8e8f9179f09`, derivada do aprendizado seq 5, `learning_id`
`a05653f3-4cae-489c-909d-388f3bc36ae9`, corrigido pela errata E-B5-02): hipótese de
investigação — premissa corrigida (sem evidência de desenvolvimento). Texto original
preservado. Correção da premissa: o desenvolvimento (macd v1.0.0 em BTC 1h, consolidacao, 55
trades, expectância 0,47%, PF 1,12 no motor / 1,28 no seletor) **não demonstrou vantagem no
regime**: a célula não tem IC próprio e herda o IC global, com limite inferior −0,0059,
incluindo zero e valores negativos; R1 p herdado = 0,25 (bruto), 1,0 corrigido (Bonferroni,
m = 14). A pergunta 'a vantagem se mantém no regime consolidacao?' permanece investigável, mas
sem apoio do desenvolvimento e sem medida de incerteza própria do regime. Qualquer validação
exige novo pré-registro e nova autorização, e só aprova se cumprir, no segmento de validação e
na célula: expectância líquida > 0 com IC 90% com limite inferior > 0 (IC próprio da célula,
quando existir o cálculo), R1 p-valor corrigido < 0,05 e ao menos 30 trades na célula. Status:
hipótese de investigação, não candidata a aprovação."

---

## Fecho — o que a execução exigirá e o que fica aguardando aprovação

A execução — **não autorizada por este rascunho e não realizada aqui** — exigirá um script
one-shot append-only, executado uma única vez após a aprovação do texto, que: (1) crie 14
novos `LearningRecord`s de correção, um por aprendizado afetado, cada um com o statement igual ao "Texto de correção" da errata
correspondente (E-B5-01 a E-B5-14), sem tocar em nenhum registro existente; (2) crie um
`AnalysisReport` consolidado citando os 14 `learning_id`s; (3) crie os 2 registros de revisão
das hipóteses motoras (seq 16–17), vinculados aos `hypothesis_id`s, com os textos de revisão
acima — ou, se a decisão for pela revogação, os 2 registros de revogação correspondentes;
(4) preserve os 14 registros originais intactos — **nenhum UPDATE, nenhum DELETE, nenhuma
reescrita de statement, hash ou `prev_hash`**; (5) rode com log versionado e verificação de
integridade da cadeia antes e depois, com as consultas de prova do plano §3.3, item 2
(`SELECT COUNT(*) FROM learnings WHERE statement LIKE '%errata B5%'` = 14;
`analysis_reports` ≥ 1 citando os 14 ids; os 14 registros de correção citando o original em `evidence_refs_json`). A correção do código do motor (`_verdict`, `_global_confidence`, `bootstrap_eval`)
é trabalho separado (Fase 4 §4.1) e não faz parte deste pacote de erratas.

> **Nota do coordenador (correção na montagem):** o rascunho original exigia
> `correction_of` preenchido nos 14 registros de correção — mas a tabela
> `learnings` **não tem coluna `correction_of`** (esquema conferido em
> 09/12/2026: só `evaluations`/`trades`/`contexts` a têm). O vínculo
> errata→original deve viver em `evidence_refs_json` (marcador
> `errata_de:<learning_id>`) e/ou no `AnalysisReport` consolidado, e a prova de
> execução deve ser ajustada a isso antes do script one-shot. O mesmo ajuste
> vale para o critério de resolução do B5 no plano §3.3, que assumia a coluna
> (achado X5 da §5). Nada mais foi alterado no texto das erratas.

**Fica aguardando aprovação de Kauã/Atlas:** (a) o texto integral destas 14 erratas
(E-B5-01 a E-B5-14), tal como redigido acima; (b) a revisão proposta das 2 hipóteses motoras
— e a escolha entre **revisão** (proposta deste rascunho) e **revogação** (alternativa
registrada acima, que exigiria a decisão nova apontada no plano §3.3 B5b). Sem essa aprovação,
nada é executado e os 14 aprendizados seguem com o veredicto original no banco, devendo ser
lidos como **não confiáveis** até a errata — nenhuma citação deles como evidência é válida
nesse ínterim.

---

*Fim do rascunho. Preparação apenas: texto proposto, sem implementação, sem escrita no banco,
sem commit, sem abertura do holdout.*


---

# 2. Cálculos de R1/A7 com N=10.000


**Status:** rascunho de preparação para a resposta ao Atlas (revisão da Etapa 3,
09/12/2026). **Não é implementação.** Nenhum código, teste, dado ou banco foi
alterado; nenhum cálculo aqui vira registro no banco. HEAD do repositório:
`eb128c9`. Cálculos em `/tmp/resposta_atlas/` (script `recompute_r1.py`,
resultados em `r1_recompute.json`).

**Decisão do Atlas sob verificação (PROPOSTA — NÃO AUTORIZA EXECUÇÃO):** N do R1
de 1.000 → 10.000 simulações; preservar provisoriamente a repartição de alfa
0,01 (12 meses) / 0,04 (24 meses); exigir recalibração matemática antes do
congelamento; apresentar o impacto sobre o piso do R1 e a família de hipóteses.

**Fórmulas de referência** (`strategies/r1.py:84-90`, `learning/selector.py:230`):
- Valor-p bruto: `p = (1 + #{sim ≥ obs}) / (1 + N)` — piso `1/(N+1)`.
- Correção Bonferroni (decisiva, Fase 4 §4.5.3): `p_corrigido = min(1, p·2m)`,
  com `m` = nº de combinações (estratégia × símbolo × timeframe) da família.
- Critério A7 (Fase 4 §8.1): `p_corrigido < 0,01` no marco de 12 meses;
  `p_corrigido < 0,04` no marco de 24 meses.
- Família sob verificação: `m = 15` (decisão FAM-1 do Atlas) → `2m = 30` valores-p.

---

## 1. Matemática: piso, mínimo corrigido e teto de m

### 1.1 Piso do R1

| N | Piso `1/(N+1)` | Valor decimal |
|---|---|---|
| 1.000 (atual) | 1/1001 | ≈ 0,00099900 |
| **10.000 (proposta)** | **1/10001** | **≈ 0,00009999** |
| 100.000 (opção §5) | 1/100001 | ≈ 0,00001000 |

O piso cai 10× — exatamente o fator do aumento de N.

### 1.2 Mínimo corrigido Bonferroni com m = 15 (2m = 30)

O menor `p_corrigido` alcançável é `30/(N+1)` (caso `k = 0`, nenhuma simulação
≥ observado):

| N | `p_corr` mínimo (m=15) | Marco 12m (alfa 0,01) | Marco 24m (alfa 0,04) |
|---|---|---|---|
| 1.000 | 30/1001 ≈ 0,02997 | **0,02997 > 0,01 — insatisfazível** | 0,02997 < 0,04 — satisfazível |
| **10.000** | **30/10001 ≈ 0,0029997** | **0,00300 < 0,01 — satisfazível** | **0,00300 < 0,04 — satisfazível** |

**Veredito matemático: com N = 10.000, o A7 volta a ser satisfazível nos dois
marcos com m = 15.** Margem sobre o limiar: 3,33× aos 12 meses (0,01 / 0,003)
e 13,33× aos 24 meses.

Para referência, o N mínimo que torna m = 15 satisfazível aos 12 meses é
N = 3.000 (30/3001 ≈ 0,009997 < 0,01; N = 2.999 dá exatamente 30/3000 = 0,01,
que **não** passa no `<` estrito). N = 10.000 dá 3,33× de margem sobre esse
mínimo.

### 1.3 Teto de m por marco (condição `2m/(N+1) < alfa`)

| Marco | N = 1.000 | N = 10.000 | N = 100.000 |
|---|---|---|---|
| 12 meses (alfa 0,01) | m ≤ 5 (m=6 → 0,01199) | **m ≤ 50** (m=50 → 0,0099990; m=51 → 0,0101990) | m ≤ 500 |
| 24 meses (alfa 0,04) | m ≤ 20 (m=21 → 0,04196) | **m ≤ 200** (m=200 → 0,0399960; m=201 → 0,0401960) | m ≤ 2.000 |

Com N = 10.000, a família atual (m = 15) tem folga de crescimento de 3,3× até
o teto de 12 meses (15 → 50) e de 13,3× até o teto de 24 meses (15 → 200).
Com N = 1.000, m = 15 já estourava o teto de 12 meses (5) — é exatamente a
incompatibilidade A7-1 diagnosticada. **N = 10.000 resolve a incompatibilidade
estrutural A7-1 para a família atual e para qualquer crescimento plausível de
curto prazo.** O teto volta a ser `m`, não o piso — como previsto no plano
(§3.1, opção (a)).

### 1.4 O que N = 10.000 NÃO muda

- A fórmula do p-valor e a correção Bonferroni são as mesmas; só a resolução
  da grade muda (passo do `p_corrigido`: de `30/1001 ≈ 0,030` para
  `30/10001 ≈ 0,003`).
- A derivação de seed muda com N (`lab.py:377`: `r1_seed = seed_base +
  offset · r1_n_sims`): todos os p-valores históricos mudam e precisam ser
  reexecutados como **novos registros** (nunca UPDATE) — ver §2.2.

---

## 2. Recomputação dos R1 das 15 avaliações históricas com N = 10.000

### 2.1 Método (reprodutível)

- **Fonte:** cópia temporária do banco real em `/tmp/orion_ro.sqlite`
  (aberta `mode=ro`); durações (`exit_idx − entry_idx`) e expectância
  observada lidas da tabela `trades`/`evaluations` por `experiment_id`.
  Conferido: `mean(return_net)` dos trades = `expectancy` da avaliação
  (diferença < 1e-12) em todas as 15.
- **Closes:** reconstruídos exatamente pelo caminho da carga
  (`scripts/primeira_carga_fase3.py`): `load_history(fonte, símbolo, timeframe,
  period="4y")` → `split_development(warm_up=250, dev_months=24,
  holdout_months=12)` → `prepare_segment(...)` → `closes = dev_seg["close"]
  .iloc[250:]`. **O holdout nunca é lido** (a série é truncada em
  `dev_end_idx`). Séries: BTC 1h (n_rows dev = 17.544), 1d cripto
  (n_rows 731), 1d B3/FIIs (n_rows 502). [Correção Wave 2a, 10/12/2026
  (D-33/F-R1-7): eram 17.280 e 502–512; verificado no banco, mode=ro –
  contextos por série: BTC 1h 17.544; BTC/ETH 1d 731; PETR4/VALE3/
  HGLG11/MXRF11 502.]
- **Função:** `learning.adapters.r1_eval` (o código ORION existente), com
  `fee_pct=0,001`, `slippage_bps=5,0`, `seed_base=42`, offsets 0 (TrendRSI) e
  1 (MACD, V2). Semente da simulação `i`: `42 + offset·N + i`.
  - Com N = 10.000, os seeds do offset 1 passam de `1042+i` para `10042+i`
    (sequência **nova**, não extensão da antiga); com offset 0, os primeiros
    1.000 seeds coincidem (`42..1041`).
- **Validação da reprodução:** antes do N = 10.000, cada avaliação foi
  recomputada com N = 1.000 e comparada ao `r1_pvalue` registrado
  (tolerância 1e-9, mesma da carga). **Reprodução exata nas 15/15
  (diferença 0,0 em todas).** Isso prova que o caminho de recomputação é o
  mesmo do laboratório — os números de N = 10.000 abaixo são comparáveis aos
  históricos.
- **Correção aplicada na tabela:** Bonferroni com m = 15
  (`p_corr = min(1, p·30)`), nos dois marcos A7. O critério do seletor da
  Fase 3 (`R1_ALPHA = 0,05`, `selector.py:35`) não é usado aqui; os limiares
  testados são os do A7 (0,01 / 0,04).

### 2.2 Tabela — R1 histórico (N = 1.000) vs. recomputado (N = 10.000)

`k` = nº de simulações com expectância ≥ observada, em N = 10.000
(`p = (1+k)/10001`). Todas as 15 avaliações são do segmento `desenvolvimento`.

| # | Estratégia / símbolo / TF | n_trades | p bruto N=1.000 (histórico) | p bruto N=10.000 (recomputado) | k (N=10.000) | p corrigido m=15, N=10.000 | Veredito muda? |
|---|---|---|---|---|---|---|---|
| 1 | trend_rsi v1.0.0 / BTC 1h | 379 | 0,505495 | 0,508349 | 5.083 | 1,0000 | Não |
| 2 | macd v1.0.0 / BTC 1h | 72 | 0,251748 | 0,251975 | 2.519 | 1,0000 | Não |
| 3 | trend_rsi_breakout v2.0.0 / BTC 1h | 224 | 0,743257 | 0,735926 | 7.359 | 1,0000 | Não |
| 4 | trend_rsi v1.0.0 / BTC 1d | 16 | 0,152847 | 0,143386 | 1.433 | 1,0000 | Não |
| 5 | macd v1.0.0 / BTC 1d | 4 | 0,728272 | 0,719428 | 7.194 | 1,0000 | Não |
| 6 | trend_rsi v1.0.0 / ETH 1d | 16 | 0,345654 | 0,336766 | 3.367 | 1,0000 | Não |
| 7 | macd v1.0.0 / ETH 1d | 4 | 0,424575 | 0,431557 | 4.315 | 1,0000 | Não |
| 8 | trend_rsi v1.0.0 / PETR4 1d | 14 | 0,994006 | 0,992201 | 9.922 | 1,0000 | Não |
| 9 | macd v1.0.0 / PETR4 1d | 2 | 0,614386 | 0,612039 | 6.120 | 1,0000 | Não |
| 10 | trend_rsi v1.0.0 / VALE3 1d | 12 | 0,769231 | 0,765123 | 7.651 | 1,0000 | Não |
| 11 | macd v1.0.0 / VALE3 1d | 4 | 0,425574 | 0,446755 | 4.467 | 1,0000 | Não |
| 12 | trend_rsi v1.0.0 / HGLG11 1d | 13 | 0,562438 | 0,562344 | 5.623 | 1,0000 | Não |
| 13 | macd v1.0.0 / HGLG11 1d | 4 | 0,556444 | 0,537146 | 5.371 | 1,0000 | Não |
| 14 | trend_rsi v1.0.0 / MXRF11 1d | 13 | 0,636364 | 0,628037 | 6.280 | 1,0000 | Não |
| 15 | macd v1.0.0 / MXRF11 1d | 2 | 0,784216 | 0,782922 | 7.829 | 1,0000 | Não |

**Nenhuma avaliação deixou de ser recomputada.** Menor p bruto com N = 10.000:
0,143386 (trend_rsi / BTC 1d) — ainda 14× acima do limiar mais frouxo
considerado (0,01). **Todos os p corrigidos com m = 15 são exatamente 1,0000**
(qualquer p bruto > 1/30 ≈ 0,0333 satura o `min(1, ·)`), nos dois marcos.

### 2.3 Conclusão da recomputação

**Nenhum R1 histórico muda de conclusão.** Todos os 15 p-valores brutos eram
> 0,05 com N = 1.000 e continuam > 0,05 com N = 10.000; todos os corrigidos
(m = 15) eram 1,0000 e continuam 1,0000. A maior variação bruta foi
0,0212 (macd / VALE3 1d: 0,4256 → 0,4468), compatível com o erro de Monte
Carlo de N = 1.000 (desvio-padrão ≈ √[p(1−p)/1000] ≈ 0,016 para p ≈ 0,43) —
ou seja, as diferenças observadas são ruído de simulação, não mudança de
evidência. Isso confirma o diagnóstico: **nenhuma estratégia histórica passa
no R1, em nenhum N, em nenhum marco** — e a correção de m = 14 para m = 15 não
cria nem destrói significância onde não havia.

---

## 3. Custo computacional (medido, não estimado por analogia)

Tempos medidos na mesma máquina/ambiente do repositório, com o código ORION
existente (`r1_eval`, Python puro), por avaliação:

| Avaliação (pior caso) | N = 1.000 | N = 10.000 |
|---|---|---|
| trend_rsi / BTC 1h (379 trades) | 0,9 s | 8,9 s |
| trend_rsi_breakout / BTC 1h (224 trades) | 0,5 s | 5,3 s |
| macd / BTC 1h (72 trades) | 0,2 s | 1,8 s |
| demais 1d (2–16 trades) | 0,03–0,07 s | 0,3–0,7 s |
| **Total das 15 avaliações** | **2,2 s** | **21,9 s** |

- Fator medido: **≈ 10×** (21,9 / 2,2), como esperado — o custo é linear em N
  e aproximadamente linear no nº de trades (o termo dominante é a simulação
  dos retornos por trade sorteado).
- **Impacto no lab: desprezível.** Uma rodada completa de 15 avaliações com
  N = 10.000 custa ~22 s de R1 (contra ~2 s hoje). Numa rodada forward, o R1
  continua sendo uma fração pequena do tempo total (backtest, walk-forward e
  bootstrap dominam). Não há necessidade de paralelização, cache de simulações
  nem mudança de algoritmo para N = 10.000.
- Extrapolação: N = 100.000 custaria ~220 s (~3,7 min) para as 15 avaliações
  (~90 s só para trend_rsi / BTC 1h) — ver §5.

---

## 4. Recalibração necessária antes do congelamento (ordem)

1. **Fixar N = 10.000 no `LabConfig`** (`learning/lab.py:119`, `r1_n_sims`)
   como decisão humana registrada (DH-§8.4), com a justificativa desta seção
   — antes de qualquer experimento novo. N e alfa não mudam depois de
   observar resultados.
2. **Recalcular e registrar os pisos e tetos** (§1) como constantes
   documentadas do desenho: piso `1/10001 ≈ 0,00009999`; `p_corr` mínimo
   com m = 15: `0,0029997`; teto de m: 50 (12m) / 200 (24m). O livro-razão
   da família (U17) deve registrar o `m` máximo suportado por marco e
   recusar (ou sinalizar) declarações que o estourem.
3. **Confirmar a repartição de alfa 0,01/0,04** (provisória, por decisão do
   Atlas) como a repartição congelada — ou alterá-la agora, antes do
   congelamento, nunca depois.
4. **Reexecutar os 15 R1 históricos com N = 10.000 como novos registros**
   (append-only, nunca UPDATE), com os novos seeds (`42 + offset·10000 + i`),
   e registrar a revogação/obsolescência dos p-valores N = 1.000 no mesmo
   padrão da errata B5. Os valores da §2.2 são o conteúdo a registrar; esta
   seção é rascunho e não registra nada.
5. **Documentar o critério A7** (Fase 4 §8.1) com os números recalibrados:
   limiares, piso, teto de m, regra de seed e a consequência de crescimento
   de m (recorrigição com revogação, §3.2 do plano).
6. **BIN-1 fica fora desta recalibração:** o binomial não é recalculado nem
   reabilitado aqui; permanece métrica complementar (quarentena da fase B),
   sem hipótese nula alternativa proposta.

---

## 5. O que N = 10.000 ainda NÃO resolve — incompatibilidade residual e proposta

**A incompatibilidade estrutural (A7-1) está resolvida** (§1.2–1.3). Resta uma
**limitação de resolução no limiar**, que não é um bloqueio de
satisfazibilidade, mas afeta a qualidade da decisão aos 12 meses:

- Com m = 15 e N = 10.000, o `p_corrigido` só assume os valores
  `0,0030 · (k+1)` para k = 0, 1, 2, … — ou seja, **o A7 de 12 meses só é
  passado com k ≤ 2** (k = 0 → 0,0030; k = 1 → 0,0060; k = 2 → 0,0090;
  k = 3 → 0,0120, já reprova). A decisão de 12 meses vira, na prática, um
  teste "no máximo 2 de 10.000 entradas aleatórias batem a estratégia".
- O erro de Monte Carlo nessa região é grande: se o verdadeiro `p_bruto` está
  exatamente no limiar (`p_corr = 0,01`, i.e. `p_bruto ≈ 0,000333`),
  k ~ Binomial(10.000; 0,000333) ≈ Poisson(3,33) e P(k ≤ 2) ≈ 0,35 — uma
  estratégia exatamente no limiar passa só ~1/3 das vezes, por sorte; e uma
  com `p_corr` verdadeiro 0,006 (k ~ Poisson(2)) passa com probabilidade
  ≈ 0,68. **Perto do limiar, o veredito de 12 meses é dominado pelo ruído de
  simulação, não pela evidência.** O piso permite passar; a grade não permite
  distinguir com confiança quem está perto do limiar.
- Segunda borda: se a família crescer além de **m = 50**, o marco de 12 meses
  volta a ser insatisfazível por construção (mesmo com N = 10.000). Isso não
  é um problema hoje (m = 15), mas é um teto real que o livro-razão precisa
  impor.

### Proposta fundamentada (para decisão do Atlas — não é decisão desta seção)

**Opção P1 (recomendada se o Atlas quiser decisão confiável no limiar):
N = 100.000.**
- Piso `1/100001 ≈ 0,00001`; `p_corr` mínimo com m = 15: `30/100001 ≈
  0,0003`; passo da grade `0,0003`; o A7 de 12 meses passa com k ≤ 32
  (em vez de k ≤ 2); erro relativo de Monte Carlo no limiar cai de ~55%
  (N = 10.000) para ~17% (N = 100.000); teto de m aos 12 meses sobe para 500.
- Custo: ~220 s para as 15 avaliações (~10× o custo de N = 10.000; §3) —
  ainda desprezível frente a uma rodada forward. Nenhuma mudança de critério
  ou de alfa.
- Contraponto: é 10× mais simulação para um ganho que só importa para
  estratégias genuinamente próximas do limiar — e nenhuma estratégia histórica
  chegou perto (menor p bruto: 0,1434).

**Opção P2 (manter N = 10.000):** aceitar a limitação documentando-a no
critério A7: "aos 12 meses, com m = 15, a aprovação exige k ≤ 2; vereditos
com k ∈ {0, 1, 2} são registrados com o k explícito e a fragilidade de Monte
Carlo declarada; um segundo R1 de confirmação com seed independente pode ser
exigido antes de declarar aprovação (a definir no congelamento)". Custo zero
adicional.

**Opção P3 (não recomendada):** mudar a repartição de alfa ou o A7 para
"acomodar" a grade — enfraquecer critério para facilitar aprovação, proibido
pelas regras da missão salvo compensação com decisão explícita (plano §3.1,
opção (c)). Não há necessidade: o piso já não bloqueia nada com N = 10.000.

**Recomendação técnica desta seção:** N = 10.000 resolve a incompatibilidade
A7-1 e basta para congelar — **desde que** a limitação de resolução (k ≤ 2)
seja documentada no A7 e o livro-razão imponha o teto m ≤ 50 (12m). Se o
Atlas preferir margem de decisão no limiar, P1 (N = 100.000) é a única
mudança que a compra, por ~3,7 min por rodada — e, se adotada, deve ser
decidida **antes** do congelamento, nunca depois de observar o primeiro
candidato próximo do limiar.

---

## Fontes e reprodutibilidade

- Docs: `docs/DIAGNOSTICO_ATUALIZACAO_ORION.md` §2 (A7-1, FAM-1) e §8 item 4;
  `docs/PLANO_ATUALIZACAO_ORION.md` §3.1 (opções de reparo), §3.2 (livro-razão);
  `docs/FASE4_ARQUITETURA_TECNICA.md` §4.5.3 (alfa 0,01/0,04, Bonferroni 2m)
  e §8.1 (tabela A7).
- Código: `strategies/r1.py` (fórmula do p-valor), `learning/adapters.py:152`
  (`r1_eval`), `learning/lab.py:119,377` (`r1_n_sims`, derivação de seed),
  `learning/selector.py:35,230` (`R1_ALPHA = 0,05`, correção `p·2m`).
- Script de recomputação: `/tmp/resposta_atlas/recompute_r1.py`; resultados
  brutos: `/tmp/resposta_atlas/r1_recompute.json`; log:
  `/tmp/resposta_atlas/recompute_r1.log`. Cópia somente-leitura do banco:
  `/tmp/orion_ro.sqlite` (cópia de `storage/memory/orion_memory.sqlite`,
  aberta `mode=ro`). Comando: `python3 /tmp/resposta_atlas/recompute_r1.py`
  (a partir do repositório, HEAD `eb128c9`).


---

# 3. Calibração de SAMP-1 — análise de sensibilidade


**Status:** RASCUNHO — preparação para a resposta à revisão da Etapa 3 pelo Atlas (09/12/2026). Não implementa nada; não autoriza execução.
**Data:** 09/12/2026. **Autor:** especialista SAMP-1 (subagente, somente leitura).
**HEAD:** `eb128c9`.

## 0. Fontes e método

- `docs/DIAGNOSTICO_ATUALIZACAO_ORION.md` §3 (SAMP-1), §5 (os 14 aprendizados, n e IC) e §7 (U06).
- `docs/PLANO_ATUALIZACAO_ORION.md` §3.3 (SAMP-1), §10.2 A1 e §4 DH-C.1.
- `learning/engine.py` (`learn()`, `_verdict`, `_global_confidence`, `_MIN_TRADES_REGIME_LEARNING = 5`; piso global hoje: **0**).
- Banco real **somente leitura** (`mode=ro`, nenhuma escrita, nenhum commit): contagens de trades por combinação e por célula de regime, `evaluations` (expectância, PF, R1 bruto, `bootstrap_json`) e `learnings` (28 linhas). Nenhum número abaixo foi inventado; todos foram recalculados a partir do banco nesta sessão.
- Decisão do Atlas (09/12/2026, PROPOSTA — NÃO AUTORIZA EXECUÇÃO): **não congelar um número arbitrário**; Debi apresenta análise de sensibilidade; o sistema deve distinguir **sem evidência / sem poder estatístico / evidência negativa / evidência positiva**, sem confundir nenhuma dessas classificações.
- Premissas herdadas desta análise (não decididas aqui): A1 = 30 trades para **afirmação**; efeito mínimo A4 = 0,2%/trade; família global m = 15 (decisão FAM-1 do Atlas); R1 com N = 10.000 simulações (decisão A7/R1 do Atlas); alfa do R1 corrigido 0,05 (critério declarado em `APPROVAL_CRITERIA`; o alfa 0,01/0,04 é provisório e sua recalibração pode deslocar os limiares abaixo — ver revisão integrada §4.8 (pontos em aberto).

## 1. O estado atual (verificado no banco)

### 1.1 As 15 combinações históricas (globais)

| # | Combinação | n | meses c/ trades | Expect. | PF | IC 90% bootstrap | R1 bruto | R1 corr. (×30) | Veredicto atual |
|---|---|---|---|---|---|---|---|---|---|
| 1 | trend_rsi BTC 1h | 379 | 25 | −0,17% | 0,79 | [−0,36%; +0,03%] | 0,51 | 1,00 | sem evidência |
| 2 | trend_rsi_breakout v2 BTC 1h | 224 | 25 | −0,23% | 0,73 | [−0,48%; +0,03%] | 0,74 | 1,00 | sem evidência |
| 3 | macd BTC 1h | 72 | 24 | +0,73% | 1,31 | [−0,59%; +2,14%] | 0,25 | 1,00 | **com evidência** |
| 4 | trend_rsi BTC 1d | 16 | 14 | +5,80% | 2,05 | [−1,71%; +14,91%] | 0,15 | 1,00 | **com evidência** |
| 5 | trend_rsi ETH 1d | 16 | 14 | +3,81% | 1,32 | [−4,55%; +14,32%] | 0,35 | 1,00 | **com evidência** |
| 6 | trend_rsi PETR4 1d | 14 | 13 | −3,58% | 0,19 | [−5,41%; −1,31%] | 0,99 | 1,00 | sem evidência |
| 7 | trend_rsi HGLG11 1d | 13 | 11 | +0,39% | 1,39 | None (11 meses) | 0,56 | 1,00 | **com evidência** |
| 8 | trend_rsi MXRF11 1d | 13 | 11 | +0,35% | 1,45 | None (11 meses) | 0,64 | 1,00 | **com evidência** |
| 9 | trend_rsi VALE3 1d | 12 | 11 | −1,50% | 0,46 | None (11 meses) | 0,77 | 1,00 | sem evidência |
| 10 | macd BTC 1d | 4 | 4 | +13,12% | 2,68 | None (4 meses) | 0,73 | 1,00 | **com evidência** |
| 11 | macd ETH 1d | 4 | 4 | +11,24% | 2,77 | None (4 meses) | 0,42 | 1,00 | **com evidência** |
| 12 | macd HGLG11 1d | 4 | 4 | +1,25% | 3,21 | None (4 meses) | 0,56 | 1,00 | **com evidência** |
| 13 | macd VALE3 1d | 4 | 4 | −0,81% | 0,69 | None (4 meses) | 0,43 | 1,00 | sem evidência |
| 14 | macd MXRF11 1d | 2 | 2 | +4,80% | 3,15 | None (2 meses) | 0,78 | 1,00 | **com evidência** |
| 15 | macd PETR4 1d | 2 | 2 | −6,35% | 0,01 | None (2 meses) | 0,61 | 1,00 | sem evidência |

Fatos que a tabela estabelece:

- **12/15 combinações têm n < 30** (todas as 1d). Só 3 têm n ≥ 30 (as 3 de BTC 1h).
- **9/15 não têm bootstrap** (todas com < 12 meses com trades — `MIN_MONTHS = 12`); as 6 que têm IC têm **todas `ci_low` negativo**.
- **R1 corrigido = 1,00 nas 15** (m = 15, correção ×2m = ×30; o menor R1 bruto é 0,15). Nenhuma combinação histórica passa no critério R1 corrigido < 0,05 — a perna R1, sozinha, já bloqueia qualquer afirmação de vantagem sobre o histórico.
- **PF é finito nas 15** (0,01–3,21). O caso PF `None` (sem perdas) não ocorre no histórico; a regra para ele é prospectiva (ver §2, PF-None).
- O piso de regime (5) é maior que o piso global (0): a inversão do SAMP-1. Um aprendizado "global" existe com 2 trades (MACD MXRF11/PETR4), enquanto uma célula de regime com 4 trades não existe.

### 1.2 Células de regime hoje

25 células existem (combinação × regime com ≥ 1 trade); 13 têm n ≥ 5 e geram aprendizado de regime hoje (28 aprendizados = 15 globais + 13 de regime). Distribuição dos n das células: 1, 1, 2, 2, 2, 2, 2, 3, 3, 4, 4, 4, 5, 9, 9, 11, 12, 14, 14, 17, 55, 60, 94, 164, 285. [Correção Wave 2a, 10/12/2026 (I-15/D-R3-2): eram 26 valores somando 781; o banco tem 25 células somando 779 – cinco células com n = 2, não seis.] Nenhuma célula tem bootstrap próprio (SEL-MIX): todas herdam o IC global sem consulta.

### 1.3 A confusão atual que as 4 classes devem resolver

1. Aprendizado "com evidência de vantagem" com **n = 2 e bootstrap `None`** (MACD MXRF11 1d, seq 28) e com **IC negativo** (MACD BTC 1h, seq 4, ci_low −0,59%).
2. Aprendizado com confiança **`media` dizendo "sem evidência"** (6 casos: seq 1, 2, 3, 7, 8, 9 — TrendRSI BTC 1h e V2, globais e células). `media` sem evidência é o que permite à evolução (EVO-1) propor a partir de nada.
3. R1 e binomial calculados e armazenados mesmo com n = 2, como se fossem avaliação (R1 p = 0,78 com 2 trades; binomial com n = 2 só pode valer 0,25 / 0,50 / 0,75 / 1,00).

## 2. Análise de sensibilidade: pisos candidatos

Regra simulada: `learn()` só grava aprendizado (global, e por consequência as células) para combinação com **n_global ≥ piso**. As células mantêm seu piso próprio de 5 **dentro** das combinações registradas (ver §3.2: sem global registrado, não há célula — um piso de célula não pode vazar aprendizado de uma combinação abaixo do piso global). A coluna "total (piso só no global)" é a leitura recomendada; a coluna "total (piso nos dois)" mostra o que aconteceria se o mesmo piso substituísse também o piso de regime de 5.

| Piso | Globais gravados (de 15) | Células ≥ piso (de 25; hoje 13 com piso 5) | Total: piso só no global (globais + 13 células) | Total: piso nos dois | Combinações globais que somem |
|---|---|---|---|---|---|
| **0** (hoje) | 15 | 25 | 28 | 40 | nenhuma |
| **5** | 9 | 13 | 22 | 22 | 6 MACD 1d: BTC (4), ETH (4), HGLG11 (4), VALE3 (4), MXRF11 (2), PETR4 (2) |
| **10** | 9 | 10 | 22 | 19 | as mesmas 6 MACD 1d |
| **15** | 5 | 6 | 18 | 11 | as 6 MACD 1d + TrendRSI HGLG11 (13), MXRF11 (13), PETR4 (14), VALE3 (12) |
| **20** | 3 | 5 | 16 | 8 | as 10 acima + TrendRSI BTC 1d (16), ETH 1d (16) |
| **30** (= A1) | 3 | 5 | 16 | 8 | as 12 acima (restam só as 3 de BTC 1h) |

Leituras da tabela:

- **Pisos 5 e 10 são idênticos no global histórico** (não há nenhum n global entre 5 e 9). A diferença entre eles está só nas células, se o piso valer para as duas: piso 10 tira 3 células (ETH 1d tendência n = 5; HGLG11 consolidação n = 9; MXRF11 consolidação n = 9).
- **Piso 15 é o primeiro que corta TrendRSI 1d** — e com ele some o caso de evidência negativa mais nítido da base (PETR4, IC todo negativo, §2). Piso 15 também zera a representação de B3/FIIs no registro de aprendizados (sobram só cripto).
- **Pisos 20 e 30 são idênticos no histórico** (não há n global entre 17 e 71). Piso 30 funde existência com afirmação (A1): o registro passaria a conter só combinações que já cumprem o piso de afirmação, e a distinção sem evidência / sem poder quase nunca seria exercida.
- **Nenhum piso corrige o B5.** O MACD BTC 1h (n = 72) sobrevive a todos os pisos ≤ 30 e continuaria "com evidência" pelo veredicto atual (expectância > 0, PF > 1), apesar de IC negativo e R1 corrigido = 1,00. O piso remove ruído de amostra minúscula; só a correção do veredicto (B5) remove a afirmação falsa. As duas correções são independentes e ambas necessárias.

### 2.1 O que muda na classificação em cada piso (com as definições do §2)

Aplicando as 4 classes do §2 aos globais sobreviventes:

| Piso | Globais | Positiva | Negativa | Sem poder | Sem evidência |
|---|---|---|---|---|---|
| 0 (hoje, veredicto corrigido) | 15 | 0 | 3 (TRSI BTC 1h, V2, TRSI PETR4) | 3 (MACD BTC 1h, TRSI BTC 1d, TRSI ETH 1d) | 9 (todos os sem IC) |
| 5 | 9 | 0 | 3 | 3 | 3 (TRSI HGLG11, MXRF11, VALE3) |
| 10 | 9 | 0 | 3 | 3 | 3 |
| 15 | 5 | 0 | 2 (TRSI BTC 1h, V2 — perde PETR4) | 3 | 0 |
| 20 / 30 | 3 | 0 | 2 | 1 (só MACD BTC 1h) | 0 |

Ou seja: pisos 5/10 preservam **todos** os casos classificáveis por IC (3 negativas + 3 sem poder) e descartam só os 6 casos sem IC e sem amostra; piso 15 já descarta evidência negativa real (PETR4); pisos 20/30 descartam também os 2 casos "sem poder" de 1d (BTC/ETH 1d), deixando o registro quase só com BTC 1h.

### 2.2 Por que nenhum piso ≤ 30 dá poder estatístico (U06)

Cálculo em /tmp sobre os retornos reais (aproximação normal, teste unilateral α = 0,05, efeito mínimo A4 = 0,2%/trade):

| Combinação | n | σ/trade | Poder atual p/ δ = 0,2% | n p/ poder 80% | Efeito detectável c/ n = 30 |
|---|---|---|---|---|---|
| trend_rsi BTC 1h | 379 | 2,42% | 0,49 | 904 | 1,10%/trade |
| trend_rsi_breakout BTC 1h | 224 | 2,32% | 0,36 | 834 | 1,05%/trade |
| macd BTC 1h | 72 | 6,37% | 0,08 | 6.267 | 2,89%/trade |
| trend_rsi PETR4 1d | 14 | 4,91% | 0,07 | 3.733 | 2,23%/trade |
| trend_rsi BTC 1d | 16 | 20,43% | 0,05 | 64.510 | 9,27%/trade |
| macd BTC 1d | 4 | 28,04% | 0,05 | 121.514 | 12,73%/trade |

Conclusão: **o piso é higiene de registro, não poder**. Mesmo a maior amostra da base (n = 379) tem poder 0,49 para o efeito mínimo de 0,2%/trade; com σ de 20–28% por trade nas 1d de cripto, poder 80% exigiria dezenas de milhares de trades. A classe "sem poder estatístico" será a classe modal por anos — e isso é honesto. Se Atlas/Kaua acharem isso inaceitável, a alavanca é o efeito mínimo A4 (0,2%/trade), **não** o piso: nenhum piso na faixa 0–30 move o poder de forma relevante. Registrar aqui como ponto de decisão cruzada (não desta seção).

### 2.3 A âncora não-arbitrária: granularidade do binomial sob correção de família

O binomial (p₀ = 0,5, unilateral) é métrica complementar (BIN-1), nunca decisório — mas sua granularidade dá um limite inferior **derivado de números já fixados**, não escolhido: com família m = 15, a correção é ×2m = ×30, e o menor p unilateral possível com n trades (todas vitórias) é (1/2)ⁿ:

| n | menor p | p corrigido (×30) | pode passar < 0,05? |
|---|---|---|---|
| 2 | 0,25 | 1,00 | nunca |
| 4 | 0,0625 | 1,00 | nunca |
| 5 | 0,03125 | 0,94 | nunca |
| 9 | 0,00195 | 0,059 | nunca (por pouco) |
| **10** | 0,00098 | **0,029** | **sim — primeiro n possível** |
| 15 | 0,000031 | 0,0009 | sim |

**n = 10 é o menor n em que até um registro perfeito (100% de vitórias) pode sobreviver à correção de família.** Abaixo de 10, nenhuma combinação pode jamais produzir um p binomial corrigido significativo — o registro nasce estruturalmente incapaz de significância em um dos testes do sistema. Esse é o argumento central da recomendação do §3: o piso não é "10 porque parece razoável", é "10 porque é o primeiro n em que significância corrigida é matematicamente possível". (Se m mudar, o limiar muda junto — a fórmula, não o número, é o que se congela.)

## 3. Definição operacional das 4 classificações

### 3.1 Princípios

1. **Partição exaustiva e sem sobreposição, por precedência fixa.** Toda combinação registrada cai em exatamente uma classe. A ordem de avaliação é: (a) existe IC? (b) IC e demais pernas satisfazem positivo? (c) IC descarta efeito mínimo? (d) resto.
2. **IC é o divisor primário.** Sem intervalo de confiança não há como distinguir "os dados não mostram vantagem" de "os dados não conseguem mostrar nada" — por isso "sem evidência" é definida pela **ausência de IC**, não por um p-valor alto.
3. **Ponto estimado nunca classifica sozinho.** Expectância e PF pontuais, R1 bruto e binomial são descritivos; nenhuma classe positiva ou negativa se apoia neles sem IC.
4. **Falha fechada.** Qualquer perna ausente (`None`, ausente, inválida) reprova a classe que depende dela; nunca é convertida em 0 (`or 0` — I15) nem tratada como "sem perdas = vantagem" (PF-None).
5. **Confiança (`confidence`) deriva da classe, não do n sozinho.** `media`/`alta` só existem para evidência positiva; todas as demais classes são `baixa`. Isso elimina por construção o caso "media sem evidência" (EVO-1).

### 3.2 As 4 classes (escopo global)

**Legenda:** IC 90% do bootstrap = [ci_low, ci_high]; efeito mínimo δ = 0,2%/trade (A4); R1c = R1 corrigido Bonferroni min(1, p·2m), m = 15, N = 10.000 simulações; PF finito = número real (não `None`, não `inf`).

| Classe | Critérios verificáveis (TODOS devem valer) | Rótulo no statement |
|---|---|---|
| **Evidência positiva** | (i) n ≥ 30 (A1); (ii) bootstrap existe e **ci_low > 0**; (iii) **R1c < 0,05**; (iv) expectância > 0; (v) **PF finito e > 1**; (vi) segmento de desenvolvimento ou validação (validação só muda a confiança, §3.4). | "evidência positiva de vantagem" + números (n, IC, R1c, PF) |
| **Evidência negativa** | (i) bootstrap existe; (ii) **ci_high < δ (0,2%/trade)** — o IC inteiro descarta até o efeito mínimo; (iii) n ≥ piso de existência. Não exige n ≥ 30: descartar um efeito pequeno é mais barato que afirmar um. | "evidência negativa: IC 90% descarta efeito ≥ 0,2%/trade" + números |
| **Sem poder estatístico** | (i) bootstrap existe; (ii) **ci_low ≤ 0** (não é positiva); (iii) **ci_high ≥ δ** (não descarta o efeito mínimo — a vantagem pode existir e os dados não conseguem vê-la); (iv) n ≥ piso de existência. Inclui o caso de discordância entre testes: ci_low > 0 mas R1c ≥ 0,05 ou PF ≤ 1 → **sem poder**, nunca positiva (testes em conflito = inconclusivo). | "sem poder estatístico: IC inclui zero e não descarta efeito ≥ 0,2%/trade" + números |
| **Sem evidência** | (i) **bootstrap ausente** (qualquer motivo — ver motivos abaixo); (ii) n ≥ piso de existência. É a classe do "não foi possível calcular incerteza": expectância/PF/R1 exibidos são descritivos e o statement deve dizer isso. | "sem evidência (IC ausente: <motivo>)" + n e motivo |

**Verificação de não-sobreposição (global, com IC existente):** positiva exige ci_low > 0; negativa exige ci_high < δ; sem poder exige ci_low ≤ 0 **e** ci_high ≥ δ. Os três casos cobrem todo o espaço de IC existente sem interseção (ci_low > 0 e ci_high < δ é impossível, pois ci_high ≥ ci_low). Sem IC, só existe "sem evidência". **Nenhuma das 4 classes ficou sem critério verificável** — cada uma tem teste mecânico sobre campos já existentes (`bootstrap_json`, `r1_pvalue`, `metrics_json`, n), sem nenhum campo novo obrigatório.

**Motivos de IC ausente (a registrar no statement/relatório — I13/I14):** `poucos_meses (n_months = X, mínimo 12)`; `sem_trades`; `erro_calculo (<causa>)`; `bootstrap_invalido`. O motivo nunca pode ser omitido: "IC ausente" sem motivo é o defeito I13 repetido.

**Regras de PF (PF-None, PF-inf):** PF `None` (sem perdas) ou `inf` **não** satisfaz a perna (v) da positiva — PF indefinido não é PF > 1. Uma combinação sem perdas e com ci_low > 0 e R1c < 0,05 cai em **sem poder** com motivo "PF indefinido (sem perdas observadas)", até que U04 (IC para PF) exista. PF ≤ 1 com ci_low > 0: idem, sem poder por discordância.

**Binomial:** nunca é perna de nenhuma classe (BIN-1: hipótese nula de 50% inadequada; métrica complementar). Pode ser exibido como contexto, rotulado "complementar, não-decisório". R1 e binomial **não são calculados nem armazenados como avaliação** para n < piso de existência (ou, se armazenados, marcados explicitamente como não-decisórios — a implementação escolhe um dos dois; o teste fixa um, nunca ambos — cf. critério do plano §3.3).

### 3.3 Escopo de regime (células)

**Até U04 existir (bootstrap por célula), nenhuma célula pode ser positiva nem negativa.** Células herdam o IC global hoje (SEL-MIX) — e IC herdado **não conta** para classificar a célula. Regra transitória, explícita:

- Toda célula registrada é **"sem evidência (sem IC próprio)"**, qualquer que seja sua expectância/PF — o statement da célula é descritivo (n, expectância, PF) e carrega o rótulo.
- Após U04 (bootstrap por célula + IC de PF): aplicam-se as mesmas 4 classes com números **da célula** (n_célula, IC_célula, PF_célula). A perna R1 **não se aplica por célula** (o R1 é um teste global por construção — entradas aleatórias sobre a série inteira); a positiva por célula exige as demais pernas (n_célula ≥ 30, ci_low_célula > 0, expectância > 0, PF finito > 1) e o statement declara "R1: n/a por célula". Se Atlas/Kaua quiserem um teste de entradas aleatórias por célula, isso é trabalho novo pré-registrado, não parte desta seção — registrar como ponto aberto (revisão integrada §4.8, item 6).

### 3.4 Confiança (`confidence`) — resolve a confusão atual

| Classe | Confiança |
|---|---|
| Evidência positiva, com avaliação em segmento `validacao` e ci_low > 0 | `alta` (regra atual mantida) |
| Evidência positiva, sem validação | `media` |
| Evidência negativa, sem poder estatístico, sem evidência | **`baixa` — sempre** |

Consequência: desaparece o "media sem evidência" (6 casos hoje) e a evolução (EVO-1) deixa de ter candidatos sem fundamento — ela só vê `media`/`alta`, que passam a existir só com evidência positiva. Uma evidência negativa forte (IC todo negativo, n grande) continua `baixa` em confiança: confiança aqui mede "força para propor investigação de vantagem", não "certeza da conclusão" — a certeza da negativa vive na classe e nos números, não no enum. Se Atlas/Kaua quiserem um enum separado para força da negativa, é decisão nova (revisão integrada §4.8, item 5).

### 3.5 Reclassificação do histórico (veredicto corrigido, piso 0 — antes de aplicar qualquer piso)

| Combinação global | Classe corrigida |
|---|---|
| trend_rsi BTC 1h (379) | evidência negativa (IC [−0,36%; +0,03%], ci_high < 0,2%) |
| trend_rsi_breakout v2 BTC 1h (224) | evidência negativa (IC [−0,48%; +0,03%]) |
| macd BTC 1h (72) | sem poder estatístico (IC inclui 0; ci_high 2,14% ≥ 0,2%) |
| trend_rsi BTC 1d (16) | sem poder estatístico (IC [−1,71%; +14,91%]) |
| trend_rsi ETH 1d (16) | sem poder estatístico (IC [−4,55%; +14,32%]) |
| trend_rsi PETR4 1d (14) | evidência negativa (IC [−5,41%; −1,31%], todo negativo) |
| demais 9 (sem IC) | sem evidência (motivo: poucos_meses) |
| **Positiva** | **0 de 15** |

Os 14 aprendizados "com evidência" do B5 viram: **3 sem poder + 11 sem evidência, 0 positiva** (os 5 de regime são sem evidência por falta de IC próprio, §3.3). Os 6 "media sem evidência" viram: 2 negativas (globais TRSI BTC 1h e V2) + 4 sem evidência (células). Nada disso reescreve o banco: a reclassificação histórica é feita pela **errata B5** (append-only), não por edição — esta tabela é o conteúdo a erratar, não a errata em si.

## 4. RECOMENDAÇÃO — piso 10 (RECOMENDAÇÃO, não decisão)

> **RECOMENDAÇÃO (não decisão): piso mínimo de existência de 10 trades em `learn()`.** A decisão final do valor — e de quem decide — pertence a Kaua/Atlas (revisão integrada §4.8, item 1). Esta seção justifica a recomendação; não a congela.

### 4.1 O que o piso 10 preserva e o que descarta

- **Preserva 9/15 globais e 13/13 células atuais** (22 aprendizados, contra 28 hoje): todos os casos com IC classificável (3 negativas + 3 sem poder) e os 3 casos 1d sem IC mas com n ≥ 12 (HGLG11, MXRF11, VALE3 — TrendRSI).
- **Descarta 6/15 globais, todos MACD 1d (n = 2–4)**, e nenhuma célula (o piso de célula fica em 5 — a §4.2 desta seção foi perdida, ver nota em §4.1; o ponto está na revisão integrada §4.8, item 1). Os 6 descartados são exatamente os casos em que R1/binomial são ruído (R1 p = 0,42–0,78 com 2–4 trades; binomial com n = 2 só assume 4 valores) e em que o bootstrap é estruturalmente impossível (2–4 meses < 12).
- **Nada é apagado.** Avaliações, trades e contextos dos 6 descartados permanecem no banco; eles apenas não geram aprendizado — e reaparecem como aprendizado as
> **NOTA DE PERDA – correção Wave 2a, 10/12/2026 (I-16/D-R3-1):** a §4.2
> (piso de célula) e a §5 (pontos em aberto) desta seção 3 foram perdidas na montagem
> do documento: a linha original continha literalmente `...[truncated 6019 chars]` e o
> conteúdo não existe em nenhum outro arquivo (busca exaustiva: 1 único commit deste
> arquivo, `104bc33`; todas as cópias no workspace idênticas, com o mesmo corte; sem
> stash ou outro branch com versão anterior). O conteúdo NÃO foi reconstruído – nada
> aqui foi inventado. Os pontos em aberto estão cobertos em
> `docs/REVISAO_INTEGRADA_ETAPA3.md` §4.8 (7 itens); as referências internas desta
> seção a "§4.2" e "§5" foram redirecionadas para lá. A §4.1 acima está intacta.

---

# 4. Impactos das decisões sobre avaliações históricas


**Status:** RASCUNHO — preparação, não implementação. Nada foi alterado: nenhum código,
nenhum teste, nenhum dado, nenhum commit, nenhuma escrita no banco real. Holdout fechado.
**Base:** HEAD `eb128c9`. Banco real consultado somente em `mode=ro`
(`storage/memory/orion_memory.sqlite`). Cálculos em `/tmp/resposta_atlas/calculos_impactos.txt`.
**Fontes:** `docs/DIAGNOSTICO_ATUALIZACAO_ORION.md` (§2, §5, §6),
`docs/PLANO_ATUALIZACAO_ORION.md` §3, `docs/RELATORIO_FASE3.md` §5.3,
`docs/FASE4_ARQUITETURA_TECNICA.md` (§3.4, §8.1–§8.5), `learning/selector.py`
(`check_criteria`, `MIN_WF_WINDOWS = 6`).

## Princípio central (vale para as 12 decisões)

**NENHUMA avaliação histórica é reescrita.** Os 15 experimentos, as 15 avaliações,
os 779 trades, os 28 aprendizados, as 17 hipóteses, as 7 recomendações e os
21.923 registros das 15 tabelas append-only permanecem exatamente como foram gravados,
com os mesmos hashes. O que cada decisão muda é, conforme o caso:

- **nada** (só a leitura futura muda);
- **registro novo append-only** (errata, revogação, decisão de governança, relatório
  consolidado) que aponta para o registro antigo sem tocá-lo; ou
- **reinterpretação documentada** (um número antigo passa a ser lido com outro rótulo,
  com o valor original preservado e a reinterpretação registrada à parte).

Qualquer "recorrigição" ou "reaplicação" mencionada abaixo é um **cálculo novo sobre
cópia ou sobre valores já gravados**, cujo resultado vive num registro novo — nunca
um UPDATE no registro antigo. Se um dia um valor for recalculado (ex.: R1 com
N = 10.000), ele será um **novo experimento/avaliação**, com nova identidade, e o
antigo continuará lá, marcado como calculado sob as regras antigas.

**Resposta curta, antecipada:** nenhum veredito histórico muda com as 12 decisões.
Nenhum número histórico muda de fato (ver §13 e a tabela-resumo). O detalhamento
decisão por decisão está abaixo — incluindo dois achados de verificação que não
mudam vereditos, mas precisam constar do registro (§12, "Achados").

---

## 1. Governança — Atlas assume a auditoria; Kaua mantém a autoridade final

**O que muda**

- Só documentação e processo. As 9 menções com função de gate ao veredito do Luffy
  em `docs/FASE4_ARQUITETURA_TECNICA.md` (§1.4, §9.1, §9.5 nº 2 e demais) e a
  menção em `docs/RELATORIO_FASE3.md:299` passam a apontar para o Atlas como auditor
  (a partir de 08/12/2026), por decisão humana registrada (quem decide, quando, com
  qual escopo). Nenhum arquivo de código muda: verificado que não existe gate do
  Luffy em `learning/`, `core/` ou `strategies/` (diagnóstico §1, §2 G-LUFFY).
- O processo de auditoria da Fase 4 §4.9.2 (manifesto gerado por script, recibo hash
  por hash, ordem resistente a corte, teste de truncamento, partes numeradas) continua
  válido e inalterado — só mudam o destinatário/canal (Atlas, já no canal do ChatGPT
  usado pela equipe) e o nome do auditor no recibo.

**O que NÃO muda**

- **O veredito NÃO VERIFICADO da Fase 3 não desaparece.** Ele continua sendo o estado
  da auditoria independente da Fase 3. A Fase 3 não será "declarada concluída" sem
  nova revisão do Atlas. Nenhum resultado da Fase 3 ganha ou perde validade por
  trocar o auditor: os números são os mesmos; só quem os audita daqui em diante muda.
- Nenhum estado da biblioteca muda (trend_rsi v1.0.0 REPROVADA, macd v1.0.0
  EM INVESTIGACAO, trend_rsi_breakout v2.0.0 REPROVADA — conferido no banco).
- Nenhuma das 7 recomendações (`ficar_de_fora`, 7/7) muda.

**Como fica registrado:** reinterpretação documentada — edição dos dois documentos
citando a decisão humana que substitui o gate (data + referência), com o estado
NÃO VERIFICADO da Fase 3 declarado explicitamente no texto. Nenhum registro no banco.

---

## 2. B5 — Correção condicionada ao texto canônico; as 14 erratas e as 2 hipóteses motoras

**O que muda**

- **Revogado (por errata, nunca por edição): a afirmação "com evidência de vantagem"
  nos 14 aprendizados.** São 14 novos `LearningRecord`s de correção ("errata B5"),
  um por aprendizado afetado, + 1 `AnalysisReport` consolidado citando os 14
  `learning_id`s. Hoje: `correction_of` é NULL em 100% de trades/evaluations/contexts,
  `learnings` **nem tem coluna `correction_of`** (verificado no esquema) e
  `analysis_reports` tem **0 linhas** — nenhuma errata existe ainda.
- Os 14 aprendizados afetados (diagnóstico §5, conferidos no banco — todos com
  R1 p > 0,05, entre 0,15 e 0,78):

  | seq | learning_id | Combinação | Subclasse |
  |---:|---|---|---|
  | 4 | `213ce6d1-66b3-4178-9093-bb01fe4197e8` | macd BTC 1h (global), 72 trades, PF 1,31 | B — IC negativo (ci_low −0,0059, 24 meses) |
  | 5 | `a05653f3-4cae-489c-909d-388f3bc36ae9` | macd BTC 1h (consolidacao), 55 trades, PF 1,12 | B — herda IC global −0,0059 |
  | 6 | `589a37db-4927-4ce2-8c3c-cad982ea89c9` | macd BTC 1h (tendencia), 17 trades, PF 2,07 | B — herda IC global −0,0059 |
  | 10 | `14801a34-9480-4a97-9f57-6b2025b6dbea` | trend_rsi BTC 1d (global), 16 trades, PF 2,05 | B — IC negativo (ci_low −0,0171, 14 meses) |
  | 11 | `418798c7-6b4d-4db3-9dea-e3a82d591e79` | trend_rsi BTC 1d (consolidacao), 14 trades, PF 2,41 | B — herda IC global −0,0171 |
  | 12 | `e4d6161e-84b8-4d5c-a6e8-ef9df3ebde42` | macd BTC 1d (global), 4 trades, PF 2,68 | A — bootstrap `None` (4 meses) |
  | 13 | `042a8a87-304f-433d-a98c-75c6a1fb9562` | trend_rsi ETH 1d (global), 16 trades, PF 1,32 | B — IC negativo (ci_low −0,0455, 14 meses) |
  | 14 | `42d2ddd7-0aff-41b5-b17a-deeb09c30d1a` | trend_rsi ETH 1d (tendencia), 5 trades, PF 2,14 | B — herda IC global −0,0455 |
  | 15 | `0e5c301e-f135-4c51-b72e-c35b6954bdea` | trend_rsi ETH 1d (consolidacao), 11 trades, PF 1,21 | B — herda IC global −0,0455 |
  | 16 | `06ba0c52-bfa8-4666-b88f-63ecafb7b455` | macd ETH 1d (global), 4 trades, PF 2,77 | A — bootstrap `None` (4 meses) |
  | 23 | `1dd09e31-c3b5-4513-9fd5-2bf828f5c9f8` | trend_rsi HGLG11 1d (global), 13 trades, PF 1,39 | A — bootstrap `None` (11 meses) |
  | 25 | `92259481-1d5c-41ec-8d26-bccd8fba4206` | macd HGLG11 1d (global), 4 trades, PF 3,21 | A — bootstrap `None` (4 meses) |
  | 26 | `ac2fe96b-453a-403e-9bec-3b8ba6bcc9bb` | trend_rsi MXRF11 1d (global), 13 trades, PF 1,45 | A — bootstrap `None` (11 meses) |
  | 28 | `cbc86d03-1d4a-4cb0-9528-c12cdce3c078` | macd MXRF11 1d (global), 2 trades, PF 3,15 | A — bootstrap `None` (2 meses) |

  Subclasse A (6 globais): bootstrap `None` — meses recalculados de `trades.entry_time`:
  4, 4, 11, 4, 11, 2 — todos < 12 (`MIN_MONTHS`). Subclasse B (8): IC 90% negativo.
  **Base verificada:** 9/15 avaliações com `bootstrap_json` NULL (60%); as 6 com IC
  têm **todas** `ci_low` negativo (−0,0036 a −0,0541). Nenhum `ci_low > 0` no banco.
- **As 2 hipóteses motoras são retiradas como propostas válidas** (não apagadas):
  `hypotheses` seq 16 (`bba78816-0490-40ad-8636-13d4b80682ca`, macd BTC 1h global)
  e seq 17 (`c921fdcc-b3d7-4bd7-9356-b8e8f9179f09`, macd BTC 1h consolidacao),
  ambas `origin='motor'`. Nascem dos aprendizados seq 4–5 com `ci_low` −0,0059
  **sem citá-lo**, contradizendo os `APPROVAL_CRITERIA` que exigem IC > 0. A premissa
  é falsa; o texto da hipótese ("validar em validação") estava corretamente hedged,
  mas a premissa não. A retirada é registrada (novo registro apontando para as
  hipóteses seq 16–17); os textos originais permanecem legíveis na cadeia.
- Efeito colateral correto, a registrar: após B5 + EVO-1/EVO-2, **nenhum** dos 28
  aprendizados atuais sobrevive aos filtros de proposta da evolução — uma rodada de
  `propose_from_learnings` sobre o banco atual geraria 0 propostas. Isso não apaga
  nada; só registra que o motor, hoje, não tem de onde propor.

**O que NÃO muda (preservado)**

- **Os números pontuais permanecem como estavam.** Expectância e PF de cada um dos
  14 aprendizados não são tocados: ex. seq 12 mantém "4 trades, expectância 13,12%,
  PF 2,68, R1 p=0,73" — o que a errata retira é só a frase "com evidência de vantagem"
  (e, nos casos da subclasse A, registra que não havia IC; nos da B, que o IC era
  negativo). Os R1 p-valores brutos gravados (0,15–0,78) também permanecem.
- Os 14 aprendizados "sem evidência de vantagem" não são afetados pela errata.
- Os estados da biblioteca não mudam (o MACD continua EM INVESTIGACAO; a errata
  retira a *afirmação de vantagem*, não o estado de investigação — que veio da EXP-1,
  não do motor).
- O seletor continua 7/7 `ficar_de_fora`: ele já falhava fechado corretamente
  (exige `ci_low > 0`); a errata confirma o acerto dele, não o corrige.

**Como fica registrado:** append-only — 14 `LearningRecord`s de correção + 1
`AnalysisReport` consolidado citando os 14 `learning_id`s. O texto canônico das
erratas precisa de pré-aprovação humana antes da execução do script one-shot
(decisão do Atlas nº 2, condicionada ao texto canônico). Atenção — ver §12, achado 2:
o plano (§3.3 B5) prevê `correction_of` preenchido nos 14 registros, mas a tabela
`learnings` **não tem essa coluna**; o vínculo da errata com o original deve viver
em `evidence_refs_json` e/ou no `AnalysisReport`, não numa coluna inexistente.

---

## 3. H1 — Opção A: cargas passadas como fato histórico

**O que muda**

- Passa a existir um **registro append-only declarando o fato**: a primeira carga da
  Fase 3 (08/12/2026, checkpoint `67a164b8-38a1-45bb-8b3c-1407e0c0214d`, publicação
  `df1328c9a1e4dd1d3d00d79d4e876b31edc96fb2`) leu o período de 4 anos
  (`scripts/primeira_carga_fase3.py:240-244`, `period="4y"` + `split_development`
  direto) **sem `open_holdout`**, sem aprovação e sem consumo — contornando a
  governança de acesso ao holdout. O registro declara o porquê (o caminho de carga
  foi desenhado antes do guard existir nesse caminho) e a **proibição de repetição**:
  daqui em diante, todo script que leia o período de 4 anos exige `open_holdout`
  com aprovação e consumo único.
- Os testes de regressão que leem `history_4y/` são reescritos para **fixtures
  sintéticas** (opção prevista no plano §3 H1, item ii) ou passam a rodar somente sob
  sessão de holdout aberta com aprovação — a escolha entre as duas vias é da
  implementação, mas o efeito sobre o histórico é o mesmo: o caminho sem guard
  deixa de existir.

**O que fica registrado como fato histórico (preservado, sem reescrita)**

- As **21.923 linhas** nas 15 tabelas append-only (21.927 em 17 tabelas, com
  `schema_meta: 2` + `sqlite_sequence: 2`) — conferido no banco: contexts 21.014,
  trades 779, learnings 28, evaluations 15, experiments 15, hypotheses 17,
  hypothesis_states 17, recommendations 7, performance 15, approvals 3, versions 3,
  states 3, integrity_reports 7, approval_consumptions 0.
- Os **resultados EXP-1/EXP-2 reexecutados** no desenvolvimento (RELATORIO_FASE3 §5.3):
  BTC 1h TrendRSI 379 trades, −53,64%, PF 0,79, R1 p=0,5055, WF 1/6; MACD 72 trades,
  +48,27%, PF 1,31, R1 p=0,2517, WF 2/6; V2 224 trades, −44,31%, PF 0,73,
  R1 p=0,7433, WF 2/6; e as demais 12 combinações. A reexecução teve zero erros de
  regressão a 1e-9 — esse fato permanece válido como fato histórico.
- As 3 aprovações-semente sem vínculo continuam sem autorizar nada novo; os 0 consumos
  em `approval_consumptions` permanecem 0 — a opção A **não** inventa retroativamente
  uma sessão/consumo que não existiu.

**O que os testes de regressão perdem ao virar fixtures sintéticas — e o que ganham**

- **Perdem:** (a) a regressão sobre dados reais — hoje os testes
  `test_exp2_breakout.TestBreakoutOnRealData` e
  `test_learning_lab.TestRegressaoExp1Exp2` (e, na cópia sem `storage/`, os 9 erros
  de `test_exp0_audit`/`legacy`/`signals`/`warmup`, diagnóstico §6) só passam com
  os arquivos reais; com fixtures, um bug que só aparece nos dados reais
  (ex.: os 10 candles BTC 1h com volume zero, Q1) deixa de ser detectado por teste;
  (b) a reexecutabilidade da prova de 1e-9 — a reprodução exata de EXP-1/EXP-2
  deixa de ser rodável a partir do repo limpo; (c) a cobertura de borda real
  (warm-up/corte sobre séries reais).
- **Ganham:** (a) executabilidade sem acesso ao holdout — suíte completa roda em
  clone limpo e em CI, sem exceção de governança; (b) determinismo e velocidade
  (fixtures pequenas, sem I/O de 4 anos); (c) fim da dependência de arquivos
  ignorados pelo git (`storage/*`) para a suíte passar.
- **O que NÃO se perde:** a evidência de que a reprodução aconteceu. O relatório
  `storage/reports/primeira_carga_fase3_2026-12-08.json`, o log de suíte 580/580 e
  os hashes do checkpoint permanecem arquivados (padrão Fase 4 §4.9.2 item 8:
  hashes + relatório de execução arquivado substituem o teste reexecutável).
  A perda é de *reexecutabilidade futura*, não de *prova passada*.

**A exceção histórica, visível permanentemente**

- O registro da opção A fica **permanente na cadeia**: qualquer auditor futuro que
  leia a cadeia encontra, lado a lado, (i) as 21.923 linhas geradas sem sessão e
  (ii) a declaração de que a governança foi contornada uma vez, por quê, e que não
  se repetirá. A exceção não é apagada quando o caminho for fechado — é isso que a
  distingue de uma reescrita.
- Consequência prática a registrar junto: o zip `pacote-fase3-luffy.zip` distribuído
  contém **19 entradas `storage/history_4y/`** (7 CSVs + 7 JSONs, diagnóstico §2 H1).
  O artefato distribuído não pode ser "desdistribuído"; o registro declara esse fato
  e proíbe `history_4y/` em pacotes futuros (verificação: `unzip -l pacote.zip |
  grep history_4y` vazio).

**O que NÃO muda:** nenhum número, nenhum estado, nenhuma recomendação. A opção A
valida as cargas como fato consumado; não as revalida nem as invalida.

**Como fica registrado:** append-only — 1 registro de governança (decisão D-§8-3,
opção A) + a proibição de repetição como regra testável (teste
`test_load_4y_sem_sessao_recusado` no plano). Nenhum UPDATE no banco.

---

## 4. A7 / R1 — N de 1.000 para 10.000 simulações; alfa 0,01/0,04 provisório

**Remissão:** os cálculos detalhados do R1/A7 com N = 10.000 (recomputação dos
p-valores, derivação de seed, m máximo suportado por marco) são do item 2
(especialista de R1/A7). Aqui, só o impacto interpretativo sobre o histórico —
com a aritmética dos pisos, já verificada no diagnóstico §2 A7-1, reproduzida
abaixo a partir dos valores gravados.

**O que muda (na interpretação; nada nos registros)**

- O piso do R1 cai de `1/1001 ≈ 0,000999` para `1/10001 ≈ 0,000100`. Com a família
  corrigida m = 15 (§5), o menor p corrigido alcançável passa de
  `30/1001 ≈ 0,0300` para `30/10001 ≈ 0,0030`.
- Consequência: o marco de 12 meses (A7 exige p corrigido < 0,01) deixa de ser
  **insatisfazível por construção** e passa a ser **satisfazível em princípio**
  (0,0030 < 0,01). O marco de 24 meses (< 0,04) já era satisfazível com N = 1.000
  (0,0300 < 0,04) e continua sendo. Com N = 10.000, o m máximo suportado é 50 no
  marco de 12 meses e 200 no de 24 meses (antes: 5 e 20).
- O alfa 0,01/0,04 é **provisório** e será recalibrado antes do congelamento — ou
  seja, nem os limiares futuros estão congelados, quanto mais os vereditos passados.

**O que NÃO muda — algum veredito histórico muda? Não.**

- **Nenhum.** Todos os 15 R1 p-valores brutos gravados são > 0,05 (o menor é 0,1528,
  TrendRSI BTC 1d; ver §5) — e todos os corrigidos já são 1,0 (ver §5). Não existe
  nenhum veredito histórico baseado em R1 que esteja perto de qualquer limiar
  (0,05, 0,04 ou 0,01): o mais próximo está a uma ordem de magnitude de distância.
  Mudar o piso não resgata nem condena ninguém, porque ninguém estava perto do piso.
- Os p-valores gravados foram calculados com N = 1.000, seeds 42/1042 (conferido:
  `r1_n_sims = 1000` nas 15 avaliações). Eles **permanecem** como calculados sob
  N = 1.000. A mudança de N **muda a derivação de seed**
  (`lab.py:377`: `r1_seed = seed_base + offset * r1_n_sims`) — logo, reexecutar com
  N = 10.000 produz p-valores *diferentes* (outros sorteios), não os mesmos valores
  com mais precisão. Qualquer valor com N = 10.000 será um **novo cálculo, novo
  registro**, nunca uma "correção" do valor antigo.
- A EXP-2 está encerrada; o critério 5 dela (binomial, não R1) não é tocado por esta
  decisão.

**Como fica registrado:** reinterpretação documentada — o doc da Fase 4 §8.1 (A7)
e o §4.5.3 passam a declarar N = 10.000, alfa provisório 0,01/0,04 e a recalibração
pendente antes do congelamento. Nenhum registro no banco.

---

## 5. FAM-1 — Família única m = 15 (V2 entra na família global)

**O cálculo (feito agora, sobre os valores gravados; não é reescrita)**

`p_corrigido = min(1, p_bruto × 2m)`. Recorrigição completa das 15 avaliações
(valores brutos conferidos no banco; `family_m` registrado: 14 em todas, exceto V2
com m = 1):

| Combinação | p bruto | p corr. (m=1) | p corr. (m=14, registrado) | p corr. (m=15) |
|---|---|---:|---:|---:|
| trend_rsi BTC 1d | 0,1528 | 0,3057 | 1,0 | **1,0** |
| macd BTC 1h | 0,2517 | 0,5035 | 1,0 | **1,0** |
| trend_rsi ETH 1d | 0,3457 | 0,6913 | 1,0 | **1,0** |
| macd ETH 1d | 0,4246 | 0,8492 | 1,0 | **1,0** |
| macd VALE3 1d | 0,4256 | 0,8511 | 1,0 | **1,0** |
| trend_rsi BTC 1h | 0,5055 | 1,0 | 1,0 | **1,0** |
| macd HGLG11 1d | 0,5564 | 1,0 | 1,0 | **1,0** |
| trend_rsi HGLG11 1d | 0,5624 | 1,0 | 1,0 | **1,0** |
| macd PETR4 1d | 0,6144 | 1,0 | 1,0 | **1,0** |
| trend_rsi MXRF11 1d | 0,6364 | 1,0 | 1,0 | **1,0** |
| macd BTC 1d | 0,7283 | 1,0 | 1,0 | **1,0** |
| **trend_rsi_breakout (V2) BTC 1h** | **0,7433** | 1,0 | — (nunca corrigida com 14) | **1,0** |
| trend_rsi VALE3 1d | 0,7692 | 1,0 | 1,0 | **1,0** |
| macd MXRF11 1d | 0,7842 | 1,0 | 1,0 | **1,0** |
| trend_rsi PETR4 1d | 0,9940 | 1,0 | 1,0 | **1,0** |

**Respostas diretas**

- **O veredito DESCARTADA da V2 muda? Não.** A V2 (trend_rsi_breakout v2.0.0) já
  estava REPROVADA na biblioteca desde a EXP-1, e o R1 recorrigido é 1,0 — o mesmo
  valor que já resultava da correção leniente com m = 1 (0,7433 × 2 = 1,4866 → 1,0).
  A recorrigição não muda nem o número nem o estado.
- **O MACD BTC 1h muda? Não.** Bruto 0,2517 → corrigido 1,0 com m = 15 (com m = 14
  já era 1,0: 0,2517 × 28 = 7,05 → 1,0). O estado EM INVESTIGACAO não muda — e,
  como mostra o §2, as 2 hipóteses motoras que dele derivaram são retiradas por
  B5 (IC negativo), não por FAM-1.
- **A recorrigição resgata alguém? Não — e o motivo é aritmético, não de opinião.**
  O menor p bruto de toda a família é 0,1528; com m = 15, o fator é ×30, e
  0,1528 × 30 = 4,58 → 1,0. **Todos os 15 p-valores corrigidos já eram 1,0 com
  m = 14, e continuam 1,0 com m = 15.** A família estava errada (a V2 recebia
  correção 15× mais leniente que as demais), mas o erro não alterou nenhum número
  corrigido nem nenhum veredito — porque nenhum p bruto estava nem perto da
  significância. O erro é real e precisa do livro-razão (U17) para o futuro; o
  passado, numericamente, é insensível a ele.

**O que muda**

- O *entendimento* do erro: fica documentado que a família não era única na prática,
  que a V2 pertence à família global (m = 15), e que o livro-razão (U17) passa a ser
  a fonte do `m` — nenhuma avaliação futura declara `family_m` solto.
- O seletor passa a rejeitar `family_m` inconsistente com o livro-razão da janela
  (além de já rejeitar `family_m` ausente — falha fechado hoje).

**O que NÃO muda**

- Nenhum `family_m` gravado é editado (14 avaliações com m = 14, V2 com m = 1
  permanecem como registro do que foi declarado na época). A recorrigição acima é
  uma **tabela de reinterpretação** neste documento, não uma alteração no banco.
- Nenhum p-valor bruto muda; nenhum p corrigido muda (todos 1,0 antes e depois);
  nenhum estado de biblioteca muda; nenhuma recomendação muda.
- `scripts/reevaluate_lab.py` (binomial ×14) e `run_exp2.py` (R1 bruto, binomial ×1)
  continuam como estão no histórico; se forem corrigidos, a correção vale para
  execuções futuras — os números que eles já reproduziram ficam como fato histórico.

**Como fica registrado:** reinterpretação documentada — esta tabela + o registro do
livro-razão U17 (tabela nova append-only, futura). Nenhum UPDATE no banco.

---

## 6. SEL-1 — Opção B (walk-forward proporcional: ≥ 4 janelas e ≥ 2/3 das janelas)

**Aplicação do novo critério aos walk-forwards históricos de 6 janelas (1h)**

Critério antigo (`selector.py:230-233`): `wf_windows == 6` E `wf_windows_pf_gt_1 >= 4`.
Critério novo (opção B): `wf_windows >= 4` E `wf_windows_pf_gt_1 >= ceil(2/3 × wf_windows)`.
Para 6 janelas, a opção B exige ≥ 4 aprovações — igual ao antigo em número, mas sem
o `== 6`.

| Combinação | WF histórico | Antigo (== 6 e ≥ 4) | Opção B (≥ 4 e ≥ 2/3) |
|---|---|---|---|
| BTC 1h TrendRSI | 1/6 | **não** (1 < 4) | **não** (1 < 4) |
| BTC 1h MACD | 2/6 | **não** (2 < 4) | **não** (2 < 4) |
| BTC 1h V2 | 2/6 | **não** (2 < 4) | **não** (2 < 4) |

**Passam em ≥ 4 e ≥ 2/3? Não — nenhuma das três.** O critério 4 já falhava para as
três sob a regra antiga e continua falhando sob a opção B. Como a aprovação é
conjuntiva e o seletor estava 7/7 `ficar_de_fora`, **nenhum veredito muda**.

**O que o critério exigiria no segmento de 4 anos com 14 janelas**

- O segmento de 4 anos BTC 1h tem n ≈ 35.040 linhas → `floor((n−6730)/2160)+1` =
  **14 janelas** (diagnóstico §2 SEL-1). Sob a opção B: **≥ 10 aprovações**
  (ceil(2/3 × 14) = ceil(9,33) = 10) e ≥ 4 janelas (redundante aqui).
- **Atenção:** um WF de 14 janelas **nunca foi calculado**. Os `wf_windows` gravados
  nas 15 avaliações são 6 (1h), 3 ou 2 (1d) — vieram do WF sobre o segmento de
  desenvolvimento truncado, não do segmento de 4 anos. Não há, portanto, nenhum
  resultado 14-janelas para "reavaliar": um WF de 14 janelas seria um **cálculo novo**,
  não uma reinterpretação, e só faria sentido como experimento novo pré-registrado —
  não como revisão do passado. O diagnóstico já registra que o critério antigo
  falhava *sempre* no segmento de 4 anos (14 ≠ 6); a opção B torna o critério
  satisfazível nesse segmento (14/14 passaria), sem mudar nenhum resultado existente.

**E as séries 1d — quantas janelas elas têm hoje?**

Conferido no banco (`experiments.result_summary_json`):

| Série 1d | Janelas hoje | PF > 1 | Passa na opção B? |
|---|---|---:|---:|
| BTC 1d (TrendRSI / MACD) | 3 | 2 / 2 | **não** — 3 < 4 janelas |
| ETH 1d (TrendRSI / MACD) | 3 | 2 / 1\* | **não** — 3 < 4 janelas |
| PETR4 (TrendRSI / MACD) | 2 | 0 / 0 | **não** |
| VALE3 (TrendRSI / MACD) | 2 | 1 / 1 | **não** |
| HGLG11 (TrendRSI / MACD) | 2 | 2 / 1 | **não** |
| MXRF11 (TrendRSI / MACD) | 2 | 2 / 2 | **não** |

\* Ver §12, achado 1: o RELATORIO_FASE3 §5.3 diz MACD ETH 1d WF 2/3; o banco diz 1/3.
Em qualquer dos dois valores, a conclusão é a mesma (falha pelo piso de 4 janelas).

**Consequência a registrar:** sob a opção B, **nas avaliações registradas
(segmento de desenvolvimento, WF 250/125), nenhuma série 1d passa no critério
de walk-forward** — o máximo é 3 janelas, abaixo do piso de 4. No segmento de
4 anos, as 1d atingiriam 4–7 janelas (1d cripto 7; 1d B3 4, no limite) – a
"impossibilidade" vale só para as avaliações registradas, não em princípio.
[Reformulação Wave 2a, 10/12/2026 (E4/P-51(d)); ver revisão §6.3.]
Mesmo HGLG11/MXRF11 com 2/2 janelas com PF > 1 falham pelo piso, não pela proporção.
Isso é coerente com a arquitetura da Fase 4 (§8.1 A8), que **substitui** o WF por
estabilidade em blocos trimestrais (PF > 1 em ≥ 3 de 4 blocos) justamente porque o
WF é inviável/arbitrário em 1d (WF-1: 1d B3 exigiria 69,6 anos para 6 janelas).
A opção B conserta o caso 1h/14-janelas; o caso 1d continua sem critério WF
satisfazível — e a resposta arquitetural é o A8, não um afrouxamento do piso.

**O que NÃO muda:** nenhum `wf_windows` gravado é editado; nenhum veredito muda;
o seletor continua 7/7 `ficar_de_fora`. O reparo `==` → proporcional vale para
avaliações futuras; as 15 avaliações existentes, se reavaliadas pelo novo critério,
dão o mesmo veredito no critério 4 (falha).

**Como fica registrado:** reinterpretação documentada — esta seção + a constante do
novo critério (`criterios-v1` → nova versão, nunca edição do valor congelado).
Nenhum UPDATE no banco.

---

## 7. SEL-2 — Reprovação via `evidence_summary`, sem ampliar o enum (C6)

**O que muda**

- **Nada no histórico; tudo no futuro.** Hoje `check_criteria` só devolve
  `aprovada` / `sem_evidencia` (`learning/selector.py`, verificado no código) e
  as 7 recomendações gravadas são todas `ficar_de_fora` com
  `evidence_summary = {"motivo": "sem evidencia", ...}`. **Nenhuma reprovação
  explícita existe** — nem no seletor, nem nas recomendações, nem na biblioteca
  (os estados REPROVADA de trend_rsi e V2 vieram da EXP-1, decisão humana, não do
  seletor).
- O que a implementação criará de novo: um `check_criteria_forward` que, em estágio
  F3 (IC disponível), devolve o terceiro resultado — `reprovar` — quando **um** dos
  critérios R1–R4 (§8.2) for preenchido integralmente (IC todo negativo; PF < 0,8;
  drawdown ≥ 50%; 0/4 blocos com PF > 1 e expectância < 0), mapeado **sem mudar o
  contrato C6**: `action="ficar_de_fora"` + `evidence_summary.decision="reprovar"`.
  A reprovação passa a existir como *resultado possível do seletor forward* — coisa
  que hoje não existe em código.

**Alguma reprovação histórica passa a existir? Não.**

- A decisão do Atlas **não** aplica R1–R4 retroativamente ao desenvolvimento. Os
  critérios R1–R4 são critérios *forward*, estágio F3, e a Fase 4 §8.4 proíbe
  expressamente usar desempenho em desenvolvimento para reprovar no forward
  (assim como proíbe aprovar). Aplicá-los ao dev seria reescrever o passado com
  critérios que não existiam quando os dados foram avaliados.
- Para evitar qualquer ambiguidade, registra-se aqui o teste hipotético (diagnóstico
  apenas — **não é veredito, não gera registro**): se R1–R4 fossem aplicados aos
  números de desenvolvimento, TrendRSI BTC 1h preencheria R2 (PF 0,79 < 0,8, n=379,
  25 meses) e R3 (drawdown 57,74% ≥ 50%, n=379), e a V2 preencheria R2 (PF 0,73 <
  0,8, n=224, 25 meses). **Isso não muda nada**, por dois motivos: (i) a aplicação
  é proibida (§8.4); (ii) ambas as estratégias **já estão REPROVADA** na biblioteca
  desde a EXP-1 — o hipotético apenas corroboraria estados que já existem, nunca
  criaria um novo. Nenhuma outra combinação preencheria R1–R4 nem hipoteticamente
  (ex.: TrendRSI PETR4 1d tem IC todo negativo, ci_high −0,0131, mas n=14 < 30,
  logo não preenche R1; R4 não é avaliável no dev porque os blocos A8 não existem
  lá). O MACD BTC 1h não preenche nenhum (PF 1,31; DD 36,48%; ci_high +0,0214).

**O que NÃO muda:** nenhum estado de biblioteca, nenhuma recomendação, nenhum
`evidence_summary` gravado. As 7 recomendações `ficar_de_fora` continuam sendo
"sem evidência" — não viram "reprovadas" retroativamente.

**Como fica registrado:** nada no histórico; a implementação futura cria o caminho
(novo `check_criteria_forward` + teste `test_reprovar_mapeado_sem_mudar_c6`).
Quando a primeira reprovação forward existir, ela será um registro novo, com
`evidence_summary.decision="reprovar"` — distinguível para sempre de um
`ficar_de_fora` comum.

---

## 8. BIN-1 — Binomial mantido como métrica complementar, sem inventar nulo

**O que muda**

- **Nada nos números; só o rótulo e a guarda.** O `binomial_pvalue` (nulo p0 = 0,5,
  `strategies/metrics.py:222`) continua calculado e armazenado como está, mas passa
  a carregar o rótulo explícito "métrica complementar — nunca critério de aprovação"
  e a limitação do nulo 50% (win rate e expectância se desacoplam com payoff
  assimétrico; drift de alta infla win rate de longs aleatórios — ex. do diagnóstico:
  60 vitórias de +1% e 40 derrotas de −3% dão expectância −0,6%/trade com
  `binomial_pvalue(60,100) = 0,0284`).
- A guarda: teste afirmando por inspeção de grafo de chamadas que nenhum caminho
  decisório (`check_criteria`, `check_criteria_forward`, `recommend`) lê
  `binomial_pvalue`. Hoje isso já é verdade no caminho decisório atual (o binomial
  só é mapeado em `adapters.py:65`, não lido) — a guarda só o torna permanente.

**O que NÃO muda**

- Nenhum valor binomial gravado muda; nenhum é removido (remover quebraria
  compatibilidade com avaliações gravadas). Nenhum veredito muda — o binomial não
  decide nada hoje, e a única exceção histórica em que ele foi decisório (critério 5
  do `run_exp2.py`, EXP-2 encerrada) permanece como fato histórico da EXP-2,
  sem reinterpretação.
- **Nenhuma hipótese nula alternativa foi proposta** — o gap central continua aberto
  honestamente (plano §3.1 BIN-1: "sem critério objetivo possível para o gap
  central"). Quando uma proposta existir, ela precisará de pré-registro e decisão
  humana antes de qualquer uso decisório; até lá, o binomial fica em quarentena
  documental.

**Como fica registrado:** reinterpretação documentada — rótulo + guarda de leitura
em código/docs. Nenhum UPDATE no banco.

---

## 9. Custos e proventos — emolumentos ~0,03%, slippage 10 bps, proventos ajustados

**Alguma avaliação histórica muda de número? Não.**

- Os 15 números foram calculados com os custos declarados na época (`LabConfig`:
  0,1%/lado + 5 bps; conferido: `fee_pct = 0,001`, `slippage_bps = 5,0` nas 15
  avaliações, inclusive B3/FIIs). Eles permanecem como calculados sob esses custos.
  O que muda é o **tratamento futuro** (versão de custos congelada `forward_costs_v1`,
  sensibilidade A6 com custos ×1,5) — e a análise abaixo, que é análise, não reescrita.

**A diferença entre os custos usados e os de referência B3/FIIs**

| | fee por lado | slippage por execução | total por lado | ida-volta |
|---|---|---:|---:|---:|
| Usado (todas as 15 avaliações) | 0,10% | 5 bps (0,05%) | **0,15%** | 0,30% |
| Referência Atlas — emolumentos puros | ~0,03% | 10 bps (0,10%) | **0,13%** | 0,26% |
| Tabela Fase 4 §3.4 (B3/FIIs) | 0,05% | 10 bps (0,10%) | **0,15%** | 0,30% |

- Pela referência pura (0,03% + 10 bps), o custo B3/FII seria **0,02 pp por lado
  mais barato** que o usado (0,04 pp por trade ida-volta). Pela tabela da Fase 4
  (0,05%/lado — corretagem zero + emolumentos ~0,03% com margem), o total por lado
  é **exatamente igual** ao usado (0,15% = 0,15%). Ou seja: conforme a formulação,
  a diferença é zero ou 0,02 pp/lado — em qualquer caso, desprezível.
- Para cripto (BTC/ETH), a referência **é** o custo usado (0,1%/5 bps, continuidade
  com EXP-1/EXP-2): diferença zero.

**O que isso implicaria se fosse reaplicado — como análise, não como reescrita**

Aproximação linear (ignorando composição; cada trade ida-volta ficaria 0,04 pp
mais barato na referência pura). Efeito sobre o retorno total das 8 combinações
B3/FIIs:

| Combinação | Trades | Retorno registrado | Δ linear | Retorno hipotético |
|---|---:|---:|---:|---:|
| PETR4 TrendRSI | 14 | −40,97% | +0,56 pp | ≈ −40,41% |
| PETR4 MACD | 2 | −12,71% | +0,08 pp | ≈ −12,63% |
| VALE3 TrendRSI | 12 | −20,28% | +0,48 pp | ≈ −19,80% |
| VALE3 MACD | 4 | −9,53% | +0,16 pp | ≈ −9,37% |
| HGLG11 TrendRSI | 13 | +4,65% | +0,52 pp | ≈ +5,17% |
| HGLG11 MACD | 4 | +4,96% | +0,16 pp | ≈ +5,12% |
| MXRF11 TrendRSI | 13 | +4,15% | +0,52 pp | ≈ +4,67% |
| MXRF11 MACD | 2 | +9,03% | +0,08 pp | ≈ +9,11% |

Todos os deltas são **< 1 pp**. Nenhum muda PF de forma relevante, nenhum muda
amostra, nenhum muda IC, nenhum muda veredito — todas as 8 combinações já estavam
longe de qualquer aprovação (n ≤ 14 trades, 7 das 8 sem IC). Os números hipotéticos
acima **não** entram no banco nem substituem os registrados.

**Proventos — o que não dá para quantificar (e fica registrado como desconhecido)**

- O tratamento de proventos das séries históricas **não está registrado por avaliação**
  no banco (T1: o manifesto não é persistido; 0 ocorrências de "manifest" em
  `experiments`/`evaluations`). Sabe-se do código que Yahoo usa `adjusted=True` e
  Brapi entrega `price_only` (`data/history.py:16-20, 43-44, 90`), mas não qual
  avaliação usou qual tratamento.
- FIIs distribuem rendimento mensal: uma série `price_only` subestima o retorno total
  sistematicamente. A magnitude dessa subestimação nas 4 combinações de FIIs **não
  pode ser estimada sem reprocessar as séries** — e não será estimada aqui. Fica
  registrado como: **tratamento de proventos das avaliações históricas = desconhecido
  (não marcado), comparações entre tratamentos bloqueadas daqui em diante**.
  Avaliações históricas sem a marcação devem ser lidas como "tratamento desconhecido",
  nunca assumidas como ajustadas (plano §3 PROV).
- Comparações entre tratamentos diferentes ficam bloqueadas no futuro (Fase 4 §3.4:
  ajustado como padrão; `price_only` marcado como não-comparável até os proventos
  serem lançados como eventos separados).

**Como fica registrado:** reinterpretação documentada — esta análise + a marcação
futura no manifesto persistido (`data_manifest_ref`). Nenhum UPDATE no banco.

---

## 10. SAMP-1 — Sem congelar número arbitrário; análise de sensibilidade

**Remissão:** a análise de sensibilidade (qual mínimo de amostra, se algum, e o que
ela faria com as 15 combinações) é do item 3 (especialista de sensibilidade).
Aqui, só o impacto interpretativo — com os números de amostra conferidos no banco.

**O que muda (na interpretação)**

- Hoje: 12 das 15 avaliações têm **< 30 trades**; todas as 1d têm 2–16 trades
  (MACD 1d: 2–4). Dos 28 aprendizados, **20 têm n < 30** e **6 têm n < 5** —
  incluindo 2 aprendizados globais com **2 trades** (MACD PETR4 1d, seq 19; MACD
  MXRF11 1d, seq 28 — este último ainda afirma "com evidência de vantagem",
  ver §2). O piso do regime (5 trades) é maior que o do global (0) — inversão sem
  sentido, registrada no diagnóstico.
- A leitura correta, a partir de agora: um aprendizado com n < 30 é um **registro de
  existência, sem poder para afirmação** — e com n = 2, sem poder nem para descrição
  robusta. Isso não apaga os aprendizados; muda o peso que se pode dar a eles. O
  critério A1 (≥ 30 trades para aprovação forward) já operava assim; SAMP-1 estende
  a mesma honestidade ao `learn()` e à leitura do histórico.
- O que a sensibilidade (item 3) decidirá: se existe um piso de existência do
  registro (e qual), e quantos dos 28 aprendizados deixariam de ser gerados *no
  futuro* — os já gravados permanecem, marcados pela leitura acima.

**O que NÃO muda — impacto nas 15 combinações**

- **Nenhum veredito muda.** As 3 únicas combinações com ≥ 30 trades (TrendRSI BTC
  1h 379, MACD BTC 1h 72, V2 224) falham em outros critérios de qualquer forma
  (IC negativo ou ausente, R1 corrigido 1,0, WF 1–2/6, drawdown 36–58%). As 12 com
  < 30 trades já não podiam ser aprovadas por A1 — a sensibilidade só confirma o
  que o critério de amostra já dizia. Nenhuma combinação "sobe" ou "desce" por
  SAMP-1.
- Nenhum aprendizado é removido; nenhuma contagem (28 aprendizados) muda.

**Como fica registrado:** reinterpretação documentada — esta leitura + o resultado
da sensibilidade (item 3) quando chegar. Nenhum UPDATE no banco.

---

## 11. I14 — Preservar o contrato `PerformanceSnapshot`; explicar os nulls

**O que muda**

- **Nada nos números; só a explicação dos nulls.** O contrato `PerformanceSnapshot`
  (`core/contracts.py:605-619`) é preservado — nenhum campo novo, nenhuma migração.
  A solução preferida (plano §3 I14) é estrutural: o monitor passa a **ler
  `evaluations` direto** para reportar o bootstrap, sem tocar no contrato congelado.
  (Se o Atlas preferir campo novo no contrato, isso é mudança de contrato + migração
  documentada — não fazer sem decisão explícita; a decisão nº 11 preserva o contrato.)
- O que os relatórios passam a mostrar, por combinação — com os valores conferidos
  no banco (meses recalculados de `trades.entry_time`):

  | Combinação | Bootstrap | Motivo da ausência / valor |
  |---|---|---|
  | MACD BTC 1d (4 trades) | NULL | `poucos_meses: n_months=4 < 12` |
  | MACD ETH 1d (4 trades) | NULL | `poucos_meses: n_months=4 < 12` |
  | MACD HGLG11 1d (4 trades) | NULL | `poucos_meses: n_months=4 < 12` |
  | MACD MXRF11 1d (2 trades) | NULL | `poucos_meses: n_months=2 < 12` |
  | MACD PETR4 1d (2 trades) | NULL | `poucos_meses: n_months=2 < 12` |
  | MACD VALE3 1d (4 trades) | NULL | `poucos_meses: n_months=4 < 12` |
  | TrendRSI HGLG11 1d (13 trades) | NULL | `poucos_meses: n_months=11 < 12` |
  | TrendRSI MXRF11 1d (13 trades) | NULL | `poucos_meses: n_months=11 < 12` |
  | TrendRSI VALE3 1d (12 trades) | NULL | `poucos_meses: n_months=11 < 12` |
  | MACD BTC 1h (72 trades) | IC | ci_low −0,0059, ci_high +0,0214, 24 meses |
  | TrendRSI BTC 1d (16 trades) | IC | ci_low −0,0171, ci_high +0,1491, 14 meses |
  | TrendRSI BTC 1h (379 trades) | IC | ci_low −0,0036, ci_high +0,0003, 25 meses |
  | TrendRSI ETH 1d (16 trades) | IC | ci_low −0,0455, ci_high +0,1432, 14 meses |
  | TrendRSI PETR4 1d (14 trades) | IC | ci_low −0,0541, ci_high −0,0131, 13 meses |
  | V2 BTC 1h (224 trades) | IC | ci_low −0,0048, ci_high +0,0003, 25 meses |

  Todas as 9 ausências são `poucos_meses` (nenhuma é `sem_trades` — todas têm
  trades); nenhum dos 6 ICs é positivo no limite inferior. Hoje, `reports/cycle.py`
  tem **zero** menções a bootstrap e `learning/monitor.py:247-303` não tem seção de
  bootstrap — a ausência de evidência é invisível nos relatórios. Isso muda nos
  relatórios futuros; os 15 snapshots já gravados continuam como estão.

**O que NÃO muda**

- Nenhum `PerformanceSnapshot` é reescrito; nenhum `bootstrap_json` NULL vira valor
  (o NULL **é** a informação: ausência de evidência, não zero). Nenhum veredito muda.

**Como fica registrado:** nada no histórico; seção nova nos relatórios futuros
(uma linha por combinação: `IC: ausente (poucos_meses, n=4)`). Nenhum UPDATE no banco.

---

## 12. U05/U13 — Divergência gera registro e quarentena; volume zero sinalizado; OpenTimestamps como primeira opção de âncora

**O que muda**

- **Nada nos números históricos; tudo no processo futuro.** A decisão cria o processo
  que não existia: detecção de revisão de candle, divergência entre fontes e volume
  zero (U05) + verificação periódica com carimbo externo (U13, OpenTimestamps como
  primeira opção **após validação técnica** — ainda não validado, não adotado).
- No futuro: candle com volume zero em lote fechado vai para **quarentena**
  (`volume_zero`, nunca aceito silenciosamente — preferência registrada do Atlas,
  06/12/2026); valor divergente para timestamp já aceito vai para quarentena como
  `duplicado_conflitante` / `correcao_fonte`, com os dois valores e hashes; a decisão
  humana (aceitar com justificativa ou rejeitar) é ela própria um registro append-only
  em `forward_decisions`. A série acumulada, se corrigida por decisão, ganha nova
  versão do arquivo — nunca edição silenciosa (Fase 4 §4.2.3–§4.2.5).

**O que NÃO muda — e o que fica registrado como fato histórico**

- Os **10 candles BTC 1h com volume zero** (Q1) permanecem nos dados históricos
  como foram coletados: 2025-10-25 16:00–20:00 UTC (OHLC 111600,61 repetido) e
  2026-05-08 02:00–06:00 UTC; o bloco de out/2025 está na janela de desenvolvimento.
  Os 5 contextos com `volume_ratio=0` permanecem. Nenhum trade é removido, nenhum
  backtest é refeito, nenhum número muda por causa disso — o volume zero passa a ser
  **sinalizado** (na leitura futura e nos manifestos), não apagado.
- O fallback silencioso de timeframe (Q2: Yahoo 1h falha → Brapi diário 1d) não é
  reescrito retroativamente; o processo futuro registra a troca quando ocorrer.
- A âncora atual continua sendo o **espelho local** (`~/.orion-anchors/`, mesma VM,
  sem carimbo de tempo externo — M10). O nome correto ("espelho local", não "âncora
  externa") entra na documentação; o OpenTimestamps só vira âncora após validação
  técnica — até lá, nenhuma afirmação de carimbo externo é feita.

**Limiares ainda sem calibração — registrado explicitamente**

- Os limiares de divergência/qualidade **não estão calibrados**: o limiar de salto
  de preço V9 (±30% em 1h cripto; ±25% em 1d) é proposta da Fase 4 §4.2.3 "a
  confirmar por decisão humana"; os limiares de revisão de candle e de divergência
  entre fontes (U05) e os limiares do monitor (U11) também aguardam calibração.
  Nenhum limiar é inventado aqui. Enquanto não calibrados, o processo registra e
  sinaliza, mas não decide sozinho — e nenhum dado histórico é reclassificado por
  limiar que ainda não existe.

**Como fica registrado:** nada no histórico; processo futuro (tabelas novas
`forward_batches`/`forward_gaps`/`forward_decisions`, quarentena) + registro de que
os limiares estão pendentes de calibração. Nenhum UPDATE no banco.

---

## 13. Tabela-resumo

| # | Decisão do Atlas | Muda o histórico? | O quê, exatamente | Como fica registrado |
|---|---|---|---|---|
| 1 | Governança (Atlas assume auditoria) | **Não** | Só docs/processo: gate do Luffy → Atlas; veredito NÃO VERIFICADO da Fase 3 permanece | Reinterpretação documentada (edição dos docs com a decisão humana citada) |
| 2 | B5 (14 erratas, texto canônico) | **Não nos números; sim no registro** | A frase "com evidência de vantagem" é **revogada** nos 14 aprendizados (6 com IC ausente, 8 com IC negativo); as 2 hipóteses motoras (seq 16–17) são retiradas como propostas válidas. Expectância, PF e R1 brutos **permanecem** | Append-only: 14 `LearningRecord`s de correção + 1 `AnalysisReport` consolidado |
| 3 | H1 opção A (fato histórico) | **Não** | As 21.923 linhas e os resultados EXP-1/EXP-2 ficam como fato consumado; a carga sem `open_holdout` é declarada e proibida de se repetir; testes de regressão perdem a regressão sobre dados reais e ganham executabilidade sem holdout | Append-only: registro de governança da exceção (permanente na cadeia) |
| 4 | A7 / R1 (N = 10.000, alfa 0,01/0,04 provisório) | **Não** | O marco de 12m deixa de ser insatisfazível por construção (piso corrigido m=15: 0,0300 → 0,0030). Nenhum veredito histórico muda: todos os R1 corrigidos são 1,0, longe de qualquer limiar | Reinterpretação documentada (docs Fase 4 §8.1/§4.5.3); recálculos futuros seriam novos registros |
| 5 | FAM-1 (m = 15) | **Não** | Recorrigição: V2 0,7433 × 30 = 1,0; MACD BTC 1h 0,2517 × 30 = 1,0. **Todos os 15 corrigidos já eram 1,0 com m = 14 e continuam 1,0.** V2 continua DESCARTADA; MACD continua EM INVESTIGACAO. A recorrigição não resgata ninguém | Reinterpretação documentada (tabela §5); livro-razão U17 futuro |
| 6 | SEL-1 opção B (WF proporcional) | **Não** | 1h: TrendRSI 1/6, MACD 2/6, V2 2/6 — nenhuma passa em ≥ 4 e ≥ 2/3 (nem no antigo). 14 janelas exigiriam ≥ 10 aprovações; WF de 14 janelas nunca foi calculado. 1d: 2–3 janelas hoje — nenhuma pode passar no piso de ≥ 4 janelas | Reinterpretação documentada (nova versão de critérios, nunca edição do congelado) |
| 7 | SEL-2 (reprovação via `evidence_summary`) | **Não** | Nenhuma reprovação histórica passa a existir. O que a implementação cria é o *caminho* de reprovação forward (F3, R1–R4, mapeado sem mudar C6). O teste hipotético (TrendRSI BTC 1h preencheria R2+R3, V2 R2 no dev) é diagnóstico apenas — aplicação ao dev é proibida e ambas já estão REPROVADA | Nada no histórico; código futuro (`check_criteria_forward`) |
| 8 | BIN-1 (complementar, sem nulo novo) | **Não** | Nada nos números; só rótulo ("métrica complementar — nunca critério") + guarda de leitura. Gap do nulo alternativo continua aberto | Reinterpretação documentada |
| 9 | Custos/proventos | **Não** | Nenhuma avaliação muda de número (todas com 0,1%/5 bps declarados). Referência B3/FII (0,03% + 10 bps = 0,13%/lado) vs usado (0,15%/lado): ≤ 0,04 pp/trade; efeito hipotético < 1 pp em todas as 8 combinações B3/FIIs. Proventos históricos: tratamento **desconhecido**, magnitude não estimável sem reprocessar | Reinterpretação documentada (análise §9); marcação futura no manifesto |
| 10 | SAMP-1 (sem número arbitrário) | **Não** | Só a leitura: 12/15 avaliações com < 30 trades e 20/28 aprendizados com n < 30 passam a ser lidos como "registro sem poder de afirmação". Nenhum veredito muda (as 3 com ≥ 30 falham por outros critérios) | Reinterpretação documentada + sensibilidade (item 3) |
| 11 | I14 (contrato preservado) | **Não** | Nada nos números. Os 9 `bootstrap_json` NULL passam a ser explicados nos relatórios futuros (`poucos_meses`, n = 2–11); os 6 ICs existentes (todos ci_low < 0) passam a ser citados | Nada no histórico; seção nova nos relatórios futuros |
| 12 | U05/U13 (registro/quarentena/âncora) | **Não** | Nada nos números históricos. Os 10 candles com volume zero e os 5 contextos com `volume_ratio=0` permanecem e passam a ser sinalizados. Limiares (V9 ±30%/±25% e demais) **ainda sem calibração** — registrado como pendente | Nada no histórico; processo futuro (quarentena, `forward_decisions`) |

## Resposta final

**Algum veredito histórico muda com as 12 decisões? Não.**

- Biblioteca: trend_rsi v1.0.0 REPROVADA, macd v1.0.0 EM INVESTIGACAO,
  trend_rsi_breakout v2.0.0 REPROVADA — os três estados permanecem.
- Seletor: 7/7 `ficar_de_fora` — permanece.
- EXP-1 encerrada; BTC 1h TrendRSI descartado; MACD BTC 1h em investigação diagnóstica
  (só desenvolvimento) — permanece.
- ORION continua sem estratégia aprovada para gerar sinais de operação.

**Algum número histórico muda de fato? Não.** Nenhum dos 15 retornos, 15 PFs, 15
R1 p-valores, 15 WFs, 28 aprendizados, 779 trades ou 21.923 registros muda de valor.
O que muda de fato são **registros novos** (as 14 erratas B5 + 1 relatório consolidado
+ 1 registro de governança H1, quando executados) e **leituras** (rótulos, motivos,
tabelas de recorrigição e de sensibilidade). A única "mudança" com conteúdo numérico
novo é a recorrigição FAM-1 — e ela demonstra que nada muda: todos os p-valores
corrigidos eram 1,0 e continuam 1,0.

---

## Achados de verificação (não mudam vereditos; precisam constar do registro)

1. **Divergência relatório × banco (WF):** o `RELATORIO_FASE3.md` §5.3 diz MACD ETH
   1d WF **2/3**; o banco (`experiments.result_summary_json`) diz
   `wf_windows_pf_gt_1 = 1` (**1/3**). As demais 14 combinações conferem. A
   divergência não afeta nenhum veredito (ETH 1d MACD falha no WF pelo piso de
   janelas em qualquer dos dois valores), mas o relatório ou o `result_summary`
   está errado num ponto — a registrar e corrigir como correção de documento/dado
   derivado, sem tocar na avaliação.
2. **Plano §3.3 (B5) assume coluna inexistente:** o critério de resolução exige
   "`correction_of` preenchido nos 14 registros" de correção, mas a tabela
   `learnings` **não tem coluna `correction_of`** (esquema verificado; só
   `evaluations`/`trades`/`contexts` a têm, todos NULL). O vínculo errata→original
   deve viver em `evidence_refs_json` e/ou no `AnalysisReport` consolidado — a
   prova de execução deve ser ajustada a isso antes do script one-shot.
3. **Meses do bootstrap TrendRSI BTC 1h:** o banco registra `n_months = 25`
   (não 24); o diagnóstico §5 cita o IC (−0,0036) sem o nº de meses para esta
   avaliação. Sem impacto — só precisão de registro.


---

# 5. Conflitos entre as propostas do Atlas e o plano original


**Status:** RASCUNHO de preparação. Não implementa nada; nenhuma decisão humana é tomada aqui.
Divergências sem resolução óbvia são registradas com resolução **proposta**, aguardando Kauã/Atlas.
**Repositório:** `~/workspace/orion`, HEAD `eb128c9`. Somente leitura; sem commit; holdout não aberto.

**Fontes lidas integralmente:** `docs/PLANO_ATUALIZACAO_ORION.md` §6 (fases A–F, reordenações
R1–R7), §8 (DH-0.1 a DH-F.4), §10.1 (18 conflitos resolvidos), §10.2 (A1–A10), Apêndices A–B;
`docs/DIAGNOSTICO_ATUALIZACAO_ORION.md` §8 (6 decisões imediatas); `docs/FASE4_ARQUITETURA_TECNICA.md`
§9.5 (14 decisões). Seções §3 do plano citadas por item foram conferidas no detalhe.

**Fonte das 12 decisões do Atlas:** o texto integral do documento "ORION — DECISÕES TÉCNICAS DO ATLAS"
(09/12/2026, PROPOSTA — NÃO AUTORIZA EXECUÇÃO) **não foi localizado no workspace** (busca por
"DECISÕES TÉCNICAS DO ATLAS" em `~/workspace/` sem resultado). As 12 decisões abaixo são as
repassadas no briefing desta tarefa; se o texto integral existir, anexar e re-conferir cada item
antes de fechar a resposta.

**Nota sobre referências do plano:** o plano cita "§6.1 nº N" e "§6.2 A?" em 17 ocorrências [correção Wave 2a, 10/12/2026 (I-17/X6): eram "11"; contagem verificada por grep no plano: 13 × §6.1 + 4 × §6.2 = 17]
(§5.2 C17–C20, §5.3, §5.4, §6 fase A/C/D/F, §8 DH-C.1). Não existe §6.1 nem §6.2 no plano.
A numeração corresponde a **§10.1 (nº 1–18)** e **§10.2 (A1–A10)**. Erro sistemático de
referência cruzada — ver achado extra X6. Neste documento, "§10.1 nº N" e "§10.2 A?" são
usados com a numeração correta; onde o plano escreve "§6.1"/"§6.2", lê-se §10.1/§10.2.

**Classificação usada:** **real** = Atlas decide diferente do que o plano previa ou impõe
condição nova que muda o desenho; **sequenciamento** = mesma direção, mas ordem, pré-requisito
ou momento da decisão muda; **sem conflito** = Atlas confirma o que o plano previa (ou escolhe
uma das opções que o plano já oferecia).

---

## 5.1 Decisão 1 — Atlas assume a auditoria; Kauã, autoridade final

- **O que o plano previa:** diagnóstico §8 nº 1 e plano §8.0 DH-0.1 (DH-§8.1 / DH-F4.2):
  substituir o gate morto do Luffy, com a proposta do diagnóstico §1 de "Atlas como auditor
  (com nova revisão do Atlas antes de declarar a Fase 3 concluída)". Plano §3.2 G-LUFFY:
  substituir em cada menção "veredito do Luffy" por "veredito do Atlas (auditor a partir de
  08/12/2026)" e registrar a decisão humana que faz a substituição. O processo de auditoria
  §4.9.2 continua válido com outro auditor.
- **O que o Atlas decidiu:** assume a auditoria; Kauã mantém a autoridade final.
- **Conflito? Sem conflito.** Confirma exatamente a proposta do diagnóstico e do plano.
  Resolve DH-0.1 e a primeira metade da Fase 4 §9.5 nº 2 (quem audita).
- **Ressalvas (não são conflito):**
  1. O estado **NÃO VERIFICADO da Fase 3 não desaparece** com a substituição (plano §3.2
     G-LUFFY, item 2). A nova revisão da Fase 3 pelo Atlas continua sendo trabalho pendente,
     não decisão tomada — ver §5.14, item pendente P-F4.2.
  2. A segunda metade da Fase 4 §9.5 nº 2 ("se reprovar por mérito, quais correções entram
     antes dos experimentos") continua aberta.
  3. DH-0.2 (DH-F4.1, autorizar o início da Fase 4) **não** foi decidida por esta decisão —
     ver achado extra X3. O gate de entrada da fase A (§6) exige DH-0.1 **e** DH-0.2.

## 5.2 Decisão 2 — B5: correção aprovada, condicionada ao texto canônico; 14 erratas individuais antes do script

- **O que o plano previa:** plano §3.3 B5; §8.1 DH-A.1 (DH-§8.2 / DH-F4.12): pré-aprovar o
  texto canônico das 14 erratas antes da execução do script one-shot — "a correção de código
  do B5 pode andar sem ele; a errata, não". §6 fase A, gate de entrada: DH-A.1 pré-aprovado
  antes da execução do script. Apêndice A lista os 14 aprendizados. Diagnóstico §8 nº 2.
- **O que o Atlas decidiu:** correção aprovada, condicionada ao texto canônico; 14 erratas
  individuais antes do script.
- **Conflito? Sem conflito.** Confirma o desenho do plano nos dois pontos (condição +
  granularidade individual, já previstas no Apêndice A e no critério objetivo de B5).
- **Ressalva:** a condição está confirmada, mas **o texto canônico em si continua pendente**
  (não foi escrito neste plano, por desenho — Apêndice B §B.2). DH-A.1 só se fecha quando o
  texto for apresentado e pré-aprovado. A correção de código pode andar sem ele; a errata, não.
- **Achado extra (plano × plano, encontrado na verificação):** o critério objetivo de B5,
  item 2 (§3.3), exige "`correction_of` preenchido nos 14 registros de correção", mas a
  §10.1 nº 18 resolveu que `learnings` **não tem** a coluna `correction_of` e que a errata
  deve citar o original em `evidence_refs` ou campo equivalente, sem ALTER TABLE. Inconsistência
  interna do plano a corrigir na resposta final — ver X5.

## 5.3 Decisão 3 — H1: OPÇÃO A (fato histórico, proibição de repetição, testes com fixtures sintéticas)

- **O que o plano previa:** plano §3.2 H1; §10.2 A4; §8.4 DH-D.1 (DH-§8.3): opção A (validar
  retroativamente as cargas passadas como fato consumado, com registro append-only da exceção)
  **ou** opção B (exigir `open_holdout` sem validação retroativa, proveniência contestada).
  Destino dos testes de regressão que leem `history_4y/`, a decidir junto: (i) manter sob sessão
  com aprovação, (ii) reescrever com fixtures sintéticas, ou (iii) remover e substituir por
  hashes + relatório. Diagnóstico §8 nº 3.
- **O que o Atlas decidiu:** opção A, com proibição de repetição, e testes reescritos com
  fixtures sintéticas — isto é, opção A + destino (ii).
- **Conflito? Sem conflito.** Confirma a opção A do plano e resolve também a segunda metade
  de A4 (destino dos testes), que o plano deixava em aberto. A4 fica **totalmente resolvida**.
- **Consequências registradas (não são conflito):** aceita-se formalmente, em registro
  permanente na cadeia, que a governança foi contornada uma vez (custo já declarado em §3.2
  H1, opção A); a regressão sobre dados reais de 4 anos é perdida nos testes reescritos —
  troca declarada, não escondida. O gate de entrada da fase D (§6) passa a ter DH-D.1
  decidida; os critérios objetivos de H1 (§3.2 e §6 fase D) aplicam-se como escritos.

## 5.4 Decisão 4 — A7/R1: N 1.000 → 10.000; alfa 0,01/0,04 provisório; recalibração antes do congelamento

- **O que o plano previa:** plano §3.1 A7-1; §10.2 A3; §8.2 DH-B.1 (DH-§8.4 / DH-F4.5):
  escolher entre (a) aumentar N do R1, (b) mudar a repartição de alfa, (c) mudar o A7, ou
  (a)+(b) — "nenhuma foi escolhida neste plano". Apêndice B §B.1 3.1 detalha as 3 opções.
  Diagnóstico §8 nº 4. A dependência circular FAM-1 ↔ A7-1 (§10.1 nº 7) rompe-se pela decisão
  humana antes da fase B.
- **O que o Atlas decidiu:** opção (a), N = 10.000; alfa 0,01/0,04 **confirmado como provisório**;
  recalibração antes do congelamento.
- **Conflito? Sem conflito** quanto à opção e aos valores. A ambiguidade A3 fica **resolvida
  quanto à escolha da opção e dos valores exatos**; fica pendente apenas a recalibração antes
  do congelamento, que o próprio Atlas prevê — ou seja, os valores estão fixados para
  implementação, mas o congelamento final (C5) aguarda a recalibração.
- **Resposta à pergunta (c) — A3 resolvida total ou parcialmente? Parcialmente, no sentido
  preciso acima:** a opção está escolhida (a) e N está fixado (10.000); a repartição de alfa
  não foi mudada (opção (b) não escolhida) e o A7 não foi mudado (opção (c) não escolhida,
  coerente com a proibição de relaxar critério para "caber" no piso). O que falta é a
  recalibração antes do congelamento — passo sequenciado, não nova decisão de opção.
- **Consequências a registrar no §6 fase B (não são conflito):**
  1. Com m = 15 (decisão 5), o piso passa a `2·15/10.001 ≈ 0,0030 < 0,01` — o marco de 12
     meses torna-se satisfazível; m máximo suportado no marco 12m passa a 50
     (Apêndice B §B.1 3.1, opção (a)).
  2. Aumentar N muda a derivação de seed (`lab.py:377`: `r1_seed = seed_base + offset ·
     r1_n_sims`) — **todos os p-valores R1 passados mudam** e precisam ser reexecutados como
     novos registros, nunca reinterpretados (Apêndice B §B.1 3.1). A reaplicação às 15
     avaliações em cópia do banco, já prevista no gate de saída da fase B (§6), passa a
     incluir essa reexecução do R1.
  3. Custo: R1 fica ~10× mais lento por avaliação. O plano já aceita esse custo (R5: U03
     roda na fase B sem cache, com o custo medido e registrado).
  4. O teste do gate de saída da fase B (§6), `test_piso_r1_permite_a7_m14`, está nomeado e
     parametrizado para m = 14 — com a decisão 5 (m = 15), passa a m = 15. Ver X4.

## 5.5 Decisão 5 — FAM-1: m = 15 (V2 na família global)

- **O que o plano previa:** plano §3.1 FAM-1; §10.2 A5; §8.2 DH-B.2: confirmar alfa 0,01/0,04,
  autorizar a tabela nova do livro-razão e decidir se a V2 pertence à família global (m = 15)
  ou a família separada (m = 1). O diagnóstico registra m = 15 como família global real.
  Apêndice B §B.1 3.2 detalha a recorrigição.
- **O que o Atlas decidiu:** m = 15.
- **Conflito? Sem conflito.** Confirma a família global real registrada pelo diagnóstico.
  A5 fica resolvida.
- **Consequências registradas:** a V2, hoje corrigida com m = 1, passa a m = 15 (p corrigido
  ×15); `reevaluate_lab.py` e `run_exp2.py` passam a usar p corrigido com a família da janela;
  o binomial passa a ×30 (2m com m = 15) no Holm; significâncias que deixarem de passar o
  limiar perdem o status por registro append-only de revogação (nunca UPDATE); aprendizados e
  hipóteses nascidos de significâncias revogadas (ex.: as 2 hipóteses motoras do MACD BTC 1h)
  recebem errata/registro de revogação da premissa. Tudo já previsto no plano — nenhuma
  mudança de desenho.

## 5.6 Decisão 6 — SEL-1: OPÇÃO B (proporcional: ≥ 4 janelas e ≥ 2/3; para 14 janelas, ≥ 10)

- **O que o plano previa:** plano §3.1 SEL-1; §10.2 A2; §8.2 DH-B.3 (DH-§8.5): escolher
  entre (a) `==` → `>=` (afrouxamento declarado: proporção mínima 67% → 29%), (b) `>=` +
  piso proporcional (fixar a fração), (c) janelas fixas (sempre 6), (d) blocos A8 como
  substituto. Apêndice B §B.1 3.3 detalha as 4 opções. Diagnóstico §8 nº 5.
- **O que o Atlas decidiu:** opção B — `>= 4` janelas **e** `>= 2/3` das janelas com PF > 1;
  para 14 janelas, `>= 10` (teto de 14·2/3 = 9,33).
- **Conflito? Sem conflito.**
- **Resposta à pergunta (b) — a opção B do Atlas corresponde a qual opção do plano? À opção
  (b) do plano** (`>=` + piso proporcional), com a fração fixada em **2/3** — o valor mais
  exigente dos dois exemplos que o plano citava em §B.1 3.3 ("≥ 50% ou ≥ 2/3"). A opção (a)
  (afrouxamento para 29%) foi evitada; a proporção mínima preservada é 2/3, próxima dos 67%
  originais (4/6).
- **O que muda no §6 fase B:** o gate de entrada ("DH-§8.5 decidida (reparo (a)–(d); se (b),
  a fração mínima)") passa a estar satisfeito com fração = 2/3. A implementação do critério 4
  passa a ser: `wf_windows_pf_gt_1 >= 4` **e** `wf_windows_pf_gt_1 >= ceil(2/3 · wf_windows)`.
  Os testes do gate de saída (`test_wf_criterio_satisfazivel_segmento_4y`, 14/14 passa;
  `test_wf_criterio_falha_fechada_sem_janelas`) continuam válidos como escritos. A reavaliação
  das 15 avaliações em cópia do banco (lista de mudanças de veredito no critério 4) passa a
  ser feita sob a regra (b) com fração 2/3 — nenhuma aprovação passada pode surgir só deste
  reparo (aprovação conjuntiva; seletor 7/7 `ficar_de_fora`).

## 5.7 Decisão 7 — SEL-2: manter reprovação via `evidence_summary`, sem ampliar o enum

- **O que o plano previa:** plano §3.1 SEL-2; §10.2 A8 (C6); §8.2 DH-B.4 (DH-F4.3): manter
  o mapeamento de `reprovar` via `evidence_summary` (recomendado no plano, sem mudar o
  contrato) **ou** ampliar o enum de `action` (mudança de contrato + migração). Fase 4 §9.5
  nº 3 é a mesma decisão.
- **O que o Atlas decidiu:** manter o mapeamento via `evidence_summary`.
- **Conflito? Sem conflito.** Confirma a opção recomendada pelo plano. A8 e C6 ficam
  resolvidos; o teste `test_reprovar_mapeado_sem_mudar_c6` (§6 fase B) aplica-se como escrito
  (`action="ficar_de_fora"` + `evidence_summary.decision="reprovar"`).

## 5.8 Decisão 8 — BIN-1: manter como métrica complementar, sem inventar nulo

- **O que o plano previa:** plano §3.1 BIN-1; §10.2 A6; §8.2 DH-B.7: decidir se uma hipótese
  nula alternativa deve ser proposta (novo trabalho, pré-registrado) ou se o binomial permanece
  permanentemente como métrica complementar rotulada. O plano registra o gap como aberto
  (Apêndice B §B.1 3.4) e implementa só a quarentena na fase B; "nada disso foi inventado
  neste plano". Critério objetivo de resolução declarado **PARCIAL** no próprio plano.
- **O que o Atlas decidiu:** manter como métrica complementar; não inventar nulo.
- **Conflito? Sem conflito.** Confirma o ramo que o plano já tratava como default. A6 fica
  resolvida **como decisão**: o binomial fica permanentemente rotulado como complementar e o
  gap do nulo permanece aberto como limitação conhecida, não como decisão pendente. A
  quarentena da fase B (§6: rótulo + guarda de leitura + testes `test_binomial_nunca_decisorio`
  e `test_binomial_rotulado_complementar`) entra como escrita. Se um nulo alternativo vier a
  ser proposto um dia, é trabalho novo, pré-registrado, com decisão humana própria — fora
  desta rodada.

## 5.9 Decisão 9 — Custos: emolumentos ~0,03%, slippage 10 bps, proventos ajustados como padrão, comparações entre tratamentos bloqueadas

- **O que o plano previa:** plano §3.1 COST-1; §3.2 PROV; §8.2 DH-B.6 (DH-§8.6 / DH-F4.6)
  e §8.4 DH-D.3: confirmar emolumentos (~0,03%) e slippage 10 bps; proventos: ajustado como
  default **ou** eventos separados. PROV (§3.2): marcar a série com o tratamento de proventos
  no manifesto e **recusar comparação entre tratamentos diferentes**; avaliações históricas
  sem marcação ficam "tratamento desconhecido", nunca assumidas como ajustadas. §6 fase D:
  "sem ela, PROV marca 'tratamento desconhecido', nunca assume ajustado". Diagnóstico §8 nº 6;
  Fase 4 §9.5 nº 6.
- **O que o Atlas decidiu:** emolumentos ~0,03% e slippage 10 bps confirmados; proventos
  ajustados como padrão; comparações entre tratamentos bloqueadas.
- **Conflito? Sem conflito.** Confirma os valores propostos e o ramo "ajustado como default"
  de PROV; o bloqueio de comparações entre tratamentos é exatamente o desenho de PROV.
  DH-B.6 e DH-D.3 ficam resolvidas; `forward_costs_v1` passa a ter o que sensibilizar
  (COST-1/U03, fase B).
- **Ressalva:** DH-B.5 (limiares A1–A12/R1–R4, tratamento de PF `inf`, multiplicador A6 ×1,5,
  efeito mínimo A4 0,2%/trade) **não** foi decidida por esta decisão. COST-1/U03 ainda
  dependem de DH-B.5 para o multiplicador A6 antes do congelamento — ver §5.14, item
  pendente P-B.5.

## 5.10 Decisão 10 — SAMP-1: NÃO congelar número arbitrário; análise de sensibilidade; distinguir sem evidência / sem poder estatístico / evidência negativa / evidência positiva

- **O que o plano previa:** plano §3.3 SAMP-1; §10.2 A1; §8.3 DH-C.1: "valor do mínimo
  global de existência do registro em `learn()` (abaixo do qual nem se grava aprendizado)".
  A1 = 30 trades já fixa o mínimo para *afirmação*; o piso de existência é o ponto em aberto.
  O rascunho 03 "recusa-se a propor número sem pré-registro". §6 fase C: "SAMP-1 (mínimo
  global em `learn()` — para afirmação, A1 = 30; o piso de existência do registro segue a
  decisão pendente da §6.2 A1)". O critério objetivo (§3.3) fixa um dos dois comportamentos
  no teste (`learn()` não grava **ou** grava marcado "amostra insuficiente").
- **O que o Atlas decidiu:** não congelar número arbitrário; fazer análise de sensibilidade
  antes de congelar; distinguir quatro categorias — sem evidência / sem poder estatístico /
  evidência negativa / evidência positiva.
- **Conflito? Sequenciamento, com acréscimo de conteúdo — não é mudança de conteúdo do piso.**
- **Resposta à pergunta (a) — sequenciamento ou conteúdo? Sequenciamento, em primeiro lugar:**
  o plano pedia *decidir o valor* antes da fase C; o Atlas desloca a decisão para depois de
  um passo novo (análise de sensibilidade) e se recusa a fixar o número agora. Nenhum valor
  foi fixado nem rejeitado — não há conteúdo a contradizer, porque o plano também não propunha
  número. **Acréscimo de conteúdo, em segundo lugar:** a exigência de distinguir as quatro
  categorias é um requisito novo sobre a análise (e sobre o que `learn()` registra). O plano
  já distinguia "sem evidência" de "sem poder" apenas como dependência de U06 (§3.3 SAMP-1:
  "U06 distingue 'sem evidência' de 'sem poder'"); o Atlas eleva isso a requisito explícito
  e acrescenta "evidência negativa" como categoria própria.
- **Consequências e tensões a registrar (propostas, aguardando Kauã/Atlas):**
  1. O texto do §6 fase C ("o piso de existência do registro segue a decisão pendente")
     precisa ser atualizado: o item pendente passa a ser **a análise de sensibilidade**,
     não um número. O gate de entrada da fase C, no que toca a SAMP-1, passa a exigir a
     análise, não o valor.
  2. **Tensão de dependência (achado extra X2):** a distinção "sem poder estatístico"
     exige cálculo de poder — que no plano é o upgrade **U06 (fase E, §4.1)**, enquanto
     SAMP-1 é fase C. Ou a análise de sensibilidade da fase C usa um cálculo de poder
     provisório/mínimo, ou o método de U06 é antecipado (só o método, não o upgrade
     completo). Proposta: apresentar as duas opções a Kauã/Atlas antes da fase C; não
     decidir aqui.
  3. U06 usa como parâmetro o efeito mínimo A4 (0,2%/trade), que depende de DH-B.5 —
     **não decidida** (ver §5.9, ressalva). A análise de sensibilidade herda esse parâmetro
     em aberto; propor que a análise seja parametrizada por A4 e refeita se A4 mudar.
  4. A distinção quádrupla sugere — sem decidir — o ramo "grava tudo marcado" do critério
     objetivo de SAMP-1 (não se distingue categoria de registro que não existe). Registrar
     como pergunta a Kauã/Atlas, não como decisão: o piso de existência continua em aberto,
     agora na forma "gravar marcado vs. não gravar", a ser respondida pela sensibilidade.
  5. A1 = 30 para afirmação não é tocado por esta decisão.

## 5.11 Decisão 11 — I14: preservar o contrato; investigar solução sem leitura direta fora da arquitetura

- **O que o plano previa:** plano §3.3 I14; §10.2 A10; §8.3 DH-C.2: "se o Atlas preferir
  campo novo no contrato `PerformanceSnapshot` em vez de ler `evaluations` direto". A
  **solução preferida do plano é ler `evaluations` direto, sem mudar o contrato**
  ("recomendado, sem mudar contrato"). §6 fase C: "I14 (seção de bootstrap no relatório,
  lendo `evaluations` direto, sem mudar o contrato)". Dependência registrada em §3.3: a
  decisão F4-§9.5 nº 3 (contrato C6) como princípio análogo.
- **O que o Atlas decidiu:** preservar o contrato; investigar solução **sem leitura direta
  fora da arquitetura**.
- **Conflito? CONFLITO REAL (parcial — acordo no fim, divergência no meio).**
- **Resposta à pergunta (e) — a solução preferida do plano é confirmada ou só o contrato é
  preservado? Só o contrato é preservado.** A solução preferida (ler `evaluations` direto)
  **não** foi confirmada: a formulação do Atlas ("investigar solução sem leitura direta fora
  da arquitetura") trata a leitura direta como algo a evitar e pede investigação de
  alternativa. O plano não previa essa restrição — ele apresentava a leitura direta como a
  saída que *evita* a mudança de contrato, sem considerar que a leitura direta em si pudesse
  ser vista como desvio da arquitetura (o monitor leria a tabela `evaluations` por fora do
  contrato `PerformanceSnapshot`, que é a interface desenhada).
- **Resolução proposta (aguardando Kauã/Atlas):** antes da fase C, investigar caminhos de
  leitura arquiteturalmente mediados — ex.: expor o resumo de bootstrap via
  `learning/adapters.py` (que já é a fronteira entre motor e persistência), via serviço de
  consulta do monitor, ou via modelo de leitura derivado — e submeter as opções com
  prós/contras a Kauã/Atlas. A leitura direta de `evaluations` fica como fallback **só** se
  aprovada explicitamente. Não implementar I14 na forma do plano até essa investigação ser
  decidida. O teste `test_relatorio_monitoramento_explica_bootstrap_null` (§6 fase C) não
  muda de comportamento observável — muda apenas o caminho de leitura.

## 5.12 Decisão 12 — U05/U13: divergência gera registro e quarentena; volume zero sinalizado; OpenTimestamps como primeira opção de âncora (após validação técnica); limiares ainda a calibrar

- **O que o plano previa:**
  - U05 (§4.2): depende de decisão humana — (a) o limiar de divergência entre fontes que
    dispara alerta/quarentena e (b) o destino das revisões (quarentena com decisão humana,
    rejeição, ou aceitação como novo registro versionado). Relaciona-se com F4-§9.5-11
    (limiar V9). §10.2 A7; §8.5 DH-E.1 (limiar + destino) e §8.4 DH-D.2 (destino do volume
    zero: quarentena vs. rejeição vs. flag com bloqueio de SELL).
  - Q1 (§3.2): sinalização mínima de volume zero no manifesto entra sem a decisão de
    destino; o bloqueio total depende da decisão. Preferência do Atlas (06/12/2026) já
    registrada: volume zero nunca é dado válido sem sinalizar.
  - U13 (§4.2): depende de decisão humana — o mecanismo de âncora: OpenTimestamps, gist
    ou outro carimbo externo, sem preferência declarada. Até lá, o nome correto é "espelho
    local" (M10). §10.2 A9; §8.5 DH-E.3.
  - V9: §8.5 DH-E.2 (DH-F4.11): ±30% (1h cripto) / ±25% (1d) propostos, ou outros valores.
- **O que o Atlas decidiu:** divergência gera registro e quarentena; volume zero sinalizado;
  OpenTimestamps como primeira opção de âncora, após validação técnica; limiares ainda a
  calibrar.
- **Conflito? Sem conflito nas escolhas feitas; parcial nas pendências.**
- **Resposta à pergunta (f) — o plano previa OpenTimestamps como primeira opção? Não como
  primeira opção.** O plano listava OpenTimestamps como uma de três opções (OpenTimestamps,
  gist, outro) sem preferência. O Atlas escolhe OpenTimestamps como **primeira opção** e
  acrescenta a condição de validação técnica. A9 fica resolvida quanto à escolha, com a
  validação técnica como pré-requisito sequenciado antes da implementação de U13 (fase E).
  Até a validação, o nome correto continua "espelho local" (M10).
- **Resposta à pergunta (g) — limiares sem calibração: o que fica pendente e em qual fase?**
  1. **Limiar de divergência entre fontes (U05)** — pendente; fase E. O gate de entrada da
     fase E (§6) exige "DH de limiar/destino de U05 decidida": o **destino** está decidido
     (quarentena, com registro), o **limiar** não. U05 não fecha sem a calibração.
  2. **Destino do volume zero (Q1/U05, DH-D.2)** — pendente; fase D. "Volume zero
     sinalizado" confirma apenas a sinalização mínima (já prevista no plano §6 fase D); o
     destino (quarentena vs. rejeição vs. flag com bloqueio de SELL) continua em aberto e
     trava o bloqueio total, não a sinalização.
  3. **Limiar V9 de salto de preço (DH-E.2 / DH-F4.11)** — pendente; fase E. Os valores
     propostos (±30% 1h / ±25% 1d) não foram confirmados. "Limiares ainda a calibrar" não
     nomeia V9 — registrar como pergunta se a calibração pendente inclui V9 ou só o limiar
     de divergência U05.

## 5.13 Conflitos adicionais encontrados além dos 7 listados no briefing

- **X1 — I14 (decisão 11): conflito real de meio** — ver §5.11. É o único conflito real
  encontrado entre as 12 decisões e o plano.
- **X2 — SAMP-1 × U06: inversão de dependência criada pela decisão 10** — ver §5.10,
  item 2. A distinção "sem poder estatístico" exige poder, que vive na fase E (U06),
  enquanto SAMP-1 é fase C. Sequenciamento a resolver antes da fase C.
- **X3 — DH-F4.1 (autorizar o início da Fase 4) não decidida; o documento do Atlas é
  PROPOSTA e "NÃO AUTORIZA EXECUÇÃO".** O gate de entrada da fase A (§6) exige DH-0.1
  **e** DH-0.2. Com DH-0.1 resolvida (decisão 1) e DH-0.2 pendente, **nenhuma fase pode
  começar**. É o bloqueio mais consequente do conjunto — ver §5.14, P-0.2.
- **X4 — N = 10.000 + m = 15: o gate de saída da fase B nomeia m = 14.**
  `test_piso_r1_permite_a7_m14` (§6 fase B) e a frase "menor p corrigido alcançável para
  m=14 < 0,01 no marco 12m" precisam ser atualizados para m = 15 (piso 0,0030). Não é
  conflito de conteúdo — é atualização de parâmetro do plano decorrente das decisões 4+5.
  Registrar na revisão do plano antes da fase B.
- **X5 — Inconsistência interna do plano (B5 × §10.1 nº 18).** O critério objetivo de B5,
  item 2 (§3.3), exige "`correction_of` preenchido nos 14 registros de correção", mas a
  §10.1 nº 18 resolveu que `learnings` não tem a coluna `correction_of` e que a errata cita
  o original em `evidence_refs` ou campo equivalente, sem ALTER TABLE. Corrigir o critério
  de B5 para "citação do original em `evidence_refs` (ou campo equivalente definido na
  implementação)" antes da fase A.
- **X6 — Referências cruzadas "§6.1"/"§6.2" inexistentes no plano.** 17 ocorrências apontam [correção Wave 2a, 10/12/2026 (I-17): eram "11"]
  para seções que não existem; a numeração corresponde a §10.1/§10.2. Corrigir as referências
  na revisão do plano (não muda conteúdo).
- **X7 — DH-B.5 (limiares A1–A12/R1–R4, PF `inf`, A6 ×1,5, A4 0,2%) não decidida.**
  A decisão 4 confirma só o alfa (provisório) e a decisão 9 só os custos. Sem DH-B.5, o
  congelamento de critérios (C5, fase B) não fecha, e U06 (que usa A4) fica com parâmetro
  em aberto. Ver §5.14, P-B.5.
- **X8 — Fase 3 NÃO VERIFICADO: revisão nova pendente.** A decisão 1 troca o auditor, mas a
  nova revisão da Fase 3 pelo Atlas (exigida pelo plano §3.2 G-LUFFY para declarar a Fase 3
  concluída) é trabalho pendente, não decisão tomada.

## 5.14 O inverso: o que o plano pedia e o Atlas NÃO decidiu (continua pendente)

### 5.14.1 Ambiguidades §10.2 — estado após as 12 decisões

| # | Ambiguidade | Estado |
|---|---|---|
| A1 | SAMP-1 — valor do piso de existência | **Reformulada, valor pendente** (decisão 10: análise de sensibilidade antes de congelar) |
| A2 | SEL-1 — reparo do `== 6` | **Resolvida** (decisão 6: opção (b), fração 2/3) |
| A3 | A7-1 — reparo do piso do R1 | **Resolvida quanto à opção** (decisão 4: (a), N=10.000); recalibração pendente antes do congelamento |
| A4 | H1 — opções A vs B + destino dos testes | **Resolvida** (decisão 3: A + fixtures sintéticas) |
| A5 | FAM-1 — V2 na família global (m=15) ou separada (m=1) | **Resolvida** (decisão 5: m=15) |
| A6 | BIN-1 — nulo alternativo ou complementar permanente | **Resolvida** (decisão 8: complementar permanente) |
| A7 | U05/Q1 — limiar de divergência e destino das revisões (incl. volume zero) | **Parcial**: destino da divergência resolvido (quarentena, decisão 12); **limiar pendente**; destino do volume zero pendente |
| A8 | C6 — mapeamento vs ampliação do enum | **Resolvida** (decisão 7: manter mapeamento) |
| A9 | U13 — mecanismo de âncora externa | **Resolvida quanto à escolha** (decisão 12: OpenTimestamps, 1ª opção); validação técnica pendente |
| A10 | I14 — mudar ou não o contrato `PerformanceSnapshot` | **Parcial / conflito real**: contrato preservado (decisão 11); solução preferida do plano (ler `evaluations` direto) **não** confirmada — investigação pendente |

### 5.14.2 Decisões humanas §8 não decididas pelo Atlas

**Decididas (total ou parcialmente):** DH-0.1 (#1); DH-B.1 (#4, provisório);
DH-B.2 (#5); DH-B.3 (#6); DH-B.4 (#7); DH-B.6 (#9); DH-B.7 (#8); DH-D.1 (#3);
DH-D.3 (#9); DH-E.1 (#12, parcial — destino sim, limiar não); DH-E.3 (#12, 1ª opção,
validação pendente). DH-A.1 (#2): condição confirmada, texto canônico pendente.
DH-C.1 (#10): reformulada, valor pendente. DH-C.2 (#11): conflito real, investigação
pendente. DH-D.2 (#12): sinalização confirmada, destino pendente.

**Não decididas — continuam pendentes:**

| # | Decisão | Trava | Fase |
|---|---|---|---|
| P-0.2 | DH-0.2 / DH-F4.1 — autorizar o início da Fase 4 (escopo `fase`) e cada experimento | **Toda a Fase 4; gate de entrada da fase A** | A (entrada) |
| P-A.2 | DH-A.2 / DH-F4.7 — aprovar os 7 instantes de congelamento por série | `FREEZE_FORWARD_v1.json`, F4-BASE | A |
| P-A.3 | DH-A.3 / DH-F4.8 — exceção `!storage/forward/` no `.gitignore` e retenção dos lotes | F4-BASE | A |
| P-A.4 | DH-A.4 / DH-F4.13 — emenda aditiva do vocabulário `forward` | F4-BASE | A |
| P-A.5 | DH-A.5 / DH-F4.4 — holdout no pacote de auditoria: sim ou não | `montar_pacote.py` | A |
| P-A.6 | DH-A.6 / DH-F4.9 — hospedagem do agendador de coleta | Coleta forward; patamar 0 | A (decidir) |
| P-A.7 | DH-A.7 / G1 — isenções: chamadores legítimos de `run_experiment`/`learn()` | Imposição de G1 (portão da fase B) | A (inventário) |
| P-B.5 | DH-B.5 / DH-F4.5 (critérios) — limiares A1–A12/R1–R4, PF `inf`, A6 ×1,5, A4 0,2%/trade | Congelamento de critérios (C5); SEL-2, COST-1/U03, U06 | B |
| P-C.3 | DH-C.3 / U04 — IC (de PF e por célula) vira critério futuro? | Uso decisório futuro do IC de PF/por célula | C (futuro) |
| P-C.4 | DH-C.4 / B5b — hipótese motora exige IC positivo para existir? | Geração de hipóteses motoras | C |
| P-D.2 | DH-D.2 / Q1/U05 — destino do volume zero | Q1 (bloqueio total), U05 | D |
| P-E.2 | DH-E.2 / DH-F4.11 — limiar de alerta de salto de preço V9 (±30%/±25% propostos) | Validação forward V9; U05 | E |
| P-E.4 | DH-E.4 / U10 — pré-registro do estudo de regime; qualquer mudança para ctx-v2 | U10 | E |
| P-E.5 | DH-E.5 / U11 — limiares do monitor v1 (§4.6.2) | U11 como aprovado (sem ela, provisórios e marcados como tal) | E |
| P-E.6 | DH-E.6 / U15 — cada ativo novo | Expansão do universo | E (e depois) |
| P-E.7 | DH-E.7 / U16 — pré-registro do estudo de sazonalidade/horário e eventos B3 | U16 | E |
| P-E.8 | DH-E.8 / DH-F4.10 — publicação descritiva antes do patamar 2 | Boletins mensais descritivos ou silêncio até ~dez/2027 | E (boletins) |
| P-E.9 | DH-E.9 / DH-F4.14 — envio ao auditor: anexação + confirmação ("já") do Kauã, com log assinado | Entrega do pacote de auditoria (agora ao Atlas, não ao Luffy) | E/F (entrega) |
| P-F.1 | DH-F.1 / DUP — fundir `trend_rsi.py` e `trend_rsi_breakout.py` | Só a fusão das duas estratégias registradas | F |
| P-F.2 | DH-F.2 / U06 — efeito mínimo (0,2%/trade, piso A4) | Parâmetro do cálculo de poder (é DH-B.5; muda junto) | E |
| P-F.3 | DH-F.3 / MORTO — manter `data/stooq.py` como referência histórica | Só a remoção desse arquivo | F |
| P-F.4 | DH-F.4 / CLEAR-RO — liberação do somente-leitura só por decisão humana | Desenho do registro da liberação | A |

**Observação sobre P-F.2:** é o mesmo parâmetro de P-B.5 (A4) — decide-se uma vez, em DH-B.5.

### 5.14.3 Diagnóstico §8 (6 decisões imediatas) — estado

Todas as 6 decididas: nº 1 gate do Luffy → #1; nº 2 errata B5 → #2; nº 3 H1 → #3;
nº 4 A7 × piso do R1 → #4; nº 5 WF `== 6` → #6; nº 6 custos B3/FIIs e proventos → #9.

### 5.14.4 Fase 4 §9.5 (14 decisões) — estado

**Decididas:** nº 2 (parcial — auditor substituído; nova revisão da Fase 3 e "se reprovar
por mérito" pendentes); nº 3 (#7); nº 6 (#9); nº 12 (#2 — condição confirmada, texto
pendente). **Não decididas:** nº 1 (autorizar a Fase 4 — P-0.2); nº 4 (holdout no pacote —
P-A.5); nº 5 (limiares do monitor + critérios do seletor forward — P-B.5/P-E.5; só o alfa
foi confirmado provisoriamente, #4); nº 7 (tabela de congelamento — P-A.2); nº 8
(versionamento `storage/forward/` — P-A.3); nº 9 (hospedagem do agendador — P-A.6);
nº 10 (publicação descritiva — P-E.8); nº 11 (limiar V9 — P-E.2); nº 13 (emenda de
vocabulário `forward` — P-A.4); nº 14 (envio ao auditor — P-E.9, com auditor trocado
para o Atlas).

---

## 5.15 Tabela-resumo

| Decisão do Atlas | O que o plano previa | O que o Atlas decidiu | Conflito? | Resolução proposta |
|---|---|---|---|---|
| 1. Auditoria | DH-0.1 (§8.0): Atlas como auditor (proposta do diagnóstico §1) | Atlas assume auditoria; Kauã, autoridade final | Sem conflito | Nenhuma. Registrar a decisão e atualizar os docs (G-LUFFY, §3.2). Nova revisão da Fase 3 pelo Atlas continua pendente (X8) |
| 2. B5 | DH-A.1 (§8.1): pré-aprovar texto canônico das 14 erratas antes do script | Correção aprovada condicionada ao texto canônico; 14 erratas individuais antes do script | Sem conflito | Nenhuma. Apresentar o texto canônico para pré-aprovação (DH-A.1 só fecha com o texto). Corrigir a inconsistência interna do plano X5 (B5 × §10.1 nº 18) |
| 3. H1 | A4 (§10.2) / DH-D.1 (§8.4): opção A ou B + destino dos testes (i)/(ii)/(iii) | Opção A (fato histórico, proibição de repetição) + testes com fixtures sintéticas (ii) | Sem conflito | Nenhuma. A4 totalmente resolvida |
| 4. A7/R1 | A3 (§10.2) / DH-B.1 (§8.2): (a) N, (b) alfa, (c) A7, (a)+(b) | (a) N = 10.000; alfa 0,01/0,04 provisório; recalibração antes do congelamento | Sem conflito | Nenhuma quanto à opção. Recalibração sequenciada antes do congelamento; atualizar o gate da fase B para m = 15 (X4); reexecutar R1 como novos registros (seed muda) |
| 5. FAM-1 | A5 (§10.2) / DH-B.2 (§8.2): m = 15 ou m = 1 | m = 15 (V2 na família global) | Sem conflito | Nenhuma. Recorrigição append-only conforme §B.1 3.2 |
| 6. SEL-1 | A2 (§10.2) / DH-B.3 (§8.2): (a) `>=`, (b) `>=` + piso proporcional, (c) janelas fixas, (d) blocos A8 | Opção B = plano (b): ≥ 4 janelas e ≥ 2/3 (para 14 janelas, ≥ 10) | Sem conflito | Nenhuma. Gate DH-§8.5 satisfeito com fração 2/3; critério 4 = `>= 4` e `>= ceil(2/3 · n)` |
| 7. SEL-2 / C6 | A8 (§10.2) / DH-B.4 (§8.2): manter mapeamento via `evidence_summary` ou ampliar o enum | Manter mapeamento via `evidence_summary` | Sem conflito | Nenhuma. A8/C6 resolvidos |
| 8. BIN-1 | A6 (§10.2) / DH-B.7 (§8.2): propor nulo alternativo ou manter complementar permanente | Manter como métrica complementar; sem inventar nulo | Sem conflito | Nenhuma. Gap do nulo fica como limitação conhecida; quarentena da fase B entra |
| 9. Custos | DH-B.6 (§8.2) / DH-D.3 (§8.4): emolumentos ~0,03%, slippage 10 bps; proventos ajustado ou eventos separados | Emolumentos ~0,03%, slippage 10 bps, proventos ajustados como padrão, comparações entre tratamentos bloqueadas | Sem conflito | Nenhuma. DH-B.5 (A6 ×1,5, A4, PF `inf`) continua pendente (P-B.5) |
| 10. SAMP-1 | A1 (§10.2) / DH-C.1 (§8.3): decidir o valor do piso de existência | Não congelar número arbitrário; análise de sensibilidade; distinguir sem evidência / sem poder / evidência negativa / evidência positiva | **Sequenciamento** (com acréscimo de conteúdo) | Atualizar o §6 fase C: o item pendente passa a ser a análise de sensibilidade, não o número. Resolver a tensão SAMP-1 × U06 (X2) e o parâmetro A4 em aberto (P-B.5) antes da fase C; perguntar a Kauã/Atlas se a distinção quádrupla implica gravar marcado em vez de não gravar |
| 11. I14 | A10 (§10.2) / DH-C.2 (§8.3): ler `evaluations` direto (preferida) ou campo novo no contrato | Preservar o contrato; investigar solução sem leitura direta fora da arquitetura | **Real (parcial)** | Investigar caminhos de leitura mediados pela arquitetura (ex.: `learning/adapters.py`, serviço de consulta do monitor, modelo de leitura derivado) e submeter a Kauã/Atlas antes da fase C. Leitura direta só como fallback com aprovação explícita. Não implementar I14 na forma do plano até lá |
| 12. U05/U13 | A7 (§10.2, limiar + destino) / DH-E.1, DH-D.2; A9 (§10.2) / DH-E.3: âncora OpenTimestamps, gist ou outro | Divergência gera registro e quarentena; volume zero sinalizado; OpenTimestamps 1ª opção (após validação técnica); limiares a calibrar | Sem conflito (parcial nas pendências) | Nenhuma quanto às escolhas. Pendentes: calibração do limiar de divergência (fase E), destino do volume zero (fase D, DH-D.2), limiar V9 (fase E, DH-E.2) e validação técnica do OpenTimestamps antes de U13 |

**Contagem:** 10 sem conflito; 1 sequenciamento (decisão 10); 1 conflito real parcial
(decisão 11). Nenhum conflito real total: em nenhum dos 12 itens o Atlas decidiu o
oposto do que o plano previa como única opção — nos itens em que o plano oferecia
opções, o Atlas escolheu uma delas; nos itens em que o plano pedia um valor, o Atlas
ou fixou o valor (decisões 4, 6) ou adiou a fixação com um passo novo (decisão 10).

---

*Fim do rascunho §5 — somente preparação. Nenhum código, teste, dado ou banco alterado;
nenhum commit; holdout não aberto. Próximo passo: revisão desta seção e das demais
seções da resposta pelo coordenador, e decisão de Kauã/Atlas sobre a resolução proposta
para I14 (§5.11) e sobre as pendências §5.14 antes de qualquer implementação.*

---

*Fim do rascunho — Resposta à revisão da Etapa 3. Preparação apenas: nenhum
código, teste ou dado foi alterado; nenhum commit feito; banco real não
escrito; holdout não aberto. Próximo passo: revisão deste rascunho e, após
aprovação de Kauã/Atlas dos itens acima, autorização para a Etapa 4
(implementação).*
