# I-54 / E4 — Medição: 4 janelas walk-forward exigem n ≥ 1.000 linhas (Wave 2a)

**Data da medição:** 10/12/2026. **Séries:** `storage/history/` (2 anos).
**Nunca lido:** `storage/history_4y/` (holdout).

## Regra

4 janelas 1d (treino 250 / teste 125, passo 125) com warm-up 250 exigem
1.000 linhas: `250 + 250 + 3×125 + 125 = 1.000` (SEL-1/P-17: mínimo de
4 janelas; `data/history.py::require_walkforward_windows`).

## Números medidos (séries 2y do repositório)

| Série | Linhas | Janelas (warm-up 0) | Janelas (warm-up 250) | Janelas (warm-up 200, lab) | Atinge 4? |
|---|---|---|---|---|---|
| PETR4 1d (brapi) | 496 | 1 | 0 | 0 | NÃO |
| VALE3 1d (brapi) | 496 | 1 | 0 | 0 | NÃO |
| HGLG11 1d (yahoo) | 498 | 1 | 0 | 0 | NÃO |
| MXRF11 1d (yahoo) | 498 | 1 | 0 | 0 | NÃO |
| BTC 1d (coinbase) | 729 | 3 | 1 | 2 | NÃO |
| ETH 1d (coinbase) | 729 | 3 | 1 | 2 | NÃO |
| BTC 1h (coinbase) | 17.519 | 6 | 5 | 6 | SIM |

\* 1h usa (4320, 2160): 4 janelas exigem 13.210 linhas (warm-up 250);
17.519 dão 5 (warm-up 250) a 6 (warm-up 0/200).

## O que acontecia sem a correção

`strategies/walkforward.py::walk_forward` devolvia silenciosamente o
que coubesse, sem recusar (verificado ao vivo antes da correção):

- PETR4 1d (496 linhas) → **1 janela**, sem nenhum aviso;
- BTC 1d (729 linhas) → **3 janelas**, sem nenhum aviso.

`walk_forward_lab` só levantava erro genérico quando dava **0** janelas
("nenhuma janela completa") — com 1–3 janelas, prosseguia silencioso.

## Correção (fail-closed, sem afrouxar o mínimo)

`data/history.py::require_walkforward_windows(n_rows, timeframe,
min_windows=4, warm_up=250)` levanta `ValueError` explícito com os
números medidos (linhas que há, janelas que dá, linhas que faltam)
quando a série não atinge 4 janelas. O mínimo nunca é afrouxado
(regra anti-mascaramento do Kauã, 10/12/2026 19:35). O bloco
`walkforward` do manifesto registra a viabilidade por série
(`windows_available`, `rows_needed_for_4_windows`,
`meets_min_windows`); as 7 séries 2y tiveram o manifesto enriquecido
em 10/12/2026.

## Nota sobre o número "1.008 pregões / 4 janelas (no limite)"

A auditoria cita ≈1.008 pregões para 1d B3 em **4 anos** — esse número
NÃO foi re-medido aqui: a série de 4 anos é o holdout e nunca foi
lida. Mesmo que valesse, 1.008 estaria exatamente no limite (1.000
com warm-up 250; 950 com warm-up 200) — sem margem. A conclusão para
as séries de desenvolvimento (2y) é a medida acima: nenhuma 1d chega
a 4 janelas.
