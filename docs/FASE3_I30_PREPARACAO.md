# I-30 — Preparação da reclassificação da EXP-1 (Wave 2a, W2-E)

**Status:** EXECUTADO no banco real em 11/12/2026 00:57:28Z —
aprendizado seq 44 ("Reclassificação I-30 — EXP-1 original:
exploratória…", `evidence_refs` com `auditoria:I-30` + os 15
`experiment_id`s). O status anterior ("PREPARADO, NÃO EXECUTADO")
estava desatualizado e contradizia o banco (I-68, Wave 3/4);
esta seção registra a execução. O script foi arquivado em
`scripts/arquivo/preparar_reclassificacao_exp1_i30.py` (M-21,
Wave 3/4) e é one-shot — segunda execução é recusada por ele.

**Script:** `scripts/arquivo/preparar_reclassificacao_exp1_i30.py` (one-shot,
`--dry-run` por padrão; execução real exige `--executar --aprovacao
<decisão do coordenador>` e, no banco de produção,
`--confirmar-banco-real`). **Executado no banco real em 11/12/2026
00:57:28Z (aprendizado seq 44) — ver o status acima.**

## 1. O que foi buscado (onde procurei a hipótese)

Busca executada em 11/12/2026 no banco real **somente em leitura**
(`mode=ro`), mais os documentos:

| Onde | Consulta / leitura | Encontrado |
|---|---|---|
| `hypotheses` (banco) | todas as 17 linhas, `title`, `preregistered_at`, `created_at` | 15 "Replicação EXP-1/EXP-2" (seq 1–15), `preregistered_at` 08/12/2026 02:29:43–02:29:54; 2 motoras (seq 16–17), `preregistered_at` 08/12/2026 02:29:57 |
| `hypothesis_states` (banco) | todas as 17 linhas | 17/17 `None → proposta`; nada além de `proposta` |
| `experiments` (banco) | todas as 15 linhas | 15 experimentos `desenvolvimento`/`executado`, 08/12/2026 02:29:46–02:29:54, um por hipótese de replicação |
| `learnings` (banco) | `title`/`statement` com `EXP-1`, `explorat`, `pré-registr`/`pre-registr` | 0 linhas — nenhuma reclassificação anterior existe |
| `docs/AUDITORIA_CONSOLIDACAO_ORION.md` | I-30 / S3-05 (§ I-30) | Confirma o quadro: pré-registro da replicação, não do original; EXP-2 é a exceção correta |
| `docs/HIPOTESE_VARIANTE_TRENDRSI_BREAKOUT.md` | data e autorização | 06/12/2026, aprovação do Atlas **antes** de qualquer teste, falsificadores explícitos (EXP-2) |
| `docs/PLANO_EXPERIMENTOS.md` | metodologia da EXP-1 | A EXP-1 (06/12/2026) foi executada a partir da metodologia descrita no plano, sem `HypothesisRecord` anterior |

Exemplo do que as 15 hipóteses dizem (seq 1,
`b1b91b0a-95af-445f-9b27-e1b5af426758`): "A reexecução de trend_rsi
v1.0.0 em BTC 1h no desenvolvimento reproduz os resultados de
referência: n_trades=379 e total_return=-0.5364370248059922
(tolerância relativa 1e-9)". É o pré-registro da **replicação**.

## 2. O que NÃO foi encontrado (a ausência)

Nenhum `HypothesisRecord` com `preregistered_at` anterior a
06/12/2026 — ou seja, nenhum pré-registro da EXP-1 **original**.
Nenhuma hipótese motora anterior aos resultados (seq 16–17 vieram
depois). Nenhum estado de hipótese além de `proposta`.

**Nenhuma pré-registração foi fabricada.** Preencher a ausência com
um registro inventado seria inventar evidência — proibido pela regra
anti-mascaramento do Kauã (10/12/2026 19:35).

## 3. A correção preparada (o que o script grava, quando autorizado)

1 `LearningRecord` append-only:

- **Título:** "Reclassificação I-30 — EXP-1 original: exploratória,
  não confirmatória"
- **Statement:** registra a busca (§1), a ausência (§2) e a
  consequência: os veredictos da EXP-1 valem como experimento
  documentado e reproduzido, mas **não** como experimento
  pré-registrado; a família m=14 foi declarada no plano, não num
  registro imutável anterior ao teste. A EXP-2 não é afetada.
- **evidence_refs:** `auditoria:I-30` + os 15 `experiment_id`s da
  replicação.
- **confidence:** `baixa` (registro de governança, não achado de
  vantagem).

Guardas do script: pré-validação reexecuta a busca e recusa se o
banco divergir (outra hipótese, pré-registro anterior a 06/12/2026,
estado além de `proposta`, reclassificação já existente,
`verify_integrity != ok`); one-shot (segunda execução recusada);
banco de produção recusado sem `--confirmar-banco-real`.

## 4. Evidência do dry-run (cópia /tmp, nunca o banco real)

Banco real antes e depois — sha256 inalterado:
`74b6f7e306ff769552bf138313810bed7272650318abd05492f50b358f428f91`
(mesmo valor registrado no log de coordenação).

Cópia: `cp storage/memory/orion_memory.sqlite /tmp/orion_i30.sqlite`

- `--dry-run`: exit 0 — "Pré-validação OK: 17 hipóteses (15 de
  replicação, 0 com pré-registro anterior a 06/12/2026), 17 estados
  só 'proposta', 15 experimentos, nenhuma reclassificação existente,
  verify_integrity = ok." Nada gravado.
- `--executar --aprovacao teste-dry-run-coordenador --sim` **na
  cópia**: exit 0 — `learnings: 43 -> 44` (seq 44, título acima,
  `confidence=baixa`, refs com `auditoria:I-30` + 15 experiment_ids);
  `hypotheses` 17 e `experiments` 15 inalterados; "Provas OK:
  1 registro 'Reclassificação I-30', verify_integrity = ok,
  originais intactos."
- Segunda execução na mesma cópia: exit 2 — "já existe(m) 1
  registro(s) 'Reclassificação I-30' — o script é one-shot e não
  roda duas vezes".

## 5. Decisão pendente (coordenador) — RESOLVIDA: EXECUTADO

~~Autorizar ou não a execução do script no banco real
(`--executar --aprovacao <referência da decisão>
--confirmar-banco-real --sim`). A mecânica está provada na cópia;
falta só a decisão.~~

**Executado no banco real em 11/12/2026 00:57:28Z** (aprendizado
seq 44, título "Reclassificação I-30 — EXP-1 original:
exploratória, não confirmatória", `confidence=baixa`,
`evidence_refs` com `auditoria:I-30` + os 15 `experiment_id`s).
Registro em 11/12/2026 (I-68, Wave 3/4). O script é one-shot e
foi arquivado em `scripts/arquivo/` (M-21) — não roda duas vezes.
