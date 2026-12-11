# Fase 3 (Wave 2b) — Prova exaustiva do "experimento de 90%"

**Data:** 10/12/2026. **Branch:** `fase3-etapa1` (HEAD `6645857`).
**Regra aplicada:** anti-mascaramento do Kauã (10/12/2026, 19:35) — documentar
sem provar não vale; o que não existe deve ser provado por busca exaustiva.

## Veredito

**O experimento de 90% de acerto NÃO EXISTE em nenhum registro do ORION.**
Nenhuma avaliação, experimento, aprendizado, recomendação ou relatório tem
win rate ≥ 85% como resultado de experimento — e nenhuma fonte (banco,
documentos, histórico git, relatórios em `storage/`) registra ativo,
estratégia, timeframe, período ou contagem de trades de um suposto
experimento de 90%. O maior win rate entre as 15 avaliações do banco é
**75% (MACD HGLG11 1d, 4 trades)**. Os únicos win rates ≥ 85% encontrados
em qualquer lugar são **fatias de 1–2 trades com 100%** em janelas de
walk-forward de relatórios legados — já documentadas como "100% com 1–2
trades" e sem nenhuma relação com 90%.

Esta busca **confirma e aprofunda** a busca anterior do Atlas (3 buscas,
06/12/2026, não identificado) e a busca do Especialista 3 registrada na
auditoria de consolidação (§1.4, 10/12/2026, mesmo máximo de 75%). Ela é
independente e mais ampla: varre **todos** os campos `win_rate` de
**todos** os JSONs de `storage/reports/`, todas as tabelas do banco com
métrica de acerto, o histórico git completo e todas as variantes de
grafia em `docs/`.

## Remoções

**Nenhuma remoção foi feita — porque nenhuma alegação falsa existe para
remover.** Nenhum documento, código, teste ou relatório afirma que o
experimento de 90% existe ou aconteceu. Todas as ocorrências da expressão
"90% de acerto" no repositório dizem, literalmente, que o experimento
**não foi identificado** (ver §4, lista completa). Não há o que apagar; o
que há são pendências abertas ("localizar o experimento") que esta prova
encerra por ausência — ver "Recomendação ao coordenador" no fim.

## 1. Banco real (somente leitura, `mode=ro`)

Banco: `storage/memory/orion_memory.sqlite`, aberto como
`file:storage/memory/orion_memory.sqlite?mode=ro`. Nenhuma escrita; o
holdout (`storage/history_4y/`) nunca foi lido.

### (a) Avaliações — `evaluations` (15 linhas, todas)

Consulta: `win_rate = json_extract(metrics_json, '$.win_rate')`,
`WHERE win_rate >= 0.85` → **0 linhas**. Distribuição completa,
ordenada por win rate:

| Estratégia | Símbolo | TF | Segmento | n_trades | win_rate |
|---|---|---|---|---|---|
| macd | HGLG11 | 1d | desenvolvimento | 4 | 0,75 |
| macd | BTC | 1d | desenvolvimento | 4 | 0,50 |
| macd | ETH | 1d | desenvolvimento | 4 | 0,50 |
| macd | MXRF11 | 1d | desenvolvimento | 2 | 0,50 |
| macd | PETR4 | 1d | desenvolvimento | 2 | 0,50 |
| macd | BTC | 1h | desenvolvimento | 72 | 0,4444 |
| trend_rsi | HGLG11 | 1d | desenvolvimento | 13 | 0,3846 |
| trend_rsi_breakout | BTC | 1h | desenvolvimento | 224 | 0,3170 |
| trend_rsi | BTC | 1d | desenvolvimento | 16 | 0,3125 |
| trend_rsi | ETH | 1d | desenvolvimento | 16 | 0,3125 |
| trend_rsi | MXRF11 | 1d | desenvolvimento | 13 | 0,3077 |
| trend_rsi | BTC | 1h | desenvolvimento | 379 | 0,2797 |
| macd | VALE3 | 1d | desenvolvimento | 4 | 0,25 |
| trend_rsi | PETR4 | 1d | desenvolvimento | 14 | 0,1429 |
| trend_rsi | VALE3 | 1d | desenvolvimento | 12 | 0,0833 |

### (b) Experimentos — `experiments` (15 linhas)

`result_summary_json` **não tem campo `win_rate`** em nenhuma das 15
linhas (extração `json_extract(result_summary_json, '$.win_rate')`
devolve NULL em todas). Os resumos trazem `n_trades`, `expectancy`,
`profit_factor`, `bootstrap_ci_low/high`, `r1_pvalue`, `max_drawdown`
— nenhum com qualquer taxa de acerto ≥ 85% implícita (o maior
`n_trades` é 379, EXP-1, expectância negativa).

### (c) Aprendizados — `learnings`

`WHERE statement LIKE '%90%' OR title LIKE '%90%'` → **4 linhas**,
todas erratas B5, e o "90" em todas é **"IC 90%"** (intervalo de
confiança do bootstrap), não taxa de acerto:

- `0fa0001e-…` — Errata B5 (E-B5-01), macd BTC 1h (global)
- `0ca7711d-…` — Errata B5 (E-B5-02), macd BTC 1h (consolidacao)
- `7b0486ea-…` — Errata B5 (E-B5-04), trend_rsi BTC 1d (global)
- `504fdfec-…` — Errata B5 (E-B5-07), trend_rsi ETH 1d (global)

### (d) Outras tabelas com métrica de acerto

- `performance`: **não tem coluna de win rate** (só `n_trades`,
  `total_return`, `profit_factor`, `expectancy`, `max_drawdown`,
  `calmar`).
- `recommendations` (7 linhas): `evidence_json` é só
  `{"avaliacoes": N, "motivo": "sem evidencia"}`; todas as 7 são
  `action = "ficar_de_fora"` (BTC 1d/1h, ETH 1d, HGLG11, MXRF11,
  PETR4, VALE3 1d). Nenhum acerto registrado.
- `analysis_reports` (1 linha): sem campo de win rate.

## 2. Relatórios em `storage/` (CSVs/manifestos/JSONs)

Varredura de **todos** os campos `win_rate` em **todos** os JSONs de
`storage/reports/` (recursivo), fora do holdout:

| Arquivo | campos `win_rate` | máximo | ≥ 0,85 |
|---|---|---|---|
| `diagnostico_macd_btc1h_2026-12-06.json` | 28 | 0,75 | nenhum |
| `diagnostico_regime_2026-12-06.json` | 12 | 0,5556 | nenhum |
| `exp2_2026-12-06.json` | 14 | 0,4828 | nenhum |
| `primeira_carga_fase3_2026-12-08.json` | 0 | — | nenhum |
| `primeira_carga_fase3_2026-12-08_ensaio.json` | 0 | — | nenhum |
| `reevaluation_2026-12-06.json` | 119 | 1,0 | **20 fatias, todas n=1–2** |
| `reevaluation_lab_4y_2026-12-06.json` | 52 | 1,0 | **8 fatias, todas n=1–2** |

As 28 fatias ≥ 0,85 são **todas win_rate = 1,0 com n_trades = 1 ou 2**,
em janelas de walk-forward (treino/teste) ou em um `full` de 1 trade —
nunca um experimento, nunca 90%:

- `reevaluation_2026-12-06.json`: ETH 1d TrendRSI janela 0 treino
  (n=2), MACD janela 2 teste (n=1); PETR4 1d TrendRSI janelas 1 e 2
  teste (n=1 cada), MACD janelas 1 e 2 (n=1); VALE3 1d TrendRSI/MACD
  (n=1); HGLG11 1d MACD (n=1); MXRF11 1d TrendRSI janela 1 teste
  (n=1), MACD `full` (n=1) e janelas 0–2 (n=1).
- `reevaluation_lab_4y_2026-12-06.json`: BTC 1d MACD janelas 0 e 2
  teste (n=1); ETH 1d TrendRSI janela 2 teste (n=2), MACD janela 0
  teste (n=1); VALE3 1d MACD janela 1 teste (n=1); HGLG11 1d MACD
  janela 0 teste (n=1); MXRF11 1d MACD janelas 0 e 1 teste (n=1).

**Nenhum valor entre 0,85 e 0,99 existe em nenhum relatório.**
`grep -rn "90%" storage/` (fora do holdout) retorna só **1 linha**:
`exp2_2026-12-06.json:644` — `"criterion": "3. bootstrap IC 90% com
limite inferior > 0"` (intervalo de confiança, não acerto).
Os `.txt` de `storage/reports/` (logs de testes) e os manifestos de
`storage/cache/` não contêm taxa de acerto. `evidencias/` não contém
nenhuma ocorrência de "90".

Nota sobre o PETR4 citado em `PLANO_EXPERIMENTOS.md §3` ("PETR4
TrendRSI 100% fora da amostra com 1 trade"): verificado no relatório
legado — PETR4 1d TrendRSI, `full` de 10 trades com win_rate 0,20;
as janelas 1 e 2 de teste têm 1 trade cada, com win_rate 1,0. A frase
é literalmente verdadeira **dessas fatias de 1 trade**; não é um
experimento e não é 90%. Mantida como está — não é a alegação objeto
desta prova e não foi alterada.

## 3. Documentos — `docs/` (grep por "90%" e variantes)

Comandos: `grep -rn "90%\|noventa\|Noventa" docs/` e
`grep -rn "90% de acerto\|90% de acertos\|90 %\|acerto de 90\|noventa por
cento" docs/ dashboard/ reports/`. Ocorrências de "90% de acerto"
em todo o repositório (rastreado e não rastreado, fora do holdout) —
**todas** dizem que o experimento não foi identificado:

| Onde | O que realmente diz |
|---|---|
| `docs/PLANO_EXPERIMENTOS.md:226` | "nenhum experimento com 90% de acerto. O que existe: [54% Analisador BTC; 100% com 1–2 trades]" |
| `docs/PLANO_EXPERIMENTOS.md:243–246` | "Não há registro confiável de ativo, estratégia, timeframe, período ou quantidade de operações. O que ele encontrou: Analisador BTC 54% (24 operações em 30 dias); ORION com 100% em apenas 1–2 operações; o suposto resultado de 90% foi mencionado como backtest, sem dados suficientes para identificá-lo." |
| `docs/PLANO_EXPERIMENTOS.md:254` | "Regra de julgamento: se os 90% não sobreviverem à metodologia corrigida, o resultado é classificado como específico do backtest" (condicional, não afirmação) |
| `docs/AUDITORIA_FASE0.md:230` | "Experimento de 90% não identificado. Não existe nos registros da Debi nenhum experimento com 90% de acerto (Analisador BTC: 54% em 30 dias; ORION: 100% só com 1–2 trades)." |
| `docs/AUDITORIA_CONSOLIDACAO_ORION.md:182` | "O experimento de 90% de acerto permanece NÃO IDENTIFICADO." (com o resumo da busca do Especialista 3) |
| `docs/RESUMO_TECNICO.md:350` | "Passo 1 (experimento de 90%): **não identificado**" |
| `docs/RESUMO_TECNICO.md:750` | "Experimento de 90% não identificado — o Atlas consultou o histórico em 06/12/2026 e não encontrou registro confiável" |
| `docs/REVISAO_LOIDE_FASE2.md:130` | Hipotético, não um experimento: "uma estratégia com 90% de acertos pode ter expectância negativa" (recomendação de reescrever a ambição) |
| `dashboard/pages/5_Aprendizado.py:70,138` | "Experimento de 90% de acerto: **NÃO IDENTIFICADO**" (fora do escopo `docs/`, listado por completude) |
| `dashboard/pages/7_Auditoria.py:297` | "Experimento de 90% de acerto: segue NÃO IDENTIFICADO." (idem) |

Variantes checadas e descartadas:

- "noventa" / "noventa por cento": **0 ocorrências** no repositório.
- "90%" em `docs/` fora de "IC 90%": só as ocorrências acima e
  "90% fixo" (nível do IC), "teste 90d" (duração de janela),
  "US$ 90 mil" (preço do BTC), "0,90" como PF (REAVALIACAO:
  PF 0,90) — nenhum é taxa de acerto.
- `README.md:92,126`: "Meta de 80%/90% continua experimental, não
  atingida" / "Meta experimental: 80% e depois 90% de precisão" —
  é uma **meta** (alvo), não a afirmação de um experimento. Mantida.
- `docs/PROPOSTA_ORION_OPCOES_BINARIAS_V2.md:206,328`: "90%" é
  **payout** de opção binária (q=0,90), assunto diferente.
- `git log --all --oneline | grep -i 90`: só `90c5595` ("W1-B1
  FAM-1/U17…") — hash do commit, não conteúdo.

## 4. Histórico git

- `git log -S "90%" --all --oneline`: 10 commits alteraram a contagem
  da string (introdução de "IC 90%", do item pendente, da regra
  anti-mascaramento, etc.). Nenhum introduziu afirmação do
  experimento.
- `git log --all -p -S "90% de acerto"`: as únicas linhas adicionadas
  ou removidas com a expressão são as de **não-identificação**
  (5 linhas únicas no histórico inteiro — as mesmas da tabela do §3).
  **Nenhuma versão de nenhum documento jamais afirmou o experimento
  de 90% como fato.**
- Primeira ocorrência: commit inicial `12d78c6` ("Estado original —
  Fase 0 aprovada", 06/12/2026), já como ponto em aberto: "nos meus
  registros não há nenhum experimento com 90% de acerto". A alegação
  chegou ao projeto como pergunta aberta ("preciso do Atlas"), nunca
  como resultado registrado — e a resposta do Atlas (06/12/2026,
  após consultar o histórico) foi a não-identificação, registrada em
  `PLANO_EXPERIMENTOS.md §3`.

## 5. O que a busca NÃO cobre (limites declarados)

- O holdout (`storage/history_4y/`) **não foi lido**, por limite duro
  da Fase 3. Um experimento de 90% não pode estar "escondido" lá como
  resultado registrado: o holdout contém séries de preços, não
  avaliações; e nenhuma avaliação do banco o cita como fonte de um
  resultado de 90%.
- Conversas fora do repositório (chats do Kaua com outras IAs, onde o
  Atlas fez suas 3 buscas) não são verificáveis daqui — a busca cobre
  tudo o que está registrado no projeto.
- O Analisador BTC v1 (projeto separado, janela 11h–17h) tem seu
  próprio registro: 54% em 30 dias (24 operações). Não é 90%.

## Recomendação ao coordenador (decisão, não execução)

As pendências abertas que ainda carregam o experimento de 90% como
"a localizar" (`PLANO_EXPERIMENTOS.md §3`, `:324`, `:365`, `:383`,
`:533`; `RESUMO_TECNICO.md:350,750`; `PROPOSTA_PROXIMA_FASE.md:27,40,130`;
`EXP0_RELATORIO.md:228`; `AUDITORIA_CONSOLIDACAO_ORION.md:182`) podem
agora ser encerradas como **"não existe — busca exaustiva Wave 2b,
10/12/2026"**, em vez de "pendente de identificação". Não alterei
esses documentos: encerrar pendência histórica é decisão do
coordenador/Kauã, não correção silenciosa desta tarefa. Se aprovado,
o fechamento é uma linha de veredito em cada ponto — sem apagar o
histórico de que a pergunta existiu.
