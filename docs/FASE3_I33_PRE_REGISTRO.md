# I-33 — Pré-registro da execução de UM `run_cycle` no banco real

**Item:** I-33 (Wave 4). **Decisão-guia:** D-X11 (correção por
execução, uma vez, com pré-registro + prova em cópia + go-ahead
do coordenador). **Status:** PREPARADO, NÃO EXECUTADO.
**Data:** 11/12/2026. **Autor:** W34-BANKOPS (Debi).
**Script:** `scripts/executar_run_cycle_banco_real.py`.

> **Veredito deste pré-registro: a execução como especificada NÃO
> pode ocorrer hoje.** Quatro bloqueadores independentes, cada um
> medido numa cópia do banco real (§4). O script está pronto e
> recusa fail-closed por cada um deles (exit 2, sem nenhuma
> escrita). A execução só se torna possível quando os bloqueadores
> forem removidos (§5). Forçar a execução hoje corromperia o banco
> (B2) ou abortaria no meio com escritas parciais (B3) — os dois
> cenários foram reproduzidos na cópia e estão documentados abaixo
> com números. Nada aqui é "achado documentado" para declarar o
> item concluído: o item segue NÃO CORRIGIDO até a execução
> ocorrer.

## 1. Escopo exato da execução (quando ocorrer)

- **Uma** execução de `learning.simulation.run_cycle` no banco
  real (`storage/memory/orion_memory.sqlite`), com autorização G1
  por job (`authorize(..., action_id="experimento:<hypothesis_id>")`,
  padrão D-X7, `decided_by="coordenador (D-X7)"` — o próprio
  `run_cycle` já faz isso).
- **Jobs:** dados **forward** — linhas posteriores ao fim do
  holdout (fim do desenvolvimento + 12 meses, por série), lidas
  dos CSVs de 2 anos em `storage/history/` (nunca do holdout).
  Até 15 jobs (7 séries × 2 estratégias + V2 em BTC 1h), com
  `LabConfig` padrão (P-13: R1 N=100.000; custos 0,1%/5 bps;
  warm-up 250; WF congelado por timeframe), `family_m=15` (P-15:
  m=15 para decisões futuras) e a janela declarada antes no
  livro-razão (U17, evento `declaracao`, tetos P-24).
- **Hipóteses:** uma por job, pré-registrada pelo script no ato
  (título `I-33 forward: <estratégia> <versão> em <símbolo>
  <timeframe> (forward)`; critérios = IC>0 em forward, R1
  corrigido < 0,05, n>=30).
- **O que será registrado (se a execução ocorrer):** aprovações G1
  (1 por job); evento do livro-razão; hipóteses forward;
  experimentos + avaliações + trades do forward; aprendizados do
  motor (re-registro sob as regras atuais); hipóteses motoras (se
  houver evidência positiva); propostas de evolução (Nível 2 — o
  objeto deste item); recomendações; snapshots; relatório de
  monitoramento em `storage/reports/`.
- **Critério de sucesso:** a execução em si + o registro honesto
  do resultado, seja ele qual for — **inclusive se o motor não
  propuser nada** (o resultado esperado hoje, pois todos os
  aprendizados têm confiança `baixa`; ver §4.4). Sucesso NÃO é
  "o motor propôs algo" nem "uma estratégia foi aprovada".

## 2. Go-ahead necessário (D-X11)

O coordenador escreve o arquivo `docs/FASE3_GO_AHEAD_I33.md`
com as linhas:

```
item: I-33
autorizado-por: coordenador
data: <AAAA-MM-DD>
escopo: uma execução de run_cycle no banco real, conforme o pré-registro docs/FASE3_I33_PRE_REGISTRO.md
```

e executa:

```
python3 scripts/executar_run_cycle_banco_real.py \
    --go-ahead-coordenador \
    --go-ahead-file docs/FASE3_GO_AHEAD_I33.md
```

Sem a flag ou sem o arquivo (ou sem as linhas), o script recusa
com exit 2 e não toca em nada. Prova em cópia (sem tocar no vivo):

```
python3 scripts/executar_run_cycle_banco_real.py \
    --go-ahead-coordenador \
    --go-ahead-file docs/FASE3_GO_AHEAD_I33.md \
    --copia-tmp-dir /tmp/i33-prova
```

## 3. Estado de partida (banco real, medido 11/12/2026, mode=ro)

- sha256 `13a5a257e134d2c9737b4026c1065b06c487d320574ac27c73fc07a2f44c49ec`,
  21.945 linhas; `integrity_check: ok`.
- 15 experimentos, 15 avaliações, 779 trades, 44 learnings
  (`evidence_class` NULL nos 44), 17 hipóteses (15 replicação +
  2 motoras, todas em `proposta`), 7 recomendações (todas
  `ficar_de_fora`), 15 snapshots (1 por combinação), 0 eventos no
  livro-razão.
- Desenvolvimento (contextos): BTC 1h 17.544 (2023-12-06T20:00Z
  – 2025-12-06T19:00Z); BTC/ETH 1d 731; PETR4/VALE3/HGLG11/MXRF11
  1d 502. O desenvolvimento é dez/2023–dez/2025; o holdout, os 12
  meses seguintes (dez/2025–dez/2026).
- CSVs de 2 anos (`storage/history/`): BTC 1h 17.519 linhas
  (2024-12-06–2026-12-06); BTC/ETH 1d 729; PETR4/VALE3 1d 496;
  HGLG11/MXRF11 1d 498. **Janela diferente do desenvolvimento e
  sobreposta ao holdout** (os últimos 12 meses são a janela do
  holdout).

## 4. Bloqueadores medidos (prova na cópia)

Todas as provas usaram cópias via API de backup (fonte `mode=ro`)
para /tmp, nunca o banco vivo. O sha256 do banco real foi
`13a5a257…` antes e depois de todas as provas (inalterado).

### B1. Os 15 jobs originais não podem ser reconstruídos

O segmento de desenvolvimento só existe dentro do arquivo de 4
anos (`storage/history_4y/`, proibido). Os CSVs de 2 anos cobrem
dez/2024–dez/2026 — outra janela, cuja segunda metade É o
holdout. Reexecutar os jobs originais exigiria ler o arquivo de
4 anos (proibido, H1/P-38) ou reconstruir o descritor com dados
adivinhados (fabricação de entrada — proibido pela regra
anti-mascaramento). **Rejeitado:** reconstrução de manifesto/df.

### B2. A sub-janela de 12 meses (dez/2024–dez/2025) não serve

É o único dado de desenvolvimento fora do arquivo de 4 anos —
e falha dos dois lados:

- **8/15 jobs recusados** (fail-closed, `run_experiment`):
  PETR4/VALE3 1d têm 248 linhas (< warm-up 250); HGLG11/MXRF11
  1d têm exatamente 250 (= warm-up, precisa `>`). A tentativa de
  15 jobs abortou em `ValueError: série curta demais para o
  warm-up: 248 linhas, warm_up 250`. Só BTC 1h (8.761 linhas) e
  BTC/ETH 1d (363 linhas, só backtest, sem WF) rodam.
- **Os 7 jobs restantes duplicam trades nas células de regime.**
  `learn()` agrega TODOS os trades da combinação
  (`aggregate_by_regime`, sem dedup); a sub-janela sobrepõe 12
  dos 24 meses do desenvolvimento. Medido na cópia (7 jobs,
  N=1000): células do trend_rsi BTC 1h somam **561 trades contra
  379 reais** (tendencia 192 vs 94; consolidacao 369 vs 285);
  macd BTC 1h 77+31=108 vs 72 (55+17); V2 212+115=327 vs 224
  (164+60); trend_rsi ETH 1d 6+13=19 vs 16 (5+11). Os novos
  aprendizados de célula citariam números inflados — corrupção
  do registro de aprendizado. (O piso de 5 trades por célula
  esconde a duplicação nos casos pequenos — ex.: BTC 1d, 3 trades
  novos — mas o agregado segue duplicado.)

### B3. O gate E11/R-FAM recusa o próprio conjunto armazenado

`recommend(BTC, 1h)` levanta `ValueError: family_m inconsistente
no conjunto de avaliações: [1, 14]` — **no banco intacto, sem
nenhum experimento novo** (reproduzido numa cópia pristine). A
V2 foi registrada com `family_m=1` (EXP-2) e as demais com
`family_m=14` (EXP-1); o gate (Wave 2, I-60) exige `family_m`
único no conjunto. A re-auditoria afirmou que "o conjunto é
uniforme em N, então o gate E11 não o recusa" — verificou o N,
não o `family_m`. Consequência: **o seletor hoje não consegue
decidir para BTC 1h** (levanta em vez de devolver
`ficar_de_fora`), e qualquer `run_cycle` com jobs de BTC 1h
aborta no passo 5 (recommend) DEPOIS de já ter escrito
experimentos, aprendizados e propostas. Reproduzido na cópia
(7 jobs): +7 aprovações, +7 hipóteses, +7 experimentos, +329
trades, +7 avaliações, +21 learnings, +1 recomendação, +0
snapshots — e aborto. O script pré-checa o E11 antes de qualquer
escrita justamente para não deixar esse estado parcial.

### B4. `run_cycle` não aceita o segmento `forward`

`_ALLOWED_SEGMENTS = ("desenvolvimento", "validacao")`
(`learning/simulation.py:58`). Dados forward exigiriam o
segmento `forward` (vocabulário P-08); rotulá-los como
desenvolvimento ou validação seria falsa rotulagem. Exige decisão
do coordenador/Atlas + mudança em `learning/simulation.py` (fora
do escopo deste script — o agente não toca em `learning/*`).

### 4.4 Prova fim a fim na cópia (o ciclo MECANICAMENTE funciona)

Variante de 4 jobs (BTC 1d ×2, ETH 1d ×2, sub-janela 12m,
N=1000) completou o ciclo na cópia em 4,8 s: +4 aprovações, +4
hipóteses, +4 experimentos, +8 trades, +4 avaliações, **+21
learnings, +2 recomendações (ficar_de_fora), +15 snapshots**,
relatório `monitoramento_20261211_032928.json`; integridade `ok`
(22.007 linhas). Real intacto (`13a5a257…`).

O que o ciclo produziu (e produziria no real, se executado):
- **Aprendizados: 21 re-registros** sob as regras atuais — os
  mesmos 21 nos dois ensaios (7 e 4 jobs). São re-enunciados dos
  aprendizados antigos (o formato do statement mudou com P-35:
  `evidence_class` preenchida — `negativa`/`sem_poder`/
  `sem_evidencia` — e os veredictos corrigidos; ex.: macd BTC 1h
  consolidacao passa de "com evidência de vantagem" para "sem
  evidência de vantagem"). Nenhum aprendizado novo de fato — só
  o re-registro sob as regras corrigidas.
- **Hipóteses motoras: 0. Propostas de evolução (Nível 2): 0.**
  Todos os aprendizados têm confiança `baixa` (EVO-1: só
  `media`/`alta` com evidência positiva propõem). O motor não
  propôs nada — resultado honesto, não fracasso.
- **Recomendações: ficar_de_fora** (2/2 na variante de 4 jobs).
- **Custo R1 N=100.000 (P-13): 85,7 s** por experimento medido
  (BTC 1h trend_rsi, 182 trades, sub-janela 12m, cópia) — abaixo
  dos 245,2 s/rodada registrados na P-13. Ciclo de 15 jobs
  estimado em ~20–45 min.

## 5. Condições para a execução se tornar possível

| Bloqueador | Condição de desbloqueio | Dono |
|---|---|---|
| B1 | Dados posteriores ao fim do holdout (dez/2026) coletados e disponíveis fora do arquivo de 4 anos | Coleta forward (Fase 4, não autorizada) |
| B2 | Não se aplica — a sub-janela está rejeitada permanentemente como veículo (sobreposição). O veículo é o forward (B1) | — |
| B3 | Decisão + correção do conflito E11/R-FAM × evidência armazenada (V2 m=1 vs demais m=14) em `learning/*` | Outro agente (fora do escopo BankOps) |
| B4 | Decisão do coordenador/Atlas + mudança em `learning/simulation.py` para aceitar o segmento `forward` | Outro agente (fora do escopo BankOps) |

**Observação (não executada, sem autorização):** `learn()` sobre
o banco atual, SEM novos experimentos, re-registraria os mesmos
21 aprendizados com números LIMPOS (provado na cópia de 4 jobs:
células BTC 1h 94+285=379 exatos — sem jobs de BTC 1h, não há
duplicação). É um caminho possível de "re-registro do motor sob
as regras atuais", mas NÃO é `run_cycle` e NÃO está coberto pela
D-X11 — se o coordenador quiser, precisa de decisão própria.

## 6. Arquivos

- Script: `scripts/executar_run_cycle_banco_real.py`
  (guarda de go-ahead; pré-checagens E11/sobreposição/warm-up/B4;
  caminho de execução `_rodar_ciclo` com livro-razão + hipóteses
  + `run_cycle` + pós-verificação).
- Testes: `tests/test_wave34_bankops.py` (guarda sem go-ahead;
  recusa sem forward; pré-checagem E11; mecânica do ciclo com
  dados sintéticos).
