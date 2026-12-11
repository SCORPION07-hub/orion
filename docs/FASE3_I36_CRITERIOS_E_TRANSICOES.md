# I-36 — Critérios de avanço de hipótese e transições preparadas

**Item:** I-36 (Wave 4). **Decisões-guia:** D-X11 + D-X23.
**Status:** PREPARADO, NÃO EXECUTADO no banco real.
**Data:** 11/12/2026. **Autor:** W34-BANKOPS (Debi).
**Script:** `scripts/aplicar_transicoes_hipoteses_i36.py`.

> Nenhum critério foi mudado silenciosamente. Os critérios
> corrigidos aqui são PROPOSTA documentada (D-X23) — entram em
> vigor só com a decisão do coordenador/Atlas. O script aplica
> transições; não altera critérios.

## 1. Onde vivem os critérios (e por que são executáveis)

Os critérios de avanço vivem em DOIS lugares, com o mesmo
conteúdo:

1. **Em código** — `APPROVAL_CRITERIA` por hipótese, gravado em
   `hypotheses.approval_criteria` (JSON) no registro da hipótese
   (`learning/engine.py::register_hypothesis`).
2. **Nos relatórios de avaliação** — os números que os critérios
   citam estão em `evaluations` (banco) e nos JSONs
   `storage/reports/reevaluation_lab_4y_2026-12-06.json` (EXP-1)
   e `storage/reports/exp2_2026-12-06.json` (EXP-2).

**Critérios das 15 de replicação** (idênticos nas 15):
`n_trades` = o nº exato do experimento; `total_return` = o
retorno total; `r1_pvalue` = o p-valor R1; `bootstrap_ci_low` =
o limite inferior do IC 90% do bootstrap (quando existe).

**Critérios das 2 motoras** (`bba78816-…`, `c921fdcc-…`):
("expectância líquida > 0 com IC 90% do bootstrap com limite
inferior > 0 em segmento de validação", "R1 p-valor corrigido <
0,05", "ao menos 30 trades").

## 2. Verificação independente: 15/15 PASSAM

Conferência independente dos 4 critérios das 15 de replicação
contra os JSONs EXP-1/EXP-2 (tolerância relativa 1e-9;
`bootstrap_ci_low` None==None passa): **15/15 passam**. Ou seja,
o critério de replicação NÃO é inexequível — é verificável e
está verificado. O que trava as hipóteses não é o critério, é a
ausência da função de transição (ver §3).

Detalhe que importa: nenhuma das 15 replicações é "vantajosa" —
o menor p-valor R1 bruto é 0,1528 e os ICs são negativos ou
ausentes (8 combos sem bootstrap, `n_months < 12`). **"Confirmada"
aqui NÃO significa "vantagem provada".** Significa: a replicação
executou e os números conferem com o experimento original
(EXP-1/EXP-2). A replicação confirma a MEDIDA, não a estratégia.
Nenhuma das 15 muda recomendação — as 7 recomendações seguem
`ficar_de_fora`.

## 3. O defeito de fato: não existe transição de estado

`append_hypothesis_state` só é chamado com
`new_state="proposta"` (`learning/lab.py`, `learning/engine.py`,
`learning/evolution.py`). Não existe nenhuma função
`mudar_estado_hipotese` em código, e nenhum registro de
`em_validacao`, `confirmada` ou `refutada` existe no banco
(17 estados, todos `proposta`, seq 1–17, desde 08/12/2026). A
máquina de estados está DESCRITA nos docs mas nunca foi
implementada como transição.

## 4. Conflitos de especificação (a decidir — D-X23)

Três documentos descrevem a cadeia de estados de forma
incompatível:

| Fonte | O que diz |
|---|---|
| FASE1 §2.16 (C15) | `proposta → em_validacao → confirmada \| refutada`; `em_validacao` exige ApprovalRecord de escopo `experimento`; confirmada/refutada exigem `mudanca_estado_hipotese` |
| FASE1 §8.3 passo 5 | Após o experimento, `proposta → confirmada/refutada` DIRETO (sem `em_validacao`) |
| FASE4 §4.7.2 | `em_validacao` exige escopo `mudanca_estado_hipotese` (conflita com §2.16) |

**Propostas (R-T1 a R-T4)** — decisão pedida ao coordenador/Atlas:

- **R-T1:** replicação segue §8.3 passo 5 (direto). O experimento
  JÁ executou (08/12/2026); `em_validacao` exigiria aprovar um
  experimento que já ocorreu — sem sentido.
- **R-T2:** motoras só avançam com avaliação em segmento de
  validação. Hoje: **0 avaliações em validação** → permanecem em
  `proposta` (não é fracasso; é o estado correto).
- **R-T3:** escopos por §2.16 — a aprovação da transição é
  `mudanca_estado_hipotese` (é mudança de estado, não experimento).
- **R-T4:** `refutada` é final (nunca tocada pelo script; nenhuma
  hipótese é refutada aqui).

## 5. Transições preparadas (15 aplicadas no dry-run, 2 paradas)

**15 replicação — `proposta → confirmada`**, cada uma com
aprovação própria de escopo `mudanca_estado_hipotese`, vinculada
a `mudanca_estado_hipotese:<hypothesis_id>:confirmada`,
`decided_by="coordenador (D-X23)"`, evidência = `evaluation_id`
+ este documento:

| # | Hipótese | Estratégia | Símbolo | TF | evaluation_id |
|---|---|---|---|---|---|
| 1 | `b1b91b0a-…` | trend_rsi | BTC | 1h | (ver `--somente-listar`) |
| 2 | `6fbf6941-…` | macd | BTC | 1h | idem |
| 3 | `96cbeee3-…` | trend_rsi_breakout | BTC | 1h | idem |
| 4 | `8a5cf758-…` | trend_rsi | BTC | 1d | idem |
| 5 | `2539b65d-…` | macd | BTC | 1d | idem |
| 6 | `e44cea60-…` | trend_rsi | ETH | 1d | idem |
| 7 | `306d55ab-…` | macd | ETH | 1d | idem |
| 8 | `c981c57d-…` | trend_rsi | PETR4 | 1d | idem |
| 9 | `cee98c3c-…` | macd | PETR4 | 1d | idem |
| 10 | `a3d0f83f-…` | trend_rsi | VALE3 | 1d | idem |
| 11 | `62682439-…` | macd | VALE3 | 1d | idem |
| 12 | `2c101b7b-…` | trend_rsi | HGLG11 | 1d | idem |
| 13 | `751f194c-…` | macd | HGLG11 | 1d | idem |
| 14 | `749e6d70-…` | trend_rsi | MXRF11 | 1d | idem |
| 15 | `ef849998-…` | macd | MXRF11 | 1d | idem |

(IDs completos no script, tabela `REPLICACAO`, e na saída de
`--somente-listar`.)

**2 motoras — permanecem `proposta`:** `bba78816-…` (macd BTC 1h
global) e `c921fdcc-…` (macd BTC 1h consolidacao). Motivo: 0
avaliações em validação; o critério exige IC>0 em validação —
não há dados para julgar.

## 6. Dry-run na cópia (prova, 11/12/2026)

Cópia via API de backup para `/tmp/bankops/i36-prova`
(sha256 do real `13a5a257…` inalterado antes/depois).

- **15 transições aplicadas** (seq 18–32, `proposta →
  confirmada`, cada uma com `approval_id` próprio).
- **15 aprovações criadas** (approvals 3 → 18).
- **2 motoras permanecem `proposta`** (estados atuais: 15
  confirmada, 2 proposta).
- **Integridade da cópia: ok**, 21.971 linhas verificadas
  (21.941 antes), 0 mismatches.
- **Idempotência:** 2ª execução pula as já confirmadas
  (`puladas_ja_confirmadas`); refutada nunca é tocada.

## 7. Pacote para execução

```
# 1) Conferir o plano sem escrever nada:
python3 scripts/aplicar_transicoes_hipoteses_i36.py --somente-listar

# 2) Go-ahead do coordenador (arquivo docs/FASE3_GO_AHEAD_I36.md):
item: I-36
autorizado-por: coordenador
data: <AAAA-MM-DD>
escopo: aplicar as 15 transicoes proposta->confirmada (replicacao) conforme docs/FASE3_I36_CRITERIOS_E_TRANSICOES.md

# 3) Executar no banco real:
python3 scripts/aplicar_transicoes_hipoteses_i36.py \
    --go-ahead-coordenador \
    --go-ahead-file docs/FASE3_GO_AHEAD_I36.md
```

Sem a flag ou sem o arquivo: exit 2, nenhuma escrita.
