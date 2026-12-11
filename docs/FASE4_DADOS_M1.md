# ORION Fase 4 — Dados M1 empíricos (Coinbase) e limitações de fonte

**Frente:** Pesquisa + Dados · **Branch:** `fase4-motor-binario` · **Data:** 11/12/2026
**Natureza:** teste empírico da fonte e coleta limitada e documentada.
Não altera código existente, não acessa o holdout (`storage/history_4y/`),
não autoriza operação. Documento irmão: `docs/FASE4_PESQUISA_TECNICA.md`.

---

## 1. Resumo

- A API pública da Coinbase Exchange responde **sem chave** para candles M1
  (`granularity=60`) de BTC-USD e ETH-USD, com teto de **300 candles por
  requisição** (confirmado empiricamente, §2).
- Profundidade histórica verificada por probe: BTC-USD M1 já existe em
  **2015** (janeiro/2015 com muitos candles de volume zero; junho/2015
  completo na janela testada); ETH-USD M1 existe em junho/2016 e não em
  maio/2016/agosto/2015 nas janelas testadas (§2.2). Profundidade não é
  qualidade: anos antigos têm liquidez/volume muito diferentes dos atuais.
- Dataset coletado nesta frente: **45 dias completos** de M1 fechado,
  BTC-USD e ETH-USD, em `storage/binary_m1/` (gitignored), com manifesto,
  contagem de lacunas e SHA-256 (§3). É dataset de **engenharia e
  desenho** — 45 dias não provam EV de estratégia nenhuma (ver pisos de
  poder em `FASE4_PESQUISA_TECNICA.md` §1.3).
- Preço Coinbase é **preço de referência**. Não é preço da Olymp Trade;
  a divergência referência×corretora permanece **desconhecida** até medir
  P2/P4 (§4).

## 2. Teste empírico da Coinbase API pública

Método: requisições `GET https://api.exchange.coinbase.com/products/{produto}/candles?granularity=60&start=...&end=...`
com header `User-Agent` (a API recusa sem ele, conforme
`dashboard/coinbase_m1.py` do repo `orion-fmp`), timeout 15–20 s, pausa
≥ 0,15 s entre requisições, parada imediata em HTTP 429 (não ocorreu).
Código existente de referência: `data/coinbase.py` (mesmo endpoint,
granularidade 3600 no spot, teto de 300 registrado) e
`~/workspace/orion-fmp/dashboard/coinbase_m1.py` (M1 do painel, janelas
paginadas de 240 min, cache de 60 s, somente leitura).

### 2.1 Formato, timestamps e teto por requisição

- Resposta: array JSON de `[time, low, high, open, close, volume]`
  (**atenção à ordem**: low/high antes de open/close), mais recente
  primeiro; `time` é epoch em segundos UTC, início do minuto do candle.
- **Extremos inclusivos:** janela de 300 minutos `[s, s+300min]` devolve
  **301 candles** (inclui os dois extremos). Janela `[s, s+299min]`
  devolve 300. A paginação correta é passo de 300 min com fim em
  `s+299min` (ou deduplicar extremos) — paginar com fim em `s+300min` sem
  deduplicar duplica o candle da fronteira.
- **Teto confirmado:** pedir 600 minutos de uma vez devolve HTTP 400 com
  a mensagem literal: *"granularity too small for the requested time
  range. Count of aggregations requested exceeds 300"*.
- **Candle corrente incompleto:** a requisição até "agora" inclui o
  minuto corrente ainda aberto (no probe: OHLC iguais e volume 0 no
  candle do minuto em curso). Esse candle **deve ser excluído** de
  qualquer dataset histórico e nunca gerar sinal; ele muda até fechar.
- **Latência típica** (probe, 5 requisições recentes de 300 candles,
  desta VM): mínima 0,35 s, mediana 0,81 s, máxima 0,85 s, média 0,73 s.
  Probes históricos ficaram entre ~0,5 s e ~1,4 s. Latência de coleta
  REST não é latência de execução em corretora — não confundir com
  `C_lat` (pesquisa §2.2).

### 2.2 Profundidade histórica (probe, poucas requisições)

Janelas de 5 h (301 candles esperados com extremos inclusivos), salvo
indicação:

| Produto | Janela (UTC) | HTTP | Candles | Observação |
|---|---|---:|---:|---|
| BTC-USD | 2024-06-01 00:00–05:00 | 200 | 301 | completo |
| BTC-USD | 2023-06-01 00:00–05:00 | 200 | 301 | completo |
| BTC-USD | 2022-06-01 00:00–05:00 | 200 | 301 | completo |
| BTC-USD | 2021-06-01 00:00–05:00 | 200 | 301 | completo |
| BTC-USD | 2020-06-01 00:00–05:00 | 200 | 301 | completo |
| BTC-USD | 2019-06-01 00:00–05:00 | 200 | 301 | completo |
| BTC-USD | 2018-06-01 00:00–05:00 | 200 | 301 | completo |
| BTC-USD | 2016-06-01 00:00–05:00 | 200 | 301 | completo |
| BTC-USD | 2015-06-01 00:00–05:00 | 200 | 301 | completo |
| BTC-USD | 2015-02-01 00:00–04:59 | 200 | 300 | 40 candles com volume zero |
| BTC-USD | 2015-01-26 00:00–04:59 | 200 | 300 | **257 candles com volume zero** (início do produto, liquidez mínima) |
| BTC-USD | 2014-06-01 00:00–04:59 | 200 | 0 | lista vazia (antes do produto) |
| ETH-USD | 2020-06-01 00:00–05:00 | 200 | 301 | completo |
| ETH-USD | 2018-06-01 00:00–05:00 | 200 | 301 | completo |
| ETH-USD | 2016-06-01 00:00–05:00 | 200 | 301 | completo (inclui candle volume zero) |
| ETH-USD | 2016-05-01 00:00–04:59 | 200 | 0 | lista vazia |
| ETH-USD | 2015-08-01 00:00–04:59 | 200 | 0 | lista vazia |

Leitura honesta: a API **serve** M1 desde o início de cada produto
(BTC desde jan/2015, ETH entre mai–jun/2016 nas janelas testadas), sem
chave. Isso **não** significa que M1 de 2015–2019 seja utilizável para
inferir vantagem em 2026: liquidez, spread, participantes e
microestrutura eram outros; candles de volume zero são frequentes no
início; e qualquer uso de histórico longo exige pré-registro de período,
tratamento de volume zero e análise de estacionariedade/regime — além de
não tocar no holdout existente. Coletar anos de M1 é tecnicamente
possível paginando (300 candles/req ⇒ ~1.752 req/ano/ativo), mas é
decisão de escopo separada; esta frente coletou só o dataset limitado
do §3.

### 2.3 Lacunas e volume zero — semântica observada

- A grade M1 é regular (1 candle/minuto, 24/7 em cripto). Lacuna =
  minuto esperado ausente na resposta. Na coleta de 45 dias as lacunas
  foram detectadas contra a grade completa e registradas no manifesto
  (§3) — nunca preenchidas/interpoladas silenciosamente.
- **Volume zero existe em candle presente:** a API devolve candle com
  `volume = 0` (e, no minuto corrente ou em baixa liquidez, OHLC
  iguais/repetidos). Semântica: na Coinbase, volume zero observado
  significa **nenhum negócio naquela venue naquele minuto** (preço
  carregado), o que é diferente de dado ausente e de fonte indisponível.
  É exatamente a distinção da ressalva P-39 da Fase 3 (volume zero por
  fonte/mercado, regra universal reaberta pelo Atlas). Para o motor:
  candle de volume zero não é descoberta de preço — sinal sobre ele é
  suspeito e a regra pré-registrada deve dizer se é AGUARDAR ou
  estratificação; o que não pode é tratá-lo como candle normal sem
  declarar.
- Consistência OHLC (`low ≤ min(open,close) ≤ max(open,close) ≤ high`)
  foi verificada na coleta e registrada no manifesto.


## 3. Dataset coletado — 45 dias completos BTC/ETH M1

Intervalo fechado e completo: **[2026-10-27T00:00:00Z,
2026-12-11T00:00:00Z)** — 45 dias, só candles fechados (último candle:
2026-12-10T23:59:00Z; o dia corrente, incompleto, ficou fora).
Coleta em 2026-12-11T13:36:08Z–13:41:27Z, 432 requisições no total
(216 por ativo), nenhum erro, nenhum HTTP 429. Latência das requisições
da coleta: mínima 0,246 s, mediana 0,542 s, p95 1,001 s, máxima 2,228 s.

| Ativo | Arquivo (gitignored) | Linhas | Esperadas | Faltantes/lacunas | Volume zero | OHLC inconsistente |
|---|---|---:|---:|---:|---:|---:|
| BTC-USD | `storage/binary_m1/BTC_1m.csv` | 64.800 | 64.800 | **0 / nenhuma** | 0 | 0 |
| ETH-USD | `storage/binary_m1/ETH_1m.csv` | 64.800 | 64.800 | **0 / nenhuma** | 0 | 0 |

- Colunas: `ts,open,high,low,close,volume` — `ts` ISO 8601 UTC do início
  do minuto, ordem crescente, sem duplicatas (verificado após a coleta).
- Manifesto: `storage/binary_m1/manifest.json` (fonte, endpoint,
  intervalo UTC, método, contagens, lacunas, latência, horários de
  coleta e SHA-256 por arquivo).
- SHA-256 (conferidos com `sha256sum` após a coleta):
  - BTC: `5b62dfa0f15055d29d21b216f1936d6f732d64d6d3c853caac950378d663d547`
  - ETH: `99911fb032b4406534cfe1e3a8fdc316f64d3ccbaf3f131e65f9bde241cc396a`
- Zero lacunas e zero volume zero **neste intervalo** (45 dias recentes,
  ativos líquidos na Coinbase) não é garantia para outros períodos:
  o probe histórico (§2.2) mostra volume zero frequente no início dos
  produtos. O código consumidor deve tratar lacuna/volume zero mesmo
  assim (§2.3, §4).
- `storage/binary_m1/` está coberto pelo `.gitignore` vigente
  (`storage/*` + `*.csv`): dado coletado não entra no git; o manifesto
  local é o registro da coleta. Se o dataset precisar sobreviver à VM,
  isso é decisão separada de armazenamento — não presumir backup.

## 4. Limitações de fonte — o que este dado não é

1. **Coinbase = referência, não corretora.** P1/P3 (pesquisa §2.1) vêm
   daqui; P2 (strike) e P4 (liquidação) da Olymp Trade **não existem**
   neste dataset e a divergência entre referência e corretora é
   **desconhecida** — nem magnitude, nem sinal, nem dependência de
   horário/volatilidade. Nenhum resultado sobre este dataset é veredito
   operacional; no máximo, "em referência", com margem de divergência
   como incerteza declarada (M_total ilustrativo ~14,2 pp sob hipóteses
   adversas, V2.2 §5 — não é medição).
2. **Sem payout, sem latência de execução, sem recusas.** O dataset não
   contém `q_i`, empates de liquidação, latência λ, recusas/suspensões
   nem regra de liquidação tick-a-tick. EV calculada aqui exige cenário
   de payout declarado (ex.: q fixo rotulado) e não substitui EV
   operacional.
3. **FMP gratuito não cobre M1 nem B3.** `[FATO-ORION]`
   (`docs/DIAGNOSTICO_FMP_MCP.md`): `historical-chart/1min` devolve 402
   no plano gratuito; B3/FIIs (PETR4, VALE3, HGLG11, MXRF11) bloqueados/
   ausentes no gratuito; cota de 250 req/dia com cache e sem polling.
   O M1 do painel já depende da Coinbase por isso. FMP não é fonte de
   M1 para a Fase 4 sem mudança de plano (decisão de custo separada).
4. **Brapi não tem M1.** `[FATO-ORION]` `data/brapi.py` trabalha com
   intervalos diários/semanais/mensais (`1d/1wk/1mo`) para B3/FIIs. Não
   há fonte gratuita de M1 para PETR4/VALE3/HGLG11/MXRF11 no projeto;
   binário M1, com as fontes atuais, é cripto (BTC/ETH) ou nada.
5. **Candle corrente incompleto deve ser excluído** (§2.1). Dataset
   histórico só com candles fechados; coleta ao vivo deve rotular
   origem/horário e nunca misturar candle aberto com histórico sem
   marcação (regra já adotada no painel).
6. **Volume é da venue.** Volume Coinbase ≠ volume global ≠ volume da
   corretora. Volume zero = sem negócio na Coinbase naquele minuto
   (§2.3), não "mercado parado" em geral.
7. **45 dias é amostra de engenharia.** Serve para: validar pipeline,
   causalidade, cooldown/divisor no padrão, formato de registro,
   desenho de pré-registro e testes de código com dado real. Não serve
   para: provar EV, calibrar probabilidade, escolher parâmetro/regime/
   horário, ou estimar divergência. Usar estes 45 dias para selecionar
   a "melhor" variante e depois testar nela é data snooping — se forem
   usados em desenvolvimento, o rótulo é desenvolvimento, e a avaliação
   decisória exige dados posteriores/forward.
8. **Rate limit e termos:** coleta paginada com pausa ≥ 0,15 s e parada
   em 429 respeitou a API pública nesta frente; coletas maiores/ao vivo
   devem re-verificar limites vigentes e termos de uso da fonte antes
   de escalar frequência. Health check/polling não deve consumir cota
   escassa de outras fontes (FMP).

## 5. Reprodução

Coleta executada por script descartável desta frente (não incorporado ao
código do projeto, por escopo): janelas `[s, s+299min]`, passo 300 min,
`granularity=60`, `User-Agent` declarado, pausa de 0,15 s entre
requisições, parada em HTTP 429, até 3 retentativas com backoff em erro
transitório (registradas no manifesto se ocorrerem), deduplicação por
timestamp, conferência contra a grade completa de minutos do intervalo,
SHA-256 por arquivo. Intervalo, contagens, lacunas e hashes exatos estão
no manifesto (§3) — é ele a fonte de verdade da coleta, não este texto.
