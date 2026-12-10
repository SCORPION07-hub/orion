# Adendo V2.1 — Seção 2: Amostra operacional

**Especialista 2 — AMOSTRA OPERACIONAL.**
Rascunho para integração pelo montador. Trabalho exclusivamente documental e de
cálculo; nenhuma implementação, nenhum acesso ao holdout. Todas as afirmações
matemáticas foram rederivadas aqui a partir da estrutura de sobreposição —
não aceitas por autoridade, nem da V2 nem do Atlas. Base: V2 §4 (em especial
§4.1, §4.7) e §5.4.1 (C-OP1/C-OP2).

## 2.1 Verificação independente da derivação da V2 §4.1 (n/11 e n/15)

**Modelo base (V2 §4.1.1).** Preço em log segue passeio aleatório com incrementos
i.i.d. por minuto, drift zero, `ΔP_t ~ N(0, σ²)`. Aposta CALL aberta no minuto `t`,
expiração `D = 15`: desfecho `Y_t = 1{S_t > 0}`, `S_t = Σ_{j=0}^{14} ΔP_{t+j}`.

**Passo 1 — correlação de desfecho.** `S_t` e `S_{t+k}` são normais bivariadas de
média zero com correlação de preço `ρ_preço(k) = (D−k)/D` (fração de incrementos
compartilhados). Para normal bivariada de média zero,
`P(S_t > 0, S_{t+k} > 0) = 1/4 + arcsin(ρ_preço)/(2π)`, logo

```
Corr(Y_t, Y_{t+k}) = (2/π)·arcsin((D−k)/D),  k < D;   0, k ≥ D.
```

Reprodução numérica (integração analítica + Monte Carlo executado em
`sim_dependencia.py`, 4.000 caminhos × 3.000 min, seed 7):

| lag k | `(15−k)/15` | Corr analítica | Corr empírica (esta missão) | V2 §4.1.2 |
|---:|---:|---:|---:|---:|
| 1 | 0,933 | 0,7662 | 0,7663 | 0,7663 |
| 2 | 0,867 | 0,6675 | 0,6674 | 0,6674 |
| 5 | 0,667 | 0,4646 | 0,4647 | 0,4647 |
| 10 | 0,333 | 0,2163 | 0,2161 | 0,2161 |
| 14 | 0,067 | 0,0425 | 0,0418 | 0,0418 |
| 15 | 0 | 0,0000 | −0,0006 | −0,0006 |
| 30 | 0 | 0,0000 | 0,0011 | 0,0011 |

**A derivação da correlação lag-1 (0,766) está correta e reproduzida até a 4ª casa
decimal.** (`p_cond` empírico 0,4994, idêntico ao da V2.)

**Passo 2 — soma das correlações e fator de inflação.** Para `n` apostas
consecutivas (1/min), a variância da média é

```
Var(Ȳ) = (p(1−p)/n) · [1 + 2·Σ_{k=1}^{D−1} (1 − k/n)·ρ_k].
```

Para `n >> D`, o fator tende a `1 + 2·Σρ_k`. Cálculo exato executado aqui:

| D (min) | `Σρ_k` | Fator `1+2Σρ_k` | `n_efetivo` | V2 §4.1.3 | Confere? |
|---:|---:|---:|---|---:|---|
| 5 | 1,3902 | 3,78 | n/3,78 | n/3,78 | Sim |
| 10 | 3,1877 | 7,38 | n/7,38 | n/7,38 | Sim |
| **15** | **4,9955** | **10,99** | **n/10,99** | **n/10,99** | **Sim** |
| 30 | 10,4338 | 21,87 | n/21,87 | n/21,87 | Sim |
| 60 | 21,3261 | 43,65 | n/43,65 | n/43,65 | Sim |

Verificação empírica da inflação (esta missão): n=150 → 10,60 (previsto finito
10,65); n=1500 → 10,74 (previsto 10,96). A V2 registra n=150 → 10,22: há uma
**divergência de 0,38** no valor de n=150 (o meu 10,60 está a 0,05 do previsto
finito; o da V2 está a 0,43). Diferença provavelmente de janelamento/semente do
piloto — não altera nenhuma conclusão, mas registra-se: o valor n=150 da V2 não
foi reproduzido. Apostas não-sobrepostas (1/15 min): correlação lag-1 empírica
0,0010 — espaçar elimina a dependência de sobreposição no modelo base, como a
V2 afirma.

**Passo 3 — a regra `n/15`.** `n/15` implica fator de inflação 15, quando o
correto no modelo base é 10,99: `n/15` subestima o `n_efetivo` em
`1 − 10,99/15 = 26,7%` (fator 1,36×), para qualquer `D` neste modelo (a razão
`(1+2Σρ_k)/D` tende a ~0,73). **A regra `n/15` é conservadora dentro do modelo
base — e só dentro dele.** Ela deixa de ser conservadora (passa a superestimar o
`n_efetivo`) em todas as condições que a própria V2 §4.1.3 lista: dependência
além da expiração (regime, persistência de sinal), rajadas, drift/habilidade
(`p_cond ≠ 0,5`, onde a fórmula `(2/π)·arcsin(ρ)` não vale — exige bivariada
não-centrada) e divergência de corretora. **Conclusão da verificação: n/11 e
n/15 estão corretos como piso do modelo base; nenhum dos dois é uma correção
definitiva.**

**Hipóteses do modelo base (limites de validade, a declarar junto a qualquer uso
de n/11 ou n/15):** (i) incrementos i.i.d. gaussianos, drift zero; (ii) grade
uniforme de 1 aposta/min; (iii) desfecho depende só do sinal de `S_t`; (iv)
nenhuma dependência além de `D`; (v) um único preço (sem divergência). Fora
dessas hipóteses, o fator de inflação é **maior** que 10,99 e desconhecido — deve
ser **medido** (correlograma empírico dos desfechos, §2.3).

## 2.2 Quanto o Wilson sobre observações brutas subestima a incerteza

O C-OP1 da V2 justifica "≥ 1.000 pontos" com o IC de Wilson sobre `n` bruto:
com `f_flip ≈ 8%`, n = 1.000 dá Wilson 95% de 6,47%–9,85% (±1,7 pp). Esse cálculo
trata 1.000 observações correlacionadas como 1.000 independentes. Com o fator de
inflação do modelo base, 1.000 observações brutas valem:

| | n bruto | `n_efetivo` | IC 95% de Wilson (`p̂ = 0,57`) | Largura | Exclui `p* = 55,56%`? |
|---|---|---:|---|---|---|
| Ingênuo (V2) | 1.000 | 1.000 (suposto) | [53,91%, 60,04%] | 6,13 pp | Não (já não exclui) |
| Modelo base | 1.000 | **91** | [46,75%, 66,68%] | **19,94 pp** | Não |
| Conservador | 1.000 | **67** | [45,09%, 68,16%] | **23,07 pp** | Não |

O exemplo que mostra a inversão de decisão usa `p̂ = 0,60` (o caso da V2 §2.3.3,
exemplo A):

| | n | IC 95% de Wilson (`p̂ = 0,60`) | Exclui `p* = 55,56%`? |
|---|---|---|---|
| Ingênuo | 1.000 | [56,93%, 62,99%] | **Sim** — pareceria vantagem |
| Modelo base (`n_eff` = 91) | 91 | [49,73%, 69,46%] | **Não** |
| Conservador (`n_eff` = 67) | 67 | [48,04%, 70,88%] | **Não** |

**O IC ingênuo é 3,25× mais estreito que o correto no modelo base (6,06 pp vs.
19,74 pp) e 3,76× no conservador.** Um candidato com `p̂ = 60%` em 1.000 apostas
sobrepostas pareceria excluir o breakeven com folga — e não exclui nada: o limite
inferior correto (49,7%) está 5,8 pp **abaixo** do breakeven. O mesmo vale para a
precisão de `f_flip` (a justificativa do C-OP1):

| | n | IC 95% de Wilson (`f̂ = 8%`) | Largura |
|---|---|---|---|
| Ingênuo (V2) | 1.000 | [6,47%, 9,85%] | 3,37 pp |
| Modelo base | 91 efetivos | [3,98%, 15,42%] | 11,44 pp |
| Conservador | 67 efetivos | [3,56%, 16,99%] | 13,43 pp |

Em termos de custo de divergência (§1 do adendo, fator adverso total): o IC de
`f_flip` com `n_eff = 91` implica `C_div` entre 3,98 pp e 15,42 pp — uma
incerteza de 11,4 pp sobre um custo que a margem total tenta conter em ~10 pp.
**O C-OP1, como escrito (1.000 pontos brutos), não entrega a precisão que sua
própria justificativa promete — por fator ~11 no tamanho efetivo.**

Reprodução adicional (esta missão, `sim_cobertura_piloto.py`, R=500, 30 dias):
o Wilson ingênuo cobre o valor verdadeiro em apenas **37,4%** das réplicas para
um IC 90% nominal no cenário S0 (V2 §4.3: 37,5% — reproduzido), com largura
0,0142 em EV (V2: 0,0079 em `p_cond` — idêntico após a conversão ×1,8).
Ver §4 do adendo para o estudo completo.

## 2.3 Como calcular o tamanho efetivo e o IC adequado sob dependência

**Método recomendado: variância do estimador sob dependência, estimada por
correlograma + bootstrap por blocos — com o estudo de cobertura (§4 do adendo)
como juiz.**

1. **`n_efetivo` por soma das autocorrelações (diagnóstico, não veredito).**
   Estimar `ρ̂_k = Corr(Y_t, Y_{t+k})` nos dados de desenvolvimento (ou do
   forward, descritivamente) por lag até 30 dias, com IC por lag; então
   `n_efetivo = n / [1 + 2·Σ_{k≥1} (1 − k/n)·ρ̂_k]`, truncando a soma onde `ρ̂_k`
   deixa de ser distinguível de zero (critério pré-registrado: IC exclui 0 ou
   impacto na variância > 5% — V2 §4.2.1 C1). Limites: o correlograma estimado
   tem variância própria; com `n_efetivo` pequeno, a estimativa de `ρ̂_k` para
   lags longos é ruidosa; e o método supõe estacionariedade fraca da série de
   desfechos. Por isso ele **descreve** a dependência, mas o IC decisório vem do
   item 2.
2. **IC decisório: bootstrap por blocos na escala de dependência demonstrada**
   (V2 §4.2, critérios C1–C6). Unidade: bloco de tempo de entrada; estatística:
   EV por aposta (`r_i`) ou taxa de acerto; percentil 5/95 com
   `n_resamples ≥ 10.000`. O tamanho do bloco é decidido pelo estudo de cobertura
   (§4 do adendo): o bloco deve exceder a maior escala com autocorrelação
   material (C1) **e** haver `B ≥ 30` blocos (C2). O mês (B=12 em 12 meses) não
   cumpre C2 — ver §2.4.
3. **Sensibilidade obrigatória: subamostra não-sobreposta + Wilson** (V2 §4.2
   método (j)): 1 aposta a cada 15 min, IC de Wilson sobre as `n/15` apostas
   espaçadas. É um **limite inferior** de incerteza (vale sob independência
   residual; se regimes persistirem, nem ele é válido), não o IC decisório.
   Nesta missão, a subamostra recupera a cobertura nominal em S0–S3 (90,8–91,4%
   para IC 90% — ver §4) mas **falha** sob regime (S4: 72,6%; S7: 19,6%) — ela
   corrige a sobreposição, não o regime.
4. **O que ainda precisa ser validado pelo estudo de cobertura (§4.4 da V2,
   executado em versão reduzida no §4 do adendo):** qual tamanho de bloco cumpre
   cobertura 87–93% e falso positivo ≤ 7,5% em **todos** os cenários, incluindo
   os adversariais (S4–S7); se nenhum bloco cumprir, o plano B do §4.5 (bloco
   maior, bootstrap estacionário ou inferência por subamostra + mais meses).
   Até o estudo completo (R ≥ 1.000, 12 meses, 9 cenários), nenhum IC
   dependência-ciente pode ser citado como validado.

## 2.4 Requisitos recalculados (C-OP1 e C-OP2)

**Princípio: o requisito é expresso em observações efetivas e em blocos/
calendário, nunca em contagem bruta.** Dois requisitos distintos, que a V2
funde num só "1.000 pontos":

**(A) Precisão da divergência (o que o C-OP1 realmente justifica).**
Para o IC 95% de `f_flip ≈ 8%` ter meia-largura de ±1,7 pp (a precisão citada na
justificativa do C-OP1), é preciso `n_efetivo ≈ 1.000` (aproximação normal:
`n = z²·p(1−p)/hw² = 978`; Wilson exato: n=1.000 dá [6,47%, 9,85%]). Em
observações brutas:

| | `n_efetivo` exigido | Brutas (base, ×10,99) | Brutas (conservador, ×15) |
|---|---|---:|---:|---:|
| Precisão `f_flip` ±1,7 pp | 1.000 | **10.991** | **15.000** |

Em calendário, depende do **quadro de amostragem** — que a V2 não especifica e
que precisa ser fixado (é a maior ambiguidade do C-OP1):

| Quadro de amostragem | 10.991 brutas | 15.000 brutas |
|---|---:|---:|
| Observação contínua 1/min (1.440/dia) | 7,6 dias | 10,4 dias |
| Pontos não-sobrepostos 1/15 min (96/dia) | 114 dias | 156 dias |
| Sinais do candidato ~5/dia | 2.198 dias (**6,0 anos**) | 3.000 dias (**8,2 anos**) |

Se "pontos de decisão" forem os instantes observados continuamente (cada minuto
é um instante em que uma decisão *poderia* ser tomada), o requisito é barato
(8–11 dias). Se forem só os sinais do candidato (~5/dia), é **inalcançável em
6 meses** — e o C-OP1 como escrito seria insatisfazível por construção. **O
C-OP1 reescrito deve declarar o quadro de amostragem.** Recomendação: observação
contínua (todos os minutos em que o candidato *poderia* decidir, com os 4 preços)
para a medição de divergência — e contagem separada para os trades do candidato.

**(B) Poder do teste de EV operacional (o que o C-OP3 exige, mas o C-OP1 não
cobre).** Detectar `p_cond = 58%` vs. `p* = 55,56%` com poder 80% a alfa 5%
unilateral exige **2.551 apostas independentes** (exato, verificado aqui;
V2 §4.7.1 — confere; aproximação normal 2.543; bicaudal 3.240). Em brutas:

| | `n_efetivo` exigido | Brutas (base) | Brutas (conservador) |
|---|---|---:|---:|---:|
| Poder 80% (58% vs 55,56%) | 2.551 | **28.038** | **38.265** |

Em calendário a 5 trades/dia do candidato: **15,4 anos** (base) — o teste de EV
operacional sobre os trades do candidato, em 12 meses de forward (1.825 trades,
`n_efetivo ≈ 166` base / 122 conservador), tem poder próximo do alfa para a
vantagem realista de 2,4 pp. **Conclusão honesta: com a frequência plausível de
sinais do candidato, o veredito operacional B6b será quase sempre
"SEM PODER-OPERACIONAL", não aprovação ou reprovação — a menos que (i) o
candidato opere com frequência muito maior, (ii) a vantagem real seja muito
maior que 2,4 pp, ou (iii) o critério aceite explicitamente o veredito por
subamostra espaçada com o preço declarado de descartar 14/15 das apostas
(V2 §4.5, plano B3(ii)).** Nenhuma dessas três vias pode ser escolhida
silenciosamente: é decisão de Kauã/Atlas, com os números acima na mesa.

**(C) C-OP2 — cobertura temporal.** A exigência "≥ 6 meses distintos" é
insuficiente como está, por dois motivos: (i) 6 meses dão **6 blocos mensais**,
5× abaixo do piso de 30 blocos para quantis estáveis (V2 §4.2.1 C2) — com
blocos semanais, 6 meses dão 26 blocos, ainda abaixo de 30; são necessários
**≥ 30 semanas (≈ 7 meses)** para 30 blocos semanais, ou **≥ 30 meses** para 30
blocos mensais (incompatível com B5 em 12 meses — ver V2 §4.5 B3(iii));
(ii) "≥ 100 pontos por regime/sessão" está em pontos **brutos** — com
`n_efetivo ≈ n/11`, 100 pontos brutos valem ~9 efetivos. **C-OP2 reescrito:**
≥ 12 meses distintos de observação (sobrepostos ao forward, como na V2) **e**
≥ 30 blocos do método decisório **e** ≥ 3 regimes com `n_efetivo ≥ 100` cada
(≈ 1.100 pontos brutos por regime no modelo base) **e** todas as sessões
operadas com `n_efetivo ≥ 100` cada. Se o método decisório for o bloco semanal,
o piso de blocos exige ≥ 30 semanas — o que 12 meses cumprem com folga (52).

**Resumo dos requisitos recalculados (C-OP1/C-OP2):**

| Requisito | V2 (bruto) | Recalculado (efetivo + blocos + calendário) |
|---|---|---|
| C-OP1 (divergência) | ≥ 1.000 pontos | `n_efetivo ≥ 1.000` de pontos de decisão (quadro contínuo 1/min) = **10.991 brutas (base) / 15.000 (cons.)**, ≈ 8–11 dias de observação contínua |
| C-OP1 (trades do candidato) | — (não separado) | Se medido só nos sinais do candidato: **inalcançável em 6 meses** a 5/dia — declarar o quadro |
| C-OP2 (tempo) | ≥ 6 meses | **≥ 12 meses** distintos, sobrepostos ao forward, **e ≥ 30 blocos** do método decisório |
| C-OP2 (densidade) | ≥ 100 pontos/regime e sessão | `n_efetivo ≥ 100` por regime e por sessão (≈ 1.100 brutos cada, base) |
| C-OP3 (poder, interface) | IC inferior da EV > 0 | Exige `n_efetivo ≥ 2.551` = **28.038 brutas (base)**; a 5 trades/dia, o forward de 12 meses dá `n_efetivo ≈ 166` — veredito esperado: SEM PODER |

## 2.5 Decisão recomendada e alterações na V2

**Decisão recomendada em uma frase:** Reescrever C-OP1 e C-OP2 em observações
efetivas (`n_efetivo` medido por correlograma, IC por bootstrap por blocos) e em
blocos/calendário (≥ 12 meses e ≥ 30 blocos), declarando o quadro de amostragem
da divergência e reconhecendo que o poder do teste operacional exige 2.551
observações efetivas — sem o que nenhum IC sobre contagem bruta pode sustentar
veredito.

**Alterações necessárias na especificação V2:**

1. **C-OP1:** "≥ 1.000 pontos de decisão observados" → "`n_efetivo ≥ 1.000` de
   pontos de decisão observados (quadro de amostragem declarado: observação
   contínua 1/min), correspondendo a ≈ 11.000 pontos brutos no modelo base
   (15.000 no conservador)"; a justificativa de Wilson passa a citar os ICs com
   `n_efetivo` (§2.2).
2. **C-OP2:** "≥ 6 meses" → "≥ 12 meses distintos, sobrepostos ao forward, com
   ≥ 30 blocos do método decisório"; "≥ 100 pontos" → "`n_efetivo ≥ 100`" por
   regime e por sessão.
3. **C-OP3 (interface):** acrescentar o piso de poder `n_efetivo ≥ 2.551`
   (28.038 brutas, base) como condição de **poder** do teste — abaixo dele, o
   status é SEM PODER-OPERACIONAL, não aprovação nem reprovação (V2 §5.8 caso
   (c)).
4. **V2 §4.1.3:** manter `n/11` (piso) e `n/15` (aproximação conservadora) com
   as hipóteses do modelo base declaradas ao lado (§2.1) e com a correção do
   valor n=150 (10,60 medido aqui vs. 10,22 na V2 — divergência a registrar).
5. **V2 §5.6:** o exemplo "n = 1.000 dá IC 6,5%–9,8%" passa a dizer "n_efetivo =
   1.000"; o exemplo "110 trades num mês" (IC 4,36%–14,82% — reproduzido aqui)
   passa a citar `n_efetivo ≈ 10` e o IC correspondente, [~1%, ~40%]
   (Wilson com n=10, k=1: [0,2%, 40,4%] — ordem de grandeza, não precisão).
6. **Demais critérios que usam contagem bruta:** C-OP5 ("≥ 2/3 dos meses", mês
   com < 30 pontos = "sem avaliação") passa a usar `n_efetivo` por mês e o piso
   de 30 passa a ser em observações efetivas; B4-3/F1 ("≥ 30 trades
   descritivos") mantém-se como **descritivo**, com o rótulo "sem validade
   estatística" e a nota de que 30 brutas sobrepostas valem `n_efetivo ≈ 2,7`.

**Números mais importantes (derivados/calculados aqui):** correlação lag-1
**0,766** reproduzida (empírico 0,7663); `Σρ_k = 4,9955`, fator de inflação
**10,99** → `n_efetivo = n/11` confirmado, `n/15` conservador por 1,36×;
1.000 brutas = **91 efetivas** (base) / **67** (conservador); Wilson 95% com
`p̂ = 0,60`: [56,93%, 62,99%] com n=1.000 vs. **[49,73%, 69,46%]** com
`n_eff` = 91 (inversão de decisão); poder exato **2.551** independentes =
**28.038** brutas (base); candidato a 5/dia em 12 meses: `n_efetivo ≈ 166`.
