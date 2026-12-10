# V2.2 §4 — Estudo ampliado de R1 e validação (Especialista 3)

*Rascunho — documento de trabalho, não especificação. Nenhum método é
declarado aprovado aqui. B0 continua NÃO AUTORIZADA. HEAD 104bc33.
Ambiente: Python 3.12.3, numpy 2.5.5, `~/workspace/orion/.venv/bin/python`.
Seed mestra 7 (mesma da V2.1). Nenhum dado real de mercado (séries
sintéticas). Nenhuma implementação no sistema, nenhum acesso ao holdout
(`storage/history_4y/`).*

*Fontes executadas: `docs/v2.2/scripts/sim_r1_ampliado.py` (log
`docs/v2.2/logs/sim_r1_ampliado.log`; CSVs
`docs/v2.2/results/sim_r1_ampliado.csv`, `sim_r1_ampliado_pvalues.csv`,
`sim_r1_ampliado_pareado.csv`) e
`docs/v2.2/scripts/sim_cobertura_ampliado.py` (log
`docs/v2.2/logs/sim_cobertura_ampliado.log`; CSVs
`docs/v2.2/results/sim_cobertura_ampliado.csv`,
`sim_cobertura_ampliado_detalhe.csv`,
`sim_cobertura_ampliado_analitico.csv`).*

## 4.1 O que a V2.1 deixou pendente (e o que este estudo faz)

A V2.1 §3.7 listou o que faltava antes de congelar o R1: (i) repetir com
`R_ds ≥ 500` e `N_rep ≥ 1.000`; (ii) cenário de regime longo (5 dias,
S7); (iii) cenário com seleção de apostas (sinal AR(1) com limiar);
(iv) equivalência (b) vs (c') em células reais; (v) custo computacional.
Este estudo executa (i), (ii) e (iii), mais o tratamento do payout por
instante no método circular (variante nunca executada na V2.1) e a
comparação pareada (b) vs (c'). Não executa (iv) — exige dados de
desenvolvimento, fora do escopo documental — nem (v) em produção (os
scripts são material de análise, não código de produção; o custo é
reportado como tempo de simulação, não como benchmark do motor).

**Re-verificação da V2.1 (executada, não aceite).** Antes de ampliar,
os dois scripts da V2.1 foram re-executados a partir de cópias em
`/tmp` (sem tocar nos originais) e reproduziram os CSVs
**byte-idênticos** (`sim_r1_nulos.csv`, `sim_r1_nulos_detalhe.csv`,
`sim_cobertura_piloto.csv`, `sim_cobertura_piloto_detalhe.csv`; logs
`docs/v2.2/logs/recheck_v21_sim_r1_nulos.log` e
`recheck_v21_sim_cobertura_piloto.log`). Os números da V2.1 usados
como base estão, portanto, verificados por re-execução.

## 4.2 Desenho do estudo ampliado (pré-registrado neste rascunho)

### 4.2.1 Métodos (6)

Estatística em todos: EV por aposta em stakes; p-valor
`(1 + #{EV_rep ≥ EV_obs})/(1 + N_rep)`, unilateral superior.

| Código | Método | Payout da réplica |
|---|---|---|
| (a) | Uniforme com reposição por bloco-dia + shuffle (dir, q) intra-dia | embaralhado (V2 §2.2.4) — **controle negativo** |
| (a') | Uniforme com reposição por bloco-dia + dir embaralhada intra-dia | **do instante sorteado** `q(entry*)` |
| (b) | **Deslocamento circular** (primário candidato) | **do instante sorteado** `q(entry*)` |
| (b') | Deslocamento circular + payout **viajando com o sinal** | do instante **original** `q(entry)` — variante errada, para isolar o efeito do payout no circular |
| (c) | Permutação de blocos-dia + shuffle de q intra-dia (origem) | embaralhado |
| (c') | Permutação de blocos-dia (sensibilidade) | **do instante sorteado** `q(entry*)` |

O fatorial método × payout está agora completo para os três geradores:
cada gerador tem uma variante shuffle e uma variante instante — na V2.1,
(b') não existia (o §3.5 assumiu, sem executar, que herdaria o viés do
shuffle; aqui isso é testado).

### 4.2.2 Cenários nulos (5)

Todos com estratégia sem habilidade por construção (sinais independentes
dos retornos futuros). Expiração `D = 15 min` em todos.

| Cenário | Série / sinais | O que testa |
|---|---|---|
| S-N1 (V2.1) | 10 dias M1; passeio aleatório drift 0; CALL sempre em rajadas Markov (0,6/0,03); q=0,80 fixo; EV_verd=−0,10 | nulo puro |
| S-N2 (V2.1) | 10 dias; σ_t Markov 2 estados (0,5/2,0; 1 dia/6 h); sinais mais frequentes na tempestade + rajadas; q=0,80 | clustering de volatilidade |
| S-N3 (V2.1) | 10 dias; drift Markov 6 h (+0,20/−0,20/0); q por episódio (1,00/0,60/0,80); Cov(p,q)≠0 | payout embaralhado |
| **S-N4 (novo)** | **60 dias M1; drift Markov ±0,20/0 com duração média 5 DIAS (7.200 min); q por regime (1,00/0,60/0,80); sinais em rajadas como S-N1; CALL sempre** | **regime longo: (c) destrói o alinhamento sinal→regime do dia e a dependência ENTRE dias; (b) preserva a sequência** |
| **S-N5 (novo — seleção)** | **10 dias; score x_t AR(1), φ=0,95, x_0 ~ N(0, 1/(1−φ²)), σ_est=3,194; sinal emitido no minuto t se \|x_t\| > L = 1,5·σ_est = 4,79; direção CALL se x_t>0, PUT se x_t<0; sem rajada adicional (a persistência do AR(1) gera as rajadas); preço passeio aleatório drift 0 INDEPENDENTE de x_t; q=0,80 fixo** | **seleção de sinais por limiar — procedimento definido explicitamente aqui (frequência, direção e filtros estão na definição; sem procedimento definido não haveria estudo)** |

S-N5 realizado (dataset 0): n=1.699 sinais, fração CALL 0,450,
excursão média acima do limiar 3,95 min, 430 excursões/10 dias.
Frequência e direção são, portanto, propriedades emergentes do
procedimento (limiar + AR(1)), não parâmetros livres — e é assim que
devem ser reportadas em qualquer repetição.

### 4.2.3 Réplicas, sementes e precisão

- `R_ds = 500` datasets por cenário (EP da FP a 5%: 0,97 pp; IC 95% de
  Wilson para 25/500: [3,4%; 7,3%]).
- `N_rep = 1.000` réplicas de R1 por dataset (granulação do p-valor
  0,001; erro Monte Carlo do p-valor a p=0,05: 0,69 pp).
- Seeds: mestra 7; dataset `d` do cenário `s` (ordem S-N1..S-N5):
  `seed = 7 + 1.000·s + d`. Os datasets 0–99 de S-N1/S-N2/S-N3 usam as
  mesmas seeds e o mesmo consumo de RNG que a V2.1 (geradores copiados
  *verbatim*) — são os mesmos datasets; os 400 restantes são novos.
  A RNG das réplicas difere da V2.1 (geração vetorizada em blocos),
  pelo que a FP nos primeiros 100 datasets deve ser próxima da V2.1,
  não idêntica.
- Critério de aceitação por método/cenário (V2.1 §4.4, preservado):
  **limite superior do IC 95% (Wilson) da FP ≤ 7,5%**, mais KS de
  uniformidade dos p-valores (crit. 1,36/√R_ds = 0,061 a R_ds=500).
  O critério é aplicado por cenário — FP ≈ 0 num cenário com EV longe
  de zero não conta como evidência (V2.1 §4, D12).
- Comparação (b) vs (c'): pareada nos mesmos datasets — diferença de FP
  com IC 95% de Wald para proporções pareadas + McNemar exato
  (bilateral) sobre os pares discordantes.

### 4.2.4 Otimização (numérica, não metodológica)

A EV das réplicas é calculada em blocos vetorizados (matrizes
`N_rep × n`) a partir de arrays de vitória pré-computados por instante
(`Wc[t]`, `Wp[t]`; empate = derrota para CALL e para PUT). Os métodos
são os mesmos da V2.1, apenas gerados em lote. Verificação de sanidade
no script (`check_lote_vs_laco`): a média das réplicas (c') num dataset
S-N3 fica a < 0,08 da EV observada, como exige um nulo justo.

## 4.3 Resultados — taxa de falso positivo e uniformidade

Fonte: `docs/v2.2/results/sim_r1_ampliado.csv` (p-valores por dataset
em `sim_r1_ampliado_pvalues.csv`). `R_ds=500`, `N_rep=1.000`,
alfa nominal 5%, KS crit. 0,061. "PASSA/FALHA" = limite superior do
IC 95% (Wilson) da FP ≤ 7,5% — ver a ressalva de potência na §4.8:
a R_ds=500, um método com FP verdadeira 5% passa neste gate em apenas
55% dos estudos.

| Cenário | Método | FP | k/500 | Wilson 95% | Gate | p médio | KS D |
|---|---|---:|---:|---|---:|---:|---:|
| S-N1 | (a) shuffle | **0,138** | 69 | [0,111; 0,171] | FALHA | 0,527 | **0,147** |
| S-N1 | (a') instante | **0,142** | 71 | [0,114; 0,175] | FALHA | 0,527 | **0,144** |
| S-N1 | **(b) circular + inst.** | **0,036** | 18 | [0,023; 0,056] | PASSA | 0,524 | 0,043 |
| S-N1 | (b') circular + travel | 0,036 | 18 | [0,023; 0,056] | PASSA | 0,525 | 0,052 |
| S-N1 | (c) blocos + shuffle | 0,042 | 21 | [0,028; 0,063] | PASSA | 0,527 | 0,058 |
| S-N1 | **(c') blocos + inst.** | **0,038** | 19 | [0,024; 0,059] | PASSA | 0,526 | 0,053 |
| S-N2 | (a) shuffle | **0,128** | 64 | [0,102; 0,160] | FALHA | 0,495 | **0,119** |
| S-N2 | (a') instante | **0,126** | 63 | [0,100; 0,158] | FALHA | 0,494 | **0,123** |
| S-N2 | **(b)** | **0,038** | 19 | [0,024; 0,059] | PASSA | 0,506 | 0,031 |
| S-N2 | (b') | 0,036 | 18 | [0,023; 0,056] | PASSA | 0,508 | 0,027 |
| S-N2 | (c) | 0,036 | 18 | [0,023; 0,056] | PASSA | 0,511 | 0,042 |
| S-N2 | **(c')** | **0,034** | 17 | [0,021; 0,054] | PASSA | 0,511 | 0,046 |
| S-N3 | (a) shuffle | **0,288** | 144 | [0,250; 0,329] | FALHA | 0,324 | **0,322** |
| S-N3 | (a') instante | **0,154** | 77 | [0,125; 0,188] | FALHA | 0,489 | **0,127** |
| S-N3 | **(b)** | **0,044** | 22 | [0,029; 0,066] | PASSA | 0,501 | 0,028 |
| S-N3 | (b') travel | **0,148** | 74 | [0,120; 0,182] | FALHA | 0,301 | **0,305** |
| S-N3 | (c) shuffle | **0,164** | 82 | [0,134; 0,199] | FALHA | 0,294 | **0,321** |
| S-N3 | **(c')** | **0,046** | 23 | [0,031; 0,068] | PASSA | 0,503 | 0,046 |
| S-N4 | (a) shuffle | **0,196** | 98 | [0,164; 0,233] | FALHA | 0,438 | **0,174** |
| S-N4 | (a') instante | **0,164** | 82 | [0,134; 0,199] | FALHA | 0,487 | **0,126** |
| S-N4 | **(b)** | **0,052** | 26 | [0,036; 0,075] | FALHA* | 0,487 | 0,041 |
| S-N4 | (b') travel | **0,410** | 205 | [0,368; 0,454] | FALHA | 0,140 | **0,578** |
| S-N4 | (c) shuffle | **0,520** | 260 | [0,476; 0,563] | FALHA | 0,125 | **0,599** |
| S-N4 | **(c')** | **0,050** | 25 | [0,034; 0,073] | PASSA | 0,488 | 0,036 |
| S-N5 | (a) shuffle | **0,220** | 110 | [0,186; 0,258] | FALHA | 0,517 | **0,211** |
| S-N5 | (a') instante | **0,220** | 110 | [0,186; 0,258] | FALHA | 0,517 | **0,211** |
| S-N5 | **(b)** | **0,046** | 23 | [0,031; 0,068] | PASSA | 0,508 | 0,035 |
| S-N5 | (b') | 0,048 | 24 | [0,032; 0,070] | PASSA | 0,506 | 0,036 |
| S-N5 | (c) | 0,042 | 21 | [0,028; 0,063] | PASSA | 0,505 | 0,040 |
| S-N5 | **(c')** | **0,044** | 22 | [0,029; 0,066] | PASSA | 0,506 | 0,041 |

\* S-N4 (b): o "FALHA" é um artefacto de fio de navalha — k=26 contra
k_max=25 do gate (limite superior 0,0751 vs teto 0,0750). Um dataset
a mais ou a menos inverte o veredicto; a comparação pareada (§4.4)
mostra que (b) e (c') são indistinguíveis em S-N4. Ver §4.8.

**Leitura:**

0. **Sanidade dos cenários.** As médias de EV observada por cenário
   são S-N1 −0,105, S-N2 −0,102, S-N3 −0,067, S-N4 −0,066 e S-N5
   −0,101 — próximas das EV verdadeiras (−0,10; −0,10; −0,065; —;
   −0,10), com n médio de sinais 1.006 / 1.555 / 1.003 / 6.033 /
   1.920. Os cenários medem o que dizem medir.

1. **(a) é condenado em todos os cenários, com R_ds=500.**
   FP 0,126–0,288 (2,5×–5,8× o nominal), KS rejeita a uniformidade em
   todos os cenários. A V2.1 (R_ds=100: 0,13–0,17 no nulo puro) é
   confirmada e alargada: sob seleção (S-N5) a FP chega a 0,220.
2. **(b) e (c') são justos nos cinco cenários.** FP pontual 0,034–0,052
   (todas compatíveis com 5%), p médio 0,488–0,527, KS nunca rejeita.
   A selecção por limiar AR(1) não quebra nenhum dos dois (S-N5:
   0,046 e 0,044) — e o p-médio volta a ~0,50 a R_ds=500, resolvendo
   o artefacto do smoke test (limitação 6 da §4.9).
3. **O regime longo (S-N4) NÃO quebrou (c').** Era o teste que a V2.1
   §3.6 marcava como o que podia condenar a permutação de blocos-dia:
   FP 0,050, KS 0,036 — indistinguível do nominal. A explicação
   quantitativa está na §4.6: (c) destrói de facto a correlação
   entre dias, mas só na fracção mínima de rajadas que cruzam a
   meia-noite; a variância nula é dominada pela estrutura intra-dia,
   que (c) preserva. Ressalva: o cenário stressa regimes de *preço*
   de 5 dias, não regimes de *taxa de sinais* de vários dias — esse
   segundo stress continua por executar (§4.8).
4. **Os dois vieses são independentes e cada um, sozinho, basta para
   falhar.** (a') tem o payout correcto mas destrói as rajadas → FP
   0,126–0,164. (b') e (c)-shuffle preservam as rajadas mas quebram
   `Cov(p,q)` → FP 0,148–0,520. Só (b) e (c') — as duas correcções
   juntas — passam. Em S-N5, (a) e (a') coincidem exactamente
   (FP 0,220, k=110) porque q é constante — o shuffle de payout é
   um no-op quando não há variação de payout, como deve ser.

## 4.4 Comparação pareada (b) vs (c')

Mesmos datasets; diferença FP(b) − FP(c') com IC 95% de Wald para
proporções pareadas + McNemar exacto bilateral.

| Cenário | FP (b) | FP (c') | Diferença | IC 95% | McNemar p | Discordantes (b/c') |
|---|---:|---:|---:|---|---:|---:|
| S-N1 | 0,036 | 0,038 | −0,002 | [−0,018; +0,014] | 1,000 | 8 / 9 |
| S-N2 | 0,038 | 0,034 | +0,004 | [−0,008; +0,016] | 0,754 | 6 / 4 |
| S-N3 | 0,044 | 0,046 | −0,002 | [−0,015; +0,011] | 1,000 | 5 / 6 |
| S-N4 | 0,052 | 0,050 | +0,002 | [−0,007; +0,011] | 1,000 | 3 / 2 |
| S-N5 | 0,046 | 0,044 | +0,002 | [−0,013; +0,017] | 1,000 | 8 / 7 |

**Nenhuma diferença é distinguível de zero em nenhum cenário.**
Os ICs pareados (±1,1–1,6 pp) são mais apertados que os ICs
independentes, porque os métodos partilham os datasets — e mesmo
assim incluem zero com folga. (b) e (c') são empiricamente
equivalentes como geradores de nulo nestes cinco cenários. Isto
resolve a questão deixada pela V2.1 ("insuficiente para distinguir
(b) de (c)"): com R_ds=500, a resposta é que **não há diferença a
distinguir** — pelo menos até ~1,5 pp.

## 4.5 O payout por instante: fatorial completo

A V2.1 §3.5 afirmou, sem executar, que a variante "payout viaja com
o sinal" no circular herdaria o viés do shuffle. Executado aqui
((b') vs (b)):

| Cenário | (b) instante | (b') travel | (c) shuffle | (c') instante |
|---|---:|---:|---:|---:|
| S-N1 (q fixo) | 0,036 | 0,036 | 0,042 | 0,038 |
| S-N2 (q fixo) | 0,038 | 0,036 | 0,036 | 0,034 |
| S-N3 (Cov≠0, 6 h) | **0,044** | **0,148** | **0,164** | **0,046** |
| S-N4 (Cov≠0, 5 dias) | **0,052** | **0,410** | **0,520** | **0,050** |
| S-N5 (q fixo) | 0,046 | 0,048 | 0,042 | 0,044 |

Com q fixo, todas as variantes de payout coincidem (como devem — não
há `Cov(p,q)` para quebrar). Com `Cov(p,q)≠0`, o payout que viaja com
a aposta (shuffle ou travel) **desloca o centro da distribuição nula
para baixo**: a réplica mantém o q alto dos regimes de alta mas
re-sorteia o acerto (~50%), por isso a EV observada — que beneficia
da covariância — parece significativa com frequência demais (p médio
0,30 em S-N3 e 0,13–0,14 em S-N4). O efeito cresce com a duração do
regime: 0,148–0,164 em S-N3 (6 h) contra 0,410–0,520 em S-N4
(5 dias) — porque, com regimes longos, o q é quase constante dentro
do dia e o shuffle intra-dia degenera em "q viaja com o sinal"
((c)-shuffle ≡ (b') em S-N4, a menos da aleatorização das entradas).
**Hipótese da V2.1 §3.5 confirmada por execução.** Consequência
prática, inalterada: **em nenhum método o payout pode viajar com a
aposta original** — o R1 precisa da série `q(t)` por instante elegível,
e sem ela fica restrito a células de payout aproximadamente constante.

## 4.6 Preservação estrutural (diagnóstico)

Dataset 0 de cada cenário, 20 réplicas por método (ac1 = autocorrelação
lag-1 do indicador de sinal; max. simultâneos = máximo de apostas
abertas numa janela de 15 min):

| Cenário | | obs | (a) | (b) | (c) |
|---|---|---:|---:|---:|---:|
| S-N2 (n=1.058) | ac1 | 0,585 | 0,033 | 0,585 | 0,585 |
| | max. simult. | 14 | 8,4 | 14,0 | 14,0 |
| | sd contagem/dia | 73,5 | 73,5 | 68,5–71,4 | 73,5 |
| S-N4 (n=5.994) | ac1 | 0,575 | 0,001 | 0,575 | 0,574 |
| | max. simult. | 15 | 7,0 | 15,0 | 15,0 |
| | sd contagem/dia | 17,9 | 17,9 | 18,0–18,1 | 17,9 |
| S-N5 (n=1.699) | ac1 | 0,713 | 0,007 | 0,713 | 0,713 |
| | max. simult. | 15 | 7,7 | 15,0 | 15,0 |
| | sd contagem/dia | 49,9 | 49,9 | 38,0–42,1 | 49,9 |

**Correlação nas fronteiras de dia** (pares 23:59→00:00), agregada
sobre 50 datasets, 1 réplica por método/dataset — com 9 fronteiras
por dataset de 10 dias, 1 só dataset não tem potência (a correlação
dava `nan` por falta de variação; agregando há 450 pares em 10 dias
e 2.950 em 60 dias):

| Cenário | obs | (a) | (b) | (c) |
|---|---:|---:|---:|---:|
| S-N2 | +0,606 | +0,03 / +0,04 | +0,55 / +0,66 | +0,00 / +0,09 |
| S-N4 | +0,480 | +0,01 / −0,02 | +0,58 / +0,52 | +0,00 / +0,01 |
| S-N5 | +0,727 | +0,04 / −0,01 | +0,77 / +0,72 | +0,09 / +0,04 |

(Os dois valores por método são as variantes de payout, que partilham
as entradas.) **(b) preserva a correlação de fronteira em expectativa;
(c) destrói-a (~0); (a) destrói toda a autocorrelação.** Isto confirma
a tabela de preservação da V2.1 §3.6 com números — e explica por que
(c) passa apesar do defeito: a correlação de fronteira é real
(+0,48 a +0,73), mas representa uma fracção mínima dos pares
adjacentes (~1/96 em 10 dias); destruí-la não altera a variância nula
o suficiente para inflacionar a FP nestes cenários.

## 4.7 Cobertura dos intervalos de confiança — investigação da divergência 0,888/0,908 vs 0,855

### 4.7.1 Corrigir o pareamento antes de investigar

A V2 §4.3 regista BB dia = **0,855** no Cenário A (BM puro, R=200,
30 dias, IC 90% de p_cond, largura 0,0256 em p) e 0,860 no Cenário B
(drift por regime). A V2.1 obteve BB dia **S0 = 0,908** e **S3 = 0,888**
(R=500). O número "0,888" da tarefa é o S3 da V2.1 — **não há número S3
na V2 para comparar**. O par correto é **S0 0,908 vs 0,855** (Cenário A);
S3 0,888 vs Cenário B 0,860 é apenas aproximado (cenários diferentes:
S3 tem EV=0 com drift constante; o Cenário B tem drift por regime com
p marginal 0,5). Esta secção investiga ambos os pares, com o S0 como
principal.

Nota de correção à V2.1 §4.3.2: a diferença de 5,3 pp foi ali descrita
como "~4 erros padrão do R=500 (1,34 pp) e ~2,5 do piloto (2,1 pp)".
Essa leitura compara a diferença com cada EP isoladamente; o correto é
o **EP combinado** √(1,34² + 2,49²) = 2,83 pp — 5,3 pp são **1,89 EP
combinados**, não 4. A divergência era, portanto, menos decisiva do que
a V2.1 afirmou. Os cálculos exactos estão em
`sim_cobertura_ampliado_analitico.csv` (H1d: teste de duas proporções
454/500 vs 171/200, z=2,05, p bilateral=0,0405 — significativo a 5%,
mas tangencial).

### 4.7.2 Desenho da investigação (executado)

Script `docs/v2.2/scripts/sim_cobertura_ampliado.py` (92,2 s; log
`docs/v2.2/logs/sim_cobertura_ampliado.log`). Geradores copiados da
V2.1: S0 (μ=0, EV=−0,10) e S3 (μ tal que p=1/1,8, EV=0); CALL a cada
minuto, expiração 15 min, q=0,80 fixo, T=30 dias, IC 90%.

**Re-verificação exacta da base.** A variante `base_percentil`
replica a V2.1 exactamente (mesmo consumo de RNG por réplica):
primeiros 500 réplicas, S0: **0,908** — idêntico à V2.1. S3 com o
mapeamento de sementes da V2.1 (s_idx=2): **0,888, FP 0,066, largura
0,0459** — idêntico à V2.1. (O run principal usou s_idx=1 para S3 e
obteve 0,880 nos primeiros 500 — outra amostra de Monte Carlo do mesmo
estimador, Δ0,8 pp dentro do ruído.)

Hipóteses testadas por execução sobre S0 e S3:

| Hipótese | Variação executada | Resultado |
|---|---|---|
| H1 — ruído Monte Carlo | R=2.000 (base, seed 7); varredura de sementes {7, 8, 11, 13, 21} a R=500; cobertura dos primeiros 200 | ver §4.7.3 |
| H2 — n_resamples | 200 vs 2.000 vs 10.000 | 0,878 / 0,890 / 0,892 (S0, R=2.000) — 200 resamples custa ~1,2 pp, não 3,5 pp |
| H3 — método de IC | percentil vs BCa vs básico (pivotal) | 0,890 / 0,892 / 0,891 (S0, R=2.000) — indistinguíveis |
| H4 — unidade reamostrada | pares (soma, contagem) vs médias de bloco com peso igual | 0,890 vs 0,890 (S0, R=2.000) — sem efeito |
| H5 — definição de bloco | tempo de entrada vs tempo de expiração (t+D) | 0,890 vs 0,885 (S0, R=2.000) — sem efeito |
| H6 — semente | varredura de sementes (H1) | S0 base: 0,910–0,914 a R=500; nenhuma semente perto de 0,855 |

### 4.7.3 Resultados — cobertura do BB dia

Fonte: `docs/v2.2/results/sim_cobertura_ampliado.csv` (detalhe por
réplica em `sim_cobertura_ampliado_detalhe.csv`).

**Base (percentil, soma-contagem, entrada, 2.000 resamples), R=2.000:**

| Cenário | Cobertura | FP (IC_inf(EV) > 0) | Largura média (EV) |
|---|---|---:|---:|
| S0 (EV=−0,10) | **0,890** | 0,000 | 0,0460 |
| S3 (EV=0) | **0,883** | 0,061 | 0,0457 |

**Varredura de sementes (R=500, base):** S0 0,910 / 0,912 / 0,912 /
0,914 (seeds 8/11/13/21; seed 7: 0,908); S3 0,882 / 0,884 / 0,884 /
0,886. A dispersão entre sementes a R=500 é de ~0,4 pp — nenhuma
estimativa se aproxima de 0,855. **Nenhuma variante testada produz
0,855**: o mínimo observado em qualquer variante/cenário/semente é
0,872 (BCa, S3, seed 13, R=500) e, a R=2.000, o mínimo é 0,877
(percentil com 200 resamples, S0).

**Leitura — a divergência NÃO foi explicada por nenhuma hipótese de
implementação testada.** Mas a estimativa apertada muda o tamanho do
problema: a cobertura verdadeira da implementação V2.1 em S0 é
**0,890** (R=2.000; IC 95% [0,876; 0,903]), não 0,908 — o 0,908 era
um R=500 com sorte a favor (+1,8 pp). A distância ao piloto passa de
5,3 pp para **3,5 pp**, e o teste de duas proporções 1.780/2.000 vs
171/200 dá **p bilateral = 0,136** (H1g) — já não significativo a 5%.
Analiticamente: se a cobertura verdadeira é 0,890, um piloto R=200
observar ≤0,855 tem probabilidade **7,5%** (H1f) — invulgar, mas
plausível; observar ≤0,870 tem probabilidade 21,1%. Conclusão honesta:
**ruído Monte Carlo (R=200) é compatível com a divergência, mas não a
explica de forma conclusiva** — e nenhuma das hipóteses de
implementação testadas (BCa, básico, peso igual, bloco de expiração,
n_resamples) a explica. O que falta para explicá-la: o código do piloto
original da V2, que **não existe no repositório** (a V2.1 já o declarou
recriado, não original) — sem ele, não se pode testar a hipótese
restante (detalhe de implementação não registado: outra definição de
bloco, outro gerador de séries, ou um cenário A diferente do S0).
**O número 0,855 continua sem poder ser citado como evidência — nem a
favor nem contra o método** (posição da V2.1 §4.3.2, mantida).

**Efeito colateral — BB dia em S0/S3 com R=2.000.** Cobertura S0
0,890 e S3 0,883, ambas dentro da faixa [87%, 93%] (V2 §4.2.1 C3); FP
em S3 0,061, com limite superior do IC 95% (Wilson) ≈ 0,072 ≤ 7,5% —
**o BB dia cumpre os critérios reformulados da V2.1 em S0/S3 a
R=2.000**. Isto NÃO aprova o método: os critérios exigem o estudo
completo (§4.4: 9 cenários, 12 meses), e S4/S7 continuam por executar
— em S7, na V2.1, nenhum método passou (melhor cobertura 0,694). O
resultado aqui é apenas que S0/S3 deixam de ser o obstáculo.

## 4.8 O que falta para cumprir os critérios de aprovação de cada método

Critério (V2.1 §4.4, preservado): limite superior do IC 95% (Wilson)
da FP ≤ 7,5% **em cada cenário nulo**, mais KS sem rejeição. Estado
após este estudo (R_ds=500):

| Método | S-N1 | S-N2 | S-N3 | S-N4 | S-N5 | Falta |
|---|---|---|---|---|---|---|
| (a)/(a') | FALHA | FALHA | FALHA | FALHA | FALHA | nada — **descartado como decisório** (confirmado com R_ds=500) |
| (b) circular + inst. | PASSA | PASSA | PASSA | FALHA\* (k=26) | PASSA | **repetir S-N4 com R_ds≥2.000** (ver abaixo) |
| (b') travel | PASSA† | PASSA† | FALHA | FALHA | PASSA† | nada — **variante errada, descartada** |
| (c) shuffle | PASSA† | PASSA† | FALHA | FALHA | PASSA† | nada — **variante errada, descartada** |
| (c') blocos + inst. | PASSA | PASSA | PASSA | PASSA | PASSA | equivalência em células reais (iv) |

\* FALHA por 1 dataset (k=26 vs k_max=25); pareado indistinguível
de (c').
† "PASSA" só porque q é fixo nestes cenários — a variante está
condenada pelos cenários com Cov(p,q)≠0, onde falha.

**O gate a R_ds=500 não tem potência para aprovar.** Cálculo exacto
(binomial, critério limite superior ≤ 7,5%):

| R_ds | k_max para passar | P(passar \| FP verd. 5%) | P(passar \| FP verd. 6%) | P(passar \| FP verd. 7,5%) |
|---:|---:|---:|---:|---:|
| 500 | 25 (5,0%) | **55,3%** | 20,1% | 1,7% |
| 1.000 | 58 (5,8%) | 88,9% | 42,8% | 2,1% |
| 2.000 | 126 (6,3%) | 99,6% | 73,3% | 2,1% |

Ou seja: a R_ds=500, um método **bom** (FP verdadeira 5%) é reprovado
por azar do estudo em 45% das vezes — foi o que aconteceu a (b) em
S-N4. O "PASSA" continua informativo (um método com FP 7,5% só passa
em 1,7%), mas o "FALHA" com FP pontual ~5% é inconclusivo. **O que
falta, por método:**
- **(b) e (c'):** repetir S-N3 e S-N4 com **R_ds=2.000** (o estudo
  completo da V2.1 §4.4 já exige R≥2.000 em S3); executar o stress
  que falta — **regime de taxa de sinais de vários dias** (a taxa de
  sinais varia por semana, não só o preço), que é o cenário onde (c)
  pode de facto falhar e (b) não; e a equivalência (b) vs (c') em
  células reais de desenvolvimento (V2.1 §3.7 item iv), com tolerância
  pré-registada. Só depois disto se pode falar em congelar o R1.
- **(a), (b'), (c)-shuffle:** nada falta — estão descartados; (a)
  fica como método de contraste (não decisório), (b') e (c)-shuffle
  como demonstração do viés de payout.
- **Cobertura (BB dia):** cumprir C3 exige o estudo completo (§4.4:
  9 cenários, 12 meses, R≥1.000/2.000) — S0/S3 a R=2.000 passam
  (§4.7.3), S4/S7 e o BB mensal continuam por executar.

**Nenhum método é declarado aprovado neste estudo.** (b) e (c')
passam em 9 das 10 células método×cenário a R_ds=500 (a décima é o
fio de navalha de S-N4), mas a aprovação exige R_ds=2.000 e os dois
itens acima.

## 4.9 Limitações

1. **Séries sintéticas.** Todos os cenários usam passeio aleatório
   gaussiano com parâmetros escolhidos, não dados reais. Os resultados
   valem para os mecanismos testados (rajadas, regime, seleção,
   Cov(p,q)), não para o mercado.
2. **R_ds=500, N_rep=1.000.** A FP tem EP ~0,97 pp; diferenças
   (b) vs (c') abaixo de ~3 pp não são distinguíveis — ver os ICs
   pareados da §4.4. O critério do limite superior do IC 95% ≤ 7,5%
   protege contra aprovar um método mau, não contra reprovar um bom
   por azar do estudo (V2.1 §4.4: um método com FP verdadeira 5%
   passa em 99,6% dos estudos a R=2.000; a R=500, a probabilidade de
   passar é menor — calcular antes de usar R_ds=500 como gate).
3. **Cobertura medida só em S0/S3, T=30 dias.** S4/S7 (regime) e os
   cenários S1/S5/S6/S8 do §4.4 não foram re-executados aqui; o BB
   mensal não foi testado (1 bloco em 30 dias — sem sentido).
4. **Divergência 0,888/0,908 vs 0,855 não explicada** (§4.7.3): sem o
   código do piloto original, a hipótese de implementação não pode ser
   fechada.
5. **Seleção S-N5 é um procedimento, não o mercado.** O AR(1) com
   limiar é a especificação da V2 §4.4.1; outras seleções (limiar
   assimétrico, selecção por volatilidade, filtros de horário) podem
   comportar-se de forma diferente — e a selecção real, com dados de
   desenvolvimento, é o item (iv) da V2.1 §3.7, fora deste estudo.
6. **p-médio com R_ds pequeno.** No smoke test (R_ds=20), o p-médio
   de S-N5 foi 0,60–0,69 em todos os métodos — artefacto da flutuação
   da média de EV_obs da amostra de 20 datasets (EV_obs média −0,117
   vs −0,10 verdadeiro), não viés dos métodos. A R_ds=500 o p-médio
   deve voltar a ~0,50 ± 0,02; se não voltar, é sinal de problema real.
7. **Custo.** `sim_r1_ampliado.py`: 1.137,1 s (~19 min) para
   5 cenários × 500 datasets × 6 métodos × 1.000 réplicas, em 1 CPU
   partilhada; `sim_cobertura_ampliado.py`: 92,2 s. O custo escala
   linearmente com `R_ds × N_rep × n_sinais` — repetir S-N3/S-N4
   com R_ds=2.000 custaria ~4× o tempo destes cenários (~25 min
   para os dois juntos).

## 4.10 Decisões recomendadas (para o Atlas; nenhuma entra na especificação sem aprovação)

- **(D3-confirmação)** Manter a decisão recomendada da V2.1 §3.7
  (circular (b) como primário, blocos-dia com payout do instante (c')
  como sensibilidade obrigatória, uniforme (a) descartado como
  decisório), agora suportada por R_ds=500 em 5 cenários em vez de
  R_ds=100 em 3 — com a ressalva de que (b) e (c') são empiricamente
  equivalentes nestes cenários (§4.4), pelo que a escolha entre eles
  como primário é, por agora, uma questão de princípio (preservação
  total da sequência) e não de evidência de FP.
- **(D3a — novo)** Acrescentar à V2 §2.2.4 a proibição explícita de
  payout viajando com a aposta: a variante (b') falha com FP 0,148
  (S-N3) e 0,410 (S-N4) — a hipótese da V2.1 §3.5 está agora
  demonstrada por execução, não assumida.
- **(D3b — novo)** Repetir S-N3/S-N4 com R_ds=2.000 para (b)/(c')
  antes de qualquer congelamento do R1 — o gate a R_ds=500 reprova
  um método bom em 45% dos estudos (§4.8).
- **(D3c — novo)** Acrescentar ao plano do estudo completo um cenário
  de regime de taxa de sinais de vários dias — o stress que falta
  para distinguir (b) de (c') onde (c) pode de facto falhar.
- **(D4 — mantida)** Nenhum método de bloco/IC entra no caminho
  decisório antes do estudo completo do §4.4; o BB dia passa em S0/S3
  a R=2.000 (§4.7.3), o que não é aprovação.
- **(Q15 — resposta parcial)** A divergência de cobertura do BB dia
  (0,908/0,888 vs 0,855) **não foi explicada** por nenhuma hipótese de
  implementação testada; com a estimativa apertada (0,890 a R=2.000)
  o ruído Monte Carlo passa a ser compatível (p=0,14), mas sem o
  código do piloto original a hipótese de implementação não pode ser
  fechada — o número 0,855 continua sem poder ser citado.
