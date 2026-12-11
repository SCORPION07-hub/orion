# I-73 — Levantamento da família efetiva de valores-p

**Item:** I-73 (Wave 4). **Decisão-guia:** D-X16 (quantificar ou
limitar com evidência). **Status:** LEVANTAMENTO CONCLUÍDO.
**Data:** 11/12/2026. **Autor:** W34-BANKOPS (Debi).
**Método:** banco real em `mode=ro`; histórico git (`git log -S`,
`--grep`); leitura de código e dos JSONs em `storage/reports/`.
**Nenhuma escrita no banco real.**

> **Veredito: a hipótese "família efetiva maior que m=15" NÃO se
> sustenta para a família examinada.** A família formal (P-15:
> m=15 + P-16: fator 2m) já cobre os olhares examinados
> (`m_eff = 30`). O limite estrito de TODOS os valores-p distintos
> já calculados é 122–136 — e mesmo ele não muda nenhum veredito
> passado (§4).

## 1. Onde valores-p são calculados (código, sem testes)

| Sítio | O que calcula |
|---|---|
| `strategies/r1.py` | `r1_pvalue`, `r1_pvalue_corrigido` |
| `strategies/metrics.py:368` | `binomial_pvalue` em `compute_metrics` — **todo backtest calcula binomial** |
| `learning/adapters.py:418` | `r1_eval` |
| `learning/lab.py:1017,1039` | R1 na avaliação do lab |
| `scripts/reevaluate_lab.py:233` (R1), `:124` (correção) | EXP-1 |
| `scripts/run_exp2.py:168,108,113` | EXP-2 (m=15 → ×30) |
| `scripts/arquivo/diagnose_macd_1h.py:212` | **re-cita, não recalcula** — todos os R1 vieram da execução do lab de 06/12/2026 16:57 |
| `scripts/arquivo/primeira_carga_fase3.py` | carga original, via lab |
| `scripts/reevaluate.py` (legado) | via `compute_metrics` |
| `docs/v2.1/scripts/sim_*.py` | simulações sintéticas (`sim_r1_nulos.py`, `sim_dependencia.py`, `sim_cobertura_piloto.py`) — sem leitura de dados reais: **0 olhares** |

## 2. Contagem dos olhares (JSONs em `storage/reports/`)

| Fonte | R1 | Binomial dev | Binomial WF | Observação |
|---|---|---|---|---|
| `reevaluation_lab_4y_2026-12-06.json` (EXP-1) | 14 | 14 (`pvalue_raw`) | 38 com valor (40 janelas, 2 None) | + `pvalue_bonferroni`/`pvalue_holm` ×14 |
| `exp2_2026-12-06.json` (só BTC 1h, 2 estratégias, `family_size=1`) | 2 | 2 | 12 | |
| `diagnostico_macd_btc1h_2026-12-06.json` | 0 novos | 0 novos | 0 novos | 14 `win_rate_pvalue` = re-citação do EXP-2 |
| `reevaluation_2026-12-06.json` (legado) | 0 armazenados | 0 armazenados | 0 armazenados | 14 dev + 48 janelas WF calculados em memória, descartados |
| `primeira_carga_fase3_2026-12-08.json` | 15 | — | — | **recomputações dos mesmos 15** (não novos) |

Janelas WF da carga (lab): 46 (BTC 1h 6×3, BTC 1d 3×2, ETH 1d
3×2, PETR4/VALE3/HGLG11/MXRF11 2×2) — binomiais calculados por
`walk_forward_lab` (`strategies/walkforward.py:253`,
`compute_metrics` por janela) e descartados.

**Atenção — "×30"/"×28" nos docs de decisão são MULTIPLICADORES
(2m), não contagens** (run_exp2: m=15 → ×30; reevaluate_lab:
m=14 → ×28). Holm estendido aos 28 valores-p = 14 R1 + 14 binomial.

## 3. A família efetiva

**`m_eff = 30` (examinados, distintos)** = 15 R1 + 15 binomial
dev (por combinação). É exatamente o que a família formal já
cobre: P-15 fixa m=15 combinações; P-16 aplica o fator 2m (R1 +
binomial por combinação). Os 15 R1 da carga são os mesmos 14 do
EXP-1 + V2 do EXP-2 — recomputação, não novo olhar. Os binomiais
de janela WF (38 + 12) são olhares de diagnóstico do próprio
experimento (não usados para decisão de estratégia) — fora da
família examinada por definição (P-15/P-16), mas contabilizados
no limite estrito abaixo.

**Limite estrito (todos os distintos calculados): 122–136.**
74 distintos armazenados (15 R1 + 15 binomial dev + 44 binomial
WF) + 48 janelas do legado (construção diferente, 48 vs 40) =
122; **136** se os 14 dev do legado diferirem dos do lab (a
verificar — documentado como intervalo, não como número único).

## 4. Implicação para os valores-p passados: nenhum veredito muda

Menores p brutos: R1 0,1528; binomial dev 0,3125; binomial WF
0,14453125. Corrigidos mesmo pelo limite estrito:

- 0,14453125 × 136 = 19,7 → **1,0**
- 0,1528 × 30 = 4,58 → **1,0**
- Critério 5 binomial do EXP-2 (decisório): V2 dev binomial
  0,9999999899 → **1,0** sob qualquer m.

Tetos P-24 (m ≤ 500 / 2.000 com N=100.000): mesmo o limite
estrito 136 está muito abaixo. **Nenhuma estratégia aprovada ou
reprovada muda de estado por causa deste levantamento.**

## 5. Regra para olhares futuros (U17, já implementado)

Todos os olhares futuros passam pelo livro-razão:
`Memory.append_family_ledger_event(window_id, event ∈
declaracao | congelamento | crescimento_m | recorrigicao |
revogacao, family_m, n_r1_sims, m_max_12m, m_max_24m, factor
default 2·family_m, git_commit obrigatório)`
(`core/memory.py:1586`). O que o livro-razão registra hoje: só
os eventos formais (0 eventos — nenhuma janela declarada até
agora). A regra é: **nenhum cálculo de valor-p fora do lab sem
registro no livro-razão** — o que inclui reavaliações
exploratórias, diagnósticos e qualquer script que chame
`compute_metrics`/`r1_pvalue` sobre dados reais.

## 6. Divulgação: computações exploratórias deste trabalho

Durante esta sessão, o especialista calculou **8 R1 em cópias**
do banco (7 jobs N=1000 + 1 probe N=100000, sub-janela 12m),
nenhum usado para decisões. Estão **excluídos do `m_eff`** com
motivo declarado (cópias /tmp, sem uso decisório, sem registro
no banco). Se o critério for "tudo que já foi calculado em
qualquer lugar", o limite estrito sobe para 130–144 — ainda sem
mudar nenhum veredito (§4).
