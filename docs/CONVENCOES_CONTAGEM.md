# Convenção de contagem do ORION (v1)

<!-- contagem: total_geral=21975 append_only=21971 tabelas=18 tabelas_append_only=16 -->

**Verificado em 11/12/2026, HEAD `d2830f6`, por consulta somente-leitura
(`mode=ro`) ao banco real, após a execução I-36 (D-X28).** A tabela abaixo é um instantâneo datado.
Regra de atualização: recontar por consulta `mode=ro` a cada
checkpoint de publicação; nunca editar os números à mão. O marcador
HTML acima é lido por `scripts/verificar_preparacao_fase4.py` (G4.1
item 3), que falha se as contagens do banco divergirem desta
convenção.

## A convenção

> O banco tem **18 tabelas**. Duas contagens são usadas, e nenhuma
> contradiz a outra:
>
> - **Total geral: 21.975 linhas** — todas as 18 tabelas, incluindo
>   as tabelas de sistema.
> - **Append-only: 21.971 linhas** — as 16 tabelas append-only, que
>   são as que entram na cadeia de hashes e no `verify_integrity()`.
>
> A diferença (4 linhas) são as tabelas de sistema, fora da cadeia:
> `schema_meta` (2 linhas) e `sqlite_sequence` (2 linhas). Quem conta
> "todas as tabelas" encontra 21.975; quem conta "a memória
> append-only" encontra 21.971. Ambas estão certas — e todo relatório
> deve declarar qual contagem está usando.

## Contagem por tabela

| Tabela | Linhas | Na cadeia? |
|---|---|---|
| contexts | 21.014 | sim |
| trades | 779 | sim |
| learnings | 44 | sim |
| evaluations | 15 | sim |
| experiments | 15 | sim |
| performance | 15 | sim |
| hypotheses | 17 | sim |
| hypothesis_states | 32 | sim |
| recommendations | 7 | sim |
| integrity_reports | 8 | sim |
| approvals | 18 | sim |
| strategy_versions | 3 | sim |
| strategy_states | 3 | sim |
| approval_consumptions | 0 | sim |
| analysis_reports | 1 | sim |
| family_ledger | 0 | sim |
| **Subtotal append-only (16)** | **21.971** | |
| schema_meta | 2 | não |
| sqlite_sequence | 2 | não |
| **Total geral (18)** | **21.975** | |

## Notas

1. **Origem do 7º `integrity_reports` (M3, explicado no diagnóstico
   §6):** o JSON da carga registra `integrity_reports: 6` porque o
   7º relatório (`29ac3843…`) é o relatório da verificação do próprio
   checkpoint `67a164b8`, persistido depois da captura do
   `post_counts`. O 7 não é divergência.
2. **Manifesto delta (M6/D8):** o manifesto de checkpoint traz campo
   `coverage` explícito (`delta` vs. completo) e `tables_covered` —
   "15 tabelas" só vale cumulativamente; o checkpoint de conclusão
   tem 1 entrada.
3. **Dupla contagem no gate:** `scripts/verificar_preparacao_fase4.py`
   (G4.1 item 3) imprime as **duas** contagens — 16 tabelas
   append-only **e** total nas 18 tabelas — e falha se divergirem
   desta convenção.
4. **Histórico das contagens:** o instantâneo do desenho da F4-BASE
   (HEAD `4af852c`) era 17 tabelas, 21.927 totais / 21.923
   append-only (learnings 28, analysis_reports 0). Desde então:
   as 14 erratas B5 entraram (`learnings` 28 → 42) com o relatório
   consolidado (`analysis_reports` 0 → 1); o registro H1 (P-38,
   `ae6ec2a0-9163-4ea0-912d-6472fc0a56ee`) levou `learnings` a 43;
   e a abertura do banco com o código vigente criou a tabela vazia
   `family_ledger` (U17, 0 linhas) — 18 tabelas a partir de então.
   Cada mudança é um registro append-only ou uma DDL, nunca
   UPDATE/DELETE.
5. **Atualização 11/12/2026 (M-01, Wave 3/4 — recontagem por
   `mode=ro`):** `learnings` 43 → 44 (reclassificação I-30, seq 44,
   11/12/2026 00:57:28Z) e `integrity_reports` 7 → 8 (relatório da
   verificação do checkpoint `2ab07f8c`, seq 8, 11/12/2026
   01:36:38Z, veredito `ok`). Total geral 21.943 → 21.945;
   append-only 21.939 → 21.941. O instantâneo anterior estava
   defasado em 2 linhas porque a regra ("recontar a cada
   checkpoint") não foi cumprida após essas duas escritas; o gate
   G4.1 item 3 voltou a passar com esta recontagem.
6. **Atualização 11/12/2026 (I-36, D-X28 — execução do
   coordenador):** 15 transições `proposta → confirmada`
   (`hypothesis_states` 17 → 32, seq 18–32) com 15 aprovações de
   escopo `mudanca_estado_hipotese` (`approvals` 3 → 18),
   backup `orion_memory_20261211-043004-815263.sqlite`. Total
   geral 21.945 → 21.975; append-only 21.941 → 21.971. "Confirmada"
   aqui = a replicação confere com o experimento original, NÃO
   vantagem provada; nenhuma recomendação muda.
