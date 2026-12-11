# Pacote de erratas B5 — preparação para aprovação

**Status: RASCUNHO — PROPOSTA, NÃO APROVADA. NADA AQUI FOI EXECUTADO.**

Este pacote prepara a execução das 14 erratas do B5 (Fase 3, Etapa 1,
Especialista 2). Nenhum aprendizado mudou de estado, nenhuma hipótese
foi revisada ou revogada, nenhum registro foi escrito no banco. A
execução depende das aprovações abaixo.

Fonte dos textos: `docs/REVISAO_INTEGRADA_ETAPA3.md` §2.1 (14 erratas),
§2.2 (2 hipóteses motoras), §2.3 (critério substituto) — copiados
literalmente para `docs/B5_ERRATAS_CANONICAS.json` (fonte única legível
por máquina; este documento é gerado a partir dele). Textos com a
marcação markdown (`**` e crases) presente na revisão — ver a questão
aberta em §6.

## O que está pronto e o que falta

| Item | Status |
|---|---|
| Correção de código do B5 (`learning/engine.py`, `learning/adapters.py` + 26 testes red-green) | **Pronto** (commit `d353461`) — não depende dos textos |
| Textos canônicos das 14 erratas (§1) | Pronto para aprovação — **P-03** |
| Revisão das 2 hipóteses motoras (§3) | Pronta para aprovação — **P-03** (ou a revogação, **P-34**) |
| Texto substituto do critério B5 (§4) | Pronto para aprovação — **P-04** |
| Mecanismo de vínculo `errata_de:` (§2) | Pronto para aprovação — **P-04** |
| `symbol`/`timeframe` do `AnalysisReport` consolidado | Proposta pronta — **P-52** (`CONSOLIDADO` / `—`) |
| Script one-shot (§5) | Rascunho pronto; mecânica validada em cópia `/tmp` do banco; **NÃO EXECUTAR** sem P-03+P-04 |

# 1. As 14 erratas B5 — textos finais revisados

Regras iguais nas 14 (revisão §2.1): cada correção é um novo
`LearningRecord` append-only; o registro original é preservado intacto;
os números pontuais (expectância, PF, n) **não** são revogados como
medidas descritivas — só a alegação "com evidência de vantagem" e
qualquer derivação dela. Em todas as 14: R1 p (bruto) > 0,05 e R1 p
corrigido (Bonferroni, m = 14, derivado) = 1,0.

| Errata | seq | Subclasse | Veredicto correto |
|---|---|---|---|
| E-B5-01 | 4 | B | sem evidência de vantagem |
| E-B5-02 | 5 | B | sem evidência de vantagem |
| E-B5-03 | 6 | B | sem evidência de vantagem |
| E-B5-04 | 10 | B | sem evidência de vantagem |
| E-B5-05 | 11 | B | sem evidência de vantagem |
| E-B5-06 | 12 | A | sem evidência de vantagem |
| E-B5-07 | 13 | B | sem evidência de vantagem |
| E-B5-08 | 14 | B | sem evidência de vantagem |
| E-B5-09 | 15 | B | sem evidência de vantagem |
| E-B5-10 | 16 | A | sem evidência de vantagem |
| E-B5-11 | 23 | A | sem evidência de vantagem |
| E-B5-12 | 25 | A | sem evidência de vantagem |
| E-B5-13 | 26 | A | sem evidência de vantagem |
| E-B5-14 | 28 | A | sem evidência de vantagem |

Subclasse A: 6 erratas (seq 12, 16, 23, 25, 26, 28). Subclasse B: 8
erratas (seq 4, 5, 6, 10, 11, 13, 14, 15).

## E-B5-01 — seq 4

- **Identificação:** seq 4 · `learning_id` `213ce6d1-66b3-4178-9093-bb01fe4197e8` ·
  macd v1.0.0 · BTC · 1h ·
  global · avaliação de origem: `80a997d5-fb9f-4be5-a448-616cc201a9bc` ·
  **Subclasse B — IC negativo (ou herdado do global)**.
- **Statement original (conferido no banco):** "macd v1.0.0 em BTC 1h (desenvolvimento): 72 trades, expectância 0,73%, PF 1,31, R1 p=0,25 — com evidência de vantagem"
- **Texto de correção (canônico final):** "Errata B5 (errata_de `213ce6d1-66b3-4178-9093-bb01fe4197e8`): o aprendizado macd v1.0.0 em BTC 1h (global), 72 trades, expectância 0,73%, PF 1,31, **não tem evidência de vantagem — sem evidência de vantagem**. O IC 90% do bootstrap tem limite inferior −0,0059 (24 meses) e inclui zero e valores negativos; R1 p = 0,25 (bruto), 1,0 corrigido (Bonferroni, m = 14). Expectância e PF pontuais positivos não demonstram vantagem sem intervalo de confiança positivo e sem R1 significativo."
- **Ficha de gravação:** title "Errata B5 (E-B5-01) — macd v1.0.0 BTC 1h (global)"; confidence `baixa`;
  evidence_refs `("errata_de:213ce6d1-66b3-4178-9093-bb01fe4197e8", "80a997d5-fb9f-4be5-a448-616cc201a9bc")`.

## E-B5-02 — seq 5

- **Identificação:** seq 5 · `learning_id` `a05653f3-4cae-489c-909d-388f3bc36ae9` ·
  macd v1.0.0 · BTC · 1h ·
  consolidacao · avaliação de origem: `80a997d5-fb9f-4be5-a448-616cc201a9bc` ·
  **Subclasse B — IC negativo (ou herdado do global)**.
- **Statement original (conferido no banco):** "macd v1.0.0 em BTC 1h (consolidacao): 55 trades, expectância 0,47%, PF 1,12 — com evidência de vantagem"
- **Texto de correção (canônico final):** "Errata B5 (errata_de `a05653f3-4cae-489c-909d-388f3bc36ae9`): o aprendizado macd v1.0.0 em BTC 1h (consolidacao), 55 trades, expectância 0,47%, PF 1,12, **não tem evidência de vantagem — sem evidência de vantagem**. A célula não tem IC próprio; o IC global herdado tem limite inferior −0,0059 e inclui zero e valores negativos; R1 p herdado = 0,25 (bruto), 1,0 corrigido (Bonferroni, m = 14). Expectância e PF pontuais positivos não demonstram vantagem sem intervalo de confiança positivo próprio da célula e sem R1 significativo."
- **Ficha de gravação:** title "Errata B5 (E-B5-02) — macd v1.0.0 BTC 1h (consolidacao)"; confidence `baixa`;
  evidence_refs `("errata_de:a05653f3-4cae-489c-909d-388f3bc36ae9", "80a997d5-fb9f-4be5-a448-616cc201a9bc")`.

## E-B5-03 — seq 6

- **Identificação:** seq 6 · `learning_id` `589a37db-4927-4ce2-8c3c-cad982ea89c9` ·
  macd v1.0.0 · BTC · 1h ·
  tendencia · avaliação de origem: `80a997d5-fb9f-4be5-a448-616cc201a9bc` ·
  **Subclasse B — IC negativo (ou herdado do global)**.
- **Statement original (conferido no banco):** "macd v1.0.0 em BTC 1h (tendencia): 17 trades, expectância 1,59%, PF 2,07 — com evidência de vantagem"
- **Texto de correção (canônico final):** "Errata B5 (errata_de `589a37db-4927-4ce2-8c3c-cad982ea89c9`): o aprendizado macd v1.0.0 em BTC 1h (tendencia), 17 trades, expectância 1,59%, PF 2,07, **não tem evidência de vantagem — sem evidência de vantagem**. A célula não tem IC próprio; o IC global herdado tem limite inferior −0,0059 e inclui zero e valores negativos; R1 p herdado = 0,25 (bruto), 1,0 corrigido (Bonferroni, m = 14). Expectância e PF pontuais positivos, com 17 trades, não demonstram vantagem sem intervalo de confiança positivo próprio da célula e sem R1 significativo."
- **Ficha de gravação:** title "Errata B5 (E-B5-03) — macd v1.0.0 BTC 1h (tendencia)"; confidence `baixa`;
  evidence_refs `("errata_de:589a37db-4927-4ce2-8c3c-cad982ea89c9", "80a997d5-fb9f-4be5-a448-616cc201a9bc")`.

## E-B5-04 — seq 10

- **Identificação:** seq 10 · `learning_id` `14801a34-9480-4a97-9f57-6b2025b6dbea` ·
  trend_rsi v1.0.0 · BTC · 1d ·
  global · avaliação de origem: `01640ba5-b9ce-47ac-b7cd-73b71d5e4a1f` ·
  **Subclasse B — IC negativo (ou herdado do global)**.
- **Statement original (conferido no banco):** "trend_rsi v1.0.0 em BTC 1d (desenvolvimento): 16 trades, expectância 5,80%, PF 2,05, R1 p=0,15 — com evidência de vantagem"
- **Texto de correção (canônico final):** "Errata B5 (errata_de `14801a34-9480-4a97-9f57-6b2025b6dbea`): o aprendizado trend_rsi v1.0.0 em BTC 1d (global), 16 trades, expectância 5,80%, PF 2,05, **não tem evidência de vantagem — sem evidência de vantagem**. O IC 90% do bootstrap tem limite inferior −0,0171 (14 meses) e inclui zero e valores negativos; R1 p = 0,15 (bruto), 1,0 corrigido (Bonferroni, m = 14). Expectância e PF pontuais positivos, com 16 trades, não demonstram vantagem sem intervalo de confiança positivo e sem R1 significativo."
- **Ficha de gravação:** title "Errata B5 (E-B5-04) — trend_rsi v1.0.0 BTC 1d (global)"; confidence `baixa`;
  evidence_refs `("errata_de:14801a34-9480-4a97-9f57-6b2025b6dbea", "01640ba5-b9ce-47ac-b7cd-73b71d5e4a1f")`.

## E-B5-05 — seq 11

- **Identificação:** seq 11 · `learning_id` `418798c7-6b4d-4db3-9dea-e3a82d591e79` ·
  trend_rsi v1.0.0 · BTC · 1d ·
  consolidacao · avaliação de origem: `01640ba5-b9ce-47ac-b7cd-73b71d5e4a1f` ·
  **Subclasse B — IC negativo (ou herdado do global)**.
- **Statement original (conferido no banco):** "trend_rsi v1.0.0 em BTC 1d (consolidacao): 14 trades, expectância 7,04%, PF 2,41 — com evidência de vantagem"
- **Texto de correção (canônico final):** "Errata B5 (errata_de `418798c7-6b4d-4db3-9dea-e3a82d591e79`): o aprendizado trend_rsi v1.0.0 em BTC 1d (consolidacao), 14 trades, expectância 7,04%, PF 2,41, **não tem evidência de vantagem — sem evidência de vantagem**. A célula não tem IC próprio; o IC global herdado tem limite inferior −0,0171 e inclui zero e valores negativos; R1 p herdado = 0,15 (bruto), 1,0 corrigido (Bonferroni, m = 14). Expectância e PF pontuais positivos, com 14 trades, não demonstram vantagem sem intervalo de confiança positivo próprio da célula e sem R1 significativo."
- **Ficha de gravação:** title "Errata B5 (E-B5-05) — trend_rsi v1.0.0 BTC 1d (consolidacao)"; confidence `baixa`;
  evidence_refs `("errata_de:418798c7-6b4d-4db3-9dea-e3a82d591e79", "01640ba5-b9ce-47ac-b7cd-73b71d5e4a1f")`.

## E-B5-06 — seq 12

- **Identificação:** seq 12 · `learning_id` `e4d6161e-84b8-4d5c-a6e8-ef9df3ebde42` ·
  macd v1.0.0 · BTC · 1d ·
  global · avaliação de origem: `fb71b7ee-c4a5-498d-96b1-3440294ee774` ·
  **Subclasse A — bootstrap `None` (ausência de IC)**.
- **Statement original (conferido no banco):** "macd v1.0.0 em BTC 1d (desenvolvimento): 4 trades, expectância 13,12%, PF 2,68, R1 p=0,73 — com evidência de vantagem"
- **Texto de correção (canônico final):** "Errata B5 (errata_de `e4d6161e-84b8-4d5c-a6e8-ef9df3ebde42`): o aprendizado macd v1.0.0 em BTC 1d (global), 4 trades, expectância 13,12%, PF 2,68, **não tem evidência de vantagem — sem evidência de vantagem; sem intervalo de confiança**. O bootstrap é `None`: os trades cobrem apenas 4 meses, abaixo do mínimo de 12 meses, e não existe IC; R1 p = 0,73 (bruto), 1,0 corrigido (Bonferroni, m = 14). Expectância e PF pontuais positivos, com 4 trades e sem IC, não demonstram vantagem."
- **Ficha de gravação:** title "Errata B5 (E-B5-06) — macd v1.0.0 BTC 1d (global)"; confidence `baixa`;
  evidence_refs `("errata_de:e4d6161e-84b8-4d5c-a6e8-ef9df3ebde42", "fb71b7ee-c4a5-498d-96b1-3440294ee774")`.

## E-B5-07 — seq 13

- **Identificação:** seq 13 · `learning_id` `042a8a87-304f-433d-a98c-75c6a1fb9562` ·
  trend_rsi v1.0.0 · ETH · 1d ·
  global · avaliação de origem: `dfdfe366-19b7-4c0a-a3ef-923faf1be1f3` ·
  **Subclasse B — IC negativo (ou herdado do global)**.
- **Statement original (conferido no banco):** "trend_rsi v1.0.0 em ETH 1d (desenvolvimento): 16 trades, expectância 3,81%, PF 1,32, R1 p=0,35 — com evidência de vantagem"
- **Texto de correção (canônico final):** "Errata B5 (errata_de `042a8a87-304f-433d-a98c-75c6a1fb9562`): o aprendizado trend_rsi v1.0.0 em ETH 1d (global), 16 trades, expectância 3,81%, PF 1,32, **não tem evidência de vantagem — sem evidência de vantagem**. O IC 90% do bootstrap tem limite inferior −0,0455 (14 meses) e inclui zero e valores negativos; R1 p = 0,35 (bruto), 1,0 corrigido (Bonferroni, m = 14). Expectância e PF pontuais positivos, com 16 trades, não demonstram vantagem sem intervalo de confiança positivo e sem R1 significativo."
- **Ficha de gravação:** title "Errata B5 (E-B5-07) — trend_rsi v1.0.0 ETH 1d (global)"; confidence `baixa`;
  evidence_refs `("errata_de:042a8a87-304f-433d-a98c-75c6a1fb9562", "dfdfe366-19b7-4c0a-a3ef-923faf1be1f3")`.

## E-B5-08 — seq 14

- **Identificação:** seq 14 · `learning_id` `42d2ddd7-0aff-41b5-b17a-deeb09c30d1a` ·
  trend_rsi v1.0.0 · ETH · 1d ·
  tendencia · avaliação de origem: `dfdfe366-19b7-4c0a-a3ef-923faf1be1f3` ·
  **Subclasse B — IC negativo (ou herdado do global)**.
- **Statement original (conferido no banco):** "trend_rsi v1.0.0 em ETH 1d (tendencia): 5 trades, expectância 3,91%, PF 2,14 — com evidência de vantagem"
- **Texto de correção (canônico final):** "Errata B5 (errata_de `42d2ddd7-0aff-41b5-b17a-deeb09c30d1a`): o aprendizado trend_rsi v1.0.0 em ETH 1d (tendencia), 5 trades, expectância 3,91%, PF 2,14, **não tem evidência de vantagem — sem evidência de vantagem**. A célula não tem IC próprio; o IC global herdado tem limite inferior −0,0455 e inclui zero e valores negativos; R1 p herdado = 0,35 (bruto), 1,0 corrigido (Bonferroni, m = 14). Expectância e PF pontuais positivos, com 5 trades, não demonstram vantagem sem intervalo de confiança positivo próprio da célula e sem R1 significativo."
- **Ficha de gravação:** title "Errata B5 (E-B5-08) — trend_rsi v1.0.0 ETH 1d (tendencia)"; confidence `baixa`;
  evidence_refs `("errata_de:42d2ddd7-0aff-41b5-b17a-deeb09c30d1a", "dfdfe366-19b7-4c0a-a3ef-923faf1be1f3")`.

## E-B5-09 — seq 15

- **Identificação:** seq 15 · `learning_id` `0e5c301e-f135-4c51-b72e-c35b6954bdea` ·
  trend_rsi v1.0.0 · ETH · 1d ·
  consolidacao · avaliação de origem: `dfdfe366-19b7-4c0a-a3ef-923faf1be1f3` ·
  **Subclasse B — IC negativo (ou herdado do global)**.
- **Statement original (conferido no banco):** "trend_rsi v1.0.0 em ETH 1d (consolidacao): 11 trades, expectância 3,76%, PF 1,21 — com evidência de vantagem"
- **Texto de correção (canônico final):** "Errata B5 (errata_de `0e5c301e-f135-4c51-b72e-c35b6954bdea`): o aprendizado trend_rsi v1.0.0 em ETH 1d (consolidacao), 11 trades, expectância 3,76%, PF 1,21, **não tem evidência de vantagem — sem evidência de vantagem**. A célula não tem IC próprio; o IC global herdado tem limite inferior −0,0455 e inclui zero e valores negativos; R1 p herdado = 0,35 (bruto), 1,0 corrigido (Bonferroni, m = 14). Expectância e PF pontuais positivos, com 11 trades, não demonstram vantagem sem intervalo de confiança positivo próprio da célula e sem R1 significativo."
- **Ficha de gravação:** title "Errata B5 (E-B5-09) — trend_rsi v1.0.0 ETH 1d (consolidacao)"; confidence `baixa`;
  evidence_refs `("errata_de:0e5c301e-f135-4c51-b72e-c35b6954bdea", "dfdfe366-19b7-4c0a-a3ef-923faf1be1f3")`.

## E-B5-10 — seq 16

- **Identificação:** seq 16 · `learning_id` `06ba0c52-bfa8-4666-b88f-63ecafb7b455` ·
  macd v1.0.0 · ETH · 1d ·
  global · avaliação de origem: `8b978bdf-4ef3-4365-b439-9df2e0021e31` ·
  **Subclasse A — bootstrap `None` (ausência de IC)**.
- **Statement original (conferido no banco):** "macd v1.0.0 em ETH 1d (desenvolvimento): 4 trades, expectância 11,24%, PF 2,77, R1 p=0,42 — com evidência de vantagem"
- **Texto de correção (canônico final):** "Errata B5 (errata_de `06ba0c52-bfa8-4666-b88f-63ecafb7b455`): o aprendizado macd v1.0.0 em ETH 1d (global), 4 trades, expectância 11,24%, PF 2,77, **não tem evidência de vantagem — sem evidência de vantagem; sem intervalo de confiança**. O bootstrap é `None`: os trades cobrem apenas 4 meses, abaixo do mínimo de 12 meses, e não existe IC; R1 p = 0,42 (bruto), 1,0 corrigido (Bonferroni, m = 14). Expectância e PF pontuais positivos, com 4 trades e sem IC, não demonstram vantagem."
- **Ficha de gravação:** title "Errata B5 (E-B5-10) — macd v1.0.0 ETH 1d (global)"; confidence `baixa`;
  evidence_refs `("errata_de:06ba0c52-bfa8-4666-b88f-63ecafb7b455", "8b978bdf-4ef3-4365-b439-9df2e0021e31")`.

## E-B5-11 — seq 23

- **Identificação:** seq 23 · `learning_id` `1dd09e31-c3b5-4513-9fd5-2bf828f5c9f8` ·
  trend_rsi v1.0.0 · HGLG11 · 1d ·
  global · avaliação de origem: `f4ea9977-775d-4025-b916-1e21bdb78b98` ·
  **Subclasse A — bootstrap `None` (ausência de IC)**.
- **Statement original (conferido no banco):** "trend_rsi v1.0.0 em HGLG11 1d (desenvolvimento): 13 trades, expectância 0,39%, PF 1,39, R1 p=0,56 — com evidência de vantagem"
- **Texto de correção (canônico final):** "Errata B5 (errata_de `1dd09e31-c3b5-4513-9fd5-2bf828f5c9f8`): o aprendizado trend_rsi v1.0.0 em HGLG11 1d (global), 13 trades, expectância 0,39%, PF 1,39, **não tem evidência de vantagem — sem evidência de vantagem; sem intervalo de confiança**. O bootstrap é `None`: os trades cobrem apenas 11 meses, abaixo do mínimo de 12 meses, e não existe IC; R1 p = 0,56 (bruto), 1,0 corrigido (Bonferroni, m = 14). Expectância e PF pontuais positivos, com 13 trades e sem IC, não demonstram vantagem."
- **Ficha de gravação:** title "Errata B5 (E-B5-11) — trend_rsi v1.0.0 HGLG11 1d (global)"; confidence `baixa`;
  evidence_refs `("errata_de:1dd09e31-c3b5-4513-9fd5-2bf828f5c9f8", "f4ea9977-775d-4025-b916-1e21bdb78b98")`.

## E-B5-12 — seq 25

- **Identificação:** seq 25 · `learning_id` `92259481-1d5c-41ec-8d26-bccd8fba4206` ·
  macd v1.0.0 · HGLG11 · 1d ·
  global · avaliação de origem: `826016d2-cf9d-446f-9fd8-eae864029268` ·
  **Subclasse A — bootstrap `None` (ausência de IC)**.
- **Statement original (conferido no banco):** "macd v1.0.0 em HGLG11 1d (desenvolvimento): 4 trades, expectância 1,25%, PF 3,21, R1 p=0,56 — com evidência de vantagem"
- **Texto de correção (canônico final):** "Errata B5 (errata_de `92259481-1d5c-41ec-8d26-bccd8fba4206`): o aprendizado macd v1.0.0 em HGLG11 1d (global), 4 trades, expectância 1,25%, PF 3,21, **não tem evidência de vantagem — sem evidência de vantagem; sem intervalo de confiança**. O bootstrap é `None`: os trades cobrem apenas 4 meses, abaixo do mínimo de 12 meses, e não existe IC; R1 p = 0,56 (bruto), 1,0 corrigido (Bonferroni, m = 14). Expectância e PF pontuais positivos, com 4 trades e sem IC, não demonstram vantagem."
- **Ficha de gravação:** title "Errata B5 (E-B5-12) — macd v1.0.0 HGLG11 1d (global)"; confidence `baixa`;
  evidence_refs `("errata_de:92259481-1d5c-41ec-8d26-bccd8fba4206", "826016d2-cf9d-446f-9fd8-eae864029268")`.

## E-B5-13 — seq 26

- **Identificação:** seq 26 · `learning_id` `ac2fe96b-453a-403e-8bec-3b8ba6bcc9bb` ·
  trend_rsi v1.0.0 · MXRF11 · 1d ·
  global · avaliação de origem: `f45dbb7e-3fa3-4c63-89bc-9173cc0945dd` ·
  **Subclasse A — bootstrap `None` (ausência de IC)**.
- **Statement original (conferido no banco):** "trend_rsi v1.0.0 em MXRF11 1d (desenvolvimento): 13 trades, expectância 0,35%, PF 1,45, R1 p=0,64 — com evidência de vantagem"
- **Texto de correção (canônico final):** "Errata B5 (errata_de `ac2fe96b-453a-403e-8bec-3b8ba6bcc9bb`): o aprendizado trend_rsi v1.0.0 em MXRF11 1d (global), 13 trades, expectância 0,35%, PF 1,45, **não tem evidência de vantagem — sem evidência de vantagem; sem intervalo de confiança**. O bootstrap é `None`: os trades cobrem apenas 11 meses, abaixo do mínimo de 12 meses, e não existe IC; R1 p = 0,64 (bruto), 1,0 corrigido (Bonferroni, m = 14). Expectância e PF pontuais positivos, com 13 trades e sem IC, não demonstram vantagem."
- **Ficha de gravação:** title "Errata B5 (E-B5-13) — trend_rsi v1.0.0 MXRF11 1d (global)"; confidence `baixa`;
  evidence_refs `("errata_de:ac2fe96b-453a-403e-8bec-3b8ba6bcc9bb", "f45dbb7e-3fa3-4c63-89bc-9173cc0945dd")`.

## E-B5-14 — seq 28

- **Identificação:** seq 28 · `learning_id` `cbc86d03-1d4a-4cb0-9528-c12cdce3c078` ·
  macd v1.0.0 · MXRF11 · 1d ·
  global · avaliação de origem: `0c78043b-cb36-4210-8615-051f7e063a0f` ·
  **Subclasse A — bootstrap `None` (ausência de IC)**.
- **Statement original (conferido no banco):** "macd v1.0.0 em MXRF11 1d (desenvolvimento): 2 trades, expectância 4,80%, PF 3,15, R1 p=0,78 — com evidência de vantagem"
- **Texto de correção (canônico final):** "Errata B5 (errata_de `cbc86d03-1d4a-4cb0-9528-c12cdce3c078`): o aprendizado macd v1.0.0 em MXRF11 1d (global), 2 trades, expectância 4,80%, PF 3,15, **não tem evidência de vantagem — sem evidência de vantagem; sem intervalo de confiança**. O bootstrap é `None`: os trades cobrem apenas 2 meses, abaixo do mínimo de 12 meses, e não existe IC; R1 p = 0,78 (bruto), 1,0 corrigido (Bonferroni, m = 14). Expectância e PF pontuais positivos, com 2 trades e sem IC, não demonstram vantagem."
- **Ficha de gravação:** title "Errata B5 (E-B5-14) — macd v1.0.0 MXRF11 1d (global)"; confidence `baixa`;
  evidence_refs `("errata_de:cbc86d03-1d4a-4cb0-9528-c12cdce3c078", "0c78043b-cb36-4210-8615-051f7e063a0f")`.

# 2. Mecanismo de vínculo errata→original

## Por que não `correction_of`

A tabela `learnings` **não tem coluna `correction_of`** (DDL em
`core/memory.py:380–385`; `EXPECTED_COLUMNS["learnings"]` em
`core/memory.py:509–510`; `_CORRECTION_TABLES` só cobre
trades/contexts/evaluations). `append_learning`
(`core/memory.py:1188–1197`) nem aceita `correction_of`. A única forma
de "preenchê-lo" seria `ALTER TABLE learnings ADD COLUMN correction_of`
— proibido pelo próprio plano (§10.1 nº 18 e Apêndice B.2). O critério
B5 como escrito no plano §3.3 item 2 exige ao mesmo tempo o impossível
e o proibido — por isso o texto substituto (§4, P-04).

## Especificação do vínculo (para o script one-shot)

1. **Cada errata** é um novo `LearningRecord` (novo `learning_id` UUID,
   novo `seq`, `prev_hash`/`record_hash` pela via normal
   `Memory._append`):
   - `title`: "Errata B5 (E-B5-NN) — \<título original\>";
   - `statement`: o "Texto de correção (canônico final)" da errata;
   - `confidence`: `baixa`;
   - `evidence_refs`: `("errata_de:<learning_id original>",
     "<evaluation_id de origem>")` — usar o marcador como string exata
     nas consultas: `LIKE '%errata_de:<uuid>%'`.
2. **`AnalysisReport` consolidado** (um registro, `analysis_reports`):
   - `findings`: uma linha por errata — "E-B5-NN — errata_de:\<learning_id\>
     — \<título original\> — veredicto corrigido: sem evidência de vantagem
     [; sem intervalo de confiança]" — mais 2 linhas com as revisões B5b
     (§3);
   - `evaluation_ids`: os 9 `evaluation_id`s distintos de origem;
   - `segment`: `desenvolvimento`; `strategy_name`/`strategy_version`: `None`;
   - `symbol`/`timeframe`: proposta `CONSOLIDADO` / `—` (**P-52**), com o
     `summary` declarando o escopo (o contrato exige `str` nos dois campos
     e o relatório abrange 15 combinações);
   - `summary`: texto consolidado declarando a retirada das 14 alegações
     de vantagem e a preservação dos números pontuais.
3. **Provas de execução** (consultas, banco real, somente leitura, após a
   execução): `SELECT COUNT(*) FROM learnings WHERE statement LIKE
   '%errata B5%'` = 14; `SELECT COUNT(*) FROM learnings WHERE
   evidence_refs_json LIKE '%errata_de:%'` = 14; para cada original:
   exatamente 1 registro de correção com o marcador; `SELECT COUNT(*)
   FROM analysis_reports` ≥ 1, com `findings_json` contendo os 14
   `learning_id`s; originais intactos (statements das seq 4, 5, 6, 10,
   11, 12, 13, 14, 15, 16, 23, 25, 26, 28 inalterados);
   `verify_integrity()` = `ok` antes e depois (em cópia).
4. **O que o script NÃO faz:** nenhum UPDATE/DELETE; nenhuma reescrita
   de statement, hash ou `prev_hash`; nenhum ALTER TABLE; nenhuma
   correção do código do motor (isso é o commit `d353461`, já feito).

**Ressalva honesta:** o marcador `errata_de:` é uma **convenção de
string**, não um campo tipado nem uma foreign key. Mitigação
procedural: (a) o script valida cada marcador contra os 14 ids antes
de gravar; (b) as consultas de prova acima (por id, não só por
contagem) são o teste de regressão desse vínculo; (c) o
`AnalysisReport` consolidado registra o mapa completo errata→original
em `findings`.

# 3. Revisão das 2 hipóteses motoras (B5b)

**Proposta: REVISÃO (manter como hipótese de investigação com premissa
corrigida) — não revogação.** As hipóteses são hedged (propõem
validação, não afirmam vantagem) e os critérios que declaram são os
corretos (`ci_low > 0`, R1 corrigido < 0,05, ≥ 30 trades). O defeito é
a premissa omitida — o IC de desenvolvimento é negativo (`ci_low`
−0,0059, 24 meses) e nunca foi citado — não a forma nem os critérios.
Revogar apagaria uma pergunta legítima ("o MACD em BTC 1h mantém
expectância positiva fora da amostra?") e quebraria a rastreabilidade.
A revisão não autoriza nada: as hipóteses revisadas não viram
candidatas a aprovação, não geram experimento e não entram em
validação sem novo pré-registro e nova autorização. Status proposto:
"hipótese de investigação — premissa corrigida (sem evidência de
desenvolvimento)".

**Alternativa registrada (P-34):** revogar as duas hipóteses. Seria a
escolha correta se o Atlas decidir que hipótese motora só pode existir
com IC positivo no desenvolvimento (decisão nova). Se essa for a
decisão, a revogação deve ser registrada como novo registro append-only
citando os dois `hypothesis_id`s, nunca por DELETE/UPDATE — e as
erratas E-B5-01/E-B5-02 continuam válidas como estão.

**Registro das revisões:** os 2 textos abaixo vão como linhas de
`findings` do `AnalysisReport` consolidado (§2). Não há evento
`hypothesis_states` para revisão: o enum de `new_state`
(`core/contracts.py:633`) só aceita `proposta | em_validacao |
confirmada | refutada` — registrar uma revisão por lá exigiria um
novo valor de estado (decisão de contrato, fora deste pacote).

## Revisão da hipótese seq 16

- **Referente a:** `hypothesis_id` `bba78816-0490-40ad-8636-13d4b80682ca` · deriva do
  aprendizado `213ce6d1-66b3-4178-9093-bb01fe4197e8` (corrigido pela errata E-B5-01).
- **Texto de revisão (canônico proposto):** "Revisão B5b (referente a `hypothesis_id` `bba78816-0490-40ad-8636-13d4b80682ca`, derivada do aprendizado seq 4, `learning_id` `213ce6d1-66b3-4178-9093-bb01fe4197e8`, corrigido pela errata E-B5-01): hipótese de investigação — premissa corrigida (sem evidência de desenvolvimento). Texto original preservado. Correção da premissa: o desenvolvimento (macd v1.0.0 em BTC 1h, global, 72 trades, expectância 0,73%, PF 1,31) **não demonstrou vantagem**: IC 90% do bootstrap com limite inferior −0,0059 (24 meses), incluindo zero e valores negativos; R1 p = 0,25 (bruto), 1,0 corrigido (Bonferroni, m = 14). A pergunta 'a estratégia mantém expectância líquida positiva fora da amostra?' permanece investigável, mas sem apoio do desenvolvimento. Qualquer validação exige novo pré-registro e nova autorização, e só aprova se cumprir, no segmento de validação: expectância líquida > 0 com IC 90% com limite inferior > 0, R1 p-valor corrigido < 0,05 e ao menos 30 trades. Status: hipótese de investigação, não candidata a aprovação."

## Revisão da hipótese seq 17

- **Referente a:** `hypothesis_id` `c921fdcc-b3d7-4bd7-9356-b8e8f9179f09` · deriva do
  aprendizado `a05653f3-4cae-489c-909d-388f3bc36ae9` (corrigido pela errata E-B5-02).
- **Texto de revisão (canônico proposto):** "Revisão B5b (referente a `hypothesis_id` `c921fdcc-b3d7-4bd7-9356-b8e8f9179f09`, derivada do aprendizado seq 5, `learning_id` `a05653f3-4cae-489c-909d-388f3bc36ae9`, corrigido pela errata E-B5-02): hipótese de investigação — premissa corrigida (sem evidência de desenvolvimento). Texto original preservado. Correção da premissa: o desenvolvimento (macd v1.0.0 em BTC 1h, consolidacao, 55 trades, expectância 0,47%, PF 1,12 no motor / 1,28 no seletor) **não demonstrou vantagem no regime**: a célula não tem IC próprio e herda o IC global, com limite inferior −0,0059, incluindo zero e valores negativos; R1 p herdado = 0,25 (bruto), 1,0 corrigido (Bonferroni, m = 14). A pergunta 'a vantagem se mantém no regime consolidacao?' permanece investigável, mas sem apoio do desenvolvimento e sem medida de incerteza própria do regime. Qualquer validação exige novo pré-registro e nova autorização, e só aprova se cumprir, no segmento de validação e na célula: expectância líquida > 0 com IC 90% com limite inferior > 0 (IC próprio da célula, quando existir o cálculo), R1 p-valor corrigido < 0,05 e ao menos 30 trades na célula. Status: hipótese de investigação, não candidata a aprovação."

# 4. Texto substituto do critério B5 (proposta — P-04)

Substitui o item 2 do critério objetivo do B5 (plano §3.3), que exigia
`correction_of` preenchido nos 14 registros de correção — inexequível
(ver §2). Texto proposto, copiado da revisão §2.3:

> "2. As 14 erratas append-only existem: um novo `LearningRecord` de correção por
> aprendizado afetado + um `AnalysisReport` consolidado citando os 14 `learning_id`s
> abaixo; consulta de prova (banco real, somente leitura):
> `SELECT COUNT(*) FROM learnings WHERE statement LIKE '%errata B5%'` = 14;
> `SELECT COUNT(*) FROM learnings WHERE evidence_refs_json LIKE '%errata_de:%'` = 14;
> para cada um dos 14 `learning_id`s originais, exatamente um registro de correção
> com `evidence_refs_json` contendo o marcador `errata_de:<learning_id>` (prova por
> id, não só por contagem); `SELECT COUNT(*) FROM analysis_reports` ≥ 1, com o
> relatório consolidado citando os 14 `learning_id`s em `findings_json` e os 9
> `evaluation_id`s de origem em `evaluation_ids_json`; os 14 registros originais
> intactos (`SELECT statement FROM learnings WHERE seq IN
> (4,5,6,10,11,12,13,14,15,16,23,25,26,28)` devolve os textos originais
> inalterados); `verify_integrity()` = `ok` antes e depois (em cópia).
> **Não existe coluna `correction_of` em `learnings`** (esquema em
> `core/memory.py:380–385,509–510`; `_CORRECTION_TABLES` só cobre
> trades/contexts/evaluations) — o vínculo errata→original vive no marcador
> `errata_de:<learning_id>` em `evidence_refs_json`, sem ALTER TABLE. Os 14
> `learning_id`s (§5 do diagnóstico): [lista inalterada]."

# 5. Script one-shot (rascunho — NÃO EXECUTAR sem P-03+P-04)

`scripts/aplicar_erratas_b5.py` — lê `docs/B5_ERRATAS_CANONICAS.json`,
valida os 14 originais no banco (ids + statements exatos), verifica que
nenhuma errata existe ainda, grava os 14 `LearningRecord`s + o
`AnalysisReport` consolidado numa única transação e roda as consultas
de prova + `verify_integrity()`.

- **Modo padrão: `--dry-run`** — só valida e mostra o que seria gravado.
- **Execução real: `--executar --aprovacao P-03,P-04`** — exige as duas
  aprovações nomeadas e confirmação interativa; recusa-se a rodar
  contra o banco de produção sem `--confirmar-banco-real`.
- **Mecânica validada** numa cópia `/tmp` do banco (ver §5.1 do
  relatório de entrega do Especialista 2): dry-run + execução na cópia
  + provas + `verify_integrity()` = `ok` antes e depois. O banco real
  nunca foi tocado por este pacote.

# 6. Questões abertas para aprovação

1. **P-03** — aprovar os 14 textos canônicos (§1) e as 2 revisões de
   hipóteses (§3), ou a revogação como alternativa (P-34).
2. **P-04** — aprovar o texto substituto do critério B5 (§4) e o
   vínculo `errata_de:` (§2).
3. **P-34** — hipótese motora exige IC positivo no desenvolvimento
   para existir? Se sim, revogar as 2 hipóteses em vez de revisá-las.
4. **P-52** — `symbol="CONSOLIDADO"`, `timeframe="—"` no
   `AnalysisReport` consolidado?
5. **Formatação dos statements (para P-03):** os textos canônicos
   foram copiados literalmente da revisão, incluindo `**` (negrito) e
   crases ao redor dos UUIDs. Recomendação deste pacote: gravar como
   texto puro (mesmas palavras, sem `**` e sem crases), porque os
   demais statements do banco são texto puro — mas a decisão é de
   quem aprova; o script grava exatamente o que está no JSON.
6. **Divergência de desenho (correção de código, já implementada):**
   o `_verdict` corrigido exige IC positivo **E** R1 corrigido < 0,05
   (instrução da tarefa); o desenho da Fase 4 §4.1.3 (d) exigia só o
   IC. Os 14 replays passam nos dois desenhos (nenhum dos 14 tem IC
   positivo). Atlas decide se o R1 fica no `_verdict` ou só nos
   critérios de aprovação.
7. **CORREÇÃO DE IDENTIFICADOR (E-B5-13, seq 26):** a revisão §2.1, o
   diagnóstico §5, o plano §3.3 e a resposta à §15 citam o
   `learning_id` `ac2fe96b-453a-403e-9bec-3b8ba6bcc9bb`, mas o banco
   real (só leitura) tem `ac2fe96b-453a-403e-8bec-3b8ba6bcc9bb` na seq
   26, com o statement idêntico ao citado na revisão. Um dígito
   transcrevido errado (`9bec` vs `8bec`). Este pacote usa o id do
   banco (verificado); a pré-validação do script one-shot encontrou a
   divergência e recusou a execução até a correção. A aprovação P-03
   cobre o id corrigido.
