# Adendo V2.1 — Seção 1: Divergência e margem operacional

**Especialista 1 — DIVERGÊNCIA E MARGEM OPERACIONAL.**
Rascunho para integração pelo montador. Trabalho exclusivamente documental e de
cálculo; nenhuma implementação, nenhum acesso ao holdout, nenhum dado real de
corretora usado (não existe série de preço de corretora no ORION — V2 §3, F-4).
Todas as fórmulas abaixo foram derivadas aqui, não aceitas por autoridade —
nem da V2 nem do Atlas. Base: V2 §3 (modelo de 4 preços), §5.5 (margem) e §4
(dependência). Payout de referência dos exemplos: `q = 0,80` (`p* = 55,56%`).

## 1.1 O que a V2 afirma — e o que está em questão

A V2 §5.5.2 define a fração de trades virados pela divergência como

```
f_flip ≈ φ(0) · E|Δd| / σ_15 = 0,318 · σ_d / σ_15,
```

com `Δd = d(exp) − d(ent)` a variação da divergência entre entrada e expiração,
`σ_15` o desvio-padrão do retorno de 15 min e `σ_d` o de `Δd` (ambos em bps).
Exemplo-base: `σ_15 = 40 bps`, `σ_d = 10 bps` → `f_flip ≈ 8,0%`.

A V2 §5.5.3 afirma então, para o "caso adverso", que o custo da divergência é

```
C_div ≈ f_flip × 0,5          (V2)
```

com a justificativa: "perto do strike a taxa de acerto é ~50%". O Atlas contesta:
sob divergência sistematicamente adversa, quase todas as viradas podem ser
vitórias que viram derrotas, e o custo pode se aproximar de `f_flip`, não da
metade; além disso `σ_d` sozinho não captura o viés médio.

**Veredito desta seção: o Atlas tem razão, e o erro é demonstrável por álgebra —
não é questão de opinião sobre o fator.** A V2 mistura duas definições diferentes
de `f_flip` (§1.3). Corrigido o erro, o custo adverso no exemplo-base é
**7,95 pp (não 3,98 pp)**, e a margem total do exemplo passa de **10,3 pp para
14,25 pp** (limiar operacional de 65,9% para 69,8%). O fator 0,5 só é válido num
caso intermediário específico (§1.4), que a V2 não deriva nem mede.

## 1.2 Notação (quatro preços, V2 §3.1)

Para um trade CALL, com `P1, P2, P3, P4` os quatro preços da V2 §3.1.2:

| Símbolo | Definição |
|---|---|
| `R = P3 − P1` | Retorno de referência entrada→expiração (bps, dividido por `P1`) |
| `d_ent = (P2 − P1)/P1` | Divergência na entrada (bps) |
| `d_liq = (P3 − P4)/P3` | Divergência na liquidação (bps) |
| `A = d_ent + d_liq` | Divergência total **adversa ao CALL**, em bps (aproximação de 1ª ordem; exata: `(P2/P1)·(P3/P4) − 1`, V2 §3.1.3) |
| `D = −A` | Deslocamento efetivo do desfecho: operacional vence ⟺ `R + D > 0` (CALL) |

Desfecho de referência (CALL): WIN ⟺ `R > 0`. Desfecho operacional (CALL):
WIN ⟺ `R − A > 0`. Para PUT os sinais invertem: referência WIN ⟺ `R < 0`,
operacional WIN ⟺ `R − A_PUT > 0`, onde `A_PUT = −(d_ent + d_liq)` é a
divergência adversa ao PUT (ver §1.6 — `A` e `A_PUT` não são o mesmo número com
sinal trocado quando há viés; são duas quantidades a medir).

Empates (`R = 0` ou `R − A = 0` exatos) têm probabilidade zero no modelo contínuo
e são tratados à parte (V2 §1/§4.6.5); toda a derivação abaixo os ignora, com
`e ≈ 0`. Stake = 1; payoff por aposta: `+q` (win), `−1` (loss), `0` (tie).

## 1.3 A ambiguidade de `f_flip` na V2 — e a definição fixada

A V2 usa `f_flip` em dois sentidos incompatíveis:

- **Leitura F1 (o que a fórmula §5.5.2 calcula):** `f_flip = P(flip)` — a
  probabilidade de um trade mudar de desfecho. Demonstração: com
  `R ~ N(0, σ_15²)` e `Δd ~ N(0, σ_d²)` independentes, a probabilidade exata de
  virada é `P(flip) = 1/2 − arcsin(ρ)/π`, `ρ = σ_15/√(σ_15² + σ_d²)`; para
  `σ_d/σ_15` pequeno, `arcsin(ρ) ≈ π/2 − σ_d/σ_15`, logo
  `P(flip) ≈ (1/π)·σ_d/σ_15 = 0,318·σ_d/σ_15`. Por outro lado,
  `φ(0)·E|Δd|/σ_15 = 0,399·0,798·σ_d/σ_15 = 0,318·σ_d/σ_15` — a mesma
  expressão: a fórmula da V2 é a aproximação de primeira ordem de `P(flip)`.
  Valores exatos vs. aproximação (integração numérica independente):

  | `σ_15` | `σ_d` | `P(flip)` exato | Fórmula V2 (0,318·σ_d/σ_15) | Erro |
  |---:|---:|---:|---:|---:|
  | 40 | 5 | 3,96% | 3,98% | +0,02 pp |
  | 40 | 10 | **7,80%** | **7,95%** | +0,15 pp |
  | 40 | 20 | 14,76% | 15,90% | +1,14 pp |
  | 30 | 10 | 10,24% | 10,60% | +0,36 pp |
  | 60 | 10 | 5,26% | 5,30% | +0,04 pp |

  A aproximação linear da V2 é boa para `σ_d/σ_15 ≤ 0,25` (erro < 0,2 pp) e
  superestima para razões maiores. Recomenda-se a fórmula exata
  `P(flip) = 1/2 − arcsin(σ_15/√(σ_15²+σ_d²))/π` (caso gaussiano) ou a medição
  direta (§1.7).
- **Leitura F2 (o que o §5.5.3 pressupõe ao multiplicar por 0,5):** `f_flip` como
  a **massa de trades perto do strike**, isto é, `M = P(|R| < |Δd|)`. Essa massa
  vale aproximadamente `2·φ(0)·E|Δd|/σ_15 = 0,636·σ_d/σ_15` — **o dobro** de
  `P(flip)` (no exemplo-base: `M ≈ 15,9%`, não 8,0%). Sob divergência adversa,
  só metade dessa massa eram vitórias (a outra metade eram derrotas, que
  continuam derrotas) — daí o fator 0,5 **sobre a massa**.

**O erro:** a V2 calcula `f_flip` pela leitura F1 (8,0%) e aplica o fator 0,5 da
leitura F2. As duas leituras coerentes dão o **mesmo** custo adverso —
`P(flip) ≈ 7,80–7,95%` (F1, todas as viradas adversas) ou `M × 0,5 ≈ 7,95%`
(F2) — e nenhuma delas dá `3,98 pp`. O número `f_flip × 0,5 = 3,98 pp` da V2
não corresponde a nenhuma das duas definições: é a metade do valor correto no
limite adverso.

**Definição fixada neste adendo (a ser usada em toda a V2.1):**

```
f_flip  := fração de trades cujo desfecho MUDA entre referência e corretora
           (viradas adversas + viradas favoráveis, medidas por reavaliação
           pareada com os 4 preços; §1.7).
f_adv   := fração de trades com virada ADVERSA (vitória → derrota).
f_fav   := fração de trades com virada FAVORÁVEL (derrota → vitória).
f_flip  = f_adv + f_fav.   α := f_adv / f_flip  (fração adversa das viradas).
```

## 1.4 Derivação geral do custo — quando o fator 0,5 vale e quando falha

Cada virada muda o payoff em `(1+q)` por unidade de stake: vitória→derrota custa
`−(1+q)` (de `+q` para `−1`); derrota→vitória ganha `+(1+q)`. Logo, por aposta:

```
Δp_cond = −(f_adv − f_fav)                        (em fração; ×100 em pp)
ΔEV     = −(1+q) · (f_adv − f_fav)                (em stakes por aposta)
C_div   := −Δp_cond × 100 = (f_adv − f_fav) × 100 (pp de taxa de acerto)
        = f_flip × (2α − 1) × 100                  (pp)
```

com `α = f_adv/f_flip`. Condições exatas:

| Regime | Condição exata | `α` | `C_div` (f_flip = 7,95%) | `ΔEV/aposta` (q=0,80) |
|---|---|---|---|---|
| (a) Simétrico, média zero | `f_adv = f_fav` (distribuição de `Δd` simétrica e independente de `R`) | 0,50 | **0 pp em expectativa** | **0** em expectativa |
| (b) Viés adverso parcial | `E[Δd]` adverso ≠ 0 (ver tabela abaixo) | 0,50–1,00 | `f_flip·(2α−1)` | `−1,8·(f_adv−f_fav)` |
| (b) Viés adverso total | `Δd` sempre adverso (mesma distribuição de `\|Δd\|`) | 1,00 | **7,95 pp** | **−14,31%** |
| V2 (`f_flip × 0,5`) | — | **0,75 (implícito, não derivado)** | 3,98 pp | −7,16% |

**Quando o fator 0,5 é válido:** exatamente quando `α = 0,75`, isto é, quando
três em cada quatro viradas são adversas e uma é favorável. A V2 não deriva esse
`α = 0,75` de nenhuma hipótese sobre `Δd`, nem o declara: ele é o ponto médio
arbitrário entre o simétrico (`α = 0,5`, custo zero) e o totalmente adverso
(`α = 1`, custo `f_flip`). Nenhuma das duas justificativas citadas na V2 o
sustenta: "perto do strike `p ≈ 50%`" é verdade sobre a **massa** perto do strike
(leitura F2), não sobre a fração adversa das viradas. **O fator 0,5 falha sempre
que `α ≠ 0,75` — e `α` é um parâmetro empírico, não uma constante.**

**Regime (a) — simétrico, média zero: o que o fator 0,5 esconde.** O custo
esperado é zero, mas a divergência **não é gratuita**: cada virada muda o retorno
em `±(1+q)`, logo a variância por aposta cresce de `Var(r) ≈ 0,80` (em `p*`,
`q = 0,80`) para `0,80 + f_flip·(1+q)² = 0,80 + 0,26 = 1,06` — desvio-padrão
`×1,15` por aposta. Pior: as viradas são **correlacionadas entre apostas
sobrepostas** (o mesmo `Δd` afeta várias liquidações vizinhas — V2 §4.8 item 5),
de modo que a variância da **média** infla mais que o fator por aposta. No regime
simétrico a margem correta não é um custo em pp, e sim um **alargamento do IC**:
é o IC alargado que tem de passar no critério, como a própria V2 §5.5.3 reconhece
para este caso — mas a fórmula `M_total` não tem termo para ele. Ver §1.8.

**Regime (b) — viés médio adverso.** Com `Δd ~ N(μ_d, σ_d²)`, `μ_d` adverso,
`σ_d = 10 bps`, `σ_15 = 40 bps` (integração numérica da §1.2):

| Viés médio adverso `\|μ_d\|` | `f_adv` | `f_fav` | `f_flip` | `α` | `C_div` | `ΔEV/aposta` |
|---:|---:|---:|---:|---:|---:|---:|
| 0 bps | 3,90% | 3,90% | 7,80% | 0,500 | 0,00 pp | 0,00% |
| 2 bps | 4,94% | 3,01% | 7,95% | 0,622 | 1,93 pp | −3,48% |
| 5 bps | 6,77% | 1,94% | 8,71% | 0,777 | 4,83 pp | −8,69% |
| 10 bps | 10,40% | 0,82% | 11,23% | 0,927 | 9,58 pp | −17,25% |

Dois fatos: (i) um viés médio de apenas **5 bps** — metade de `σ_d` — já produz
`α = 0,777` e `C_div = 4,83 pp`, acima do valor da V2 (3,98 pp); (ii) `f_flip`
**cresce** com o viés (7,80% → 11,23%), porque o viés empurra mais trades para
perto da fronteira adversa. `σ_d` sozinho não prevê nenhum dos dois efeitos:
com `σ_d = 10 bps` fixo, `C_div` varia de 0 a 9,58 pp conforme `μ_d` vai de 0 a
10 bps. **É por isso que `σ_d` não basta.**

Limite adverso total (divergência sempre adversa, `|Δd|` half-normal com o mesmo
`σ_d`): `f_adv = 7,80%` (`σ_d = 10`), `f_fav = 0` — exatamente o `P(flip)`
simétrico, agora todo adverso. Confirmação independente da correção do §1.3:
no limite adverso, `C_div = f_flip`, não `f_flip/2`.

**Regime (c) — divergência correlacionada com volatilidade.** Seja
`σ_d = σ_d(σ_15)` e `ρ = Corr(Δd, R)`:
- Se `σ_d ∝ σ_15` (divergência escala com a volatilidade), `f_flip ≈ 0,318·σ_d/σ_15`
  fica **constante** — medir `σ_d` num mês calmo e aplicar num mês volátil
  subestima o custo se a proporcionalidade for sublinear, e o superestima se for
  supralinear. A V2 não especifica a relação; B6a deve estimar `σ_d` **por regime**
  (ctx-bin-v1) e por faixa de `σ_15`, não um único número global.
- Se `Δd` é adverso precisamente quando `|R|` é grande (seleção adversa: a
  corretora alarga o spread quando o mercado se move — V2 §3.7 R-PE-02/R-PE-03),
  então `α → 1` **e** `f_flip` cresce ao mesmo tempo: as viradas concentram-se
  nos trades que a referência ganha por pouco. O custo deixa de ser
  `f_flip·(2α−1)` com `f_flip` do modelo independente e passa a ser dominado
  pela cauda conjunta `(Δd, R)` — que só a medição pareada (§1.7) captura.
- Consequência prática: `f_flip` medido em mês calmo **não** é limite superior
  para mês volátil. O critério deve usar o limite superior do IC de `C_div` por
  regime, não um valor global.

## 1.5 Exemplos numéricos (base V2: `σ_d = 10 bps`, `σ_15 = 40 bps`, `q = 0,80`)

| Cenário | `f_flip` | `α` | `C_div` (pp) | `ΔEV/aposta` | `M_total` | Limiar `IC_inf(p_cond)` |
|---|---|---|---|---|---|---|
| V2 (fórmula `f_flip × 0,5`) | 7,95% | 0,75 implícito | 3,98 | −7,16% | 10,3 pp | 65,9% |
| Simétrico (a) | 7,80% | 0,50 | 0,00 (IC alarga ×1,15) | 0,00% | 2 + 0 + 3,3 + 1,0 = 6,3 pp* | 61,9%* |
| Viés 5 bps (b) | 8,71% | 0,777 | 4,83 | −8,69% | 11,1 pp | 66,7% |
| Viés 10 bps (b) | 11,23% | 0,927 | 9,58 | −17,25% | 15,9 pp | 71,5% |
| **Adverso total (b, limite)** | **7,80%** | **1,00** | **7,95** | **−14,31%** | **14,25 pp** | **69,8%** |
| `σ_d = 5 bps`, adverso total | 3,96% | 1,00 | 3,96 | −7,13% | 10,3 pp | 65,9% |
| `σ_d = 20 bps`, adverso total | 14,76% | 1,00 | 14,76 | −26,57% | 21,1 pp | 76,7% |

\* No regime simétrico o termo de divergência em `M_total` é zero em expectativa,
mas o IC alarga (SD ×1,15 por aposta, mais a correlação entre viradas) — o limiar
de 61,9% é válido só se o IC usado já for o IC alargado; ver §1.8.

Leitura: no exemplo-base da V2, a diferença entre o custo sob o fator 0,5 e sob
viés adverso total é de **3,97 pp de taxa de acerto e 7,15 pp de EV por aposta**
(3,98 pp / −7,16% vs. 7,95 pp / −14,31%). Um candidato com `IC_inf(p_cond) = 67%`
passaria no limiar da V2 (65,9%) e **reprovaria** no limiar corrigido (69,8%).
Com `σ_d = 20 bps` o limiar corrigido chega a 76,7% — acima de qualquer taxa de
acerto realista para payout 80%.

## 1.6 Impacto por direção (CALL e PUT separadamente)

A divergência adversa **não** tem o mesmo sinal para CALL e PUT: `d_ent > 0`
(strike efetivo acima da referência) é adversa ao CALL e favorável ao PUT;
`d_liq > 0` (corretora liquida abaixo da referência) é adversa ao CALL e
favorável ao PUT. Por isso o impacto deve ser calculado por direção, com os
quatro preços:

```
CALL: WIN_op ⟺ P4 > P2 ⟺ R − (d_ent + d_liq)·P1 > 0 (1ª ordem)
PUT:  WIN_op ⟺ P4 < P2 ⟺ R + (d_ent + d_liq)·P1 < 0 (1ª ordem)
```

Ou seja, definindo `A = d_ent + d_liq` (em bps, com sinal):

- CALL vira (vitória→derrota) quando `0 < R < A` (para `A > 0`);
- PUT vira (vitória→derrota) quando `A < R < 0` (para `A < 0`).

O impacto difere por direção por três mecanismos, todos mensuráveis:

1. **Viés sistemático da corretora num sentido.** O preço OTC da corretora não é
   a referência mais ruído simétrico: o strike oferecido tende a ser **pior que a
   referência nas duas direções ao mesmo tempo** (a corretora vende a opção com
   strike deslocado contra o apostador — CALL com strike acima, PUT com strike
   abaixo — e liquida deslocado a favor dela). Nesse caso `E[A]` é adverso para
   CALL **e** `E[−A]` é adverso para PUT: `α_CALL > 0,5` **e** `α_PUT > 0,5`
   simultaneamente. Um único `Δd` com sinal não captura isso: é preciso medir
   `μ_d^CALL = E[d_ent + d_liq | CALL]` e `μ_d^PUT = E[−(d_ent + d_liq) | PUT]`
   separadamente. A V2 §5.5 não distingue as direções — o `C_div` único esconde
   um possível `C_div^PUT ≫ C_div^CALL` (ou o inverso).
2. **Arredondamento de grade (V2 §3.7 R-PE-07).** Se a corretora arredonda o
   strike para uma grade (ex.: passos de preço fixos), o arredondamento é
   determinístico dado `P1`: para CALL, arredondar para cima é adverso; para
   PUT, para baixo. Se a grade arredonda o strike **para longe do apostador**
   nas duas direções, há um viés adverso médio de meia casa de grade em cada
   direção — invisível em `σ_d` (que mede dispersão, não o deslocamento médio
   da grade). Se arredonda para o valor mais próximo, o efeito é simétrico em
   média (`α = 0,5`) mas com cauda discreta: `Δd` concentra-se em múltiplos da
   casa — e a fórmula gaussiana de `f_flip` deixa de valer.
3. **Assimetria de liquidação.** O preço de liquidação `P4` pode ser o último
   tick, o close do candle próprio da corretora ou uma média (V2 §3.4.2); a regra
   pode favorecer sistematicamente um lado (ex.: liquidação pelo lado da oferta
   que beneficia a corretora). Novamente: medir `f_adv`/`f_fav` por direção.

Exemplo espelhado (V2 §3.1.4, CALL: `P1 = 100.000`, `P2 = 100.050`,
`P3 = 100.120`, `P4 = 100.040` — referência WIN por 12 bps, corretora LOSS por
divergência total 13 bps): o PUT simétrico com os mesmos preços
(`P1 = 100.000`, `P3 = 99.880`, referência WIN por 12 bps) vira LOSS se
`P2 = 99.950` e `P4 = 99.960` (divergência adversa ao PUT de 13 bps) — os
números são espelhados, mas **nada garante que a corretora real aplique a mesma
divergência nos dois sentidos**: o `d_ent` medido para CALL e para PUT são
amostras diferentes, possivelmente com médias de sinais opostos. B6a deve
reportar `f_flip`, `α` e `C_div` **por direção** (e por ativo, expiração e
sessão), nunca só o agregado.

## 1.7 Como obter o custo operacional por operação e seu IC (B6a/B6b)

**Princípio: medir viradas, não `σ_d`.** O custo operacional é uma função das
viradas observadas; `σ_d` é no máximo um diagnóstico auxiliar.

**Estimador primário (reavaliação pareada, B6b-2).** Sobre as mesmas decisões do
forward, com os 4 preços registrados (V2 §3.5):

```
para cada decisão i:  win_ref(i)  = 1{P3_i > P1_i}   (CALL; espelhar p/ PUT)
                      win_op(i)   = 1{P4_i > P2_i}
                      f_adv = mean(win_ref=1, win_op=0)
                      f_fav = mean(win_ref=0, win_op=1)
                      f_flip = f_adv + f_fav
                      C_div_hat = (f_adv − f_fav) × 100   [pp]
                      EV_op − EV_ref = −(1+q̄)·(f_adv − f_fav)  (q fixo; com q
                          variável, usar r_i por aposta, V2 §4.6.1)
```

Reportar por direção (CALL/PUT), ativo, expiração, sessão e regime (ctx-bin-v1),
com `n` e `n_efetivo` (§2 do adendo) ao lado.

**Intervalo de confiança.** As viradas são **correlacionadas** entre apostas
sobrepostas (mesmo `Δd`, mesmo movimento) — o IC binomial/Wilson sobre `n` bruto
é inválido aqui pelo mesmo motivo do §2 do adendo. Usar **bootstrap por blocos
de tempo de entrada** (o método que passar no estudo de cobertura do §4 do
adendo; semana como ponto de partida, nunca mês com < 30 blocos — V2 §4.2.1 C2)
sobre o vetor de indicadores de virada, ou equivalentemente sobre
`Δr_i = r_op,i − r_ref,i`. Exigir o IC de `C_div` (limite superior do IC 95%),
não a estimativa pontual — como a V2 §5.4.1 (C-OP4) já exige para os termos de
`M_total`. **Sem IC por blocos, `C_div` não entra em `M_total`.**

**O que medir em B6a/B6b (além de V2 §5.4.2):**
(i) `Δd_i = d_liq,i − d_ent,i` por trade, com timestamps dos 4 preços;
(ii) `μ_d = E[Δd]` por direção (o viés — ver §1.4);
(iii) `f_adv`, `f_fav`, `f_flip`, `α` por direção/ativo/expiração/sessão/regime;
(iv) quantis de `|Δd|` (p50/p95/p99) e `P(flip | |R| < 20 bps)` — a densidade
perto do strike (V2 §3.1.4) é o que decide quantos trades estão em risco;
(v) `σ_d` **por regime e por faixa de `σ_15`**, com a correlação `Corr(Δd, R)` e
`Corr(|Δd|, σ_15)` reportadas — não um único `σ_d` global;
(vi) latência realizada e payout realizado por aposta (para `C_lat`, `C_payout`);
(vii) a regra de arredondamento de grade observada (casa de grade, direção do
arredondamento do strike).

**O que `σ_d` captura e o que não captura:**

| `σ_d` captura | `σ_d` NÃO captura |
|---|---|
| Dispersão da variação da divergência entre entrada e expiração | O viés médio `μ_d` (o termo que mais pesa em `C_div` — §1.4) |
| Ordem de grandeza de `f_flip` sob simetria e gaussianidade | Assimetria por direção (`α_CALL ≠ α_PUT`) |
| Entrada para a fórmula de `f_flip` (§5.5.2) | Caudas (`p95/p99` de `\|Δd\|`) — e são as caudas que viram os trades perto do strike |
| — | Correlação com volatilidade e com `R` (regime (c)) |
| — | Arredondamento de grade (efeito discreto, não gaussiano) |
| — | Instabilidade temporal (divergência de 10 bps neste mês, 25 bps no próximo — V2 §5.6 item 4) |

**Regra:** `σ_d` é diagnóstico de B6a; `C_div` é estimado por viradas medidas
com IC por blocos. Nenhum veredito usa `σ_d` como substituto de `C_div`.

## 1.8 Decisão recomendada e alterações na V2

**Decisão recomendada em uma frase:** Substituir `C_div = f_flip × 0,5` por
`C_div = f_flip × (2α − 1)`, com `α = f_adv/f_flip` medido por direção a partir
de viradas observadas (reavaliação pareada com os 4 preços) e com IC por blocos,
usando o limite superior do IC como termo da margem — e, até `α` ser medido,
usar o limite adverso `α = 1` (`C_div = f_flip`).

**Alterações necessárias na especificação V2:**

1. **V2 §5.5.2:** fixar a definição de `f_flip` como `P(flip)` (fração de trades
   que viram), declarar a ambiguidade atual (fórmula calcula `P(flip)`, texto
   trata como massa perto do strike) e adotar a fórmula exata
   `P(flip) = 1/2 − arcsin(σ_15/√(σ_15²+σ_d²))/π` no caso gaussiano, com a
   aproximação `0,318·σ_d/σ_15` válida só para `σ_d/σ_15 ≤ 0,25`.
2. **V2 §5.5.3:** substituir `C_div ≈ f_flip × 0,5` por
   `C_div = (f_adv − f_fav) × 100 = f_flip × (2α − 1) × 100`, com `α` medido;
   reescrever a tabela de custos com os três regimes (simétrico / viés / adverso
   total) e com os valores corrigidos do §1.5 (exemplo-base: 7,95 pp, não 3,98 pp).
3. **`M_total`:** passa a ser `M_total = 2 pp + C_div + C_payout + C_lat` com
   `C_div` corrigido; exemplo-base: `2 + 7,95 + 3,3 + 1,0 = 14,25 pp`, limiar
   `IC_inf(p_cond) > 55,6% + 14,25 pp = 69,8%` (era 65,9%). Acrescentar termo
   de alargamento de IC para o regime simétrico (§1.4): no regime simétrico a
   divergência não entra como custo em pp, e sim como variância — o critério
   deve exigir o IC **alargado** (bootstrap por blocos sobre os retornos
   operacionais), não o IC de referência.
4. **C-OP1 (§5.4.1):** a justificativa (precisão de `f_flip`) passa a usar
   `n_efetivo` e IC por blocos (ver §2 do adendo); a medição de `f_flip` passa a
   ser por direção e por regime.
5. **C-OP3/C-OP4:** `C_div` em C-OP4 passa a ser o limite superior do IC 95% de
   `(f_adv − f_fav)` medido por reavaliação pareada (não a estimativa pontual de
   `σ_d`); C-OP3 (EV operacional) já contém as viradas — ver §5 do adendo sobre
   a articulação entre os dois critérios.
6. **V2 §5.4.2 (B6a):** acrescentar à lista de medições os itens (i)–(vii) do
   §1.7, com `μ_d`, `α` e quantis de `|Δd|` por direção.
7. **Correção de referência:** a justificativa de C-OP4 cita "§5.5.4", que não
   existe (§5.5 tem 5.5.1–5.5.3); corrigir para §5.5.3.

**Números mais importantes (derivados/calculados aqui):** `P(flip)` exato no
exemplo-base 7,80% (fórmula V2: 7,95%); `C_div` corrigido no limite adverso
**7,95 pp** (V2: 3,98 pp) com `ΔEV = −14,31%/aposta` (V2: −7,16%); viés médio
adverso de 5 bps → `α = 0,777`, `C_div = 4,83 pp`; `M_total` corrigido **14,25 pp**,
limiar **69,8%**; regime simétrico: variância por aposta ×1,32 (SD ×1,15).
