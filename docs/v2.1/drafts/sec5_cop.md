# Adendo V2.1 — Seção 5: Coerência dos critérios C-OP

**Especialista 5 — COERÊNCIA DOS CRITÉRIOS C-OP.**
Rascunho para integração pelo montador. Trabalho exclusivamente documental e de
álgebra; nenhuma implementação, nenhum acesso ao holdout. Base: V2 §5.4.1
(C-OP1–C-OP9), §5.5 (margem), §3.6 (modos do simulador), §4.6 (payout variável)
e §2.4.1 (EV vs. taxa de acerto).

## 5.1 O que C-OP3 e C-OP4 exigem segundo a V2 (transcrição fiel)

**C-OP3 — Teste primário: EV operacional por aposta** (V2 §5.4.1). Duas pernas
conjuntivas:

```
(3a) IC_inf(EV_op) > 0,   com EV_op = (1/n)·Σ r_i,  r_i ∈ {+q_i, −1, 0},
     q_i = payout REALIZADO por aposta; IC por bootstrap por blocos na escala
     de dependência demonstrada.
(3b) IC_inf(p_op) > p*(q_p10) + margem_residual,  margem_residual = 2 pp,
     q_p10 = percentil 10 do payout observado, p*(q) = 1/(1+q).
```

Justificativa da V2: "o teste primário é o EV, não a taxa de acerto contra um
`p*` único — porque o payout varia por aposta. O `q_p10` impede que um payout
médio favorável esconda as horas em que o payout cai."

**C-OP4 — Margem que sobrevive à divergência medida** (V2 §5.4.1):

```
Veredito só se IC_inf(p_ref) > p* + M_total,
M_total = 2 pp + C_div + C_payout + C_lat,
```

com cada termo **medido** em B6a/B6b (limite superior do IC 95%, não estimativa
pontual). `C_payout = p*(q_p10) − p*(q_nominal)` (V2 §5.5.3); `C_div` pela
fórmula da V2 §5.5.3 (ver §1 do adendo — corrigida); `C_lat` pela queda de
`p_cond` na sensibilidade `t+1` (B3) ou na latência real medida (B6b).

**Ambiguidades declaradas antes da álgebra** (a V2 não as resolve):
(i) C-OP4 escreve "`p*`" sem dizer a qual payout ele se refere — o exemplo do
§5.5.3 usa `55,6% = p*(80%)`, isto é, `p*(q_nominal)`; adota-se essa leitura
aqui e propõe-se fixá-la (§5.5). (ii) C-OP3 (3b) escreve "`p_op`" sem dizer se
é `p_cond` ou `p_all` (V2 §1: com empates, as duas definições diferem) — outra
leitura a fixar. (iii) A justificativa de C-OP4 cita "§5.5.4", que **não existe**
(§5.5 tem 5.5.1–5.5.3). (iv) B6b-2 fala em reavaliação "em modo-divergência
(decisões do forward reavaliadas com preço real de corretora...)", mas no §3.6.2
o modo-divergência usa P2/P4 como **cenários**, e preço real de corretora é o
**modo-corretora** (§3.6.3) — a reavaliação de B6b é, pela definição da própria
V2, uma reavaliação em modo-corretora, não em modo-divergência.

## 5.2 Onde cada custo entra — álgebra dos critérios

Defina: `EV_ref` = EV em modo-referência (P1/P3, payout assumido);
`EV_op` = EV com os 4 preços observados (P2/P4, `q_i` realizado).
A reavaliação B6b-2 transforma cada decisão do forward: o desfecho muda
(troca de `P1/P3` para `P2/P4`) e o payoff muda (troca de `q_nominal` para
`q_i`). Logo, por aposta:

```
EV_op − EV_ref = [efeito divergência] + [efeito payout] + [efeito latência]
```

onde o efeito latência entra porque `P2` é observado em
`t_entrada_broker = t_decisão + latência` (V2 §3.1.2), e as decisões perdidas
por latência saem da amostra (C-OP6). Tabela de incidência (✓ = o custo está
dentro da estatística; M = o custo entra como margem somada ao limiar):

| Custo | C-OP3 (3a) EV_op | C-OP3 (3b) `p_op > p*(q_p10)+2pp` | C-OP4 `p_ref > p*+M_total` |
|---|---|---|---|
| Divergência (P2/P4 vs P1/P3) | ✓ (nas viradas medidas) | ✗ (não entra — `p_op` já é operacional, sem margem de divergência) | M (`C_div`) |
| Payout realizado (q_i vs q_nominal) | ✓ (por aposta, `r_i`) | M (usa `q_p10`, o pior decil, como se valesse p/ todas) | M (`C_payout = p*(q_p10) − p*(q_nominal)`) |
| Latência (P2 atrasado; decisões perdidas) | ✓ (P2 no instante real; perdidas fora da amostra) | ✗ | M (`C_lat`, da sensibilidade `t+1` ou da latência real) |
| Empates (tie rule, `e`) | ✓ (`r_i = 0`) | ? (p_op sem definição `p_cond`/`p_all` — ambíguo) | ✗ (não entra; `p*` ignora `e` — correto só p/ `p_cond`, V2 §1) |
| Margem residual 2 pp | ✗ | M (os 2 pp) | M (os 2 pp dentro de `M_total`) |

Separação referência/operacional: C-OP3 é um teste **operacional** (estatística
calculada com P2/P4 e `q_i`); C-OP4 é um teste **de referência com margem
prospectiva** (estatística `p_ref`, limiar inflado pelos custos medidos). Os dois
testes usam dados diferentes e respondem perguntas diferentes — e é precisamente
por isso que a conjunção deles precisa ser justificada, não presumida.

## 5.3 Há dupla contagem? — demonstração

**Resposta curta: não há dupla contagem aritmética dentro de uma mesma estatística
(nenhum custo é somado duas vezes ao mesmo número), mas há dupla imposição
estrutural: o ajuste de payout pelo pior decil e a margem residual de 2 pp são
exigidos duas vezes (uma em C-OP3 (3b), outra em C-OP4), e a perna (3b) de
C-OP3 é um teste de estresse rotulado como parte do teste primário.**

**Demonstração 1 — o que NÃO é dupla contagem.** `C_div`, `C_payout` e `C_lat`
não são somados a `EV_op`: a perna (3a) usa `EV_op` tal como medida, sem
penalização adicional. E não são somados duas vezes a `p_ref`: C-OP4 os soma
uma vez, em `M_total`. Um candidato que passa em (3a) e falha em C-OP4 não teve
nenhum custo "contado duas vezes" no sentido aritmético — ele falhou em dois
testes diferentes. A leitura "C-OP3 mede o custo realizado, C-OP4 impõe a margem
prospectiva sobre a referência" é **coerente como descrição dos papéis** — e é a
leitura que esta seção fixa como a correta.

**Demonstração 2 — o que É dupla imposição (e quanto).** A perna (3b) impõe,
sobre a estatística **operacional** `p_op`, o limiar `p*(q_p10) + 2 pp`. O
C-OP4 impõe, sobre a estatística **de referência** `p_ref`, o limiar
`p*(q_nominal) + 2 pp + C_div + C_payout + C_lat`, onde
`p*(q_nominal) + C_payout = p*(q_p10)`. Ou seja:

```
limiar (3b)  = p*(q_p10) + 2 pp                         (sobre p_op)
limiar (C-OP4) = p*(q_p10) + 2 pp + C_div + C_lat       (sobre p_ref)
```

O termo `p*(q_p10)` e os `2 pp` aparecem nos **dois** limiares. Como
`p_op ≤ p_ref` aproximadamente (divergência adversa reduz o acerto operacional),
a perna (3b) é quase sempre **mais** exigente que C-OP4 quando `C_div + C_lat`
é pequeno, e C-OP4 domina quando é grande — mas o candidato tem de passar nas
duas. O efeito prático é que a margem residual de 2 pp e o ajuste de payout
pelo pior decil **barram o candidato duas vezes**, por duas estatísticas
diferentes, sem que nenhuma das duas barras corresponda ao EV.

**Demonstração 3 — a perna (3b) pode vetar um candidato com EV positiva
(exemplo numérico, números da V2 §4.6.3).** Payouts: metade a 70%, metade a
90%; `p_cond = 57%` igual nos dois grupos; empates desprezíveis.

```
EV_op = 0,5·(0,57·0,70 − 0,43) + 0,5·(0,57·0,90 − 0,43) = +0,0260/aposta  → (3a) PASSA (se o IC permitir)
p*(q_p10 = 70%) = 1/1,70 = 58,82%;  limiar (3b) = 58,82% + 2 pp = 60,82%
p_op = 57% < 60,82%  → (3b) FALHA
```

O candidato lucra 2,6% por aposta e é reprovado pela perna (3b) — porque (3b)
testa "a taxa de acerto venceria o breakeven **se todos os payouts fossem o do
pior decil**", o que é um **teste de estresse**, não o teste de expectativa
positiva. A V2 §2.4.1 já estabelece que, com payout variável, **não existe um
único `p*`** e a estatística primária é a EV — a perna (3b) contradiz §2.4.1 ao
reintroduzir um `p*` único (o do pior decil) como gate. O mesmo exemplo mostra
ainda que (3b) é incoerente com empates: `p_op` sem definição (`p_cond` ou
`p_all`) não tem limiar bem definido quando `e > 0` (V2 §1).

**Demonstração 4 — exemplo completo da conjunção (números da V2 §5.5.3).**
Candidato: `IC_inf(p_ref) = 62%`, `IC_inf(p_op) = 58%`, `IC_inf(EV_op) > 0`,
`q_nominal = 80%`, `q_p10 = 70%`, `C_div = 3,98 pp` (V2; 7,95 pp corrigido —
§1 do adendo), `C_lat = 1,0 pp`.

```
(3a) EV_op: PASSA por hipótese.
(3b) 58% > 58,82% + 2 pp = 60,82%?  NÃO.
(C-OP4) 62% > 55,56% + (2 + 3,98 + 3,27 + 1,0) = 65,81%?  NÃO.
```

O candidato passa no teste de expectativa positiva e falha nas duas margens.
Com `C_div` corrigido (7,95 pp), C-OP4 exigiria 69,81%. **A decisão do veredito
operacional é tomada pelas margens, não pelo EV — o que inverte a hierarquia
declarada pela própria V2 ("o teste primário é o EV").** Isso não é
necessariamente errado (margens são proteção), mas tem de ser declarado como
tal: na conjunção atual, C-OP3 (3a) é quase irrelevante — quem decide é o
máximo entre os limiares de (3b) e C-OP4.

**Demonstração 5 — latência: dupla imposição potencial, não demonstrada
(ambiguidade a fixar).** A EV operacional (3a) já contém a latência realizada
(`P2` no instante real; decisões perdidas fora da amostra, sob o teste de viés
de C-OP6). Se `C_lat` em C-OP4 for o custo da **latência real medida**, ele é
imposto duas vezes (uma dentro de `EV_op`, outra como margem sobre `p_ref`).
Se `C_lat` for a **sensibilidade `t+1`** (atraso de 1 candle em modo-referência),
é outra quantidade — um estresse, não o custo realizado — e não há dupla
contagem, mas há uma margem de estresse somada a uma medição realizada sem
distinção no texto. A V2 §5.5.3 define `C_lat` como "queda medida de `p_cond`
na sensibilidade `t+1` (B3) **ou** na latência real medida (B6b)" — as duas
leituras são incompatíveis e a V2 não escolhe. **Fixar uma só** (§5.5).

## 5.4 Coerência dos demais critérios

| Critério | Veredito | Fundamento |
|---|---|---|
| C-OP1 (volume) | **Reescrever** (interface com §2) | "≥ 1.000 pontos" em contagem bruta não entrega a precisão citada; passa a `n_efetivo ≥ 1.000` + quadro de amostragem declarado (ver §2 do adendo, §2.4) |
| C-OP2 (tempo) | **Reescrever** (interface com §2) | 6 meses dão 6 blocos mensais (< 30, V2 §4.2.1 C2); "≥ 100 pontos" em brutos valem ~9 efetivos; passa a ≥ 12 meses + ≥ 30 blocos + `n_efetivo ≥ 100` por regime/sessão (ver §2) |
| C-OP3 | **Reescrever** (ver §5.3) | Manter (3a) como teste primário único; (3b) vira sensibilidade/estresse reportada, não gate; fixar `p_op` (`p_cond`) |
| C-OP4 | **Manter com correções** | Manter como margem prospectiva sobre `p_ref`; fixar `p* := p*(q_nominal)`; `C_div` corrigido (§1); `C_lat` com leitura única (§5.3/§5.5); corrigir a referência "§5.5.4" (inexistente) para §5.5.3 |
| C-OP5 (estabilidade) | **Reescrever o piso** | "EV operacional positivo em ≥ 2/3 dos meses" com `n_efetivo` mensal ~14 (150 trades/mês a 5/dia) quase não discrimina: com EV verdadeira +4,4%/aposta, `P(mês positivo) = 0,573` e `P(≥4 de 6 meses positivos) = 0,489`, contra 0,344 sob EV = 0. O critério é quase uma moeda — e "nenhum mês significativamente negativo" é quase vacuo (o IC mensal é largo demais para excluir 0). Reescrever em `n_efetivo` por mês e calibrar a fração (ou aceitar o critério como descritivo, não decisório) |
| C-OP6 (latência) | **Manter** | Papel próprio e sem sobreposição: qualidade dos dados (p95 ≤ janela, perdidas < 5%) + teste de viés de seleção. Interface: sem o teste de viés, a EV_op de C-OP3 é calculada sobre amostra selecionada — C-OP6 é a licença de C-OP3, não um custo |
| C-OP7 (liquidação/empates) | **Manter** | Papel próprio (regra verificada por escrito + `e` medido). Interface: com `e` material, C-OP3 (3b) é indefinido — mais um motivo para remover (3b) como gate |
| C-OP8 (método) | **Manter** (interface com §3/§4) | Papel próprio: cobertura demonstrada + R1 complementar + `m` incluindo a reavaliação B6b. Interface: depende dos resultados dos §3 e §4 do adendo; nenhum método aprovado até o estudo completo |
| C-OP9 (reprodutibilidade) | **Manter** | Papel próprio, sem sobreposição com nenhum outro critério |

**Lacuna encontrada:** nenhum critério C-OP exige a **distribuição da distância
ao strike** (V2 §3.1.4: métrica obrigatória de todo relatório de backtest
binário) no pacote operacional — sem ela, não se sabe que fração dos acertos
operacionais vive dentro da incerteza de divergência. Propor C-OP7b ou inclusão
em C-OP9: o pacote operacional inclui a distribuição `|P3 − P1|` (p10/p25/p50)
e a fração de acertos a menos de 10 bps do strike.

## 5.5 Decisão recomendada e alterações na V2

**Decisão recomendada em uma frase:** Manter C-OP3 (só a perna da EV operacional)
como teste primário e C-OP4 como margem prospectiva sobre a referência, removendo
a perna (3b) como gate (vira sensibilidade) e fixando a leitura única de `C_lat`
— porque o ajuste de payout pelo pior decil e os 2 pp residuais são hoje
impostos duas vezes, e a perna (3b) pode vetar um candidato com EV positiva.

**Alterações necessárias na especificação V2 (textos propostos):**

1. **C-OP3 (reescrito):** "EV operacional por aposta (`r_i ∈ {+q_i, −1, 0}`,
   payout realizado por aposta), com `IC_inf(EV_op) > 0` (bootstrap por blocos
   na escala demonstrada). **Sensibilidade obrigatória (não gate):**
   `IC_inf(p_cond,op)` vs. `p*(q_p10) + 2 pp`, reportada com as duas definições
   de `p` e com `e` ao lado; se a sensibilidade falhar enquanto (3a) passa, o
   veredito registra 'aprovado com sensibilidade de payout reprovada', não
   reprovação."
2. **C-OP4 (reescrito):** "Veredito só se `IC_inf(p_ref) > p*(q_nominal) +
   M_total`, `M_total = 2 pp + C_div + C_payout + C_lat`, com `C_div` pelo §1 do
   adendo (limite superior do IC 95% de `f_adv − f_fav`), `C_payout =
   p*(q_p10) − p*(q_nominal)` e `C_lat` = **[uma só leitura, a fixar por
   Kauã/Atlas: (i) custo da latência real medida OU (ii) margem de estresse
   `t+1` — nunca as duas, nunca 'ou' sem escolha]**."
3. **C-OP1/C-OP2:** reescrita conforme §2 do adendo (efetivos + blocos).
4. **C-OP5:** reescrita do piso em `n_efetivo` mensal, com a calibração da
   fração refeita após a medição de B6a (ou rebaixado a descritivo).
5. **B6b-2:** corrigir "modo-divergência" para **modo-corretora** (V2 §3.6.3),
   com a reavaliação usando P2/P4 observados e `q_i` realizado.
6. **Correções de referência:** "§5.5.4" → "§5.5.3" (justificativa de C-OP4);
   "§5.7 B3" em C-OP3 → "§4.4.5/§4.5 (método decidido pelo estudo de
   cobertura)".
7. **Lacuna:** incluir no pacote operacional (C-OP9 ou C-OP7) a distribuição da
   distância ao strike (V2 §3.1.4).

**Conclusão sobre dupla contagem (resposta direta):** não há soma dupla de um
mesmo custo numa mesma estatística; **há** dupla imposição do ajuste de payout
(`q_p10`) e dos 2 pp residuais (em (3b) e em C-OP4) e uma perna (3b) que veta
EV positiva (+2,6%/aposta no exemplo) — quantificada em §5.3: no exemplo-base,
o candidato passa em (3a) e falha em (3b) (57% < 60,82%) e em C-OP4
(62% < 65,81%).
