# Fase 3 — Etapa 1 — Execução das 14 erratas B5 no banco real

**Especialista:** W1-A — Execução das 14 erratas B5.
**Data/hora da execução:** 11/12/2026, 00:15 (UTC; 10/12/2026 19:15, America/Rio_Branco).
**Branch:** `fase3-etapa1`, HEAD `176f836e95db4d19ec04d7f30538a03c911303fa`.
**Autorização:** autorização geral do Kauã de 10/12/2026 (19:09) — corrigir
todos os defeitos, decidindo as pendências. As erratas estão APROVADAS para
execução por **P-03, P-04, P-34 e P-52** de
`docs/DECISOES_FASE3_EXECUCAO.md` (decisões da Debi sob a autorização geral
— **NÃO são aprovações do Atlas**; revisão do Atlas pendente no final).
**Script:** `scripts/aplicar_erratas_b5.py` (lido por inteiro antes de rodar).
**Fonte dos textos:** `docs/B5_ERRATAS_CANONICAS.json` (revisão integrada
§2.1/§2.2/§2.3). Nenhum código foi alterado nesta tarefa.

**Resultado geral: EXECUÇÃO CONCLUÍDA E VERIFICADA — 14/14 erratas
gravadas, originais intactos, integridade ok, guarda one-shot
confirmada. UMA RESSALVA: o gate total do EVO-1 NÃO passou (ver §5) —
`propose_from_learnings` ainda gera 2 propostas a partir dos originais
seq 4 e 5. Isso é um defeito novo, fora do escopo desta tarefa (que
proíbe alterar código), e fica registrado como pendente (ver §5 e §6).**

---

## 1. Backup fresco (antes de qualquer execução)

Backup via API de backup online do SQLite (`Memory.backup()`,
`core/memory.py:2029`), que faz `wal_checkpoint(TRUNCATE)` + cópia
consistente + verificação da cópia (descarta se `verify_integrity`
não for `ok`).

- **Arquivo:** `storage/memory/backups/orion_memory_20261211-001459-682741.sqlite`
- **Sidecar:** `orion_memory_20261211-001459-682741.checkpoint.json`
- **sha256 da cópia:** `4b6dfcf61cb9d01ba881e3e80cc434b672567cf2b165bfe50d4c9d1905f2f72a`
- **Integridade da cópia:** verificada pelo próprio `backup()` (veredicto
  `ok` — o backup teria sido descartado se falhasse).
- **`verify_integrity(persist=False)` no banco real, antes:**
  `ok`, 21.923 linhas verificadas, 0 divergências.
- **sha256 do banco real antes:** `223ea6d6e5c237ebb79941bd48e5a523230f75ce23860664fa9ba8e46fdfc891`
  (8.187.904 bytes) — idêntico depois do backup (o backup não alterou
  o banco).

**Ressalva honesta:** o sidecar do backup registra `checkpoint_id: null`
e `tables: {}` — não havia checkpoint vigente no estado lido. O
`checkpoint()` **não** foi rodado de propósito: ele gravaria um relatório
de integridade e um checkpoint no banco real e em arquivos de manifesto,
e a única escrita autorizada no banco real nesta tarefa era o script de
erratas (§3). A verificação prévia foi feita com `persist=False`
(somente leitura).

## 2. Dry-run no banco real (sem escrever)

Comando:

```bash
python3 scripts/aplicar_erratas_b5.py --db storage/memory/orion_memory.sqlite --confirmar-banco-real
```

Saída (resumida):

```text
Pré-validação OK: 14 originais intactos, nenhuma errata existente, verify_integrity = ok.
DRY-RUN: seriam gravados 14 LearningRecords + 1 AnalysisReport:
  - Errata B5 (E-B5-01) — macd v1.0.0 BTC 1h (global) | refs=('errata_de:213ce6d1-66b3-4178-9093-bb01fe4197e8', '80a997d5-fb9f-4be5-a448-616cc201a9bc')
  - Errata B5 (E-B5-02) — macd v1.0.0 BTC 1h (consolidacao) | refs=('errata_de:a05653f3-4cae-489c-909d-388f3bc36ae9', '80a997d5-fb9f-4be5-a448-616cc201a9bc')
  - Errata B5 (E-B5-03) — macd v1.0.0 BTC 1h (tendencia) | refs=('errata_de:589a37db-4927-4ce2-8c3c-cad982ea89c9', '80a997d5-fb9f-4be5-a448-616cc201a9bc')
  - Errata B5 (E-B5-04) — trend_rsi v1.0.0 BTC 1d (global) | refs=('errata_de:14801a34-9480-4a97-9f57-6b2025b6dbea', '01640ba5-b9ce-47ac-b7cd-73b71d5e4a1f')
  - Errata B5 (E-B5-05) — trend_rsi v1.0.0 BTC 1d (consolidacao) | refs=('errata_de:418798c7-6b4d-4db3-9dea-e3a82d591e79', '01640ba5-b9ce-47ac-b7cd-73b71d5e4a1f')
  - Errata B5 (E-B5-06) — macd v1.0.0 BTC 1d (global) | refs=('errata_de:e4d6161e-84b8-4d5c-a6e8-ef9df3ebde42', 'fb71b7ee-c4a5-498d-96b1-3440294ee774')
  - Errata B5 (E-B5-07) — trend_rsi v1.0.0 ETH 1d (global) | refs=('errata_de:042a8a87-304f-433d-a98c-75c6a1fb9562', 'dfdfe366-19b7-4c0a-a3ef-923faf1be1f3')
  - Errata B5 (E-B5-08) — trend_rsi v1.0.0 ETH 1d (tendencia) | refs=('errata_de:42d2ddd7-0aff-41b5-b17a-deeb09c30d1a', 'dfdfe366-19b7-4c0a-a3ef-923faf1be1f3')
  - Errata B5 (E-B5-09) — trend_rsi v1.0.0 ETH 1d (consolidacao) | refs=('errata_de:0e5c301e-f135-4c51-b72e-c35b6954bdea', 'dfdfe366-19b7-4c0a-a3ef-923faf1be1f3')
  - Errata B5 (E-B5-10) — macd v1.0.0 ETH 1d (global) | refs=('errata_de:06ba0c52-bfa8-4666-b88f-63ecafb7b455', '8b978bdf-4ef3-4365-b439-9df2e0021e31')
  - Errata B5 (E-B5-11) — trend_rsi v1.0.0 HGLG11 1d (global) | refs=('errata_de:1dd09e31-c3b5-4513-9fd5-2bf828f5c9f8', 'f4ea9977-775d-4025-b916-1e21bdb78b98')
  - Errata B5 (E-B5-12) — macd v1.0.0 HGLG11 1d (global) | refs=('errata_de:92259481-1d5c-41ec-8d26-bccd8fba4206', '826016d2-cf9d-446f-9fd8-eae864029268')
  - Errata B5 (E-B5-13) — trend_rsi v1.0.0 MXRF11 1d (global) | refs=('errata_de:ac2fe96b-453a-403e-8bec-3b8ba6bcc9bb', 'f45dbb7e-3fa3-4c63-89bc-9173cc0945dd')
  - Errata B5 (E-B5-14) — macd v1.0.0 MXRF11 1d (global) | refs=('errata_de:cbc86d03-1d4a-4cb0-9528-c12cdce3c078', '0c78043b-cb36-4210-8615-051f7e063a0f')
  - AnalysisReport 92b4a232-673c-4356-8f0d-1cfe79619d2c | findings=16 | evaluation_ids=9
Nada foi gravado. Para executar: --executar --aprovacao P-03,P-04 [--sim]
```

Exit 0. **As 14 pré-validações passaram**: os 14 originais existem com
`learning_id` + `statement` exato + `seq` exato + `evaluation_id`
existente; nenhuma errata existia; `verify_integrity = ok`. O id
corrigido da **E-B5-13** foi confirmado: o banco tem
`ac2fe96b-453a-403e-8bec-3b8ba6bcc9bb` na seq 26 (os docs citam
`…-9bec-…`, errado — D-X3), com statement idêntico ao citado na
revisão. sha256 do banco real inalterado após o dry-run
(`223ea6d6…`), confirmando que nada foi gravado.

## 3. Execução no banco real

Comando exato:

```bash
python3 scripts/aplicar_erratas_b5.py --db storage/memory/orion_memory.sqlite --executar --aprovacao P-03,P-04 --confirmar-banco-real --sim
```

Saída integral:

```text
Pré-validação OK: 14 originais intactos, nenhuma errata existente, verify_integrity = ok.
EXECUÇÃO REAL em /home/hatch/workspace/orion/storage/memory/orion_memory.sqlite
Gravados 14 LearningRecords + 1 AnalysisReport.
PROVAS OK: 14 erratas + marcador por id + originais intactos + relatório consolidado + verify_integrity = ok.
```

Exit 0. Esta foi a **única escrita no banco real** nesta tarefa, e só
via este script (14 `LearningRecord`s append-only + 1 `AnalysisReport`
consolidado, numa única transação). Nenhum outro script rodou no banco
real; nenhum UPDATE/DELETE/ALTER TABLE.

- **sha256 do banco real depois:** `e5d7d6b96b60542ba1e983da1fd04d72f0e0da57f2211b3780a71f7f025712db`
  (8.204.288 bytes; +16.384 bytes = 14 aprendizados + 1 relatório).
- **Novos registros:** erratas nas seq **29–42** (E-B5-01→29 … E-B5-14→42).
- **Relatório consolidado:** `report_id`
  `beb6cd36-2ce5-414c-94b3-d53a250d5822`, `symbol="CONSOLIDADO"`,
  `timeframe="—"`, `segment="desenvolvimento"`, 16 findings (14 erratas
  + 2 revisões B5b das hipóteses seq 16–17), 9 `evaluation_id`s de
  origem (P-52).

## 4. Verificações independentes (após a execução)

Verificação própria, separada das provas internas do script, com
consultas somente leitura (`sqlite3` em `mode=ro`) no banco real e
`verify_integrity(persist=False)` numa cópia `/tmp`:

| Verificação | Esperado | Obtido |
|---|---|---|
| `learnings` com `statement LIKE '%errata B5%'` | 14 | **14** |
| `learnings` com `evidence_refs_json LIKE '%errata_de:%'` | 14 | **14** |
| Correção por id (1 por `learning_id` original, 14/14) | 1 cada | **1 cada** |
| 14 originais intactos (statement + seq inalterados) | 14/14 | **14/14** |
| `analysis_reports` total | ≥ 1 | **1** (o consolidado) |
| Relatório consolidado `CONSOLIDADO` / `—` | 1 | **1** (`beb6cd36…`) |
| Findings citam os 14 `learning_id`s | sim | **sim** |
| `evaluation_ids` = 9 de origem | sim | **sim** |
| Total `learnings` | 28 + 14 = 42 | **42** |
| `verify_integrity` em cópia `/tmp` pós-errata | `ok` | **`ok`** (21.938 linhas, 0 divergências) |
| `hypotheses` no banco real (não tocadas) | 17 | **17** |

**Idempotência (guarda one-shot):** segunda execução do mesmo comando
recusada pela pré-validação, exit 2:

```text
PRÉ-VALIDAÇÃO FALHOU:
  - já existem 14 registro(s) 'errata B5' — o script é one-shot e não roda duas vezes
```

sha256 do banco real após a tentativa recusada: inalterado
(`e5d7d6b9…`).

## 5. Gate EVO-1 — NÃO PASSOU (ressalva)

Verificação numa **cópia `/tmp`** do banco pós-errata
(`/tmp/orion_pos_errata.sqlite` — o banco real nunca foi tocado por
este teste):

- **Baseline (cópia do backup pré-errata):** `propose_from_learnings`
  gera **2 propostas** — dos originais seq 4 (macd BTC 1h global) e
  seq 5 (macd BTC 1h consolidacao). Confirma o "antes eram 2".
- **Pós-errata:** `propose_from_learnings` gera **2 propostas** —
  as **mesmas 2**, dos mesmos originais seq 4 e 5 (na cópia, viraram
  as hipóteses seq 18 e 19, `origin="motor"`). **Esperado: 0. Obtido: 2.**

**Causa (verificada no código, não adivinhada):** `propose_from_learnings`
(`learning/evolution.py:117`) não tem nenhuma consciência de errata —
lê todos os `learnings` e propõe para todo aprendizado com confiança
`media`/`alta` cujo statement passe em `_has_positive_evidence`
(`learning/engine.py:468`, que só lê o texto do statement). Os
originais seq 4 e 5 são os únicos dos 14 com confiança `media` (os
outros 12 já são `baixa` e nunca gerariam proposta), e seus statements
continuam dizendo "com evidência de vantagem" — **por desenho**: o
append-only preserva o original intacto e a correção vive num registro
novo com o marcador `errata_de:`. As 14 erratas têm confiança `baixa`
e não geram propostas — mas também não suprimem as propostas dos
originais.

**Consequência:** a correção B5 está registrada, mas o motor de
evolução continua propondo hipóteses a partir de aprendizados já
corrigidos como falsos. Isso é um **defeito novo** (EVO-1 sem
consciência de errata), não um erro desta execução. A correção exige
alteração de código (ex.: pular aprendizados que tenham uma errata
`errata_de:` correspondente) — **fora do escopo desta tarefa**, que
proíbe alterar código. Fica como pendente para decisão (ver §6).

## 6. O que ficou pendente

1. **EVO-1 sem consciência de errata (novo defeito):** o motor de
   evolução precisa ignorar aprendizados corrigidos por errata B5
   (ou, no mínimo, os seq 4 e 5). Exige decisão de desenho + alteração
   de código + testes — fora desta tarefa. Até lá, `propose_from_learnings`
   sobre o banco atual gera 2 propostas sem fundamento.
2. **Revisão do Atlas:** as decisões P-03/P-04/P-34/P-52 são da Debi
   sob a autorização geral do Kauã; o Atlas ainda precisa revisá-las.
   Nada aqui deve ser apresentado como aprovação do Atlas.
3. **Correção do id E-B5-13 nos docs:** os docs (revisão §2.1,
   diagnóstico §5, plano §3.3, resposta à §15) continuam citando
   `…-9bec-…`; só o JSON canônico e o banco têm o id certo
   (`…-8bec-…`). Correção documental pendente (D-X3).
4. **Formatação dos statements:** os textos gravados mantêm a
   marcação markdown (`**`, crases) do canônico, como o script grava
   exatamente o JSON (questão aberta nº 5 do pacote B5, não decidida
   em P-03).

## 7. Arquivos

- Este documento: `docs/FASE3_ETAPA1_B5_ERRATAS_EXECUCAO.md` (único
  arquivo commitado nesta tarefa; o banco não é git).
- Backup pré-execução:
  `storage/memory/backups/orion_memory_20261211-001459-682741.sqlite`
  (+ sidecar `.checkpoint.json`).
- Cópias de verificação em `/tmp` (efêmeras, não commitadas):
  `/tmp/orion_pos_errata.sqlite`, `/tmp/orion_pre_errata.sqlite`.
