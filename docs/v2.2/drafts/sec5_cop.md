# V2.2 — Especialista 4: coerência da divisão C-OP3/C-OP4 com a decisão sobre `C_lat`

**Documento:** `docs/v2.2/drafts/sec5_cop.md` — rascunho, **não commitado**.
**Data:** 09/12/2026. **Status: B0 continua NÃO AUTORIZADA.**
**Natureza:** trabalho exclusivamente documental e de álgebra. Nenhuma implementação no
sistema, nenhuma alteração de código, banco, configurações, testes ou documentos
existentes, nenhum commit, nenhum acesso ao holdout (`storage/history_4y/`).
**Objeto:** verificar a coerência da divisão C-OP3/C-OP4 com a decisão do Atlas
(repassada por Kauã em 09/12/2026): **C-OP4 usará `C_lat` EXCLUSIVAMENTE como estresse
`t+1`; C-OP3 já contém a latência realizada.**
**Base:** V2.1 (`docs/PROPOSTA_ORION_OPCOES_BINARIAS_V2.1.md`, em especial §1 e §5),
V2 (`docs/PROPOSTA_ORION_OPCOES_BINARIAS_V2.md`, §3.1, §3.2.3–§3.2.4, §3.6, §5.4.1,
§5.5). HEAD 104bc33.
**Verificação numérica:** `docs/v2.2/scripts/calc_lat_stress.py` (somente stdlib),
log `docs/v2.2/logs/calc_lat_stress.log`, CSV `docs/v2.2/results/calc_lat_stress.csv`.
Nenhum dado real de corretora; as probabilidades de virada da §2.6 são cálculo
analítico sob o modelo-base da V2.1 §2 (passeio aleatório gaussiano, drift zero),
não medição.

**Veredito em uma frase (desenvolvido no documento):** a decisão é coerente como
regra — o estresse `t+1` é uma quantidade prospectiva distinta do custo realizado,
medida contra outra baseline — mas a justificativa "evitar dupla contagem" não se
sustenta como stated: a leitura realizada também seria coerente (tradução, como o
`C_div`), de modo que a decisão é uma escolha de rigor e de semântica, não a
correção de um erro aritmético; e ela deixa dois pontos por fixar (o estresse tem
de ser recalculado em B6b sobre as decisões do forward, não herdado de B3, e o
`M_total` passa a ser heterogêneo — termos realizados + estresse — o que exige
reescrever sua descrição).

---

## 0. Convenção de leitura

"Executado" = produzido pelo script desta missão (seed/comando/CSV citados).
"Analítico" = derivado por álgebra neste rascunho, com fórmula e valores
mostrados. "Reportado" = herdado da V2/V2.1 sem reexecução. Nada reportado é
apresentado como reproduzido. Notação herdada da V2.1 §0.4: `p_cond`, `p_all`,
`e`, `q`, `p*(q) = 1/(1+q)`, `M_total`, `n_efetivo`, `IC_inf`/`IC_sup`, pp =
pontos percentuais de taxa de acerto. Quatro preços (V2 §3.1.2): P1 referência
na entrada, P2 corretora na entrada (strike efetivo), P3 referência na
expiração, P4 corretora na liquidação.

---

## 1. Definições (fixadas antes da álgebra)

Seja `i` uma decisão do forward, tomada em `t_i` (sinal da vela `i`), expiração
`D` minutos (hipótese principal: 15 min; V2 §3.2.3: o atraso relativo é
`1/D`). Para CALL (PUT espelhado):

- `win_ref_i = 1{P3_i > P1_i}`; `p_ref = mean(win_ref_i)`.
- `λ_i ≥ 0` = latência realizada da decisão `i`: `t_entrada,i = t_decisão,i + λ_i`
  (V2 §3.1.2). `P2_i` é o preço de corretora observado em `t_entrada,i`;
  `P4_i` é o preço de corretora na liquidação, com a expiração contada a partir
  de `t_entrada,i` (V2 §3.2.4: `t_exp = t_entrada + D`).
- `P2_i^0` = preço de corretora no instante da decisão (`λ = 0`) — **só existe
  se B6b registrar a cotação da corretora em `t_decisão`, além do strike
  executado `P2_i`** (ver §2.5). `P4_i^0` análogo.
- `win_op_i^0 = 1{P4_i^0 > P2_i^0}` (operacional sem latência); `p_op^0`.
- `win_op_i = 1{P4_i > P2_i}` (operacional com latência realizada); `p_op`.
- `q_i` = payout realizado da aposta `i`; `q_nominal` = payout de referência;
  `q_p10` = percentil 10 do payout observado.
- `r_i^op = +q_i` (vitória), `−1` (derrota), `0` (empate);
  `EV_op = (1/n)·Σ r_i^op`. `EV_ref` análogo com P1/P3 e `q_nominal`.

Custos de latência — duas quantidades diferentes, a não confundir:

| Quantidade | Definição | Natureza | Baseline |
|---|---|---|---|
| `C_lat^real` (latência realizada) | `(p_op^0 − p_op) × 100` [pp] | Medida, observada | Preços de corretora, `λ = 0` vs `λ` realizado |
| `C_lat^{t+1}` (estresse `t+1`) | `(p_ref − p_{t+1}) × 100` [pp], onde `p_{t+1}` é a taxa de acerto com cada entrada deslocada de +1 vela M1 em **modo-referência** (V2 §3.2.3) | Contrafactual, prospectiva | Preços de referência, atraso 0 vs 1 vela |

E o termo de divergência medido pela reavaliação pareada da V2.1 §1.7:

- `C_div^medido = (p_ref − p_op) × 100` — reavaliação pareada com os 4 preços
  **observados**, isto é, com `P2` no instante realizado `t+λ`. Ver §2.5: ele
  **não separa** divergência de latência.

A decisão do Atlas, em notação fixada: **`C_lat := C_lat^{t+1}` em C-OP4, e
somente ele; `C_lat^real` não entra em `M_total`.**

---

## 2. Demonstração algébrica

### 2.1 Decomposição da EV operacional (onde cada custo entra)

Em dois passos, sem empates (`p_cond`; com empates, usar `p_cond` e tratar
`r_i = 0` à parte — V2.1 §5.1 ambiguidade (ii)):

**Passo 1 — efeito payout.** Seja `EV_op^{q_nom}` a EV operacional com payout
`q_nominal` em todas as apostas:
`EV_op − EV_op^{q_nom} = mean[(q_i − q_nominal)·win_op_i]` — o efeito do payout
realizado, por aposta. Negativo quando o payout realizado cai abaixo do nominal
nas vitórias.

**Passo 2 — efeito taxa de acerto.**
`EV_op^{q_nom} − EV_ref = (1 + q_nominal)·(p_op − p_ref)` — cada ponto
percentual de taxa de acerto vale `(1+q)` de EV por aposta (a vitória vale
`+q`, a derrota `−1`; virar um desfecho muda o payoff em `1+q`).

**Passo 3 — decomposição da taxa de acerto.**
`p_ref − p_op = (p_ref − p_op^0) + (p_op^0 − p_op) = C_div^{λ=0}/100 + C_lat^real/100`,
onde `C_div^{λ=0} = (p_ref − p_op^0) × 100` é o custo de divergência a
latência zero. Logo:

> `EV_op − EV_ref = mean[(q_i − q_nom)·win_op_i] − (1+q_nom)·(C_div^{λ=0} + C_lat^real)/100`

**Conclusão do §2.1:** a latência realizada está dentro de `EV_op` por dois
canais — (i) o strike `P2` é observado em `t+λ`, de modo que o movimento de
preço durante `λ` já está incorporado ao desfecho `win_op_i`; (ii) as decisões
perdidas por latência saem da amostra (o que é seleção, não custo — ver C-OP6,
§2.7). Em unidades de EV, 1 pp de `C_lat^real` custa `(1+q)/100` por aposta
(1,8%/aposta a `q = 0,80`).

### 2.2 A latência realizada já está em C-OP3 — demonstração

C-OP3 (3a) exige `IC_inf(EV_op) > 0`, com `EV_op` calculado com os 4 preços
observados e `q_i` realizado (V2 §5.4.1). Pela decomposição do §2.1, `EV_op`
contém `C_lat^real` (via `p_op`) e o efeito do payout realizado (via `q_i`).
Não há nenhum termo de latência somado a `EV_op`: a perna (3a) usa `EV_op`
"tal como medida, sem penalização adicional" (V2.1 §5.3, Demonstração 1). A
latência realizada, portanto, **morde uma vez** — dentro da estatística
testada — e não como margem sobre ela. O mesmo vale para a divergência
realizada e para o payout realizado: os três custos medidos estão dentro de
`EV_op`.

### 2.3 Teorema da tradução — a leitura realizada NÃO seria dupla contagem

Este é o ponto em que a demonstração diverge da formulação da tarefa, e ele
precisa ser registrado com a álgebra completa, porque decide o que a decisão
do Atlas realmente faz.

C-OP4 testa outra estatística: `IC_inf(p_ref) > p*(q_nominal) + M_total`.
`p_ref` **não contém** nenhum dos custos — nem divergência, nem payout, nem
latência. Cada termo de `M_total` é, portanto, uma **tradução**: ele converte
o limiar sobre a estatística de referência num limiar sobre a estatística
operacional. Demonstração (primeira ordem, `p_cond`, sem empates):

> `p_ref = p_op + (C_div^{λ=0} + C_lat^real)/100` (do §2.1, passo 3).
> C-OP4 com a leitura realizada (`C_lat = C_lat^real`,
> `C_div = C_div^{λ=0}`, `C_payout = p*(q_p10) − p*(q_nominal)`) é:
> `p_op + (C_div^{λ=0} + C_lat^real)/100 > p*(q_nominal) + 2pp + C_div^{λ=0} + C_payout + C_lat^real`
> ⟺ **`p_op > p*(q_p10) + 2 pp`**.

Os termos realizados **cancelam exatamente**: na leitura realizada, C-OP4
equivale a exigir, sobre a taxa de acerto operacional, o breakeven do pior
decil de payout mais os 2 pp residuais — e nada mais. A latência realizada
não morde duas vezes: ela morde uma vez, dentro de `EV_op` (C-OP3), e em
C-OP4 ela aparece apenas como a tradução que leva `p_ref` a `p_op`. O mesmo
argumento vale para `C_div` — e é por isso que a V2.1 §1.8 item 5 põe o
`C_div` **realizado e medido** (limite superior do IC de `f_adv − f_fav`) em
`M_total` sem que isso seja dupla contagem. **A leitura realizada de `C_lat`
seria coerente pelo mesmo motivo; a decisão do Atlas não corrige um erro
aritmético — ela troca uma tradução por um estresse.** (Ver §3.3.)

Corolário: a conjunção C-OP3 (3a) ∧ C-OP4 (leitura realizada) equivale
aproximadamente a `p_op > max(p*(q̄), p*(q_p10) + 2pp)`, onde `q̄` é o payout
médio realizado — dois limiares diferentes sobre a mesma estatística
operacional, um pelo payout médio, outro pelo pior decil mais resíduo. Não há
soma dupla de um mesmo custo numa mesma estatística (V2.1 §5.3, Dem. 1).

### 2.4 O estresse `t+1` é outra quantidade — demonstração

`C_lat^{t+1}` difere de `C_lat^real` em **dois** aspectos independentes, não só
na magnitude:

**(a) Baseline diferente.** `C_lat^real` é medido contra a baseline
"corretora a `λ = 0`" (`p_op^0`); `C_lat^{t+1}` é medido contra a baseline
"referência sem atraso" (`p_ref`), em modo-referência, sem nenhum preço de
corretora. A diferença entre as duas baselines é a interação
divergência×latência: o custo de atrasar a entrada depende do nível de
divergência no instante atrasado, e o estresse em modo-referência exclui essa
interação por construção. Escrevendo `C_lat^{ref}(δ)` para o custo de um atraso
`δ` em modo-referência e `C_lat^{real}(δ)` para o mesmo atraso sobre preços de
corretora: `C_lat^{real}(δ) = C_lat^{ref}(δ) + I(δ)`, onde `I(δ)` é a interação
(ordem de grandeza: o deslocamento da divergência durante `δ`). O estresse
`t+1` estima `C_lat^{ref}(60s)`; o custo realizado é `C_lat^{real}(λ)` com
`λ` em segundos. **Nenhuma das duas quantidades estima a outra** — nem em
expectativa, nem como limite superior.

**(b) Objeto diferente.** `C_lat^real` é uma medição sobre o que aconteceu
(`λ_i` observados, decisões perdidas excluídas, C-OP6 como licença). O
estresse `t+1` é um contrafactual sobre o que aconteceria: ele reexecuta
**todas** as decisões com atraso de 1 vela — inclusive as que, na realidade,
teriam sido perdidas por latência — e mede a fragilidade da vantagem ao
atraso. Ele mede, ao mesmo tempo, fragilidade do pipeline **e** concentração
temporal do edge do sinal (quanto do edge vive no primeiro minuto — ver §4(a)).

**Conclusão do §2.4:** somar `C_lat^{t+1}` a `M_total` não duplica C-OP3,
porque `C_lat^{t+1}` não está em `EV_op`: `EV_op` contém o atraso realizado
de segundos, não o contrafactual de 60 s em modo-referência. E somar
`C_lat^real` a `M_total` **também** não duplicaria C-OP3 (§2.3). A decisão do
Atlas é coerente — mas o que a torna coerente é a **diferença de objeto e de
baseline**, não a evitação de uma dupla contagem que, na leitura realizada,
não existiria.

### 2.5 O `C_div` medido já absorve a latência realizada — a armadilha real

A reavaliação pareada da V2.1 §1.7 mede `C_div^medido = (p_ref − p_op) × 100`
com `P2` observado no instante realizado `t+λ`. Pela decomposição do §2.1:

> `C_div^medido = C_div^{λ=0} + C_lat^real` (exato, sem termo de interação
> separado — a interação está absorvida na definição de `C_lat^real` contra a
> baseline corretora).

Consequências:

1. **Sem `P2^0`, divergência e latência realizada não são separáveis.**
   Atribuir `C_div^{λ=0}` e `C_lat^real` separadamente exige que B6b registre
   a cotação da corretora no instante da decisão (`P2^0`), além do strike
   executado (`P2`). Se B6b registrar só o strike executado, o único número
   mensurável é o combinado `C_div^medido`.
2. **A armadilha de dupla contagem que realmente existe é esta:** somar um
   `C_lat^real` medido separadamente a um `C_div^medido` que já o contém
   contaria a latência realizada duas vezes em `M_total`. A decisão do Atlas
   **evita elegantemente essa armadilha**: o estresse `t+1` é medido em
   modo-referência, sem nenhum preço de corretora, logo não pode se sobrepor
   a `C_div^medido`. Este é um argumento genuíno a favor da decisão — e o
   único, nesta seção, que usa a palavra "dupla contagem" com precisão.
3. Com o `C_div^medido` (combinado) em `M_total` e `C_lat = C_lat^{t+1}`, a
   equivalência do §2.3 fica: C-OP4 ⟺
   **`IC_inf(p_op) > p*(q_p10) + 2 pp + C_lat^{t+1}`** (primeira ordem; a
   versão rigorosa usa os ICs, não as estimativas pontuais — ver §5).
   Isto é: **todo o estresse `t+1` é margem adicional sobre a taxa de
   acerto operacional**, além do pior decil de payout e dos 2 pp. A decisão
   do Atlas torna C-OP4 mais exigente que a leitura realizada pelo valor
   integral do estresse — não pela diferença (estresse − realizada).

### 2.6 Ordem de grandeza do estresse (analítico, modelo-base)

Sob o modelo-base da V2.1 §2 (passeio aleatório gaussiano, drift zero), as
janelas `S_t` e `S_{t+δ}` têm correlação `ρ = (D−δ)/D`, e a probabilidade de
o desfecho virar é `P(flip) = arccos(ρ)/π` (mesma identidade da V2.1 §2.1).
Executado no script desta missão (CSV `calc_lat_stress.csv`, tabela A):

| Atraso `δ` | D = 5 min | D = 10 min | D = 15 min |
|---|---:|---:|---:|
| 5 s (p95-alvo de C-OP6) | 5,82% | 4,11% | **3,36%** |
| 15 s | 10,11% | 7,13% | 5,82% |
| 30 s | 14,36% | 10,11% | 8,24% |
| 60 s = estresse `t+1` | 20,48% | 14,36% | **11,69%** |

Leitura: a 15 min, o estresse `t+1` vira ~11,7% dos desfechos, contra ~3,4%
de uma latência realizada de 5 s — ~3,5× mais viradas em número, antes de
qualquer seleção adversa. Mas virada não é custo: sob o nulo (sem edge), as
viradas são simétricas e `E[C_lat^{t+1}] = 0`. O custo é
`C_lat^{t+1} = f_flip^{t+1}·(2α_{t+1} − 1)`, com `α_{t+1}` a fração adversa
das viradas — a mesma estrutura do `C_div` corrigido (V2.1 §1.4). Sob seleção
adversa (V2 §3.2.3, R-PE-03: o minuto de atraso é o minuto em que o preço se
moveu na direção do sinal), `α_{t+1} > 0,5`. Limite de referência: se o atraso
destruísse **todo** o edge sem invertê-lo, `p_{t+1} = 50%` e
`C_lat^{t+1} = p_ref − 50%` (ex.: `p_ref = 58%` → 8 pp); com inversão adversa,
pode exceder esse valor. A curva `C_lat(δ)` — quanto do edge morre com cada
`δ` — é desconhecida sem medição: **não se pode inferir o custo realizado a
partir do estresse, nem o estresse a partir do custo realizado.**

### 2.7 C-OP6 não se sobrepõe a nenhum dos dois

C-OP6 (V2 §5.4.1) exige latência p95 dentro da janela pré-registrada (5 s),
fração de decisões perdidas < 5% e teste de viés (perdidas não correlacionadas
com volatilidade realizada). Ele não é um custo e não entra em `M_total`: é a
**licença** de C-OP3 — sem o teste de viés, `EV_op` é calculada sobre amostra
selecionada (V2.1 §5.4). A decisão sobre `C_lat` não altera C-OP6: o estresse
`t+1` não captura seleção (ele reexecuta todas as decisões, §2.4(b)), e a
latência realizada não captura fragilidade a atrasos futuros. Os três objetos
— custo realizado (em `EV_op`), estresse (em `M_total`), qualidade/seleção
(C-OP6) — são disjuntos. Nenhum deles substitui outro.

### 2.8 Síntese da demonstração

| Afirmação | Status |
|---|---|
| Latência realizada está dentro de `EV_op` (C-OP3), via `P2` em `t+λ` e `q_i` | **Demonstrado** (§2.1–§2.2) |
| Somar `C_lat^real` a `M_total` seria dupla contagem | **Falso** — seria tradução; os termos cancelam (§2.3). A formulação da tarefa neste ponto não se sustenta |
| Somar `C_lat^{t+1}` a `M_total` duplica C-OP3 | **Falso** — objeto e baseline diferentes (§2.4) |
| `C_lat^{t+1}` é margem adicional integral sobre `p_op` (além de `q_p10` + 2 pp) | **Demonstrado** (§2.5, equivalência) |
| A decisão do Atlas é coerente como regra | **Sim**, com as correções das §3.3 e §5 (escopo do estresse; heterogeneidade de `M_total`) |
| Somar `C_lat^real` a um `C_div^medido` que já o contém seria dupla contagem | **Verdadeiro** — a armadilha real (§2.5); a decisão a evita |

---

## 3. Verificação contra a V2.1 §5

### 3.1 O que muda

| Item da V2.1 §5 | Efeito da decisão do Atlas |
|---|---|
| §5.5 item 2: `C_lat` = "[uma só leitura, a fixar por Kauã/Atlas: (i) latência real medida OU (ii) estresse `t+1`]" | **Resolvido: (ii).** O colchete fecha-se. A redação proposta está na §5 deste rascunho. |
| §5.3 Demonstração 5 ("dupla imposição potencial, não demonstrada") | **Resolvida.** A ambiguidade "sensibilidade `t+1` (B3) **ou** latência real (B6b)" da V2 §5.5.3 desaparece: é só a primeira, e a §2.4 demonstra que ela não duplica C-OP3. |
| V2 §5.5.3, linha de `C_lat`: "queda medida de `p_cond` na sensibilidade `t+1` (B3) ou na latência real medida (B6b)" | **Muda o texto, não o número ilustrativo.** O "1 pp" do exemplo continua válido como valor ilustrativo do estresse — mas agora é explicitamente o estresse, não "ou" um ou outro. |
| Descrição de `M_total` como "cada termo medido" (V2 §5.4.1, V2.1 §1.8 item 3) | **Muda a semântica.** `M_total` passa a ser heterogêneo: `C_div` e `C_payout` são traduções de custos realizados medidos; `C_lat` é um estresse prospectivo. A descrição tem de dizer isso (§5). |
| Atribuição do estresse a B3 (V2 §5.5.3) | **Muda o escopo** — ver §3.3, correção C1: o estresse que entra em C-OP4 tem de ser recalculado em B6b sobre as decisões do forward. O valor de B3 vira diagnóstico. |

### 3.2 O que NÃO muda

| Item da V2.1 §5 | Efeito |
|---|---|
| Dupla imposição de `q_p10` e dos 2 pp (Dem. 2) e perna (3b) como sensibilidade, não gate (D5 item 1) | **Nada muda.** A dupla imposição é entre (3b) e C-OP4; `C_lat` não participa dela. Com (3b) como sensibilidade, ela continua resolvida exatamente como a V2.1 a resolveu. |
| Demonstração 3 (perna (3b) veta EV de +2,6%/aposta) e Demonstração 4 (exemplo completo) | **Aritmética inalterada.** Demo 3 não usa `C_lat`. Demo 4 usa `C_lat = 1,0 pp` — agora lido como estresse; `M_total = 2 + 7,95 + 3,27 + 1,00 = 14,22 pp`, limiar 69,78% (a V2.1 registra 69,81% com `C_payout = 3,30` arredondado — diferença de 0,03 pp, DV-A2; verificado no script, tabela D). Nova leitura da Demo 4 pela equivalência do §2.5: C-OP4 ⟺ `p_op > 58,82% + 2 pp + 1,00 pp = 61,82%`; o candidato (`p_op = 58%`) falha por 3,82 pp. |
| `C_div` corrigido (§1): `f_flip·(2α−1)`, limite superior do IC | **Nada muda.** Inclusive: é o `C_div^medido` (combinado, §2.5) que entra em `M_total`. |
| `C_payout = p*(q_p10) − p*(q_nominal)` | **Nada muda** (verificado: `58,8235% − 55,5556% = 3,27 pp`). |
| C-OP6, C-OP7, C-OP8, C-OP9 (§5.4) | **Nada muda** (ver §2.7 para C-OP6). |
| Hierarquia declarada ("o teste primário é o EV") | **Nada muda — e continua invertida na prática** (V2.1 §5.3, Dem. 4): quem decide o veredito operacional é o máximo entre os limiares de C-OP4 e da sensibilidade (3b); C-OP3 (3a) raramente é o binding. A decisão sobre `C_lat` não altera isso; se alguma coisa, agrava-o, porque o estresse é margem adicional (§2.5). |

### 3.3 Correções à decisão, tal como enunciada (não à sua coerência)

A decisão é coerente como regra, mas o enunciado repassado deixa dois pontos
por fixar — e a justificativa implícita ("evitar dupla contagem") é imprecisa.
Correções propostas (a incorporar ao texto normativo da §5):

**C1 — Escopo/período do estresse (lacuna real).** A V2 §5.5.3 atribui a
sensibilidade `t+1` a **B3** (desenvolvimento). C-OP4 é um critério de **B6b**
(forward). Se o `C_lat` de C-OP4 for o valor de B3, `M_total` mistura
períodos — o que contradiz C-OP2 (a observação deve se sobrepor aos meses do
forward) e a própria lógica de C-OP4 (margem sobre o `p_ref` do forward).
**Correção:** `C_lat^{t+1}` entra em C-OP4 calculado em B6b, sobre as mesmas
decisões e o mesmo período do `p_ref` de C-OP4, em modo-referência; o valor de
B3 é diagnóstico e alerta precoce, nunca termo de `M_total`.

**C2 — Justificativa correta.** Não escrever que a leitura realizada "seria
dupla contagem" — a §2.3 demonstra que não seria. A justificativa correta é:
(i) o estresse é uma quantidade prospectiva distinta, que mede fragilidade a
atrasos piores que os observados e concentração temporal do edge (§2.4, §4(a));
(ii) ele é mensurável sem sobreposição com `C_div^medido`, porque não usa
preços de corretora (§2.5); (iii) ele torna C-OP4 mais exigente pelo valor
integral do estresse (§2.5). Escrever a decisão com essa justificativa evita
que um leitor futuro "corrija" a leitura realizada de volta com base num
argumento falso.

**C3 — Heterogeneidade de `M_total`.** Reescrever a descrição de `M_total`
em V2 §5.4.1 e §5.5.3: não "cada termo medido", e sim "dois termos de
tradução de custos realizados medidos (`C_div`, `C_payout`) + margem residual
(2 pp) + um termo de estresse prospectivo (`C_lat^{t+1}`)". Sem isso, a
próxima revisão voltará a tratar `C_lat` como custo medido.

---

## 4. Casos-limite

### (a) Latência realizada zero — C-OP4 ainda faz sentido?

**Sim.** Com `λ_i = 0` para todas as decisões, `p_op = p_op^0` e `C_lat^real = 0`:
C-OP3 (3a) não é afetada pela latência, e C-OP4 continua a exigir
`IC_inf(p_op) > p*(q_p10) + 2 pp + C_lat^{t+1}` (§2.5). O estresse não depende
de `λ` — ele é calculado em modo-referência, sobre as decisões, e mede
**fragilidade do edge ao atraso**, não o atraso ocorrido. Dois motivos pelos
quais ele continua informativo mesmo com latência zero: (i) a latência de
paper pode subestimar a latência ao vivo (o estresse protege contra a
degradação do pipeline); (ii) mesmo com execução instantânea garantida, um
estresse grande significa que o edge vive no primeiro minuto — a estratégia é
frágil a qualquer imperfeição de execução, e o veredito deve registrar isso.
O que **não** faria sentido com latência zero seria um `C_lat` realizado
(`C_lat^real = 0` entraria como termo nulo em `M_total` e C-OP4 perderia toda
proteção contra latência futura). A decisão do Atlas é, neste caso-limite, a
leitura que preserva a proteção.

### (b) Estresse `t+1` maior que a latência realizada observada — o que implica?

É o caso esperado, não a exceção: a 15 min, o estresse vira ~11,7% dos
desfechos contra ~3,4% de uma latência de 5 s (tabela §2.6), e a latência
realizada está limitada por C-OP6 (p95 ≤ 5 s). Implicações:

1. **C-OP4 fica mais exigente que a leitura realizada pelo valor integral do
   estresse** (§2.5): a barreira sobre `p_op` é `p*(q_p10) + 2 pp + estresse`,
   não `+ (estresse − realizada)`. A latência realizada cancela na tradução e
   não aparece na barreira.
2. **Não implica que a latência realizada esteja subestimada.** As duas são
   quantidades diferentes, em baselines diferentes (§2.4): comparar os números
   só faz sentido se ambos estiverem em pp de `p_cond`, sobre as mesmas
   decisões e o mesmo período — e mesmo assim a comparação não autoriza inferir
   uma a partir da outra, porque a curva `C_lat(δ)` é desconhecida (§2.6).
3. **Se o estresse fosse MENOR que a realizada** (possível entre amostras ou
   regimes diferentes, já que o estresse é modo-referência e a realizada é
   modo-corretora): C-OP4 não deixaria buraco — a realizada continua dentro de
   `EV_op` e C-OP3 (3a) continua a testá-la. A margem apenas exigiria menos
   robustez adicional. Não há, portanto, nenhuma condição de consistência do
   tipo "estresse ≥ realizada" a impor; impor uma seria confundir as duas
   quantidades.
4. **Quantificação (executado, tabela C do CSV):** com `C_div = 7,95 pp` e
   `C_payout = 3,27 pp`, o limiar de C-OP4 vai de 68,78% (`C_lat = 0`) a
   69,78% (1 pp), 71,78% (3 pp), 73,78% (5 pp) e 76,78% (8 pp). Cada ponto de
   estresse custa exatamente 1 pp de limiar.

### (c) O `C_lat` como estresse `t+1` depende da frequência de sinais?

**A estimativa pontual, não; a precisão com que ela é medida, sim — e mais
três dependências indiretas:**

1. **Estimativa pontual:** o estresse é uma quantidade por decisão
   (`p_ref − p_{t+1}` sobre as decisões do candidato). A frequência não o
   reescala: `M_total` é em pp de taxa de acerto, não em contagem. Um candidato
   com 5 trades/dia e outro com 500/dia têm o mesmo `C_lat^{t+1}` se tiverem o
   mesmo perfil temporal de edge.
2. **Precisão (a dependência que importa):** o estresse é uma diferença
   pareada; seu erro-padrão é `SE = √[Var(D)/n_efetivo]`, com
   `D_i = win_ref_i − win_delayed_i ∈ {−1, 0, +1}` e `Var(D) ≈ f_flip`
   (executado, tabela B do CSV; `f_flip^{t+1} = 11,69%` a 15 min):

   | `C_lat^{t+1}` pontual | `n_efetivo = 166` (12 meses a 5/dia) | `n_efetivo = 2.551` (piso de poder, V2.1 §2.4) |
   |---:|---:|---:|
   | 0 pp | sup. 95% = **4,37 pp** | sup. 95% = 1,11 pp |
   | 1 pp | sup. 95% = **5,36 pp** | sup. 95% = 2,11 pp |
   | 3 pp | sup. 95% = 7,35 pp | sup. 95% = 4,11 pp |
   | 5,85 pp (`α = 0,75`) | sup. 95% = **10,15 pp** | sup. 95% = 6,95 pp |

   A 5 trades/dia, mesmo um estresse pontual de 1 pp entra em `M_total` como
   **5,36 pp** (limite superior do IC, como a V2 exige para os termos de
   `M_total`) — o ruído de medição domina o termo. O limiar de C-OP4 iria a
   74,14% nesse caso (tabela C). **Interação direta com o achado de poder da
   V2.1 §2:** a 5 trades/dia, o termo de estresse é, na prática, insatisfazível
   — não pelo estresse em si, mas pela incerteza sobre ele. É decisão de
   Kauã/Atlas (aceitar o veredito SEM PODER, aumentar frequência, ou tratar o
   estresse por estimativa pontual com regra explícita — ver §6, L3).
3. **Colisão de entradas atrasadas:** com sinais a cada minuto, a entrada
   atrasada da decisão `i` coincide com a entrada da decisão `i+1`. O estresse
   continua bem definido como contrafactual por decisão (cada decisão avaliada
   isoladamente), mas deixa de representar um caminho de execução factível —
   é uma margem por decisão, não uma simulação de P&L com atraso. Declarar
   isso no relatório (ver §5, regra R7).
4. **Correlação entre viradas:** as viradas do estresse são correlacionadas
   entre apostas sobrepostas (o mesmo minuto de preço afeta várias entradas
   atrasadas) — o IC do estresse tem de ser por blocos, nunca Wilson sobre `n`
   bruto (mesmo motivo da V2.1 §2). E o perfil temporal do edge pode variar
   com a frequência (sinais densos tendem a ter edge de curtíssimo prazo) —
   hipótese a registrar, não fato.

### (d) Cenários em que a separação realizada/prospectiva se confunde

Quatro cenários — cada um com a regra que restaura a separação:

**D1 — Forward com execução simulada (paper com atraso modelado).** Se o
sistema de paper "executa" com um atraso modelado `λ_sim` (ou usa o close de
`t+1` como fill), a "latência realizada" de `EV_op` é uma escolha de modelo,
não uma observação. O estresse `t+1` calculado sobre essa base mede então um
atraso **adicional** de 1 vela além do modelado — e a margem passa a proteger
contra `λ_sim + 1 vela`, o que pode exceder qualquer latência plausível ao
vivo. **Regra:** a baseline do estresse é o modelo de execução do próprio
forward, e deve ser declarada; se o modelo já atrasa 1 vela, o estresse `t+1`
é indefinido como "adicional" (seria um estresse `t+2`) e a especificação tem
de dizer qual atraso total o estresse representa.

**D2 — Reavaliação em modo-divergência (cenários) em vez de modo-corretora
(observado).** V2.1 §5.1 ambiguidade (iv): B6b-2 fala em "modo-divergência",
mas a reavaliação de B6b é, pela definição da própria V2 (§3.6.3),
modo-corretora. Se a reavaliação usar P2/P4 como **cenários** (§3.6.2) em vez
de preços observados, `EV_op` contém divergência e latência **simuladas** — e
a separação realizada/prospectiva colapsa, porque o "realizado" é ele próprio
um cenário. **Regra:** a separação desta seção só vale em modo-corretora com
preços e timestamps observados; em modo-cenário, todos os termos são estresses
e devem ser rotulados como tal, e C-OP3 é um teste de cenário, não operacional.

**D3 — Latência dependente de regime / decisões perdidas (C-OP6).** Se a
latência é maior nos minutos voláteis (onde vive o edge), o custo realizado é
dependente de regime — e o estresse `t+1`, calculado uniformemente sobre
todas as decisões, subestima o custo no regime volátil. Além disso, o estresse
reexecuta decisões que na realidade seriam perdidas, logo **não captura
seleção**. **Regra:** reportar o estresse por regime/sessão (mesma
estratificação de `C_div`, V2.1 §1.7) e manter o teste de viés de C-OP6 como
obrigatório e não-redundante; nenhum dos dois substitui o outro.

**D4 — Regra do relógio de expiração (§3.2.4) e modo de expiração (§3.4.6).**
O estresse `t+1` desloca entrada **e** expiração (`t_exp = t_entrada + D`). Se
a expiração fosse contada a partir de `t_decisão`, o trade atrasado teria
janela `[t+1, t+D]` (exposição mais curta) — outro estresse, com outro valor.
O mesmo vale para expiração rolante vs. boundary. **Regra:** o estresse usa a
mesma regra de expiração da avaliação-base; qualquer desvio é outra
sensibilidade, com outro nome.

---

## 5. Texto normativo proposto (pronto para incorporar à V2/V2.1)

### 5.1 Substituição em V2 §5.4.1, C-OP4

> **C-OP4 — Margem que sobrevive às condições observadas e ao estresse de
> latência.** Veredito só se `IC_inf(p_ref) > p*(q_nominal) + M_total`, com
> `M_total = 2 pp + C_div + C_payout + C_lat`, onde:
> - `C_div` = limite superior do IC 95% (bootstrap por blocos) de
>   `(f_adv − f_fav) × 100`, medido por reavaliação pareada com os 4 preços
>   observados (V2.1 §1.7). É o termo **combinado** divergência + latência
>   realizada, salvo se B6b registrar `P2^0` (ver R5);
> - `C_payout = p*(q_p10) − p*(q_nominal)`, com `q_p10` o percentil 10 do
>   payout observado;
> - **`C_lat = C_lat^{t+1}`** = limite superior do IC 95% (bootstrap por
>   blocos, sobre a diferença pareada) de `(p_ref − p_{t+1}) × 100`, onde
>   `p_{t+1}` é a taxa de acerto condicional das mesmas decisões do forward
>   com cada entrada deslocada de +1 vela M1 em modo-referência (V2 §3.2.3),
>   calculada em B6b sobre o mesmo período e escopo do `p_ref` de C-OP4.
> `M_total` é, portanto, heterogêneo: `2 pp + C_div + C_payout` traduzem
> custos realizados medidos; `C_lat^{t+1}` é um **estresse prospectivo**, não
> um custo medido.

### 5.2 Substituição em V2 §5.5.3, linha de `C_lat`

> | `C_lat` | Queda de `p_cond` no estresse de entrada atrasada `t+1` (V2 §3.2.3),
> calculada em B6b sobre as decisões do forward, em modo-referência, com
> expiração contada a partir da entrada atrasada (§3.2.4). **Não é a latência
> realizada**: a latência realizada já está dentro de `EV_op` (C-OP3) e,
> sem `P2^0`, dentro de `C_div^medido`. Valor ilustrativo: se o estresse
> `t+1` custar 1 pp, `C_lat = 1 pp`. |

### 5.3 Regra de leitura única (inserir em V2 §5.4.1, após C-OP4, e em V2.1 §5.5 item 2)

> **Regra de leitura única de `C_lat` (R-LAT).** Em toda a especificação,
> `C_lat` significa exclusivamente o estresse `t+1` definido em §5.1. É
> proibido: (i) usar a latência realizada como termo de `M_total`, sozinha ou
> somada ao estresse; (ii) usar o valor da sensibilidade `t+1` de B3
> (desenvolvimento) como termo de C-OP4 em B6b; (iii) interpretar `C_lat`
> como estimativa do custo da latência realizada, ou como limite superior
> dele. A latência realizada é medida e reportada (B6a/B6b, com p50/p95 e
> fração de perdidas — C-OP6), mas **não entra em `M_total`**. Qualquer
> documento que escreva `C_lat` com outro sentido deve declarar o desvio
> explicitamente.

### 5.4 Regras de apoio (R1–R7)

- **R1 (definições de `p`):** em C-OP3 e C-OP4, `p` significa `p_cond`
  (empates excluídos do denominador); `e` é reportado ao lado (V2.1 §5.1 (ii)).
- **R2 (IC do estresse):** o IC de `C_lat^{t+1}` é bootstrap por blocos sobre
  o vetor da diferença pareada `D_i = win_ref_i − win_delayed_i`, na escala de
  dependência demonstrada (V2.1 §4); entra em `M_total` o limite superior do
  IC 95%. Wilson sobre `n` bruto é proibido aqui pelo mesmo motivo da V2.1 §2.
- **R3 (estratificação):** `C_lat^{t+1}` é reportado por expiração (5/10/15
  min), por direção (CALL/PUT) e por regime/sessão, como `C_div`; o termo de
  `M_total` é o do escopo do candidato (ativo, expiração, horários).
- **R4 (expiração):** o estresse usa a mesma regra de expiração da
  avaliação-base (contada a partir da entrada atrasada, §3.2.4; mesmo modo
  rolante/boundary, §3.4.6).
- **R5 (separação, se desejada):** se B6b registrar a cotação da corretora no
  instante da decisão (`P2^0`), a especificação pode reportar `C_div^{λ=0}` e
  `C_lat^real` separadamente — como **diagnóstico**, nunca como termos
  adicionais de `M_total` (somá-los a `C_div^medido` seria dupla contagem,
  §2.5). Sem `P2^0`, só o combinado `C_div^medido` existe.
- **R6 (baseline do forward):** se o forward executar com atraso modelado
  (D1), declarar o modelo como baseline do estresse; o estresse mede o atraso
  adicional de 1 vela além dele.
- **R7 (rótulo):** o relatório de B6b declara: "`C_lat` é estresse
  prospectivo `t+1`, não custo realizado; `M_total` = traduções realizadas +
  estresse". A reavaliação de B6b é em modo-corretora (§3.6.3), não
  modo-divergência (correção V2.1 §5.5 item 5, mantida).

---

## 6. Limitações e questões abertas

- **L1 — A curva `C_lat(δ)` é desconhecida.** O estresse `t+1` não estima o
  custo realizado, nem o limita superiormente (§2.4, §2.6). A única forma de
  conhecer a relação entre atraso e custo é medi-la: registrar `λ_i` por
  decisão e estimar `C_lat^real` (com `P2^0`, R5) por faixa de `λ`. Até lá,
  nenhuma afirmação do tipo "o estresse cobre a latência realizada" é válida.
- **L2 — O estresse mede duas fragilidades ao mesmo tempo** (pipeline e
  concentração temporal do edge, §2.4(b)) e não as separa. Um estresse grande
  pode significar "execução lenta" ou "edge de primeiro minuto" — o relatório
  deve registrar as duas leituras, não escolher uma.
- **L3 — Poder: o termo de estresse a 5 trades/dia é dominado por ruído**
  (§4(c), tabela B). Com `n_efetivo ≈ 166`, um estresse pontual de 1 pp vira
  5,36 pp de termo em `M_total` (limiar 74,14%). Opções para Kauã/Atlas —
  **não decididas aqui**: (i) aceitar o veredito SEM PODER-OPERACIONAL quando
  o IC do estresse for largo demais; (ii) exigir frequência maior; (iii) usar
  a estimativa pontual do estresse com regra explícita (e declarar a perda de
  cobertura). Qualquer das três muda C-OP4 materialmente; nenhuma pode ser
  escolhida em silêncio.
- **L4 — Modelo-base das probabilidades de virada (§2.6).** Os 11,69% (t+1) e
  3,36% (5 s) valem sob passeio aleatório gaussiano sem drift; com drift,
  habilidade ou caudas, os valores mudam. São referência analítica, não
  medição — o estresse que entra em `M_total` é sempre o medido sobre as
  decisões do forward, nunca o da tabela.
- **L5 — Equivalências de primeira ordem.** As equivalências dos §2.3 e §2.5
  usam `p_cond` sem empates e ignoram a variação de `q_i` dentro do termo de
  taxa de acerto (o efeito payout está separado no Passo 1 do §2.1). Com
  empates materiais (`e` grande) ou payout fortemente correlacionado com o
  desfecho, a tradução exata exige a decomposição completa por aposta — o que
  não muda nenhuma conclusão qualitativa, mas muda os números.
- **L6 — Interação com a V2.2 (amostra/poder).** A tabela B usa
  `n_efetivo = 166` (12 meses a 5/dia, V2.1 §2.4) e `2.551` (piso de poder).
  Se o estudo V2.2 de amostra/poder revisar esses números, a tabela B deve ser
  refeita — a estrutura (SE pareada ∝ `1/√n_efetivo`) não muda.
- **L7 — Pergunta aberta para o Atlas:** o estresse deve ser exigido por
  expiração (5/10/15 min separadamente) ou só na expiração principal (15
  min)? A 5 min, o atraso de 1 vela é 20% do horizonte e vira 20,48% dos
  desfechos sob o nulo — o estresse é estruturalmente maior em expirações
  curtas, e um único `C_lat` global esconderia isso (ver R3).

---

## 7. Reprodutibilidade

- Script: `docs/v2.2/scripts/calc_lat_stress.py` (Python 3.12.3, somente
  stdlib; sem seeds — cálculo determinístico; sem dados reais; sem holdout).
- Comando: `python3 docs/v2.2/scripts/calc_lat_stress.py` (a partir da raiz
  do repositório).
- Log: `docs/v2.2/logs/calc_lat_stress.log`. CSV:
  `docs/v2.2/results/calc_lat_stress.csv` (tabelas A, B, C, D).
- Verificações executadas: `P(flip)` por atraso e expiração (tabela A);
  SE pareada e limite superior do estresse (tabela B); sensibilidade de
  `M_total`/limiar a `C_lat` (tabela C); identidades `p*(80%) = 55,5556%`,
  `p*(70%) = 58,8235%`, `C_payout = 3,27 pp`, Demo 3 da V2.1 (+0,0260) e
  Demo 4 (limiar 69,78% com `C_payout` exato; 69,81% na V2.1 com 3,30
  arredondado — DV-A2, 0,03 pp) (tabela D).
- Números herdados sem reexecução (reportados, com fonte): `C_div = 7,95 pp`
  (V2.1 §1.5), `n_efetivo ≈ 166` a 5/dia em 12 meses e piso de poder 2.551
  (V2.1 §2.4), ICs de Wilson (V2.1 §2.2, verificados pela Debi na entrega da
  V2.1). Se a V2.2 revisar o piso de poder, refazer a tabela B (§6, L6).
- Nenhum arquivo existente foi alterado; nenhum commit foi feito.
