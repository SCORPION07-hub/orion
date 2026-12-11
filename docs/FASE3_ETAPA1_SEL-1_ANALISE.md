# SEL-1 — Análise quantificada do reparo do walk-forward (Fase 3, Etapa 1)

**Status:** BLOQUEADO POR DECISÃO — preparação, sem alteração de código.
**Decisão que falta:** **P-17** (DH-§8.5 — reparo do WF `== 6`: opções
(a)–(d), regra de arredondamento de SEL-1B (`ceil`) e tratamento do piso
≥ 4). Decisor: Kauã/Atlas.
**Data:** 10/12/2026. **Autor:** Debi (Especialista 3 — núcleo estatístico).
**Escopo:** somente análise. `learning/selector.py` NÃO foi alterado.

Referências: `docs/REVISAO_INTEGRADA_ETAPA3.md` §6.1 (E3, E4, D-14),
`docs/DIAGNOSTICO_ATUALIZACAO_ORION.md` §2 (SEL-1),
`docs/PLANO_ATUALIZACAO_ORION.md` §3.1 e §6 fase B.

---

## 1. O defeito (verificado)

`learning/selector.py:230-233` (critério 4, `check_criteria`):

```python
criterios["walk_forward"] = (
    wf_windows is not None and wf_pf is not None
    and wf_windows == MIN_WF_WINDOWS          # == 6
    and wf_pf >= MIN_WF_WINDOWS_PF_GT_1)      # >= 4
```

`walk_forward_lab` produz `floor((n − warm_up − train − test)/test) + 1`
janelas. Com WF 4320/2160 e warm-up 250, `== 6` só vale para
`17.530 ≤ n < 19.690`. Consequências medidas:

| Série | n (série passada ao WF) | Janelas | `== 6` passa? |
|---|---|---|---|
| BTC 1h, desenvolvimento 24m | 17.544 | 6 | Sim (único caso que passa) |
| BTC 1h, 4 anos | ~35.040 | **14** | **Não — falha sempre**, mesmo com PF > 1 em todas |
| BTC/ETH 1d, desenvolvimento (250/125) | 981 (731 + 250 warm-up) | **3** | Não |
| B3/FIIs 1d, desenvolvimento (250/125) | 752 (502 + 250 warm-up) | **2** | Não |
| BTC 1d, 4 anos (250/125) | ~1.461 | 7 | Não |
| B3/FIIs 1d, 4 anos (250/125) | ~1.008 | 4 | Não |

Os valores de janelas do desenvolvimento (6/3/2) foram conferidos na
cópia `/tmp` do banco (`experiments.result_summary_json`: seq 1–3 = 6;
seq 4–7 = 3; seq 8–15 = 2). Ou seja: **12 das 15 avaliações históricas
nunca poderiam passar no critério 4**, qualquer que fosse o resultado —
o critério é um artefato do tamanho do segmento de desenvolvimento, não
um teste de consistência.

## 2. Análise quantificada das opções

Notação: `W` = nº de janelas; `A` = nº de janelas com PF > 1.
Exigência atual: `W == 6` e `A ≥ 4` (fração mínima efetiva 67%).

### Opção (a) — `==` → `>=` (só trocar o operador, manter `A ≥ 4`)

| W | Exigência | Fração mínima efetiva |
|---|---|---|
| 2 | 4 de 2 | **200% — insatisfazível** |
| 3 | 4 de 3 | **133% — insatisfazível** |
| 4 | 4 de 4 | 100% |
| 5 | 4 de 5 | 80% |
| 6 | 4 de 6 | 67% (caso atual) |
| 7 | 4 de 7 | 57% |
| 14 | 4 de 14 | **29%** |

**Veredito:** a troca isolada do operador **piora** o critério nos dois
extremos ao mesmo tempo. Nas 1d do desenvolvimento (W=2–3, 12 das 15
avaliações históricas) o critério continua insatisfazível — agora por
impossibilidade aritmética, não por `==`. No segmento de 4 anos (W=14) a
fração mínima cai de 67% para **29%**: bastariam 4 janelas boas em 14
para aprovar, o que esvazia o sentido do teste de consistência. A opção
(a) sozinha **não é um reparo** — é a troca de um artefato por outro.

### Opção (b) — `>=` + piso proporcional com arredondamento `ceil`

Regra: `W ≥ 4` **e** `A ≥ max(4, ceil(2W/3))` (a formulação da decisão 6
do Atlas, opção B, com `ceil` como foi implementado na resposta à §15).

| W | Exigência | Fração mínima efetiva |
|---|---|---|
| 2 | 4 de 2 | **200% — insatisfazível** |
| 3 | 4 de 3 | **133% — insatisfazível** |
| 4 | 4 de 4 | 100% |
| 5 | 4 de 5 | 80% |
| 6 | 4 de 6 | 67% |
| 7 | 5 de 7 | 71% |
| 8 | 6 de 8 | 75% |
| 9 | 6 de 9 | 67% |
| 10 | 7 de 10 | 70% |
| 12 | 8 de 12 | 67% |
| 14 | **10 de 14** | **71%** |

**Veredito:** a opção (b) resolve o caso 1h/14 janelas (10 aprovações,
71% — a fração declarada de 2/3 é respeitada) e preserva o caso 6/6.
Mas **não resolve os casos pequenos**: W=2–3 continuam insatisfazíveis
porque o piso `≥ 4` conjugado com o `ceil` exige mais janelas boas do
que existem. Ver E3 (§3) — a não-monotonicidade é o preço dessa
formulação.

#### Variante (b2) — piso como pré-condição, separado da fração

Formulação mais limpa (revisão §6.2 E3): `W ≥ 4` como pré-condição
**separada** e `A ≥ ceil(2W/3)` como fração.

| W | Exigência | Fração mínima efetiva |
|---|---|---|
| 4 | 3 de 4 | 75% |
| 5 | 4 de 5 | 80% |
| 6 | 4 de 6 | 67% |
| 7 | 5 de 7 | 71% |
| 14 | 10 de 14 | 71% |

A diferença para (b) está só em W=4: 3/4 (75%) em vez de 4/4 (100%).
A pré-condição separada remove o endurecimento não-intencional do caso
pequeno sem tocar na fração. W=2–3 continuam sem veredito de aprovação
pelo WF — o que é correto: com 2–3 janelas não há amostra para afirmar
consistência (ver E4, §4).

### Opção (c) — janelas fixas

Fixar o nº de janelas avaliadas (ex.: sempre as 6 primeiras, ou
redimensionar treino/teste por série para produzir exatamente 6).

- **Custo aritmético:** para W=6 fixo com os tamanhos atuais, a série
  precisa de `250 + 4320 + 2160 + 5×2160 = 17.530` linhas (1h) ou
  `250 + 250 + 125 + 5×125 = 1.250` linhas (1d). As 1d do
  desenvolvimento (502–731 linhas) **não chegam lá** — a opção (c)
  exigiria mudar os tamanhos de WF por timeframe (E2/P-22), não só o
  seletor.
- **Custo de informação:** no segmento de 4 anos (14 janelas), avaliar
  só 6 é descartar 8 janelas de evidência — e a escolha de *quais* 6
  (primeiras? últimas? aleatórias?) vira um novo grau de liberdade,
  sem pré-registro, que pode ser explorado para aprovar.
- **Veredito:** a opção (c) troca o artefato `== 6` por outro artefato
  (o nº fixo) e empurra o problema para E2. Só faz sentido combinada
  com o congelamento de WF por timeframe (P-22) — e mesmo assim a
  variante "avaliar só as 6 primeiras" deve ser rejeitada por descartar
  evidência sem justificativa.

### Opção (d) — blocos A8 como substituto

Substituir o WF do seletor da Fase 3 pelo critério A8 da Fase 4:
**PF > 1 em ≥ 3 dos 4 blocos trimestrais da janela, cada bloco com
≥ 5 trades** (blocos com < 5 trades são "sem avaliação"; se ≥ 2 blocos
forem sem avaliação, o critério é inconclusivo, não aprovado).

- **Vantagem aritmética:** 4 blocos de calendário fixo existem em
  qualquer janela de 12 meses — não há `n` mínimo de 17.530 linhas e
  não há o problema de W=2–3. É a única opção que funciona para as 1d.
- **Custo metodológico (WF-1):** os blocos repartem trades de **um único
  backtest global** — testam consistência do resultado, não do processo
  de geração de sinal (o WF recalcula indicadores por janela). A
  afirmação do desenho ("blocos testam a mesma coisa que o WF") é
  imprecisa: a equivalência é de *intenção* (consistência no tempo),
  não de *método*. Essa perda deve ser declarada no documento que
  adotar (d), não escondida.
- **Custo de implementação:** os blocos A8 **não existem em código** —
  não há cálculo de PF por bloco em `learning/` (o R4 do SEL-2 depende
  deles também). A opção (d) exige construir o cálculo de blocos antes
  de usá-lo como critério, e o gate de saída da fase B (`test_wf_criterio_satisfazivel_segmento_4y`, 14/14 passa) teria de ser
  reescrito para blocos.
- **Veredito:** (d) é a única opção estruturalmente adequada ao forward
  (é o desenho da Fase 4, §4.6.1 A8), mas é a mais trabalhosa: exige
  cálculo novo de blocos + reescrita do gate. Não é um "reparo" do
  seletor — é uma substituição de critério, que pertence ao
  congelamento de critérios (P-19), não a um reparo isolado.

### Tabela-resumo das opções

| Opção | 1h dev (W=6) | 1h 4y (W=14) | 1d dev (W=2–3) | 1d 4y (W=4–7) | Custo |
|---|---|---|---|---|---|
| Atual (`== 6`, `≥ 4`) | passa se 4/6 | **falha sempre** | falha sempre | falha sempre (W≠6) | — |
| (a) `>=`, `≥ 4` | 4/6 (67%) | 4/14 (**29%**) | **insatisfazível** | 4/4–4/7 (100%–57%) | trivial, mas errado nos extremos |
| (b) `>=` + `max(4, ceil(2W/3))` | 4/6 (67%) | **10/14 (71%)** | **insatisfazível** | 4/4 (100%) – 5/7 (71%) | pequeno; E3 pendente |
| (b2) pré-condição + fração | 4/6 (67%) | 10/14 (71%) | sem aprovação (correto) | 3/4 (75%) – 5/7 (71%) | pequeno; E3 resolvido |
| (c) janelas fixas | 6 fixas | descarta 8 | exige E2/P-22 | exige E2/P-22 | médio; descarta evidência |
| (d) blocos A8 | 3/4 blocos | 3/4 blocos | 3/4 blocos | 3/4 blocos | alto; critério novo |

## 3. E3 — arredondamento e não-monotonicidade

**O problema (revisão §6.2 E3, D-14):** o texto da decisão 6 não
especifica regra de arredondamento; a resposta à §15 implementa `ceil`
como se fosse a decisão. Com `floor`, 7 janelas exigiriam 4 aprovações
(57% < 2/3), violando a fração declarada; com `ceil`, a fração é
respeitada. Pior: **a fração efetiva exigida é não-monotônica** — com a
formulação (b): 4 janelas: 100% (tolerância zero); 5 janelas: 80%; 6
janelas: 67%; 7 janelas: 71%; 8 janelas: 75%; 9 janelas: 67%; 14 janelas:
71%. O piso "≥ 4" torna o critério **mais** exigente justamente nos
casos pequenos — o oposto da intenção de um piso (que deveria ser um
mínimo de amostra, não um endurecimento).

**O que precisa ser decidido (parte da P-17):**

1. Registrar o `ceil` como parte da decisão (o `floor` viola a fração
   declarada de 2/3 e deve ser explicitamente descartado);
2. Decidir se o piso ≥ 4 vale como **pré-condição `W ≥ 4` separada** da
   fração (variante (b2): W=4 → 3/4 = 75%), ou se a não-monotonicidade
   da formulação conjugada é **aceita e documentada** (variante (b):
   W=4 → 4/4 = 100%).

**Recomendação técnica (não decisão):** a variante (b2) — pré-condição
separada. Ela preserva a fração de 2/3 em todos os W ≥ 4, remove o
endurecimento não-intencional do caso pequeno e mantém a monotonicidade
da *fração exigida* dentro da faixa relevante (67%–80%, sem o salto
para 100%). Se a P-17 optar pela formulação conjugada (b), a
não-monotonicidade deve constar do documento do critério como limitação
aceita, não como detalhe.

## 4. E4 — o caso 1d

**O problema (revisão §6.1 C11):** a resposta à §15, §6, afirma que
"nenhuma série 1d pode passar no WF". A afirmação é superlativa e
**falsa como escrita**: com WF 250/125, 4 anos dão **4–7 janelas** nas
1d (BTC/ETH 1d: 7; B3/FIIs 1d: 4 — aritmética conferida nesta sessão,
§1). O que é verdade é mais restrito: **no segmento de desenvolvimento
de 24 meses, as 1d têm 2–3 janelas** (medido no banco: 3 para BTC/ETH
1d, 2 para B3/FIIs 1d) — e com 2–3 janelas nenhuma variante de SEL-1
baseada em `≥ 4` aprovações pode passar.

**Consequências para a decisão:**

1. A reformulação correta (proposta na revisão §6.3) é: "no segmento de
   desenvolvimento, as 1d têm 2–3 janelas e não podem satisfazer um
   critério de WF que exija ≥ 4 aprovações; no segmento de 4 anos elas
   têm 4–7 janelas e o critério passa a ser aplicável". A P-17 deve
   aprovar essa reformulação documental junto com o reparo (é a D-32
   análoga para o WF).
2. Qualquer reparo (a)/(b)/(b2) deixa as 1d do desenvolvimento **sem
   veredito de aprovação pelo WF** — o que é correto metodologicamente
   (2–3 janelas não sustentam afirmação de consistência), mas precisa
   ser declarado: o seletor da Fase 3, mesmo reparado, **não aprova
   nenhuma 1d no desenvolvimento**. Se a intenção for aprovar 1d, a
   única via é a opção (d) (blocos A8) — que é outro critério.
3. O gate de saída da fase B (`test_wf_criterio_satisfazivel_segmento_4y`,
   14/14 passa) só testa o caso 1h. Um gate completo precisa de um teste
   análogo para as 1d de 4 anos (4–7 janelas) — e de um teste que afirme
   explicitamente que W=2–3 **não** aprova (falha fechada por amostra
   insuficiente, não por `==`).

## 5. O que falta decidir (P-17)

| Item | Pergunta | Opções |
|---|---|---|
| Reparo | Qual reparo do `== 6`? | (a) `==` → `>=`; (b) `>=` + piso proporcional com `ceil`; (c) janelas fixas; (d) blocos A8 como substituto |
| Arredondamento (E3) | `ceil` registrado como parte da decisão? | Sim (`floor` descartado) — ou outra regra explícita |
| Piso (E3) | O piso ≥ 4 é pré-condição separada ou conjugado? | (b2) pré-condição `W ≥ 4` + fração `≥ 2/3`; ou (b) conjugado com não-monotonicidade aceita e documentada |
| 1d (E4) | Reformulação documental + destino das 1d no desenvolvimento? | Reformular "nenhuma 1d pode passar" para o enunciado restrito (§4); declarar que 1d no desenvolvimento não aprova pelo WF, ou adotar (d) |

**Recomendação técnica (não decisão):** (b2) — `W ≥ 4` como
pré-condição e `A ≥ ceil(2W/3)` como fração — com a reformulação de E4
e um teste de gate para as 1d de 4 anos. A opção (d) é a resposta
estrutural correta para o forward, mas pertence ao congelamento de
critérios (P-19), não a este reparo: adotá-la aqui sem decidir P-19
trocaria um critério sem congelar os demais.

## 6. Verificação feita nesta sessão (evidência)

- Aritmética de janelas conferida pela fórmula de `walk_forward_lab`
  (`strategies/walkforward.py:144`) e pelos valores gravados na cópia
  `/tmp` do banco (6/3/2 no desenvolvimento).
- Tabelas das opções calculadas por script (fração efetiva por W de 1 a
  14); os números da revisão §6.2 E3 (100%/80%/67%/71%) foram
  reproduzidos exatamente.
- A afirmação E4 foi verificada: 4 anos de 1d dão 4–7 janelas
  (BTC/ETH 1d: 7; B3/FIIs 1d: 4); desenvolvimento 1d dá 2–3.
- Nenhum código foi alterado neste item (`learning/selector.py`
  intacto).
