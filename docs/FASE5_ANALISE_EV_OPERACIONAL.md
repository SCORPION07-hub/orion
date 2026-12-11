# Fase 5 — Análise pontual: EV operacional líquido como critério principal

**Data:** 11/12/2026 · **Pedido:** Atlas/Kauã, antes de qualquer coleta ·
**Estado:** análise; **não altera o pré-registro**. Qualquer adoção exige nova
versão registrada de `docs/FASE5_PRE_REGISTRO.md` antes de qualquer execução.
Nenhuma coleta, forward ou teste histórico foi executado para esta análise.
Holdout intocado.

**Simulações:** `docs/fase5_analise/sim_cobertura_ev.py` (seed 20261211),
saídas `cobertura.csv`, `poder_ev.csv`, logs `sim_log.txt`/`sim_log_ev.txt`.
Comandos:

```
python3 docs/fase5_analise/sim_cobertura_ev.py --reps-cob 1000 --reps-ev 4000
python3 docs/fase5_analise/sim_cobertura_ev.py --reps-cob 0 --reps-ev 4000
```

(a segunda execução regenera `poder_ev.csv` com as variantes de Jeffreys;
`cobertura.csv` é da primeira.)

## Veredito em uma página

**Recomendação: adotar a retirada do veto `C_div_op ≤ 3 pp` — e, pelo mesmo
motivo, do veto `M_total ≤ 6 pp` que o contém — substituindo-os pelo C-OP3
reformulado abaixo, com método de intervalo validado por simulação.** Sem
isso, a Fase 5 está desenhada para terminar inconclusiva por construção:
no teto de 78 sessões o veto passa com probabilidade ≈ 0 em todos os
cenários simulados, inclusive com divergência verdadeira zero.

Mas a troca **não** transforma inconclusão provável em aprovação provável.
Com o método recomendado, no teto de coleta:

- falso positivo sob EV_op = 0: **1,9–3,8%** (abaixo do alfa nominal de 5%;
  conservador, não liberal);
- poder com EV_op verdadeiro de **+4,4%**: **37–55%** de concluir positivo;
- poder com EV_op de **+2%**: **14–16%**;
- o desfecho modal continua sendo **inconclusivo** em todos os cenários.

Ou seja: a proposta do Atlas é estatisticamente correta — ela para de
exigir provar um intermediário impossível e passa a testar a pergunta
econômica com a incerteza integralmente no intervalo —, mas quem aprovar a
mudança deve aprovar sabendo que, mesmo com vantagem grande (+4,4%), a
probabilidade de a Fase 5 *demonstrá-la* operacionalmente no teto atual é
da ordem de uma moeda, não de 80%. O poder de 80% do desenho vale para a
Etapa B em preço de referência; a incerteza da Etapa C consome boa parte
dele. Isso é propriedade da amostra executável em coleta manual, não
defeito do método.

Três achados que sustentam a recomendação:

1. **O bootstrap por sessões, sozinho, é inválido para a fração adversa**
   nestes tamanhos: cobertura do limite superior unilateral de 95% entre
   **19% e 74%** (nominal 95%), porque com zero eventos adversos — 26–81%
   das amostras simuladas — o limite colapsa para 0. BCa não corrige
   (mesma cobertura). O mesmo defeito contamina o IC do EV_op do §9.1
   atual, que reamostra sessões/operações: com zero viradas adversas
   observadas, a incerteza de divergência some do intervalo. **O §9.1
   precisa ser corrigido independentemente da decisão sobre o veto.**
2. **Clopper-Pearson com n_eff plug-in (§4.7) e a posterior hierárquica
   beta-binomial têm cobertura ≥ 98%** em toda a grade (ICC 0–0,5,
   p_adv 0,5–3%, n bruto ~30/47/99): são conservadores, não exatos — o
   Atlas tem razão de que substituir n por n_eff não produz exatidão; o
   que a simulação mostra é que, com os pisos de ρ do §4.7 e clusters
   pequenos (m* ≈ 1,3), o erro é para o lado seguro. O preço é largura:
   limite médio de 9,1 pp (CP) e 8,3 pp (posterior) para p_adv = 1% com
   n ≈ 47 — é essa largura honesta que torna o veto de 3 pp inalcançável
   e que deve entrar no EV_op em vez de ser comparada a um limiar fixo.
3. **A informação está nas observações pareadas exibidas, não nas ~47
   operações.** Estimar todo o custo de divergência só das operações
   executadas (abordagem b) dá poder de 3–15% a EV +4,4%. Usar a
   divergência exibida das ~900 observações pareadas para a maior parte
   do custo e as operações só para o resíduo exibido→efetivo (abordagem
   b2, que é a estrutura do §4.4/§9.1) eleva o poder para 37–55% com
   falso positivo controlado. A decomposição é, portanto, parte
   obrigatória do método — não um refinamento opcional.

## 1. Estimando e abordagens comparadas

**Estimando.** Para um sinal primário elegível (ETH, reversão
Bollinger+RSI, expiração 15 min), seja `p_ref` a probabilidade de ganho em
preço de referência, `c` o custo líquido de divergência em probabilidade
(fração adversa menos favorável de viradas de desfecho entre referência e
corretora, incluindo latência realizada e discrepância exibido→efetivo) e
`q` o payout efetivo. O EV operacional por operação (stake = 1, empate
devolve stake) é, ignorando a massa de empates na álgebra e tratando-a na
construção pseudo-efetiva,

```
EV_op = (p_ref − c) · (1 + q) − 1.
```

A pergunta da Fase 5 é se o limite inferior do intervalo de EV_op supera
0. Note que `c` entra multiplicado por `(1+q) ≈ 1,8`: 1 pp de custo de
divergência custa ≈ 1,8 pp de EV. É por isso que a incerteza de `c` com
amostra pequena domina o intervalo.

### (a) EV direto só das operações demo executadas

Estimando: média dos payoffs realizados nas ~47 operações. Incerteza:
variância do payoff binário (≈ 0,80) sobre n ≈ 47 ⇒ SE ≈ 13 pp de EV.
Simulação: falso positivo 5,4–6,1% (correto), poder a EV +4,4% de
10–11%, a +2% de 7–8%. **Inútil como teste**; serve como sanidade
descritiva e reconciliação, nunca como critério. Pressuposto adicional
ruim: as operações executadas em sessão são uma subamostra por horário da
distribuição de sinais 24/7.

### (b) EV de referência ajustado pelo custo estimado nas operações

`p_ref` da Etapa B (n_eff = 2.551 ⇒ SE(p_ref) ≈ 0,98 pp, SE de EV ≈
1,77 pp) menos `c` estimado só das operações executadas, com posterior
hierárquica beta-binomial para a fração adversa (grade sobre p e ICC ρ,
priors uniformes ou de Jeffreys) e Beta para a favorável, propagando as
duas fontes por Monte Carlo sem dupla contagem (Etapas B e C são amostras
independentes; latência realizada está dentro de `c`, não somada de novo).
Problema: SE(c) com n ≈ 47 e p_adv de 1–3% é 1,5–2,5 pp ⇒ 2,6–4,5 pp de
EV, maior que o próprio efeito-alvo. Poder a +4,4%: 3–15% (prior
uniforme) ou 15–27% (Jeffreys, com falso positivo de até 6,6% num
cenário — levemente liberal). **Correto, mas fraco demais.**

### (b2) Decomposição exibida + resíduo efetivo (recomendada)

`c = c_disp + c_x`, onde `c_disp` é o custo de virada da divergência
**exibida**, estimado das ~900 observações pareadas ponderadas pela
distribuição de direção/volatilidade dos sinais (estrutura do §4.4), e
`c_x` é o resíduo exibido→efetivo estimado das operações executadas.
Na simulação: 70% do custo em `c_disp` com n_eff declarado de 300
observações pareadas efetivas (900 brutas com agrupamento por sessão) e
30% em `c_x` com posterior hierárquica de Jeffreys sobre as operações.
Esses dois números (70/30 e n_eff = 300) são **hipóteses de desenho
declaradas**, não medições: a sensibilidade a eles está na §3 e o método
final estima a decomposição dos próprios dados, sem fixar 70/30.

Resultado (limite inferior unilateral de 95%, percentil 5 das tiragens):

| EV_op verdadeiro | Falso positivo / poder (b2, Jeffreys) | Inconclusivo |
|---:|---:|---:|
| 0 | 1,9–3,8% | ~92–96% |
| +2% | 14–16% | ~83–85% |
| +4,4% | 37–55% | ~45–63% |

(faixas sobre c ∈ {0,1,2,3} pp e ICC ∈ {0,1; 0,3}; detalhe em
`poder_ev.csv`, colunas `b2j_pos_uni`/`b2j_neg`.)

### (c) Desenho atual: veto de 3 pp + EV por bootstrap (§9.1)

Probabilidade de passar no veto no teto: **0,0% em todos os 24 cenários**
(4.000 réplicas cada), incluindo c verdadeiro = 0 — porque o piso exato
com n_eff ≈ 43 já é ≈ 6,7 pp. E o IC do EV_op por bootstrap de sessões
tem o defeito de cobertura do achado 1. O desenho atual combina um veto
impossível com um intervalo otimista: o pior dos dois. **Deve ser
substituído de qualquer forma.**

### Nota sobre unilateral vs bilateral

O §9.2 atual exige limite inferior do **IC95 bilateral** (percentil 2,5%)
> 0, o que é um teste unilateral com alfa efetivo de 2,5% — mais estrito
que o alfa de 0,05 declarado e que as fronteiras sequenciais da Etapa B.
Na simulação, isso derruba o poder da abordagem (b) de 3–15% para
0–5%. A recomendação abaixo usa **limite inferior unilateral de 95%**
(percentil 5), coerente com o alfa fechado pelo Atlas. Se o Atlas preferir
manter o bilateral, deve fazê-lo sabendo que está escolhendo alfa 0,025
para o critério operacional e aceitando o poder correspondente.

## 2. Cobertura sob agrupamento por sessão

Modelo: S sessões, operações/sessão ~ Poisson(0,6), probabilidade adversa
por sessão beta-binomial com ICC ρ ∈ {0; 0,1; 0,3; 0,5}, p_adv ∈
{0,5; 1; 2; 3}%, S ∈ {50; 78; 165} (n bruto esperado ≈ 30/47/99),
1.000 réplicas por célula (erro Monte Carlo da cobertura ≈ 0,7 pp).
Cobertura do limite superior unilateral nominal de 95% para p_adv:

| Método | Cobertura (toda a grade) | Limite médio, p=1%, S=78, ICC 0,3 | Com zero eventos |
|---|---:|---:|---|
| Bootstrap por sessões (percentil) | **12–89%** | 2,8 pp | limite = 0 |
| Bootstrap BCa | **12–89%** | 3,7 pp | limite = 0 |
| CP com n_eff plug-in (§4.7) | 99,9–100% | 9,1 pp | piso exato ≈ 6,7 pp |
| Posterior hierárquica beta-binomial | 98,3–100% | 8,3 pp | ≈ 6,6 pp (prior uniforme) |

Conclusões:

- **Bootstrap percentil/BCa está reprovado** para frações adversas raras
  nestes tamanhos, com ou sem agrupamento: a falha dominante não é o
  cluster, é o zero eventos (26–81% das amostras a S=78). Nenhum número
  de réplicas corrige.
- **CP plug-in e posterior hierárquica são conservadores** (cobertura
  acima do nominal em toda a grade, inclusive ICC = 0,5). Respondendo ao
  segundo problema do Atlas: sim, CP com n_eff não é exato sob cluster —
  mas, com m* ≈ 1,3 e os pisos de ρ do §4.7, o desvio é sistematicamente
  para o lado seguro nestes cenários. A posterior hierárquica tem a
  vantagem de integrar ρ em vez de plugá-lo e de produzir tiragens que
  propagam direto para o EV_op; é o método recomendado para o resíduo
  efetivo. Com prior de Jeffreys ela é menos conservadora e o falso
  positivo do critério completo ficou em 1,9–3,8% (abaixo de 5%): aceitável
  e declarado. A variante só-operações com Jeffreys atingiu 6,6% num
  cenário e por isso **não** é recomendada isolada.
- A largura honesta (≈ 8–9 pp de limite superior para p_adv = 1% com
  n ≈ 47) é a informação real da amostra. O veto comparava essa largura
  com 3 pp e concluía "inconclusivo" sempre; o EV_op a carrega no
  intervalo e conclui positivo só quando a vantagem de referência é
  grande o bastante para pagá-la. É a mesma incerteza, usada
  corretamente.

## 3. Poder e precisão realistas no teto

Além da tabela da §1(b2), três sensibilidades importam:

- **Se a divergência exibida capturar menos do custo** (ex.: 50/50 em vez
  de 70/30, ou n_eff das pareadas de 150 em vez de 300), o poder a
  +4,4% cai em direção ao da abordagem (b) (15–27%). A fração capturada
  só será conhecida com os dados da Etapa C; o pré-registro novo deve
  declarar que o poder realizado depende dela, sem prometer os 37–55%.
- **Payout:** a simulação fixa q = 0,80. Na execução, q entra por tiragens
  do payout oferecido ajustado pelo haircut (amostra das pareadas, grande)
  e o portão q_p10_adj ≥ 0,75 permanece. Payout efetivo menor reduz o EV
  e o poder; isso é custo real, não defeito do método.
- **Etapa B não é o gargalo:** sozinha, ela tem poder de 80% a EV_ref
  +4,4% e 30% a +2% (unilateral). É a incerteza de `c` que consome o
  poder operacional. Aumentar sessões da Etapa C ajudaria pouco via
  operações (SE cai com √n sobre ~47), mas ajudaria via observações
  pareadas exibidas — se um dia houver decisão de estender coleta, é
  nelas que o retorno está. Dentro do teto aprovado, não há extensão.

**Frase honesta para a decisão:** retirar o veto troca "inconclusivo com
probabilidade ~100%" por "positivo com probabilidade 37–55% se a vantagem
operacional for grande (+4,4%), 14–16% se for +2%, e falso positivo
≤ ~4%". Não troca por "provavelmente aprovado".

## 4. O que o veto protegia — e o que cobre sem ele

O limite de 3 pp protegia contra quatro coisas:

1. **Divergência grande de verdade.** Se c fosse, digamos, 5 pp, o veto
   bloquearia mesmo com EV_ref alto. Sem veto, o EV_op líquido já
   subtrai esses 5 pp (≈ 9 pp de EV): só passa se a vantagem de
   referência pagar o custo medido com margem para a incerteza. A
   proteção econômica permanece; o que sai é a exigência de o custo ser
   pequeno *em si*, mesmo quando a operação continua lucrativa depois
   dele. **Resíduo:** como salvaguarda assimétrica, recomenda-se manter
   o bloqueio por *medição* — se o limite **inferior** unilateral de 95%
   de C_div_op superar 3 pp (divergência provadamente acima do limiar,
   não apenas imprecisa), oportunidade verdadeira não pode ser declarada.
   Esse bloqueio é alcançável exatamente quando deve disparar e não
   exige precisão impossível no caso bom.
2. **Mudança de regime da divergência** (demo calma, live agressiva;
   payout/divergência piores fora das sessões observadas). Nenhum dos
   dois desenhos protege contra isso — o veto também só media a demo no
   período coletado. A proteção real é o significado fechado do veredito
   ("condições demo medidas", sem autorizar dinheiro real), que permanece,
   mais C_div_op publicado com seu intervalo para leitura do Atlas.
3. **Cauda adversa rara** (viradas concentradas em volatilidade extrema,
   recusas, cortes de payout em eventos). Parcialmente coberta por:
   estratificação por tercil de volatilidade na construção de c_disp,
   portão q_p10, frequências de recusa/corte reportadas, robustez por
   tercil/mês (§9.2 item 7) e C-OP4/M_total publicados como sensibilidade.
   **Resíduo explícito:** um evento de cauda não amostrado em 78 sessões
   não aparece em nenhum dos desenhos; o veredito continua sendo sobre o
   período e as condições medidas.
4. **Erro de modelo na tradução referência→corretora.** A decomposição
   exibida+resíduo e a publicação de C_div_disp, C_div_eff, f_flip e α
   mantêm o erro visível. O veto não detectava erro de modelo; só
   exigia precisão de um número possivelmente mal modelado.

Condições para a retirada ser segura (todas no texto substituto):
C_div_op e M_total continuam calculados e publicados com intervalos
honestos; bloqueio por medição (item 1) mantido; pisos de estimabilidade
(≥ 900 pareadas, ≥ 50 sessões, ≥ 30 operações válidas — abaixo disso
C-OP3 não é estimável e o veredito máximo é "sem evidência"); C-OP3
avaliado **uma única vez**, com B e C fechadas (sem olhares interinos no
EV_op, para não gastar alfa fora do desenho sequencial da Etapa B);
inconclusão no teto aceita e reportada como tal.

## 5. Recomendação fechada e texto substituto

**Adotar** a retirada dos vetos `C_div_op ≤ 3 pp` e `M_total ≤ 6 pp`
(este último contém `U_final` de C_div_op e bloquearia pelo mesmo motivo:
2 pp + ≈6,7 pp + termos positivos > 6 pp mesmo com divergência zero),
mantendo ambos calculados e publicados, com o C-OP3 reformulado abaixo
como critério operacional principal e C-OP4 como sensibilidade. A mudança
só vale como **nova versão registrada do pré-registro, aprovada por
Atlas/Kauã antes de qualquer execução**; esta análise não a aplica.

### Texto exato proposto para a nova versão (substitui trechos indicados)

> **§4.4 (critério):** C_div_op, C_div_disp, C_div_eff, f_flip e α são
> calculados e publicados com intervalos pelo método do §5.3/§4.7.
> C_div_op **não é veto por precisão**: nenhum limite superior fixo de
> C_div_op é exigido para declarar oportunidade. Permanece o bloqueio
> por medição: se o limite **inferior** unilateral de 95% de C_div_op
> superar 3 pp, oportunidade verdadeira não pode ser declarada nesta
> fase (divergência provadamente acima do limiar), sem que isso, sozinho,
> refute a hipótese.
>
> **§4.5:** M_total continua calculado e publicado como sensibilidade
> (C-OP4), sem critério de aprovação associado.
>
> **§4.7:** o critério de precisão e o piso `n_eff ≥ 99` deixam de ser
> condição de aprovação e passam a ser o método de intervalo publicado
> de C_div_op (U_final = max(U_bootstrap, U_piso)) e a referência de
> precisão reportada. Inconclusão por imprecisão de C_div_op, isolada,
> não encerra a Etapa C como inconclusiva se os pisos de estimabilidade
> do §9.1 forem cumpridos; a incerteza entra no IC do EV_op.
>
> **§9.1 (estimador C-OP3):** EV_op é estimado por decomposição, com
> B = 20.000 tiragens e seed registrada:
> `EV_op = (p_ref − c_disp − c_x) · (1 + q) − 1`, onde (i) p_ref vem do
> bootstrap em blocos móveis de 7 dias dos sinais primários do forward;
> (ii) c_disp é o custo líquido de virada da divergência exibida,
> estimado das observações pareadas ponderadas por direção/tercil de
> volatilidade dos sinais, com incerteza por bootstrap estratificado de
> sessões acrescido de camada paramétrica Beta de Jeffreys sobre a
> fração adversa efetiva das pareadas (para não colapsar com zero
> viradas); (iii) c_x é o resíduo exibido→efetivo, com posterior
> hierárquica beta-binomial (grade sobre p_adv e ICC ρ, prior de
> Jeffreys em p_adv, uniforme em ρ) sobre as operações executadas, e
> Beta de Jeffreys para a fração favorável; (iv) q vem das tiragens do
> payout oferecido nas pareadas, ajustado pelo haircut realizado.
> Latência realizada está dentro de c_x e não é somada de novo; o
> estresse t+1 permanece exclusivo do C-OP4. **Pisos de estimabilidade:**
> ≥ 900 observações pareadas válidas, ≥ 50 sessões e ≥ 30 operações ETH
> válidas reconciliadas; abaixo de qualquer piso, C-OP3 não é estimável
> e vale o teto de veredito do §9.3. C-OP3 é avaliado uma única vez,
> após o fechamento das Etapas B e C.
>
> **§9.2 item 2:** eficácia operacional C-OP3: **limite inferior
> unilateral de 95%** (percentil 5 das tiragens) do EV_op > 0.
> **Item 4** passa a ser: divergência publicada sem veto de precisão,
> com bloqueio por medição conforme §4.4; M_total publicado como
> sensibilidade. Os demais itens (eficácia em referência, calibração
> ECE ≤ 0,03, q_p10_adj ≥ 0,75, qualidade/protocolo, robustez)
> permanecem inalterados.
>
> **Desfechos:** positivo somente com todos os critérios do §9.2;
> refutado se o limite superior unilateral de 95% do EV_op for < 0 (ou
> demais critérios de refutação vigentes); todo o resto — incluindo IC
> do EV_op cruzando zero no teto de coleta — é **sem evidência
> suficiente**, sem prorrogação de coleta para "tentar de novo" dentro
> da Fase 5.

### O que esta análise não afirma

- Não afirma que a divergência real seja pequena, que c_disp capture 70%
  do custo, ou que o n_eff das pareadas seja 300: são hipóteses de
  desenho para dimensionar poder, a serem substituídas pelas medições.
- Não valida o método para outros ativos, expirações ou frequências de
  sinal; a cobertura demonstrada vale para a grade simulada.
- Não resolve demo ≠ live, cauda não amostrada nem mudança de regime:
  o veredito continua restrito às condições demo medidas.
- Não autoriza coleta, forward, Etapa C ou dinheiro real. A Etapa C
  segue bloqueada até esclarecimento formal da Olymp Trade, e a adoção
  desta recomendação exige nova versão registrada do pré-registro
  aprovada antes de qualquer execução.
