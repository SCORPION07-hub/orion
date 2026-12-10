# PROPOSTA ORION — OPÇÕES BINÁRIAS — V2

**Documento:** `docs/PROPOSTA_ORION_OPCOES_BINARIAS_V2.md`
**Status: RASCUNHO — PROPOSTA, NÃO APROVADA. Trabalho exclusivamente documental.**
**Data:** 09/12/2026. **Base:** V1 (`docs/PROPOSTA_ORION_OPCOES_BINARIAS.md`, HEAD `104bc33`) e as
determinações do Atlas de 09/12/2026 sobre a V1 (revisão repassada pelo Kaua).
**Montagem:** consolidação dos cinco rascunhos de especialistas (`/tmp/v2/01_empate.md`,
`02_r1_binario.md`, `03_precos_execucao.md`, `04_estatistica_dependencia.md`,
`05_sequencia_escopo.md`), com verificação independente dos números-chave pelo montador
(ver Apêndice de verificação).

---

# 0. Capa — o que a V2 é, o que mudou, status e notação

## 0.1 O que a V2 é

Esta V2 é a **revisão da V1 por determinação do Atlas**. A V1 propôs o novo ORION de opções
binárias (13 componentes, 10 regras fundamentais, plano B0–B6). O Atlas, ao revisar a V1,
aprovou a **direção** e identificou **6 problemas + 1 decisão de escopo** que impedem a V1 de
ser uma especificação final. Esta V2 corrige esses problemas — e só esses problemas, mais os
erros internos da V1 que os especialistas encontraram no caminho — sem reescrever o desenho
que o Atlas aprovou em direção.

A V2 **não** é uma nova proposta de arquitetura. Os 13 componentes, as 10 regras
fundamentais, o ciclo observar → analisar → executar/simular → avaliar → guardar → aprender
→ validar → evoluir, e a camada 13 isolada de integração com corretoras permanecem os da V1,
com as correções listadas em (a). O que a V2 muda é: a matemática do empate (§1), o R1
binário (§2), o modelo de preços e execução (§3), a estatística sob dependência (§4), a
sequência de validação (§5) e o escopo/reaproveitamento (§6).

## 0.2 O que mudou em relação à V1 (resumo)

| # | Item da V1 | Mudança na V2 | Seção |
|---|---|---|---|
| 1 | Fórmula do empate §9.1, l. 967: `(1−e)/(1+q)` como limiar da probabilidade condicional | Corrigida: `(1−e)/(1+q)` é o limiar de `p_all`; o limiar de `p_cond` é `1/(1+q)`, inalterado por `e` | §1 |
| 2 | R1: §9.6, l. 1028, reaproveita `generate_random_entries()` | Substituída: gerador novo `strategies/r1_binary.py`, sobreposição permitida; R1 complementar, nunca substituto do teste de expectativa | §2 |
| 3 | Simulador liquida "no fechamento de `t+15`" sem dizer de quem é o preço | Modelo de 4 preços com timestamps; entrada no fechamento da vela + expiração 15 velas depois é hipótese de simulação, não contrato de corretora; M1 sozinho não comprova preço de execução em segundos | §3 |
| 4 | Bootstrap mensal mantido como método (V1 §9.6; F5 §7.3) | Mensal NÃO aprovado como definitivo; 10 métodos comparados; cobertura demonstrada por simulações controladas; nenhum método escolhido nesta V2 | §4 |
| 5 | Payout variável tratado por payout médio / binomial agregado | Proibido como critério: EV por retorno por operação `r_i`, payout por operação; erro do payout médio = `Cov(p_cond, q)` exatamente | §4.6 |
| 6 | B6 só após B5, com "≥ 1 mês de divergência medida" | B6a (observação) começa em B4, em paralelo ao forward; B6b (validação prospectiva) após B5, com critérios C-OP1–C-OP9; B5 produz `APROVADO-EM-REFERÊNCIA`, só B6b produz `APROVADO-OPERACIONAL` | §5 |
| 7 | Margem de 2 pp como margem de decisão | 2 pp passa a ser margem **residual**: margem operacional `M_total = 2 pp + C_div + C_payout + C_lat`, com termos medidos | §5.5 |
| 8 | EUR/USD como universo inicial (V1 §9.2) | Segunda entrada com gate G-EUR (B0, sonda de 28 dias); universo inicial: BTC/ETH via Coinbase | §5.7, §6.1 |
| 9 | Correção indiscriminada dos 127 problemas | Mapeamento: 111 em escopo (G1–G10), 16 fora de escopo (G11–G12); só se corrige o que afeta componentes realmente reaproveitados ou a nova arquitetura | §6.2 |
| 10 | Critérios §11 sem rótulo referência/operacional | Critérios reescritos com rótulo `[REFERÊNCIA]` / `[OPERACIONAL]` / `[INFRA]` em cada item; rótulo obrigatório em todo relatório | §5.7, §5.9 |
| 11 | Regra 6 / vocabulário de AGUARDAR: `entrada_perdida_latencia` ausente do vocabulário fechado | Incluído no vocabulário fechado, com significado distinto de `latencia_acima_da_janela` | §3.2 |
| 12 | Expiração rolante (regra 3) e boundaries de 15 min (N-04b) recomendadas em lugares diferentes | Tensão registrada como divergência aberta (DV-V2-02); padrão `rolante`, sensibilidade boundary obrigatória a partir de B3 | §3.4.6, §13 |

## 0.3 Status

- **Direção do novo ORION: APROVADA pelo Atlas.**
- **Esta V2 como especificação final: NÃO APROVADA.** É rascunho para revisão do Atlas.
- **B0: NÃO AUTORIZADA.** Nada de B0 começa sem a aprovação desta V2 por Kauã/Atlas.
- **Fase 4 spot: SUSPENSA** (não cancelada). Nada implementado, nada apagado.
- **Nada foi implementado, nada foi commitado, o holdout não foi acessado, a V1 foi preservada.**
  Ver declaração final ao fim deste documento.

## 0.4 Convenção de notação (fixa em TODO o documento)

Nenhum trecho deste documento usa `p` ambíguo. As definições abaixo valem em todas as
seções, tabelas, critérios e testes. Qualquer função, campo de banco, registro de hipótese
ou saída de teste que carregue uma taxa de acerto deve ter o sufixo `_cond` ou `_all` no
nome; um campo chamado apenas `win_rate` ou `p` é um defeito de contrato.

| Símbolo | Definição | Leitura |
|---|---|---|
| `q` | Payout da aposta (ex.: `q = 0,80` = 80%). Com payout variável, `q_i` é o payout da aposta `i` | Retorno em stakes se a aposta vencer |
| `e` | `P(empate)` — frequência de empates sobre todas as operações | Empate = liquidação exatamente igual ao strike |
| `p_cond` | `P(vitória \| sem empate)` — taxa de acerto sobre os trades **decisivos** apenas | Denominador exclui empates |
| `p_all` | `P(vitória sobre todas as operações)` — empates incluídos no denominador | `p_all = p_cond · (1 − e)` |
| `p*` | Breakeven **condicional** a payout fixo: `p* = 1 / (1 + q)` | Comparar somente com `p_cond` |
| `p*_cond` | Igual a `p*`: `1 / (1 + q)` | Limiar de `p_cond` |
| `p*_all` | `(1 − e) / (1 + q)` | Limiar de `p_all` |
| `EV` | Expectativa por unidade de stake: `EV = (1 − e) · [p_cond · (1 + q) − 1]` | Em stakes por aposta |
| `r_i` | Retorno da aposta `i`: `+q_i` (vitória), `−1` (derrota), `0` (empate com reembolso) | Unidade de observação do bootstrap |
| `n` | Nº bruto de apostas | Nunca confundir com amostra independente |
| `n_efetivo` | Nº efetivo de observações independentes (≈ `n / 11` no modelo base, D = 15 min; ver §4.1) | O que decide poder e IC |
| `d_entrada`, `d_liq` | Divergências em bps na entrada e na liquidação (ver §3.1.3) | Sinal importa; adverso depende da direção |
| `Δd` | Variação da divergência entre entrada e expiração: `d(exp) − d(ent)` | Só `Δd` vira trades (§5.5.2) |

**Rótulos de resultado (obrigatórios, ver §5.9):** `[REFERÊNCIA]` — preço de referência,
payout assumido, sem latência real; `[OPERACIONAL]` — preço real de corretora, payout
realizado por aposta, latência medida; `[OPERACIONAL — diagnóstico]` — medição de B6a sem
veredito. Vereditos sempre qualificados: `APROVADO-EM-REFERÊNCIA (B5)`,
`REPROVADO-EM-REFERÊNCIA (B5)`, `APROVADO-OPERACIONAL (B6b)`, `REPROVADO-OPERACIONAL (B6b)`,
`SEM PODER-OPERACIONAL`.

**Como ler este documento.** As seções §1–§6 são o conteúdo técnico. As seções (a)–(f)
são a consolidação para decisão: (a) o que foi corrigido, (b) o que se recomenda decidir,
(c) o que continua sem resposta, (d) como cada decisão será demonstrada, (e) os novos
riscos, (f) o diagrama e o plano atualizados. A seção §13 registra todas as divergências
— com a V1, entre os rascunhos e internas à V1 — sem escondê-las. O Apêndice registra o
que foi verificado, como, e o que não foi verificado.

---

# 1. Fórmula de empate (tie = reembolso)

**Objeto da correção:** V1 §9.1, parágrafo "Com empate (tie = reembolso)" (l. 967) e
Apêndice B. **Veredito sobre o Atlas:** o Atlas estava certo; a derivação independente
abaixo confirma a correção dele. **Veredito sobre a V1:** a V1 errou no rótulo, não na
álgebra — a fórmula `(1−e)/(1+q)` existe e está correta, mas é o limiar de `p_all`, não de
`p_cond`.

## 1.1 Definições

Uma aposta binária High/Low com stake unitário tem exatamente três desfechos mutuamente
exclusivos:

| Desfecho | Probabilidade | Retorno por unidade de stake |
|---|---|---|
| Vitória | `p_all` | `+q` |
| Derrota | `l = 1 − p_all − e` | `−1` (perde o stake) |
| Empate (tie, reembolso) | `e` | `0` (stake devolvido) |

Relação entre as duas taxas de acerto (lei da probabilidade total, pois vitória implica
não-empate):

```
p_all = p_cond · (1 − e)          ⟺          p_cond = p_all / (1 − e)     (para e < 1)
```

Consequência imediata: `p_all ≤ p_cond`, com igualdade só quando `e = 0`. As duas
quantidades **não** são intercambiáveis, e a diferença cresce com `e`.

## 1.2 Derivação da expectativa

**Em função de `p_all` (todas as operações):**

```
EV = p_all · q − l = p_all · q − (1 − p_all − e) = p_all · (1 + q) − (1 − e)   … (I)
EV = 0  ⟺  p_all* = (1 − e) / (1 + q)                                        … (II)
```

**Em função de `p_cond` (só trades decisivos):** substituindo `p_all = p_cond · (1 − e)`
em (I):

```
EV = (1 − e) · [p_cond · (1 + q) − 1]                                        … (III)
EV = 0  ⟺  p_cond* = 1 / (1 + q)                                             … (IV)
```

O fator `(1 − e)` **cancela** na condição de equilíbrio condicional. Ele sobrevive apenas
como fator multiplicativo da magnitude da EV: `EV = (1 − e) · EV_cond`, onde `EV_cond` é
a expectativa por trade decisivo. Um empate é um trade que não aconteceu economicamente —
ele não paga nem cobra nada, então não pode mudar *qual* taxa de acerto entre os trades
que de fato pagam/cobram é necessária para empatar; ele só reduz *quantas* vezes por trade
iniciado o jogo decisivo é jogado. Aplicar `(1 − e)` ao limiar condicional é contar o
empate duas vezes.

**Onde exatamente a V1 errou.** A frase da V1 §9.1 (l. 967):

> "se `p_empate = e`, a fórmula vira `p > (1 − e)/(1 + q)` para a probabilidade condicional
> de acerto dado não-empate"

atribui a fórmula correta à definição errada. Ela é o limiar de `p_all` (II), não de
`p_cond` (IV).

**Gravidade:** a fórmula errada é *mais permissiva* que a correta quando aplicada a
`p_cond` (pois `(1−e)/(1+q) < 1/(1+q)`). Ela aprovaria estratégias perdedoras — caso
concreto T-06 (§1.7): `p_cond = 54%`, payout 80%, `e = 5%` passa pelo limiar da V1
(52,78%) mas tem EV de **−2,66% por trade**. O erro não é cosmético: é um falso positivo
sistemático, cuja severidade cresce com `e`.

**Texto substituto para a V1 §9.1 (a constar como correção):**

> Com empate (tie = reembolso) e `e = P(empate)`: o limiar condicional é inalterado,
> `p_cond* = 1/(1+q)`; o limiar sobre todas as operações é `p_all* = (1−e)/(1+q)`; e a
> expectativa por trade é `EV = (1−e)·[p_cond·(1+q) − 1]`, isto é, a EV por trade decisivo
> multiplicada pela fração de trades decisivos. As duas definições de `p` nunca devem ser
> comparadas ao mesmo limiar.

## 1.3 Pontos de equilíbrio corrigidos

| Quantidade | Definição | Limiar de equilíbrio (EV = 0) | Depende de `e`? |
|---|---|---|---|
| `p_cond*` | P(vitória \| sem empate) | `1 / (1 + q)` | **Não** |
| `p_all*` | P(vitória sobre todas as operações) | `(1 − e) / (1 + q)` | **Sim** |
| EV por trade (em `p_cond`) | — | `EV = (1 − e)·[p_cond·(1 + q) − 1]` | Sim (magnitude) |
| EV por trade (em `p_all`) | — | `EV = p_all·(1 + q) − (1 − e)` | Sim |

Fórmulas gerais: `p_cond* = 1/(1+q)`; `p_all* = (1−e)/(1+q) = p_cond* · (1−e)`;
`EV = (1−e)·(p_cond − p_cond*)·(1+q) = (p_all − p_all*)·(1+q)`. **Caso limite `e → 0`:**
as duas fórmulas colapsam na versão sem empate — qualquer implementação deve satisfazer
esse limite como teste de sanidade (T-01).

**Outras tie rules.** Com tie rule `perda`, o equilíbrio é `p_all > 1/(1+q)` sem correção
(o empate já é derrota). Com `vitoria`, `p_all + e > 1/(1+q)`. A tie rule padrão da V2
continua `reembolso` (ver §3.4.1), a verificar por corretora.

## 1.4 Exemplos numéricos

### 1.4.1 Tabela de limiares: payouts × frequência de empate

`p_cond*` é constante por linha (não depende de `e`); `p_all*` cai com `e`.

| Payout q | `p_cond*` = 1/(1+q) | `p_all*` e=0% | `p_all*` e=1% | `p_all*` e=5% | `p_all*` e=10% | `p_all*` e=20% |
|---|---|---|---|---|---|---|
| 70% | **58,8235%** | 58,8235% | 58,2353% | 55,8824% | 52,9412% | 47,0588% |
| 80% | **55,5556%** | 55,5556% | 55,0000% | 52,7778% | 50,0000% | 44,4444% |
| 85% | **54,0541%** | 54,0541% | 53,5135% | 51,3514% | 48,6486% | 43,2432% |
| 90% | **52,6316%** | 52,6316% | 52,1053% | 50,0000% | 47,3684% | 42,1053% |

Leitura: a payout 80% e `e = 10%`, basta vencer **50,00% de todas** as operações para
empatar — mas isso **não** significa que basta acertar 50% dos trades decisivos; significa
que, dos 90% decisivos, é preciso acertar 55,56% deles (`0,50 / 0,90 = 0,5556`).
Confundir as duas leituras é o erro da V1.

### 1.4.2 EV por trade em cenários concretos

| Cenário | `p_cond` | q | e | `p_all` | EV / trade | Veredito |
|---|---|---|---|---|---|---|
| Referência V1 (sem empate) | 53% | 80% | 0% | 53,00% | **−4,60%** | Perdedora |
| Exemplo pedido | 58% | 80% | 5% | 55,10% | **+4,18%** | Vencedora |
| Mesmo, sem empate | 58% | 80% | 0% | 58,00% | +4,40% | Vencedora |
| Empate alto | 58% | 80% | 20% | 46,40% | +3,52% | Vencedora (EV menor) |
| Armadilha da V1 (§1.7 T-06) | 54% | 80% | 5% | 51,30% | **−2,66%** | Perdedora — V1 aprovaria |
| Vencedora rejeitada (§1.7 T-07) | 58% | 80% | 10% | 52,20% | **+3,96%** | Vencedora — limiar sem empate reprovaria |
| Limiar exato | 55,5556% | 80% | 10% | 50,00% | 0,00% | Empate exato |

Detalhe do exemplo pedido: `p_cond = 58%`, payout 80%, `e = 5%` →
`EV = 0,95 · (0,58 · 1,8 − 1) = 0,95 · 0,044 = +4,18%` por trade. Sem empates seria
`+4,40%`: os 5% de empates custam `0,22 pp` de EV por trade iniciado — pouco em
magnitude, zero em limiar.

### 1.4.3 O que muda quando empates são frequentes

1. **EV por trade cai** na proporção `(1 − e)`: com `e = 20%`, uma estratégia com
   `p_cond = 58%` a payout 80% rende `+3,52%` em vez de `+4,40%` por trade iniciado
   (−20%). A estratégia continua vencedora, mas o lucro por trade iniciado é menor.
2. **Kelly:** a fração ótima de Kelly, expressa em `p_cond`, **não depende de `e`**:
   `f* = [p_cond·(1+q) − 1]/q`. Exemplo: `p_cond = 60%`, payout 80% → `f* = 10,0%` do
   bankroll por trade, qualquer que seja `e`. Mas a **taxa de crescimento logarítmica
   por trade** é multiplicada por `(1−e)`: com `e = 10%`, o crescimento por trade cai de
   `0,4032%` para `0,3629%` no exemplo acima (verificado numericamente pelo montador).
   Consequência: o stake por trade não muda, mas o crescimento por unidade de tempo cai —
   e qualquer dimensionamento de banca que ignore `e` superestima o crescimento.
3. **Número de trades necessários:** poder estatístico depende do número de trades
   **decisivos**. Para obter `n_dec` trades decisivos são necessários `n_dec/(1−e)`
   trades totais. Ex.: para 2.700 apostas decisivas: `e = 0% → 2.700`; `e = 5% → 2.842`;
   `e = 10% → 3.000`; `e = 20% → 3.375` trades. Ignorar `e` no cálculo de amostra é
   subdimensionar o experimento.
4. **Tempo até o veredito:** como os empates não contam como evidência de acerto, um `e`
   alto alonga o calendário de coleta para o mesmo poder — somado ao limite duro de 12
   meses de forward, empates frequentes são um custo de tempo, não um viés no limiar.

## 1.5 Verificação por recálculo

### 1.5.1 Tabela de payout da V1 — CONFERE integralmente

| Payout | Recalculado | Valor na V1 (§9.1 / Ap. B) | Confere? |
|---|---|---|---|
| 60% | 62,5000% | 62,5% | Sim |
| 70% | 58,8235% | 58,8% | Sim |
| 75% | 57,1429% | 57,1% | Sim |
| 80% | 55,5556% | 55,6% | Sim |
| 85% | 54,0541% | 54,1% | Sim |
| 90% | 52,6316% | 52,6% | Sim |
| 95% | 51,2821% | 51,3% | Sim |

Nenhum valor da tabela de payout da V1 estava errado. O erro da V1 é **só** no parágrafo
do empate (§9.1, l. 967), não na tabela. (Recálculo independente do montador: ver Apêndice.)

### 1.5.2 Exemplo 53% de acerto a payout 80% — CONFERE, com o nulo corrigido

- **EV:** `0,53 · 1,8 − 1 = −0,046` → **−4,6% por aposta**. Confere com a V1.
- **p-valor sob o nulo errado `p0 = 0,5`, n = 1.000, k = 530:** `p = 0,0310` (exato) —
  confere com a V1 (`p = 0,031`).
- **p-valor sob o nulo correto `p* = 1/1,8 = 0,555556`, n = 1.000, k = 530:**
  `p = 0,9512` (exato) — confere com a V1 (`p = 0,95`).

Interpretação: sob o nulo correto, observar 530 acertos em 1.000 é um resultado
**abaixo** da mediana do nulo (esperado: 555,6 acertos) — não há a menor evidência de
vantagem; o p-valor de 0,95 diz que 95% das amostras sob o nulo teriam **pelo menos**
530 acertos. O nulo `p0 = 0,5` fabricava significância (0,031) para uma estratégia que
perde 4,6% por aposta. É o defeito N-BIN-06/07 da V1, confirmado numericamente.

## 1.6 Como a frequência de empates será MEDIDA (B0) — não assumida

`e` é um parâmetro empírico, não uma hipótese. Procedimento obrigatório na fase B0, por
célula (ativo × expiração), antes de qualquer critério usar `e`:

1. **Definição operacional de empate:** trade em que o preço de liquidação é **exatamente
   igual** ao strike, após a normalização canônica da série (`−0.0` normalizado, mesma
   precisão decimal da fonte, sem arredondamento intermediário). A definição exata de
   igualdade (comparação de floats vs. comparação em inteiros de menor unidade monetária)
   deve ser pré-registrada em `criterios-bin-v1` — comparação de floats sem tolerância
   declarada é um defeito latente.
2. **Contagem:** sobre a série M1 de desenvolvimento congelada, para cada ativo e cada
   expiração candidata (5/10/15 min): `ê = nº de empates / nº de trades simulados`.
   Registrar também o nº de trades decisivos `n_dec = n·(1−ê)`.
3. **Incerteza:** intervalo de confiança de Wilson (95%) para `ê` em cada célula. Células
   com `n` pequeno têm IC largo — e o IC largo **é** o resultado (não se assume `e = 0`
   por falta de dados).
4. **Limiar de materialidade:** `e` é material quando o limite superior do IC de Wilson
   excede **1%** (mantido o limiar da V1, agora com IC em vez de estimativa pontual).
   Abaixo disso, o critério pode usar as fórmulas sem empate, **mas** o código continua
   registrando `e` e usando as fórmulas gerais — a simplificação é de apresentação, nunca
   de implementação.
5. **Se `e` for maior que o suposto** (ex.: `ê` com IC inferior acima de 5% numa célula):
   **revisão de critérios, não ajuste silencioso**. Concretamente: (a) recalcular `p_all*`
   e as EVs esperadas da célula com o `ê` medido; (b) recalcular os tamanhos de amostra
   (divisão por `1−ê`); (c) reavaliar se a expiração/ativo continua viável no plano
   (empates muito frequentes podem indicar granularidade de preço grossa demais para a
   expiração); (d) registrar a revisão como nova versão de `criterios-bin-v1` com aprovação
   humana. **Nunca** ajustar `e` no código sem mudar a versão dos critérios e sem registrar
   o motivo.
6. **Monitoramento contínuo:** `e` passa a ser métrica de boletim do monitor (componente 12)
   por célula, com alerta se `ê` sair do IC medido em B0 — deriva de `e` é sinal de mudança
   de regime de preços ou de regra de liquidação, não ruído a ignorar.

## 1.7 Casos de teste conceituais (contrato: as duas definições nunca se misturam)

Convenção: `EV` em % por unidade de stake; veredito `APROVAR` significa `EV > 0` com o
limiar correto; `q = 0,80` salvo indicação contrária. Cada caso é um teste que deve
existir em `tests/test_binary_ev.py` (nome a confirmar na implementação) e falhar se o
código trocar `p_cond` por `p_all` ou aplicar o limiar errado.

| # | Nome | Entradas | Saída esperada | O que detecta se o código trocar as definições |
|---|---|---|---|---|
| T-01 | `e_zero_colapsa` | `p_cond = 0,58; e = 0; q = 0,80` | `EV = +4,40%`; `p_cond* = p_all* = 55,5556%`; APROVAR | Sanidade do limite `e → 0`: qualquer divergência entre as duas fórmulas com `e = 0` é bug |
| T-02 | `e_pequeno_nao_muda_limiar` | `p_cond = 0,56; e = 0,01; q = 0,80` | `EV = +0,792%`; APROVAR (0,56 > 0,5556); `p_all = 55,44%` | Detecta uso de `p_all` (55,44%) contra o limiar condicional (55,56%): trocaria APROVAR por REPROVAR |
| T-03 | `e_alto_ev_diluida_mas_positiva` | `p_cond = 0,58; e = 0,20; q = 0,80` | `EV = +3,52%` (não +4,40%); APROVAR; `p_all* = 44,4444%` | Detecta EV calculada sem o fator `(1−e)` (daria +4,40%) e detecta limiar `p_all*` aplicado a `p_cond` |
| T-04 | `p_cond_acima_p_all_abaixo` | `p_cond = 0,58; e = 0,10; q = 0,80` | `p_all = 52,20% < p_cond* = 55,5556%`, mas `EV = +3,96%`; APROVAR | O caso central: `p_all` abaixo do limiar "clássico" com estratégia vencedora. Detecta qualquer código que compare `p_all` com `1/(1+q)` |
| T-05 | `p_all_acima_p_cond_abaixo_impossivel` | — | Teste de invariante: para `e > 0`, `p_all < p_cond` sempre; nenhuma entrada válida tem `p_all > p_cond*` com `p_cond < p_cond*` | Detecta inversão da relação (`p_all = p_cond/(1−e)` em vez de `p_all = p_cond·(1−e)`): a inversão fabricaria `p_all > p_cond` |
| T-06 | `formula_v1_aprovaria_perdedora` | `p_cond = 0,54; e = 0,05; q = 0,80` | `EV = −2,66%`; REPROVAR. Limiar da V1: 52,7778% < 54% (aprovaria) | **O teste de regressão do erro da V1**: falha se o código usar `(1−e)/(1+q)` como limiar de `p_cond`. É o falso positivo que a V1 introduziria |
| T-07 | `limiar_sem_empate_reprovaria_vencedora` | `p_cond = 0,58; e = 0,10; q = 0,80` | `EV = +3,96%`; APROVAR, embora `p_all = 52,20% < 55,5556%` | Detecta o erro simétrico: medir `p_all` e compará-lo ao limiar sem empate. Falso negativo |
| T-08 | `payout_baixo_e_alto` | `p_cond = 0,60; e = 0,05; q = 0,70` e `q = 0,90` | q=70%: `EV = +1,90%`, APROVAR (limiar 58,82%); q=90%: `EV = +13,30%`, APROVAR (limiar 52,63%) | Detecta limiar com payout fixo/hardcoded (ex.: 55,6% para todos os payouts) |
| T-09 | `empate_total_e_um` | `e = 1` (todos empatam) | `EV = 0` qualquer que seja `p_cond`; `p_all = 0`; nenhum veredito de vantagem é possível; o código deve recusar divisão por `(1−e)` e registrar "sem trades decisivos" | Detecta divisão por zero / `p_cond` indefinido quando não há trades decisivos |
| T-10 | `nulo_binomial_correto` | `n = 1000, k = 530, q = 0,80` | p-valor com `p0 = 1/1,8`: `0,9512` (não significativo); com `p0 = 0,5`: `0,0310` | Detecta o defeito N-BIN-06/07: `p0 = 0,5` hardcoded no teste binomial binário |

**Regra de implementação derivada destes casos:** o simulador registra por trade os três
contadores (`n_win`, `n_loss`, `n_tie`) e **nunca** uma única "taxa de acerto"; o validador
calcula `p_cond` e `p_all` a partir dos contadores e aplica cada uma ao seu próprio limiar;
qualquer função que receba uma taxa de acerto recebe também um parâmetro
`definicao ∈ {cond, all}` e recusa valores fora de `[0, 1]`.

**Divergência registrada:** nenhuma divergência entre esta seção e o Atlas — a derivação
independente confirma a correção do Atlas e identifica o erro da V1 como erro de rótulo
(fórmula certa, definição errada), com consequência de falso positivo quantificada (T-06).

---

# 2. R1 binário

## 2.1 Confirmação documentada da contradição da V1

### 2.1.1 O que a V1 diz em cada lugar

**Lado A — diagnóstico correto (V1 §2.2, entrada N-07, l. 242–248).** A V1 identifica
que `generate_random_entries()` não suporta apostas sobrepostas e que o R1 spot "não
representa apostas binárias e quebra com exceção". A solução recomendada ali é explícita:
"R1 binário novo: entradas aleatórias com sobreposição permitida (mesma taxa de apostas por
unidade de tempo), payoff 0/1 com o mesmo payout, comparação da taxa de acerto (não da
expectância de preço); `run_experiment` deve registrar 'R1 não aplicável + motivo' em vez
de quebrar."

**Lado B — proposta contraditória (V1 §9.6, l. 1028).** Na tabela de adaptações, a linha
do R1 diz "Mantido, com adaptação", e o item "R1 adaptado" afirma:

> "`generate_random_entries(n_rows, durations, seed)` reaproveitado com `durations` =
> expirações fixas (15 min etc.); estatística observada = expectância binária em stakes
> `EV = p̂·(1+q) − 1` (ou, equivalentemente, a taxa de acerto contra `p*`); entradas
> aleatórias geram a distribuição nula de `EV` sob 'sem vantagem'; `r1_pvalue` continua
> unilateral superior, com o '+1' e o piso documentados; **nulo correto:** aleatoriedade de
> entrada com o mesmo payout e a mesma expiração."

**A contradição.** O Lado A prova que a função não aceita o conjunto observado binário
(apostas sobrepostas) e que forçar não-sobreposição testaria outra coisa ("apostas
espaçadas, não a estratégia"). O Lado B propõe reutilizar exatamente essa função, com as
expirações como `durations`. Não há, na V1, nenhuma ponte entre os dois lados: nenhuma nota
de que a função precisaria ser reescrita, nenhum parâmetro novo, nenhuma condição de
aplicabilidade. As duas afirmações não podem ser verdadeiras ao mesmo tempo para o mesmo
`generate_random_entries()`. A V1 registra a disputa aberta em DV-5 (l. 1126): N do R1 —
10.000 vs 100.000 vs reformulação (simular taxa de acerto em vez de re-simular preços) — e
em N-31 a medição sintética de custo que motiva a reformulação. Esta seção resolve a
contradição (decisão: **novo gerador, sem reutilização direta**) e deixa DV-5 em aberto
quanto ao N, com o desenho da medição (§2.5).

### 2.1.2 O que o código faz (verificado por leitura do montador)

**(a) Entradas sorteadas SEM sobreposição, por construção.**
`strategies/r1.py:25-82`, `generate_random_entries(n_rows, durations, seed)`:

- Cada trade ocupa o intervalo **fechado** `[entrada, entrada+d]`, isto é, `d+1` linhas
  ("pegada" = `footprint = d + 1`, l. 57).
- O algoritmo embaralha as durações e distribui as linhas livres numa composição aleatória
  uniforme dos intervalos (l. 60–81); dois trades podem se encostar (o próximo começa na
  linha seguinte ao fechamento do anterior), mas nunca dividem uma linha.
- Retorna a lista de `(entrada, saída)` ordenada por entrada.

**(b) `ValueError` se a soma das pegadas exceder `n_rows`.**
`strategies/r1.py:58-59`:

```python
total = sum(footprints)          # sum(d + 1)
if total > n_rows:
    raise ValueError("soma das durações excede o número de linhas")
```

Exemplo aritmético (o da V1, N-07): 100 apostas de 15 linhas em 1.000 linhas → pegada
total `100 × 16 = 1.600 > 1.000` → `ValueError`. Em M1 real o caso é pior: com expiração
de 15 min e sinais a cada minuto, até 15 apostas estão abertas ao mesmo tempo, e a pegada
somada excede `n_rows` por construção — não por azar do sorteio, mas porque o modelo de
ocupação (um trade por linha) é falso para binárias. **Não existe parâmetro, flag ou
caminho de código que permita sobreposição em `generate_random_entries()`.** Reutilizá-la
"com durations = expirações fixas", como propõe §9.6, é portanto inexequível sem
reescrevê-la — e reescrevê-la para permitir sobreposição é escrever outro gerador.

**(c) O que a estatística observada compara (spot).** `learning/adapters.py:141-191`,
`r1_eval()`: estatística observada é a **expectância líquida por operação no spot**,
`statistics.mean` dos retornos líquidos dos trades (`learning/lab.py:378-382`). Cada
trade simulado é avaliado por `_simulated_trade_return` (`adapters.py:141-150`): compra a
`closes[entry] × (1 + slip)`, taxa sobre o nocional de cada lado, venda a
`closes[exit_] × (1 − slip)`, capital unitário — retorno **contínuo** de preço long-only,
com fee e slippage spot. Nada disso existe em binárias (payoff discreto `+q / −1 /
empate`, sem fee/slippage por execução spot). O p-valor é `r1_pvalue`
(`strategies/r1.py:84-90`): `p = (1 + #{sim ≥ obs}) / (1 + N)`, unilateral superior, com
o "+1".

**(d) O que acontece quando o R1 falha no lab — V1 CONFIRMADA.**
`learning/lab.py:376-389`: `r1_eval()` é chamado **sem** `try/except`, e
`run_experiment()` não tem `try/except` em volta do bloco de cálculo (backtest → WF → R1
→ bootstrap); a persistência só ocorre depois, numa única `memory.transaction()` (l.
~440+). Logo, a exceção **aborta `run_experiment` sem registrar nada**: nem experimento,
nem avaliação, nem trades — e o backtest e o walk-forward já calculados são descartados
junto. A afirmação da V1 (N-07) está correta. Contraste deliberado no próprio código:
`bootstrap_eval()` (`adapters.py:194-219`) **captura** `ValueError` e devolve `None`
(menos de 12 meses → sem bootstrap, experimento segue). O R1 não tem o equivalente —
assimetria a corrigir no desenho (§2.4.7). Detalhe adicional: `r1_eval()` devolve `None`
somente quando não há trades (`adapters.py:172-174`). Com trades, ou devolve um p-valor ou
levanta exceção. Não existe o estado "R1 não aplicável + motivo" no código atual.

**Veredito da §2.1: contradição confirmada nos dois sentidos.** A V1 está certa no
diagnóstico (N-07) e errada na prescrição (§9.6, l. 1028). A correção é: **descartar a
reutilização direta de `generate_random_entries()` e especificar um gerador novo** (§2.2).
A l. 1028 da V1 deve ser lida, na V2, como substituída por esta seção.

## 2.2 Gerador de entradas aleatórias específico para binárias

### 2.2.1 Decisão de desenho

- **Novo módulo, sem reutilizar `generate_random_entries()` diretamente.** Nome proposto:
  `strategies/r1_binary.py`, função `generate_random_binary_entries(...)` (nome a congelar
  na implementação; o contrato abaixo é o que vale, não o nome).
- `strategies/r1.py` (spot) **não é modificado**: o R1 spot continua existindo, intacto,
  para o caminho spot suspenso. O gerador binário importa dele, no máximo, `r1_pvalue` (a
  fórmula `(1 + k)/(1 + N)` é agnóstica ao payoff) — e mesmo isso deve ser registrado como
  reuso explícito, não presumido.
- O gerador sorteia **instantes de entrada**; o desfecho de cada aposta sorteada é lido na
  **série real de preços de referência** (modo canônico, §2.4.2). Não inventa preços.

### 2.2.2 Entradas

| Parâmetro | Tipo / conteúdo |
|---|---|
| `n_rows` | Nº de linhas M1 da série avaliada (após warm-up, como no spot) |
| `closes` (ou série OHLC de referência) | Preços de referência por índice, para liquidar cada aposta sorteada |
| `observed_bets` | Lista das apostas observadas da célula: `(entry_idx, direction, expiry_min, payout_q, block_id)` — ver §2.2.4 |
| `expiry_min` | Expiração fixa da célula (5, 10 ou 15 min; uma célula = um valor) |
| `eligible_idx` | Índices elegíveis para entrada: `entry + expiry_min < n_rows`, fora do warm-up, com candle válido (volume > 0 — ver N-32; a regra de validade é pré-registrada, não decidida aqui) |
| `seed` | Semente inteira da réplica (derivada como em §2.4.6) |
| `tie_rule` | Regra de empate pré-registrada (`refund` = 0, ou `loss` = −1) — herdada do congelamento da célula, nunca assumida pelo gerador |
| `block_of(idx)` | Função bloco temporal: dia de negociação (padrão) ou sessão; usada para estratificação (§2.2.4) |

Pré-condições (falha = "não aplicável", §2.4.7, não exceção nua): `n_rows > 0`;
`len(observed_bets) > 0`; existe ao menos um índice elegível em cada bloco que contém
aposta observada; `expiry_min > 0`; `payout_q ≥ 0` para toda aposta.

### 2.2.3 Saídas

Lista de apostas sorteadas, uma por aposta observada, na mesma ordem de slots:
`(entry_idx, exit_idx, direction, expiry_min, payout_q)`, com
`exit_idx = entry_idx + expiry_min`. A saída **não** inclui o desfecho: a liquidação
(win/loss/tie a partir de `closes`) é feita pelo avaliador (`r1_binary_eval`), não pelo
gerador — separação que permite testar o gerador sem preços (§2.6) e trocar o modo de
liquidação sem tocar no sorteio.

### 2.2.4 Invariantes e COMO cada elemento é preservado

| Elemento | Preservado? | Como |
|---|---|---|
| **Nº de apostas (frequência global)** | Sim, exato | Uma aposta sorteada por aposta observada: `n_replica = n_obs`. A taxa de apostas por unidade de tempo é preservada por construção, não por esperança. |
| **Frequência por bloco de tempo (horário / sessão / dia)** | Sim, exato | **Amostragem estratificada por bloco:** cada aposta observada é re-sorteada **dentro do mesmo bloco temporal** (dia de negociação por padrão; sessão como alternativa pré-registrada). O sorteio é uniforme sobre os índices elegíveis daquele bloco, com reposição entre apostas (é a reposição que permite a sobreposição). Contagem por bloco é idêntica à observada. Se um bloco tiver poucos índices elegíveis (ex.: dia curto), o fallback pré-registrado é alargar o bloco (dia → semana), registrado no descritor — nunca sortear fora do bloco silenciosamente. |
| **Direção CALL/PUT** | Sim, exato (contagens) | As direções observadas formam um multiconjunto; a réplica **embaralha** esse multiconjunto e o reatribui aos novos instantes **dentro do mesmo bloco** (preserva também a associação direção×horário dentro do bloco). Não se sorteia direção por moeda (isso mudaria a proporção por ruído) nem se copia a direção da aposta observada de mesmo slot (isso preservaria alinhamento direção→instante, que é parte do que o teste deve destruir — ver abaixo). |
| **Ativo** | Sim, exato | O gerador opera sobre uma única célula (ativo × expiração); nunca mistura ativos. A série de preços é a do ativo da célula. |
| **Regime** | Sim, exato por célula | Regime é dimensão da célula: a avaliação (e o R1) roda por célula (ativo × expiração × regime). Dentro da célula, o regime é constante por definição; o gerador não precisa "preservar" o que não varia. Apostas de regimes diferentes nunca entram na mesma réplica. |
| **Expiração** | Sim, exato | Expiração fixa por célula; toda aposta sorteada tem `expiry_min` da célula. Comparar expirações diferentes na mesma réplica é proibido (é o defeito SEL-MIX com outro nome). |
| **Payout (multiconjunto)** | Sim, exato | Cada réplica reutiliza o **multiconjunto exato** de payouts observados (um `q_i` por aposta), embaralhado junto com a direção dentro do bloco. Ver §2.4.5: nunca a média. |
| **Sobreposição** | Permitida por construção | Sorteio **com reposição** de instantes, independente por aposta: dois ou mais sorteios podem cair no mesmo minuto ou em minutos vizinhos. Com expiração de 15 min e sinais a cada minuto, até 15 apostas simultâneas são possíveis — exatamente como no observado. Não há teste de colisão, intervalo mínimo nem "pegada". |

### 2.2.5 O que NÃO é preservado — deliberadamente

1. **O alinhamento sinal → movimento de preço.** É exatamente isso que o teste destrói:
   o instante sorteado é independente do movimento subsequente de preço, condicional ao
   bloco. Se a estratégia tem habilidade, ela acerta mais que as réplicas; se só surfou
   deriva ou regime, as réplicas acertam tanto quanto ela.
2. **Os instantes exatos de entrada.** Nenhuma réplica reutiliza os instantes observados
   (salvo coincidência de sorteio, de probabilidade conhecida e irrelevante).
3. **A autocorrelação da sequência de sinais.** Sinais observados podem vir em rajadas
   (vários por minuto em tendência); as réplicas espalham os instantes uniformemente
   dentro do bloco. Isso é deliberado: a rajada faz parte da estratégia (timing), não do
   relógio. Registra-se como limitação conhecida: se a hipótese for que a *rajada em si*
   (e não o instante) carrega a informação, o teste adequado é outro (permutação de blocos
   de sinais — questão aberta para a fase B, não para esta seção).
4. **A associação instante → payout individual.** O multiconjunto de payouts é preservado,
   mas qual aposta sorteada recebe qual `q` é embaralhado. Preservar a associação
   instante→payout preservaria parte do alinhamento que o teste deve destruir (payout
   varia com horário/volatilidade, que correlaciona com o movimento).

### 2.2.6 Procedimento passo a passo (uma réplica)

```
1. Validar pré-condições (§2.2.2). Falha -> estado "não aplicável"
   (§2.4.7), não exceção nua.
2. rng = random.Random(seed_replica)   # ou numpy Generator; congelar
3. Agrupar observed_bets por bloco temporal B (dia/sessão).
4. Para cada bloco B:
   a. E_B = índices elegíveis de B (entry+expiry < n_rows, válidos).
   b. Se E_B vazio -> "não aplicável" (motivo: bloco sem elegíveis).
   c. Para cada aposta observada em B (em ordem qualquer, fixa):
        entry* = rng.choice(E_B)          # COM reposição
        exit*  = entry* + expiry_min
   d. Embaralhar (rng.shuffle) o multiconjunto de (direction, payout)
      das apostas de B e atribuir aos novos instantes, um a um.
5. Concatenar os blocos; ordenar por entry* (só para leitura).
6. Devolver a lista de apostas sorteadas (§2.2.3).
```

Complexidade por réplica: `O(n)` sorteios + `O(n)` liquidações por lookup de preço — sem
composição combinatória, sem busca de encaixe. É essa linearidade que torna o N grande ao
menos concebível (§2.5); o gerador spot, por contraste, resolve uma composição aleatória
por réplica.

## 2.3 Duas perguntas, dois testes — e por que o R1 nunca substitui o teste de expectativa

### 2.3.1 As perguntas

| # | Pergunta | Teste que responde | O que ele mede |
|---|---|---|---|
| (i) | **A estratégia tem expectativa positiva?** | **Teste de expectativa contra `p*`** — IC (dependência-ciente) da EV em stakes, ou equivalentemente da taxa de acerto contra o breakeven `p* = 1/(1+q)` por aposta | Se operar essa estratégia **ganha dinheiro** (em expectativa) nas condições observadas |
| (ii) | **Ela supera uma referência aleatória comparável?** | **R1 binário** (§2.4) — p-valor de randomização contra entradas aleatórias com as mesmas apostas, expiração, direções e payouts | Se o acerto vem de **habilidade de timing** ou de algo que entradas aleatórias também obteriam (deriva, regime, proporção CALL/PUT) |

### 2.3.2 Por que o R1 é complementar e nunca substituto

1. **O R1 não sabe o que é "ganhar dinheiro".** O nulo do R1 é "entradas aleatórias,
   mesmas apostas". Nada no procedimento compara a EV com zero: uma estratégia pode
   superar o aleatório por margem ampla e ainda ter EV negativa (basta que o aleatório
   seja pior que ela e ambos percam — §2.3.3, exemplo B). O R1 responde "melhor que
   aleatório", não "lucrativo". Usá-lo como critério de aprovação sozinho é o erro B5 com
   outro nome: afirmar vantagem sem demonstrar lucro.
2. **O teste de expectativa não sabe de onde vem o acerto.** Um IC de EV todo acima de
   zero prova lucro *naquele período*, não habilidade repetível: deriva de alta num
   período, com maioria CALL, produz EV positiva para qualquer entrada CALL aleatória. Sem
   o R1, o sistema aprovaria "estratégias" que são apenas o regime com outro nome — e que
   evaporam quando o regime vira (§2.3.3, exemplo A).
3. **Os dois testes falham de jeitos diferentes.** O teste (i) é vulnerável a
   regime/deriva; o teste (ii) é vulnerável a nulo mal especificado (se o gerador não
   preserva direção, horário ou payout, o "aleatório" não é comparável e o p-valor mente).
   Por isso a aprovação exige **os dois** — e por isso o desenho do gerador (§2.2.4) é
   parte do teste, não detalhe de implementação.
4. **Consequência para os critérios:** nenhum critério binário pode citar "R1
   significativo" como suficiente, nem "EV > 0" como suficiente. A forma canônica (a
   congelar em `criterios-binario-v1`, fora desta seção) é a conjunção: IC inferior da EV
   > 0 **e** R1 binário significativo (após correção de família) **e** estabilidade entre
   blocos/expirações. O R1 entra como *gate* de habilidade; o teste (i) como *gate* de
   lucro.

### 2.3.3 Exemplo concreto em que as respostas divergem

**Exemplo A — EV positiva, R1 não significativo (lucro sem habilidade demonstrada).**
Período de alta forte do BTC. Estratégia CALL em tendência: 580 acertos em 1.000 apostas,
payout 80% → `p̂_cond = 58%`, `EV = 0,58 × 1,8 − 1 = +4,4%` por aposta; IC
(dependência-ciente) todo acima de zero → pergunta (i): **sim**. Mas as réplicas
aleatórias — mesmas proporções CALL, mesmos dias, mesma expiração — acertam 57,5% no
mesmo período, porque qualquer CALL de 15 min num mercado em alta acerta mais da metade
das vezes. R1: p-valor `≈ 0,40` → pergunta (ii): **não**. Leitura correta: a estratégia ganhou
dinheiro naquele período, sem evidência de que o *timing* dela explique o ganho. Se o
regime virar, a EV some. Operá-la como "estratégia validada" é confundir regime com
habilidade. (Este é o mecanismo pelo qual M1 fabricaria "vantagem" — cf. V1 N-26.)

**Exemplo B — R1 significativo, EV negativa (habilidade insuficiente para pagar o payout).**
Estratégia com timing real, mas edge pequeno: 540 acertos em 1.000 apostas, payout 80% →
`p̂_cond = 54%`, `EV = 0,54 × 1,8 − 1 = −2,8%` por aposta; IC todo abaixo de zero →
pergunta (i): **não**. As réplicas aleatórias acertam 50% → R1: `p ≈ 0,002` → pergunta
(ii): **sim**, a estratégia supera o aleatório com folga. Leitura correta: existe
habilidade de timing (4 pp acima do aleatório), mas 54% < 55,6% (`p*` a payout 80%) — a
habilidade não cobre o preço da aposta. Operá-la perde dinheiro de forma
estatisticamente significativa. Aprovar por R1 sozinho seria aprovar um prejuízo com
p-valor bonito.

**Moral:** (i) sem (ii) aprova regime; (ii) sem (i) aprova prejuízo. Os dois juntos são
necessários; nenhum é suficiente.

## 2.4 Procedimento completo do R1 binário

### 2.4.1 Estatística observada — EV em stakes é primária; taxa de acerto é descritiva

- **Primária: EV média por aposta, em stakes.** Para a aposta `i` (stake 1, payout `q_i`,
  desfecho `W_i ∈ {1, 0}`, empate tratado pela `tie_rule`):

  ```
  retorno_i = +q_i   se win
              −1     se loss
               0     se tie com refund   (ou −1 se tie = loss, pré-registrado)
  EV_obs    = (1/n) · Σ retorno_i
  ```

  Justificativa: EV é a grandeza econômica — é ela que diz se a banca cresce. A taxa de
  acerto `p̂_cond` sozinha não diz nada sem o payout: 58% a payout 70% é prejuízo
  (`0,58 × 1,7 − 1 = −1,4%`), 58% a payout 80% é lucro (`+4,4%`).
- **Relação entre EV e `p̂_cond`:** com payout **fixo** `q`, `EV = p̂_cond·(1+q) − 1` —
  monotônica em `p̂_cond`, e os dois testes coincidem (é o "ou, equivalentemente" da V1
  §9.6, válido **só** nesse caso). Com payout **variável**, a equivalência quebra:
  `EV = (1/n)·Σ (q_i·W_i − (1−W_i))` depende de *quais* apostas acertam (acertar as de
  payout alto vale mais). Por isso, com payout variável, EV é a estatística e `p̂_cond` é
  apenas descritiva — e o teste binomial sobre `p̂_cond` com `p0` médio é proibido como
  substituto (cf. §2.4.5).
- **Reportar sempre os dois:** `EV_obs`, `p̂_cond`, `p̂_all`, `n`, `n_efetivo` (§4.1) e,
  quando o payout for fixo por célula, `p* = 1/(1+q)`. Com payout variável **não existe
  um único `p*`** — o breakeven é a condição `Σ q_i·W_i > Σ (1−W_i)` (§2.4.5); qualquer
  "p* ponderado" que apareça em relatório deve vir com a fórmula explícita e nunca ser
  usado como estatística de teste. (Nota do montador: o rascunho 02 trazia nesta altura
  uma definição truncada de `p*_ponderado`; a redação acima a substitui — ver §13,
  DV-V2-06.)

### 2.4.2 Como o gerador produz cada réplica (modo canônico)

1. Sortear as entradas com `generate_random_binary_entries` (§2.2.6) — mesma célula,
   mesmos blocos, mesmas direções e payouts (multiconjuntos), sobreposição permitida.
2. **Liquidar cada aposta sorteada na série real de preços de referência:** `win` se
   `close[exit] > close[entry]` para CALL (e `<` para PUT); `tie` se igual; `loss` caso
   contrário. Preço de referência na entrada **e** na expiração — a mesma série, os
   mesmos timestamps. (A divergência referência × corretora é problema de validação
   operacional, fora do R1: o R1 testa habilidade de timing *no preço de referência*; a
   decisão de operar exige ainda a camada de divergência — ver §3. Não misturar os dois
   testes.)
3. Calcular `EV_replica` com os payouts da réplica (multiconjunto idêntico ao observado,
   §2.2.4).
4. Repetir `N` vezes. O p-valor é `r1_pvalue(EV_obs, [EV_replicas])` — a mesma fórmula
   `(1 + k)/(1 + N)`, unilateral superior.

**Modo alternativo (reformulação DV-5) — NÃO autorizado como substituto nesta V2.** A
"simulação de taxa de acerto em vez de re-simulação de preços" (sortear desfechos
Bernoulli em vez de ler a série) só é válida se o `p_nulo` usado for **medido** na série —
isto é, a taxa de acerto de entradas aleatórias *naquele* período, *naquela* célula — e
não assumido como 0,5 nem como `p*`. Um Bernoulli com `p = 0,5` é o nulo errado (V1
N-09: o mesmo erro do binomial); um Bernoulli com `p = p*` testa lucro, não
aleatoriedade — é o teste (i), não o (ii). O modo Bernoulli, se algum dia adotado por
custo, exige demonstração prévia de equivalência: mesmos dados, mesmos `N`, p-valores do
modo Bernoulli dentro da tolerância pré-registrada dos do modo canônico, em ao menos 3
células distintas. Até lá, o modo canônico (leitura da série) é o único R1 binário.

### 2.4.3 Sobreposição na simulação

- **Trades simultâneos contam separadamente.** Cada aposta sorteada é uma observação de
  payoff próprio: stake 1, payout próprio, liquidação própria. Não há netting ("CALL e
  PUT simultâneos se cancelam"), não há limite de exposição simultânea no R1 (o limite de
  exposição é parâmetro de *risco operacional*, não de *teste estatístico*), e não há
  capital que se esgote: a estatística é **por aposta**, não uma curva de equity. (O
  backtest spot investe 100% do capital por trade — V1 N-BIN-01 — e por isso não serve de
  modelo aqui.)
- **O payoff é aplicado por aposta, no seu próprio par entrada/expiração**, mesmo que
  outra aposta cubra o mesmo intervalo. Duas apostas sobre o mesmo minuto de preço, com a
  mesma direção, têm o mesmo desfecho — e isso é correto: é exatamente o que acontece no
  observado quando dois sinais caem em minutos vizinhos.
- **Sem reuso de "posição":** o simulador não tem estado de posição (não há `shares == 0`
  como em `strategies/backtest.py:165-168`, V1 N-06). Cada aposta é independente como
  *aposta*; a dependência entre elas é de *preço compartilhado*, tratada em §2.4.4.

### 2.4.4 Dependência entre trades sobrepostos e leitura do p-valor

- **O fato:** duas apostas de 15 min iniciadas com 1 minuto de diferença compartilham
  14/15 do caminho de preço (V1 N-26). Com sinais a cada minuto, o nº efetivo de
  observações independentes é `n_efetivo ≈ n / 11` no modelo base (ver §4.1; a regra
  `n/15` da V1 é a aproximação conservadora — ver §13, DV-V2-05). Um IC ou teste que
  trate as `n` apostas como `n` Bernoulli independentes subestima a variância por fator
  ~11 — é o mecanismo central de falsa precisão em M1.
- **Por que o p-valor do R1 NÃO é invalidado por isso — e o que ele realmente é:** o
  p-valor do R1 é um **p-valor de randomização (permutação)**, não um p-valor binomial. A
  unidade de randomização é a **réplica inteira** (o vetor de `n` apostas com sua
  estrutura de sobreposição), não a aposta individual. As réplicas são sorteios
  independentes entre si (dada a semente); a dependência *dentro* da réplica é
  **preservada identicamente** no observado e em cada réplica — ambos têm as mesmas `n`
  apostas, a mesma expiração, a mesma sobreposição estrutural. Logo, a comparação "EV
  observada vs. distribuição das EV de réplicas" é válida *mesmo com* dependência
  intra-réplica: o que o p-valor diz é "se os instantes fossem aleatórios (dentro dos
  blocos), com que frequência veríamos EV tão alta quanto a observada". A dependência
  alarga a distribuição nula (réplicas variam mais) — e o p-valor reflete isso
  corretamente, sem correção adicional.
- **O erro a não cometer:** ler o p-valor do R1 como se as `n` apostas fossem `n` ensaios
  independentes — por exemplo, converter `EV_obs` num teste binomial com `n` bruto, ou
  apertar o IC de `p̂_cond` com Wilson sobre `n` bruto e tratá-lo como se tivesse a
  cobertura nominal. O Wilson sobre `n` bruto é descritivo; o IC que alimenta o teste (i)
  precisa ser **dependência-ciente** (bootstrap por blocos na escala de dependência —
  sessão/dia — ou subamostra de apostas não-sobrepostas como sensibilidade; a escolha é
  decisão da fase B, em diálogo com DV-6, não desta seção).
- **Como o desenho contorna o problema:** (1) estratificação por bloco preserva a
  estrutura temporal; (2) a estatística é por réplica, não por aposta; (3) `n_efetivo`
  é reportado ao lado de `n` em toda avaliação, para que nenhum leitor confunda volume
  com evidência; (4) análise de sensibilidade obrigatória: repetir o R1 numa subamostra
  de apostas espaçadas de ≥ 15 min (não-sobrepostas) e reportar o p-valor lado a lado —
  se os dois divergirem muito, a conclusão é "dependente de sobreposição", não
  "significativo".

### 2.4.5 Payout variável — por operação, nunca pela média

- Cada aposta carrega seu `q_i` (payout observado no momento da decisão/entrada,
  registrado por aposta). A réplica reutiliza o multiconjunto `{q_i}` (§2.2.4).
- A EV da réplica usa os `q_i` individuais:
  `EV = (1/n)·Σ (q_i·W_i − (1−W_i))`. **Nunca** `EV = p̂_cond·(1+q̄) − 1` com `q̄` médio: a
  média colapsa a correlação entre payout e probabilidade de acerto (payouts altos tendem
  a vir em horários de maior volatilidade/incerteza — colapsar esconde exatamente a
  heterogeneidade que decide lucro ou prejuízo).
- O teste (i) com payout variável usa o breakeven **ponderado pela mistura observada**:
  `EV > 0 ⟺ Σ q_i·W_i > Σ (1−W_i)` — sem `p*` único. Um `p*` único só existe com `q`
  fixo por célula; se a célula mistura payouts, a célula está mal definida e deve ser
  repartida (por faixa de payout) antes de qualquer teste.
- Sensibilidade obrigatória (V1 N-09/N-30): reavaliar EV e R1 com payout −10/−20 p.p.
  (ou pior payout observado). Se a conclusão muda, a conclusão é "sensível ao payout",
  não "aprovada".

### 2.4.6 Sementes e reprodutibilidade

- Convenção herdada do spot (`adapters.py:161-163`, `lab.py:377`): semente da réplica `i`
  = `seed_base + seed_offset × n_sims + i`, com `seed_base` padrão 42 (a congelar por
  célula na implementação; o valor em si é arbitrário, a fixidez é que importa).
- Registrados no descritor da avaliação (cf. E1 — o descritor precisa incluir os
  parâmetros do R1 binário, como o spot precisa incluir `r1_n_sims`): `seed_base`,
  `seed_offset`, `n_sims`, versão do gerador (`r1_binary_v1`), `tie_rule`, definição de
  bloco, regra de elegibilidade. Sem esses campos, a reexecução é impossível e a
  identidade determinística do experimento (§6 da Fase 3) não se aplica.
- Determinismo: mesma semente + mesmos dados + mesma versão do gerador → mesmas
  réplicas, bit a bit. Teste em §2.6, caso 3.

### 2.4.7 Quando o R1 não é aplicável — comportamento correto

**Comportamento atual (confirmado, §2.1.2d):** `ValueError` propaga, `run_experiment`
aborta, **nada** é registrado — nem o backtest e o WF já calculados, nem o motivo da
falha. O experimento some sem rastro auditável. (E, pior: na reexecução idêntica, o mesmo
erro se repete — o sistema nunca aprende que aquele experimento é inaplicável.)

**Comportamento correto (a implementar na fase B):**

1. `r1_binary_eval()` **nunca levanta exceção por inaplicabilidade.** Devolve um
   resultado estruturado:
   `{"r1_status": "aplicavel" | "nao_aplicavel", "r1_pvalue": float | None,
   "r1_motivo": str | None, "r1_n_sims": int, ...}`.
2. Casos de "não aplicável" (lista fechada, a congelar): sem trades (`n = 0` — já é
   `None` no spot); série mais curta que a expiração; nenhum índice elegível num bloco
   com aposta observada; payout ausente em alguma aposta; `tie_rule` indefinida; célula
   com expiração mista.
3. O experimento **segue e é registrado**: backtest binário, WF e bootstrap (quando
   aplicáveis) são gravados normalmente, com `r1_pvalue = NULL` e
   `r1_status = "nao_aplicavel"` + motivo no `result_summary`/`evidence_summary`. O
   seletor trata "não aplicável" como **"sem avaliação"** — não conta como aprovação, não
   conta como reprovação, não entra no denominador de janelas.
4. **Distinção obrigatória:** "não aplicável" (condição prevista, registrada) ≠ "erro de
   execução" (bug, dado corrompido, falha de infra). Erro de execução continua a falhar
   alto e abortar — nunca pode ser disfarçado de "não aplicável". A fronteira é a lista
   fechada do item 2: o que não está nela é erro.
5. Analogia com o código existente: é exatamente o que `bootstrap_eval()` já faz
   (`adapters.py:194-219` — captura `ValueError`, devolve `None`, experimento segue). O
   R1 binário adota o mesmo padrão, com o acréscimo do motivo estruturado (o `None` nu do
   bootstrap é insuficiente para auditoria — o motivo é obrigatório aqui).

## 2.5 N do R1 e custo — 10.000 vs 100.000, sem congelar

### 2.5.1 O que muda no contexto binário

- **Piso do p-valor:** `p_mín = 1/(1+N)`. `N = 10.000 → ~1,0×10⁻⁴`;
  `N = 100.000 → ~1,0×10⁻⁵`. Após correção de família (fator `2m`, `m = 15` → `×30`,
  cf. DV-8): mínimo corrigido `≈ 0,0030` (N=10k) vs `≈ 0,00030` (N=100k). Com
  `α = 0,01` provisório (Atlas, decisão #4), ambos são satisfazíveis — o N=1.000 atual
  não é (`30/1001 ≈ 0,030 > 0,01`; V1 C-07). O piso, sozinho, não decide entre 10k e
  100k; ele só elimina N ≤ ~3.000.
- **Erro de Monte Carlo do p-valor:** `SE(p̂_valor) ≈ √(p(1−p)/N)`, onde `p` é o p-valor. Perto do limiar
  (`p ≈ 0,001`): N=10k → SE ≈ 0,00032 (32% relativo); N=100k → SE ≈ 0,00010 (10%
  relativo). Um p-valor cuja incerteza de simulação é da mesma ordem que a distância ao
  limiar não decide nada — é ruído de simulação vestido de veredito.
- **Custo por réplica:** no modo canônico, cada réplica custa `O(n)` liquidações por
  lookup (`close[exit]` vs `close[entry]`). O `n` binário é dezenas de vezes o `n` spot
  (M1: milhares a dezenas de milhares de apostas por célula vs. centenas de trades
  spot). O custo total escala com `N × n` — e o R1 spot já custa 220 s/rodada com
  N=100.000 (B2 §3.4, citado em DV-5). A medição sintética da V1 (N-31) dá a ordem de
  grandeza do problema: bootstrap 5.000 trades × 100 resamples = 0,34 s → 10.000
  resamples ≈ 34 s; 50.000 trades ≈ 340 s — e o R1 multiplica isso por `N/10.000`.
- **A reformulação muda a economia, não a estatística:** o modo Bernoulli (§2.4.2) custa
  `O(n)` sorteios baratos por réplica, sem leitura de série — ordens de magnitude mais
  barato. Mas ele só é legítimo com `p_nulo` medido e equivalência demonstrada. **Não se
  congela N antes de saber qual modo será usado** — congelar N=100k no modo canônico em
  Python puro pode ser impraticável; congelar N=10k no modo Bernoulli pode ser
  desperdício de precisão barata.

### 2.5.2 O que precisa ser MEDIDO antes de congelar o N

Desenho da medição (fase B0, dados sintéticos + M1 real de desenvolvimento, nunca
holdout):

1. **Benchmark do gerador + liquidação (modo canônico):** séries M1 sintéticas e reais
   com `n_rows` = 1 mês / 6 meses / 12 meses; `n` = 1.000 / 5.000 / 50.000 apostas;
   expiração 15 min. Medir segundos por réplica em (a) Python puro, (b) numpy
   vetorizado. Reportar `s/réplica` e extrapolar para N = 10k / 30k / 100k.
2. **Benchmark do modo Bernoulli** (mesmos `n`, mesmos N) — para quantificar o ganho,
   não para autorizá-lo.
3. **Curva piso × N × correção:** tabela de `p_mín` corrigido (`×2m` e `×m`, DV-8)
   para N ∈ {1k, 10k, 30k, 100k, 300k} contra `α ∈ {0,01, 0,04}`.
4. **Estabilidade do p-valor:** para 3 células reais, rodar o R1 com N = 10k e N = 100k
   (mesmas sementes aninhadas — as 10k primeiras réplicas do N=100k são as do N=10k) e
   medir quantas decisões mudam. Se nenhuma muda, o N maior compra pouco.

### 2.5.3 Critério de decisão (recomendado, não congelado)

Congelar o **menor N** que satisfaça **simultaneamente**:

- (a) **Piso:** `(fator_correção)/(1+N) ≤ α/10` — o piso fica uma ordem de magnitude
  abaixo do limiar, para não decidir vereditos. Ilustração (não decisão):
  `α = 0,01`, fator `2m = 30` → `N ≥ 29.999` — ou seja, **10.000 seria insuficiente
  por este critério**, e 100.000 seria confortável. O número final depende de `α` e do
  fator (DV-8) que Kauã/Atlas congelarem.
- (b) **Precisão:** `SE(p)` no limiar ≤ 10% de `p` (isto é, `N ≥ 100·(1−p)/p` perto do
  limiar de interesse).
- (c) **Orçamento:** uma rodada de R1 por célula ≤ orçamento a definir (proposta: 5
  min/célula em hardware de referência, a confirmar na medição) — se o modo canônico
  não couber no orçamento no N exigido por (a)+(b), a alternativa é vetorizar (não baixar
  o N silenciosamente, nem adotar o modo Bernoulli sem a demonstração de equivalência
  do §2.4.2).

**Nesta V2 o N NÃO é congelado.** Congelar agora seria repetir o erro da V1 §9.6: fixar
um número cuja viabilidade não foi medida.

## 2.6 Casos de teste conceituais do gerador (mínimo 8)

Todos executáveis com dados sintéticos (série M1 fabricada, sem holdout). Cada caso
declara entrada, invariante e critério de aprovação.

1. **Réplicas preservam a contagem de sinais por bloco.** Entrada: 30 dias, 20
   apostas/dia (600 apostas), expiração 15 min. Critério: em cada réplica, cada dia tem
   exatamente 20 apostas sorteadas; o total é 600. Falha se qualquer dia divergir em ±1.
2. **Sobreposição permitida produz até 15 simultâneos.** Entrada: 1 dia, 1.440 apostas
   (uma por minuto), expiração 15 min. Critério: o gerador **não** levanta `ValueError`
   (o spot levantaria: pegada `1.440 × 16 > 1.440`); ao menos uma réplica contém um
   minuto com ≥ 10 apostas abertas; o máximo teórico (15) é atingível. Falha se houver
   qualquer erro de capacidade.
3. **Seed fixa é determinística.** Entrada: mesma célula, mesma `seed_base`, duas
   execuções. Critério: as `N` réplicas são idênticas (mesmos instantes, direções e
   payouts, na mesma ordem); mudar a seed muda as réplicas. Falha se qualquer réplica
   divergir entre execuções.
4. **Estratégia perfeitamente aleatória tem p-valor ~uniforme.** Entrada: estratégia
   sintética cujos instantes já são uniformes (sorteio puro); série de preços com passeio
   aleatório sem deriva. Critério: em 200 repetições do R1 (N=1.000 cada), a distribuição
   dos p-valores é aproximadamente uniforme em [0,1] (teste Kolmogorov–Smirnov,
   `p > 0,05`); fração de `p < 0,05` ≈ 5% (±2 pp). Falha se o R1 "detectar habilidade"
   numa estratégia aleatória — isso indicaria nulo mal especificado.
5. **Payout variável por operação é respeitado (não colapsado em média).** Entrada:
   célula com metade das apostas a payout 70% e metade a 90%, e desfechos construídos de
   modo que a EV com payouts individuais difira da EV com payout médio em > 1 pp.
   Critério: `EV_replica` calculada pelo avaliador é igual à EV com payouts individuais
   (tolerância 1e-9) e diferente da EV com `q̄ = 80%`. Falha se o avaliador usar `q̄` em
   qualquer ponto.
6. **Direção CALL/PUT preservada por bloco, não só global.** Entrada: célula com 70%
   CALL de manhã e 70% PUT à tarde. Critério: em cada réplica, a proporção CALL por
   bloco (manhã/tarde) é exatamente a observada (±0, por embaralhamento dentro do bloco).
   Falha se o gerador embaralhar direções globalmente (a proporção por bloco derivaria
   para a média global).
7. **R1 não aplicável não quebra o experimento.** Entrada: célula com série mais curta
   que a expiração (ou bloco sem índices elegíveis). Critério: `r1_binary_eval` devolve
   `r1_status = "nao_aplicavel"` + motivo; o experimento é registrado com
   `r1_pvalue = NULL`; backtest/WF/bootstrap (se aplicáveis) estão presentes. Falha se
   qualquer exceção propagar ou se o experimento sumir sem registro.
8. **Exemplo A/B (§2.3.3) é reproduzido pelo procedimento.** Entrada: série sintética em
   alta + estratégia CALL (caso A); série sem deriva + estratégia com edge pequeno abaixo
   do breakeven (caso B). Critério: caso A → teste (i) passa, R1 `p > 0,05`; caso B →
   teste (i) falha, R1 `p < 0,05`. Falha se os dois testes concordarem nos dois casos —
   isso indicaria que um deles está medindo o outro.

## 2.7 O que esta seção decide e o que deixa em aberto

**Decidido aqui:**

- A contradição V1 (N-07 vs §9.6 l. 1028) é real; a prescrição de §9.6 é substituída
  por esta seção: **novo gerador binário, sem reutilização direta de
  `generate_random_entries()`**.
- Gerador: `strategies/r1_binary.py` (nome proposto), `generate_random_binary_entries()`
  — sobreposição por sorteio com reposição, estratificado por bloco, direções e payouts
  preservados como multiconjuntos (§2.2).
- Estatística primária: EV em stakes por aposta; `p̂_cond` descritiva (§2.4.1). Payout
  por operação, nunca média (§2.4.5).
- R1 é complementar ao teste de expectativa; aprovação exige os dois (§2.3). R1 "não
  aplicável" é estado registrado, nunca exceção nua (§2.4.7).
- N **não** congelado; medição e critério de decisão desenhados (§2.5).

**Em aberto (decisão de Kauã/Atlas, fase B):**

- DV-5: N final (10k vs 100k vs outro, pelo critério §2.5.3) e modo canônico vs
  Bernoulli (com demonstração de equivalência).
- DV-6: escala de blocos do IC de dependência (o R1 não precisa dela; o teste (i)
  precisa).
- DV-8: fator de correção (`m` vs `2m`) — afeta o critério de piso do N (§2.5.3a).
- Definição de bloco padrão (dia vs sessão), regra de elegibilidade (volume zero),
  `tie_rule` padrão, orçamento de tempo por célula.
- Permutação de blocos de sinais como teste de sensibilidade à rajada (§2.2.5, item 3).

**Referências cruzadas:** V1 §2.2 N-06 (posição única), N-07 (contradição), N-09 (nulo
binomial), N-26 (dependência), N-30 (Wilson descartado), N-31 (custo); §9.6 l. 1028
(substituída); DV-5 (l. 1126), DV-6, DV-8; Atlas, revisão da V1, problema (2) (R1
binário) e problema (4) (bootstrap/sobreposição).

---

# 3. Modelo de preços e execução

**Determinação do Atlas que motiva esta seção:** o simulador da V1 não representa
suficientemente a execução real. Esta seção corrige isso com o modelo de quatro preços.
**Fatos de base verificados (todos confirmados na V1):** (F-1) o sistema hoje não tem nenhum
dado M1 — todo M1 é coleta nova; não há backfill a partir de 1h/1d; (F-2) única fonte M1
verificada para cripto é a Coinbase (granularidade 60, máx. 300 candles/requisição; 2 anos
M1 = 3.504 requisições); (F-3) feeds de corretoras de binárias não têm API pública gratuita
de histórico M1; (F-4) o preço da corretora é OTC próprio, sem série histórica pública;
(F-5) o modelo de trade atual é: sinal da linha `i−1` executa no close da linha `i`; sem
expiração, sem payout, sem preço de corretora (N-04b, `backtest.py:207-230`).

**Convenção desta seção.** Preços em unidades da cotação do ativo (ex.: USD por BTC).
Divergência sempre em basis points (bps): 1 bp = 0,01% = 0,0001 em fração.
`bps(x) = x × 10.000`. Todos os timestamps são UTC, tz-aware, com precisão de segundo
(milissegundo quando a fonte o fornecer; nunca menos que o segundo). "Candle M1
`[t, t+1min)`" significa o candle cujo intervalo começa em `t` e termina em `t+1min`; seu
`close` é o preço de referência no instante `t+1min` — esta é uma convenção de simulação,
não um fato de mercado.

## 3.1 Modelo de quatro preços

### 3.1.1 Princípio

A V1 §4.2 regra 5 estabelece "dois preços, sempre". Esta seção refina a regra: **são
quatro preços, cada um com timestamp próprio, e nenhum deles pode ser derivado dos outros
sem hipótese explícita.** Fundir dois deles num único número é o erro de modelagem que a
V1 comete ao liquidar "no fechamento de `t+15`" sem dizer de quem é esse fechamento nem em
que instante exato ele foi observado.

### 3.1.2 Definições

| # | Preço | Símbolo | O que é | De onde vem | Timestamp | Granularidade mínima |
|---|---|---|---|---|---|---|
| P1 | **Preço de referência na entrada** | `P_ref_entrada` | Preço do mercado de referência no instante da entrada. É o preço que o sinal "vê" e sobre o qual a estratégia e o estimador foram treinados. | Série M1 canônica da fonte de referência (Coinbase p/ BTC/ETH; Dukascopy p/ EUR/USD — §9.2). Em simulação: `close` do candle M1 que termina no instante de entrada. | `t_entrada_ref`: instante do fechamento do candle de entrada (ex.: close do candle `[13:59, 14:00)` → `t = 14:00:00`). | M1 (candle fechado). Nunca tick, nunca candle em formação. |
| P2 | **Preço da corretora na entrada — o strike efetivo** | `P_broker_entrada` = `strike_efetivo` | Preço que a corretora efetivamente aplica como strike da opção. É o único strike que decide o desfecho real. Pode diferir de P1 por spread/OTC, por arredondamento da corretora e por latência entre decisão e execução. | Feed da corretora via camada 13 (fase paper, B6). Em simulação (modo-divergência, §3.6): cenário pré-registrado de divergência aplicado a P1. **Não existe série histórica pública deste preço (F-4).** | `t_entrada_broker`: instante em que a corretora confirma a entrada (o strike). Em simulação: `t_entrada_ref + latência simulada`. | Tick com timestamp (segundo). Em simulação M1, o valor é atribuído ao instante `t_entrada_broker`, nunca ao candle inteiro. |
| P3 | **Preço de referência na expiração** | `P_ref_liq` | Preço do mercado de referência no instante da expiração. É o preço que o backtest em modo-referência usa como preço de liquidação — e é só isso. | Série M1 canônica da mesma fonte de P1. Em simulação: `close` do candle M1 que termina no instante de expiração. | `t_exp_ref`: instante de expiração segundo o relógio de referência (`t_entrada_ref + expiração`). | M1 (candle fechado). |
| P4 | **Preço da corretora na liquidação** | `P_broker_liq` | Preço que a corretora efetivamente usa para liquidar a opção no instante de expiração. É o único preço de liquidação que decide o desfecho real. | Feed da corretora via camada 13 (fase paper, B6). Em simulação (modo-divergência): cenário pré-registrado aplicado a P3. **Não existe série histórica pública deste preço (F-4).** | `t_liq_broker`: instante em que a corretora registra a liquidação. Pode diferir de `t_exp_ref` por segundos (atraso de liquidação da corretora — ver §3.4.5). | Tick com timestamp (segundo). Em simulação M1, atribuído ao instante `t_liq_broker`. |

**Regras de integridade do modelo (normativas):**

- **R-3.1.1 — Quatro preços, quatro timestamps.** Nenhum registro de trade binário é
  válido sem os quatro preços e os quatro timestamps (§3.5). Um trade com P1 = P2 por
  construção (modo-referência) deve registrar explicitamente `modo = "referencia"` e
  `P_broker_entrada = NULL` (nunca copiar P1 para P2 — copiar fabrica um dado de
  corretora que não existe).
- **R-3.1.2 — P1 e P3 vêm da mesma fonte e da mesma série.** Misturar fontes entre
  entrada e liquidação (ex.: Coinbase na entrada, Dukascopy na expiração) é proibido: a
  divergência entre fontes contaminaria o desfecho. A fonte é campo do trade (§3.5) e
  parte da identidade do experimento (N-10).
- **R-3.1.3 — P2 e P4 nunca são "o preço de referência com spread".** Em
  modo-divergência eles são **cenários** com distribuição pré-registrada (§3.6.2), não
  observações. Em modo-corretora são **observações** da camada 13. A distinção
  cenário/observação é campo do trade e do relatório.
- **R-3.1.4 — O strike é P2, nunca P1.** Qualquer desfecho calculado contra P1 como
  strike é desfecho de referência, não desfecho da opção. A V1 §4 (componente 9) diz que
  o simulador devolve "strike" sem dizer qual — esta seção resolve: o strike do trade é
  `P_broker_entrada`; em modo-referência o strike é `P_ref_entrada` **por colapso
  declarado do modo** (§3.6.1), e o relatório deve dizer isso (§3.6.4).
- **R-3.1.5 — Precisão.** Preços registrados com a precisão nativa da fonte (sem
  arredondamento para exibição antes do cálculo do desfecho). Arredondar P2/P4 para a casa
  decimal da corretora é parte do modelo de divergência (arredondamento é divergência —
  ver risco R-PE-02) e deve ser parametrizado, não feito silenciosamente.

### 3.1.3 As duas divergências — e como cada uma afeta o desfecho

Definem-se duas divergências, medidas em bps, com sinal:

- **Divergência na entrada**, `d_entrada = (P2 − P1) / P1 × 10.000`. Para CALL,
  `d_entrada > 0` é adversa (strike efetivo acima do preço de referência); para PUT,
  `d_entrada < 0` é adversa (strike efetivo abaixo).
- **Divergência na liquidação**, `d_liq = (P3 − P4) / P3 × 10.000`. Para CALL,
  `d_liq > 0` é adversa (a corretora liquida abaixo da referência); para PUT,
  `d_liq < 0` é adversa.

O desfecho de referência (modo-referência) de um CALL é: `WIN ⟺ P3 > P1` (estritamente;
`P3 = P1` é empate — §3.4). O desfecho real (modo-corretora) de um CALL é:
`WIN ⟺ P4 > P2`.

A divergência total adversa ao CALL é `d_total = d_entrada + d_liq` (em bps, aproximação
de primeira ordem; a fórmula exata é `d_total = (P2/P1) · (P3/P4) − 1` em fração — ver
§3.1.4). A divergência total adversa ao PUT é `−d_total` com os sinais trocados.

**Consequência central:** a divergência não é um "custo" que se soma ao resultado — ela é
uma **variável de estado do trade** que decide o desfecho por si só. Um trade ganho por 12
bps na referência vira perda com 13 bps de divergência adversa total (§3.1.4). Isso é o
que a V1 §12.1 risco 1 chama de "fatal se ignorada", e é por isso que o modelo tem quatro
preços e não dois: com só dois preços (referência na entrada e na liquidação) a divergência
nem sequer é representável.

### 3.1.4 Exemplo numérico completo — CALL 15 min, BTC, payout 80%

**Parâmetros pré-registrados do exemplo:** ativo BTC-USD; fonte de referência Coinbase M1;
direção CALL; expiração 15 min; payout aplicado `q = 0,80`; stake 1 unidade; tie rule
`reembolso` (§3.4); modo de cálculo: os dois (modo-referência e modo-corretora) sobre o
mesmo trade.

| Campo | Valor |
|---|---|
| `t_decisao` | 2026-12-09 14:00:00 UTC (decisão tomada no fechamento do candle `[13:59, 14:00)`) |
| `t_entrada_ref` (P1) | 2026-12-09 14:00:00 UTC |
| `P_ref_entrada` (P1) | 100.000,00 |
| `t_entrada_broker` (P2) | 2026-12-09 14:00:03 UTC (latência de 3 s) |
| `P_broker_entrada` = strike efetivo (P2) | 100.050,00 |
| `d_entrada` | (100.050 − 100.000) / 100.000 = **+5,0 bps** (adversa ao CALL) |
| `t_exp_ref` (P3) | 2026-12-09 14:15:00 UTC (`t_entrada_ref` + 15 min) |
| `P_ref_liq` (P3) | 100.120,00 (close do candle `[14:14, 14:15)`) |
| `t_liq_broker` (P4) | 2026-12-09 14:15:02 UTC (atraso de liquidação de 2 s) |
| `P_broker_liq` (P4) | 100.040,00 |
| `d_liq` | (100.120 − 100.040) / 100.120 = **+8,0 bps** (adversa ao CALL) |
| `d_total` adversa | 5,0 + 8,0 = **13,0 bps** (exato: `(100050/100000)·(100120/100040) − 1 = 12,99 bps`) |

**(a) Desfecho pelo preço de referência (modo-referência).** CALL, strike de referência
100.000,00, `P_ref_liq` 100.120,00 > 100.000,00 → **WIN. Retorno: +0,80 stake** (payout
80%). Distância do preço de liquidação ao strike: 100.120 − 100.000 = 120,00 = **12,0 bps**.

**(b) Desfecho pelo preço da corretora (modo-corretora).** CALL, strike efetivo
100.050,00, `P_broker_liq` 100.040,00 < 100.050,00 → **LOSS. Retorno: −1,00 stake.** O
mesmo trade, os mesmos 15 minutos, o mesmo sinal: o resultado inverte porque o strike
efetivo é 5 bps pior e a liquidação efetiva é 8 bps pior.

**(c) O trade virado — e a magnitude necessária para virar cada caso.** Este exemplo
**é** o caso de divergência de desfechos: referência WIN, corretora LOSS, diferença de
resultado de 1,80 stake (+0,80 vs −1,00). A condição geral de virada para um CALL que
vence na referência é:

> **Um CALL vencedor na referência vira perdedor na corretora se e somente se a
> divergência total adversa exceder a distância do preço de liquidação de referência ao
> strike de referência:** `d_total > (P3 − P1) / P1`, em bps.
> Para um CALL perdedor na referência, a condição espelhada é:
> `d_total_favorável > (P1 − P3) / P1` para virar vencedor.
> Para PUT, os sinais invertem: virada quando a divergência total adversa ao PUT exceder
> `(P1 − P3) / P1` (vitória) ou `(P3 − P1) / P1` (derrota).

No exemplo: distância 12,0 bps; divergência total 13,0 bps; 13,0 > 12,0 → virada. **Um
único bp a menos de divergência (12,0 bps) e o trade não viraria** — a 12,0 bps exatos,
`P_broker_liq` seria 100.050,00 = strike efetivo → empate, resolvido pela tie rule
(§3.4), não vitória.

**Tabela de sensibilidade (CALL, payout 80%, `P1 = 100.000,00`):**

| Distância `P3 − P1` (bps) | `d_total` adversa que vira o trade | Leitura |
|---|---|---|
| 1 bp | > 1 bp | Trade decidido por 1 bp na referência é moeda ao ar na corretora: qualquer divergência adversa acima de 1 bp o vira. |
| 5 bps | > 5 bps | Com divergência típica de 5–10 bps, metade dos trades "ganhos por pouco" vira. |
| 12 bps | > 12 bps | O exemplo desta seção. |
| 20 bps | > 20 bps | Limiar de quarentena da V1 (regra 6): divergência persistente > 20 bps congela a série. Um trade ganho por 20 bps sobrevive a divergências abaixo do limiar de quarentena — mas não a uma divergência de 21 bps num único trade. |
| 50 bps | > 50 bps | Só divergência grande vira. |
| 100 bps | > 100 bps | Praticamente imune à divergência. |

**Consequência metodológica (normativa):** a fração de trades decididos por menos de `X`
bps é uma métrica obrigatória de todo relatório de backtest binário (distribuição da
distância `|P3 − P1|` em bps, com os percentis p10/p25/p50). Uma estratégia cuja maioria
dos acertos está a menos de 10 bps do strike é uma estratégia cuja vantagem medida vive
dentro da incerteza de divergência — e deve ser rotulada como tal (§3.6.4). Nenhum
veredito pode ser declarado sem essa distribuição.

## 3.2 Latência

### 3.2.1 Latência como evento registrado, não como parâmetro oculto

Latência não é um número que se "assume" no simulador e se esquece. É um **evento com
dois timestamps registrados por trade**:

- `t_decisao`: instante em que o motor de decisão (componente 7) emite CALL/PUT. Em
  simulação histórica: o fechamento do candle de decisão (o instante em que o sinal passa
  a ser conhecido sem lookahead — o close de `t` só existe em `t`).
- `t_entrada`: instante em que a entrada se efetiva (P2 é observado). Em simulação M1:
  `t_entrada = t_decisao` por hipótese (§3.3.1) **com `latencia_ms = 0` registrado como
  hipótese, não como medição**. Em paper (camada 13): o instante real de confirmação da
  corretora.
- `latencia_ms = t_entrada − t_decisao`, em milissegundos, **sempre registrada**,
  inclusive quando zero. Latência ausente no registro é campo ausente (§3.5), não latência
  zero.

A V1 §4.2 regra 6 recomenda "confirmação em até 5 s". Esta seção mantém **5 s como janela
de entrada pré-registrada padrão da V2** (valor inicial, congelado em
`FREEZE_BINARY_v1.json`, mudável só por nova versão + aprovação), e define o que
"confirmação" significa: a entrada só é válida se `t_entrada − t_decisao ≤ 5.000 ms`
**e** o payout observado em `t_entrada` ainda satisfizer a regra de decisão (§4.1 da V1)
— se o payout cair entre a decisão e a entrada, a decisão é reavaliada ou vira AGUARDAR.

### 3.2.2 Janela de entrada pré-registrada e o que acontece quando ela expira

- **Janela:** `janela_entrada_ms = 5.000` (padrão V2; pré-registrada por hipótese, parte
  da identidade do experimento — N-10).
- **Dentro da janela:** a entrada é executada no preço P2 observado em `t_entrada`; o
  strike é esse P2; a expiração conta a partir de `t_entrada` (não de `t_decisao`) — ver
  §3.2.4 sobre o relógio de expiração.
- **Janela expirada (`t_entrada − t_decisao > 5.000 ms`, ou sem confirmação):** a decisão
  **expira e vira AGUARDAR com motivo `entrada_perdida_latencia`** (a incluir no
  vocabulário fechado — §3.0 da V2). Não há "entrada atrasada com o preço antigo", não há
  re-tentativa automática no candle seguinte, não há execução silenciosa fora da janela. A
  decisão expirada é registrada em `binary_decisions` com `decisao_final = AGUARDAR`,
  `motivo = entrada_perdida_latencia`, `latencia_ms` (ou `NULL` com
  `motivo_latencia = sem_confirmacao`), e conta na taxa de AGUARDAR por motivo monitorada
  pelo componente 12.
- **Distinção normativa (resolve a ambiguidade da V1):**
  `latencia_acima_da_janela` = a entrada foi confirmada, mas fora da janela (o evento
  aconteceu tarde — registra-se `latencia_ms` e o trade **não** é executado; a decisão
  vira AGUARDAR com este motivo);
  `entrada_perdida_latencia` = não houve confirmação dentro da janela (o evento não
  aconteceu — `t_entrada` é `NULL`).
  Os dois motivos são distintos porque têm diagnósticos distintos: o primeiro indica
  lentidão do caminho de execução; o segundo, falha de confirmação.

**Inconsistência interna da V1 anotada (não resolvida aqui — decisão para Atlas/Kauã):**
a regra 6 (§4.2) determina que decisão expirada vira AGUARDAR `entrada_perdida_latencia`,
mas o vocabulário fechado de motivos de AGUARDAR (§4.1) não contém
`entrada_perdida_latencia` — contém `latencia_acima_da_janela`. A V2 propõe incluir
`entrada_perdida_latencia` no vocabulário fechado (ver §3.2.2), sem apagar
`latencia_acima_da_janela`: os dois motivos passam a ter significados distintos, acima.

### 3.2.3 Sensibilidade obrigatória a entrada atrasada (t+1 candle)

Toda avaliação binária (fases B3 em diante) inclui, obrigatoriamente, a **sensibilidade
de entrada atrasada**: reexecutar a mesma avaliação com cada entrada deslocada de **+1
candle M1** (o sinal da linha `i−1` executa no close da linha `i+1` em vez da linha `i` —
isto é, entrada em `t+1min` com expiração em `t+1min+expiração`). O resultado com atraso é
reportado ao lado do resultado base, com a mesma métrica e o mesmo IC. Uma estratégia
cuja vantagem some com 1 candle de atraso é uma estratégia que depende de execução
instantânea — e deve ser rotulada como tal; não pode ser aprovada sem que o relatório
declare a fragilidade.

**Por que 1 candle de atraso é grave — e por que é muito mais grave em 5 min:**

| Expiração | 1 candle de atraso = fração do horizonte | O que o atraso faz |
|---|---|---|
| 5 min | **1/5 = 20%** | Um quinto da vida da opção se passa antes da entrada. O preço de entrada muda por 1 minuto inteiro de movimento; o strike é outro; a janela de exposição ao movimento restante cai de 5 para 4 minutos de informação nova. |
| 10 min | 1/10 = 10% | Um décimo do horizonte. |
| 15 min | 1/15 = 6,7% | Um quinze avos — ainda material: 6,7% do horizonte e 1 minuto de movimento de preço incorporado ao strike. |

A aritmética é a mesma que a V1 §12.1 risco 5 enuncia para 5 min; esta seção a estende:
**o atraso relativo é `1/expiração_em_minutos`**, e por isso a comparação pré-registrada
5 vs 10 vs 15 min (§4.2 regra 3) **deve incluir robustez à latência como dimensão de
comparação**, não só taxa de acerto. Uma expiração de 5 min que vence a de 15 min no
backtest sem atraso e perde com atraso de 1 candle não é "melhor" — é mais frágil. O
critério de comparação entre expirações inclui, obrigatoriamente, a diferença
(base − atrasado) da taxa de acerto com IC.

**Agravante (risco R-PE-03, §3.7):** o atraso de 1 candle não é neutro — ele é
**adversamente selecionado**: o minuto de atraso é justamente o minuto em que o preço se
moveu na direção do sinal (é por isso que o sinal parecia bom), de modo que o strike
atrasado tende a ser pior que o strike pontual. A sensibilidade `t+1` mede isso
empiricamente; assumir atraso neutro é proibido.

### 3.2.4 O relógio de expiração (decisão normativa desta seção)

A expiração conta a partir de **`t_entrada` (a entrada efetiva, P2)**, não de
`t_decisao`. Consequências:

- Em simulação sem latência (`t_entrada = t_decisao`), as duas definições coincidem — o
  que esconde o problema. Por isso o simulador registra `t_exp = t_entrada + expiração`
  explicitamente, mesmo quando os dois instantes são iguais.
- Em paper, se a entrada atrasa 3 s, a expiração atrasa 3 s junto
  (`t_exp = t_entrada + 15min`). A alternativa — expiração fixa em
  `t_decisao + 15min` — encurtaria a vida da opção pelo atraso e misturaria latência com
  expiração; é rejeitada.
- **Exceção registrada, não escondida:** se a corretora real expirar em horários fixos de
  relógio (boundaries de 15 min — ver risco R-PE-05, §3.7), então `t_exp` é o próximo
  boundary ≥ `t_entrada + expiração`, e a expiração efetiva é maior que a nominal. Esse
  caso é parametrizado em §3.4.6 e é uma das regras de liquidação desconhecidas até a
  camada 13.

### 3.2.5 Latência no caminho de dados (não só na execução)

A V1 registra (N-11) que o cache atual tem TTL de 15 min e que `http.get` pode consumir
15 s + retries. Para o modelo de preços, isso significa: **a latência de observação do
preço de referência também é latência.** O coletor binário (componente 1) registra, por
lote, `latencia_coleta_ms` (tempo entre o fechamento do candle e sua disponibilidade na
série canônica). Se a série canônica atrasa, a decisão atrasa junto — e o atraso de coleta
entra em `t_decisao` como fato, não como hipótese. Em simulação histórica a latência de
coleta é zero por construção (os dados já existem); o relatório deve dizer isso.

## 3.3 Simulação aproximada por candles M1 vs simulação baseada em cotações reais

### 3.3.1 Os dois modos, definidos formalmente

| | **Modo A — Simulação aproximada por candles M1** | **Modo B — Simulação baseada em cotações reais** |
|---|---|---|
| **Definição** | Entrada no `close` do candle M1 de decisão; liquidação no `close` do candle M1 de expiração; P1 e P3 são closes de candle; P2 e P4 são cenários de divergência (§3.6.2) ou colapsados (modo-referência, §3.6.1). | Entrada no tick (ou na cotação) observado no instante `t_entrada`; liquidação no tick/cotação observado no instante `t_liq`; P1–P4 são observações com timestamp de segundo (ou melhor), da fonte de referência e da corretora respectivamente. |
| **O que assume** | (i) O `close` do candle M1 representa o preço no instante de fechamento; (ii) a entrada ocorre exatamente no fechamento; (iii) a expiração ocorre exatamente 15 velas depois; (iv) nada relevante acontece dentro do minuto. | (i) Os ticks existem e têm timestamp confiável; (ii) o feed da corretora é observável; (iii) a regra de liquidação da corretora é conhecida (§3.4). |
| **O que pode afirmar** | Desfechos **sob a hipótese de simulação** (§3.3.2); comparações relativas entre estratégias **na mesma hipótese**; sensibilidade a cenários de divergência e latência. | Desfechos sob execução real observada (paper); divergência real medida; latência real medida. |
| **O que NÃO pode afirmar** | Nada sobre execução em segundos específicos (§3.3.3). | Nada sobre o passado anterior à existência do feed (não há histórico de ticks da corretora — F-4); nada sobre outra corretora. |
| **Fase** | B1–B5 (desenvolvimento, validação, forward). | B6 (paper com feed real) em diante; nunca retroativo. |

### 3.3.2 A hipótese de simulação — declaração obrigatória

> **"Entrada no fechamento de uma vela M1 e expiração 15 velas depois é uma HIPÓTESE DE
> SIMULAÇÃO, não o contrato de uma corretora."**

Texto normativo a constar em todo relatório de simulação M1 (além do rótulo do §3.6.4): a
simulação supõe que (a) a opção é comprada exatamente no instante de fechamento do candle
de decisão, ao preço de fechamento desse candle; (b) a opção expira exatamente no instante
de fechamento do candle 15 minutos depois, ao preço de fechamento desse candle; (c) não há
saída antecipada, stop, take ou renegociação; (d) o payout é o payout aplicado registrado
por trade (§3.4.4). Qualquer desvio real de (a)–(d) — entrada segundos depois, expiração
em boundary fixo, liquidação por último tick, payout diferente — muda o desfecho de algum
trade, e a fração de trades afetados é desconhecida até a medição em paper.

A V1 §4 (componente 9) e §4.2 regra 3 apresentam a liquidação "no fechamento de `t+15`"
como se fosse a regra — sem marcá-la como hipótese. Esta seção corrige: **é hipótese, e
todo artefato que a usa deve dizê-lo.**

### 3.3.3 O que M1 sozinho NÃO comprova

| # | O que M1 sozinho NÃO comprova | Por quê | O que seria necessário para comprovar | Em que fase entra |
|---|---|---|---|---|
| N-M1-1 | **O preço de execução em segundos específicos.** O close do candle `[14:00, 14:01)` não diz qual era o preço às 14:00:03, quando a entrada real ocorreria. | Um candle M1 agrega ~60 s de negociação num único OHLC; o instante de execução vive dentro do minuto, e o preço dentro do minuto é desconhecido. | Ticks (ou candles de granularidade ≤ 1 s) da fonte de referência com timestamp, cobrindo o instante de execução; e, para o strike, ticks do feed da corretora. | B6 (paper): medição de latência e strike reais. Em B1–B5, a sensibilidade `t+1` (§3.2.3) é o substituto declarado — não a comprovação. |
| N-M1-2 | **O preço dentro do minuto.** O `high`/`low` do candle dizem os extremos, não a trajetória nem o preço num instante intermediário. | O candle registra 4 preços + volume; a ordem e o tempo dos movimentos dentro do minuto não existem no dado. | Série de ticks com timestamp, ou pelo menos candles de granularidade menor (ex.: 1 s) no minuto de interesse. | B6 para a corretora; para a referência, ticks Coinbase (se disponíveis) entram como estudo em B2 — nunca como reescrita do backtest M1. |
| N-M1-3 | **A ordem dos ticks no minuto de expiração.** Se o preço cruza o strike e volta dentro do minuto de expiração, o close não revela em que ordem isso aconteceu — nem se a corretora liquidou no cruzamento, no último tick ou no close. | O desfecho depende do preço **no instante** de liquidação; o close é um único ponto no fim do minuto, e a regra de liquidação da corretora (§3.4.2) pode usar outro ponto. | Ticks com timestamp no minuto de expiração (referência e corretora) + a regra de liquidação documentada da corretora. | B6 (paper). Em B1–B5, a regra de liquidação é parâmetro (§3.4.2) e a sensibilidade a regras alternativas é obrigatória. |
| N-M1-4 | **O que acontece quando o preço cruza o strike dentro do minuto e volta.** O candle pode fechar do lado "certo" tendo passado o minuto inteiro do lado "errado" — ou o inverso. | O payoff binário é função degrau do preço num instante; qualquer coisa que dependa da trajetória intra-minuto é invisível a M1. | Ticks com timestamp + regra de liquidação (se a corretora liquida por último tick, por close de candle próprio, ou por média — §3.4.2). | B6 (paper). Em B1–B5, registrar a fração de candles de expiração em que `high` e `low` estão em lados opostos do strike (o "cruzamento intra-minuto observável"): esses são os trades cuja liquidação M1 é mais incerta, e o relatório deve quantificá-los. |

**Regra normativa (R-3.3.1):** nenhum relatório, aprendizado ou hipótese pode afirmar —
ou insinuar — que o backtest M1 "prova" o preço de execução, o preço de liquidação ou o
desfecho de um trade real. O que o backtest M1 prova está delimitado em §3.6.1/§3.6.2. A
violação é o erro B5 com outro nome (afirmar sem a evidência que a afirmação exigiria).

## 3.4 Regras de liquidação — tudo parametrizado

Princípio: **tudo o que só se conhece com a corretora definida é parâmetro pré-registrado
do simulador, nunca constante escondida no código.** A camada 13 é o único lugar onde esses
parâmetros viram observações. Até lá, cada parâmetro tem: valores possíveis, hipótese
padrão da V2, justificativa, e o que a invalidaria.

### 3.4.1 Tie rule (regra de empate)

Valores possíveis:

| Valor | Significado | Retorno do trade empatado |
|---|---|---|
| `reembolso` | Empate devolve o stake | 0 |
| `perda` | Empate conta como derrota | −1 stake |
| `vitoria` | Empate conta como acerto | +payout |

**Hipótese padrão da V2: `reembolso`.** Por quê: é a regra mais comum nas corretoras de
binárias High/Low segundo o material verificado na V1 §9.1, e é a regra conservadora para
o apostador entre `reembolso` e `perda` (não a mais conservadora em absoluto — `perda` é
pior; `reembolso` é o meio-termo documentado). **Atenção:** "recomendado: reembolso, a
verificar por corretora" (V1 §4.2 regra 6) — a hipótese padrão não é fato.

**O que invalidaria a hipótese:** observação da regra real na corretora definida (camada
13, B6), ou documentação oficial da corretora. Se a corretora real usar `perda`, todos os
veredictos em modo-referência/divergência devem ser **recalculados** com a regra real
antes de qualquer decisão — a tie rule muda `p*` efetivo (ver abaixo) e muda o desfecho
de todo trade empatado.

**Correção da fórmula de empate (determinação do Atlas — corrige V1 §9.1).** Seja `e` a
fração de empates, `p_cond` a probabilidade de acerto **dado não-empate**, e `p_all` a
probabilidade de acerto **sobre todas as apostas** (empates no denominador), de modo que
`p_all = (1 − e) · p_cond`. Com empate reembolsado, o retorno esperado por aposta é:

> `EV = (1 − e) · (p_cond · q − (1 − p_cond) · 1) + e · 0`
> `EV > 0 ⟺ p_cond · (1 + q) − 1 > 0 ⟺ p_cond > 1 / (1 + q)`.

Ou seja: **com empate reembolsado, o equilíbrio condicional continua
`p_cond > 1/(1+q)` — o empate não muda o limiar condicional.** A fórmula
`(1 − e)/(1 + q)` vale apenas para `p_all`:

> `EV > 0 ⟺ p_all > (1 − e) / (1 + q)`.

A V1 §9.1 atribuiu a fórmula `(1 − e)/(1 + q)` a `p_cond` — **errado**. Consequência
prática: com `q = 0,80` e `e = 2%`, o limiar correto é `p_cond > 55,56%` (não 54,44%);
`p_all > 54,44%` é o limiar sobre todas as apostas. **Todo critério, relatório e decisão
deve declarar qual `p` usa (`p_cond` ou `p_all`) e qual `e` assume.** Usar o limiar
errado com `e` material é aprovar com 1,1 pp de folga inexistente (no exemplo: 54,44% vs
55,56%). Com tie rule `perda`, o equilíbrio é `p_all > 1/(1+q)` sem correção (o empate
já é derrota); com `vitoria`, `p_all + e > 1/(1+q)`.

**Empate exato em preço contínuo:** `P_liq = strike` exatamente é raro em cripto M1 (V1
§9.1: "raros, mas não zero"), mas o simulador deve definir empate por **igualdade exata
após a precisão registrada** (§3.1.2 R-3.1.5), nunca por tolerância silenciosa. Se a
corretora definir empate por faixa (ex.: `|P_liq − strike| ≤ δ`), `δ` é parâmetro (§3.4.2).

### 3.4.2 Preço de liquidação (qual preço decide o desfecho)

Valores possíveis:

| Valor | Significado |
|---|---|
| `close_candle_ref` | Close do candle M1 de referência que termina em `t_exp` (P3). |
| `ultimo_tick` | Último tick observado antes de `t_exp` (referência ou corretora, conforme o modo). |
| `tick_em_texp` | Tick observado no instante `t_exp` (ou o primeiro tick ≥ `t_exp`). |
| `media_minuto` | Média (aritmética ou ponderada por volume/ticks) dos preços no minuto de expiração. |
| `close_candle_broker` | Close do candle M1 próprio da corretora (se a corretora tiver candles próprios). |

**Hipótese padrão da V2: `close_candle_ref` em modo-referência e modo-divergência;
`ultimo_tick` da corretora em modo-corretora (a confirmar em B6).** Por quê:
`close_candle_ref` é o único preço de liquidação computável com os dados que existem (M1
de referência); qualquer outra regra exigiria ticks que não existem (N-M1-3). Em
modo-corretora, o último tick é o candidato mais provável para corretoras OTC — mas é
hipótese até a observação.

**O que invalidaria a hipótese:** a regra real da corretora (documentação ou observação
em B6). **Sensibilidade obrigatória:** toda avaliação em B3+ reporta o desfecho também
sob `ultimo_tick` simulado como "close do candle seguinte" (proxy declarado, não
medição) quando a diferença for material — ou declara por que não o faz. A fração de
trades cujo desfecho muda entre regras de liquidação é métrica obrigatória do relatório.

### 3.4.3 Payout por ativo/horário

Valores possíveis: payout fixo por ativo; payout por ativo e faixa horária; payout por
ativo, horário e expiração; payout contínuo variável (observado por trade).

**Hipótese padrão da V2: payout observado por operação, nunca assumido como constante
(V1 §4.2 regra 4); em simulação sem observação, payout de referência por (ativo,
expiração) pré-registrado por hipótese, com faixa declarada.** Por quê: a V1 §9.1/§12.3
registra que o payout real varia por ativo/horário (faixa 70–92% em material educativo,
não de corretora específica) e que o payout é o "custo" binário (N-37/COST-1 adaptado).
Um payout assumido global esconde o parâmetro que decide `p*` (N-20: PF e expectância
colapsam numa única condição parametrizada pelo payout).

**O que invalidaria a hipótese:** observação do payout real por ativo/horário na camada
13 (B6). Se o payout observado divergir sistematicamente do payout de referência da
hipótese, a hipótese é reavaliada — nunca ajustada retroativamente sobre os mesmos trades
(nova versão, novo pré-registro, regra 8).

### 3.4.4 Variação intradiária de payout

Parâmetro: `payout(t)` como função do horário (e, secundariamente, da
volatilidade/sessão). Valores possíveis: constante no dia; por sessão (Ásia/Europa/
América); por hora; por minuto (observado).

**Hipótese padrão da V2: payout por faixa horária, com no mínimo a distinção sessão de
alta liquidez vs. baixa liquidez por ativo, pré-registrada por hipótese; em simulação,
usar o payout da faixa horária da entrada.** Por quê: payout varia com liquidez e risco
da corretora ao longo do dia; assumir payout constante superestima `p*` nas horas ruins
e subestima nas boas. **O que invalidaria:** medição em B6 mostrando variação maior que
a modelada (ex.: payout caindo 10+ pp fora de sessão) — nesse caso o modelo de payout
por faixa é substituído por payout observado por trade, e as avaliações anteriores são
rotuladas com o modelo usado (nunca reescritas).

**Sensibilidade obrigatória (análogo binário de COST-1/A6):** toda avaliação reporta o
veredito também com **payout −10 pp** e **payout −20 pp** (V1 §10 B3 já exige "payout
−10 pp"). Uma estratégia aprovada a payout 80% e reprovada a payout 70% é uma estratégia
cuja aprovação depende do payout — e o relatório deve dizer isso, com o payout de
breakeven da estratégia (o payout mínimo em que o IC inferior de `p_cond` ainda supera
`p*`).

### 3.4.5 Atraso de liquidação da corretora

Parâmetro: `atraso_liq_ms = t_liq_broker − t_exp_ref` (≥ 0 por definição; a corretora não
liquida antes da expiração). Valores possíveis: 0 (liquidação no instante); 1–5 s (atraso
de processamento); > 5 s (atraso material).

**Hipótese padrão da V2: `atraso_liq_ms = 0` em simulação (registrado como hipótese); em
modo-corretora, o valor observado.** Por quê: sem observação, qualquer valor seria chute;
zero é o chute explícito e auditável. **O que invalidaria:** medição em B6. Um atraso de
liquidação de segundos importa porque o preço se move entre `t_exp_ref` e
`t_liq_broker` — e o movimento nesse intervalo é, por definição, fora da janela da opção.
Se o atraso for sistemático, ele é uma terceira divergência (além de `d_entrada` e
`d_liq`) e deve ser modelado como tal.

### 3.4.6 Expiração em boundary fixo vs. expiração rolante (t+15 min)

Parâmetro: `modo_expiracao ∈ {rolante, boundary}`.

- `rolante`: `t_exp = t_entrada + expiração` (15 min após a entrada, qualquer minuto). É
  a hipótese da V1 (§4.2 regra 3) e o padrão desta seção.
- `boundary`: `t_exp` = próximo múltiplo de 15 min no relógio (ex.: entrada 14:07 →
  expiração 14:15 ou 14:30, conforme a regra da corretora). Contratos reais de binárias
  frequentemente expiram em horários fixos, não em `t+15min` — a V1 N-04b menciona
  "expiração alinhada a boundaries de 15 min" como solução recomendada, em tensão com a
  regra 3 (rolante). **Esta seção registra a tensão como divergência aberta (DV-V2-02,
  §13): a V1 recomenda as duas coisas em lugares diferentes.**

**Hipótese padrão da V2: `rolante`.** Por quê: é a hipótese da regra 3 e a única
computável uniformemente sobre M1 histórico. **O que invalidaria:** a corretora real usar
boundaries — nesse caso a expiração efetiva é maior que a nominal (até +14 min num
boundary de 15 min), o horizonte real muda, e toda avaliação rolante deve ser recalculada
em modo-boundary antes de qualquer decisão. **Sensibilidade obrigatória:** a partir de B3,
toda avaliação de 15 min reporta também o resultado em modo-boundary (próximo boundary
de 15 min ≥ `t_entrada + 15min`), com a diferença declarada.

### 3.4.7 Resumo — tabela de parâmetros de liquidação

| Parâmetro | Valores possíveis | Padrão V2 | Invalidação |
|---|---|---|---|
| Tie rule | `reembolso` / `perda` / `vitoria` | `reembolso` | Regra real da corretora (B6) |
| Preço de liquidação | `close_candle_ref` / `ultimo_tick` / `tick_em_texp` / `media_minuto` / `close_candle_broker` | `close_candle_ref` (simulação); `ultimo_tick` (paper, a confirmar) | Regra real da corretora (B6) |
| Payout | fixo / por ativo / por ativo+hora / por trade | observado por trade; de referência por (ativo, expiração) em simulação | Payout real observado (B6) |
| Variação intradiária de payout | constante / por sessão / por hora / por minuto | por faixa horária (sessão) | Medição B6 |
| Atraso de liquidação | 0 / 1–5 s / > 5 s | 0 em simulação (hipótese registrada) | Medição B6 |
| Modo de expiração | `rolante` / `boundary` | `rolante` | Corretora real usar boundary |
| Faixa de empate `δ` | 0 (igualdade exata) / `δ > 0` | 0 | Regra real da corretora |

Todos os sete parâmetros entram no congelamento (`FREEZE_BINARY_v1.json`, V1 §9.3) e na
identidade do experimento (N-10). Mudar qualquer um deles é nova versão (regra 8), nunca
edição.

## 3.5 Contrato de dados mínimo — campos obrigatórios por operação

### 3.5.1 Tabela de campos (trade binário)

Toda operação (trade executado em simulação ou paper, e toda decisão AGUARDAR que a
antecedeu — ver §3.5.2) registra os campos abaixo. Tipos: `TEXT`, `REAL`, `INTEGER`,
`TIMESTAMP` (UTC tz-aware, ISO 8601 com `Z`). Obrigatoriedade: **O** = obrigatório
(ausência invalida o registro para avaliação); **C** = condicional (obrigatório quando
aplicável); **R** = recomendado (ausência gera alerta, não invalida).

| Campo | Tipo | Obrig. | Descrição |
|---|---|---|---|
| `trade_id` | TEXT | O | Identificador único do trade (uuid). |
| `decision_id` | TEXT | O | Ligação com `binary_decisions` (a decisão que originou o trade). |
| `symbol` | TEXT | O | Ativo (ex.: `BTC-USD`). |
| `source_ref` | TEXT | O | Fonte de referência (ex.: `coinbase`). Parte da identidade (R-3.1.2). |
| `direction` | TEXT | O | `CALL` / `PUT`. |
| `expiry_minutes` | INTEGER | O | Expiração nominal em minutos (5 / 10 / 15). Parte da identidade (N-10). |
| `modo_expiracao` | TEXT | O | `rolante` / `boundary` (§3.4.6). |
| `t_decisao` | TIMESTAMP | O | Instante da decisão (§3.2.1). |
| `t_entrada_ref` | TIMESTAMP | O | Instante de entrada de referência (P1). |
| `p_ref_entrada` | REAL | O | P1 — preço de referência na entrada. |
| `t_entrada_broker` | TIMESTAMP | C | Instante de entrada da corretora (P2). Obrigatório em modo-corretora e modo-divergência com latência simulada; `NULL` em modo-referência (com `modo` declarado). |
| `p_broker_entrada` | REAL | C | P2 — strike efetivo. `NULL` em modo-referência (nunca copiar P1 — R-3.1.1). |
| `strike` | REAL | O | Strike que decide o desfecho: `p_broker_entrada` quando existir, senão `p_ref_entrada` (modo-referência, colapso declarado). |
| `t_exp_ref` | TIMESTAMP | O | Instante de expiração de referência (P3) = `t_entrada_ref + expiração` (ou boundary, §3.4.6). |
| `p_ref_liq` | REAL | O | P3 — preço de referência na expiração. |
| `t_liq_broker` | TIMESTAMP | C | Instante de liquidação da corretora (P4). Obrigatório em modo-corretora; `NULL` em modo-referência. |
| `p_broker_liq` | REAL | C | P4 — preço da corretora na liquidação. `NULL` em modo-referência. |
| `latencia_ms` | INTEGER | O | `t_entrada − t_decisao` em ms (§3.2.1). Zero registrado como 0 (hipótese), nunca como `NULL` implícito. |
| `atraso_liq_ms` | INTEGER | C | `t_liq_broker − t_exp_ref` (§3.4.5). Obrigatório em modo-corretora. |
| `d_entrada_bps` | REAL | C | Divergência na entrada (§3.1.3). Obrigatória quando P2 existe. |
| `d_liq_bps` | REAL | C | Divergência na liquidação (§3.1.3). Obrigatória quando P4 existe. |
| `payout_aplicado` | REAL | O | Payout efetivamente aplicado ao trade (ex.: 0,80). Nunca o payout "de referência" sem declaração. |
| `payout_decisao` | REAL | O | Payout observado no momento da decisão (§4.1 da V1, condição 3). Se `payout_aplicado ≠ payout_decisao`, o trade registra a reavaliação ou o motivo. |
| `tie_rule` | TEXT | O | `reembolso` / `perda` / `vitoria` (§3.4.1). |
| `regra_liquidacao` | TEXT | O | `close_candle_ref` / `ultimo_tick` / ... (§3.4.2). |
| `stake` | REAL | O | Stake em unidades (fração da banca — §9.7 da V1). |
| `resultado` | TEXT | O | `win` / `loss` / `tie` (antes da tie rule) — o desfecho bruto. |
| `retorno_stakes` | REAL | O | Retorno em stakes após tie rule e payout: `+q`, `−1` ou `0`. |
| `modo_simulador` | TEXT | O | `referencia` / `divergencia` / `corretora` (§3.6). |
| `versao_divergencia` | TEXT | C | Versão do modelo/cenário de divergência (obrigatória em modo-divergência). |
| `motivo_aguardar` | TEXT | C | Obrigatório quando a decisão foi AGUARDAR (vocabulário fechado §4.1 da V1 + `entrada_perdida_latencia` — §3.2.2). Proibido quando o trade foi executado. |
| `series_id` / `batch_id` | TEXT | O | Identificador da série M1 / lote de coleta (manifesto + hash — §4 comp. 1 da V1). |
| `data_version` | TEXT | O | Versão da série canônica (`candles-bin-v1` etc.). |
| `strategy_name` / `strategy_version` | TEXT | O | Estratégia e versão (hash da `signal_fn` — §4 comp. 5 da V1). |
| `hypothesis_id` | TEXT | O | Hipótese pré-registrada (V1 §9.4). |
| `experiment_id` | TEXT | O | Experimento (descritor com expiração/payout — N-10, E1). |
| `calibration_version` | TEXT | O | Versão do estimador (`cal-bin-v1` etc.). |
| `criterios_version` | TEXT | O | Versão dos critérios (`criterios-bin-v1`). |
| `simulator_version` | TEXT | O | Versão do simulador binário (inclui versão deste modelo de preços). |

### 3.5.2 Decisões AGUARDAR também são registros

Toda decisão AGUARDAR registra `binary_decisions` com os mesmos campos de identificação
(`decision_id`, `symbol`, `t_decisao`, `direction` pretendida ou `NULL`, `expiry_minutes`,
`payout_decisao` quando observado, `motivo_aguardar`, `latencia_ms` quando aplicável,
versões). O motivo é obrigatório em 100% dos AGUARDAR (critério B1 da V1 §11). Um
AGUARDAR sem motivo é registro inválido, não "AGUARDAR genérico".

### 3.5.3 O que acontece quando um campo está ausente

**Regra geral: campo obrigatório ausente ⇒ trade "sem avaliação", nunca excluído
silenciosamente e nunca contado como vitória ou derrota.**

- O trade é **registrado** (append-only) com `status_avaliacao = "sem_avaliacao"` e
  `motivo_sem_avaliacao` (ex.: `p_broker_liq_ausente`, `payout_ausente`,
  `latencia_ausente`).
- O trade **não entra** em nenhuma métrica (taxa de acerto, EV, bootstrap, R1,
  walk-forward). Não entra no numerador nem no denominador.
- O trade **conta** no relatório de qualidade: número e fração de trades sem avaliação,
  por motivo, por (ativo × expiração). Se a fração sem avaliação ultrapassar o limiar
  pré-registrado (padrão V2: 5% por célula), a célula inteira é "sem avaliação" (não
  "reprovada", não "aprovada").

**Justificativa.** As duas alternativas são piores: (a) excluir silenciosamente cria viés
de seleção — os trades sem preço de liquidação não são aleatórios (são justamente os de
minutos com gap, de alta volatilidade, de falha de feed); (b) contar como derrota pune a
estratégia por falha de dado, e contar como vitória a premiaria. "Sem avaliação" é o único
tratamento que não mente em nenhuma direção — e é o mesmo tratamento que a Fase 4 já dá a
blocos com < 5 trades (A8/E7: "sem avaliação"). A regra aqui estende o precedente spot ao
nível do trade.

**Relação com o portão de qualidade V1–V9.** O portão V1–V9 (Fase 4 §4.2.3, adaptado a M1
— F5: timestamp UTC tz-aware; sem futuro; `timestamp > congelamento`; candle fechado; OHLC
estrutural; volume ≥ 0; duplicata conflitante = quarentena; salto de preço com flag) opera
**antes** do simulador, sobre os candles. O contrato desta seção opera **depois**, sobre os
trades. A relação é de complemento, não de substituição:

| Camada | O que barra | Efeito |
|---|---|---|
| Portão V1–V9 (candles) | Candle inválido (timestamp, OHLC, volume, duplicata, gap) | Candle em quarentena; nenhum trade nasce dele; o trade que nasceria dele nem chega a existir (não é "sem avaliação" — é inexistente, com a lacuna registrada no manifesto). |
| Contrato §3.5 (trades) | Trade com campo obrigatório ausente (preço, payout, latência, motivo) | Trade existe e é registrado como "sem avaliação" (§3.5.3). |

Um candle que passa no V1–V9 pode ainda gerar trade sem avaliação (ex.: payout não
observado no momento da decisão — falha da camada 13, não do candle). E um trade "sem
avaliação" por campo ausente **não** reabre a discussão do candle: o candle continua
válido; o que falhou foi o registro do trade. As duas camadas têm motivos distintos, e o
relatório distingue os dois contadores.

**Campo condicional ausente quando aplicável** (ex.: `p_broker_liq` ausente em
modo-corretora) tem o mesmo tratamento: "sem avaliação" com motivo. **Campo recomendado
ausente** gera alerta no boletim do monitor (componente 12), sem invalidar o trade.

## 3.6 Modos do simulador

### 3.6.1 Modo-referência

**Definição formal.** Só o preço de referência existe. Os quatro preços colapsam em dois:
`P2 := P1` (strike = preço de referência na entrada) e `P4 := P3` (liquidação = preço de
referência na expiração), **por colapso declarado do modo** — os campos
`p_broker_entrada` e `p_broker_liq` ficam `NULL` (§3.5.1, R-3.1.1). Divergência
`d_entrada = d_liq = 0` por definição do modo, não por medição. Latência `0` por hipótese
registrada.

**O que prova.** (i) Se a estratégia tem sinal preditivo sobre o preço de referência no
horizonte da expiração, **sob a hipótese de simulação** (§3.3.2); (ii) comparações relativas
entre estratégias, expirações e parametrizações, na mesma hipótese; (iii) a distribuição
da distância ao strike (§3.1.4), que mede a exposição à divergência.

**O que NÃO prova.** (i) Vantagem operacional em corretora — nenhuma; (ii) que o trade
executaria ao preço simulado; (iii) que o desfecho seria o mesmo com qualquer divergência
diferente de zero; (iv) rentabilidade. **Um resultado positivo em modo-referência não é
vantagem operacional comprovada** (Atlas, revisão da V1, ponto 6): é um candidato a ser
testado em modo-divergência e, depois, em modo-corretora.

### 3.6.2 Modo-divergência

**Definição formal.** Os quatro preços existem; P2 e P4 são **cenários** pré-registrados de
divergência aplicados a P1 e P3. O cenário é uma distribuição (ou um conjunto de valores
fixos) com versão própria (`versao_divergencia`, §3.5.1), parte do congelamento. Cenários
mínimos obrigatórios por avaliação:

| Cenário | `d_entrada` | `d_liq` | O que testa |
|---|---|---|---|
| `div-zero` | 0 | 0 | Equivale ao modo-referência (controle: o simulador deve reproduzir o modo-referência exatamente). |
| `div-fixa-5bps` | +5 bps adversa | +5 bps adversa | Divergência pequena e constante. |
| `div-fixa-10bps` | +10 bps adversa | +10 bps adversa | Divergência moderada e constante. |
| `div-fixa-20bps` | +20 bps adversa | +20 bps adversa | Divergência no limiar de quarentena da V1 (regra 6). |
| `div-aleatoria` | sorteada por trade, distribuição pré-registrada (ex.: normal truncada, média 0, desvio a calibrar em B0 — **a calibrar, não a inventar**: enquanto não houver medição, os cenários fixos são os normativos) | idem | Sensibilidade à variabilidade da divergência, não só ao nível. |

A direção adversa é por direção do trade (CALL: `d > 0` adversa; PUT: `d < 0` adversa —
§3.1.3). O cenário deve ser aplicado **simetricamente por direção** (a mesma magnitude
adversa para CALL e PUT), salvo hipótese pré-registrada em contrário (ex.: divergência
assimétrica medida — só em modo-corretora).

**O que prova.** (i) Robustez do candidato à divergência: a partir de que nível de
divergência o veredito some (o "ponto de quebra" em bps, com IC); (ii) a fração de trades
virados por cenário (§3.1.4); (iii) se a estratégia depende de acertos por poucos bps
(distribuição da distância ao strike).

**O que NÃO prova.** (i) O que a divergência real é — os cenários são hipóteses, não
medições; (ii) vantagem operacional; (iii) nada sobre uma corretora específica. Um
candidato robusto a 20 bps de divergência hipotética pode quebrar com 25 bps de
divergência real — e a divergência real é desconhecida até B6 (V1 §12.2, desconhecido
nº 1).

### 3.6.3 Modo-corretora

**Definição formal.** Os quatro preços são **observações**: P1/P3 da fonte de referência,
P2/P4 do feed da corretora via camada 13. Só existe na fase paper (B6 em diante), só com
a camada 13 implementada para observação, e só sobre trades cuja decisão foi registrada
antes da observação (sem lookahead: o feed da corretora no instante `t` só entra no
registro em `t` ou depois).

**O que prova.** (i) A divergência real (distribuição, magnitude, fração de trades
virados) — a medição que falta desde a V1; (ii) a latência real; (iii) o desfecho real do
candidato sob execução observada — o único resultado que pode sustentar uma afirmação
operacional, e ainda assim só para aquela corretora, naquele período, com aquele payout.

**O que NÃO prova.** (i) Nada sobre outra corretora; (ii) nada sobre o passado anterior
ao feed (não há histórico — F-4); (iii) que o resultado se repetirá (é uma medição, não
uma validação — a validação continua exigindo forward e holdout, V1 §9.5).

### 3.6.4 Rotulagem obrigatória dos relatórios — redação exata

**Proibição normativa.** É proibido apresentar resultado de modo-referência como resultado
operacional, como "lucro", como "vantagem" ou como "validação". A violação é o erro B5 com
outro nome.

**Rótulo obrigatório** (texto exato, a constar no cabeçalho de todo relatório, tabela ou
gráfico de resultados em modo-referência — e, com as adaptações indicadas, nos demais
modos):

> **MODO-REFERÊNCIA — PREÇO DE REFERÊNCIA APENAS. NÃO É RESULTADO OPERACIONAL. NÃO PROVA
> VANTAGEM EM CORRETORA. Desfechos calculados sobre o fechamento do candle M1 de
> referência; divergência e latência NÃO medidas (assumidas zero). Entrada no fechamento
> da vela + expiração 15 velas depois é HIPÓTESE DE SIMULAÇÃO, não contrato de corretora.**

Para modo-divergência, o rótulo é o mesmo com o terceiro período substituído por:

> **MODO-DIVERGÊNCIA — CENÁRIO HIPOTÉTICO DE DIVERGÊNCIA (versão
> `<versao_divergencia>`, cenários `<lista>`). NÃO É RESULTADO OPERACIONAL. A divergência
> real é DESCONHECIDA até medição em paper (fase B6).**

Para modo-corretora:

> **MODO-CORRETORA — OBSERVAÇÃO PAPER (`<corretora>`, período `<início>` a `<fim>`).
> Resultado observado, não validado. Válido somente para esta corretora e este período.**

Todo relatório traz, junto ao rótulo, o modo do simulador, a versão do modelo de
divergência, a tie rule, a regra de liquidação e o payout aplicado — sem esses cinco
campos, o número não é citável.

## 3.7 Novos riscos deste modelo (não listados ou subestimados na V1)

Os riscos da V1 §12.1 cobrem divergência (risco 1), latência em 5 min (risco 5) e
liquidação desconhecida (risco 7). Os riscos abaixo são **novos** (não listados) ou
**subestimados** (listados sem a consequência que têm no modelo de quatro preços).
Numeração própria: R-PE-01 a R-PE-07. (Consolidados também em (e), com os demais riscos
novos da V2.)

### R-PE-01 — Divergência correlacionada com volatilidade (piora justo quando o trade está perto do strike)

**O risco.** A V1 trata a divergência como um nível (cenários fixos de 5/10/20 bps). Na
prática, a divergência entre feed OTC e referência tende a crescer com a volatilidade e
com a velocidade do movimento — exatamente nos minutos em que o preço está perto do
strike e o desfecho está em jogo. Um cenário de divergência constante subestima a fração
de trades virados, porque os trades que a divergência vira são desproporcionalmente os
trades decididos por poucos bps (§3.1.4), que são desproporcionalmente os de alta
volatilidade. **A divergência não é independente do desfecho: ela é maior onde ela mais
importa.**

**Consequência.** O ponto de quebra medido em modo-divergência com cenários fixos é
otimista. **Mitigação:** o cenário `div-aleatoria` (§3.6.2) deve permitir correlação entre
divergência e volatilidade realizada do minuto (parâmetro pré-registrado, a calibrar em
B6); o relatório de modo-divergência traz a fração de trades virados **por tercil de
volatilidade**, não só a fração global. Em B6, a primeira medição a publicar é a
correlação divergência × volatilidade — antes de qualquer reavaliação de candidato.

### R-PE-02 — Strike efetivo sistematicamente pior que a referência (viés de seleção adversa do feed OTC)

**O risco.** O preço da corretora não é "a referência mais ruído": é um preço que a
corretora controla. Se a corretora sistematicamente oferece strike pior que a referência
na direção do trade (spread assimétrico, arredondamento contra o apostador, cotação
"congelada" no instante favorável à casa), então `E[d_entrada]` adversa é positiva para
todo trade — não é ruído de média zero, é um custo permanente por trade, invisível no
modo-referência e subestimado por cenários simétricos. É seleção adversa: o apostador só
vê o preço quando ele já é o pior dos dois.

**Consequência.** Uma estratégia com EV +2% por trade em modo-referência pode ter EV
negativo permanente se o viés médio for de 3 bps adversos por trade. **Mitigação:** em
modo-divergência, incluir cenário de viés sistemático (`d_entrada` com média adversa
fixa, ex.: +3 bps sempre adversos, não simétricos); em B6, medir `E[d_entrada]` por
direção e por ativo como primeira estatística — se o viés for sistemático, ele entra
como parâmetro do modelo de divergência (nova versão), não como "ruído".

### R-PE-03 — Atraso de entrada adversamente selecionado (o minuto de atraso é o minuto do movimento)

**O risco.** Parcialmente antecipado em §3.2.3, mas com a consequência subestimada na V1:
o atraso de 1 candle não desloca a entrada para um preço aleatório — desloca para o
preço **depois** do minuto em que o sinal se formou. Se o sinal se formou porque o preço
se moveu, o strike atrasado incorpora esse movimento contra o apostador. A sensibilidade
`t+1` mede o efeito médio; o risco é que o efeito seja **sistematicamente** adverso e
cresça com a força do sinal (sinais mais fortes = movimentos maiores no minuto de atraso
= strikes piores).

**Consequência.** Estratégias de momentum (as mais naturais em M1) são as mais punidas
pela latência — e são as que o backtest sem atraso mais favorece. **Mitigação:**
sensibilidade `t+1` obrigatória (§3.2.3) **por decis de força do sinal** (a degradação
com atraso deve ser reportada por faixa de `p_calibrada`, não só global); janela de
entrada de 5 s (§3.2.2) como proteção, não como detalhe.

### R-PE-04 — Empates concentrados e tie rule como parâmetro que decide veredito

**O risco.** A V1 assume empates "raros, mas não zero" e trata `e` como correção menor.
Em M1 de cripto, empates exatos de close são raros — mas empates **na cotação da
corretora** podem não ser: se a corretora arredonda o preço (ex.: BTC a 0,50 ou 1,00), a
grade de preços dela é grossa e empates ficam ordens de magnitude mais frequentes que na
referência. Com tie rule `perda`, cada empate é −1 stake; com `reembolso`, 0. A diferença
entre as duas regras, com `e = 5%`, é 5 pp de taxa de acerto efetiva — maior que a margem
de 2 pp da regra de decisão (§4.1 da V1).

**Consequência.** A tie rule pode decidir sozinha a aprovação ou reprovação de um
candidato — e ela é desconhecida até a camada 13. **Mitigação:** `e` medido por (ativo ×
expiração × modo) em todo relatório; sensibilidade obrigatória à tie rule (recalcular o
veredito sob `reembolso` e sob `perda`); se `e > 1%`, o critério usa a versão com `e`
explícito (§3.4.1) com `p_cond` e `p_all` declarados.

### R-PE-05 — Expiração em boundary de 15 min vs. expiração rolante (contratos reais expiram em horários fixos)

**O risco.** A V1 assume expiração rolante (`t+15min`) na regra 3 e menciona boundaries na
solução de N-04b — sem resolver (§3.4.6). Se a corretora real expira em boundaries fixos
(ex.: 14:00, 14:15, 14:30), então: (a) a expiração efetiva de uma entrada às 14:07 não é
14:22, é 14:15 (8 min) ou 14:30 (23 min) — o horizonte real varia de 1 a 29 min conforme
o minuto de entrada; (b) trades abertos em minutos diferentes do mesmo boundary expiram
juntos, correlacionando desfechos; (c) a comparação 5/10/15 min perde o sentido (15 min
rolante ≠ 15 min em boundary).

**Consequência.** Toda a validação rolante pode estar medindo o horizonte errado.
**Mitigação:** sensibilidade em modo-boundary obrigatória a partir de B3 (§3.4.6); a
decisão sobre o modo de expiração é pré-requisito de B6 (não se mede divergência real sem
saber quando a opção expira).

### R-PE-06 — Sobreposição e dependência: 15 trades simultâneos partilham 14/15 do caminho

**O risco.** A V1 registra (N-06, DV-6) que apostas binárias se sobrepõem e que o
bootstrap mensal é contestado — mas não extrai a consequência para o modelo de preços: 15
trades abertos em minutos consecutivos, todos com expiração de 15 min, partilham 14 dos
15 minutos de trajetória. Se a divergência de liquidação for persistente ao longo de
minutos (feed OTC deslocado por minutos, não por segundos), **os 15 trades viram
juntos**: a divergência não é ruído independente por trade, é choque comum. A fração de
trades virados e a variância da taxa de acerto são ambas subestimadas por qualquer modelo
que trate divergência por trade como independente.

**Consequência.** O `n` efetivo da amostra é muito menor que o número de trades (DV-6:
`n_efetivo ~ n/15` na aproximação conservadora; `n/11` no modelo base — §4.1), e a
incerteza da divergência é correlacionada — o IC da taxa de acerto que ignora isso é
estreito demais. **Mitigação:** cenários de divergência com **persistência temporal**
(divergência constante por bloco de minutos, não sorteada por trade); bootstrap por blocos
que respeitem a sobreposição (a decidir com a §4); relatório da fração de trades virados
por bloco de expiração, não só global.

### R-PE-07 — Arredondamento e grade de preços da corretora como divergência oculta

**O risco.** A corretora pode cotar BTC em incrementos de 1,00 ou 5,00 enquanto a
referência cota em centavos. O arredondamento do strike para a grade da corretora é uma
divergência determinística (até meio incremento por trade) que o modelo de "divergência
como ruído" não captura — e que é **adversa por construção** se o arredondamento for
sempre contra o apostador (strike arredondado para cima em CALL, para baixo em PUT). Meio
incremento de 5,00 em BTC a 100.000,00 é 2,5 bps por trade, todo trade, sempre.

**Consequência.** Um custo permanente de 2,5 bps/trade não aparece em nenhum cenário de
divergência simétrica de média zero. **Mitigação:** a grade de preços da corretora é
parâmetro do modelo de divergência (a registrar em B6); em modo-divergência, incluir
cenário de arredondamento adverso à grade (`strike = teto_para_grade(P1)` em CALL,
`piso_para_grade(P1)` em PUT); a precisão de registro (§3.1.2 R-3.1.5) proíbe arredondar
antes do cálculo do desfecho.

## 3.8 Decisões pendentes (para Atlas/Kauã) e dependências com as demais seções da V2

| # | Decisão / dependência | Proposta desta seção | Quem decide |
|---|---|---|---|
| D-3.1 | Incluir `entrada_perdida_latencia` no vocabulário fechado de AGUARDAR (§3.2.2) | Incluir, com a distinção de §3.2.2 | Atlas |
| D-3.2 | Janela de entrada de 5 s como padrão congelado (§3.2.2) | Manter 5 s (V1 regra 6) | Atlas |
| D-3.3 | Limiar de quarentena de divergência de 20 bps (V1 regra 6) | Manter como hipótese inicial; calibrar em B0/B6 | Atlas |
| D-3.4 | Tie rule padrão `reembolso` (§3.4.1) | Manter; corrigir a fórmula para `p_cond` vs `p_all` (determinação do Atlas) | Atlas (fórmula: já determinada; padrão: a confirmar) |
| D-3.5 | Modo de expiração: `rolante` vs `boundary` (§3.4.6) | Padrão `rolante`; sensibilidade boundary obrigatória em B3 | Atlas |
| D-3.6 | Limiar de "sem avaliação" (5% por célula, §3.5.3) | 5% como padrão inicial | Atlas |
| D-3.7 | Cenários de divergência obrigatórios (§3.6.2) | `div-zero` / 5 / 10 / 20 bps + `div-aleatoria` | Atlas |
| D-3.8 | Divergência DV aberta: V1 recomenda expiração rolante (regra 3) e boundaries (N-04b) | Registrar como divergência na consolidação V2 (DV-V2-02, §13) | Consolidador V2 (registrado); Atlas decide |
| Dep-3.1 | §1 (payout/breakeven): confirmar `p*` com `p_cond`/`p_all` e `e` | Esta seção usa `p* = 1/(1+q)` para `p_cond` (§3.4.1) | §1 |
| Dep-3.2 | §4 (estatística): bootstrap/R1 com sobreposição (R-PE-06) e `n_efetivo` | Remetido; o modelo de preços fornece `d_total` e distância ao strike como insumos | §4 |
| Dep-3.3 | §6 (risco/stake): o viés sistemático de strike (R-PE-02) e o custo de arredondamento (R-PE-07) entram no custo por trade | Remetido | §6 |
| Dep-3.4 | §6 (dados M1): latência de coleta (§3.2.5) e detecção de revisão de candle no minuto de expiração (N-M1-3) | Remetido | §6 |

## 3.9 Fontes e verificação

- V1 §4, §4.1, §4.2 (regras 5 e 6), §5, §9.1, §9.2, §9.7, N-04b, N-02, N-06, N-11,
  N-37, DV-6, Apêndice B.
- Aritmética do exemplo §3.1.4 verificada por cálculo direto: `d_entrada = +5,0 bps`;
  `d_liq = +8,0 bps`; `d_total = 12,99 bps`; distância referência = 12,0 bps;
  12,99 > 12,0 → virada. Correção de empate verificada: `EV = (1−e)·(p_cond·(1+q) − 1)`;
  `p_cond* = 55,56%` a `q = 0,80`, `e = 2%` → `p_all* = 54,44%`. (Recálculo independente
  do montador: ver Apêndice.)
- Nada foi alterado, commitado ou acessado fora do escopo: trabalho documental; holdout
  (`storage/history_4y/`) não acessado; V1 não editada.

---

# 4. Estatística e dependência

**Determinações do Atlas que governam esta seção:** (i) apostas abertas a cada minuto
compartilham boa parte do mesmo movimento de preço — milhares de operações NÃO são
milhares de observações independentes; (ii) o bootstrap mensal NÃO está aprovado como
método definitivo — métodos de blocos devem ser comparados e a cobertura dos ICs
demonstrada por simulações controladas; (iii) payout variável: não colapsar operações
heterogêneas num único teste binomial por payout médio; (iv) com empate reembolsado,
separar as duas definições de taxa de acerto (`p_cond` vs `p_all`) — a fórmula
`(1−e)/(1+q)` só vale para `p_all`.

**Regra desta seção:** nenhum método é escolhido aqui como definitivo. A V2 recomenda o
desenho da comparação e os critérios de decisão (§4.5). O vencedor — se houver — será
decidido pela evidência das simulações controladas (§4.4), após revisão do Atlas e
autorização de Kauã.

**Fatos de base do desenho (hipóteses de trabalho, não verdades estabelecidas):**
expiração principal 15 min; sinais possivelmente a cada minuto (até 15 apostas
simultâneas); cada aposta compartilha 14/15 do caminho de preço com a aposta do minuto
seguinte; o desfecho de cada aposta depende do sinal de `P_liq − strike`, não da magnitude
do movimento. Empates (`P_liq = strike` exato) têm probabilidade zero no modelo contínuo
usado aqui e são tratados como caso à parte (§4.6.5).

**Scripts de suporte (fora do repositório, nada no banco real):**
`sim_dependencia.py` (correlações analíticas + Monte Carlo + poder + payout) e
`sim_cobertura_piloto.py` (piloto de cobertura, R=200 réplicas). Todos os números citados
como "medidos" nesta seção vêm desses dois scripts; números "analíticos" vêm das fórmulas
derivadas abaixo. Nenhum dado real de mercado foi usado: não existe M1 no ORION (V1 §9.2).

## 4.1 Quantificação da dependência: apostas sobrepostas não são observações independentes

### 4.1.1 Modelo e derivação analítica

Modelo base (o mais simples que gera o fenômeno, e portanto o piso da dependência): preço
em log ou nível segue passeio aleatório com incrementos i.i.d. por minuto, drift zero,
`ΔP_t ~ N(0, σ²)`. Aposta CALL aberta no minuto `t`, expiração `t+D` (`D = 15` min):
desfecho `Y_t = 1{S_t > 0}`, onde `S_t = Σ_{j=0}^{D-1} ΔP_{t+j}` é a soma de `D`
incrementos.

Duas apostas com `k` minutos de diferença (`0 ≤ k < D`) compartilham `D−k` incrementos.
`S_t` e `S_{t+k}` são normais bivariadas com correlação de preço `ρ_preço(k) = (D − k) / D`.
A correlação entre os *desfechos* (indicadores) não é `ρ_preço`: para normal bivariada de
média zero vale `P(S_t > 0, S_{t+k} > 0) = 1/4 + arcsin(ρ_preço) / (2π)`, logo

```
Corr(Y_t, Y_{t+k}) = (2/π) · arcsin(ρ_preço(k)) = (2/π) · arcsin((D−k)/D),   k < D,
Corr(Y_t, Y_{t+k}) = 0,                                                    k ≥ D.
```

Atenção ao ponto que a V1 deixou implícito: **a correlação de desfecho é menor que a
fração de caminho compartilhado** (ex.: 14/15 = 93,3% do caminho compartilhado →
correlação de desfecho 0,766, não 0,933), porque o desfecho descarta a magnitude e só
guarda o sinal. Usar 14/15 como correlação superestimaria a dependência; usar `n/15` como
`n_efetivo` também a superestima — ver §4.1.3. O erro oposto — tratar as apostas como
independentes — é muito maior que ambos.

Tabela para `D = 15` (analítico, confirmado por Monte Carlo até a 3ª casa decimal, §4.1.2):

| lag k (min) | fração do caminho compartilhada `(15−k)/15` | Corr(Y_t, Y_{t+k}) |
|---:|---:|---:|
| 1 | 0,933 | **0,766** |
| 2 | 0,867 | 0,668 |
| 3 | 0,800 | 0,590 |
| 4 | 0,733 | 0,524 |
| 5 | 0,667 | 0,465 |
| 7 | 0,533 | 0,358 |
| 10 | 0,333 | 0,216 |
| 14 | 0,067 | 0,043 |
| ≥ 15 | 0 | 0,000 |

### 4.1.2 Verificação por Monte Carlo

Simulação (`sim_dependencia.py`): 4.000 caminhos de passeio aleatório, 3.000 minutos cada,
apostas CALL a cada minuto, expiração 15 min. Correlações empíricas: lag 1 = 0,7663; lag 2
= 0,6674; lag 5 = 0,4647; lag 10 = 0,2161; lag 14 = 0,0418; lag 15 = −0,0006; lag 30 =
0,0011 — todas dentro de ±0,001 do valor analítico. `p_cond` empírico = 0,4994 (esperado
0,5). Apostas não-sobrepostas (uma a cada 15 min): correlação lag 1 = 0,0006 e variância da
média igual à independente — ou seja, **espaçar as apostas pela expiração elimina a
dependência de sobreposição no modelo base** (não elimina dependências de regime — ver
§4.1.4).

### 4.1.3 O n efetivo e a regra prática `n/15`

Para `n` apostas consecutivas (1/min), a variância da média é

```
Var(Ȳ) = (p(1−p)/n) · [1 + 2·Σ_{k=1}^{D−1} (1 − k/n)·ρ_k],
```

onde `ρ_k = Corr(Y_t, Y_{t+k})`. Para `n >> D`, o fator de inflação tende a
`1 + 2·Σρ_k`. Com `D = 15`: `Σ_{k=1}^{14} ρ_k = 4,996`, fator de inflação **= 10,99**,
logo

```
n_efetivo ≈ n / 11,0    (modelo base: passeio aleatório, drift zero, 1 aposta/min, D = 15).
```

Verificação empírica da inflação da variância: n=150 → 10,22 (previsto finito 10,65);
n=1500 → 10,73 (previsto 10,96). (O valor n=15000 do primeiro cálculo foi descartado: a
série simulada tinha só 2.985 apostas; a inflação assintótica já está confirmada pelos
dois valores válidos.)

**A regra `n/15` da V1 (N-26) é conservadora — no modelo base.** Ela implica fator de
inflação 15, quando o correto é 10,99: subestima o `n_efetivo` em 26,7% (fator 1,36×).
Usá-la como aproximação de trabalho erra para o lado seguro (exige mais apostas do que o
necessário). Generalização por expiração `D` (mesma derivação, valores exatos por soma):

| Expiração D (min) | Σρ_k | Fator de inflação `1+2Σρ_k` | n_efetivo | Regra `n/D` (fator de conservadorismo) |
|---:|---:|---:|---|---:|
| 5 | 1,390 | 3,78 | n/3,78 | 1,32× |
| 10 | 3,188 | 7,38 | n/7,38 | 1,36× |
| **15** | **4,996** | **10,99** | **n/10,99** | **1,36×** |
| 30 | 10,434 | 21,87 | n/21,87 | 1,37× |
| 60 | 21,326 | 43,65 | n/43,65 | 1,37× |

Assintoticamente o fator tende a `≈ 1 + 0,727·D`, i.e. `n_efetivo ≈ n/(0,727·D)` — a regra
`n/D` é conservadora por ~1,36× para qualquer `D` neste modelo. **Mas a regra só é válida
dentro do modelo base.** Ela falha (deixa de ser conservadora, ou seja, passa a
superestimar o `n_efetivo`) em todas estas condições, que são as condições reais:

1. **Dependência além da expiração.** No passeio aleatório, `Corr = 0` para lag ≥ 15. Em
   mercado real há persistência de drift/regime, clustering de volatilidade,
   autocorrelação do sinal e seleção de apostas (a estratégia aposta mais quando o sinal
   persiste — as apostas passam a compartilhar também o *erro do sinal*, não só o caminho
   de preço). Qualquer correlação residual para lag ≥ 15 soma-se ao fator de inflação sem
   limite superior prévio.
2. **Apostas em rajada, não uniformes.** Se a estratégia dispara várias apostas no mesmo
   minuto ou em minutos vizinhos quando o sinal é forte, a fração de pares com lag
   pequeno cresce e o fator de inflação efetivo supera 10,99. O cálculo acima supõe grade
   uniforme de 1 aposta/min.
3. **Drift / habilidade (`p_cond ≠ 0,5`).** A fórmula `(2/π)·arcsin(ρ)` vale para drift
   zero. Com drift ou taxa de acerto verdadeira diferente de 0,5, a correlação de
   desfecho muda (a forma exata exige a bivariada não-centrada; o desenho de simulação do
   §4.4 cobre esse caso numericamente). A ordem de grandeza não muda, mas o valor exato
   10,99 não pode ser citado como universal.
4. **Empates e liquidação por preço de corretora.** Empates (`P_liq = strike`) e
   divergência referência × corretora introduzem uma componente de desfecho comum a
   apostas vizinhas (o mesmo erro de cotação afeta várias liquidações), fora do modelo de
   preço.

**Conclusão do §4.1:** `n_efetivo ≈ n/11` é o **piso otimista** da dependência (só
sobreposição, mercado sem memória). `n/15` é uma aproximação de trabalho conservadora
*dentro* desse piso. Nenhum dos dois números pode ser usado como correção definitiva: o
fator real deve ser **medido** nas simulações controladas (§4.4) e, depois, estimado nos
dados de desenvolvimento (autocorrelação empírica dos desfechos por lag, com IC). Até lá,
todo cálculo de poder e todo IC que use `n` bruto deve ser acompanhado do `n_efetivo` sob
a hipótese declarada — e o seletor nunca deve receber `n` bruto como se fosse amostra
independente.

**Reconciliação com o rascunho 02 (ver §13, DV-V2-05):** o rascunho 02 usa `n/15` em
§2.4.1/§2.4.4. Lê-se como a aproximação conservadora de trabalho, não como o valor exato
do modelo base (`n/11`). Em toda a V2, `n/11` é o valor do modelo base e `n/15` é a
aproximação conservadora; ambos exigem a hipótese declarada ao lado.

### 4.1.4 Consequência imediata (piloto): o IC ingênuo é catastrófico

Piloto (`sim_cobertura_piloto.py`, R=200 réplicas, 30 dias, 43.200 apostas/réplica, IC 90%
nominal, `p_cond` verdadeiro = 0,5): o IC de Wilson sobre o `n` bruto cobre o valor
verdadeiro em apenas **37,5%** das réplicas no cenário BM puro (largura média 0,0079 —
falsa precisão por fator ~3,2×: a largura correta é ~0,026). No cenário adversarial leve
(drift por regime, §4.4.3), 37,5% vira **41,5%**. Ou seja: **o IC ingênuo exclui o valor
verdadeiro em ~60% das réplicas sob o nulo** — qualquer regra de aprovação unilateral
construída sobre ele teria taxa de falso positivo muitas vezes acima do alfa nominal de
5%. Este é o mecanismo exato pelo qual M1 "fabricaria vantagem" (N-26). O piloto também
mostra que os métodos de bloco recuperam a cobertura (§4.3.5) — mas com R=200 (erro
padrão da cobertura ~2,1 p.p.) o piloto é evidência preliminar, não veredito: o estudo
completo (§4.4) exige R ≥ 1.000.

## 4.2 Métodos de bloco comparados

Unidade de reamostragem em todos os métodos abaixo: o **bloco de tempo de entrada**
(conjunto de apostas cujas entradas caem no bloco), reamostrado com reposição; a
estatística é a expectância binária (§4.6) ou a taxa de acerto, calculada sobre a amostra
reamostrada. A variável reamostrada é o retorno por operação `r_i ∈ {+q_i, −1, 0}` (V1
§9.6), nunca o preço. Empates entram como `r_i = 0` e contam no denominador da taxa de
acerto sobre todas as apostas (§4.6.5).

**Definição prévia obrigatória — "sessão".** Cripto é 24h; "sessão" não existe no mercado
e precisa ser definida por convenção pré-registrada antes de qualquer uso (ex.: blocos de
8h 00–08 / 08–16 / 16–24 UTC, ou sessão por liquidez). Sem definição congelada, "bloco
por sessão" não é um método — é um rótulo vazio. O mesmo vale para "dia" (dia UTC vs. dia
por sessão de negociação; para EUR/USD, dia UTC é a convenção natural).

| Método | O que preserva | O que quebra | Condição de validade | Custo: nº de blocos em 12 meses de forward |
|---|---|---|---|---|
| **(a) Mês de entrada** (V1 §9.6, atual) | Toda dependência intra-mês, incluindo regimes de dias/semanas; fronteiras de regime dentro do mês | Dependência que cruza a fronteira do mês (apostas de 31/jan 23:58 e 01/fev 00:02, dependentes, caem em blocos diferentes — fração pequena, ~0,07% das apostas, mas conceitualmente o método não é exato); e, decisivo, **só há 12 blocos** | Blocos ≫ escala de dependência (satisfeita com folga) **e** blocos suficientes para quantis estáveis (não satisfeita — ver abaixo) | **12** |
| **(b) Semana de entrada** | Dependência intra-semana (sobreposição + regimes de até dias); fronteira semanal análoga à mensal, fração ~0,3% das apostas | Dependência de escala > 1 semana (regimes mensais, deriva de calibração) é quebrada e tratada como independente | Escala de dependência ≲ 1 semana (a verificar empiricamente: autocorrelação dos desfechos por lag até 7 dias) | **52** |
| **(c) Dia de entrada** | Sobreposição (15 min ≪ 1 dia) e regimes intra-dia | Dependência inter-dia (regime que persiste dias, deriva do estimador, semana de mercado) é quebrada | Escala de dependência ≲ 1 dia — **falsa no caso geral** (regimes duram dias); válido só como método de referência/contraste, ou se a autocorrelação inter-dia medida for ≈ 0 | **365** |
| **(d) Sessão (bloco de 8h, convenção a congelar)** | Sobreposição; parte dos regimes intra-dia | Tudo que cruza a sessão (regimes de dias, overnight para forex) | Escala de dependência ≲ 8h — improvável como método único; útil como sensibilidade | **1.095** (3/dia) |
| **(e) Bloco de tamanho = expiração máxima (15 min)** | Exatamente a sobreposição (cada bloco contém no máximo as apostas que se sobrepõem entre si — na prática, com 1 aposta/min, 15 apostas por bloco) | Toda dependência de escala > 15 min (regimes, sinal persistente, deriva) — o método assume que ela é zero, o que é a hipótese mais forte e menos plausível da tabela | Dependência estritamente limitada à sobreposição (refutada em mercado real por construção: basta um regime de horas) | **35.040** |
| **(f) Bloco de 1h** | Sobreposição + dependência de até 1h | Dependência de escala > 1h | Escala de dependência ≲ 1h — improvável como método único | **8.760** |
| **(g) Blocos circulares (circular block bootstrap)** | Igual ao bloco não-sobreposto correspondente, mas elimina o efeito de borda (blocos podem começar em qualquer ponto, inclusive cruzando o fim da série) | O mesmo que o método-base quanto à escala; acrescenta leve dependência artificial entre blocos reamostrados que se sobrepõem na série original | Mesma condição do tamanho de bloco escolhido; recomendado quando o nº de blocos é pequeno (ex.: blocos mensais circulares) | Igual ao do tamanho escolhido |
| **(h) Bootstrap estacionário (Politis–Romano, tamanho de bloco aleatório ~Geom(p))** | Dependência em todas as escalas até a média do tamanho de bloco; série reamostrada estacionária | A escolha do tamanho médio de bloco é um parâmetro a calibrar (regra prática: tamanho médio ≈ escala de dependência estimada); variância do estimador maior que no bloco fixo | Tamanho médio de bloco ≳ escala de dependência; estacionariedade aproximada da série de desfechos | Depende do tamanho médio escolhido |
| **(i) Subsampling (m-out-of-n: subamostras contíguas de tamanho b ≪ n, sem reposição)** | Dependência dentro de cada subamostra; não exige estimar a distribuição bootstrap completa — estima diretamente a distribuição da estatística | Exige taxa de convergência conhecida da estatística; menos eficiente que bootstrap; escolha de `b` (regra: `b → ∞`, `b/n → 0`) | `b` ≫ escala de dependência e `b ≪ n`; estatística com limite conhecido | Nº de subamostras ≈ n (janelas deslizantes), mas efetivamente ~n/b independentes |
| **(j) Subamostra não-sobreposta + Wilson (sensibilidade, não bootstrap)** | Elimina a dependência de sobreposição por construção (1 aposta a cada 15 min); IC de Wilson válido sob independência residual | Descarta 14/15 das apostas (perda de poder ~11× em `n_efetivo` — na verdade é exatamente o `n_efetivo` do modelo base); não corrige dependência de regime | Independência residual entre apostas espaçadas (a verificar: se regimes persistem, nem esta é válida — vira então um *limite inferior* de incerteza, não um IC) | n/a (não é bootstrap; nº de apostas = n/15) |

**O problema central do método (a), em números.** Com B blocos, o bootstrap estima quantis
da distribuição da média reamostrando B unidades. Com B=12, a distribuição bootstrap da
média tem suporte pequeno e os quantis 5%/95% são instáveis: a fração de meses distintos
na reamostra varia muito, e um único mês atípico (ex.: mês de tendência forte) domina o IC.
Regra prática da literatura de bootstrap por blocos: **B ≥ 30 blocos** para quantis
minimamente estáveis (e B ≥ 50 preferível). O mês (B=12) fica 2,5× abaixo do piso; a
semana (B=52) passa; dia/sessão passam com folga. Esse é um argumento *contra* o mês que
independe da escala de dependência: o mês é o bloco mais seguro contra dependência e o
pior contra instabilidade de quantis. A V1 registrou os dois lados (F5 mantém o mês; F2/F3
contestam — DV-6) sem resolver; a resolução é empírica (§4.4), não por preferência.

**Custo computacional (a registrar, não a decidir aqui).** O custo do bootstrap cresce com
`n_resamples × n_trades` no laço atual (N-31: 5.000 trades × 100 resamples = 0,34 s →
10.000 resamples ≈ 34 s; 50.000 trades ≈ 340 s por avaliação). Blocos menores não reduzem
esse custo (o nº de apostas reamostradas é o mesmo); o que o reduz é vetorização ou
reamostragem por contagens agregadas por bloco (a média de Bernoulli por bloco basta para
o IC da taxa de acerto). A escolha do método não pode ser justificada por custo
computacional sem medir antes (B0).

### 4.2.1 Critérios de escolha (não preferência)

Um método de bloco só pode ser adotado como método decisório se cumprir **todos** os
critérios abaixo; cumprir parte deles não basta. A ordem é de eliminação (o primeiro
critério que falha elimina o método como decisório; ele pode sobreviver como
sensibilidade):

1. **C1 — Bloco maior que a escala de dependência.** O comprimento do bloco deve exceder
   a maior escala em que a autocorrelação dos desfechos (ou dos retornos por operação) é
   materialmente diferente de zero, medida nos dados de desenvolvimento com IC
   (correlograma por lag até 30 dias; "material" = correlação cujo IC exclui 0 ou cujo
   impacto na variância excede 5%). Bloco menor que a escala de dependência subestima a
   variância por construção.
2. **C2 — Blocos suficientes.** `B ≥ 30` blocos no período de avaliação (preferível
   `B ≥ 50`). Com B < 30 o método é no máximo exploratório: seus quantis não são
   estáveis o suficiente para um critério de aprovação. Consequência direta: **o mês de
   entrada (B=12 em 12 meses) não pode ser o método decisório único** — precisaria de 30
   meses de forward para ter 30 blocos, o que contraria o plano B5 (veredito em 12
   meses). Se o mês for mantido, tem de ser acompanhado de outro método que cumpra C2, e
   a decisão exige concordância entre eles (regra a pré-registrar).
3. **C3 — Cobertura demonstrada por simulação.** Cobertura empírica do IC 90% dentro de
   [87%, 93%] e taxa de falsos positivos ≤ 1,5× o alfa nominal, nos cenários do §4.4,
   incluindo o adversarial. Sem essa demonstração, o método não entra no caminho
   decisório — é a determinação do Atlas, não uma sugestão.
4. **C4 — Fronteiras alinhadas à estrutura de dependência.** Blocos definidos por tempo de
   *entrada* (não de liquidação — a aposta de 31/jan 23:58 liquida em fevereiro; sua
   entrada pertence a janeiro; o bloco deve ser o da entrada, com a liquidação carregada
   junto, mesmo que caia fora do bloco). Apostas cuja expiração ultrapassa o fim do
   período de avaliação são excluídas da avaliação (N-28), nunca liquidadas no último
   preço.
5. **C5 — Cobertura temporal efetiva, não só rótulos.** Os blocos devem cobrir o período
   de forma densa (E9/C-29: 12 rótulos de mês com 1 aposta cada não são 12 meses). Exigir
   fração mínima de blocos com densidade mínima de apostas (valor a pré-registrar;
   sugestão de partida para discussão: ≥ 80% dos blocos com ≥ 100 apostas, ou densidade
   declarada e justificada).
6. **C6 — Reprodutibilidade.** Seed, `n_resamples` (≥ 10.000, como o spot), tamanho e
   definição de bloco, e versão do método entram no descritor do experimento (E1/C-08) —
   sem isso, a reexecução com outro parâmetro é recusada ou irreprodutível, como já
   acontece no spot.

**Consequência imediata dos critérios:** nenhum método da tabela cumpre C1–C3 hoje,
porque C1 depende de medição em dados M1 que não existem e C3 depende das simulações do
§4.4, ainda não executadas. Isso não é um defeito desta seção — é o estado correto: **a
escolha do método é um resultado do estudo, não uma premissa dele.**

## 4.3 O que o piloto já mostra (e o que ele não mostra)

Piloto de cobertura (`sim_cobertura_piloto.py`; R=200 réplicas; 30 dias; 43.200 apostas de
15 min por réplica; IC 90% nominal; `p_cond` verdadeiro = 0,5; bootstrap com 2.000
resamples):

| Método | Cenário A: BM puro | Cenário B: drift por regime (adversarial leve) |
|---|---:|---:|
| Wilson ingênuo (n bruto) | cobertura **0,375**, largura 0,0079 | cobertura **0,415**, largura 0,0079 |
| Wilson s/ subamostra não-sobreposta (1/15) | 0,895, largura 0,0306 | 0,920, largura 0,0306 |
| Block bootstrap por **dia** (30 blocos) | 0,855, largura 0,0256 | 0,860, largura 0,0262 |
| Block bootstrap por **6h** (120 blocos) | 0,890, largura 0,0260 | 0,870, largura 0,0266 |

Leitura honesta: (i) o Wilson ingênuo é destruído pela dependência, como previsto —
cobertura 37–42% para um IC 90%; (ii) a subamostra não-sobreposta e o bootstrap por 6h
recuperam a cobertura nominal dentro do erro do piloto; (iii) o bootstrap por dia fica em
85,5–86,0%, abaixo da faixa de aceitação [87%, 93%] — **mas** com R=200 o erro padrão da
cobertura é ~2,1 p.p., então 85,5% está a menos de 2,2 erros padrão de 90% e não reprova
o método; o estudo completo (R ≥ 1.000) decidirá; (iv) nenhum método foi testado com
payout variável, com `p_cond ≠ 0,5`, com sinal real (seleção de apostas) ou com
divergência de corretora — o piloto cobre só o mecanismo de sobreposição. O piloto existe
para mostrar que o desenho do §4.4 é executável e que os métodos de bloco são capazes de
recuperar a cobertura; ele não escolhe o vencedor.

## 4.4 Desenho das simulações controladas (executável por quem implementar)

Objetivo: medir, para cada método candidato (§4.2), a cobertura empírica do IC 90% e a
taxa de falsos positivos, sob dependência conhecida — e decidir (§4.5) com base nesses
números.

### 4.4.1 Gerador de séries sintéticas (especificação completa)

**Preço (base).** Passeio aleatório discreto por minuto, `ΔP_t ~ N(μ_t, σ²)`, `σ = 1`
(escala arbitrária — só o sinal importa; fixar `σ = 1` e registrar). Série por réplica:
12 meses de minutos (`T = 525.600` min; para o estudo de cobertura pode-se usar 12 meses
completos — o custo é aceitável em numpy vetorizado; o piloto usou 30 dias e deve ser
estendido). Semente mestra pré-registrada (ex.: `seed = 7`, mesma convenção do spot), com
sub-seeds derivadas por `seed_base + índice_da_réplica` (independente de `N`, cf.
F-R1-5/C-62 — nunca acoplar a semente ao tamanho da simulação).

**Sinais sintéticos (a estratégia).** Dois regimes de sinal, ambos com taxa de acerto
verdadeira conhecida:
- **Sinal nulo (cenário principal):** a estratégia aposta CALL sempre (ou com
  probabilidade fixa por minuto, ex.: aposta em 100% dos minutos — o pior caso de
  sobreposição) e `μ_t = 0` → `p_cond_verdadeiro = 0,5` para CALL. Mede falso positivo
  puro.
- **Sinal com vantagem conhecida:** `μ_t = δ` constante nos minutos de aposta (ou, de
  forma equivalente, gerar o desfecho diretamente como Bernoulli com `p_cond` conhecido
  e depois impor a correlação de sobreposição via cópula gaussiana — ver "variante por
  cópula" abaixo), com `p_cond_verdadeiro ∈ {0,58; 0,60}` (vantagem pequena e realista;
  0,58 é o caso do §4.7). Mede cobertura sob a alternativa e poder.
- **Sinal com seleção (cenário realista):** a aposta só ocorre quando um sinal sintético
  `Z_t` (AR(1), `φ = 0,9`, observado com ruído) excede um limiar — as apostas passam a
  concentrar-se em períodos de sinal persistente. Este cenário testa a dependência via
  seleção, que o modelo base não tem. Pré-registrar `φ` e o limiar.

**Variante por cópula (recomendada como segundo gerador, para isolar `p_cond` de `μ`):**
gerar `S_t` (somas de 15 min) como normais correlacionadas com a matriz de correlação
exata do §4.1.1 (`ρ_preço(k) = (15−k)/15`) e limiar `S_t > Φ⁻¹(1−p)` para obter desfechos
Bernoulli(`p`) com a correlação de sobreposição exata. Vantagem: `p_cond` é parâmetro
direto, sem passar por drift. Desvantagem: não gera preços — não serve para testar o
simulador, só o estimador. Usar os dois geradores e exigir concordância qualitativa.

**Payouts sintéticos.** Dois sub-cenários, sempre com `q_i` registrado por operação:
- `q` constante = 0,80 (isola a dependência; nulo correto `p* = 0,5556`);
- `q_i` variável: metade 0,70 / metade 0,90 (caso do §4.6), e variante adversarial com
  `q_i` correlacionado com `p_i` (§4.6.3). O método sob teste deve usar o §4.6, nunca o
  payout médio.

**Empates.** No gerador por preço contínuo, empates têm probabilidade zero. Para testar a
regra de empate, incluir variante com preço discretizado em ticks (ex.: tick = 0,01·σ):
`P_liq = strike` ocorre com probabilidade positiva e conhecida; o desfecho vira
`r_i = 0` e a taxa de acerto deve ser reportada nas duas definições (§4.6.5). A variante
com ticks é obrigatória antes de qualquer uso com dados reais (em M1 de cripto, empates
exatos de close são raros mas não zero — V1 §9.1).

### 4.4.2 Cenários (matriz mínima)

| # | Cenário | Preço/sinal | p verdadeiro | O que testa |
|---|---|---|---|---|
| S0 | Nulo, BM puro | `μ=0`, aposta sempre | 0,5 (CALL); `p* = 0,5556` | Falso positivo puro sob só-sobreposição |
| S1 | Nulo, payout variável | `μ=0`, q 70/90 | EV = −0,0444/aposta (p=0,5 < p*) | Falso positivo com payout heterogêneo |
| S2 | Vantagem pequena | `μ` tal que p=0,58, q=0,80 | EV = +0,0444 | Cobertura sob a alternativa; poder |
| S3 | Vantagem zero no limiar | p = p* = 0,5556 exato | EV = 0 | **Caso mais importante para falso positivo:** o teste deve rejeitar ~alfa, não ~50% |
| S4 | Adversarial: drift por regime | Markov +d/−d, duração média 4h, p marginal 0,5 | 0,5 marginal | Dependência além dos 15 min (regime) |
| S5 | Adversarial: sinal AR(1) com seleção | Z AR(1) φ=0,9, aposta se Z > limiar | 0,5 (sob o nulo) | Dependência via seleção/persistência do sinal |
| S6 | Adversarial: volatilidade clusterizada + drift por regime | GARCH(1,1)-like em σ_t + Markov em μ_t | 0,5 marginal | Dependência de segunda ordem + regime combinados |
| S7 | Adversarial forte: regime longo | Markov com duração média 5 dias | 0,5 marginal | Blocos de dia/semana quebram? (espera-se que sim para dia; o método deve falhar aqui e o estudo deve mostrá-lo) |
| S8 | Empates por tick | Preço discretizado, tick = 0,01σ | p_win, p_empate conhecidos | Regra de empate e as duas definições de p |

S4–S7 são os cenários adversariais exigidos pelo Atlas: dependência **mais forte que a
esperada**. Um método que só passa em S0–S3 não é robusto — ele passa no mundo sem
memória. S7 existe para fazer métodos de bloco curto falharem de forma visível: se nenhum
método falhar em S7, o cenário está fraco demais e deve ser endurecido (duração média
maior), não celebrado.

### 4.4.3 Réplicas e precisão (justificativa)

A cobertura empírica `Ĉ` de um IC 90% em `R` réplicas tem erro padrão `√(0,9·0,1/R)`:
R=200 → 2,12 p.p. (piloto — insuficiente para decidir); **R=1.000 → 0,95 p.p.**
(recomendado como mínimo: a faixa de aceitação [87%, 93%] fica a ~3,2 erros padrão de
90%, então um método com cobertura verdadeira 90% raramente sai da faixa por acaso, e um
método com cobertura verdadeira 85% raramente entra); R=2.000 → 0,67 p.p. (recomendado
se o custo permitir — é o valor a usar quando dois métodos disputam a faixa). Para a taxa
de falsos positivos a alfa nominal 5% (unilateral), o erro padrão é `√(0,05·0,95/R)`:
R=1.000 → 0,69 p.p. (a faixa de aceitação ≤ 7,5% fica a ~3,6 erros padrão de 5%).
**Decisão: R = 1.000 réplicas por cenário e por método como mínimo; R = 2.000 no cenário
S3 (o mais sensível) e em qualquer comparação empatada.** Custo estimado: cada réplica
tem 525.600 minutos; gerar preços em numpy por réplica é trivial; o custo dominante é o
bootstrap por réplica (10.000 resamples × nº de blocos) — vetorizar por contagens
agregadas por bloco (N-31) e medir o tempo antes de fixar R; se o custo for proibitivo,
reduzir `T` para 6 meses **e registrar a perda** (menos blocos mensais), nunca reduzir R
silenciosamente.

### 4.4.4 Métricas de avaliação (todas reportadas por cenário e por método)

1. **Cobertura empírica do IC 90%** da expectância (ou de `p_cond`, conforme a
   estatística): fração de réplicas em que o IC contém o valor verdadeiro. Alvo 90%.
2. **Taxa de falsos positivos** a alfa nominal 5% (unilateral): fração de réplicas sob o
   nulo (S0, S1, S3, S4–S7 com EV ≤ 0) em que o critério "IC_inf(EV) > 0" (ou
   "IC_inf(p_cond) > p*") aprova. Alvo ≤ 5%.
3. **Viés do estimador**: `E[EV̂] − EV_verdadeiro` (deve ser ≈ 0; viés ≠ 0 indica erro no
   gerador ou no estimador, não no bootstrap — investigar antes de julgar o método).
4. **Largura média do IC** (e seu desvio padrão): métodos com cobertura correta mas IC 2×
   mais largo que o necessário são honestos, mas inúteis — a largura entra no desempate
   (§4.5).
5. **Taxa de "sem avaliação"**: fração de réplicas em que o método não produz IC (ex.:
   blocos insuficientes, célula com < 30 trades). Método que se abstém em 40% dos casos
   não pode ser comparado só pela cobertura dos 60% restantes — reportar cobertura
   condicional e incondicional.
6. **Estabilidade entre cenários**: pior cobertura entre S0–S8 (o método é julgado pelo
   pior cenário, não pela média).

### 4.4.5 Critérios de aceitação (pré-registrados antes de rodar)

- **Aprovado como método decisório:** cobertura empírica do IC 90% entre **87% e 93%**
  em **todos** os cenários S0–S6 e S8, **e** falso positivo **≤ 7,5%** (1,5× o alfa
  nominal de 5%) em todos os cenários de nulo, **e** taxa de "sem avaliação" ≤ 5%.
- **Aprovado com ressalva (sensibilidade, não decisório):** cobertura dentro de [87%,
  93%] em S0–S3 mas fora em algum cenário adversarial — o método pode acompanhar a
  decisão, nunca decidir sozinho.
- **Reprovado:** cobertura < 87% (subcobertura — o erro perigoso: aprova por ruído) ou
  > 93% em qualquer cenário S0–S6/S8 (sobrecobertura — o erro caro: o método é tão largo
  que nunca aprova nada; reprovado como decisório, mas pode sobreviver como limite
  superior conservador se registrado como tal), ou falso positivo > 7,5% em qualquer
  cenário de nulo.
- **Regra de desempate** entre dois métodos aprovados: menor largura média do IC (a igual
  cobertura, o método mais informativo vence); persistindo o empate, o de bloco maior
  (mais robusto a dependência não medida).

### 4.4.6 Pseudo-código (para quem implementar)

```
pré-registrar: seed_mestra=7, R=1000, cenários S0..S8, métodos (a)..(j), n_resamples=10000
para cada cenário S:
    para r em 1..R:
        preço, sinais, payouts = gerar(S, seed=seed_mestra + r)   # §4.4.1
        apostas = simular(preço, sinais)                          # (entrada, expiração, q_i, r_i)
        EV_verdadeiro = EV(S)                                     # conhecido por construção
        para cada método M:
            IC = bootstrap_por_blocos(apostas, M, n_resamples)    # percentil 5/95
            registrar: cobre_EV_verdadeiro?, IC_inf(EV) > 0?, largura, sem_avaliação?
agregar por (S, M): cobertura, falso_positivo, viés, largura_média, taxa_sem_avaliação
aplicar §4.4.5 e produzir a tabela de decisão §4.5
```

Exigências de implementação: o gerador e o estimador devem ser módulos separados com testes
próprios (o gerador é testado verificando que, sob o nulo, a taxa de acerto empírica converge
para o `p_cond` declarado e que a correlação por lag reproduz o §4.1.1); nenhuma semente
pode depender de `N` ou de `R` (F-R1-5); todo resultado é registrado com `(cenário, método,
seed, versão)` — sem isso, a comparação não é reproduzível.

## 4.5 Tabela de decisão: qual evidência decidirá (e o plano B)

**Nenhum método é escolhido nesta seção.** A tabela abaixo é o contrato de decisão: ela
será preenchida com os números do §4.4, e a leitura dela — não a preferência de ninguém —
decidirá.

| Resultado do estudo (§4.4) | Decisão |
|---|---|
| Um único método cumpre §4.4.5 em todos os cenários | Ele é o **método decisório**; os demais viram sensibilidade. Registrar a escolha com os números. |
| Dois ou mais métodos cumprem §4.4.5 | Desempate pela menor largura média do IC (§4.4.5); o perdedor vira sensibilidade obrigatória (a decisão exige concordância entre decisório e sensibilidade? — regra a pré-registrar antes do estudo, não depois de ver os números). |
| Nenhum método cumpre, mas algum cumpre em S0–S3 e falha só nos adversariais | Nenhum método decisório. **Plano B1:** aumentar o tamanho de bloco do melhor método (ex.: semana → mês, dia → semana) e re-rodar; se passar, adotar o bloco maior. |
| Nenhum método cumpre nem em S0–S3 | Erro provavelmente no gerador ou no estimador (viés ≠ 0, §4.4.4 item 3) — auditar o gerador antes de trocar o método. Não trocar de método para "achar" um que passe. |
| Todos os métodos sobrecobrem (> 93%) | **Plano B2:** o problema é excesso de conservadorismo — testar blocos menores (ex.: 6h, 1h) e o bootstrap estacionário com tamanho médio calibrado; se ainda sobrecobrirem, aceitar o mais estreito entre os sobrecobertos como decisório **com registro explícito** de que ele é conservador (custo: poder menor, veredito mais lento). |
| Nenhum método passa após B1 e B2 | **Plano B3 (inferência sem bootstrap):** (i) teste de permutação por blocos (permutar blocos inteiros entre "tratamento" e "controle" sintético — válido sob a hipótese de intercambialidade de blocos, mais fraca que a do bootstrap); (ii) inferência pela subamostra não-sobreposta + Wilson com `n_efetivo` (§4.2 método (j)) como critério principal — com o preço declarado de descartar 14/15 das apostas; (iii) **exigir mais meses de forward** (aumentar B para o método mensal: 30 meses para 30 blocos mensais) e adiar o veredito B5. A escolha entre (i), (ii) e (iii) volta para Kauã/Atlas com os números na mesa. |
| O estudo mostra que a escala de dependência real (C1) excede 1 mês | Nenhum bloco intra-série resolve; o veredito exige **mais anos** de forward ou aceitação formal de que a inferência será por subamostra espaçada (§4.2 (j)). Registrar como limitação estrutural do projeto, não como detalhe técnico. |

**O que acontece se nenhum método passar:** não se aprova estratégia nenhuma por outro
caminho. O default do seletor binário é AGUARDAR (§9.5 da V1), e a ausência de método de
inferência válido é motivo para **não decidir** — nunca para decidir com o método
reprovado. Essa é a consequência prática do B5: afirmar vantagem sem IC válido é o
defeito que a Fase 4 inteira existe para não repetir.

## 4.6 Payouts variáveis por operação

### 4.6.1 O método: bootstrap por blocos sobre o retorno por operação (abordagem principal)

**Abordagem recomendada (completa e justificada):** tratar cada aposta como uma observação
de retorno `r_i ∈ {+q_i, −1, 0}` (ganho = payout observado `q_i`; perda = −1 stake;
empate = 0), com `q_i` registrado por operação no momento da decisão, e estimar a
expectância por

```
EV̂ = (1/n) · Σ_i r_i,        EV = E[r_i].
```

O intervalo de confiança de `EV` vem do **bootstrap por blocos sobre os `r_i`** (§4.2,
método decidido pelo §4.5), nunca de uma fórmula binomial. Justificativa: (i) `r_i` já
contém o payout — não há nada a "corrigir" depois; (ii) a variância por operação é
heterogênea (`Var(r_i) = p_i·q_i² + (1−p_i−e_i) − EV_i²`, onde `e_i` é a prob. de empate
— ver §4.6.5) e o bootstrap por blocos a estima sem supor homogeneidade; (iii) a
dependência entre `r_i` vizinhos é preservada pelo bloco, exatamente como para a taxa de
acerto.

**Fórmula do IC (método percentil, a implementar):** reamostrar blocos com reposição
(`n_resamples ≥ 10.000`, seed registrada), calcular `EV̂*` em cada reamostra, tomar os
percentis 5% e 95% como IC 90%. Critério de aprovação: `IC_inf(EV) > 0` **estritamente**
(a V1 §9.1 já exige o limite inferior, não a pontual, mais a margem de segurança — a
margem continua sendo parâmetro congelado, não parte desta seção). **Variante BCa:** se o
piloto do §4.4 mostrar subcobertura do percentil simples com poucos blocos, testar o
intervalo BCa (bias-corrected and accelerated) como variante do mesmo método — mesma
estatística, correção de viés/assimetria; a decisão entre percentil e BCa segue a mesma
tabela do §4.5.

**Abordagens alternativas (registradas, não desenvolvidas aqui — o implementador escolhe
uma como sensibilidade, não como substituta):**
- **Teste de expectância ponderada com variância por operação:** `EV̂` como acima,
  variância estimada por `Var̂(EV̂) = (1/n²)·Σ Var̂(r_i)` com correção de dependência
  pelo fator de inflação do §4.1 (ou por variância de blocos — estimador "cluster-robust"
  por bloco). Válido só se a correção de dependência for a medida, não a suposta.
- **Regressão logística com offset de payout:** modelar `logit(p_i) = x_i·β` e testar
  `E[p_i·(1+q_i)] > 1` por delta-método ou bootstrap. Útil quando `p_i` varia com
  features observáveis; overkill para o critério global, mas é o caminho natural para o
  estimador calibrado (B2) — registrar como ponte, não como critério.

### 4.6.2 Por que o payout médio está errado (e quando ele acerta por acidente)

A expectância verdadeira com payouts heterogêneos é

```
EV_verdadeiro = E[p_i·q_i − (1 − p_i − e_i)] = E[p_i·(1 + q_i)] − (1 − E[e_i]).
```

O método do payout médio calcula `EV_médio = p̄·(1 + q̄) − 1` (ignorando empates), onde
`p̄ = E[p_i]`, `q̄ = E[q_i]`. A diferença é exata:

```
EV_verdadeiro − EV_médio = Cov(p_i, q_i)        (sem empates; com empates, soma-se o termo de e_i).
```

Ou seja: **o erro do payout médio é exatamente a covariância entre a probabilidade de
acerto e o payout.** O método acerta se e somente se `Cov(p,q) = 0` — isto é, se a
probabilidade de acerto for a mesma em todos os níveis de payout. Isso é uma hipótese
empírica sobre o mercado e sobre a estratégia, não uma propriedade matemática: corretoras
variam o payout conforme volatilidade, horário e fluxo — precisamente as condições em que
`p_cond` também varia. Assumir `Cov = 0` sem testar é assumir a conclusão.

### 4.6.3 Exemplo numérico (verificado em `sim_dependencia.py`)

**Caso pedido — metade a 70%, metade a 90%, `p_cond = 57%` igual nos dois grupos:**
`EV = 0,5·(0,57·0,70 − 0,43) + 0,5·(0,57·0,90 − 0,43) = 0,5·(−0,031) + 0,5·(0,083) =
+0,0260` (+2,6% por stake). O payout médio (80%) dá `0,57·1,80 − 1 = +0,0260` — **o
mesmo valor**. Neste caso o payout médio acerta, porque `p_cond` é igual nos grupos
(`Cov = 0`). A lição é o oposto da tranquilizadora: o método do payout médio acerta neste
exemplo *porque o exemplo foi construído com `p_cond` constante* — e nada garante isso nos
dados reais. O teste correto não é "o payout médio dá o mesmo número neste exemplo", e
sim "o payout médio dá o mesmo número *quando `p_cond` varia com `q`*" — e aí ele falha:

**Caso com `p_cond` heterogêneo (inversão de sinal):** grupo A: `q = 60%`, `p_cond = 66%`
(`EV_A = +0,0560`); grupo B: `q = 100%`, `p_cond = 45,2%` (`EV_B = −0,0960`).
EV verdadeiro = `0,5·0,0560 + 0,5·(−0,0960) = −0,0200` (−2,0% por aposta — prejuízo).
Payout médio: `p̄ = 55,6%`, `q̄ = 80%` → `EV_médio = 0,556·1,80 − 1 = +0,0008`
(≈ breakeven). **O payout médio diz "breakeven" e o verdadeiro é −2,0%/aposta.** Erro =
`Cov(p,q) = −0,0208`, exatamente como prevê a fórmula do §4.6.2. Um teste binomial com
`p0 = 55,6%` sobre as vitórias agregadas (55,6% de acertos) diria "sem evidência contra o
nulo" e esconderia um prejuízo de 2% por aposta. É por isso que o Atlas proibiu o colapso
por payout médio — e por isso que o teste binomial agregado é proibido como critério quando
`q` varia (V1 §9.6: `p0 = p*` só vale para payout único por célula).

**Erro máximo do payout médio (condições exatas).** Para dois grupos com
`Δp = |p_A − p_B|` e `Δq = |q_A − q_B|`, `|Cov(p,q)| ≤ Δp·Δq/4`. Ex.: `Δp = 0,20`,
`Δq = 0,40` → erro máximo de 2,0 p.p. por aposta — da mesma ordem da própria EV que se
tenta medir (+2,6% no exemplo acima). O payout médio só é aceitável quando **todas** as
condições abaixo são demonstradas nos dados (por célula, não globalmente): (a) `p_cond`
homogêneo entre grupos de payout (teste de homogeneidade com poder declarado — ausência
de significância com n pequeno não é homogeneidade); (b) `|Cov(p,q)|` estimado com IC, e
o IC do erro máximo contido dentro de uma tolerância pré-registrada (ex.: erro máximo <
0,5 p.p./aposta, ou < 20% da EV estimada — valor a decidir com o Atlas); (c) a decisão
final usa o método do §4.6.1 de qualquer forma, com o payout médio só como checagem de
sanidade. Na prática: **não há caso em que o payout médio deva ser o método primário**,
porque o método por `r_i` custa o mesmo e não precisa da hipótese. O payout médio
sobrevive apenas como diagnóstico.

### 4.6.4 Casos de teste conceituais (para a implementação do §4.6.1)

1. **Payout constante:** o método por `r_i` deve reproduzir o teste binomial com
   `p0 = p*` (a menos da correção de dependência — o binomial é o caso particular
   independente).
2. **Exemplo do §4.6.3 (p heterogêneo):** o método deve estimar EV ≈ −0,020 e o IC deve
   excluir 0 para o lado negativo com n suficiente; o payout médio deve ser reportado ao
   lado como contraste (+0,0008).
3. **Payout correlacionado positivamente com p** (ex.: corretora paga mais quando o
   mercado está "fácil"): o método por `r_i` deve capturar EV maior que o do payout
   médio — o erro também existe para o outro lado.
4. **Um único grupo de payout domina a amostra** (ex.: 95% das apostas a 80%): o método
   deve degradar graciosamente para o caso de payout constante; grupos com < 30 apostas
   não geram estimativa própria (reportar "sem poder" por grupo, nunca estimativa pontual
   sem IC).
5. **Empates materiais** (variante com ticks, §4.4.1): `r_i = 0` deve entrar na média e
   no denominador; o IC da EV deve alargar-se corretamente (empates reduzem a variância
   por operação mas não mudam a EV se o reembolso for total).

### 4.6.5 Empates: as duas definições (correção do Atlas à V1)

A V1 §9.1 trazia `p > (1−e)/(1+q)` como "a fórmula com empate". O Atlas corrigiu: essa
fórmula só vale para `p` definido **sobre todas as apostas** (empates no denominador). A
definição condicional — `p_cond = P(acerto | não-empate)` — mantém o equilíbrio
`p_cond > 1/(1+q)`. As duas são válidas; misturá-las é o erro. Regras para esta seção:
- A estatística primária é a **EV sobre `r_i`** (§4.6.1), que não precisa de nenhuma das
  duas definições: empate é `r_i = 0` e some-se.
- Quando a taxa de acerto for reportada (ex.: para comunicação, ou como estatística
  secundária), declarar sempre qual definição está em uso e reportar `e` (taxa de empate)
  ao lado.
- Se `e < 1%` (a verificar nos dados M1 reais), o empate pode ser tratado como
  desprezível **com registro**; se `e ≥ 1%`, as duas definições passam a ser obrigatórias
  no relatório.

## 4.7 Poder estatístico e pisos (com dependência)

### 4.7.1 Refeitura da análise de poder (Bernoulli com dependência)

Pergunta: quantas apostas são necessárias para detectar `p_cond = 58%` vs. `p* = 55,6%`
(payout 80%) com poder 80% a alfa 5% (unilateral)?

**Caso independente (referência).** Aproximação normal:
`n = [(z_0,95·√(p0(1−p0)) + z_0,80·√(p1(1−p1))) / (p1−p0)]² = 2.543`.
Exato (binomial unilateral, busca fina): **n = 2.551 apostas independentes** (poder 80,1%).
A V1 (N-27) cita "~2.700" — consistente: a diferença vem de alfa bicaudal ou correção de
continuidade na conta original. O número a usar é **2.551** (unilateral, exato); se o Atlas
exigir alfa bicaudal 5%, o número sobe para ~3.240 (a registrar — o pré-registro deve
fixar unilateral vs. bicaudal antes do estudo, não depois).

**Com sobreposição total (1 aposta/min, D = 15).** Multiplica-se pelo fator de inflação do
§4.1.3 (10,99): **n_bruto = 2.551 × 10,99 ≈ 28.038 apostas**. Com a regra conservadora
`n/15`: **38.265 apostas**. Em tempo de relógio:

| Regime de operação | Apostas/dia | Dias p/ 28.038 brutas | Meses (30d) |
|---|---|---:|---:|---:|
| 1/min, 24h | 1.440 | 19,5 | 0,65 |
| 1/min, sessão de 8h | 480 | 58,4 | 1,95 |
| 1/15 min (não-sobrepostas), 24h | 96 | 26,6 | 0,89 |
| 1/15 min (não-sobrepostas), sessão de 8h | 32 | 79,7 | 2,66 |

Leitura: **o poder não é o gargalo do calendário** — 28 mil apostas acumulam-se em semanas
com 1 aposta/min, e mesmo com apostas não-sobrepostas em sessão de 8h bastam ~2,7 meses. O
gargalo é outro: a cobertura temporal (12 meses distintos, regimes) e o nº de blocos (C2,
§4.2.1). Confundir "tenho poder" com "tenho evidência" é o erro que o piso de 12 meses
existe para evitar. As duas exigências são independentes e ambas precisam ser cumpridas:
poder **e** calendário.

### 4.7.2 Por que 30 trades não bastam — e para que bastam

Com `n_efetivo = 30` independentes, a diferença detectável com poder 80% é `≈ 0,225` —
ou seja, só se detecta `p_cond ≈ 78%` vs. `p* = 55,6%`. Uma estratégia realista com
`p_cond = 58%` tem, com n=30, poder de **6,2%** — indistinguível do alfa de 5%. E 30
apostas **brutas** sobrepostas (30 minutos de operação) correspondem a
`n_efetivo ≈ 30/11 ≈ 2,7` — poder essencialmente igual ao alfa, ou seja, **nenhuma
informação estatística**. O piso de 30 trades do seletor spot (e o piso SAMP-1 de 5,
calibrado para o spot) não podem ser herdados como pisos binários: no spot, 30 trades em
1h/1d espalham-se por semanas; em M1, 30 trades cabem numa manhã.

**Para que 30 trades bastam:** (i) estatística descritiva e teste de fumaça do pipeline (o
simulador roda, os registros são íntegros, os motivos de AGUARDAR funcionam); (ii) estágio
F1 do forward (V1 §9.5: ≥ 30 trades descritivos, **rotulados sem validade estatística**);
(iii) detecção de falha catastrófica (ex.: `p_cond` observada muito abaixo do breakeven
com margem enorme — que ainda assim exige IC, não pontual). Para **aprovação
estatística**, o piso passa a ser o do §4.7.3.

### 4.7.3 Pisos binários propostos (para decisão, não adotados aqui)

O piso SAMP-1 binário deve ser **triplo** (as três condições cumulativas; o valor de cada
uma é proposta para decisão do Atlas, não constante desta seção):

1. **Poder:** `n_efetivo ≥ 2.551` (ou o n correspondente à expiração e ao payout da
   célula, recalculado pela fórmula do §4.7.1 — o piso é por célula, não global, porque
   `p*` e `D` variam por célula).
2. **Blocos:** `B ≥ 30` blocos do método decisório (§4.2.1 C2) — o que, para blocos
   semanais, significa ≥ 30 semanas; para blocos mensais, ≥ 30 meses (incompatível com
   B5 em 12 meses — ver §4.5, plano B3(iii)).
3. **Calendário:** ≥ 12 meses distintos de entrada com densidade mínima (C5), herdado da
   V1 — o poder não dispensa o calendário.

Relação com o SAMP-1 spot (piso 5, B2 §4): o piso spot era um piso contra "n=2 entra no
banco"; o piso binário é um piso contra "n=28.000 correlacionados fingem ser n=28.000
independentes". O problema inverteu-se (N-27): não é falta de `n`, é excesso de `n`
correlacionado. Por isso o piso binário é expresso em `n_efetivo`, não em `n` bruto — e
por isso nenhum piso em `n` bruto, por maior que seja, substitui o cálculo de poder.

## 4.8 O que esta seção NÃO conseguiu verificar ou decidir (limites honestos)

1. **Nenhum dado real.** Não existe M1 no ORION; todos os números de dependência vêm do
   modelo de passeio aleatório e de simulações sintéticas. A escala real de dependência
   (C1) — regimes, persistência de sinal, clustering — é desconhecida e só será medida em
   B0/B3, com dados reais. O fator 10,99 é um piso teórico, não uma medição de mercado.
2. **Nenhum método escolhido.** Por desenho (§4.5): a escolha depende do estudo do §4.4,
   ainda não executado. O piloto (R=200) sugere que blocos de 6h e a subamostra
   não-sobreposta recuperam a cobertura, e que o bloco diário fica no limite inferior —
   mas com erro padrão de 2,1 p.p. nada disso é veredito.
3. **Drift/habilidade na correlação.** A fórmula `(2/π)·arcsin(ρ)` vale para drift zero.
   Sob a alternativa (`p_cond ≠ 0,5`) a correlação exata de desfecho exige cálculo
   numérico (bivariada não-centrada); o §4.4 cobre o caso por simulação, mas esta seção
   não apresenta a fórmula fechada para ele.
4. **Empates.** A probabilidade real de empate em M1 de cripto (`e`) é desconhecida; a
   variante com ticks do §4.4.1 é especificação, não medição. Se `e` for material, os
   números de poder do §4.7 mudam (o denominador efetivo cai) — a refazer com `e` medido.
5. **Divergência referência × corretora.** Toda a análise é sobre **um** preço. A
   divergência entre preço de referência e preço efetivo da corretora (V1 §4.2 regra 5;
   determinação do Atlas sobre 4 preços) é uma segunda fonte de dependência — o mesmo
   erro de cotação afeta várias liquidações — que esta seção não modela. O método de
   blocos a tratará como parte da dependência intra-bloco **se** o bloco for maior que a
   escala dessa divergência; isso é hipótese, não resultado.
6. **Custo computacional do estudo.** O §4.4 exige R=1.000 réplicas × 9 cenários × ~10
   métodos com 10.000 resamples cada. O custo não foi medido; se for proibitivo, a
   primeira redução deve ser em `T` (com registro da perda), nunca em R silenciosamente —
   mas a viabilidade final só será conhecida na implementação.
7. **Walk-forward e R1 sob dependência.** Esta seção cobre bootstrap/IC. O R1 binário com
   entradas aleatórias **sobrepostas** (o nulo correto — entradas aleatórias não-sobrepostas
   subestimam a variância nula e geram falsos positivos) e o walk-forward com janelas
   curtas (N-28: apostas truncadas na fronteira) são problemas vizinhos, citados aqui
   apenas como requisitos de interface: o R1 deve gerar entradas aleatórias com a mesma
   estrutura de sobreposição da estratégia, e as janelas WF devem excluir apostas cuja
   expiração ultrapasse o fim da janela. O desenho detalhado deles pertence às seções de
   R1/WF da V2, não a esta.
8. **"Sessão" indefinida.** O método (d) do §4.2 depende de uma convenção de sessão que
   não existe para cripto 24h; até ser congelada, ele não é testável como método — só como
   ideia.

## 4.9 Resumo para o fecho da V2 (uma página, para o Atlas)

- **Dependência quantificada:** duas apostas CALL de 15 min com 1 min de diferença têm
  correlação de desfecho 0,766 (não 0,933 — o desfecho guarda só o sinal); a correlação
  cai a zero no lag 15 no modelo base. Fator de inflação da variância = **10,99** →
  `n_efetivo ≈ n/11` (1 aposta/min, D=15, passeio aleatório, drift zero). A regra `n/15`
  da V1 é conservadora por 1,36× **dentro** desse modelo — e pode deixar de sê-lo em
  mercado real (regimes, seleção).
- **IC ingênuo destruído (piloto, R=200):** Wilson sobre `n` bruto cobre 37,5% para um IC
  90% nominal. Nenhum critério de aprovação pode usar `n` bruto.
- **Blocos comparados:** mês (12 blocos — abaixo do piso de 30 para quantis estáveis),
  semana (52), dia (365), sessão 8h (1.095), 15 min (35.040), 1h (8.760), circulares,
  estacionário, subsampling, subamostra não-sobreposta + Wilson. Critérios de escolha
  C1–C6 (§4.2.1); o mês não pode ser o método decisório único (C2).
- **Estudo de cobertura desenhado (§4.4):** 9 cenários (incl. 4 adversariais), R=1.000
  (2.000 no caso limiar), aceitação: cobertura 87–93% e falso positivo ≤ 7,5%. Tabela de
  decisão (§4.5) com planos B1–B3; se nenhum método passar, **não se decide** — o default
  é AGUARDAR.
- **Payout variável (§4.6):** método por retorno por operação `r_i` + bootstrap por
  blocos; erro do payout médio = `Cov(p,q)` exatamente; exemplo de inversão de sinal
  (−2,0% verdadeiro vs. +0,08% pelo payout médio). Payout médio nunca é método primário.
- **Poder (§4.7):** detectar 58% vs. 55,6% exige **2.551 apostas independentes** (exato,
  unilateral) = **28.038 brutas** com sobreposição total (38.265 pela regra conservadora
  `n/15`). 30 trades detectam só `p_cond ≈ 78%`; 30 brutas sobrepostas têm
  `n_efetivo ≈ 2,7` (poder = alfa). Piso binário proposto (triplo): `n_efetivo` + blocos
  + calendário.
- **Nenhum método foi escolhido como definitivo** — porque a escolha é um resultado do
  estudo de cobertura (§4.4), não uma premissa desta seção.

---

# 5. Sequência de validação

## 5.1 A tese central: um resultado de referência é um resultado de referência

A V1 contém um erro de sequência, não de intenção. O plano B0–B6 põe o paper com feed real
(B6) SÓ após o veredito B5, com "≥ 1 mês de divergência medida", e o forward B4–B5 usa
preço de referência. Lido literalmente, o plano permite a seguinte leitura — que a V1 não
afirma, mas também não impede: um candidato aprovado em B5, mais um mês de divergência
medida em B6, equivale a "vantagem comprovada para operar". Essa leitura é falsa, e é a
leitura que esta seção existe para tornar impossível.

**Tese:** um resultado positivo em preço de referência é um **RESULTADO DE REFERÊNCIA**.
Ele prova que a estratégia bate o breakeven **no mercado de referência, com payout
assumido, sem latência real e sem divergência**. Ele não prova nada sobre o que acontece
quando o preço de entrada é o da corretora, o preço de liquidação é o da corretora, o
payout é o realizado e a entrada tem latência. A passagem de um para o outro não é um
passo administrativo ("medir divergência por um mês") — é uma segunda validação completa,
com seus próprios dados, seus próprios critérios e seu próprio veredito, que pode reprovar
o candidato.

Três consequências estruturais, aplicadas em toda esta seção:

1. **A observação da corretora não depende do veredito B5 e não deve esperar por ele.**
   Observar preço e payout não é operar: não há ordem, não há decisão, não há risco. A
   observação (B6a) deve começar durante o forward (B4) e correr em paralelo a ele, para
   que, quando o veredito de referência chegar (B5, ~12 meses após o congelamento
   forward), já existam meses de divergência medida sobre os mesmos meses do forward. A
   V1, ao sequenciar B6 só após B5, desperdiça um ano de observação que poderia ter sido
   acumulada de graça. A correção é: B6a começa em B4; B6b (validação prospectiva) começa
   após B5.
2. **O veredito B5 muda de nome.** Não existe mais "candidato aprovado" sem qualificador.
   O desfecho de B5 é `APROVADO-EM-REFERÊNCIA (B5)` ou `REPROVADO-EM-REFERÊNCIA (B5)` — e
   o primeiro só habilita a validação prospectiva, nunca qualquer passo em direção a
   operação.
3. **Nenhuma fase pode ser satisfeita por resultado de referência rotulado como
   operacional.** Os critérios reescritos em §5.7 carregam o rótulo em cada item; um
   critério `[OPERACIONAL]` exige dado de corretora, e um relatório que cite um número
   `[REFERÊNCIA]` como se fosse `[OPERACIONAL]` é um relatório inválido, não um relatório
   otimista.

## 5.2 Tabela por fase: o que cada fase PROVA e o que ela NÃO PROVA

A tabela abaixo substitui a leitura do plano B0–B6 da V1 (§10). "Prova" aqui significa:
estabelece, com o método e os dados daquela fase, sob as condições declaradas. Tudo o mais
é "não prova".

| Fase | O que ela PROVA | O que ela NÃO PROVA |
|---|---|---|
| **B0 — Fundação e dados** | Que a base binária existe e é íntegra (E1 corrigido; B5 erratada; N1/N2 corrigidos; manifestos com hash; portão V1–V9 operando); que M1 BTC/ETH é coletável com resume; que o gate do EUR/USD foi decidido (passou ou reprovou — ambos são desfechos válidos); que o escopo está fechado (BTC/ETH dentro; B3/FIIs fora; EUR/USD em espera com gate). | Nada sobre vantagem, calibração ou corretora. Não prova que os dados M1 bastam para validar nada — só que existem e têm proveniência. Não prova que o EUR/USD entrará (o gate pode reprovar). |
| **B1 — Simulador e decisão (sem estatística)** | Que o contrato binário é executável e auditável: liquidação em `t+expiração`, tie rule, payout por aposta, stake explícito, apostas sobrepostas, decisão CALL/PUT/AGUARDAR com motivo em 100% dos AGUARDAR; que não há lookahead (G0 refeito, verde); que o sistema é determinístico (mesma entrada + mesma versão = mesma saída); que **não existe caminho decisão → corretora** (grep + teste de importação + teste de recusa). | Não prova vantagem, calibração ou robustez real a latência/divergência — só robustez a **cenários** de latência/divergência (sensibilidade `t+1`, payout −10 pp, divergência simulada). Não prova nada operacional: o simulador usa preço de referência e payout assumido. |
| **B2 — Estimador calibrado** | Que o estimador calibra **em desenvolvimento, [REFERÊNCIA]**: Brier fora da amostra melhor que climatologia; reliability com 10 decis + slope/intercept; IC de `p_cond` implementado; que o estimador sem calibração válida bloqueia a decisão (100% AGUARDAR). | Não prova que a calibração se mantém forward (a calibração é medida em desenvolvimento; a manutenção é medida em B4/B5). Não prova que `p̂_cond` sobrevive a payout real ou divergência real. Não prova que o bootstrap usado para o IC de `p_cond` tem cobertura — isso é decidido em B3 (comparação de blocos + simulação controlada, Atlas 4), não aqui. |
| **B3 — Desenvolvimento (primeiras hipóteses)** | Que as primeiras hipóteses foram avaliadas **em desenvolvimento, [REFERÊNCIA]**, com bootstrap por célula, R1 binário corrigido (complementar — Atlas 2), sensibilidades (latência `t+1`, payout −10 pp, divergência em cenários) e livro-razão binário com `m` correto; que nenhuma afirmação foi feita sem IC. | Não prova nada fora da amostra (desenvolvimento não é validação). Não prova nada operacional. Não prova que o piso de amostra ou o método de bootstrap estão certos — a análise de poder (DV-9) e a comparação de blocos (DV-6) são entregas desta fase, e podem reprovar o método, não só a hipótese. |
| **B4 — Forward (validação)** | Que o pipeline forward funciona: coleta forward ativa sem lacuna não registrada; rodadas mensais congeladas com manifestos; estágios F0→F1 atingidos (≥ 30 trades descritivos, **rotulados sem validade estatística**); e que a observação da corretora (B6a) está rodando em paralelo desde o início do forward. | Não prova nenhum veredito estatístico (nenhum veredito antes de F3). Não prova vantagem — nem de referência, nem operacional. Um mês de forward prova que o pipeline vive; não prova que a estratégia funciona. |
| **B5 — Veredito (12 meses) [REFERÊNCIA]** | Que o candidato cumpre ou não cumpre os critérios §9.6 adaptados **em preço de referência, em 12 meses distintos de forward**: veredito `APROVADO-EM-REFERÊNCIA (B5)` ou `REPROVADO-EM-REFERÊNCIA (B5)`, com pacote de auditoria reproduzível por terceiro. | **Não prova vantagem operacional em corretora.** Não autoriza paper com ordens, dinheiro real, ou qualquer passo de execução. Não prova que a divergência, a latência ou o payout real preservam o resultado. Um candidato aprovado-em-referência é um candidato **a ser validado prospectivamente** — nada mais. |
| **B6a — Observação da corretora (diagnóstico)** | Que a divergência, o payout e a latência reais existem em magnitudes medidas: distribuição de `Δd` (variação da divergência entre entrada e expiração), payout por ativo/horário, latência p50/p95, frequência de empates `e`, fração de trades perto do strike. Começa em B4, em paralelo ao forward. | Não prova vantagem operacional, nem que a divergência é pequena o bastante, nem que o candidato sobrevive a ela. Um mês de B6a é diagnóstico (ver §5.6). Nenhum veredito sai de B6a. |
| **B6b — Validação prospectiva [OPERACIONAL]** | **Se** os critérios C-OP1–C-OP9 (§5.4) forem cumpridos: que a vantagem de referência **sobrevive** às condições reais observadas (divergência, payout realizado, latência medida), no escopo declarado (ativo, expiração, horários, corretora observada, período). Desfecho: `APROVADO-OPERACIONAL (B6b)` ou `REPROVADO-OPERACIONAL (B6b)` (ver §5.8). | Não prova execução ao vivo com ordens (não há ordens em nenhuma fase). Não prova dinheiro real, outra corretora, outro ativo/horário, ou estabilidade futura da divergência/payout. Não prova nada além do período e do escopo observados. Mesmo aprovado-operacional, o próximo passo exige decisão humana separada (gate G-OP, fora de B0–B6 — ver §5.7). |
| **G-OP — Decisão humana pós-B6b (fora de B0–B6)** | Nada técnico. É o ponto em que Kauã + Atlas decidem, com o pacote B5 + B6b na mesa, qual é o próximo passo — que pode ser "nada por enquanto". | Não é uma fase de validação e não herda nenhum veredito técnico como autorização. Não existe "aprovação automática" após B6b. |

**Leitura da tabela em uma linha:** B0–B5 produzem, no melhor caso, um
`APROVADO-EM-REFERÊNCIA`; só B6b pode produzir um `APROVADO-OPERACIONAL`; e nem B6b
produz autorização para operar com dinheiro real.

## 5.3 A cadeia de evidências: de resultado de referência a resultado operacional

A cadeia tem 5 elos, em ordem. Cada elo depende do anterior; pular um elo invalida os
seguintes. A ordem importa porque cada elo responde a uma pergunta que o anterior não pode
responder.

```
[REFERÊNCIA]                          [OPERACIONAL]
 B1 contrato ──► B2 calibração ──► B3 hipóteses em dev ──► B4 forward ──► B5 veredito de referência
      │                                                                              │
      │   B6a observação (começa em B4, em paralelo; só observa preço/payout)         │
      │                                                                              ▼
      └────────────────────────────────────────────────────────► B6b validação prospectiva
                                                                              │
                                                                              ▼
                                                                    G-OP (decisão humana,
                                                                    fora de B0–B6)
```

| Elo | Pergunta que ele responde | Dado que ele exige | Se ele falhar |
|---|---|---|---|
| 1. Contrato (B1) | O sistema executa o produto certo (expiração, payoff, stake, sobreposição)? | Série M1 canônica + contrato congelado | Nada mais pode ser medido — o número seria sobre outro produto |
| 2. Calibração (B2) | A probabilidade estimada significa o que diz (fora da amostra, em dev)? | Rótulos 0/1 em desenvolvimento | A decisão não pode usar `p̂_cond` — só AGUARDAR |
| 3. Desenvolvimento (B3) | Há alguma hipótese com IC e R1 em desenvolvimento? | Série M1 de desenvolvimento | Não há candidato para o forward |
| 4. Forward + veredito (B4–B5) | A hipótese sobrevive fora da amostra, em preço de referência? | 12 meses de forward M1 | Candidato `REPROVADO-EM-REFERÊNCIA` — B6b nem começa para ele |
| 5. Observação + validação prospectiva (B6a–B6b) | A vantagem de referência sobrevive ao preço da corretora, ao payout realizado e à latência medida? | Preço real de corretora (entrada + expiração) + payout realizado, nos mesmos meses do forward | Candidato `REPROVADO-OPERACIONAL` (ver §5.8) — o veredito de referência continua válido *como referência*, e só como referência |

**Por que a ordem importa (três razões):**

1. **A observação não pode vir depois do veredito sem custar um ano.** A divergência só
   pode ser medida no tempo em que ela acontece; não há backfill de preço de corretora
   (V1 §9.2: feeds de corretora não têm histórico público). Se a observação começar só
   após B5, a validação prospectiva exigirá meses adicionais de relógio *após* os 12 meses
   de forward. Começando em B4, os 12 meses de forward e os 12 meses de observação são os
   mesmos 12 meses.
2. **A divergência não pode ser "aplicada depois" como correção aritmética.** O efeito da
   divergência depende da distribuição conjunta entre divergência e distância ao strike
   (ver §5.5): ele só é mensurável com os dois preços observados nos mesmos instantes,
   sobre as mesmas decisões. Um veredito de referência não contém a informação necessária
   para calcular o veredito operacional — é preciso reavaliar as decisões com o preço
   real.
3. **Cada elo tem um veredito que pode reprovar, e a reprovação de um elo posterior não
   contamina os anteriores.** Um candidato `REPROVADO-OPERACIONAL` não torna falso o seu
   `APROVADO-EM-REFERÊNCIA` — torna-o irrelevante para operar naquela corretora, naquele
   escopo. Essa separação é o que impede que um fracasso operacional seja reescrito como
   fracasso do método (ou vice-versa).

**Os 4 preços (Atlas 3).** Em toda a cadeia, a partir de B6a, quatro preços são registrados
separadamente, com timestamps, e nunca fundidos num "preço" único: (i) referência na
entrada; (ii) corretora na entrada / strike efetivo; (iii) referência na expiração; (iv)
corretora na liquidação. A entrada no fechamento da vela + expiração 15 velas depois é
hipótese de simulação, não contrato de corretora; M1 sozinho não comprova preço de execução
em segundos — essa limitação é registrada no pacote de auditoria de B6b, não escondida.

## 5.4 O que conta como validação prospectiva SUFICIENTE (critérios, não prazos)

"Suficiente" é definido por critérios de evidência. Os números abaixo são **números de
referência justificados** — pontos de partida para decisão de Kauã/Atlas, a fixar
definitivamente após a medição de B6a (que é justamente a fase que mede os parâmetros que
fixam os números). Nenhum número abaixo é um prazo arbitrário disfarçado: cada um deriva
de um cálculo de precisão ou de cobertura, citado junto ao número.

### 5.4.1 Critérios C-OP1–C-OP9 (todos obrigatórios para `APROVADO-OPERACIONAL (B6b)`)

| Critério | Exigência (número de referência) | Justificativa |
|---|---|---|
| **C-OP1 — Volume de observação** | ≥ **1.000 pontos de decisão observados** com preço real de corretora na entrada **e** na expiração, no escopo do candidato (ativo, expiração, horários). | Precisão da fração de trades virados (ver §5.5.3): com `f_flip ≈ 8%`, n = 1.000 dá IC 95% de ±1,7 pp (Wilson 6,5%–9,8%); n = 700 dá ±2,0 pp; n = 110 (um mês de candidato com ~5 trades/dia) dá IC 4,4%–14,8% — largo demais para decidir qualquer coisa (ver §5.6). |
| **C-OP2 — Cobertura temporal** | ≥ **6 meses distintos** de observação, **sobrepostos aos meses do forward** (mesmos meses do veredito B5); ≥ 3 regimes distintos (ctx-bin-v1) com ≥ 100 pontos cada; todas as sessões operadas cobertas (cripto 24/7: todos os blocos de 6h com ≥ 100 pontos; EUR/USD: sessões Europa e América com ≥ 100 pontos cada). | 6 meses é o mínimo que cobre mais de um regime de volatilidade e mais de um trimestre; meses são a unidade do bootstrap — 1 mês é 1 bloco e não permite IC. A sobreposição com o forward é o que permite dizer que a divergência medida é a divergência *do período validado*, não de outro período. |
| **C-OP3 — Teste primário: EV operacional por aposta** | EV operacional por aposta (retorno `+q_i / −1 / 0` por aposta, com **payout realizado `q_i` por aposta** — Atlas 5: nunca payout médio, nunca binomial sobre payout médio) com **IC inferior (bootstrap por blocos na escala de dependência demonstrada, §5.7 B3) > 0**, e `IC_inf(p_op) > p*(q_p10) + margem_residual`, onde `q_p10` é o percentil 10 do payout observado e `margem_residual = 2 pp`. | O teste primário é o EV, não a taxa de acerto contra um `p*` único — porque o payout varia por aposta. O `q_p10` (pior decil do payout) impede que um payout médio favorável esconda as horas em que o payout cai. A margem residual de 2 pp é o que resta *depois* de descontar divergência, payout e latência (ver §5.5) — não antes. |
| **C-OP4 — Margem que sobrevive à divergência medida** | Margem operacional total `M_total = 2 pp + C_div + C_payout + C_lat` (ver §5.5), com cada termo **medido** em B6a/B6b (limite superior do IC 95%, não estimativa pontual). Veredito só se `IC_inf(p_ref) > p* + M_total`. | A margem de 2 pp da V1 não sobrevive à divergência (ver §5.5.4): com `σ_d = 10 bps` e `σ_15 = 40 bps`, o custo adverso da divergência é ~4,0 pp — o dobro da margem. Uma margem que não inclui o custo medido é um número decorativo. |
| **C-OP5 — Estabilidade** | EV operacional positivo em ≥ 2/3 dos meses observados e em ≥ 2 regimes; nenhum mês com EV operacional significativamente negativo (IC superior < 0). | Evita que um ou dois meses bons carreguem seis meses medíocres. É o análogo operacional do critério de blocos (A8/R4) — com a mesma regra de "sem avaliação" quando o mês tem < 30 pontos. |
| **C-OP6 — Latência** | Latência p95 dentro da janela pré-registrada (recomendação inicial V1: 5 s); fração de decisões perdidas por latência < 5%; e teste declarado de viés: as decisões perdidas não podem estar correlacionadas com volatilidade realizada (se estiverem, a amostra observada é selecionada e o critério falha). | Latência que descarta decisões nos minutos mais voláteis seleciona a amostra — o veredito seria sobre os minutos calmos. A V1 não exigia esse teste; esta seção o exige. |
| **C-OP7 — Regras de liquidação e empates** | Tie rule e preço de liquidação **verificados por escrito** contra a corretora observada; frequência de empates `e` medida com IC; critério expresso em EV (que já inclui empates como 0) — com as duas definições de `p_cond`/`p_all` separadas (ver §5.5.1). | Sem a regra real de liquidação, o simulador usa hipótese; sem `e` medido, a fórmula de empate é chute. O critério em EV elimina a ambiguidade da fórmula de empate. |
| **C-OP8 — Método estatístico demonstrado** | Bootstrap por blocos na escala de dependência **demonstrada com cobertura por simulações controladas** (Atlas 4 — mensal NÃO aprovado como definitivo); R1 binário (gerador próprio para apostas sobrepostas) como teste **complementar**, nunca substituto do teste de expectativa positiva (Atlas 2); livro-razão binário com `m` correto, incluindo as hipóteses de B6b (reavaliação em modo-divergência consome família). | O IC operacional só vale se o método de IC tiver cobertura demonstrada. A reavaliação em modo-divergência é uma nova tentativa estatística — entra no `m`. |
| **C-OP9 — Reprodutibilidade** | Pacote de auditoria completo: decisões, 4 preços com timestamps, payouts realizados, latências, divergências, manifestos e hashes — reproduzível por terceiro sem acesso à corretora (a partir dos dados observados registrados). | Sem pacote reproduzível, o veredito operacional é uma afirmação, não uma evidência. |

### 5.4.2 O que precisa ser medido em B6a para fixar os números finais

B6a não é "esperar um mês" — é medir, no mínimo: (i) `σ_15`, o desvio-padrão do retorno
de 15 min por ativo (define a densidade perto do strike); (ii) `σ_d` e a distribuição de
`Δd = d_expiração − d_entrada` (variação da divergência entre entrada e expiração —
**não** o nível da divergência, ver §5.5.2); (iii) a distribuição do payout por ativo e
por hora (`q_p10`, `q_mediana`); (iv) a frequência de empates `e` por ativo/expiração;
(v) a distribuição da latência (p50/p95); (vi) a densidade perto do strike (fração de
decisões com `|P_liq − strike| < 20 bps`); (vii) a distribuição de regimes e sessões. Os
números finais de C-OP1–C-OP6 são fixados por escrito após B6a, com os valores medidos
citados, e congelados antes de B6b — nunca ajustados durante B6b.

## 5.5 A margem de 2 pp recalculada à luz da divergência

### 5.5.1 As duas definições de `p_cond`/`p_all` (correção do Atlas 1)

A V1 §9.1 usava `p > (1−e)/(1+q)` como se fosse a mesma condição que `p > 1/(1+q)`. Não
é. Separação adotada nesta V2 (ver §1):

- **Probabilidade condicional** (dado que não houve empate): `p_cond > 1/(1+q)`. É a
  condição sobre os trades decididos.
- **Probabilidade sobre todas as apostas** (empates no denominador):
  `p_all > (1−e)/(1+q)`. É a mesma condição, reescrita com outra definição de `p` — não
  uma fórmula diferente.

Nesta V2 o critério primário é expresso em **EV por aposta**
(`EV = p_win·q − p_loss·1 + p_tie·0`), que já inclui os empates como retorno 0 e elimina
a ambiguidade. As duas fórmulas acima são mantidas apenas como leitura auxiliar, sempre
com a definição de `p` declarada ao lado.

### 5.5.2 O que vira um trade: a variação da divergência, não o nível

Defina `d(t) = P_corretora(t) − P_referência(t)`. O desfecho de referência depende de
`Δ_ref = P_ref(exp) − P_ref(ent)`. O desfecho operacional depende de
`Δ_op = Δ_ref + (d(exp) − d(ent)) = Δ_ref + Δd`. **Só `Δd` vira trades.** Se a divergência
for constante (`d(exp) = d(ent)`), ela cancela — entrada e liquidação deslocam-se juntas
e nenhum trade vira. Por isso o número que importa não é "a divergência é de 10 bps", e
sim a distribuição de `Δd` — que é o que B6a deve medir. (É também por isso que os 4
preços de §5.3 são obrigatórios: sem `d` na entrada e na expiração, `Δd` não existe.)

Um trade vira quando `Δ_ref` e `Δ_ref + Δd` têm sinais opostos, isto é, quando `Δ_ref`
está no intervalo entre `0` e `−Δd`. Para `Δ_ref ~ N(0, σ_15)` e `Δd` pequeno, a fração
de trades virados é aproximadamente:

```
f_flip ≈ φ(0) · E|Δd| / σ_15 = 0,399 · E|Δd| / σ_15,   com E|Δd| = 0,798 · σ_d
       ≈ 0,318 · σ_d / σ_15
```

onde `σ_15` é o desvio-padrão do retorno de 15 min e `σ_d` o desvio-padrão de `Δd`
(ambos em bps). Os valores abaixo são **ilustrativos, calculados com a fórmula acima** —
`σ_15` e `σ_d` reais são medidos em B6a e substituem estes números antes de B6b.
Verificação dos cálculos: `σ_15 = 40 bps, σ_d = 10 bps → f_flip = 8,0%`;
`σ_15 = 40, σ_d = 5 → 4,0%`; `σ_15 = 30, σ_d = 20 → 21,2%`. (Recálculo independente do
montador: 7,95% / 3,98% / 21,2% — ver Apêndice.)

### 5.5.3 Quanto da margem a divergência consome

Dois casos, e a diferença entre eles é o ponto central desta subseção:

- **Caso aleatório** (divergência sem viés sistemático contra o operador): os trades
  virados são aproximadamente meio vitórias que viram derrotas e meio derrotas que viram
  vitórias — o efeito líquido esperado em `p_cond` é ~0, mas a variância aumenta (o IC
  alarga). A margem de 2 pp não é consumida em expectativa — mas o IC fica mais largo, e
  é o IC alargado que tem de passar no critério.
- **Caso adverso** (a corretora desloca o preço sistematicamente contra o operador —
  strike pior na entrada, liquidação pior na expiração): os trades virados são
  predominantemente vitórias que viram derrotas. Perto do strike a taxa de acerto é ~50%,
  logo o custo adverso é `C_div ≈ f_flip × 0,5`. É este o caso que a margem tem de
  cobrir — porque não se pode assumir que a divergência é benigna antes de medi-la.

| `σ_15` (retorno 15 min) | `σ_d` (variação da divergência) | `f_flip` (fração de trades virados) | Custo adverso `C_div = f_flip × 0,5` | Margem de 2 pp da V1 |
|---|---|---|---|---|
| 40 bps | 5 bps | 4,0% | **2,0 pp** | consumida integralmente |
| 40 bps | 10 bps | 8,0% | **4,0 pp** | consumida 2× (falta 2,0 pp) |
| 40 bps | 20 bps | 15,9% | **8,0 pp** | consumida 4× (falta 6,0 pp) |
| 30 bps | 10 bps | 10,6% | **5,3 pp** | consumida 2,7× |
| 60 bps | 10 bps | 5,3% | **2,7 pp** | consumida 1,3× |
| 60 bps | 5 bps | 2,7% | **1,3 pp** | sobrevive 0,7 pp |

**Conclusão:** a margem de 2 pp da V1 só sobrevive como margem operacional se
`σ_d ≤ ~5 bps` **e** `σ_15 ≥ ~40 bps` **e** o payout não cair **e** a latência não custar
nada — quatro condições simultâneas que nenhum dado atual sustenta. Com `σ_d = 10 bps`
(um valor plausível para feed OTC), só a divergência já custa o dobro da margem. A margem
operacional correta não é 2 pp: é `M_total = 2 pp + C_div + C_payout + C_lat`, com cada
termo medido (limite superior do IC 95%).

Os outros dois termos, para referência (payout 80% como base, `p* = 55,6%`):

| Termo | Definição | Valor ilustrativo |
|---|---|---|
| `C_payout` | `p*(q_p10) − p*(q_nominal)` — quanto o breakeven sobe quando o payout cai para o pior decil observado | Payout 80% → 70%: `58,8% − 55,6% = 3,3 pp`. Payout 80% → 75%: `1,6 pp` |
| `C_lat` | Queda medida de `p_cond` na sensibilidade `t+1` (B3) ou na latência real medida (B6b) | A medir — sem número antes de B3. Se a sensibilidade `t+1` custar 1 pp, `C_lat = 1 pp` |
| `M_total` (exemplo) | `2 + 4,0 (σ_d=10, σ_15=40) + 3,3 (payout→70%) + 1,0 (latência) = 10,3 pp` | Limiar operacional: `IC_inf(p_cond) > 55,6% + 10,3 pp = 65,9%` (no exemplo — os números finais vêm de B6a) |

O exemplo acima não é uma previsão — é a demonstração de que a margem operacional
realista é da ordem de **vários pontos percentuais acima** dos 2 pp da V1, e que um
candidato com `IC_inf(p_cond) = 60%` (que pareceria confortável contra `p* + 2 pp =
57,6%`) pode estar 6 pp abaixo do limiar operacional. É exatamente por isso que o
veredito de referência não pode ser lido como vantagem operacional.

**Reconciliação (ver §13, DV-V2-04):** a margem de 2 pp da V1 não é "errada" — ela é
incompleta como margem operacional. Ela sobrevive como **margem residual** dentro de
`M_total`: os 2 pp são o que resta depois de descontar divergência, payout e latência.
A V1 usava os 2 pp como margem total; a V2 os recoloca como resíduo. Nenhum número da V1
foi descartado — foi reclassificado.

## 5.6 Por que 1 mês de medição de divergência é diagnóstico (e não prova)

Um mês de medição consegue mostrar: (i) que a divergência existe e sua ordem de magnitude
(`σ_d` é 2 ou 20 bps?); (ii) a faixa do payout por ativo/horário; (iii) se o pipeline de
observação funciona (coleta, registro, 4 preços); (iv) a frequência de empates; (v) se há
falhas grosseiras (feed instável, revisões em massa). Tudo isso é valioso — e é exatamente
o conteúdo de B6a.

Um mês **não** consegue mostrar:

1. **A fração de trades virados com precisão útil.** Um candidato com ~5 trades/dia gera
   ~110 trades num mês; com `f_flip = 8%`, esperam-se ~9 viradas, e o IC 95% (Wilson) de
   `f_flip` é **4,4%–14,8%** — largura de 10,4 pp, que se traduz num custo adverso entre
   2,2 pp e 7,4 pp. A incerteza sobre o custo da divergência é maior que a própria margem
   de 2 pp. Com n = 1.000 (C-OP1), o IC é 6,5%–9,8% — largura de 3,3 pp. (Recálculo
   independente do montador: 4,36%–14,82% e 6,47%–9,85% — ver Apêndice.)
2. **Caudas.** p95/p99 da divergência e do payout exigem amostras que um mês não dá — e
   são as caudas (não a mediana) que decidem os trades perto do strike.
3. **Regimes e sazonalidade.** Um mês tem ~20–22 sessões (forex) ou 30 dias (cripto 24/7)
   — cobre no máximo 1–2 regimes de volatilidade, nenhum efeito de fim de trimestre,
   nenhuma mudança de payout sazonal. Com blocos mensais no bootstrap, **um mês é
   exatamente um bloco** — não há bootstrap, não há IC, não há veredito.
4. **Estabilidade.** Não há como distinguir "divergência estável em 10 bps" de
   "divergência de 10 bps neste mês, 25 bps no próximo" — e a segunda hipótese é a que
   destrói o candidato.
5. **Independência efetiva.** Os minutos de um mês são correlacionados (janelas de 15 min
   sobrepostas compartilham 14/15 do caminho; N-26). Um mês de M1 tem 43.200 candles, mas
   só ~2.880 janelas de 15 min não-sobrepostas — e os pontos de decisão do candidato são
   uma fração disso. Volume bruto de minutos não é evidência.

Em uma frase: **um mês mede a existência e a ordem de grandeza da divergência, mas a
incerteza sobre o custo dela é maior que a margem que ela teria de preservar — por isso um
mês diagnostica e não prova.**

## 5.7 Critérios de aprovação de cada fase — reescritos (§11 da V1, com separação referência/operacional)

Regra de leitura: cada critério carrega seu rótulo. Um critério `[REFERÊNCIA]` só aceita
dado de referência; um critério `[OPERACIONAL]` só aceita dado de corretora; um critério
`[INFRA]` aceita artefato (código, teste, documento). **Nenhum critério pode ser
satisfeito por resultado de referência rotulado como operacional** — se o dado citado for
de referência e o critério exigir dado operacional, o critério está **não cumprido**, não
"cumprido com ressalva".

Novos gates introduzidos aqui: **G-EUR** (entrada do EUR/USD, em B0), **GB13** (camada 13
— observação sem ordem, em B1 e re-verificado em B6a) e **G-OP** (decisão humana pós-B6b,
fora de B0–B6). As mudanças em relação à V1 estão marcadas com `[NOVO]` ou `[ALTERADO]`.

### B0 — Fundação e dados

| # | Critério (todos obrigatórios) | Rótulo |
|---|---|---|
| B0-1 | E1 corrigido: descritor inclui `r1_n_sims`, `family_m`, `wf_train_size`, `wf_test_size`, `bootstrap_n_resamples`, `expiry_minutes`, `payout_ref`, seeds; teste de regressão: reexecução com N/m/expiração novos gera novo `experiment_id`, não recusa | [INFRA] |
| B0-2 | B5 erratada: 14 erratas registradas com texto aprovado (Atlas/Kauã); 2 hipóteses motoras marcadas "premissa retirada" | [INFRA] |
| B0-3 | N1/N2 corrigidos (`-0.0 → 0.0` na serialização canônica; `timedelta64` com ramo próprio ou rejeição explícita) + testes de regressão | [INFRA] |
| B0-4 | Teste Brapi M1 executado e registrado (pede 1m de PETR4 com `range` crescente; registra o que volta) — desfecho "descartada como histórico" é desfecho válido; o teste fecha a questão, não reabre o universo B3 | [INFRA] |
| B0-5 | Backfill M1 **BTC/ETH (Coinbase)** coletado com manifestos + hashes + portão V1–V9, cobertura declarada (aceitos/esperados); **nenhum dado EUR/USD de desenvolvimento antes de G-EUR passar** | [INFRA] |
| B0-6 | Gate `verificar_preparacao_binarias.py` verde (integridade + E1 + B5 + M1 mínimo) | [INFRA] |
| B0-7 `[NOVO]` **G-EUR — gate de entrada do EUR/USD.** Teste de estabilidade e qualidade do feed Dukascopy, com sonda de 28 dias consecutivos de download diário M1 EUR/USD. Mede: (i) completude (% de minutos esperados presentes); (ii) maior gap (minutos); (iii) taxa de revisão (candles alterados após o primeiro download); (iv) presença/ausência de BID/ASK (e qual lado é a referência — pré-registrado antes da sonda); (v) taxa de sucesso de download; (vi) estabilidade de esquema (zero mudança silenciosa); (vii) checagem cruzada: BTC via Dukascopy vs BTC via Coinbase (sanidade da fonte). **Passagem:** completude ≥ 99,9%; maior gap ≤ 5 min; revisões < 0,1% dos candles; 28/28 downloads sem falha; zero mudança de esquema; lado de referência decidido e congelado. **Falha:** EUR/USD fica fora; uma única nova tentativa após 30 dias, com nova sonda; depois, fechado para a missão salvo decisão de Kauã/Atlas. A reprovação do gate não bloqueia BTC/ETH. | [INFRA] |
| B0-8 `[NOVO]` | Taxonomia de escopos de governança binária desenhada (`integracao_corretora`, `mudanca_limiar_binario`, `mudanca_payout_referencia`, `abertura_holdout_binario`) e aprovada; `operacao_real` permanece proibido por default | [INFRA] |

### B1 — Simulador e decisão (sem estatística)

| # | Critério (todos obrigatórios) | Rótulo |
|---|---|---|
| B1-1 | Simulador reproduz o contrato em casos tabelados (win/loss/tie, payout por aposta, expiração, latência, apostas sobrepostas, fronteira de janela) com testes | [INFRA] |
| B1-2 | Teste de lookahead G0 refeito para o binário, verde; features só com dados ≤ t | [INFRA] |
| B1-3 | Determinismo: mesma entrada + mesma versão = mesma saída, em 2 processos | [INFRA] |
| B1-4 | Decisão registra motivo em 100% dos AGUARDAR (amostra auditada); vocabulário fechado de motivos | [INFRA] |
| B1-5 | Nenhum caminho decisão → corretora existe (grep + teste de importação) | [INFRA] |
| B1-6 `[NOVO]` **GB13 — gate da camada 13 (observação sem ordem).** (i) Interface `BrokerAdapter` só com `observar_payout` e `observar_preco`; `enviar_ordem` e `observar_resultado` **não existem como código executável** — qualquer tentativa levanta `NotImplementedError` ("integração com corretora não autorizada") antes de qualquer rede; (ii) teste que chama a operação e verifica a recusa; (iii) nenhum outro módulo importa nada de `broker/`; (iv) nenhuma credencial/segredo de corretora no repositório; (v) autorização humana (Kauã + Atlas) registrada antes de qualquer observação. GB13 é re-verificado em B6a antes do início da observação. | [INFRA] |
| B1-7 `[ALTERADO]` | Contratos binários congelados (`BinaryTradeRecord`, `BinaryDecisionRecord`, `BinaryMetrics`): direção, expiração, payout oferecido/realizado, 4 preços (referência/corretora × entrada/expiração — Atlas 3), stake, latência, motivo de AGUARDAR, resultado 0/1; identidade inclui `expiry_minutes` e `payout` (N-10) | [INFRA] |

### B2 — Estimador calibrado

| # | Critério (todos obrigatórios) | Rótulo |
|---|---|---|
| B2-1 | Estimador baseline (logística + isotonic) com Brier fora da amostra melhor que climatologia **em desenvolvimento** | [REFERÊNCIA] |
| B2-2 | Reliability com 10 decis + slope/intercept reportados **em desenvolvimento** | [REFERÊNCIA] |
| B2-3 | IC de `p_cond` por bootstrap implementado (método ainda não congelado — o congelamento depende de B3) | [INFRA] |
| B2-4 | Estimador sem calibração válida bloqueia decisão (teste: forçar miscalibração ⇒ 100% AGUARDAR) | [INFRA] |
| B2-5 `[ALTERADO]` | A regra de decisão usa `IC_inf(p_cond) > p* + margem` com `p* = 1/(1+payout_observado)` e margem como parâmetro congelado; usar a estimativa pontual em vez do limite inferior é proibido (B5 com outro nome). A margem de 2 pp da V1 é o valor inicial **de referência** — a margem operacional é recalculada em B6b (§5.5) | [REFERÊNCIA] |

### B3 — Desenvolvimento (primeiras hipóteses)

| # | Critério (todos obrigatórios) | Rótulo |
|---|---|---|
| B3-1 | ≥ 3 hipóteses pré-registradas avaliadas (15 min principal + 5/10 min como comparação); cada expiração é hipótese separada e consome família | [REFERÊNCIA] |
| B3-2 | Todas com bootstrap por célula, R1 binário corrigido (**complementar** — Atlas 2: gerador aleatório próprio para apostas sobrepostas; o teste primário é a expectativa positiva, não o R1), sensibilidades (latência `t+1`, payout −10 pp, divergência em cenários) | [REFERÊNCIA] |
| B3-3 | Nenhuma afirmação sem IC (auditoria textual dos statements) | [REFERÊNCIA] |
| B3-4 | Livro-razão binário com `m` correto (família binária separada da spot; fator m vs 2m decidido e registrado antes do congelamento — DV-8) | [INFRA] |
| B3-5 `[NOVO]` | Análise de poder refeita para Bernoulli (DV-9): pisos binários em apostas independentes + dias distintos + densidade por mês; piso SAMP-1 binário decidido e congelado (não herdado do spot) | [INFRA] |
| B3-6 `[NOVO]` | Método de bootstrap decidido e congelado: comparação de blocos (mensal vs semanal vs sessão vs 15 min) + **demonstração de cobertura por simulações controladas** (Atlas 4 — o bootstrap mensal NÃO está aprovado como definitivo); o método congelado é o que B5 usará | [INFRA] |
| B3-7 `[NOVO]` | Estudo pré-registrado de persistência de regime e sinal-ruído em M1 (só desenvolvimento) concluído; ctx-bin-v1 decidido (sobrevive, vira ctx-v2/ctx-bin-v1, ou regime intraday usa outra granularidade) antes de qualquer uso como critério | [REFERÊNCIA] |

### B4 — Forward (validação)

| # | Critério (todos obrigatórios) | Rótulo |
|---|---|---|
| B4-1 | Coleta forward ativa ≥ 1 mês sem lacuna não registrada | [REFERÊNCIA] |
| B4-2 | Rodadas mensais congeladas com manifestos | [INFRA] |
| B4-3 | Estágios F0→F1 atingidos (≥ 30 trades descritivos, **rotulados sem validade estatística**) | [REFERÊNCIA] |
| B4-4 | Nenhum veredito antes de F3 | [INFRA] |
| B4-5 `[NOVO]` | **B6a em paralelo:** observação da corretora (GB13 re-verificado) rodando desde o início do forward; primeiro boletim diagnóstico de divergência/payout/latência publicado (sem veredito) | [OPERACIONAL — diagnóstico] |

### B5 — Veredito (12 meses)

| # | Critério (todos obrigatórios) | Rótulo |
|---|---|---|
| B5-1 | ≥ 12 meses distintos de entrada (forward) | [REFERÊNCIA] |
| B5-2 `[ALTERADO]` | Critérios §9.6 adaptados cumpridos **em preço de referência** OU candidato reprovado com motivo (reprovação é resultado válido). Desfecho rotulado obrigatoriamente `APROVADO-EM-REFERÊNCIA (B5)` ou `REPROVADO-EM-REFERÊNCIA (B5)`. **Um desfecho aprovado-em-referência não é veredito operacional e não habilita nenhum passo de execução.** | [REFERÊNCIA] |
| B5-3 | Pacote de auditoria completo (reproduzível por terceiro a partir de Parquet + manifestos) | [INFRA] |
| B5-4 | Veredito do Atlas | [INFRA] |
| B5-5 `[NOVO]` | Se B5 reprovar o candidato, B6b não começa para ele; a observação B6a acumulada permanece como infraestrutura para o próximo candidato (não é descartada, não é "reaproveitada" como evidência do candidato reprovado) | [INFRA] |

### B6a — Observação da corretora (diagnóstico; começa em B4)

| # | Critério (todos obrigatórios — para o boletim diagnóstico, não para veredito) | Rótulo |
|---|---|---|
| B6a-1 | GB13 re-verificado antes do início; escopo de observação congelado (ativos, horários, duração, o que é registrado) | [INFRA] |
| B6a-2 | ≥ 1 mês de observação contínua com os 4 preços registrados (§5.3) + payout realizado + latência, sem lacuna não registrada | [OPERACIONAL — diagnóstico] |
| B6a-3 | Boletim diagnóstico publicado: distribuições de `Δd`, payout por ativo/horário, latência p50/p95, empates `e`, densidade perto do strike, regimes/sessões — com os parâmetros de §5.4.2 medidos e os números finais de C-OP1–C-OP6 fixados por escrito e congelados antes de B6b | [OPERACIONAL — diagnóstico] |

### B6b — Validação prospectiva (após B5, só para candidato aprovado-em-referência)

| # | Critério (todos obrigatórios para `APROVADO-OPERACIONAL (B6b)`) | Rótulo |
|---|---|---|
| B6b-1 | C-OP1–C-OP9 (§5.4) cumpridos, com os números finais fixados em B6a | [OPERACIONAL] |
| B6b-2 | Reavaliação do candidato em modo-divergência (decisões do forward reavaliadas com preço real de corretora e payout realizado); a reavaliação consome família (entra no `m` — C-OP8) | [OPERACIONAL] |
| B6b-3 | Pacote de auditoria operacional reproduzível por terceiro (C-OP9) | [INFRA] |
| B6b-4 | Veredito do Atlas sobre o pacote operacional | [INFRA] |
| B6b-5 | Decisão humana explícita sobre o próximo passo (nunca automática) — o desfecho de B6b é um veredito, não uma autorização (ver G-OP) | [INFRA] |

### G-OP — Decisão humana pós-B6b (fora de B0–B6; sem critério técnico)

G-OP não tem critério de aprovação técnico porque não é uma validação: é a decisão de
Kauã + Atlas, com os pacotes B5 e B6b na mesa, sobre qual é o próximo passo. As opções
incluem "nada por enquanto", "nova hipótese", "ampliar a observação" e "encerrar o
candidato" — e nenhuma delas é automática. **Nenhum desfecho de B6b, nem mesmo
`APROVADO-OPERACIONAL`, autoriza operação com dinheiro real, ordem automática ou ativação
de qualquer integração de execução.** Uma eventual fase de execução real não está desenhada
nesta V2 e exigiria proposta própria, com seus próprios gates.

## 5.8 Caso de falha: a validação prospectiva mostra que a divergência anula a vantagem

Se B6b mostrar que a vantagem de referência não sobrevive às condições reais, o
procedimento é o seguinte — sem automatismo em nenhum passo. O default, em caso de dúvida,
é AGUARDAR com o candidato reprovado-operacional.

```
B6b: EV operacional com IC inferior <= 0
        OU IC_inf(p_op) <= p*(q_p10) + 2 pp
        OU C-OP5 (estabilidade) falha
        │
        ▼
┌─────────────────────────────────────────────┐
│ 1. REGISTRAR o fracasso com o motivo exato: │
│    qual critério falhou, com números        │
│    (f_flip medida, C_div, C_payout, C_lat,  │
│    meses/regimes que falharam).             │
│    Status do candidato:                     │
│    REPROVADO-OPERACIONAL (B6b).            │
│    O veredito APROVADO-EM-REFERÊNCIA (B5)  │
│    permanece válido COMO REFERÊNCIA.        │
└──────────────────────┬──────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────┐
│ 2. DIAGNÓSTICO (não é decisão):             │
│    a divergência explica o fracasso?        │
│    (a) Sim — f_flip/C_div dominam: o       │
│        candidato é bom no mercado e ruim    │
│        na corretora.                       │
│    (b) Não — o EV operacional falha mesmo  │
│        com divergência pequena: o problema │
│        está no candidato (calibração,      │
│        regime, expiração).                 │
│    (c) Inconclusivo — poucos pontos perto   │
│        do strike, feed instável: SEM PODER-│
│        OPERACIONAL (não é reprovação).     │
└──────────────────────┬──────────────────────┘
                       │
        ┌──────────────┼──────────────┐
        ▼              ▼              ▼
   Caso (a)       Caso (b)       Caso (c)
        │              │              │
        ▼              ▼              ▼
  Opções (todas    Opções (todas   Estender a
  exigem decisão   exigem decisão   observação
  humana + novo    humana + novo    com critérios
  pré-registro):   pré-registro):   de extensão
  (a1) Reavaliar  (b1) Nova        explícitos
  em modo-        hipótese         (nº de pontos
  divergência     (outra           e meses que
  como diagnós-   expiração/       faltam); NÃO
  tico — se      regime/          é aprovação
  também falhar,  parâmetro),      nem reprovação.
  candidato      nova família,
  permanece     novo ciclo
  reprovado.    B3→B5.
  (a2) Recalibrar (b2) Encerrar
  a margem:     o candidato
  nova versão   (reprovação
  criterios-    registrada
  bin-v2, novo  como resultado
  pré-registro, válido).
  revalidação
  desde B3 —
  NUNCA edição
  do veredito.
  (a3) Restringir
  o escopo
  (horários/
  ativos onde
  a divergência
  é menor):
  NOVA hipótese,
  nova família,
  ciclo completo
  B3→B5→B6b.
```

**Regras do fluxo (obrigatórias):**

1. **O seletor nunca troca de modo sozinho.** Não existe "modo-divergência automático",
   "margem auto-ajustada" ou "restrição automática de horário". Cada uma das opções
   (a1)–(a3), (b1)–(b2) exige decisão humana registrada (Kauã + Atlas) e novo
   pré-registro. A ausência de decisão mantém o status `REPROVADO-OPERACIONAL`.
2. **Recalibrar a margem não é afrouxar o critério.** A opção (a2) só pode **aumentar** a
   exigência (margem maior, limiar maior) ou redefini-la com base em medição nova — nunca
   reduzir `M_total` para que um candidato reprovado passe. Se a medição nova mostrar
   `σ_d` menor que o estimado, a margem recalculada pode cair — mas só com a medição
   citada, nova versão congelada e revalidação desde B3.
3. **Reavaliar em modo-divergência consome família.** A reavaliação (a1) é uma tentativa
   estatística nova: entra no livro-razão binário (`m` cresce) e seu resultado é
   registrado como hipótese própria, não como "correção" do veredito B5.
4. **O veredito de referência não é reescrito.** Um candidato `REPROVADO-OPERACIONAL`
   mantém seu `APROVADO-EM-REFERÊNCIA (B5)` no registro, com o rótulo intacto. Reescrever
   B5 após B6b seria contaminar o histórico — a correção, se houver, é novo registro com
   vínculo, nunca UPDATE (regra append-only).
5. **SEM PODER-OPERACIONAL ≠ reprovação.** No caso (c), o status é "sem poder": a
   observação continua (com os critérios de extensão declarados — quantos pontos e meses
   faltam), sem veredito. Estender a observação não é "tentar até passar": os critérios de
   extensão são congelados antes da extensão, e o número de extensões é registrado no
   livro-razão.

## 5.9 Rótulos obrigatórios e frases proibidas

| Rótulo | Quando usar | Exemplo correto | Exemplo proibido |
|---|---|---|---|
| `[REFERÊNCIA]` | Qualquer número obtido com preço de referência, payout assumido, sem latência real | "Taxa de acerto 58% [REFERÊNCIA], IC 90% [56%, 60%], payout 80% assumido, BTC 15 min, forward jan–dez/2027" | "Taxa de acerto 58%" (sem rótulo) |
| `[OPERACIONAL]` | Número obtido com preço real de corretora (entrada + expiração), payout realizado por aposta, latência medida | "EV operacional +1,2% por aposta [OPERACIONAL], IC 90% [+0,3%, +2,1%], corretora observada X, BTC 15 min, 6 meses" | "EV +1,2%" (sem rótulo, sem corretora) |
| `[OPERACIONAL — diagnóstico]` | Medição de B6a sem veredito | "Divergência `σ_d = 10 bps` [OPERACIONAL — diagnóstico], 1 mês" | "Divergência medida: 10 bps, portanto a vantagem está preservada" |
| — | Vereditos | "`APROVADO-EM-REFERÊNCIA (B5)`", "`REPROVADO-OPERACIONAL (B6b)`", "`SEM PODER-OPERACIONAL`" | "Aprovado", "validado", "lucrativo", "vantagem comprovada" (sem qualificador, sem IC, sem período, sem escopo) |

**Frases proibidas em qualquer relatório, boletim ou critério** (porque afirmam o que
nenhuma fase provou): "estratégia validada" (sem dizer em quê — referência ou operacional
— e em que período); "vantagem comprovada" (sem IC, R1 corrigido, N e escopo); "lucrativo"
(sem EV operacional com IC); "pronto para operar" (nenhuma fase declara isso); "a
divergência é pequena" (sem `σ_d`, `f_flip` e custo em pp citados). A violação desta regra
é defeito de relatório, não de estilo — e um relatório que a viole não pode ser usado como
base de decisão.

## 5.10 O que mudou em relação à V1 (e por quê)

| Item da V1 | Mudança nesta V2 | Motivo (decisão do Atlas ou erro identificado) |
|---|---|---|
| B6 só após B5, com ≥ 1 mês de divergência | B6a começa em B4 (paralelo ao forward); B6b após B5, com critérios C-OP1–C-OP9 | Atlas (d) + (6): um mês é diagnóstico; a observação não depende do veredito e não pode custar um ano extra |
| "≥ 1 mês de divergência medida" como critério de B6 | Substituído por C-OP1–C-OP9 (critérios de evidência, não prazo) | Atlas (d): suficiência é evidência, não duração |
| Margem de 2 pp como parâmetro único | Margem operacional `M_total = 2 pp + C_div + C_payout + C_lat`, com termos medidos | §5.5: 2 pp não sobrevive à divergência (`σ_d = 10 bps` custa ~4 pp) |
| Veredito B5 "candidato aprovado" | `APROVADO-EM-REFERÊNCIA (B5)` — rótulo obrigatório | Atlas (d): veredito de referência não é vantagem operacional |
| Fórmula de empate `(1−e)/(1+q)` sem qualificação | Duas definições separadas; critério primário em EV | Atlas (1): a fórmula só vale para `p_all` |
| R1 binário reutilizando `generate_random_entries()` | Gerador aleatório próprio para apostas sobrepostas; R1 complementar, não substituto do teste de expectativa | Atlas (2) |
| Bootstrap mensal mantido (F5 §7.3) | Método decidido em B3 por comparação de blocos + cobertura demonstrada por simulação; mensal NÃO aprovado como definitivo | Atlas (4) |
| Binomial / payout médio | EV por aposta com payout realizado por aposta; nunca binomial sobre payout médio | Atlas (5) |
| 4 preços fundidos em "preço de referência vs preço da corretora" | 4 preços separados com timestamps (§5.3) | Atlas (3) |
| EUR/USD como universo inicial (V1 §9.2) | Segunda entrada com gate G-EUR (B0) | Atlas (a) |
| Critérios §11 sem rótulo referência/operacional | Critérios reescritos com rótulo em cada item (§5.7) | Atlas (d): nenhum critério pode ser satisfeito por resultado de referência rotulado como operacional |

---

# 6. Escopo e reaproveitamento

## 6.1 O escopo do Atlas aplicado ao plano da V1

### 6.1.1 Tabela: o que SAI, o que FICA, o que fica EM ESPERA com gate

| Item do plano da V1 | Decisão | Justificativa / consequência |
|---|---|---|
| **Universo inicial BTC/ETH via Coinbase M1** | **FICA** | Única fonte M1 profunda gratuita verificada (V1 §9.2); granularidade 60 nativa; backfill de 2 anos quantificado (3.504 requisições). É o universo da primeira validação. |
| **EUR/USD via Dukascopy como universo inicial** | **SAI do universo inicial; vai para EM ESPERA com gate G-EUR (B0)** | Atlas (a): segunda entrada, só após teste de estabilidade e qualidade do feed. Nenhum dado EUR/USD de desenvolvimento é coletado antes de G-EUR passar. Se G-EUR reprovar, EUR/USD fica fora da missão (ver §6.1.2). |
| **B3/FIIs (PETR4, VALE3, HGLG11, MXRF11) no universo binário** | **SAI** | Sem fonte gratuita de M1 profundo (V1 N-03; Yahoo ~7 dias, Brapi sem intraday). O teste Brapi em B0 é teste de fechamento, não caminho de entrada (B0-4). Retorno só com decisão humana por fonte paga ou coleta contínua — fora desta missão. |
| **Yahoo Finance como fonte M1** | **SAI** | Lookback ~7 dias (V1 §9.2, DV-12); insuficiente para histórico. Mantém-se apenas o uso spot 1d existente, fora do caminho binário. |
| **Brapi como fonte M1** | **SAI** (após o teste de fechamento B0-4) | `interval` aceita só `1d/1wk/1mo` no código (V1 N-03, DV-11). O teste B0 registra o que volta e fecha a questão. |
| **B6 como "1 mês de divergência + decisão humana"** | **SAI (forma); FICA (intenção, reestruturada)** | Substituída por B6a (observação, desde B4) + B6b (validação prospectiva, C-OP1–C-OP9) + G-OP (decisão humana fora de B0–B6). Ver §5. |
| **Margem de 2 pp como margem operacional** | **SAI como margem operacional; FICA como margem residual dentro de `M_total`** | Ver §5.5: 2 pp é o resíduo após descontar divergência, payout e latência — não a margem total. |
| **Bootstrap mensal como método definitivo** | **SAI como definitivo; fica como um dos blocos comparados em B3** | Atlas (4): comparar blocos e demonstrar cobertura por simulações controladas. |
| **R1 binário por reutilização de `generate_random_entries()`** | **SAI** | Atlas (2): gerador próprio para apostas sobrepostas; R1 complementar. |
| **Binomial com `p0 = 0,5` ou com payout médio** | **SAI (proibido como critério)** | V1 já proibia `p0 = 0,5`; esta V2 estende a proibição ao binomial sobre payout médio (Atlas 5). |
| **Estratégias spot (TrendRSI, MACD, V2) como candidatas binárias** | **SAI** | V1 §4 comp. 5: qualquer adaptação é nova estratégia, nova versão, novo pré-registro, nova família. Nenhuma estratégia herdada é candidata. |
| **Backtest spot (`strategies/backtest.py`) e `risk/` spot como base** | **SAI (como base); ficam intocados e isolados** | Reescrita (motor binário) e módulo novo (`binary/risk.py`); `risk/` spot permanece isolado e inativo para binárias. |
| **Séries 1d como entrada de decisão M1** | **SAI (salvo uso desenhado)** | N-39: sem caminho multi-timeframe desenhado, 1d fica fora do pipeline binário. Se um uso for desenhado (filtro de regime de prazo maior ou calibração de volatilidade diária), é nova hipótese com pré-registro — não herança silenciosa. |
| **Janela 11h–17h (Analisador BTC) como regra binária** | **SAI** | Referência spot, sem uso produtivo; cripto é 24/7; sessões por ativo são definidas em B3 com dados (N-42). |
| **Fase 4 spot** | **FICA SUSPENSA** | Ver §6.5. Nada implementado, nada apagado. |
| **13 componentes, 10 regras fundamentais, ciclo observar→evoluir** | **FICA** (com as correções de §5.10) | Arquitetura aprovada em direção pelo Atlas; especificação final não aprovada — esta V2 corrige a sequência e o escopo, não o desenho dos componentes. |
| **Camada 13 (integração com corretoras)** | **FICA como desenho + observação, com gate GB13** | Só `observar_payout`/`observar_preco`; nenhuma ordem em nenhuma fase; gate em B1 e re-verificação em B6a. |
| **EUR/USD via Dukascopy** | **EM ESPERA — gate G-EUR (B0, §5.7)** | Ver §6.1.2. |
| **B3/FIIs binário** | **EM ESPERA — sem gate nesta missão** | Só retorna com decisão humana por fonte paga ou coleta contínua acumulada; nenhum gate desenhado aqui porque nenhuma fonte existe para testar. |
| **Kelly binário** | **EM ESPERA — após calibração válida (B2) + IC inferior + fração 1/4 + teto 2%** | V1 §9.7: Kelly com `p_cond` pontual, sem fração e sem teto é proibido. Default até lá: stake fixo 1%. |
| **Painel Streamlit** | **EM ESPERA — após a primeira validação estatística** | V1 §8: boletins JSON/texto primeiro; painel antes de evidência é vitrine antes de motor. |
| **Execução real / dinheiro real / ordem automática** | **EM ESPERA — sem gate desenhado nesta V2** | Fora de B0–B6 por definição; eventual fase de execução exigiria proposta própria (G-OP não a autoriza). |
| **OpenTimestamps como âncora externa** | **EM ESPERA — após validação técnica (decisão Atlas §12, U13)** | Primeira opção indicada pelo Atlas; espelho local (`~/.orion-anchors`) não é âncora (C-74/M10). |

### 6.1.2 Consequência prática do gate G-EUR para o cronograma

Se G-EUR passar em B0, o EUR/USD entra no backfill de desenvolvimento junto com BTC/ETH e
participa de B1–B6b com os mesmos critérios (com sessões Europa/América em C-OP2). Se
G-EUR reprovar, **nada no plano trava**: BTC/ETH seguem sozinhos; o `m` da família binária
é menor (menos tentativas); e a reavaliação do gate só ocorre por decisão de Kauã/Atlas,
após 30 dias, com nova sonda. O desenho dos 13 componentes não depende do resultado do
gate (V1 DV-7) — só o universo e a coleta dependem.

## 6.2 Mapeamento dos 127 problemas: em escopo vs fora de escopo

**Regra de classificação (Atlas b):** EM ESCOPO = afeta componente realmente reaproveitado/
adaptado ou a nova arquitetura binária — corrigir/adaptar nesta missão, na fase indicada.
FORA DE ESCOPO = só afeta o sistema spot que não será reutilizado — não corrigir nesta
missão; registrar como pendência do spot suspenso, com o custo de não corrigir declarado.

Os 127 problemas são classificados por **grupos homogêneos** (12 grupos). A lista de grupos
cobre os 127, com a contagem conferida por grupo e o total. Cada grupo em escopo indica a
fase B0–B6 em que é tratado e a dependência principal. "Corrigir" aqui significa
corrigir/adaptar **no caminho binário** (módulo novo ou adaptado por adaptador); o arquivo
spot original permanece intocado salvo quando a adaptação o exige por definição (ex.:
`core/contracts.py` — mecanismo compartilhado).

### 6.2.1 Grupos EM ESCOPO (111 problemas)

| Grupo | Problemas (contagem) | Fase | Dependência principal | O que é feito |
|---|---|---|---|---|
| **G1 — Veredicto sem IC e evidência (B5 e satélites)** | C-01, C-02, C-03, C-12, C-13, C-14, C-15, C-16, C-17, C-18, C-55, C-56, C-63 (13 C) + N-20, N-30, N-33 (3 N) = **16** | B0 (errata + motor binário nasce corrigido); B1 (veredicto binário); B3 (auditoria textual) | E1 corrigido (G4); contratos binários (G5) | Errata append-only dos 14 aprendizados antes de qualquer reuso; `_verdict` binário recebe (taxa de acerto, IC de Wilson, breakeven, R1 binário) e nada afirma sem eles; PF unificado numa única definição; IC por célula (não global herdado); `win_rate_ci` exposto na tabela de evidências; PF `None`/`inf` = "sem evidência"/"não avaliável" até haver IC |
| **G2 — Núcleo estatístico: família, R1, bootstrap, binomial, pisos** | C-04, C-07, C-19, C-20, C-27, C-28, C-29, C-31, C-49, C-61, C-62, C-64, C-65 (13 C) + N-07, N-09, N-26, N-27, N-31 (5 N) = **18** | B0 (N do R1 medido/benchmark); B1 (R1 binário novo); B3 (método de bootstrap congelado + poder) | G1 (veredicto); G4 (descritor com N/m) | Livro-razão binário separado do spot (m vs 2m decidido antes do congelamento); R1 binário com gerador próprio para apostas sobrepostas (Atlas 2) e N decidido (DV-5: 10.000 vs 100.000, com custo medido em M1); bootstrap por blocos com cobertura demonstrada por simulação (Atlas 4); `p0` do binomial = `p*` do payout da aposta (nunca 0,5); pisos binários em apostas independentes + densidade por mês (DV-9); seeds independentes de N; Holm implementado no lab ou "reportada" removida; determinismo do bootstrap com regressão na configuração de produção |
| **G3 — Critérios do seletor e reprovação (spot → binário)** | C-05, C-06, C-21, C-23, C-25, C-26, C-30 (7 C) + N-08, N-29 (2 N) = **9** | B1 (critérios binários `criterios-bin-v1` congelados); B3 (aplicação) | G1; G2 (R1/bootstrap); G5 (payout como custo) | Reescrita completa dos critérios (não adaptação de limiares): aprovação ⟺ IC inferior da taxa de acerto > `p*` + margem; WF proporcional (opção B do Atlas, ≥4 janelas e ≥2/3, com arredondamento registrado); reprovação R1–R4 binária com R3/R4 definidos sobre blocos avaliados; A6 reescrito como sensibilidade a payout (não "custos ×1,5" sobre fee); A11 resolvida (conjuntivo vs restrita — uma redação, outra apagada); COST-1 antes de SEL-2 (dependência corrigida); custo binário = payout efetivo por aposta |
| **G4 — Identidade, descritor, pré-registro, governança e holdout** | C-08, C-09, C-11, C-22, C-24, C-32, C-46 (7 C) + N-10, N-35, N-44, N-45 (4 N) = **11** | B0 (E1 + base binária + decisão E12); B1 (identidade binária) | G1 (o descritor alimenta o veredicto) | Descritor com os 5 campos metodológicos + seeds + `expiry_minutes` + `payout`; WF congelado por timeframe como parâmetro nomeado (mecanismo — os valores 1d 250/125 em si ficam fora, ver G12); guarda `open_holdout` no caminho de carga binário desde o nascimento (H1 como lição, não como reparo retroativo do spot); destino dos testes do holdout decidido (E12 — caminho provável: fixtures sintéticas); `require()` ligado no lab adaptado e checagem de aprovação obrigatória no caminho de decisão; escopos binários de governança (N-35); invariante de simulação reescrita para (hipótese × expiração × payout); base binária (`storage/binary/`, scripts, segmento) criada em B0 |
| **G5 — Motor binário: payoff, expiração, stake, sobreposição, liquidação** | N-04a, N-04b, N-05, N-06, N-18, N-19, N-28, N-37, N-38 (9 N) = **9** | B1 (motor + contratos) | G4 (identidade); G1 (métricas) | Contratos binários novos (tabelas `binary_*`, nunca ALTER nas existentes); simulador com expiração fixa, payoff `+q/−1`, stake explícito, carteira de apostas simultâneas, liquidação em `t+exp`, tie rule pré-registrada, `decision_time` ≠ `entry_time`, apostas sem liquidação na janela registradas como `sem_liquidacao_na_janela` (nunca liquidadas hipoteticamente); relógio de referência UTC + boundaries de expiração congelados; métricas binárias próprias (taxa de acerto + IC, EV/aposta, drawdown em stakes); enum próprio CALL/PUT/AGUARDAR com motivo |
| **G6 — M1: lab, coleta, qualidade, escala e indicadores** | C-34, C-38, C-39, C-40, C-42, C-44, C-45, C-70 (8 C) + N-01, N-02, N-11, N-12, N-13, N-14, N-15, N-16, N-17a, N-17b, N-32, N-40, N-41 (13 N) = **21** | B0 (coleta com resume + qualidade + benchmark de escala); B1 (lab M1 + WF por tempo); B3 (regime/indicadores validados) | G4 (manifestos); G5 (janelas) | Lab destravado para M1 (`periods_per_year_for` por (símbolo, timeframe) ou derivado do calendário); coleta Coinbase M1 com checkpoint/resume, validação por chunk e manifesto por lote; TTL por timeframe (M1 ≤ 60 s ou sem cache para decisão), chave com timeframe+range, latência medida por requisição; WF por tempo corrido (ex.: treino/teste em dias, não em candles) com SEL-1 proporcional; VWAP ancorado + OBV com janela/reset; granularidade de contexto decidida (nem todo minuto vira contexto) + paginação/índices + benchmark com 1M de linhas; qualidade M1 (gap = 1 minuto faltante; revisão de candle por hash; volume zero = candle inválido para sinal e liquidação; grade temporal validada); warm-up/lookbacks em tempo ou congelados por granularidade com comprovação própria; caminho de coleta M1 ponta a ponta nomeado (`1m` explícito); estudo pré-registrado de regime em M1 antes de ctx-bin-v1 |
| **G7 — Decisão, calibração, risco, monitor e evolução (binários)** | C-47, C-48, C-66 (3 C) + N-21, N-22, N-23, N-24, N-25, N-34 (6 N) = **9** | B1 (decisão + risco novo); B2 (estimador); B4 (monitor) | G1; G2; G5 | Estimador de probabilidades calibradas com Brier/reliability e bloqueio de decisão sem calibração; decisor CALL/PUT/AGUARDAR com p̂_cond + IC + payout observado + divergência/latência/risco; risco binário novo (stake fixo 1%, perda diária em stakes, circuito, exposição simultânea, persistência do estado com trilha auditável — N-23 como requisito do módulo novo, não como conserto do `RiskManager` spot); monitor com degradação de calibração (Brier, p̂_cond vs acerto realizado) e IC; evolução por campos estruturados (regime × expiração × payout) com n por célula e IC próprio; snapshot sem avaliação com `max_drawdown=None` |
| **G8 — Infraestrutura compartilhada (serialização, manifestos, dependências)** | C-10, C-37, C-57, C-58, C-59, C-68, C-69, C-71, C-72, C-74, C-77, C-78 (12 C) + N-42 (1 N) = **13** | B0 (mecanismo + pin/lock + `.gitignore`); nas adaptações (refatoração incremental, sem fase própria) | — | Serialização canônica corrigida (N1/N2 + `set`/`frozenset` no congelamento); validação de config na importação/startup + chaves binárias explícitas; pin exato + lock (incl. pyarrow e scikit-learn isolado); `.gitignore` com `evidencias/`, `*.sqlite`, `*.log` (+ artefatos binários); `FrozenDict` nos registros do motor/evolução/monitor/simulação binários; unificação das duplicações **só nos arquivos tocados** (uma única função de PF, uma única validação, um único caminho de indicadores — G1/G6); `verify_integrity` com veredito distinto quando há mismatches recuperáveis; âncora externa por OpenTimestamps (após validação técnica) para checkpoints binários; ADX unificado em `compute_all` quando o arquivo for adaptado; registro administrativo de `clear_read_only` |
| **G9 — Escopo e decisões (universo, 1d, B3)** | N-03, N-39 (2 N) = **2** | B0 (decisão de escopo + teste Brapi de fechamento) | G6 (coleta) | Decisão registrada: só cripto M1 (BTC/ETH); EUR/USD em espera com G-EUR; B3/FIIs fora; 1d fora do pipeline binário salvo uso desenhado com pré-registro (N-39). Não é correção de código — é a decisão que torna os demais grupos executáveis |
| **G10 — Testes do caminho binário** | C-50, C-51 (2 C) + N-36 (1 N) = **3** | B0 (plano de testes); B1–B3 (execução por camada) | Todos os grupos | Plano de testes binários em 5 camadas (unidade, contrato, lookahead, determinismo, integração sem rede) antes da implementação; fixtures M1 realistas sem drift forçado; oráculo de liquidação por expiração; teste de calibração (Brier); teste de payout variável; teste de divergência de cotações; testes de borda de congelamento/corte e de truncamento de pacote |

**Subtotal EM ESCOPO: 16 + 18 + 9 + 11 + 9 + 21 + 9 + 13 + 2 + 3 = 111.**

### 6.2.2 Grupos FORA DE ESCOPO (16 problemas)

| Grupo | Problemas (contagem) | Custo de NÃO corrigir (o que fica devendo ao spot, caso ele seja retomado) |
|---|---|---|
| **G11 — Spot-only: critérios, B3/FIIs e testes do seletor spot** | C-33, C-35, C-36, C-41, C-43, C-67 (6 C) = **6** | Se a Fase 4 spot for retomada (§6.5), estes voltam como pendências: as fixtures do seletor continuam codificando `wf_windows = 6` (C-33) e a suíte passa verde sobre o critério bugado; não há regressão do WF 1d (C-35); A10 continua comparando líquido com benchmark bruto sem declarar a assimetria (C-36); a aritmética do WF para B3/FIIs continua errada em ~45% (C-41); proventos mistos (`price_only` vs `adjusted`) continuam comparáveis sem marcação (C-43); o token Brapi continua na query string (C-67). Nenhum deles afeta binárias: o seletor binário é novo (C-33/C-35), A10 não tem análogo binário (C-36), B3/FIIs estão fora do universo (C-41/C-43/C-67). A lição de cada um (não codificar valor bugado em fixture; declarar assimetrias; marcar proventos) está incorporada aos grupos G1/G3/G10 — o código spot não é tocado. |
| **G12 — Higiene, documentação e dívida do spot suspenso** | C-52, C-53, C-54, C-60, C-73, C-75, C-76, C-79, C-80 (9 C) + N-43 (1 N) = **10** | Se o spot for retomado: os documentos continuam desatualizados e contradizendo o código (C-52; inclui o erro MACD ETH 1d WF 2/3 vs 1/3 no banco, sem mudança de veredito); a atestação da âncora continua com hashes antigos (C-53); não há convenção única de contagem (C-54 — 21.923 vs 21.925 vs 21.927 conforme o que se conta); código morto e placeholders continuam confundindo a leitura (C-60); o lock sem fcntl continua devolvendo `True` sem prova de exclusividade fora do Linux (C-73); imports não usados, caminhos absolutos e scripts one-shot/demo (incl. `primeira_carga_fase3.py`, que escreve no banco real) continuam no caminho de execução (C-75/C-76/C-79); testes concorrentes continuam dependendo de `sleep` (C-80); a docstring de `core/__init__.py` continua afirmando que `learning/` e `risk/` "não existem ainda" (N-43). Nenhum deles bloqueia binárias; a única guarda binária é **não importar nem executar** esses scripts no caminho binário (verificada pelo gate B0-6). A documentação binária nasce nova (`docs/BINARIAS_*.md`) e não herda esses documentos. |

**Subtotal FORA DE ESCOPO: 6 + 10 = 16.**

### 6.2.3 Conferência da contagem

| | C (conhecidos) | N (novos) | Total |
|---|---|---|---|
| EM ESCOPO (G1–G10) | 65 | 46 | **111** |
| FORA DE ESCOPO (G11–G12) | 15 | 1 | **16** |
| **Total** | **80** | **47** | **127** |

Verificação por grupo: G1 16 + G2 18 + G3 9 + G4 11 + G5 9 + G6 21 + G7 9 + G8 13 + G9 2
+ G10 3 = 111; G11 6 + G12 10 = 16; 111 + 16 = 127. Confere com a V1 §2.4 (80 conhecidos
+ 47 novos = 127; 22 bloqueadores, 76 importantes, 29 menores — a classificação por
gravidade não muda com o escopo; o que muda é o que será tratado nesta missão).

**Nota sobre os grupos G11/G12:** "fora de escopo" não significa "não existe" nem "não
importa" — significa "não será corrigido nesta missão, por decisão de escopo do Atlas".
Os 16 itens permanecem registrados na V1 §2 como pendências do sistema spot; se a Fase 4
spot for retomada, eles voltam à mesa com o custo acima. O que esta V2 proíbe é apenas
corrigi-los **agora**, no caminho binário, onde não produzem evidência nenhuma.

## 6.3 Diagrama de fluxo revisado (compacto, com mudanças marcadas)

Base: V1 §5. Marcas: `[NOVO]`, `[ALTERADO]`, `[GATE]`, `[SAI]` / `[FORA]`. A camada 13
aparece duas vezes — como observação (B6a, em paralelo) e como fronteira de recusa — porque
é o ponto onde a V1 mais precisava de precisão.

```
  FONTES DE REFERÊNCIA                          CORRETORA (isolada)
  ┌──────────────┐  ┌──────────────────┐       ┌────────────────────┐
  │ Coinbase M1  │  │ Dukascopy M1     │       │ feed / payout      │
  │ BTC, ETH     │  │ EUR/USD [GATE]   │       │ (só via camada 13) │
  │ [FICA]       │  │ G-EUR em B0      │       │ [GATE GB13 em B1]  │
  └──────┬───────┘  └────────┬─────────┘       └─────────┬──────────┘
         │                  │ [EM ESPERA]               │ observa
         ▼                  ▼ (só após G-EUR)           ▼
  ┌─────────────────────────────────┐          ┌────────────────────┐
  │ (1) COLETOR  binary/collector   │          │ (13) BROKER ADAPTER│
  │ lotes imutáveis + manifesto     │          │ payout_obs, P_broker│
  │ B3/FIIs [SAI] · Yahoo M1 [SAI]  │          │ enviar_ordem: NÃO  │
  └──────────────┬──────────────────┘          │ EXISTE (recusa)    │
                 │ V1–V9                       └─────────┬──────────┘
                 ▼                                        │ registro
  ┌─────────────────────────────────┐                     │ 4 preços
  │ (2) CANDLES binary/candles      │◄────────────────────┘ (ref/corretora
  │ série canônica M1 + M5/M15/1h   │   compara           × entrada/expir.)
  │ 1d como decisão [SAI]           │
  └──────────────┬──────────────────┘
                 │
                 ▼
  ┌─────────────────────────────────┐
  │ (3) REGIME + (4) FEATURES       │
  │ ctx-bin-v1 [NOVO estudo B3],    │
  │ feat-bin-v1                     │
  └──────────────┬──────────────────┘
                 │
                 ▼
  ┌─────────────────────────────────┐      ┌──────────────────────┐
  │ (5) ESTRATÉGIAS  binary/        │─────►│ (6) ESTIMADOR        │
  │ CALL / PUT / SEM_SINAL          │ sinal│ p_calibrada + IC     │
  │ spot TrendRSI/MACD [SAI]        │      │ [REFERÊNCIA] em B2   │
  └──────────────┬──────────────────┘      └──────────┬───────────┘
                 │                                      │
                 ▼                                      ▼
  ┌──────────────────────────────────────────────────────────────┐
  │ (7) DECISÃO  binary/decision                                  │
  │ IC_inf(p) > 1/(1+payout_obs) + M_total ?  [ALTERADO §5.5]      │
  │ + divergência/latência/risco/horário ok ?                     │
  │ ──► CALL / PUT / AGUARDAR(motivo)                             │
  └──────────────┬───────────────────────────────┬───────────────┘
                 │ decisão registrada            │ AGUARDAR
                 ▼                               ▼
  ┌──────────────────────────┐      ┌──────────────────────────┐
  │ (8) RISCO binary/risk    │      │ (11) MEMÓRIA             │
  │ [NOVO] stake + limites   │      │ binary_decisions (todas) │
  │ risk/ spot [SAI]         │      │ + binary_divergence      │
  └──────────────┬───────────┘      └──────────────────────────┘
                 │ autoriza + stake
                 ▼
  ┌─────────────────────────────────┐
  │ (9) SIMULADOR binary/simulator  │
  │ liquidação t+exp, tie rule,     │
  │ payout obs, modo-divergência    │
  │ [REFERÊNCIA] em B1–B5           │
  └──────────────┬──────────────────┘
                 │ trades binários (0/1, +q/−1)
                 ▼
  ┌─────────────────────────────────┐
  │ (10) VALIDAÇÃO binary/validation│
  │ bootstrap/R1/WF/Brier/calibração│
  │ + livro-razão binário (m)       │
  │ método de bootstrap [NOVO B3]   │
  └──────────────┬──────────────────┘
                 │
        ┌────────┴────────┐
        ▼                 ▼
  ┌──────────────┐  ┌──────────────┐
  │ (11) MEMÓRIA │  │ (12) MONITOR │
  │ append-only  │  │ boletins +   │
  │ + aprendizados│  │ alertas c/ IC│
  │ [REFERÊNCIA] │  │ + calibração │
  └──────┬───────┘  └──────────────┘
         │ aprendizados com IC
         ▼
  ┌─────────────────────────────────┐
  │ MOTOR DE APRENDIZADO (Nível 2)  │
  │ propõe hipóteses (nunca decide) │
  └─────────────────────────────────┘
         │ proposta ──► aprovação humana ──► (5) nova versão

  ──► B5: veredito APROVADO-EM-REFERÊNCIA (só habilita B6b)
  ──► B6a (desde B4, em paralelo): observação → diagnóstico
  ──► B6b (após B5): validação prospectiva → APROVADO/REPROVADO-OPERACIONAL
  ──► G-OP (fora de B0–B6): decisão humana; nenhuma autorização automática

  CAMINHO PROIBIDO (não existe seta): decisão ──► corretora.
  A única seta para a corretora sai da camada (13), que observa e recusa.
```

## 6.4 Plano B0–B6 revisado (tabela)

| Fase | Objetivo | Pré-requisitos | Entregas | O que prova / não prova | Critério de aprovação |
|---|---|---|---|---|---|
| **B0 — Fundação e dados** | Corrigir pré-requisitos; provar M1; fechar o escopo | Aprovação desta proposta (V2) por Kauã/Atlas; nada mais | E1 corrigido; B5 erratada; N1/N2 corrigidos; teste Brapi M1 (fechamento); backfill M1 BTC/ETH com manifestos + hashes + V1–V9; gate G-EUR decidido; taxonomia de escopos binários; gate `verificar_preparacao_binarias.py` verde | Prova: base íntegra e escopo fechado. Não prova: vantagem, calibração, corretora | §5.7 B0-1–B0-8 |
| **B1 — Simulador e decisão** | Contrato binário executável e auditável | B0 aprovada | Simulador + decisor CALL/PUT/AGUARDAR; contratos binários congelados; testes de contrato, lookahead (G0) e determinismo; camada 13 com gate GB13; nenhum caminho decisão→corretora | Prova: contrato, determinismo, ausência de lookahead, isolamento. Não prova: vantagem, calibração, robustez real | §5.7 B1-1–B1-7 |
| **B2 — Estimador calibrado** | Probabilidade que merece confiança | B1 aprovada | Estimador baseline (logística + isotonic) com Brier fora da amostra melhor que climatologia; reliability + slope/intercept; IC de `p_cond`; bloqueio de decisão sem calibração | Prova: calibração em desenvolvimento [REFERÊNCIA]. Não prova: manutenção forward, sobrevivência a payout/divergência reais | §5.7 B2-1–B2-5 |
| **B3 — Desenvolvimento** | Primeiras avaliações binárias em desenvolvimento | B2 aprovada | ≥ 3 hipóteses pré-registradas avaliadas (15 min + 5/10 min); bootstrap por célula, R1 binário complementar, sensibilidades; livro-razão binário; análise de poder (DV-9); método de bootstrap congelado (DV-6, cobertura demonstrada); estudo de regime M1 (ctx-bin-v1 decidido) | Prova: hipóteses avaliadas em desenvolvimento [REFERÊNCIA]. Não prova: nada fora da amostra; nada operacional | §5.7 B3-1–B3-7 |
| **B4 — Forward** | Evidência fora da amostra + observação em paralelo | B3 aprovada | Coleta forward ativa ≥ 1 mês sem lacuna; rodadas mensais congeladas; F0→F1; **B6a rodando em paralelo desde o início do forward** | Prova: pipeline forward vivo + observação acumulando. Não prova: nenhum veredito; nada operacional | §5.7 B4-1–B4-5 |
| **B5 — Veredito [REFERÊNCIA]** | Primeiro veredito estatístico binário | B4 aprovada; ≥ 12 meses de forward | Veredito `APROVADO-EM-REFERÊNCIA` ou `REPROVADO-EM-REFERÊNCIA`; pacote de auditoria reproduzível; veredito do Atlas | Prova: veredito de referência (12 meses). Não prova: vantagem operacional; não autoriza execução | §5.7 B5-1–B5-5 |
| **B6a — Observação (diagnóstico)** | Medir divergência, payout e latência reais | GB13 re-verificado; começa em B4 | Boletim diagnóstico (distribuições de `Δd`, payout, latência, empates, densidade perto do strike); números finais de C-OP1–C-OP6 fixados e congelados | Prova: magnitudes medidas. Não prova: vantagem operacional | §5.7 B6a-1–B6a-3 |
| **B6b — Validação prospectiva [OPERACIONAL]** | Veredito operacional | B5 com candidato aprovado-em-referência; ≥ 6 meses distintos de observação sobrepostos ao forward | Reavaliação em modo-divergência; C-OP1–C-OP9; pacote de auditoria operacional; veredito do Atlas; decisão humana explícita (não automática) | Prova (se aprovado): vantagem que sobrevive às condições observadas, no escopo declarado. Não prova: execução ao vivo, dinheiro real, outra corretora, estabilidade futura | §5.7 B6b-1–B6b-5 |

**Dependências entre fases (cadeia crítica revisada):** decisão de escopo (G9, B0) → modelo
binário (G5, B1) → lab M1 (G6, B0–B1) → coleta M1 (G6, B0) → critérios binários (G3, B1)
→ calibração (G7, B2) → família (G2, B3) → veredito de referência (B5) → validação
prospectiva (B6b). **Em paralelo, fora da cadeia crítica:** observação B6a (desde B4) e
gate G-EUR (B0). O calendário continua sendo o limite duro: o primeiro veredito de
referência só existe ~12 meses após o congelamento forward — e o primeiro veredito
operacional só existe depois dele, com a observação já acumulada (não com meses
adicionais, se B6a começou em B4).

## 6.5 Fase 4 spot: status SUSPENSA e tabela §9.5 atualizada

**Status confirmado: SUSPENSA, não cancelada, não descartada.** Nada da Fase 4 é
implementado enquanto durar a suspensão; nada dela é apagado. Se o objetivo binário for
abandonado, a Fase 4 pode ser retomada do ponto em que parou (pendente: revisão do Atlas
da Etapa 3, 52 decisões P-01–P-52, correção do bloqueador E1). O que muda nesta V2 em
relação à V1 §9.5: (i) a metodologia aproveitada passa a valer **com os rótulos
[REFERÊNCIA]/[OPERACIONAL]** e com as correções de §5.10; (ii) o bootstrap mensal deixa de
ser "mantido com adaptação" e passa a "método a decidir em B3" (Atlas 4); (iii) os 16
problemas fora de escopo (§6.2.2) ficam explicitamente registrados como dívida da Fase 4
suspensa, não como itens esquecidos.

| Elemento Fase 4 | Status no novo ORION (V2) | Adaptação binária |
|---|---|---|
| Pré-registro antes de observar (§4.3) | Mantido, obrigatório | Hipótese binária pré-registra: ativo, granularidade, expiração, regra de entrada, regra de liquidação, payout assumido (faixa), tie rule, custos/latência assumidos, critérios de aprovação/reprovação |
| Congelamento (estratégia, critérios, custos, dados) | Mantido | Inclui expiração, payout de referência, tie rule, versão do estimador, versão do modelo de divergência — e, a partir de B6a, os números finais de C-OP1–C-OP6 |
| Validação forward por timestamp, não por momento de coleta | Mantido | Forward binário = candles M1 com timestamp > congelamento; mesma regra de rejeição `timestamp <= congelamento` |
| Bootstrap em blocos por mês de entrada (seed 7, 10.000 resamples, IC 90%, MIN_MONTHS=12) | **ALTERADO — método a decidir em B3** | Blocos comparados (mensal vs semanal vs sessão vs 15 min) + cobertura demonstrada por simulação (Atlas 4); mensal NÃO aprovado como definitivo; variável reamostrada: retorno binário discreto (`+q`/`−1`/`0`, com `q` por aposta) |
| R1 (entradas aleatórias, seed base 42, N=1.000 → recomendado 100.000 em B2 §3) | Mantido, com adaptação | Gerador próprio para apostas sobrepostas (Atlas 2); estatística observada = EV binária ou taxa de acerto vs `p*`; R1 **complementar**, não substituto do teste de expectativa positiva; N decidido em B0/B3 com custo medido (DV-5) |
| Walk-forward | Mantido, com adaptação | Janelas em tempo corrido sobre M1; critério proporcional (opção B do Atlas, ≥4 janelas e ≥2/3), nunca igualdade exata; cada janela com IC próprio |
| Governança append-only, cadeia de hashes, errata por novo registro (nunca UPDATE) | Mantido, sem exceção | Novas tabelas binárias seguem o mesmo padrão; correção B5 continua pré-requisito (B0-2) |
| Livro-razão da família / correção de múltiplas tentativas (FAM-1, m=15 na regra R-FAM) | Mantido | Família binária separada da spot; novo livro-razão `familia_binaria`; fator m vs 2m decidido antes do congelamento (DV-8); reavaliação em modo-divergência consome família |
| Seletor com default `ficar_de_fora` | Mantido e reforçado | Default binário é AGUARDAR em cada decisão individual, não só por estratégia |
| Separação desenvolvimento / validação / holdout; forward em diretório e segmento próprios | Mantido | Séries M1 em `storage/binary/`; segmentos `binary_dev` / `binary_forward`; holdout binário novo, M1, nasce fechado (o holdout spot parcialmente exposto não é reusado) |
| Custos congelados em versão (`forward_costs_v1`) | Mantido, com outro conteúdo | "Custo" binário = payout observado (variável), divergência, latência e empate — todos versionados; sensibilidade por payout, não por fee |
| **Suspenso junto com a Fase 4 (não aproveitado)** | — | Implementação da Fase 4 spot (fases A–F do plano spot); correção dos 16 problemas G11–G12 (§6.2.2); as 52 decisões P-01–P-52 (aguardam retomada ou decisão em paralelo); o gate do veredito do Luffy (§9.1 da arquitetura da Fase 4) permanece sem efeito — a auditoria é do Atlas |

**O que NÃO é aproveitado (incompatível com payoff binário) — inalterado em relação à V1
§9.5:** o backtest long-only, as métricas spot de retorno contínuo como critério principal
(Sharpe/Sortino/CAGR/drawdown de equity — drawdown de banca em stakes continua como
métrica descritiva), o motor de risco spot (stop/take), e qualquer aprendizado/avaliação
spot como evidência para binárias.

## 6.6 Fecho das seções 5 e 6 — pendências e decisões

**Decisões que esta seção toma como proposta (para Kauã/Atlas):**
1. B6a começa em B4 (paralelo ao forward); B6b após B5, com C-OP1–C-OP9.
2. Margem operacional `M_total = 2 pp + C_div + C_payout + C_lat`, com termos medidos; 2 pp
   passa a ser margem residual.
3. Gate G-EUR (sonda de 28 dias, critérios de passagem em §5.7 B0-7) e gate GB13
   (observação sem ordem, §5.7 B1-6).
4. Mapeamento dos 127 problemas: 111 em escopo (G1–G10), 16 fora de escopo (G11–G12) —
   contagem conferida em §6.2.3.
5. Fase 4 spot mantida SUSPENSA, com a dívida dos 16 problemas registrada (§6.5).

**Decisões que esta seção NÃO toma (permanecem para Kauã/Atlas):** os números finais de
C-OP1–C-OP6 (fixados após B6a, com medição); N do R1 (DV-5); família decisória m vs 2m
(DV-8); pisos binários finais (DV-9); método de bootstrap final (DV-6, decidido em B3);
textos das 14 erratas B5 e do critério B5 (DV-2); aprovação desta proposta como um todo —
sem ela, nada de B0 começa.

**O que permanece intacto:** nenhum código, teste, dado ou documento existente foi
alterado; nenhum commit; o holdout não foi aberto; a V1 não foi editada; o sistema spot
permanece em HEAD `104bc33`.

---

# (a) Correções realizadas

Lista numerada. Cada correção traz: o que estava errado na V1 (citação), a correção, e a
evidência (derivação, código ou recálculo). Correções marcadas `[ATLAS]` são determinações
do Atlas; as demais são erros encontrados pelos especialistas e confirmados pelo montador.

1. **[ATLAS] Fórmula do empate — V1 §9.1, l. 967.** Citação: "se `p_empate = e`, a fórmula
   vira `p > (1 − e)/(1 + q)` para a probabilidade condicional de acerto dado não-empate".
   **Correção:** `(1−e)/(1+q)` é o limiar de `p_all`; o limiar de `p_cond` é `1/(1+q)`,
   inalterado por `e`; `EV = (1−e)·[p_cond·(1+q) − 1]`. **Evidência:** derivação em §1.2
   (substituição `p_all = p_cond·(1−e)` na EV de três desfechos; o fator `(1−e)` cancela
   no zero da EV). Consequência quantificada: T-06 — `p_cond = 54%`, `e = 5%`, payout 80%
   passa pelo limiar da V1 (52,78%) com EV −2,66%/trade. Seção §1.
2. **Tabela de payout da V1 — MANTER (não é correção, é confirmação).** Todos os 7 valores
   (60%→62,5%; 70%→58,8%; 75%→57,1%; 80%→55,6%; 85%→54,1%; 90%→52,6%; 95%→51,3%)
   conferem por recálculo independente do montador (Apêndice). O erro da V1 é só no
   parágrafo do empate, não na tabela. Seção §1.5.1.
3. **Exemplo 53% @ 80% — MANTER, com o nulo corrigido.** EV −4,6%/aposta confere; p-valor
   0,031 sob o nulo errado `p0 = 0,5` confere; p-valor **0,9512** sob o nulo correto
   `p* = 0,5556` confere com a V1 (0,95). **Evidência:** soma binomial exata pelo
   montador (Apêndice). O nulo `p0 = 0,5` fabricava significância para uma estratégia
   perdedora (defeito N-BIN-06/07). Seção §1.5.2.
4. **[ATLAS] R1 binário — V1 §9.6, l. 1028, contradiz N-07.** Citação (§9.6):
   "`generate_random_entries(n_rows, durations, seed)` reaproveitado com `durations` =
   expirações fixas". **Correção:** novo gerador `strategies/r1_binary.py`
   (`generate_random_binary_entries`), sorteio com reposição, estratificado por bloco,
   direções e payouts preservados como multiconjuntos; `strategies/r1.py` intacto.
   **Evidência:** leitura do código pelo montador — `strategies/r1.py:25-82` sorteia sem
   sobreposição por construção (pegada `d+1`); `r1.py:58-59` levanta `ValueError` quando
   `Σ(d+1) > n_rows` (100 apostas de 15 linhas em 1.000 linhas → 1.600 > 1.000); não
   existe parâmetro de sobreposição. Seção §2.1–§2.2.
5. **[ATLAS] R1 que quebra o experimento sem registrar nada — V1 N-07 confirmada no
   código.** Citação (N-07): o R1 "quebra com exceção". **Correção:** `r1_binary_eval()`
   nunca levanta exceção por inaplicabilidade; devolve `r1_status` estruturado
   (`aplicavel`/`nao_aplicavel` + motivo); o experimento segue e é registrado com
   `r1_pvalue = NULL`; "não aplicável" ≠ "erro de execução" (lista fechada, §2.4.7).
   **Evidência:** `learning/lab.py:376-389` chama `r1_eval()` sem `try/except` e persiste
   só depois, numa única transação — o `ValueError` aborta `run_experiment` sem registro;
   contraste: `bootstrap_eval()` (`adapters.py:194-219`) captura `ValueError` e devolve
   `None`. Seção §2.1.2(d), §2.4.7.
6. **[ATLAS] R1 como substituto do teste de expectativa — V1 §9.6 ("ou, equivalentemente,
   a taxa de acerto contra `p*`").** **Correção:** a equivalência EV ↔ `p̂_cond` só vale
   com payout fixo; com payout variável ela quebra; R1 é complementar ao teste de
   expectativa e a aprovação exige os dois (IC inferior da EV > 0 **e** R1 significativo
   após correção de família). **Evidência:** exemplos A e B (§2.3.3) — EV positiva com R1
   não significativo (lucro sem habilidade) e R1 significativo com EV negativa (habilidade
   que não paga o payout). Seção §2.3–§2.4.
7. **[ATLAS] Simulador sem os 4 preços — V1 §4 (componente 9) e §4.2 regra 3.**
   Citação implícita: o simulador devolve "strike" sem dizer qual; liquidação "no
   fechamento de `t+15`". **Correção:** modelo de quatro preços (P1 referência na entrada,
   P2 corretora na entrada = strike efetivo, P3 referência na expiração, P4 corretora na
   liquidação), cada um com timestamp próprio; regras R-3.1.1–R-3.1.5; P2/P4 `NULL` em
   modo-referência (nunca copiar P1 para P2). **Evidência:** exemplo numérico §3.1.4 —
   CALL BTC com `d_entrada = +5 bps` e `d_liq = +8 bps` (total 12,99 bps) vira um trade
   ganho por 12,0 bps na referência em LOSS na corretora (diferença de 1,80 stake).
   Seção §3.1.
8. **[ATLAS] Entrada no fechamento da vela + expiração 15 velas depois apresentada como
   regra — V1 §4 (componente 9) e §4.2 regra 3.** **Correção:** é **hipótese de simulação**,
   não contrato de corretora; declaração obrigatória em todo relatório (§3.3.2); M1 sozinho
   não comprova preço de execução em segundos, preço dentro do minuto, ordem dos ticks no
   minuto de expiração, nem cruzamento intra-minuto (N-M1-1 a N-M1-4). **Evidência:**
   argumento de agregação — um candle M1 agrega ~60 s num único OHLC; o instante de
   execução vive dentro do minuto e é desconhecido. Seção §3.3.
9. **Vocabulário fechado de AGUARDAR incompleto — V1 §4.2 regra 6 vs §4.1.**
   Citação (regra 6): decisão expirada vira AGUARDAR `entrada_perdida_latencia`; o
   vocabulário fechado de §4.1 não contém esse motivo (contém `latencia_acima_da_janela`).
   **Correção:** incluir `entrada_perdida_latencia` no vocabulário fechado, com significado
   distinto: `latencia_acima_da_janela` = entrada confirmada fora da janela;
   `entrada_perdida_latencia` = sem confirmação dentro da janela (`t_entrada = NULL`).
   **Evidência:** comparação textual das duas seções da V1. Seção §3.2.2.
10. **[ATLAS] Bootstrap mensal como método — V1 §9.6 ("blocos por mês de entrada
    (MIN_MONTHS=12 mantido") e F5 §7.3.** **Correção:** mensal NÃO aprovado como
    definitivo; 10 métodos comparados (§4.2: mês, semana, dia, sessão 8h, 15 min, 1h,
    circulares, estacionário, subsampling, subamostra não-sobreposta + Wilson); escolha
    pelos critérios C1–C6 e pela cobertura demonstrada em simulações controladas (§4.4–
    §4.5). **Evidência:** com B=12 blocos os quantis 5%/95% são instáveis (piso prático
    B ≥ 30); piloto R=200: Wilson ingênuo cobre 37,5% para IC 90% nominal. Seção §4.2,
    §4.1.4.
11. **[ATLAS] Payout variável por payout médio / binomial agregado — V1 §9.6
    ("`p0 = p*` (taxa mínima do payout da célula)") lido com payout médio.**
    **Correção:** EV por retorno por operação `r_i ∈ {+q_i, −1, 0}` + bootstrap por blocos;
    binomial sobre payout médio proibido como critério; `p*` único só existe com `q` fixo
    por célula. **Evidência:** `EV_verdadeiro − EV_médio = Cov(p,q)` exatamente; exemplo
    de inversão de sinal — EV verdadeira −2,0%/aposta vs. +0,08% pelo payout médio
    (§4.6.3). Seção §4.6.
12. **[ATLAS] Sequência B6 após B5 com "≥ 1 mês de divergência" — V1 §10.**
    **Correção:** B6a (observação) começa em B4, em paralelo ao forward; B6b (validação
    prospectiva) após B5, com critérios C-OP1–C-OP9; B5 produz `APROVADO-EM-REFERÊNCIA`,
    só B6b produz `APROVADO-OPERACIONAL`. **Evidência:** (i) não há backfill de preço de
    corretora — a observação só existe no tempo em que acontece; (ii) 1 mês dá IC de
    Wilson de `f_flip` de 4,4%–14,8% (largura 10,4 pp) — a incerteza sobre o custo da
    divergência é maior que a margem de 2 pp; (iii) 1 mês é 1 bloco — não há bootstrap,
    não há IC, não há veredito. Seção §5.1–§5.6.
13. **Margem de 2 pp como margem total — V1 §4.1/§9.1.** **Correção:** 2 pp passa a ser
    margem **residual** dentro de `M_total = 2 pp + C_div + C_payout + C_lat`, com cada
    termo medido (limite superior do IC 95%). **Evidência:** `f_flip ≈ 0,318·σ_d/σ_15`;
    com `σ_d = 10 bps` e `σ_15 = 40 bps`, `f_flip ≈ 8,0%` e `C_div ≈ 4,0 pp` — o dobro
    da margem (recálculo do montador: 7,95% / 3,98 pp). Exemplo completo: `M_total =
    10,3 pp` → limiar operacional 65,9% a payout 80%. Seção §5.5.
14. **[ATLAS] EUR/USD como universo inicial — V1 §9.2.** **Correção:** segunda entrada com
    gate G-EUR (B0, sonda de 28 dias, critérios de passagem em §5.7 B0-7); universo
    inicial: BTC/ETH via Coinbase; nenhum dado EUR/USD de desenvolvimento antes de G-EUR
    passar. **Evidência:** decisão de escopo do Atlas (a); a reprovação do gate não
    bloqueia BTC/ETH (§6.1.2). Seção §5.7, §6.1.
15. **Correção indiscriminada dos 127 problemas — V1 §2.4 lida como lista de trabalho.**
    **Correção:** mapeamento por escopo — 111 em escopo (G1–G10), 16 fora de escopo
    (G11–G12), contagem conferida (65+46=111; 15+1=16; total 127). **Evidência:** tabela
    §6.2.3. Seção §6.2.
16. **Notação `p` ambígua em toda a V1 (Apêndice B, §9.1, §9.6).** **Correção:** notação
    fixa `p_cond` / `p_all` / `e` / `q` / `p*` em todo o documento (§0.4); regra de
    contrato — qualquer campo de taxa de acerto carrega sufixo `_cond` ou `_all`; o
    simulador registra `n_win`/`n_loss`/`n_tie`, nunca uma única "taxa de acerto".
    **Evidência:** os casos T-02/T-04/T-06/T-07 (§1.7) mostram que cada confusão entre as
    definições produz um veredito errado distinto. Seção §0.4, §1.7.
17. **`n/15` como `n_efetivo` — V1 N-26.** **Correção parcial (refinamento, não erro
    bruto):** no modelo base o valor exato é `n_efetivo ≈ n/11` (fator de inflação 10,99);
    `n/15` é a aproximação conservadora (1,36×) **dentro** do modelo base — e pode deixar
    de ser conservadora em mercado real (regimes, seleção, dependência além da expiração).
    **Evidência:** derivação analítica `(2/π)·arcsin((D−k)/D)` + Monte Carlo (§4.1.1–
    §4.1.3); soma `Σρ_k = 4,996` verificada pelo montador (Apêndice). Seção §4.1.
18. **Piso de 30 trades herdado do spot — V1 §9.5/§11 (F1) lido como piso de evidência.**
    **Correção:** 30 trades bastam para descritiva e teste de fumaça, nunca para aprovação
    estatística; com `n_efetivo = 30` só se detecta `p_cond ≈ 78%` vs `p* = 55,6%`
    (poder 6,2% para `p_cond = 58%`); 30 brutas sobrepostas têm `n_efetivo ≈ 2,7`.
    Piso binário proposto (triplo, §4.7.3): `n_efetivo ≥ 2.551` + `B ≥ 30` blocos +
    ≥ 12 meses. **Evidência:** cálculo de poder §4.7.1 (exato binomial 2.551; aproximação
    normal 2.543, recalculada pelo montador). Seção §4.7.
19. **"Sessão" usada sem definição — V1 §9.6 e propostas de bloco por sessão.**
    **Correção:** "sessão" não existe para cripto 24h; exige convenção pré-registrada
    congelada antes de qualquer uso (ex.: blocos de 8h 00–08/08–16/16–24 UTC); sem ela,
    "bloco por sessão" é rótulo vazio, não método. **Evidência:** definição por ausência —
    nenhum mercado define sessão para cripto 24/7. Seção §4.2.
20. **Definição truncada de `p*_ponderado` no rascunho 02, §2.4.1** ("`p*_ponderado =
    1 − EV_0`..."). **Correção do montador:** com payout variável não existe um único
    `p*`; o breakeven é a condição `Σ q_i·W_i > Σ (1−W_i)`; qualquer "p* ponderado" em
    relatório exige fórmula explícita e nunca é estatística de teste. **Evidência:**
    §2.4.5. Ver §13, DV-V2-06.

# (b) Decisões técnicas recomendadas

Lista numerada. Cada uma traz a alternativa considerada e o motivo da escolha/rejeição.
Decisões marcadas `[ATLAS]` seguem determinação do Atlas; as demais são propostas desta
V2 para decisão de Kauã/Atlas. Nenhuma decisão desta lista autoriza implementação — B0
continua não autorizada.

1. **[ATLAS] Novo gerador R1 binário (`strategies/r1_binary.py`) em vez de reutilizar
   `generate_random_entries()`.** Alternativa considerada: adaptar a função spot com flag
   de sobreposição. Rejeitada: a função é um gerador de empacotamento sem sobreposição por
   construção; "adaptá-la" é reescrevê-la — e reescrevê-la sem o contrato de §2.2
   preservaria o nome e perderia as invariantes (bloco, direção, payout). Escolha: módulo
   novo, spot intacto, reuso explícito no máximo de `r1_pvalue`. (§2.2)
2. **[ATLAS] R1 complementar ao teste de expectativa; aprovação exige os dois.**
   Alternativas: R1 como critério único (rejeitada — aprova prejuízo, exemplo B); EV
   como critério único (rejeitada — aprova regime, exemplo A). Escolha: conjunção —
   IC inferior da EV > 0 **e** R1 significativo após correção de família **e** estabilidade
   entre blocos/expirações. (§2.3)
3. **N do R1 NÃO congelado.** Alternativas: congelar 10.000 (rejeitada — piso corrigido
   0,0030 e SE de 32% perto do limiar; e o critério de piso (a) exige N ≥ 29.999 para
   α=0,01 e fator 30) ou 100.000 (rejeitada — custo não medido no modo canônico em M1;
   congelar antes da medição repete o erro da V1 §9.6). Escolha: medir (§2.5.2) e congelar
   o menor N que satisfaça piso + precisão + orçamento (§2.5.3). (§2.5)
4. **[ATLAS] Modelo de 4 preços com timestamps, em vez de 2 preços.** Alternativa: manter
   "referência vs corretora" como dois preços (rejeitada — com dois preços a divergência
   na entrada e na liquidação nem sequer é representável; o exemplo §3.1.4 mostra que a
   virada depende de `d_entrada + d_liq` separadamente). Escolha: P1/P2/P3/P4 com regras
   R-3.1.1–R-3.1.5. (§3.1)
5. **Modo-referência como colapso declarado (P2/P4 `NULL`), nunca como cópia de P1/P3.**
   Alternativa: preencher P2=P1 e P4=P3 por conveniência (rejeitada — fabrica dado de
   corretora que não existe e esconde o modo). Escolha: colapso declarado + rótulo
   obrigatório (§3.6.4). (§3.1.2, §3.6.1)
6. **Relógio de expiração a partir de `t_entrada`, não de `t_decisao`.** Alternativa:
   expiração fixa em `t_decisao + expiração` (rejeitada — encurtaria a vida da opção pelo
   atraso e misturaria latência com expiração). Escolha: `t_exp = t_entrada + expiração`,
   registrado explicitamente mesmo quando os instantes coincidem. (§3.2.4)
7. **Janela de entrada de 5 s como padrão congelado; decisão expirada vira AGUARDAR sem
   re-tentativa.** Alternativa: re-tentativa automática no candle seguinte (rejeitada —
   executaria fora da janela com preço antigo, sem registro). Escolha: 5 s (V1 regra 6),
   expiração da decisão com motivo `entrada_perdida_latencia` ou
   `latencia_acima_da_janela`, conforme o caso. (§3.2.2)
8. **Sensibilidade `t+1` obrigatória em toda avaliação a partir de B3, por decis de força
   do sinal.** Alternativa: sensibilidade global única (rejeitada — o atraso é
   adversamente selecionado e cresce com a força do sinal; a média global esconde isso).
   Escolha: base vs atrasado lado a lado, com IC, por decis de `p_calibrada`. (§3.2.3)
9. **Tie rule padrão `reembolso`, com sensibilidade obrigatória a `perda`.**
   Alternativa: assumir `reembolso` como fato (rejeitada — é hipótese até a camada 13;
   com `e = 5%` a diferença entre as regras é 5 pp, maior que a margem de 2 pp).
   Escolha: padrão `reembolso`, recálculo do veredito sob `perda`, `e` medido por
   (ativo × expiração × modo). (§3.4.1, R-PE-04)
10. **Modo de expiração padrão `rolante`, com sensibilidade boundary obrigatória a partir
    de B3.** Alternativa: adotar `boundary` como padrão (rejeitada — não é computável
    uniformemente sobre M1 histórico sem a regra real da corretora). Escolha: `rolante`
    como hipótese computável + sensibilidade boundary; decisão final pré-requisito de B6.
    (§3.4.6)
11. **Trade com campo obrigatório ausente = "sem avaliação", nunca excluído
    silenciosamente nem contado como vitória/derrota.** Alternativas: exclusão silenciosa
    (rejeitada — viés de seleção: os trades sem preço são os de gap/volatilidade/falha de
    feed) e contagem como derrota (rejeitada — pune a estratégia por falha de dado).
    Escolha: registro append-only com motivo; célula inteira "sem avaliação" se a fração
    exceder 5% (padrão inicial). (§3.5.3)
12. **Cenários de divergência obrigatórios: `div-zero` / 5 / 10 / 20 bps + `div-aleatoria`,
    mais cenário de viés sistemático e de arredondamento adverso à grade.** Alternativa:
    cenários fixos simétricos apenas (rejeitada — R-PE-01/R-PE-02/R-PE-07: divergência
    correlacionada com volatilidade, viés sistemático e grade de preços não aparecem em
    cenário simétrico de média zero). Escolha: conjunto mínimo + extensões por risco.
    (§3.6.2, §3.7)
13. **Nenhum método de bootstrap escolhido nesta V2; escolha pelo estudo de cobertura
    (§4.4) com critérios C1–C6 e tabela de decisão (§4.5).** Alternativas: manter o mês
    (rejeitada — B=12 abaixo do piso de 30 para quantis estáveis, C2), escolher a semana
    por preferência (rejeitada — C1 e C3 dependem de medição e simulação ainda não
    executadas). Escolha: contrato de decisão com planos B1–B3; se nenhum método passar,
    não se decide (default AGUARDAR). (§4.2–§4.5)
14. **[ATLAS] Payout variável por retorno por operação `r_i` + bootstrap por blocos;
    payout médio nunca método primário.** Alternativa: payout médio com checagem de
    homogeneidade (rejeitada como primário — o método por `r_i` custa o mesmo e não
    precisa da hipótese `Cov(p,q) = 0`; o payout médio sobrevive só como diagnóstico).
    Escolha: §4.6.1, com casos de teste §4.6.4. (§4.6)
15. **Piso binário triplo (proposto, não adotado): `n_efetivo` + blocos + calendário.**
    Alternativa: herdar o piso spot (30 trades / SAMP-1 piso 5) (rejeitada — 30 brutas
    sobrepostas têm `n_efetivo ≈ 2,7`, poder = alfa; o problema inverteu-se: excesso de
    `n` correlacionado, não falta de `n`). Escolha: `n_efetivo ≥ 2.551` (por célula) +
    `B ≥ 30` blocos + ≥ 12 meses distintos. (§4.7.3)
16. **[ATLAS] B6a começa em B4 (paralelo ao forward); B6b após B5, com C-OP1–C-OP9.**
    Alternativa: manter B6 só após B5 (rejeitada — desperdiça um ano de observação que não
    tem backfill; a validação prospectiva exigiria meses adicionais após os 12 de forward).
    Escolha: observação em paralelo, validação após o veredito de referência. (§5.1–§5.4)
17. **Margem operacional `M_total = 2 pp + C_div + C_payout + C_lat`, termos medidos
    (limite superior do IC 95%).** Alternativa: manter 2 pp como margem total (rejeitada
    — §5.5.3: só a divergência a `σ_d = 10 bps` custa ~4,0 pp) ou margem fixa maior sem
    medição (rejeitada — número arbitrário disfarçado). Escolha: fórmula com termos
    medidos; 2 pp como margem residual. (§5.5)
18. **Critérios C-OP1–C-OP9 como definição de "suficiente" (números de referência a fixar
    após B6a).** Alternativa: "≥ 1 mês de divergência" como critério (rejeitada — §5.6:
    um mês é diagnóstico, não prova). Escolha: volume (≥ 1.000 pontos), cobertura (≥ 6
    meses sobrepostos ao forward), EV operacional com IC, margem, estabilidade, latência,
    regras verificadas, método demonstrado, reprodutibilidade. (§5.4)
19. **[ATLAS] Gate G-EUR (sonda de 28 dias) e gate GB13 (observação sem ordem).**
    Alternativa: EUR/USD direto no universo (rejeitada — Atlas (a): segunda entrada só
    após provar estabilidade e qualidade do feed) e camada 13 sem gate (rejeitada — sem
    GB13 não há prova de que `enviar_ordem` não existe). Escolha: gates com critérios de
    passagem explícitos (§5.7 B0-7, B1-6). (§5.7)
20. **Fase 4 spot SUSPENSA, com a dívida dos 16 problemas registrada (§6.5).**
    Alternativa: retomar a Fase 4 em paralelo (rejeitada — o objetivo binário é a missão
    vigente; retomar dividiria o trabalho sem decisão de Kauã/Atlas) ou cancelar a Fase 4
    (rejeitada — nada é apagado; a retomada parte do ponto em que parou). Escolha:
    suspensa, não cancelada. (§6.5)

# (c) Questões que continuam sem resposta

Lista numerada. Cada uma traz o que falta para responder e em que fase se responde.

1. **Qual é a divergência real referência × corretora (`σ_d`, distribuição de `Δd`,
   correlação com volatilidade)?** Falta: observação da corretora via camada 13 (B6a).
   Responde-se em: B6a (diagnóstico) e B6b (validação). Até lá, só cenários hipotéticos.
2. **Qual é a regra real de liquidação da corretora (preço de liquidação, tie rule,
   faixa `δ`, atraso de liquidação, modo de expiração rolante vs boundary)?** Falta:
   documentação oficial da corretora ou observação em B6. Responde-se em: B6a/B6b. Até
   lá, parâmetros pré-registrados com sensibilidade obrigatória (§3.4).
3. **Qual é a frequência real de empates `e` por (ativo × expiração × modo)?** Falta: M1
   real de desenvolvimento (B0) e observação de corretora (B6a). Responde-se em: B0
   (referência) e B6a (corretora). Até lá, procedimento de medição §1.6 e limiar de
   materialidade 1% (limite superior do IC de Wilson).
4. **Qual é o payout real por ativo/horário (`q_p10`, `q_mediana`, variação intradiária)?**
   Falta: observação da camada 13. Responde-se em: B6a (medição) e B6b (números finais de
   C-OP). Até lá, payout de referência por (ativo, expiração) com faixa declarada.
5. **Qual método de bootstrap tem cobertura demonstrada (DV-6)?** Falta: estudo de
   cobertura §4.4 (R ≥ 1.000 por cenário e método, 9 cenários). Responde-se em: B3
   (método congelado). Até lá, nenhum método é decisório.
6. **Qual é a escala real de dependência (C1) nos dados M1 — regimes, persistência de
   sinal, clustering?** Falta: M1 real de desenvolvimento + correlograma por lag até 30
   dias. Responde-se em: B0/B3. Até lá, o fator 10,99 é piso teórico do modelo base, não
   medição de mercado.
7. **Qual é o N do R1 (DV-5) e qual modo (canônico vs Bernoulli)?** Falta: benchmark do
   gerador + liquidação (§2.5.2) e demonstração de equivalência do modo Bernoulli (se
   adotado). Responde-se em: B0 (benchmark) e B3 (congelamento). Até lá, N não congelado.
8. **Fator de correção de família: `m` vs `2m` (DV-8)?** Falta: decisão de Kauã/Atlas
   antes do congelamento. Responde-se em: B1/B3 (livro-razão binário). Afeta o critério
   de piso do N (§2.5.3a) e os vereditos.
9. **Pisos binários finais (DV-9) — `n_efetivo`, blocos, calendário, unilateral vs
   bicaudal?** Falta: decisão de Kauã/Atlas sobre a proposta tripla (§4.7.3) e sobre alfa
   unilateral vs bicaudal (2.551 vs ~3.240 independentes). Responde-se em: B3.
10. **O EUR/USD entra? (G-EUR)** Falta: sonda de 28 dias do feed Dukascopy.
    Responde-se em: B0. Reprovação não bloqueia BTC/ETH.
11. **Qual é a latência real (p50/p95) e o viés de seleção das decisões perdidas?**
    Falta: observação em B6a/B6b. Responde-se em: B6a (medição) e B6b (C-OP6, com teste
    de viés). Até lá, sensibilidade `t+1` como substituto declarado.
12. **Qual é o custo adverso real da latência (`C_lat`) e do payout (`C_payout`)?**
    Falta: sensibilidade `t+1` (B3) e payout observado (B6a). Responde-se em: B3
    (`C_lat` estimado) e B6a/B6b (valores finais de `M_total`). Até lá, `M_total` não tem
    número final.
13. **A expiração real é rolante ou em boundary? (DV-V2-02)** Falta: regra da corretora
    (B6) — a V1 recomenda as duas coisas em lugares diferentes. Responde-se em: B6
    (decisão final); sensibilidade boundary a partir de B3. Até lá, padrão `rolante`.
14. **O que é "sessão" para cripto 24h (convenção de bloco)?** Falta: convenção
    pré-registrada e congelada (ex.: blocos de 8h UTC). Responde-se em: B3, antes de
    qualquer uso do método (d). Até lá, o método por sessão não é testável.
15. **Textos das 14 erratas B5 e do critério B5 (DV-2)?** Falta: aprovação de Kauã/Atlas
    sobre os textos. Responde-se em: B0 (pré-requisito B0-2). Sem ela, o gate da fase A
    não passa.
16. **A permutação de blocos de sinais é necessária como teste de sensibilidade à rajada?**
    Falta: decisão de fase B, após o R1 binário existir — se a hipótese for que a rajada
    em si (não o instante) carrega a informação. Responde-se em: B3. Até lá, limitação
    conhecida registrada (§2.2.5).
17. **O modo Bernoulli do R1 é equivalente ao modo canônico?** Falta: demonstração de
    equivalência em ao menos 3 células distintas (mesmos dados, mesmos N, p-valores
    dentro da tolerância pré-registrada). Responde-se em: B0/B3. Até lá, só o modo
    canônico é R1 binário.
18. **Qual é o orçamento de tempo por célula para o R1 e para o bootstrap (custo em M1
    real)?** Falta: benchmark em B0 (gerador + liquidação; bootstrap por contagens
    agregadas). Responde-se em: B0. Até lá, a proposta é 5 min/célula (a confirmar).

# (d) Testes necessários para demonstrar cada decisão

Tabela decisão → teste → critério de passagem. Inclui os casos conceituais do empate
(T-01–T-10, §1.7), os 8 do R1 (§2.6) e os testes de cobertura do bootstrap (§4.4).

| Decisão | Teste | Critério de passagem |
|---|---|---|
| (b1) Novo gerador R1 binário | R1-1: contagem de sinais por bloco (§2.6.1) | Cada dia tem exatamente 20 apostas sorteadas; total 600; falha se qualquer dia divergir em ±1 |
| (b1) Novo gerador R1 binário | R1-2: sobreposição até 15 simultâneos (§2.6.2) | Gerador **não** levanta `ValueError` com 1.440 apostas/dia; ao menos uma réplica com ≥ 10 apostas abertas no mesmo minuto |
| (b1) Novo gerador R1 binário | R1-3: determinismo de seed (§2.6.3) | Mesma seed → réplicas idênticas bit a bit; seed diferente → réplicas diferentes |
| (b1) Novo gerador R1 binário | R1-4: estratégia aleatória tem p-valor ~uniforme (§2.6.4) | 200 repetições: KS `p > 0,05`; fração `p < 0,05` ≈ 5% (±2 pp) |
| (b1) Novo gerador R1 binário | R1-5: payout variável por operação (§2.6.5) | `EV_replica` = EV com payouts individuais (tol. 1e-9) e ≠ EV com `q̄ = 80%` |
| (b1) Novo gerador R1 binário | R1-6: direção preservada por bloco (§2.6.6) | Proporção CALL por bloco exatamente a observada (±0) |
| (b2) R1 complementar + teste de expectativa | R1-7: R1 não aplicável não quebra o experimento (§2.6.7) | `r1_status = "nao_aplicavel"` + motivo; experimento registrado com `r1_pvalue = NULL`; backtest/WF/bootstrap presentes |
| (b2) R1 complementar + teste de expectativa | R1-8: exemplos A/B reproduzidos (§2.6.8) | Caso A → teste (i) passa, R1 `p > 0,05`; caso B → teste (i) falha, R1 `p < 0,05` |
| (a1) Fórmula do empate | T-01 `e_zero_colapsa` (§1.7) | `EV = +4,40%`; `p_cond* = p_all* = 55,5556%`; APROVAR |
| (a1) Fórmula do empate | T-02 `e_pequeno_nao_muda_limiar` (§1.7) | `EV = +0,792%`; APROVAR; `p_all = 55,44%` |
| (a1) Fórmula do empate | T-03 `e_alto_ev_diluida_mas_positiva` (§1.7) | `EV = +3,52%` (não +4,40%); APROVAR |
| (a1) Fórmula do empate | T-04 `p_cond_acima_p_all_abaixo` (§1.7) | `p_all = 52,20% < 55,5556%` mas `EV = +3,96%`; APROVAR |
| (a1) Fórmula do empate | T-05 invariante `p_all < p_cond` (§1.7) | Nenhuma entrada válida com `p_all > p_cond` para `e > 0` |
| (a1) Fórmula do empate | T-06 `formula_v1_aprovaria_perdedora` (§1.7) | `EV = −2,66%`; REPROVAR (limiar da V1 aprovaria) — **teste de regressão do erro da V1** |
| (a1) Fórmula do empate | T-07 `limiar_sem_empate_reprovaria_vencedora` (§1.7) | `EV = +3,96%`; APROVAR embora `p_all = 52,20% < 55,5556%` |
| (a1) Fórmula do empate | T-08 `payout_baixo_e_alto` (§1.7) | q=70%: `EV = +1,90%`; q=90%: `EV = +13,30%`; ambos APROVAR |
| (a1) Fórmula do empate | T-09 `empate_total_e_um` (§1.7) | `EV = 0`; código recusa divisão por `(1−e)` e registra "sem trades decisivos" |
| (a1) Fórmula do empate | T-10 `nulo_binomial_correto` (§1.7) | p-valor `0,9512` com `p0 = 1/1,8`; `0,0310` com `p0 = 0,5` |
| (b3) N do R1 | Benchmark gerador + liquidação (§2.5.2.1) | `s/réplica` medido em Python puro e numpy vetorizado; extrapolação para N = 10k/30k/100k |
| (b3) N do R1 | Curva piso × N × correção (§2.5.2.3) | Tabela `p_mín` corrigido (`×2m` e `×m`) para N ∈ {1k, 10k, 30k, 100k, 300k} vs `α ∈ {0,01, 0,04}` |
| (b3) N do R1 | Estabilidade do p-valor (§2.5.2.4) | 3 células reais, N=10k vs N=100k com sementes aninhadas; nº de decisões que mudam reportado |
| (b13) Método de bootstrap | Estudo de cobertura (§4.4): 9 cenários S0–S8, R=1.000 (2.000 em S3), 10 métodos | Cobertura IC 90% em [87%, 93%] em todos os cenários S0–S6 e S8; falso positivo ≤ 7,5% em todos os nulos; "sem avaliação" ≤ 5% |
| (b13) Método de bootstrap | Piloto de cobertura (§4.3) | Wilson ingênuo destruído (cobertura ~37–42%); blocos de 6h e subamostra recuperam cobertura dentro do erro do piloto |
| (b13) Método de bootstrap | Teste de viés do estimador (§4.4.4.3) | `E[EV̂] − EV_verdadeiro ≈ 0`; viés ≠ 0 ⇒ auditar o gerador antes de trocar o método |
| (b14) Payout por operação | Payout-1: payout constante (§4.6.4.1) | Método por `r_i` reproduz o binomial com `p0 = p*` (a menos da correção de dependência) |
| (b14) Payout por operação | Payout-2: exemplo heterogêneo (§4.6.4.2) | EV ≈ −0,020 com IC excluindo 0 para o lado negativo; payout médio +0,0008 reportado como contraste |
| (b14) Payout por operação | Payout-3: payout correlacionado com `p_cond` (§4.6.4.3) | Método por `r_i` captura EV maior que o do payout médio |
| (b14) Payout por operação | Payout-4: um grupo domina (§4.6.4.4) | Degradação graciosa para payout constante; grupos com < 30 apostas = "sem poder" |
| (b14) Payout por operação | Payout-5: empates materiais (§4.6.4.5) | `r_i = 0` na média e no denominador; IC alarga-se corretamente |
| (b4–b12) Modelo de 4 preços | Preço-1: exemplo §3.1.4 reproduzido | `d_entrada = +5,0 bps`; `d_liq = +8,0 bps`; `d_total = 12,99 bps`; virada (12,99 > 12,0) |
| (b4–b12) Modelo de 4 preços | Preço-2: sensibilidade a regras de liquidação (§3.4.2) | Fração de trades cujo desfecho muda entre regras reportada; `ultimo_tick` simulado como close do candle seguinte quando material |
| (b4–b12) Modelo de 4 preços | Preço-3: sensibilidade boundary (§3.4.6) | Resultado em modo-boundary reportado ao lado do rolante a partir de B3, com diferença declarada |
| (b4–b12) Modelo de 4 preços | Preço-4: sensibilidade `t+1` (§3.2.3) | Base vs atrasado lado a lado, com IC, por decis de força do sinal |
| (b4–b12) Modelo de 4 preços | Preço-5: sensibilidade a payout −10/−20 pp (§3.4.4) | Veredito sob payout reduzido reportado; payout de breakeven da estratégia declarado |
| (b4–b12) Modelo de 4 preços | Preço-6: sensibilidade à tie rule (§3.7 R-PE-04) | Veredito recalculado sob `reembolso` e sob `perda` |
| (b4–b12) Modelo de 4 preços | Preço-7: distribuição da distância ao strike (§3.1.4) | Percentis p10/p25/p50 de `|P3 − P1|` em bps em todo relatório de backtest |
| (b4–b12) Modelo de 4 preços | Preço-8: contrato §3.5 — campo ausente | Trade registrado como "sem avaliação" com motivo; célula "sem avaliação" se fração > 5% |
| (b15) Piso triplo | Poder-1: detecção 58% vs 55,6% (§4.7.1) | 2.551 independentes (exato, unilateral); 28.038 brutas com sobreposição total |
| (b15) Piso triplo | Poder-2: 30 trades (§4.7.2) | `n_efetivo = 30` detecta só `p_cond ≈ 78%`; poder 6,2% para `p_cond = 58%` |
| (b16–b18) Sequência | Seq-1: B6a em paralelo (§5.2 B4-5) | Primeiro boletim diagnóstico publicado sem veredito; GB13 re-verificado |
| (b16–b18) Sequência | Seq-2: veredito rotulado (§5.7 B5-2) | Desfecho obrigatoriamente `APROVADO-EM-REFERÊNCIA (B5)` ou `REPROVADO-EM-REFERÊNCIA (B5)` |
| (b16–b18) Sequência | Seq-3: C-OP1–C-OP9 (§5.4.1) | Todos os 9 critérios cumpridos para `APROVADO-OPERACIONAL (B6b)` |
| (b19) Gates | Gate-1: G-EUR (§5.7 B0-7) | Completude ≥ 99,9%; maior gap ≤ 5 min; revisões < 0,1%; 28/28 downloads; zero mudança de esquema |
| (b19) Gates | Gate-2: GB13 (§5.7 B1-6) | `enviar_ordem`/`observar_resultado` não existem como código executável; tentativa levanta `NotImplementedError`; nenhum outro módulo importa `broker/` |
| (b7) Janela de 5 s | Lat-1: decisão expirada (§3.2.2) | Vira AGUARDAR com `entrada_perdida_latencia` ou `latencia_acima_da_janela`; sem re-tentativa automática |
| (b6) Relógio de expiração | Lat-2: `t_exp` registrado (§3.2.4) | `t_exp = t_entrada + expiração` explícito mesmo quando `t_entrada = t_decisao` |
| (a17) `n_efetivo` | Dep-1: correlação por lag (§4.1.2) | Monte Carlo reproduz `(2/π)·arcsin((D−k)/D)` até a 3ª casa decimal (lag 1 = 0,7663) |
| (a17) `n_efetivo` | Dep-2: inflação da variância (§4.1.3) | n=150 → 10,22 (previsto 10,65); n=1500 → 10,73 (previsto 10,96) |

# (e) Novos riscos encontrados

Lista com gravidade e mitigação. Inclui os 7 novos riscos do rascunho 03 (R-PE-01 a
R-PE-07, §3.7) e os que surgiram nos demais rascunhos. Gravidade: **Alta** = pode invalidar
um veredito ou produzir perda sistemática; **Média** = pode distorcer uma métrica ou
alongar o calendário; **Baixa** = custo de implementação ou de relatório.

| # | Risco | Gravidade | Mitigação |
|---|---|---|---|
| R-PE-01 | Divergência correlacionada com volatilidade — piora justo quando o trade está perto do strike; cenário de divergência constante subestima trades virados | Alta | `div-aleatoria` com correlação divergência × volatilidade (parâmetro pré-registrado, calibrar em B6); fração de virados por tercil de volatilidade; em B6, medir a correlação antes de qualquer reavaliação |
| R-PE-02 | Strike efetivo sistematicamente pior que a referência (viés de seleção adversa do feed OTC) — custo permanente por trade, invisível no modo-referência | Alta | Cenário de viés sistemático (`d_entrada` com média adversa fixa, ex.: +3 bps); em B6, medir `E[d_entrada]` por direção e ativo como primeira estatística; viés vira parâmetro do modelo (nova versão) |
| R-PE-03 | Atraso de entrada adversamente selecionado — o minuto de atraso é o minuto do movimento; estratégias de momentum são as mais punidas | Alta | Sensibilidade `t+1` obrigatória por decis de força do sinal (§3.2.3); janela de 5 s como proteção |
| R-PE-04 | Empates concentrados e tie rule como parâmetro que decide veredito — grade grossa da corretora multiplica `e`; com `e = 5%` a diferença entre `reembolso` e `perda` é 5 pp | Alta | `e` medido por (ativo × expiração × modo); sensibilidade obrigatória à tie rule; se `e > 1%`, critério com `e` explícito e `p_cond`/`p_all` declarados |
| R-PE-05 | Expiração em boundary vs rolante — horizonte real varia de 1 a 29 min conforme o minuto de entrada; toda a validação rolante pode medir o horizonte errado | Alta | Sensibilidade boundary obrigatória a partir de B3; decisão sobre o modo é pré-requisito de B6 |
| R-PE-06 | Sobreposição e dependência — 15 trades simultâneos partilham 14/15 do caminho; divergência persistente vira os 15 juntos (choque comum, não ruído por trade) | Alta | Cenários de divergência com persistência temporal (constante por bloco de minutos); bootstrap por blocos que respeitem a sobreposição; fração de virados por bloco de expiração |
| R-PE-07 | Arredondamento e grade de preços da corretora como divergência oculta — até meio incremento por trade, adverso por construção (ex.: 2,5 bps/trade em BTC a 100.000,00 com grade de 5,00) | Média | Grade da corretora como parâmetro do modelo de divergência (B6); cenário de arredondamento adverso à grade; proibição de arredondar antes do cálculo do desfecho (R-3.1.5) |
| R-V2-01 | IC ingênuo sobre `n` bruto — cobertura 37,5% para IC 90% nominal; qualquer aprovação sobre ele é falso positivo sistemático | Alta | Nenhum critério usa `n` bruto; IC dependência-ciente (bootstrap por blocos com cobertura demonstrada); `n_efetivo` ao lado de `n` em toda avaliação (§4.1.4) |
| R-V2-02 | Payout médio esconde prejuízo — erro = `Cov(p,q)`; exemplo: −2,0% verdadeiro vs +0,08% pelo payout médio | Alta | Método por `r_i` (§4.6.1); binomial sobre payout médio proibido como critério; sensibilidade payout −10/−20 pp |
| R-V2-03 | R1 spot reutilizado por engano em binárias — `ValueError` aborta o experimento sem registro (o backtest e o WF já calculados somem) | Alta | Gerador novo (§2.2); `r1_binary_eval()` nunca levanta exceção por inaplicabilidade (§2.4.7); teste R1-7 |
| R-V2-04 | Margem de 2 pp consumida pela divergência antes de qualquer outra coisa — `σ_d = 10 bps` custa ~4,0 pp sozinha | Alta | `M_total` com termos medidos (§5.5); veredito operacional só com `IC_inf(p_cond) > p* + M_total` |
| R-V2-05 | Um mês de divergência lido como prova — IC de `f_flip` de 4,4%–14,8% com 110 trades; 1 mês é 1 bloco (sem bootstrap, sem IC) | Alta | B6a como diagnóstico (§5.6); C-OP1 (≥ 1.000 pontos) e C-OP2 (≥ 6 meses) para B6b |
| R-V2-06 | Latência que seleciona a amostra — decisões perdidas nos minutos mais voláteis; veredito sobre os minutos calmos | Média | C-OP6: teste declarado de viés (decisões perdidas vs volatilidade realizada); fração de perdidas < 5% |
| R-V2-07 | Dependência além da expiração (regimes, seleção, clustering) torna `n/11` e `n/15` otimistas — o fator real não tem teto prévio | Alta | Medição da escala de dependência em B0/B3 (correlograma até 30 dias); cenários adversariais S4–S7 no estudo de cobertura; plano B3 se a escala exceder 1 mês |
| R-V2-08 | Método de bootstrap reprovado em todos os cenários — sem método de inferência válido, nenhum veredito é possível | Média | Planos B1–B3 (§4.5); default AGUARDAR; nunca decidir com o método reprovado |
| R-V2-09 | Custo computacional do estudo de cobertura e do R1 em M1 — R=1.000 × 9 cenários × 10 métodos × 10.000 resamples; R1 N=100k no modo canônico pode ser impraticável em Python puro | Média | Vetorização / contagens agregadas por bloco; medir antes de fixar R e N; reduzir `T` com registro da perda, nunca R silenciosamente |
| R-V2-10 | Reavaliação em modo-divergência contada como "correção" do veredito B5 — contaminaria o histórico e esconderia tentativas | Média | Reavaliação consome família (entra no `m`); veredito de referência nunca reescrito (append-only); registro como hipótese própria |
| R-V2-11 | "Sessão" sem definição usada como bloco — método não testável, rótulo vazio | Baixa | Convenção pré-registrada e congelada antes de qualquer uso (§4.2) |
| R-V2-12 | Kelly com `p_cond` pontual, sem fração e sem teto — dimensionamento de banca sem IC | Média | Kelly em espera até B2 + IC inferior + fração 1/4 + teto 2%; default stake fixo 1% (§6.1.1) |
| R-V2-13 | Atraso de liquidação da corretora como terceira divergência — preço se move entre `t_exp_ref` e `t_liq_broker`, fora da janela da opção | Média | Parâmetro `atraso_liq_ms` (§3.4.5); medição em B6; se sistemático, modelado como divergência |
| R-V2-14 | Revisão de candle no minuto de expiração — o close usado na liquidação pode ser revisado depois | Média | Detecção de revisão de candle por hash (G6); revisão no minuto de expiração tratada como evento registrado, não ignorada |

# (f) Diagrama e plano B0–B6 atualizados

## (f.1) Diagrama ASCII revisado (com B6a/B6b e o gate EUR/USD)

```
  FONTES DE REFERÊNCIA                          CORRETORA (isolada)
  ┌──────────────┐  ┌──────────────────┐       ┌────────────────────┐
  │ Coinbase M1  │  │ Dukascopy M1     │       │ feed / payout      │
  │ BTC, ETH     │  │ EUR/USD [GATE]   │       │ (só via camada 13) │
  │ [FICA]       │  │ G-EUR em B0      │       │ [GATE GB13 em B1]  │
  └──────┬───────┘  └────────┬─────────┘       └─────────┬──────────┘
         │                  │ [EM ESPERA]               │ observa
         ▼                  ▼ (só após G-EUR)           ▼
  ┌─────────────────────────────────┐          ┌────────────────────┐
  │ (1) COLETOR  binary/collector   │          │ (13) BROKER ADAPTER│
  │ lotes imutáveis + manifesto     │          │ payout_obs, P_broker│
  │ B3/FIIs [SAI] · Yahoo M1 [SAI]  │          │ enviar_ordem: NÃO  │
  └──────────────┬──────────────────┘          │ EXISTE (recusa)    │
                 │ V1–V9                       └─────────┬──────────┘
                 ▼                                        │ registro
  ┌─────────────────────────────────┐                     │ 4 preços
  │ (2) CANDLES binary/candles      │◄────────────────────┘ (ref/corretora
  │ série canônica M1 + M5/M15/1h   │   compara           × entrada/expir.)
  │ 1d como decisão [SAI]           │
  └──────────────┬──────────────────┘
                 │
                 ▼
  ┌─────────────────────────────────┐
  │ (3) REGIME + (4) FEATURES       │
  │ ctx-bin-v1 [NOVO estudo B3],    │
  │ feat-bin-v1                     │
  └──────────────┬──────────────────┘
                 │
                 ▼
  ┌─────────────────────────────────┐      ┌──────────────────────┐
  │ (5) ESTRATÉGIAS  binary/        │─────►│ (6) ESTIMADOR        │
  │ CALL / PUT / SEM_SINAL          │ sinal│ p_calibrada + IC     │
  │ spot TrendRSI/MACD [SAI]        │      │ [REFERÊNCIA] em B2   │
  └──────────────┬──────────────────┘      └──────────┬───────────┘
                 │                                      │
                 ▼                                      ▼
  ┌──────────────────────────────────────────────────────────────┐
  │ (7) DECISÃO  binary/decision                                  │
  │ IC_inf(p) > 1/(1+payout_obs) + M_total ?  [ALTERADO §5.5]      │
  │ + divergência/latência/risco/horário ok ?                     │
  │ ──► CALL / PUT / AGUARDAR(motivo)                             │
  └──────────────┬───────────────────────────────┬───────────────┘
                 │ decisão registrada            │ AGUARDAR
                 ▼                               ▼
  ┌──────────────────────────┐      ┌──────────────────────────┐
  │ (8) RISCO binary/risk    │      │ (11) MEMÓRIA             │
  │ [NOVO] stake + limites   │      │ binary_decisions (todas) │
  │ risk/ spot [SAI]         │      │ + binary_divergence      │
  └──────────────┬───────────┘      └──────────────────────────┘
                 │ autoriza + stake
                 ▼
  ┌─────────────────────────────────┐
  │ (9) SIMULADOR binary/simulator  │
  │ liquidação t+exp, tie rule,     │
  │ payout obs, modo-divergência    │
  │ [REFERÊNCIA] em B1–B5           │
  └──────────────┬──────────────────┘
                 │ trades binários (0/1, +q/−1)
                 ▼
  ┌─────────────────────────────────┐
  │ (10) VALIDAÇÃO binary/validation│
  │ bootstrap/R1/WF/Brier/calibração│
  │ + livro-razão binário (m)       │
  │ método de bootstrap [NOVO B3]   │
  └──────────────┬──────────────────┘
                 │
        ┌────────┴────────┐
        ▼                 ▼
  ┌──────────────┐  ┌──────────────┐
  │ (11) MEMÓRIA │  │ (12) MONITOR │
  │ append-only  │  │ boletins +   │
  │ + aprendizados│  │ alertas c/ IC│
  │ [REFERÊNCIA] │  │ + calibração │
  └──────┬───────┘  └──────────────┘
         │ aprendizados com IC
         ▼
  ┌─────────────────────────────────┐
  │ MOTOR DE APRENDIZADO (Nível 2)  │
  │ propõe hipóteses (nunca decide) │
  └─────────────────────────────────┘
         │ proposta ──► aprovação humana ──► (5) nova versão

  ──► B5: veredito APROVADO-EM-REFERÊNCIA (só habilita B6b)
  ──► B6a (desde B4, em paralelo): observação → diagnóstico
  ──► B6b (após B5): validação prospectiva → APROVADO/REPROVADO-OPERACIONAL
  ──► G-OP (fora de B0–B6): decisão humana; nenhuma autorização automática

  CAMINHO PROIBIDO (não existe seta): decisão ──► corretora.
  A única seta para a corretora sai da camada (13), que observa e recusa.
```

Diferenças em relação ao diagrama da V1 §5: (i) camada 13 com gate GB13 e função de
recusa explícita; (ii) Dukascopy/EUR/USD atrás do gate G-EUR; (iii) decisão com
`M_total` em vez de margem de 2 pp; (iv) setas B5 → B6b e B4 → B6a (paralelo) com os
veredictos rotulados; (v) G-OP fora de B0–B6; (vi) caminho proibido decisão → corretora
declarado no diagrama.

## (f.2) Tabela de fases revisada — o que cada fase prova e NÃO prova

| Fase | O que prova | O que NÃO prova | Desfecho |
|---|---|---|---|
| B0 — Fundação e dados | Base íntegra; M1 BTC/ETH coletável; escopo fechado; G-EUR decidido | Nada sobre vantagem, calibração ou corretora | Gate `verificar_preparacao_binarias.py` verde |
| B1 — Simulador e decisão | Contrato executável e auditável; sem lookahead; determinístico; sem caminho decisão → corretora; GB13 | Nada sobre vantagem, calibração ou robustez real (só a cenários) | Contratos congelados |
| B2 — Estimador calibrado | Calibração em desenvolvimento [REFERÊNCIA]; bloqueio sem calibração | Manutenção forward; sobrevivência a payout/divergência reais; cobertura do bootstrap | Estimador aprovado em dev |
| B3 — Desenvolvimento | Hipóteses avaliadas em dev [REFERÊNCIA], com IC e R1; método de bootstrap congelado; poder refeito | Nada fora da amostra; nada operacional | Candidato(s) para o forward |
| B4 — Forward | Pipeline forward vivo; rodadas congeladas; F0→F1; B6a rodando em paralelo | Nenhum veredito; nenhuma vantagem | Forward ativo + observação acumulando |
| B5 — Veredito [REFERÊNCIA] | Veredito de referência em 12 meses distintos de forward | Vantagem operacional; não autoriza execução | `APROVADO-EM-REFERÊNCIA` ou `REPROVADO-EM-REFERÊNCIA` |
| B6a — Observação (diagnóstico) | Magnitudes medidas (divergência, payout, latência, empates, densidade perto do strike) | Vantagem operacional; nenhum veredito | Boletim diagnóstico; números finais de C-OP fixados |
| B6b — Validação prospectiva [OPERACIONAL] | Vantagem que sobrevive às condições observadas, no escopo declarado (se C-OP1–C-OP9) | Execução ao vivo; dinheiro real; outra corretora; estabilidade futura | `APROVADO-OPERACIONAL` ou `REPROVADO-OPERACIONAL` |
| G-OP — Decisão humana | Nada técnico | Não é validação; não herda veredito como autorização | Próximo passo decidido por Kauã + Atlas |

**Calendário (limite duro, inalterado):** o primeiro veredito de referência só existe ~12
meses após o congelamento forward; o primeiro veredito operacional só existe depois dele,
com a observação já acumulada (não com meses adicionais, se B6a começou em B4).

---

# 13. Divergências registradas

Nenhuma discordância foi escondida. Esta seção lista cada divergência com os dois lados e
o que falta para decidir. Numeração própria da V2: DV-V2-01 a DV-V2-08. As divergências
herdadas da V1 (DV-1–DV-17) permanecem registradas na V1 §13; as abaixo são as que esta V2
acrescenta, resolve ou reabre — com referência cruzada onde aplicável.

## DV-V2-01 — Motivo `entrada_perdida_latencia` ausente do vocabulário fechado (interna à V1)

- **Lado A (V1 §4.2 regra 6):** decisão expirada vira AGUARDAR
  `entrada_perdida_latencia`.
- **Lado B (V1 §4.1, vocabulário fechado de motivos de AGUARDAR):** o motivo
  `entrada_perdida_latencia` não existe na lista; existe `latencia_acima_da_janela`.
- **Posição da V2:** os dois motivos passam a existir com significados distintos (§3.2.2):
  `latencia_acima_da_janela` = entrada confirmada fora da janela;
  `entrada_perdida_latencia` = sem confirmação dentro da janela. Não se apaga
  `latencia_acima_da_janela`.
- **Falta para decidir:** aprovação do Atlas sobre a inclusão (D-3.1). É decisão de
  vocabulário, não de evidência — não há dado que a resolva.

## DV-V2-02 — Expiração rolante vs boundaries de 15 min (interna à V1)

- **Lado A (V1 §4.2 regra 3):** expiração rolante — `t_exp = t_entrada + 15 min`.
- **Lado B (V1 N-04b, solução recomendada):** "expiração alinhada a boundaries de 15 min".
- **Posição da V2:** tensão registrada como divergência aberta. Padrão `rolante` (único
  computável uniformemente sobre M1 histórico); sensibilidade boundary obrigatória a partir
  de B3 (§3.4.6); a decisão final é pré-requisito de B6 (R-PE-05: o horizonte real varia
  de 1 a 29 min conforme o minuto de entrada se a corretora usar boundaries).
- **Falta para decidir:** a regra real da corretora (documentação ou observação em B6).
  Nenhum dado de referência resolve — só a corretora.

## DV-V2-03 — R1: diagnóstico N-07 vs prescrição §9.6 l. 1028 (interna à V1 — RESOLVIDA nesta V2)

- **Lado A (N-07, l. 242–248):** `generate_random_entries()` não suporta apostas
  sobrepostas; R1 binário novo, com sobreposição permitida; `run_experiment` deve registrar
  "R1 não aplicável + motivo" em vez de quebrar.
- **Lado B (§9.6, l. 1028):** "`generate_random_entries(n_rows, durations, seed)`
  reaproveitado com `durations` = expirações fixas".
- **Posição da V2:** o Lado A está certo e o Lado B está errado — demonstrado pela leitura
  do código (§2.1.2): a função sorteia sem sobreposição por construção e levanta
  `ValueError` quando a pegada excede `n_rows`; não existe parâmetro de sobreposição. A
  l. 1028 é substituída pela §2 desta V2. O Atlas concordou com a direção (problema 2 da
  revisão).
- **Falta para decidir:** nada sobre a contradição em si (resolvida). Permanecem em aberto
  o N (DV-5) e o modo canônico vs Bernoulli (§2.5).

## DV-V2-04 — Margem de 2 pp da V1 vs recálculo `M_total` do rascunho 05 (tensão entre V1 e rascunho 05 — RECONCILIADA)

- **Lado A (V1 §4.1/§9.1):** margem de 2 pp como parâmetro da regra de decisão
  (`IC_inf(p_cond) > p* + 2 pp`).
- **Lado B (rascunho 05, §5.5):** a margem operacional é `M_total = 2 pp + C_div +
  C_payout + C_lat`; com `σ_d = 10 bps` e `σ_15 = 40 bps`, só `C_div ≈ 4,0 pp` — o
  dobro da margem; exemplo completo `M_total = 10,3 pp`.
- **Posição da V2 (reconciliação, não escolha de um lado):** os 2 pp não são "errados" —
  são incompletos como margem operacional. Eles sobrevivem como **margem residual** dentro
  de `M_total`: os 2 pp são o que resta depois de descontar divergência, payout e
  latência. A V1 usava os 2 pp como margem total; a V2 os recoloca como resíduo. Nenhum
  número da V1 foi descartado — foi reclassificado. O recálculo foi verificado pelo
  montador (Apêndice): `f_flip = 7,95%`, `C_div = 3,98 pp`.
- **Falta para decidir:** os valores finais de `C_div`, `C_payout` e `C_lat` — medidos em
  B3 (latência) e B6a (divergência, payout), fixados por escrito antes de B6b.

## DV-V2-05 — `n/15` da V1 vs `n/11` do rascunho 04 (tensão entre V1 e rascunho 04 — RECONCILIADA, com ressalva)

- **Lado A (V1 N-26; rascunho 02, §2.4.1/§2.4.4):** `n_efetivo ≈ n/15`.
- **Lado B (rascunho 04, §4.1.3):** no modelo base (passeio aleatório, drift zero, 1
  aposta/min, D=15) o valor exato é `n_efetivo ≈ n/11` (fator de inflação 10,99);
  `n/15` é conservadora por 1,36× **dentro** desse modelo.
- **Posição da V2 (reconciliação):** os dois números coexistem com rótulos distintos —
  `n/11` é o valor do modelo base; `n/15` é a aproximação conservadora de trabalho. Em
  toda a V2, quando se lê `n/15` no rascunho 02, lê-se a aproximação conservadora. A soma
  `Σρ_k = 4,996` e o fator 10,99 foram verificados pelo montador (Apêndice).
- **Ressalva que impede o fechamento:** ambos os números valem só dentro do modelo base.
  Em mercado real (regimes, seleção, dependência além da expiração) os dois podem deixar
  de ser conservadores — o fator real deve ser medido (§4.4, §4.1.3). A divergência não
  está fechada até a medição em dados reais.

## DV-V2-06 — Definição truncada de `p*_ponderado` no rascunho 02, §2.4.1 (interna a um rascunho — CORRIGIDA pelo montador)

- **Lado A (rascunho 02, §2.4.1):** "`p*_ponderado = 1 − EV_0`... (definir: breakeven
  ponderado `p̄*` tal que `EV = 0` quando `p̂ = p̄*` sob a mistura observada de payouts —
  calculado e registrado, nunca usado como estatística de teste)" — definição incompleta
  (a fórmula está truncada no rascunho).
- **Lado B (rascunho 02, §2.4.5; rascunho 04, §4.6):** com payout variável não existe um
  único `p*`; o breakeven é a condição `Σ q_i·W_i > Σ (1−W_i)`; o teste é sobre EV por
  `r_i`.
- **Posição da V2:** o Lado B prevalece. A §2.4.1 desta V2 substitui a definição truncada:
  com payout variável não há `p*` único; qualquer "p* ponderado" em relatório exige
  fórmula explícita e nunca é estatística de teste.
- **Falta para decidir:** nada — correção editorial do montador, registrada aqui para
  auditoria. Se o Atlas preferir uma definição explícita de breakeven ponderado, ela deve
  ser proposta com fórmula completa.

## DV-V2-07 — Bootstrap mensal: mantido (F5 §7.3 / V1 §9.6) vs contestado (DV-6) — NÃO RESOLVIDA, remetida ao estudo

- **Lado A (V1 §9.6; F5):** blocos por mês de entrada, MIN_MONTHS=12 mantido — "M1 não
  acelera o calendário".
- **Lado B (DV-6; rascunho 04, §4.2):** com B=12 os quantis são instáveis (piso prático
  B ≥ 30); o mês não pode ser o método decisório único (C2).
- **Posição da V2:** nenhum dos lados vence por argumento — a resolução é empírica
  (§4.4–§4.5). O mês fica como um dos 10 métodos comparados, com os critérios C1–C6 e a
  tabela de decisão. Determinação do Atlas (4): mensal NÃO aprovado como definitivo.
- **Falta para decidir:** o estudo de cobertura (B3). Se nenhum método passar, os planos
  B1–B3 (§4.5) — incluindo adiar o veredito B5 para acumular 30 blocos mensais.

## DV-V2-08 — N do R1: 10.000 vs 100.000 vs reformulação (DV-5, V1 l. 1126) — NÃO RESOLVIDA, remetida à medição

- **Lado A:** N=10.000 (piso corrigido 0,0030 satisfaz α=0,01; custo menor).
- **Lado B:** N=100.000 (piso 0,00030; SE de 10% perto do limiar vs 32% em N=10k).
- **Lado C (reformulação):** simular taxa de acerto (Bernoulli) em vez de re-simular
  preços — ordens de magnitude mais barato, mas só legítimo com `p_nulo` medido e
  equivalência demonstrada.
- **Posição da V2:** nenhum N congelado (§2.5). O critério de decisão (§2.5.3: piso +
  precisão + orçamento) e o desenho da medição (§2.5.2) estão fixados; o número sai da
  medição. Ilustração (não decisão): pelo critério de piso, 10.000 seria insuficiente
  (N ≥ 29.999 para α=0,01 e fator 30).
- **Falta para decidir:** benchmark em B0 + decisão de Kauã/Atlas em B3.

## Outras divergências herdadas da V1 (citadas, não reabertas aqui)

- **DV-1–DV-17 (V1 §13):** permanecem como registradas na V1. As que esta V2 toca:
  DV-5 (N do R1 — §2.5, DV-V2-08), DV-6 (escala de blocos — §4, DV-V2-07), DV-8 (fator
  m vs 2m — em aberto, (c) item 8), DV-9 (piso SAMP-1 — §4.7.3, (c) item 9), DV-12
  (Yahoo M1 — fora, §6.1.1).
- **V1 §9.6 (bootstrap por célula com < 12 meses ou < 30 trades = "sem poder") vs §4.7.3
  desta V2 (piso triplo):** a V2 não revoga o "sem poder" da V1 — ela o estende: o piso
  de 30 trades continua valendo como piso descritivo (F1), e o piso de aprovação passa a
  ser o triplo. Não há contradição; há dois pisos para dois usos distintos.
- **V1 §10 B3 ("payout −10 pp") vs §3.4.4 desta V2 (payout −10 pp e −20 pp):** a V2
  acrescenta o segundo nível de sensibilidade; o nível da V1 é mantido como mínimo.

---

# Apêndice de verificação

## A.1 O que foi verificado e como (método + resultado)

Verificação independente do montador, por recálculo em Python (precisão dupla) e leitura
direta de código e da V1. Nenhum dado real de mercado foi usado; nenhum holdout foi
acessado.

### A.1.1 Derivação do empate (duas fórmulas)

- **Método:** derivação algébrica independente a partir dos três desfechos
  (vitória/derrota/reembolso), sem aceitar a V1 nem o Atlas por autoridade; recálculo
  numérico em Python de todos os valores das tabelas de §1.4.
- **Resultado:** confirmado. `EV = p_all·(1+q) − (1−e)` e `EV = (1−e)·[p_cond·(1+q) − 1]`
  são a mesma quantidade reescrita; os zeros são `p_all* = (1−e)/(1+q)` e
  `p_cond* = 1/(1+q)`. A V1 atribuiu a primeira fórmula à segunda definição — erro de
  rótulo confirmado.
- **Valores recalculados (q=0,80):** `p_all*` para e=0%/1%/5%/10%/20% =
  55,5556% / 55,0000% / 52,7778% / 50,0000% / 44,4444% — idênticos aos do rascunho 01.
  EVs: T-03 +3,52%; T-04 +3,96%; T-06 −2,66%; exemplo 58%/e=5% +4,18% — idênticos.
- **Kelly (rascunho 01, §1.4.3):** verificado numericamente pelo montador — maximização
  de `E[log(1+fX)]` com `X ∈ {+q, −1, 0}` dá `f* = 10,0%` para `p_cond = 60%`,
  payout 80%, para e=0, e=0,1 e e=0,2 (independente de `e`); crescimento por trade
  0,4032% (e=0) → 0,3629% (e=0,1) → 0,3226% (e=0,2) — confere com o rascunho 01.

### A.1.2 Tabela de payout da V1

- **Método:** `p* = 1/(1+q)` para q ∈ {0,60; 0,70; 0,75; 0,80; 0,85; 0,90; 0,95},
  comparado com V1 §9.1 / Apêndice B.
- **Resultado:** todos os 7 valores conferem (62,5000% / 58,8235% / 57,1429% / 55,5556% /
  54,0541% / 52,6316% / 51,2821%). Nenhum valor da tabela estava errado.

### A.1.3 Exemplo 53% @ 80%

- **Método:** EV por `0,53·1,8 − 1`; p-valor binomial unilateral exato por soma de
  `math.comb` (`P(X ≥ 530)`, n=1.000) para `p0 = 0,5` e `p0 = 1/1,8`.
- **Resultado:** EV = −0,0460 (−4,6%/aposta) — confere. p-valor com `p0 = 0,5`:
  **0,031012** — confere com a V1 (0,031). p-valor com `p0 = 1/1,8`: **0,951175** —
  confere com a V1 (0,95). O nulo errado fabrica significância; o nulo correto não.

### A.1.4 Comportamento real de `generate_random_entries()` no código

- **Método:** leitura direta de `strategies/r1.py` (l. 25–90) e `learning/lab.py`
  (l. 376–389); conferência das citações da V1 N-07 e do rascunho 02.
- **Resultado:** confirmado. `generate_random_entries(n_rows, durations, seed)`:
  pegada `footprint = d + 1` (l. 57); `ValueError("soma das durações excede o número de
  linhas")` se `Σ(d+1) > n_rows` (l. 58–59); sorteio sem sobreposição por composição
  aleatória uniforme (l. 60–81); dois trades podem se encostar, nunca dividem uma linha.
  Não existe parâmetro, flag ou caminho de código que permita sobreposição.
  `learning/lab.py:376-389`: `r1_eval()` chamado sem `try/except`; persistência só
  depois, numa única transação — o `ValueError` aborta `run_experiment` sem registrar
  nada (nem experimento, nem avaliação, nem trades; backtest e WF já calculados são
  descartados). `r1_pvalue` = `(1 + #{sim ≥ obs}) / (1 + N)` (`r1.py:84-90`).
  A assimetria com `bootstrap_eval()` (que captura `ValueError` e devolve `None`) foi
  confirmada por citação no rascunho 02 (`adapters.py:194-219`) — não re-verificada
  linha a linha pelo montador (ver A.2).
- **Exemplo aritmético:** 100 apostas de 15 linhas em 1.000 linhas → pegada
  `100 × 16 = 1.600 > 1.000` → `ValueError` — confere com N-07.

### A.1.5 Outros números-chave recalculados pelo montador

| Número | Afirmado em | Recalculado | Confere? |
|---|---|---|---|
| `Σρ_k` (D=15) = 4,996; fator de inflação 10,99 | §4.1.3 | 4,9955; 10,9911 | Sim |
| n independente 58% vs 55,6% (aprox. normal) = 2.543 | §4.7.1 | 2.543,1 | Sim |
| n_bruto = 2.551 × 10,99 ≈ 28.038 | §4.7.1 | 28.036 (≈ 28.038 por arredondamento do fator) | Sim |
| `f_flip` σ15=40, σd=10 → 8,0%; C_div → 4,0 pp | §5.5.2–5.5.3 | 7,95%; 3,98 pp | Sim (arredondamento) |
| `f_flip` σ15=40, σd=5 → 4,0% | §5.5.2 | 3,98% | Sim |
| `f_flip` σ15=30, σd=20 → 21,2% | §5.5.2 | 21,20% | Sim |
| Wilson 9/110 → 4,4%–14,8% | §5.6 | 4,36%–14,82% | Sim |
| Wilson 80/1000 → 6,5%–9,8% | §5.4.1 C-OP1 | 6,47%–9,85% | Sim |
| `C_payout` 80%→70% = 3,3 pp | §5.5.3 | 3,27 pp | Sim (arredondamento) |
| `M_total` exemplo = 10,3 pp; limiar 65,9% | §5.5.3 | 2 + 4,0 + 3,3 + 1,0 = 10,3; 55,6 + 10,3 = 65,9 | Sim |
| Exemplo §3.1.4: `d_total` = 12,99 bps; virada | §3.1.4 | `(100050/100000)·(100120/100040) − 1 = 12,99 bps` > 12,0 bps | Sim |

### A.1.6 Citações da V1 conferidas pelo montador

- V1 §9.1, l. 967 (fórmula do empate): citação exata confirmada por `grep`.
- V1 §9.1, l. ~953 (fórmula `EV = p·(1+q) − 1` e tabela de payout): confirmada.
- V1 §9.6, l. 1028 (R1 reaproveitado): confirmada por leitura direta do trecho.
- V1 §9.6 (bootstrap mensal, MIN_MONTHS=12; binomial com `p0 = p*`): confirmada.
- V1 §13 DV-5 (l. 1126, N do R1): citada pelo rascunho 02; não re-verificada linha a
  linha pelo montador (ver A.2).

## A.2 O que NÃO foi verificado

1. **Os scripts de suporte do rascunho 04 (`sim_dependencia.py`,
   `sim_cobertura_piloto.py`) não foram executados pelo montador.** Os números de Monte
   Carlo e do piloto (§4.1.2, §4.1.3, §4.3) são citados como reportados pelo especialista;
   o montador verificou apenas as fórmulas analíticas correspondentes (correlação
   `(2/π)·arcsin`, soma `Σρ_k`, fator 10,99, poder normal 2.543) e os intervalos de
   Wilson. A re-execução dos scripts é teste de B0, não desta montagem.
2. **A derivação de Kelly do rascunho 01 foi verificada numericamente** (A.1.1), mas a
   derivação analítica passo a passo (`f* = EV/[q·(1−e)]`) não foi re-derivada
   simbolicamente pelo montador — a verificação numérica cobre o resultado, não cada passo
   algébrico.
3. **`learning/adapters.py` (l. 141–219) não foi relido linha a linha pelo montador.**
   As afirmações sobre `r1_eval()`, `_simulated_trade_return` e `bootstrap_eval()` seguem
   a leitura do rascunho 02; o montador verificou diretamente apenas `strategies/r1.py`
   e `learning/lab.py:376-389`.
4. **Os valores de N-31 (custo do bootstrap), B2 §3.4 (220 s/rodada) e DV-5 (l. 1126)**
   são citados pelos rascunhos a partir da V1 e de documentos da Fase 4; não foram
   re-verificados contra as fontes primárias nesta montagem.
5. **Nenhum número que depende de dados reais foi verificado** — porque não existem dados
   M1 no ORION: `σ_15`, `σ_d`, `e`, payout real por ativo/horário, latência real e escala
   real de dependência são todos desconhecidos e só serão medidos em B0/B3/B6a.
6. **A contagem dos 127 problemas por grupo (§6.2.3) não foi recontada item a item pelo
   montador** — a soma aritmética dos grupos (111 + 16 = 127) confere; a atribuição de
   cada identificador C/N a cada grupo segue o rascunho 05.
7. **A fórmula `f_flip ≈ 0,318·σ_d/σ_15` (§5.5.2) foi verificada apenas nos três pontos
   numéricos citados** (40/10, 40/5, 30/20); a derivação (`φ(0)·E|Δd|/σ_15` com
   `E|Δd| = 0,798·σ_d`) não foi re-derivada pelo montador.

---

# Declaração final

**Nada foi implementado. Nada foi commitado. O holdout (`storage/history_4y/`) não foi
acessado. A V1 (`docs/PROPOSTA_ORION_OPCOES_BINARIAS.md`) foi preservada — nenhuma linha
dela foi editada. Nenhum código, banco, configuração, teste ou documento existente foi
alterado. O único arquivo produzido por este trabalho é este documento,
`docs/PROPOSTA_ORION_OPCOES_BINARIAS_V2.md` (rascunho, não commitado), montado a partir
dos cinco rascunhos de especialistas em `/tmp/v2/` e da V1 como referência.**

**Status:** rascunho para revisão do Atlas. Direção do novo ORION aprovada; especificação
NÃO aprovada; B0 NÃO autorizada. Nenhuma correção, decisão ou teste deste documento entra
em vigor sem a aprovação de Kauã/Atlas — e, quando entrar, entrará por nova versão
congelada, nunca por edição silenciosa deste rascunho.

*Fim da V2 (rascunho do montador, 09/12/2026).*
