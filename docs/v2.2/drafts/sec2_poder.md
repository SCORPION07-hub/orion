# Adendo V2.2 — Seção 2: Poder do teste de EV por operação

**Especialista 2 — PODER ESTATÍSTICO.** Rascunho para integração pelo
montador. Trabalho exclusivamente documental e de simulação reproduzível;
nenhuma implementação, nenhum acesso ao holdout. Base: V2 §4.7 e §5.4.1
(C-OP1/C-OP3), V2.1 §2 (amostra operacional) e §1 (empate/payout).
Responde ao pedido do Atlas (repassado por Kauã em 09/12/2026): recalcular
o poder considerando payout variável, empates, taxas de acerto e vantagens
diferentes, dependência temporal e frequências distintas.

**Rascunho do Especialista 1 — lido e confrontado.** `docs/v2.2/drafts/
sec1_amostra.md` foi escrito em paralelo e chegou durante esta missão;
foi lido integralmente antes da entrega deste rascunho. Os divisores
assumidos na §9 (1,00 / 2,36 / 5,59 derivados da fórmula de correlação
da V2.1 §2.1, mais 10,99 e 15,00 da V2.1) foram confrontados com os
divisores empíricos dele por padrão de operação a 5 trades/dia
(0,96–3,47) — e a §9 regista onde confirmam, onde divergem e o que muda
nas conclusões. Em particular, a conclusão da V2.1 sobre o veredito
SEM PODER **não sobrevive intacta** ao divisor por padrão (ver §5.2):
ela se mantém para EV pequena e se atenua para EV grande com padrão
espaçado. Este rascunho já incorpora a correção; nada aqui depende de
versão anterior à leitura do sec1.

## Separação executado / analítico / hipótese

- **Executado:** simulações de Monte Carlo (seção C do script, 16 células,
  R=400 caminhos cada, seed 7) e todos os números marcados "MC" nas tabelas;
  quantil t verificado contra valores conhecidos; poder binomial exato
  reexecutado (âncora 2.551).
- **Analítico:** fórmulas fechadas de EV, variância e poder (aproximação
  normal com crítico t), divisores por espaçamento derivados da fórmula de
  correlação da V2.1 §2.1, e todas as tabelas de n_efetivo.
- **Hipótese (a medir, não fato):** as distribuições de payout variável
  (uniforme 70–90%, discreta 70/80/90) e o cenário de Cov(p,q)≠0 (κ=±0,6);
  a fração de empates e=2%/5%; a grade de 1 decisão/min e os espaçamentos
  de 2/5/15 min; a ausência de dependência além da expiração no modelo base.

## 0. Resumo executivo

O piso da V2.1 — **2.551 efetivas** para poder 80% — foi derivado para um
caso muito específico: **payout fixo de 80%, p_cond=58%, sem empates**
(EV=+4,4%/aposta). Recalculado no teste de EV por operação, ele **se mantém
quase exato nesse caso** (2.544 pela aproximação normal; 2.551 é o valor
exato, ver §1.3) e **muda pouco** com payout variável independente (±0,3%)
e com empates a p_cond fixo (+2% a +5%). Ele **cresce muito** quando a
vantagem econômica cai — porque o que o teste detecta é a EV, não a taxa de
acerto — e **cresce 34%** sob seleção adversa entre payout e acerto
(Cov(p,q)<0). A tabela curta pedida (poder 80%, payout fixo 80%, e=0):

| EV verdadeira por aposta | p_cond necessária | n_efetivo (poder 80%) | n_efetivo (poder 90%) |
|---:|---:|---:|---:|
| +0,5% | 55,83% | **197.757** | 273.890 |
| +1,0% | 56,11% | **49.418** | 68.433 |
| +2,0% | 56,67% | **12.343** | 17.087 |
| +4,0% | 57,78% | **3.080** | 4.260 |
| +4,4% (caso V2.1: p_cond=58%) | 58,00% | **2.544** (≈2.551 exato) | 3.519 |

E a mesma tabela por **dependência** (n_efetivo → trades brutos → tempo a
5 trades/dia, para EV=+4,0%):

| Divisor (dependência) | n_bruto p/ poder 80% | Tempo a 5 trades/dia |
|---:|---:|---:|
| d=1,00 (espaçadas ≥15 min) | 3.080 | **1,7 ano** |
| d=2,36 (espaçamento 5 min) | 7.269 | **4,0 anos** |
| d=10,99 (1 decisão/min, V2.1) | 33.849 | **18,5 anos** |
| d=15,00 (conservador V2.1) | 46.200 | **25,3 anos** |

Com divisor realista de operação a 5/dia (Especialista 1, sec1 §4:
d≈0,96–3,47 por padrão), EV=+4,0% exige **1,6–5,9 anos** a 5/dia;
EV=+1,0% exige **26–94 anos**; EV=+0,5% exige **104–376 anos**.
Correção importante à V2.1 (ver §5.2): o veredito "SEM PODER quase
sempre" da V2.1 era **artefato do fator 10,99 aplicado a 5/dia**. Com o
divisor do próprio padrão, um candidato espaçado com EV≈+4,4% atinge
poder 80% em ~1,3 ano — a barreira de poder continua real, mas deixa de
ser inalcançável por construção. Para EV≤2%/aposta, a conclusão da V2.1
se mantém mesmo com divisor ≈1: o veredito operacional B6b será quase
sempre SEM PODER-OPERACIONAL.

## 1. Desenho do teste de EV por operação

### 1.1 Estatística, hipóteses e regra de decisão

Retorno por operação (stake=1): `r_i = +q_i` (vitória), `−1` (derrota),
`0` (empate, reembolso). Hipóteses, unilateral, α=5%:

```
H0: E[r] ≤ 0        (sem vantagem econômica)
H1: E[r] > 0        (vantagem econômica positiva)
```

Estimador: `r̄ = (1/n)Σr_i`. Estatística de teste (forma operacional,
com dependência tratada via `n_efetivo`):

```
t = r̄ / (s / √n_efetivo),   s = desvio-padrão amostral de r_i
rejeita H0  ⟺  t > t_{0,95; n_efetivo−1}  ⟺  r̄ > t_{0,95} · s/√n_efetivo
```

O teste usa `n_efetivo` — não `n` bruto — no denominador. Usar `n` bruto
é exatamente o erro do Wilson ingênuo da V2.1 §2.2: com 1.000 brutas
sobrepostas (n_eff=91), o IC ingênuo é 3,25× mais estreito que o correto.
O crítico t (não z) é usado porque, para `n_efetivo` pequeno, a
aproximação normal subestima o crítico; para n_eff≥100 a diferença é
<1% em n. O quantil t foi implementado sem scipy (beta incompleta por
fração contínua) e verificado: t0,95(df=10)=1,8125; df=30 → 1,6973;
df=100 → 1,6602; df=1000 → 1,6464 — todos exatos até a 4ª casa.

### 1.2 Variância sob dependência

Sob independência, `Var(r̄) = Var(r)/n`. Sob dependência com fator de
inflação `F` (divisor `d`), `Var(r̄) = F·Var(r)/n = Var(r)/n_efetivo`,
com `n_efetivo = n/d`. A variância por aposta, com empates e payout
variável (definições fixas da V2/V2.1):

```
E[r]   = (1−e)·( E_q[p(q)·(1+q)] − 1 )
E[r²]  = (1−e)·( E_q[p(q)·q² + (1−p(q))] )
Var(r) = E[r²] − E[r]²
```

Sob H0, o nulo justo é `p0(q) = 1/(1+q)` **por nível de payout** (não
pela média): cada nível de payout tem seu próprio breakeven. Com payout
fixo q=0,80 e e=0: `Var0(r) = q = 0,80` (σ0=0,8944); sob a alternativa
p_cond=58%: σ1=0,8884. Com payout variável independente, a variância
cresce apenas pelo termo `Var(q)` — efeito de 2ª ordem (§2.2).

Poder (aproximação normal com crítico t, validada pelo MC na §6):

```
poder(n_eff) = 1 − Φ( (t_{0,95}·σ0 − μ·√n_eff) / σ1 )
n_eff(poder) = ((t_{0,95}·σ0 + z_poder·σ1) / μ)²     [forma fechada, σ0/σ1 fixos]
```

onde μ=E[r] é a vantagem econômica verdadeira, σ0 a variância sob H0 e
σ1 sob a alternativa. O poder depende de μ, σ0 e σ1 — **não de p_cond
isoladamente**: dois candidatos com o mesmo p_cond e payouts diferentes
têm poderes diferentes.

### 1.3 A âncora 2.551 — exata, e por quê

Com payout fixo e sem empates, `r̄` é função linear da contagem de
vitórias — o teste de EV **é** o teste binomial nesse caso especial.
Reexecução (script, seção B1): binomial exato, p0=55,56%, p1=58%,
α=5% unilateral: n=2.543 → poder 0,7943; **n=2.551 → poder 0,8012**;
n=2.555 → 0,7933 (o poder exato não é monótono em n por discretização
do crítico). A aproximação normal do teste de EV dá n80=2.544 — 7 trades
abaixo do exato: **erro de aproximação, não de método**. O 2.551 da V2.1
está confirmado como âncora exata do teste de EV no caso fixo/sem
empates, e todas as tabelas abaixo usam a mesma aproximação normal
(erro <0,3% em n).

### 1.4 Por que não um teste binomial (proibição respeitada)

O teste binomial com payout médio é **proibido como método** nesta missão
e em toda a V2.2, por três motivos demonstrados na §8: (i) ele testa
`p_cond > 1/(1+q̄)`, que **não** equivale a `E[r]>0` quando q varia ou
Cov(p,q)≠0; (ii) ele ignora a variância extra do payout variável e dos
empates; (iii) ele ignora a dependência (usa n bruto). O binomial aparece
abaixo **só** como comparação didática do erro, nunca como recomendação.

## 2. Grade por vantagem econômica (EV alvo)

Para cada EV alvo, a p_cond necessária foi resolvida por cenário de
payout e fração de empates (CSV `sim_poder_ev_nefetivo.csv`, 60 linhas).
Cenários de payout (distribuições **declaradas**, hipóteses a medir):

| Código | Distribuição de q | Cov(p,q) |
|---|---|---|
| QFIX | q=0,80 fixo (referência V2.1) | — |
| QUNI | q ~ Uniforme[0,70; 0,90], independente | 0 |
| QDIS | q ∈ {0,70; 0,80; 0,90}, probs 25/50/25, independente | 0 |
| QADV | q ∈ {0,70; 0,90}, 50/50; p(q)=p̄−0,6·(q−0,80) | <0 (adversa) |
| QFAV | q ∈ {0,70; 0,90}, 50/50; p(q)=p̄+0,6·(q−0,80) | >0 (favorável) |

No QADV com p̄=58%: p(0,70)=64%, p(0,90)=52% — o acerto vive onde o
payout é baixo. No QFAV, o inverso (52%/64%).

### 2.1 n_efetivo por EV (poder 80%/90%) — cenário-base QFIX, e=0

| EV/alvo | p_cond necessária | n_eff poder 80% | n_eff poder 90% |
|---:|---:|---:|---:|
| +0,5% | 55,83% | 197.757 | 273.890 |
| +1,0% | 56,11% | 49.418 | 68.433 |
| +2,0% | 56,67% | 12.343 | 17.087 |
| +4,0% | 57,78% | 3.080 | 4.260 |

Escala: o n_eff cresce com `1/EV²` (dobrar a EV divide o n por ~4).
EV=+0,5% exige **64×** o n de EV=+4,0%. Poder 90% custa **+38%** de n
sobre poder 80% em toda a grade (fator (z90/z80)² ≈ 1,385, quase
constante porque σ0≈σ1).

### 2.2 Payout variável independente (QUNI/QDIS): efeito desprezível

A payout fixo, n80(EV=1%)=49.418. Com q variável independente:
QUNI 49.533 (+0,23%), QDIS 49.476 (+0,12%). Em toda a grade, QUNI/QDIS
ficam **dentro de ±0,3%** do QFIX. Motivo: com E[q]=0,80 fixo, a EV não
muda e a variância só ganha o termo `p·Var(q)` — Var(q)=0,0033 (uniforme)
contra Var(r)≈0,79. **Conclusão: variar o payout sem correlação com o
acerto quase não altera o poder.** O que importa é a **covariância**,
não a variância do payout (§2.4). A p_cond necessária é idêntica à do
QFIX em todos os EVs (55,83% / 56,11% / 56,67% / 57,78%).

### 2.3 Empates — o sinal do efeito depende do que se fixa

Dois fatos que parecem contradizer-se e não se contradizem:

- **A EV fixa** (o que o teste detecta): empates **reduzem** o n
  necessário — EV=+0,5%: e=0 → 197.757; e=2% → 193.800; e=5% →
  187.865 (−5,0%). Motivo: a p_cond necessária quase não muda
  (55,83% → 55,85%), mas a variância cai com (1−e) — empates trocam
  resultados ± por zeros.
- **A p_cond fixa** (o que o operador observa): empates **aumentam** o n
  — p_cond=58%: e=0 → 2.544; e=2% → 2.596 (+2,0%); e=5% → 2.678
  (+5,3%). Motivo: a EV cai de 4,40% para 4,18% (fator 1−e).

O efeito dos empates é **pequeno (±5%)** nas duas leituras — não é ele
que decide o veredito. O erro a evitar é confundir as leituras: dizer
que "empates ajudam o poder" sem declarar "a EV fixa" é falso na
leitura por p_cond.

### 2.4 Cov(p,q)≠0 — o efeito que realmente importa

**A p_cond média fixa (58%, e=0):**

| Cenário | EV verdadeira | n_eff poder 80% | vs QFIX |
|---|---:|---:|---:|
| QFIX (referência) | +4,40% | 2.544 | — |
| QUNI / QDIS | +4,40% | 2.550 / 2.548 | +0,2% |
| **QADV** (κ=+0,6) | **+3,80%** | **3.406** | **+34%** |
| **QFAV** (κ=−0,6) | **+5,00%** | **1.983** | **−22%** |

Com a mesma taxa de acerto média (58%), a seleção adversa **corta
0,60 pp de EV** (4,40% → 3,80%) e exige **862 efetivas a mais** (+34%);
a seleção favorável faz o inverso. **A EV fixa** (tabela §2.1): QADV
exige p_cond média maior para a mesma EV (EV=+4,0%: QFIX 57,78% vs
QADV 58,11%), mas o n_eff é quase idêntico (3.080 vs 3.073) — porque,
fixada a EV, as variâncias são quase iguais. **Leitura correta: a
covariância age sobre a EV, não sobre o n diretamente.** Um candidato
avaliado só por p_cond média e payout médio pode parecer ter EV=+4,4%
e ter, de fato, +3,8% — e o teste com n=2.551 teria poder 69%, não 80%
(§8).

## 3. Grade por taxa de acerto

n_efetivo por p_cond (QFIX, e=0; CSV `sim_poder_ev_por_pcond.csv`):

| p_cond | EV (q=0,80) | n_eff poder 80% | n_eff poder 90% |
|---:|---:|---:|---:|
| 55% | **−1,00%** | — (EV≤0, sem poder) | — |
| 58% | +4,40% | 2.544 | 3.519 |
| 60% | +8,00% | 767 | 1.058 |
| 65% | +17,00% | 168 | 230 |

**p_cond=55% é abaixo do breakeven** (55,56% a q=0,80): EV negativa em
todos os cenários com payout médio 0,80 (QFIX −1,00%, QADV −1,60%,
QFAV −0,40%). Um candidato com p_cond=55% **nunca** rejeita H0 com
poder acima de α — não importa o n. A 55% só há EV positiva se o payout
médio for maior (ex.: q̄=0,90 → breakeven 52,63%, EV=+4,5%). A grade
por p_cond só faz sentido **junto** ao payout: p_cond sem q é número
órfão. Com empates a p_cond fixa, n80 sobe ~5% (e=5%: 58% → 2.678;
60% → 807; 65% → 177).

## 4. Poder por frequência — o forward de 12 meses

Poder do teste (QFIX, e=0) em função do n_efetivo disponível
(CSV `sim_poder_ev_poder.csv`):

| n_efetivo | Poder (p=58%, EV 4,4%) | Poder (p=60%, EV 8,0%) | Poder (QADV p=58%, EV 3,8%) |
|---:|---:|---:|---:|
| 100 | 0,120 | 0,219 | 0,106 |
| **166** (12 meses a 5/dia, d=10,99) | **0,152** | **0,305** | **0,132** |
| 250 | 0,190 | 0,405 | 0,162 |
| 500 | 0,291 | 0,639 | 0,241 |
| 1.000 | 0,464 | 0,885 | 0,380 |
| 2.551 | 0,801 | 0,998 | 0,693 |
| 5.000 | 0,968 | 1,000 | 0,915 |

O forward de 12 meses do candidato a 5 trades/dia entrega
n_eff≈166 (V2.1 §2.4B, divisor 10,99) — poder **15%** para a vantagem
realista de 4,4%, e **30%** mesmo para EV=8,0%. Ou seja: mesmo que o
candidato tenha vantagem real, o forward de 12 meses **não a detecta**
em 85% das vezes **se o divisor for 10,99**. Com o divisor do próprio
padrão (Especialista 1, sec1 §5), 12 meses a 5/dia dão n_eff entre 526
(rajada 1 min) e 1.899 (espaçadas) — poder para EV=4,4% entre **0,30**
e **0,69**, e para EV=2,0% entre **0,13** e **0,25** (calculados com a
fórmula da §1.2 sobre os n_eff dele). O veredito de 12 meses continua
SEM PODER para EV≤2% em qualquer padrão, e para rajadas mesmo com
EV=4,4% — mas um candidato espaçado com EV=4,4% chega a poder 0,69 em
12 meses e a 0,80 em ~1,3 ano (ver §5.2). A barreira de poder é real;
o prazo para vencê-la depende do padrão.

## 5. Calendário: tempo de coleta por frequência

Tempo para atingir n_eff(poder 80%) — QFIX, e=0 (CSV
`sim_poder_ev_calendario.csv`, 96 linhas; valores em anos):

| EV | n_eff 80% | 1 trade/dia, d=1 | 5/dia, d=1 | 5/dia, d=2,36 | 5/dia, d=10,99 | 5/dia, d=15 | 20/dia, d=10,99 |
|---|---:|---:|---:|---:|---:|---:|---:|
| +0,5% | 197.757 | 542 a | 108 a | 256 a | 1.191 a | 1.625 a | 298 a |
| +1,0% | 49.418 | 135 a | 27 a | 64 a | 298 a | 406 a | 74 a |
| +2,0% | 12.343 | 34 a | 6,8 a | 16 a | 74 a | 102 a | 19 a |
| +4,0% | 3.080 | 8,4 a | 1,7 a | 4,0 a | 19 a | 25 a | 4,6 a |

Leitura: **só EV≥4% é testável dentro de uma década**, e só com
frequência alta ou espaçamento que elimine a dependência. A 1 trade/dia,
nem EV=+4% cabe em 12 meses (8,4 anos com d=1). A 20/dia com d=10,99,
EV=+2% ainda exige 19 anos. Os números com d=10,99 a 5/dia reproduzem
a V2.1 (15,4 anos para o caso 58%: 2.544×10,99/5/365 = 15,3 anos —
a diferença de 0,1 ano é o arredondamento 2.544 vs 2.551).

### 5.2 Correção pelo divisor por padrão (Especialista 1, sec1 §5)

A tabela acima usa divisores de **espaçamento contínuo**. Para a
frequência operacional realista (5 trades/dia, padrão próprio), os
divisores empíricos do Especialista 1 (sec1 §4) mudam o calendário do
caso V2.1 (n_eff=2.551, EV=+4,4%) — valores da tabela dele, n_eff
praticamente idêntico ao 2.544 desta seção (diferença 0,3%):

| Padrão (5/dia) | Divisor | Dias p/ n_eff=2.551 | n_eff em 12 meses | Poder 12m (EV 4,4%) |
|---|---:|---:|---:|---:|
| (a) espaçadas | 0,96 | **490 (1,3 ano)** | 1.899 | 0,69 |
| (b) concentradas 2h | 1,00 | 510 (1,4 ano) | 1.824 | 0,68 |
| (b2) 2h + drift local | 1,11 | 567 (1,6 ano) | 1.641 | 0,64 |
| (d) regimes trend-foll. | 1,99 | 1.013 (2,8 anos) | 919 | 0,44 |
| (e) drift dia+semana | 2,47 | 1.259 (3,4 anos) | 740 | 0,38 |
| (c) rajadas 1–3 min | 3,30 | 1.685 (4,6 anos) | 553 | 0,31 |
| (c2) rajadas 1 min | 3,47 | 1.770 (4,8 anos) | 526 | 0,30 |
| V2.1 (×10,99, p/ comparação) | 10,99 | 5.621 (**15,4 anos**) | 166 | 0,15 |

**O que muda:** o "15,4 anos" cai para **1,3–4,8 anos** conforme o
padrão. O veredito "SEM PODER quase sempre" era artefato do 10,99
aplicado a 5/dia. **O que não muda:** (i) o requisito em observações
efetivas (n_eff≥2.551 para poder 80% a EV=4,4%) — só o multiplicador
bruto→efetivo é por padrão; (ii) para EV≤2%, mesmo o padrão espaçado
exige 6,8 anos (d=1) a 5/dia — o veredito SEM PODER continua o esperado
no forward de 12 meses; (iii) nada disto é medição em dados reais: são
números de modelo sintético, e o divisor do candidato real tem de ser
medido na sua própria sequência de trades.

## 6. Verificação por Monte Carlo (executado)

Desenho: passeio aleatório de preço (drift zero) + shift por trade
`a(q)=√15·Φ⁻¹(p_cond(q))` — cada trade tem sua probabilidade de vitória
dada pelo payout, preservando a sobreposição do preço compartilhado.
Empates sorteados independentemente do desfecho. Teste: t com
n_eff=n_bruto/divisor. R=400 caminhos por célula, seed 7
(CSV `sim_poder_ev_mc.csv`).

| Célula | Cenário | n_eff | Poder analítico | Poder MC | Dif. |
|---|---|---:|---:|---:|---:|
| M0 (nulo, p=p*) | QFIX 1 min | 1.000 | 0,050 | 0,040 | −0,010 |
| M1 | QFIX 1 min | 500 / 1.000 / 2.551 | 0,291 / 0,464 / 0,801 | 0,263 / 0,470 / 0,807 | ≤0,028 |
| M2 | QFIX 15 min | 500 / 1.000 / 2.551 | 0,291 / 0,464 / 0,801 | 0,280 / 0,422 / 0,782 | ≤0,042 |
| M3 (e=5%) | QFIX 1 min | 1.000 / 2.678 | 0,448 / 0,800 | 0,500 / 0,805 | ≤0,052 |
| M4 | QUNI 1 min | 1.000 / 2.551 | 0,463 / 0,800 | 0,537 / 0,765 | ≤0,074 |
| M5 | QADV 1 min | 1.000 / 2.551 / 3.406 | 0,380 / 0,693 / 0,800 | 0,400 / 0,725 / 0,792 | ≤0,032 |
| M6 (EV=1%) | QFIX 15 min | 5.000 / 10.000 | 0,196 / 0,298 | 0,180 / 0,300 | ≤0,016 |

**Veredito do MC:** nenhuma divergência sistemática. Desvio médio
≈ +0,002; desvio máximo 0,074 (M4, n=1.000) — compatível com o erro de
Monte Carlo (SE ≈ 0,02–0,025 por célula, R=400; 16 células, alguns
desvios de ~2–3 SE são esperados). O tamanho empírico (M0: 0,040 vs
0,050 nominal) confirma que o teste com n_eff **mantém α** sob a
dependência de sobreposição — o que o teste com n bruto não faz
(V2.1 §2.2: cobertura de 37% para IC 90% nominal). A fórmula analítica
de poder está validada para uso nas tabelas de decisão; o MC não foi
rodado para n_eff>10.000 (custo computacional) — esses valores são
analíticos, não executados.

## 7. Onde o 2.551 se mantém, onde cresce e onde cai

| Condição | n_eff (poder 80%) | vs 2.551 |
|---|---:|---:|
| Caso V2.1 exato (q=0,80 fixo, p=58%, e=0) | **2.551** (2.544 analítico) | — (âncora) |
| Payout variável independente (QUNI/QDIS, p=58%) | 2.548–2.550 | **mantém** (±0,2%) |
| Empates e=2% / 5% (p=58% fixo) | 2.596 / 2.678 | cresce +2% / +5% |
| Seleção adversa QADV (p̄=58%) | 3.406 | **cresce +34%** |
| Seleção favorável QFAV (p̄=58%) | 1.983 | cai −22% |
| EV=+2,0% (p=56,67%) | 12.343 | cresce ×4,8 |
| EV=+1,0% (p=56,11%) | 49.418 | cresce ×19,4 |
| EV=+0,5% (p=55,83%) | 197.757 | cresce ×77,5 |
| EV=+8,0% (p=60%) | 767 | cai ×0,30 |
| EV=+17% (p=65%) | 168 | cai ×0,066 |
| Poder 90% em vez de 80% (qualquer EV) | ×1,385 | cresce +38% |

**Síntese:** o 2.551 é robusto a payout variável independente e a
empates, frágil à covariância payout×acerto, e dominado pela EV: ele é
o n para EV≈4,4%, não um número universal. Qualquer discussão de "n
suficiente" sem declarar a EV alvo é vazia.

## 8. Comparação didática — o erro do binomial com payout médio

O que o teste binomial (p0=55,56%, p1=p̄, payout médio 0,80) **alegaria**
vs o poder real do teste de EV (CSV `sim_poder_ev_didatico_binomial.csv`):

| Cenário (p̄=58%) | EV verdadeira | n que o EV-test exige (80%) | Poder que o binomial alega nesse n | Poder real do EV-test em n=2.551 |
|---|---:|---:|---:|---:|
| QUNI | +4,40% | 2.550 | 0,795 (≈correto) | 0,800 |
| QDIS | +4,40% | 2.548 | 0,793 (≈correto) | 0,800 |
| **QADV** | **+3,80%** | **3.406** | **0,888 (superestima)** | **0,693** |
| **QFAV** | **+5,00%** | **1.983** | **0,702 (subestima)** | **0,880** |

Sob seleção adversa, o binomial recomendaria 2.551 trades alegando
poder ~80–89%, quando o poder real é **69%** — o candidato seria
aprovado como "testado" sem estar. Sob seleção favorável, o erro é o
inverso (exigiria n demais). Com payout independente, o binomial quase
acerta — o que o torna **mais perigoso**: ele parece funcionar nos casos
fáceis e falha silenciosamente no caso que importa (Cov≠0). Esta é a
demonstração pedida pelo Atlas de por que o teste de EV não pode ser
substituído pelo binomial.

## 9. Divisores de dependência usados — e confronto com o Especialista 1

Divisores **deste rascunho** (CSV `sim_poder_ev_divisores.csv`), derivados
da fórmula de correlação da V2.1 §2.1 `ρ(k)=(2/π)·arcsin((15−k)/15)`,
D=15 min, para **espaçamento contínuo** entre decisões:

| Espaçamento entre decisões | Divisor d | Origem |
|---:|---:|---|
| 1 min (contínuo) | **10,99** | V2.1 §2.1, executado (reproduzido pelo Esp. 1, R0) |
| 2 min | 5,59 | derivado da mesma fórmula |
| 5 min | 2,36 | derivado da mesma fórmula |
| ≥15 min (não-sobrepostas) | **1,00** | V2.1 §2.1, executado (corr lag-1 0,0010) |
| conservador | 15,00 | V2.1 §2.1 (n/15) |

**Confronto com o Especialista 1 (sec1 §4–§5, lido).** Os divisores
empíricos dele são por **padrão de operação a 5 trades/dia** (não por
espaçamento contínuo), e por isso não são o mesmo objeto que os da tabela
acima — mas são consistentes com ela em magnitude e a confirmam onde se
sobrepõem:

| Padrão do Esp. 1 (5/dia) | Divisor empírico dele | Correspondente aqui |
|---|---:|---|
| (a) espaçadas / (b) 2h / (d2) dir. aleatória | 0,96 / 1,00 / 0,97 | d=1,00 (≥15 min) — **confirma** |
| (b2) 2h + drift local | 1,11 | entre 1,00 e 2,36 — sem equivalente contínuo |
| (e) drift dia+semana | 2,47 | ≈ d=2,36 (espac. 5 min) — coincidência numérica, mecanismos diferentes |
| (d) regimes trend-following | 1,99 | sem equivalente contínuo (dependência de regime, não de sobreposição) |
| (c) rajadas 1–3 min / (c2) 1 min | 3,30 / 3,47 | entre 2,36 (5 min) e 5,59 (2 min) — **ordem de grandeza confirma** |

Três pontos do sec1 que afetam esta seção: **(i)** o 10,99 é exato para
decisão contínua a cada minuto (R0 reproduzido até a 4ª casa) e superestima
a dependência em **todos** os padrões de 5/dia (3,2×–11×) — por isso a
§5.2 corrige o calendário da V2.1; **(ii)** espaçar elimina a dependência
de sobreposição, **não** a de componentes compartilhados (drift dia/semana,
regime alinhado): (e) dá d=2,47 com trades perfeitamente espaçados — o
divisor 1,00 só vale no modelo base sem drift; **(iii)** o corte do
correlograma por significância individual **falha sob decaimento lento**
(sec1 §3.7: em (d), F_trunc=1,74 vs divisor empírico 1,99) — lição para a
medição futura: o divisor empírico (variância entre réplicas) tem de
acompanhar o correlograma como checagem obrigatória. Os divisores
derivados desta seção não usam truncamento (soma analítica exata até o
lag 14), por isso não sofrem esse viés — mas qualquer medição futura
pelo método do correlograma sofre.

**O que prevalece:** para decisões contínuas com espaçamento fixo, os
divisores desta tabela; para padrões de ~5/dia, os divisores empíricos do
Especialista 1 (sec1 §4). Nenhum fator fixo — nem 10,99, nem 15, nem 3,5 —
substitui a medição no padrão do candidato real.

## 10. Limitações

1. **Aproximação normal:** as tabelas de n_eff usam a aproximação normal
   com crítico t; o erro medido na âncora é <0,3% em n, mas cresce para
   n_eff pequeno (<100) e EV muito pequena — onde a discretização do
   teste exato domina. Os valores de n_eff>10.000 são analíticos, não
   executados por MC.
2. **Modelo base de dependência:** sobreposição de 15 min com incrementos
   i.i.d. gaussianos, drift zero, sem dependência além da expiração
   (regimes, persistência de sinal, divergência de corretora). Fora dele,
   o divisor real é **maior** que 10,99 e desconhecido — deve ser medido
   (Especialista 1, sec1). Os divisores intermediários derivados (2,36 e
   5,59) são analíticos, não executados; a fórmula `ρ(k)` vale para
   p_cond=0,50 e drift zero — com p_cond≠0,50 exige bivariada não-centrada.
   E o corte do correlograma por significância individual subestima o
   divisor sob decaimento lento (sec1 §3.7: F_trunc=1,74 vs empírico 1,99
   em regimes) — qualquer medição futura pelo correlograma precisa da
   checagem pelo divisor empírico.
3. **Payout e empates hipotéticos:** as distribuições QUNI/QDIS/QADV/QFAV
   e e=2%/5% são hipóteses declaradas, não medições. O κ=±0,6 é
   ilustrativo: a covariância real pode ser maior, menor ou de outro
   sinal — e o n_eff se move com ela (§2.4). Sem medição de payout por
   operação, nenhum n desta grade é aplicável a um candidato real.
4. **Empates independentes:** o modelo trata o empate como sorteio
   independente do desfecho latente (P(vitória)=(1−e)·p_cond). Se empates
   se concentrarem perto do strike (o caso real — V2.1 §1), a variância
   e a EV mudam; o efeito é de 2ª ordem para e≤5%, mas não foi modelado.
5. **Estacionariedade:** EV, p_cond, q e e constantes no tempo. Com
   regimes, o poder efetivo cai (a variância entre regimes soma à
   variância dentro) — o teste agregado superestima o poder. É por isso
   que o C-OP2 exige n_efetivo por regime (§11).
6. **MC com R=400:** SE ≈ 0,02–0,025 por célula; diferenças <0,05 entre
   analítico e MC não são distinguíveis de ruído. O estudo de cobertura
   completo (R≥1.000, 12 meses, 9 cenários) é objeto da V2.1 §4.4, não
   desta seção.
7. **Teste unilateral, α=5% fixo:** bicaudal exigiria n ~27% maior
   (V2.1 §2.4B: 3.240 vs 2.551). Se o Atlas exigir bicaudal, toda a
   grade deve ser recalculada — os fatores de escala são os mesmos, mas
   os números absolutos mudam.

## 11. Decisões recomendadas e alterações na V2/V2.1

**D2.1 — O piso de poder do C-OP3 passa a ser expresso por EV, não por
p_cond.** Reescrever a interface do C-OP3 (V2.1 §2.4B): "n_eff ≥ 2.551"
vale **apenas** para EV≈+4,4% (p_cond=58% a q=0,80, e=0). A especificação
deve trazer a grade da §2.1 (EV 0,5/1/2/4% → n_eff) e exigir que o
candidato declare sua EV alvo **antes** do forward — sem EV declarada,
não há n suficiente definível.

**D2.2 — Cov(p,q) passa a ser medição obrigatória.** Antes de qualquer
veredito de poder, medir a covariância entre payout realizado e acerto
por operação (e por direção CALL/PUT). Se Cov<0 com magnitude material,
o n_eff deve ser recalculado com a EV efetiva (§2.4) — usar p_cond média
e payout médio é o erro demonstrado na §8.

**D2.3 — Status SEM PODER-OPERACIONAL: quando é o veredito esperado.**
Manter a regra da V2.1 §2.4B: abaixo do n_eff(poder 80%) para a EV
declarada, o status é SEM PODER-OPERACIONAL. Com os números desta seção
**e** os divisores do Especialista 1, isso será o resultado esperado do
forward de 12 meses para EV≤2%/aposta em qualquer padrão, e para
padrões de rajada mesmo com EV≈4,4% — mas **não** para um candidato
espaçado com EV≈4,4%, que atinge poder 0,69 em 12 meses e 0,80 em
~1,3 ano. A especificação deve dizer isso por padrão e por EV, para que
"sem poder" não seja lido nem como fracasso do candidato nem como
veredito universal.

**D2.4 — Divisores por padrão entram na especificação como tabela
dupla.** Adotar (i) a tabela de espaçamento contínuo da §9
(1,00 / 2,36 / 5,59 / 10,99 / 15,00) e (ii) a tabela por padrão de 5/dia
do Especialista 1 (sec1 §4: 0,96–3,47), com a origem de cada divisor —
e medir o divisor no padrão do candidato real antes de qualquer
veredito de poder.

**D2.5 — Bicaudal vs unilateral a decidir pelo Atlas.** Toda a grade
assume unilateral α=5% (mesma hipótese da V2.1). Se o Atlas exigir
bicaudal, multiplicar os n_eff por ~1,27 e reemitir as tabelas.

## Apêndice A — Reprodutibilidade

- Script: `docs/v2.2/scripts/sim_poder_ev.py` (material de análise, não
  código de produção). Log: `docs/v2.2/logs/sim_poder_ev.log` (104,6 s).
- Comando: `~/workspace/orion/.venv/bin/python
  docs/v2.2/scripts/sim_poder_ev.py` (a partir de `~/workspace/orion`).
- Ambiente: Python 3.12.3, numpy 2.5.5. Seed mestra **7** (mesma da V2.1).
  Sem scipy: quantil t implementado no script (beta incompleta, verificado
  na §1.1). HEAD 104bc33; B0 não autorizada; nenhum arquivo existente
  alterado; nenhum commit; nenhum acesso ao holdout.
- CSVs (todos em `docs/v2.2/results/`):
  - `sim_poder_ev_divisores.csv` — divisores por espaçamento (5 linhas).
  - `sim_poder_ev_nefetivo.csv` — grade por EV (60 linhas).
  - `sim_poder_ev_por_pcond.csv` — grade por p_cond (60 linhas).
  - `sim_poder_ev_poder.csv` — poder vs n_eff (45 linhas).
  - `sim_poder_ev_didatico_binomial.csv` — erro do binomial (4 linhas).
  - `sim_poder_ev_mc.csv` — Monte Carlo vs analítico (16 linhas).
  - `sim_poder_ev_calendario.csv` — tempo de coleta (96 linhas).

## Apêndice B — Fórmulas de referência

```
r_i ∈ {+q_i, −1, 0};  E[r] = (1−e)·(E_q[p(q)(1+q)] − 1)
p_cond* = 1/(1+q)  (breakeven por nível de payout)
Var(r) = (1−e)·E_q[p(q)q² + 1 − p(q)] − E[r]²
poder(n_eff) = 1 − Φ((t_{0,95}·σ0 − μ√n_eff)/σ1)
n_eff(80%) ≈ ((1,6449·σ0 + 0,8416·σ1)/μ)²   [z; com crítico t, +<0,3%]
ρ(k) = (2/π)·arcsin((15−k)/15);  d(s) = 1 + 2·Σ_{j≥1} ρ(j·s)
```
