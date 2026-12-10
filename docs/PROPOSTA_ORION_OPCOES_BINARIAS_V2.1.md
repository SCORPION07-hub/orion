# PROPOSTA ORION — OPÇÕES BINÁRIAS — ADENDO V2.1

**Documento:** `docs/PROPOSTA_ORION_OPCOES_BINARIAS_V2.1.md` — rascunho, **não commitado**.
**Data:** 09/12/2026. **Status: B0 continua NÃO AUTORIZADA.**
**Natureza:** trabalho exclusivamente documental. Nenhuma implementação no sistema, nenhuma alteração de código, banco, configurações, testes ou documentos existentes, nenhum commit, nenhum acesso ao holdout (`storage/history_4y/`).
**Objeto:** revisão focada da V2 (`docs/PROPOSTA_ORION_OPCOES_BINARIAS_V2.md`, 4.073 linhas, rascunho não commitado, HEAD 104bc33), em resposta aos 6 pontos da revisão do Atlas sobre a V2 (repassada por Kauã em 09/12/2026). Não é uma reescrita da V2: cada seção deste adendo corrige, completa ou audita um ponto preciso dela, e remete às suas seções, fórmulas e critérios.
**Fontes:** os 6 rascunhos de especialistas em `docs/v2.1/drafts/` (sec1–sec6), os scripts reconstruídos em `docs/v2.1/scripts/`, os logs em `docs/v2.1/logs/` e os resultados brutos em `docs/v2.1/results/`. Os rascunhos foram integrados sem diluir as suas ressalvas; quando dois rascunhos divergem num número, a divergência está registada neste adendo com os dois valores e a causa provável (§10.5 e §11) — nenhum valor foi escolhido em silêncio.

## 0. Capa — o que a V2.1 é, o que muda, e como ler o documento

### 0.1 O que a V2.1 é

A V2.1 é o adendo técnico que responde, ponto a ponto, às 4 questões e 2 esclarecimentos do Atlas sobre a V2:

| Ponto do Atlas | Resposta neste adendo |
|---|---|
| (1) Margem de divergência subestimada — `C_div = f_flip × 0,5` só vale sob divergência simétrica sem viés; sob viés adverso o custo pode aproximar-se de `f_flip`; `σ_d` sozinho não captura o viés médio; calcular impacto por direção CALL/PUT com os 4 preços | §1 |
| (2) C-OP1 usa Wilson sobre 1.000 observações brutas como se independentes, mas a V2 demonstra dependência — requisito deve usar IC que considere dependência e `n_efetivo` | §2 |
| (3) R1 novo ainda precisa provar que o nulo é justo — comparar sorteio uniforme, deslocamento circular e permutação de blocos, com taxa de falso positivo demonstrada em cenários nulos controlados | §3 |
| (4) Números de Monte Carlo ainda não reproduzidos — entregar e reexecutar `sim_dependencia.py` e `sim_cobertura_piloto.py` com seeds/versões/comandos; investigar o limite de falso positivo de 7,5% contra alfa nominal de 5% | §4 |
| (5) Possível duplicidade C-OP3 (EV com payouts realizados) vs C-OP4 (margem por payout/divergência/latência) — explicar o papel independente de cada um, sem dupla contagem | §5 |
| (6) Auditoria das contagens item por item (111 em escopo / 16 fora, soma 127) | §6 (tabela completa no Apêndice A) |

### 0.2 O que muda em relação à V2

- **`C_div` corrigido (§1):** `f_flip × 0,5` → `f_flip × (2α − 1)`, com `α = f_adv/f_flip` medido por direção. No exemplo-base da V2 (`σ_d = 10 bps`, `σ_15 = 40 bps`, `q = 0,80`): `C_div` passa de 3,98 pp para **7,95 pp** no limite adverso (ver divergência de arredondamento DV-A1, §10.5: o `P(flip)` exato é 7,80%); `M_total` passa de 10,3 pp para **14,25 pp** e o limiar operacional de 65,9% para **69,8%**.
- **C-OP1/C-OP2 reescritos em observações efetivas (§2):** `n_efetivo ≥ 1.000` (não 1.000 brutos), `≥ 12 meses` e `≥ 30 blocos`; o quadro de amostragem da divergência tem de ser declarado — se "pontos" forem só os sinais do candidato (~5/dia), o C-OP1 é insatisfazível (6,0 anos para `n_eff = 1.000`).
- **R1 binário: gerador trocado (§3):** o sorteio uniforme com reposição da V2 é descartado como gerador decisório (falso positivo 16–17% no nulo puro); primário passa a ser o **deslocamento circular**, com a **permutação de blocos-dia com payout do instante** como sensibilidade obrigatória; payout sempre do instante sorteado, nunca embaralhado com a aposta.
- **Critério de falso positivo reformulado (§4):** o número 7,5% sobrevive, mas como **teto do limite superior do IC 95%** da taxa empírica (não como tolerância pontual), com R ≥ 2.000 em S3 e R ≥ 1.000 nos demais cenários.
- **C-OP3/C-OP4 articulados (§5):** não há dupla contagem aritmética dentro de uma mesma estatística, mas há **dupla imposição** do ajuste de payout pelo pior decil e dos 2 pp residuais (em (3b) e em C-OP4); a perna (3b) de C-OP3 deixa de ser gate e vira sensibilidade reportada — ela pode vetar um candidato com EV de +2,6%/aposta.
- **Contagens confirmadas (§6):** 111 em escopo / 16 fora / 127 total conferem item por item; a única correção é a **nota de proveniência** do "63 da Etapa 1" (dobras não declaradas).

### 0.3 Status

**B0 continua NÃO AUTORIZADA.** Nada neste adendo autoriza construção, coleta, forward ou qualquer execução. O adendo é insumo para a revisão do Atlas; as decisões das §7 e as alterações da §8 só entram na especificação após aprovação de Kauã/Atlas. A Fase 4 spot continua suspensa.

### 0.4 Notação herdada da V2 (fixa em todo o documento)

`p_cond` = taxa de acerto condicional (vitórias / (vitórias + derrotas), empates excluídos do denominador); `p_all` = vitórias / todas as apostas (empates no denominador); `e` = frequência de empates; `q` = payout (ex.: `q = 0,80` significa +80% sobre o stake na vitória); `p* = 1/(1+q)` = breakeven condicional (ex.: `q = 0,80 → p* = 55,56%`); `p_all* = (1−e)/(1+q)`; `f_flip` = fração de trades cujo desfecho muda entre referência e corretora (definição fixada na §1.3 — ler com cuidado: a V2 usa o termo em dois sentidos); `C_div`, `C_payout`, `C_lat` = custos de divergência, payout e latência em pontos percentuais (pp) de taxa de acerto; `M_total = 2 pp + C_div + C_payout + C_lat`; `n_efetivo` = tamanho efetivo de amostra sob dependência; `IC_inf` / `IC_sup` = limites inferior/superior do intervalo de confiança; EV = expectativa por aposta em stakes (`r_i ∈ {+q_i, −1, 0}`). "pp" = pontos percentuais de taxa de acerto, salvo indicação em contrário. Os quatro preços da V2 §3.1.2: P1 referência na entrada, P2 corretora na entrada (strike efetivo), P3 referência na expiração, P4 corretora na liquidação.

### 0.5 Como ler o documento

- Cada seção (§1–§6) responde a um ponto do Atlas, cita a fonte primária de cada número (rascunho, CSV ou log em `docs/v2.1/`) e termina com decisão recomendada e alterações na V2.
- **"Executado" vs. "reportado":** um número é "executado" quando foi produzido por um script deste adendo (com seed, comando e CSV/log citados); é "reportado" quando vem da V2 ou de um cálculo analítico do especialista sem execução. A §11 separa os dois conjuntos. Nenhum número reportado é apresentado como reproduzido.
- As ressalvas dos especialistas estão preservadas nas seções e consolidadas na §10. Ler a §10 antes de citar qualquer número deste adendo como conclusão.
- A tabela completa das 127 contagens está no **Apêndice A**; a §6 traz o resumo, a conferência e a nota de proveniência.
- Convenção de citação de fontes: `docs/v2.1/results/<ficheiro>.csv` e `docs/v2.1/logs/<ficheiro>.log` são os registos primários das simulações; `docs/v2.1/drafts/sec<N>_<tema>.md` é o rascunho do especialista daquela seção.

---

# 1. Divergência e margem operacional

*Fonte primária: `docs/v2.1/drafts/sec1_divergencia.md`. Trabalho exclusivamente documental e de cálculo; nenhum dado real de corretora usado (não existe série de preço de corretora no ORION — V2 §3, F-4). Todas as fórmulas foram derivadas no rascunho, não aceites por autoridade. Payout de referência dos exemplos: `q = 0,80` (`p* = 55,56%`).*

## 1.1 O que a V2 afirma — e o que está em questão

A V2 §5.5.2 define a fração de trades virados pela divergência como `f_flip ≈ φ(0) · E|Δd| / σ_15 = 0,318 · σ_d / σ_15`, com `Δd = d(exp) − d(ent)` a variação da divergência entre entrada e expiração, `σ_15` o desvio-padrão do retorno de 15 min e `σ_d` o de `Δd` (ambos em bps). Exemplo-base: `σ_15 = 40 bps`, `σ_d = 10 bps` → `f_flip ≈ 8,0%`. A V2 §5.5.3 afirma então, para o "caso adverso", que o custo da divergência é `C_div ≈ f_flip × 0,5`, com a justificativa "perto do strike a taxa de acerto é ~50%". O Atlas contesta: sob divergência sistematicamente adversa, quase todas as viradas podem ser vitórias que viram derrotas, e o custo pode aproximar-se de `f_flip`; além disso `σ_d` sozinho não captura o viés médio.

**Veredito: o Atlas tem razão, e o erro é demonstrável por álgebra — não é questão de opinião sobre o fator.** A V2 mistura duas definições diferentes de `f_flip` (§1.3). Corrigido o erro, o custo adverso no exemplo-base é **7,95 pp (não 3,98 pp)** — ver DV-A1 (§10.5) sobre a diferença entre 7,95 pp (aproximação linear da V2) e 7,80 pp (`P(flip)` exato) — e a margem total do exemplo passa de **10,3 pp para 14,25 pp** (limiar operacional de 65,9% para 69,8%). O fator 0,5 só é válido num caso intermediário específico (§1.4), que a V2 não deriva nem mede.

## 1.2 Notação (quatro preços, V2 §3.1)

Para um trade CALL, com `P1, P2, P3, P4` os quatro preços da V2 §3.1.2: `R = P3 − P1` (retorno de referência entrada→expiração, bps); `d_ent = (P2 − P1)/P1`; `d_liq = (P3 − P4)/P3`; `A = d_ent + d_liq` (divergência total adversa ao CALL, em bps; aproximação de 1ª ordem; exata: `(P2/P1)·(P3/P4) − 1`, V2 §3.1.3); `D = −A` (deslocamento efetivo do desfecho: operacional vence ⟺ `R + D > 0`, CALL). Desfecho de referência (CALL): WIN ⟺ `R > 0`; operacional: WIN ⟺ `R − A > 0`. Para PUT os sinais invertem: referência WIN ⟺ `R < 0`, operacional WIN ⟺ `R − A_PUT > 0`, onde `A_PUT = −(d_ent + d_liq)` é a divergência adversa ao PUT (§1.6 — `A` e `A_PUT` não são o mesmo número com sinal trocado quando há viés; são duas quantidades a medir). Empates têm probabilidade zero no modelo contínuo e são tratados à parte (V2 §1/§4.6.5); toda a derivação abaixo os ignora, com `e ≈ 0`. Stake = 1; payoff por aposta: `+q` (win), `−1` (loss), `0` (tie).

## 1.3 A ambiguidade de `f_flip` na V2 — e a definição fixada

A V2 usa `f_flip` em dois sentidos incompatíveis:

- **Leitura F1 (o que a fórmula §5.5.2 calcula):** `f_flip = P(flip)` — a probabilidade de um trade mudar de desfecho. Com `R ~ N(0, σ_15²)` e `Δd ~ N(0, σ_d²)` independentes, a probabilidade exata de virada é `P(flip) = 1/2 − arcsin(ρ)/π`, `ρ = σ_15/√(σ_15² + σ_d²)`; para `σ_d/σ_15` pequeno, `P(flip) ≈ (1/π)·σ_d/σ_15 = 0,318·σ_d/σ_15`. A fórmula da V2 é a aproximação de primeira ordem de `P(flip)`. Valores exatos vs. aproximação (integração numérica independente, rascunho §1.3):

| `σ_15` | `σ_d` | `P(flip)` exato | Fórmula V2 (0,318·σ_d/σ_15) | Erro |
|---:|---:|---:|---:|---:|
| 40 | 5 | 3,96% | 3,98% | +0,02 pp |
| 40 | 10 | **7,80%** | **7,95%** | +0,15 pp |
| 40 | 20 | 14,76% | 15,90% | +1,14 pp |
| 30 | 10 | 10,24% | 10,60% | +0,36 pp |
| 60 | 10 | 5,26% | 5,30% | +0,04 pp |

  A aproximação linear da V2 é boa para `σ_d/σ_15 ≤ 0,25` (erro < 0,2 pp) e superestima para razões maiores. Recomenda-se a fórmula exata `P(flip) = 1/2 − arcsin(σ_15/√(σ_15²+σ_d²))/π` (caso gaussiano) ou a medição direta (§1.7).
- **Leitura F2 (o que o §5.5.3 pressupõe ao multiplicar por 0,5):** `f_flip` como a **massa de trades perto do strike**, isto é, `M = P(|R| < |Δd|)`. Essa massa vale aproximadamente `2·φ(0)·E|Δd|/σ_15 = 0,636·σ_d/σ_15` — **o dobro** de `P(flip)` (no exemplo-base: `M ≈ 15,9%`, não 8,0%). Sob divergência adversa, só metade dessa massa eram vitórias (a outra metade eram derrotas, que continuam derrotas) — daí o fator 0,5 **sobre a massa**.

**O erro:** a V2 calcula `f_flip` pela leitura F1 (8,0%) e aplica o fator 0,5 da leitura F2. As duas leituras coerentes dão o **mesmo** custo adverso — `P(flip) ≈ 7,80–7,95%` (F1, todas as viradas adversas) ou `M × 0,5 ≈ 7,95%` (F2) — e nenhuma delas dá `3,98 pp`. O número `f_flip × 0,5 = 3,98 pp` da V2 não corresponde a nenhuma das duas definições: é a metade do valor correto no limite adverso.

**Definição fixada neste adendo (a ser usada em toda a V2.1):** `f_flip` := fração de trades cujo desfecho MUDA entre referência e corretora (viradas adversas + favoráveis, medidas por reavaliação pareada com os 4 preços; §1.7); `f_adv` := fração com virada ADVERSA (vitória → derrota); `f_fav` := fração com virada FAVORÁVEL (derrota → vitória); `f_flip = f_adv + f_fav`; `α := f_adv / f_flip` (fração adversa das viradas).

## 1.4 Derivação geral do custo — quando o fator 0,5 vale e quando falha

Cada virada muda o payoff em `(1+q)` por unidade de stake: vitória→derrota custa `−(1+q)`; derrota→vitória ganha `+(1+q)`. Logo, por aposta: `Δp_cond = −(f_adv − f_fav)` (em fração; ×100 em pp); `ΔEV = −(1+q)·(f_adv − f_fav)`; `C_div := −Δp_cond × 100 = (f_adv − f_fav) × 100 = f_flip × (2α − 1) × 100` (pp), com `α = f_adv/f_flip`.

| Regime | Condição exata | `α` | `C_div` (f_flip = 7,95%) | `ΔEV/aposta` (q=0,80) |
|---|---|---|---|---|
| (a) Simétrico, média zero | `f_adv = f_fav` (distribuição de `Δd` simétrica e independente de `R`) | 0,50 | **0 pp em expectativa** | **0** |
| (b) Viés adverso parcial | `E[Δd]` adverso ≠ 0 | 0,50–1,00 | `f_flip·(2α−1)` | `−1,8·(f_adv−f_fav)` |
| (b) Viés adverso total | `Δd` sempre adverso (mesma distribuição de `\|Δd\|`) | 1,00 | **7,95 pp** | **−14,31%** |
| V2 (`f_flip × 0,5`) | — | **0,75 (implícito, não derivado)** | 3,98 pp | −7,16% |

**Quando o fator 0,5 é válido:** exatamente quando `α = 0,75`, isto é, quando três em cada quatro viradas são adversas e uma é favorável. A V2 não deriva esse `α = 0,75` de nenhuma hipótese sobre `Δd`, nem o declara: ele é o ponto médio arbitrário entre o simétrico (`α = 0,5`, custo zero) e o totalmente adverso (`α = 1`, custo `f_flip`). Nenhuma das duas justificativas citadas na V2 o sustenta: "perto do strike `p ≈ 50%`" é verdade sobre a **massa** perto do strike (leitura F2), não sobre a fração adversa das viradas. **O fator 0,5 falha sempre que `α ≠ 0,75` — e `α` é um parâmetro empírico, não uma constante.**

**Regime (a) — simétrico, média zero: o que o fator 0,5 esconde.** O custo esperado é zero, mas a divergência **não é gratuita**: cada virada muda o retorno em `±(1+q)`, logo a variância por aposta cresce de `Var(r) ≈ 0,80` (em `p*`, `q = 0,80`) para `0,80 + f_flip·(1+q)² = 0,80 + 0,26 = 1,06` — desvio-padrão `×1,15` por aposta (variância ×1,32). Pior: as viradas são **correlacionadas entre apostas sobrepostas** (o mesmo `Δd` afeta várias liquidações vizinhas — V2 §4.8 item 5), de modo que a variância da **média** infla mais que o fator por aposta. No regime simétrico a margem correta não é um custo em pp, e sim um **alargamento do IC**: é o IC alargado que tem de passar no critério, como a própria V2 §5.5.3 reconhece para este caso — mas a fórmula `M_total` não tem termo para ele (ver §1.8).

**Regime (b) — viés médio adverso.** Com `Δd ~ N(μ_d, σ_d²)`, `μ_d` adverso, `σ_d = 10 bps`, `σ_15 = 40 bps` (integração numérica do rascunho §1.4):

| Viés médio adverso `\|μ_d\|` | `f_adv` | `f_fav` | `f_flip` | `α` | `C_div` | `ΔEV/aposta` |
|---:|---:|---:|---:|---:|---:|---:|
| 0 bps | 3,90% | 3,90% | 7,80% | 0,500 | 0,00 pp | 0,00% |
| 2 bps | 4,94% | 3,01% | 7,95% | 0,622 | 1,93 pp | −3,48% |
| 5 bps | 6,77% | 1,94% | 8,71% | 0,777 | 4,83 pp | −8,69% |
| 10 bps | 10,40% | 0,82% | 11,23% | 0,927 | 9,58 pp | −17,25% |

Dois fatos: (i) um viés médio de apenas **5 bps** — metade de `σ_d` — já produz `α = 0,777` e `C_div = 4,83 pp`, acima do valor da V2 (3,98 pp); (ii) `f_flip` **cresce** com o viés (7,80% → 11,23%), porque o viés empurra mais trades para perto da fronteira adversa. `σ_d` sozinho não prevê nenhum dos dois efeitos: com `σ_d = 10 bps` fixo, `C_div` varia de 0 a 9,58 pp conforme `μ_d` vai de 0 a 10 bps. **É por isso que `σ_d` não basta.** Limite adverso total (divergência sempre adversa, `|Δd|` half-normal com o mesmo `σ_d`): `f_adv = 7,80%` (`σ_d = 10`), `f_fav = 0` — exatamente o `P(flip)` simétrico, agora todo adverso.

**Regime (c) — divergência correlacionada com volatilidade.** Se `σ_d = σ_d(σ_15)` e `ρ = Corr(Δd, R)`: se `σ_d ∝ σ_15`, `f_flip ≈ 0,318·σ_d/σ_15` fica **constante** — medir `σ_d` num mês calmo e aplicar num mês volátil subestima o custo se a proporcionalidade for sublinear, e o superestima se for supralinear; a V2 não especifica a relação; B6a deve estimar `σ_d` **por regime** (ctx-bin-v1) e por faixa de `σ_15`, não um único número global. Se `Δd` é adverso precisamente quando `|R|` é grande (seleção adversa: a corretora alarga o spread quando o mercado se move — V2 §3.7 R-PE-02/R-PE-03), então `α → 1` **e** `f_flip` cresce ao mesmo tempo: as viradas concentram-se nos trades que a referência ganha por pouco; o custo deixa de ser `f_flip·(2α−1)` com `f_flip` do modelo independente e passa a ser dominado pela cauda conjunta `(Δd, R)` — que só a medição pareada (§1.7) captura. Consequência prática: `f_flip` medido em mês calmo **não** é limite superior para mês volátil; o critério deve usar o limite superior do IC de `C_div` por regime, não um valor global.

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

\* No regime simétrico o termo de divergência em `M_total` é zero em expectativa, mas o IC alarga (SD ×1,15 por aposta, mais a correlação entre viradas) — o limiar de 61,9% é válido só se o IC usado já for o IC alargado; ver §1.8. (Nota de consistência: na linha "adverso total", `f_flip` é o valor exato 7,80% e `C_div` é 7,95 pp pela aproximação linear — ver DV-A1, §10.5. Com o valor exato, `M_total` seria 14,10 pp e o limiar 69,7%.)

Leitura: no exemplo-base da V2, a diferença entre o custo sob o fator 0,5 e sob viés adverso total é de **3,97 pp de taxa de acerto e 7,15 pp de EV por aposta** (3,98 pp / −7,16% vs. 7,95 pp / −14,31%). Um candidato com `IC_inf(p_cond) = 67%` passaria no limiar da V2 (65,9%) e **reprovaria** no limiar corrigido (69,8%). Com `σ_d = 20 bps` o limiar corrigido chega a 76,7% — acima de qualquer taxa de acerto realista para payout 80%.

## 1.6 Impacto por direção (CALL e PUT separadamente)

A divergência adversa **não** tem o mesmo sinal para CALL e PUT: `d_ent > 0` (strike efetivo acima da referência) é adversa ao CALL e favorável ao PUT; `d_liq > 0` (corretora liquida abaixo da referência) é adversa ao CALL e favorável ao PUT. Por isso o impacto deve ser calculado por direção, com os quatro preços: CALL: `WIN_op ⟺ P4 > P2 ⟺ R − (d_ent + d_liq)·P1 > 0` (1ª ordem); PUT: `WIN_op ⟺ P4 < P2 ⟺ R + (d_ent + d_liq)·P1 < 0` (1ª ordem). Definindo `A = d_ent + d_liq` (em bps, com sinal): CALL vira (vitória→derrota) quando `0 < R < A` (para `A > 0`); PUT vira quando `A < R < 0` (para `A < 0`). O impacto difere por direção por três mecanismos, todos mensuráveis:

1. **Viés sistemático da corretora num sentido.** O preço OTC da corretora não é a referência mais ruído simétrico: o strike oferecido tende a ser **pior que a referência nas duas direções ao mesmo tempo** (CALL com strike acima, PUT com strike abaixo — e liquidação deslocada a favor dela). Nesse caso `E[A]` é adverso para CALL **e** `E[−A]` é adverso para PUT: `α_CALL > 0,5` **e** `α_PUT > 0,5` simultaneamente. Um único `Δd` com sinal não captura isso: é preciso medir `μ_d^CALL = E[d_ent + d_liq | CALL]` e `μ_d^PUT = E[−(d_ent + d_liq) | PUT]` separadamente. A V2 §5.5 não distingue as direções — o `C_div` único esconde um possível `C_div^PUT ≫ C_div^CALL` (ou o inverso).
2. **Arredondamento de grade (V2 §3.7 R-PE-07).** Se a corretora arredonda o strike para uma grade, o arredondamento é determinístico dado `P1`: para CALL, arredondar para cima é adverso; para PUT, para baixo. Se a grade arredonda o strike **para longe do apostador** nas duas direções, há um viés adverso médio de meia casa de grade em cada direção — invisível em `σ_d` (que mede dispersão, não o deslocamento médio da grade). Se arredonda para o valor mais próximo, o efeito é simétrico em média (`α = 0,5`) mas com cauda discreta: `Δd` concentra-se em múltiplos da casa — e a fórmula gaussiana de `f_flip` deixa de valer.
3. **Assimetria de liquidação.** O preço de liquidação `P4` pode ser o último tick, o close do candle próprio da corretora ou uma média (V2 §3.4.2); a regra pode favorecer sistematicamente um lado (ex.: liquidação pelo lado da oferta que beneficia a corretora). Novamente: medir `f_adv`/`f_fav` por direção.

Exemplo espelhado (V2 §3.1.4, CALL: `P1 = 100.000`, `P2 = 100.050`, `P3 = 100.120`, `P4 = 100.040` — referência WIN por 12 bps, corretora LOSS por divergência total 13 bps): o PUT simétrico com os mesmos preços (`P1 = 100.000`, `P3 = 99.880`, referência WIN por 12 bps) vira LOSS se `P2 = 99.950` e `P4 = 99.960` (divergência adversa ao PUT de 13 bps) — os números são espelhados, mas **nada garante que a corretora real aplique a mesma divergência nos dois sentidos**: o `d_ent` medido para CALL e para PUT são amostras diferentes, possivelmente com médias de sinais opostos. B6a deve reportar `f_flip`, `α` e `C_div` **por direção** (e por ativo, expiração e sessão), nunca só o agregado.

## 1.7 Como obter o custo operacional por operação e seu IC (B6a/B6b)

**Princípio: medir viradas, não `σ_d`.** O custo operacional é uma função das viradas observadas; `σ_d` é no máximo um diagnóstico auxiliar.

**Estimador primário (reavaliação pareada, B6b-2).** Sobre as mesmas decisões do forward, com os 4 preços registrados (V2 §3.5): para cada decisão `i`: `win_ref(i) = 1{P3_i > P1_i}` (CALL; espelhar p/ PUT), `win_op(i) = 1{P4_i > P2_i}`; `f_adv = mean(win_ref=1, win_op=0)`; `f_fav = mean(win_ref=0, win_op=1)`; `f_flip = f_adv + f_fav`; `C_div_hat = (f_adv − f_fav) × 100` [pp]; `EV_op − EV_ref = −(1+q̄)·(f_adv − f_fav)` (q fixo; com q variável, usar `r_i` por aposta, V2 §4.6.1). Reportar por direção (CALL/PUT), ativo, expiração, sessão e regime (ctx-bin-v1), com `n` e `n_efetivo` (§2) ao lado.

**Intervalo de confiança.** As viradas são **correlacionadas** entre apostas sobrepostas (mesmo `Δd`, mesmo movimento) — o IC binomial/Wilson sobre `n` bruto é inválido aqui pelo mesmo motivo da §2. Usar **bootstrap por blocos de tempo de entrada** (o método que passar no estudo de cobertura da §4; semana como ponto de partida, nunca mês com < 30 blocos — V2 §4.2.1 C2) sobre o vetor de indicadores de virada, ou equivalentemente sobre `Δr_i = r_op,i − r_ref,i`. Exigir o IC de `C_div` (limite superior do IC 95%), não a estimativa pontual — como a V2 §5.4.1 (C-OP4) já exige para os termos de `M_total`. **Sem IC por blocos, `C_div` não entra em `M_total`.**

**O que medir em B6a/B6b (além de V2 §5.4.2):** (i) `Δd_i = d_liq,i − d_ent,i` por trade, com timestamps dos 4 preços; (ii) `μ_d = E[Δd]` por direção (o viés — ver §1.4); (iii) `f_adv`, `f_fav`, `f_flip`, `α` por direção/ativo/expiração/sessão/regime; (iv) quantis de `|Δd|` (p50/p95/p99) e `P(flip | |R| < 20 bps)` — a densidade perto do strike (V2 §3.1.4) é o que decide quantos trades estão em risco; (v) `σ_d` **por regime e por faixa de `σ_15`**, com a correlação `Corr(Δd, R)` e `Corr(|Δd|, σ_15)` reportadas — não um único `σ_d` global; (vi) latência realizada e payout realizado por aposta (para `C_lat`, `C_payout`); (vii) a regra de arredondamento de grade observada (casa de grade, direção do arredondamento do strike).

**O que `σ_d` captura e o que não captura:**

| `σ_d` captura | `σ_d` NÃO captura |
|---|---|
| Dispersão da variação da divergência entre entrada e expiração | O viés médio `μ_d` (o termo que mais pesa em `C_div` — §1.4) |
| Ordem de grandeza de `f_flip` sob simetria e gaussianidade | Assimetria por direção (`α_CALL ≠ α_PUT`) |
| Entrada para a fórmula de `f_flip` (§5.5.2) | Caudas (`p95/p99` de `\|Δd\|`) — e são as caudas que viram os trades perto do strike |
| — | Correlação com volatilidade e com `R` (regime (c)) |
| — | Arredondamento de grade (efeito discreto, não gaussiano) |
| — | Instabilidade temporal (divergência de 10 bps neste mês, 25 bps no próximo — V2 §5.6 item 4) |

**Regra:** `σ_d` é diagnóstico de B6a; `C_div` é estimado por viradas medidas com IC por blocos. Nenhum veredito usa `σ_d` como substituto de `C_div`.

## 1.8 Decisão recomendada e alterações na V2

**Decisão recomendada (D1):** Substituir `C_div = f_flip × 0,5` por `C_div = f_flip × (2α − 1)`, com `α = f_adv/f_flip` medido por direção a partir de viradas observadas (reavaliação pareada com os 4 preços) e com IC por blocos, usando o limite superior do IC como termo da margem — e, até `α` ser medido, usar o limite adverso `α = 1` (`C_div = f_flip`).

**Alterações necessárias na especificação V2:**

1. **V2 §5.5.2:** fixar a definição de `f_flip` como `P(flip)` (fração de trades que viram), declarar a ambiguidade atual (fórmula calcula `P(flip)`, texto trata como massa perto do strike) e adotar a fórmula exata `P(flip) = 1/2 − arcsin(σ_15/√(σ_15²+σ_d²))/π` no caso gaussiano, com a aproximação `0,318·σ_d/σ_15` válida só para `σ_d/σ_15 ≤ 0,25`.
2. **V2 §5.5.3:** substituir `C_div ≈ f_flip × 0,5` por `C_div = (f_adv − f_fav) × 100 = f_flip × (2α − 1) × 100`, com `α` medido; reescrever a tabela de custos com os três regimes (simétrico / viés / adverso total) e com os valores corrigidos da §1.5 (exemplo-base: 7,95 pp, não 3,98 pp — com a ressalva DV-A1).
3. **`M_total`:** passa a ser `M_total = 2 pp + C_div + C_payout + C_lat` com `C_div` corrigido; exemplo-base: `2 + 7,95 + 3,3 + 1,0 = 14,25 pp`, limiar `IC_inf(p_cond) > 55,6% + 14,25 pp = 69,8%` (era 65,9%). Acrescentar termo de alargamento de IC para o regime simétrico (§1.4): no regime simétrico a divergência não entra como custo em pp, e sim como variância — o critério deve exigir o IC **alargado** (bootstrap por blocos sobre os retornos operacionais), não o IC de referência.
4. **C-OP1 (§5.4.1):** a justificativa (precisão de `f_flip`) passa a usar `n_efetivo` e IC por blocos (ver §2); a medição de `f_flip` passa a ser por direção e por regime.
5. **C-OP3/C-OP4:** `C_div` em C-OP4 passa a ser o limite superior do IC 95% de `(f_adv − f_fav)` medido por reavaliação pareada (não a estimativa pontual de `σ_d`); C-OP3 (EV operacional) já contém as viradas — ver §5 sobre a articulação entre os dois critérios.
6. **V2 §5.4.2 (B6a):** acrescentar à lista de medições os itens (i)–(vii) da §1.7, com `μ_d`, `α` e quantis de `|Δd|` por direção.
7. **Correção de referência:** a justificativa de C-OP4 cita "§5.5.4", que não existe (§5.5 tem 5.5.1–5.5.3); corrigir para §5.5.3.

**Números mais importantes (derivados/calculados no rascunho, não executados por simulação — ver §11):** `P(flip)` exato no exemplo-base 7,80% (fórmula V2: 7,95%); `C_div` corrigido no limite adverso **7,95 pp** (V2: 3,98 pp) com `ΔEV = −14,31%/aposta` (V2: −7,16%); viés médio adverso de 5 bps → `α = 0,777`, `C_div = 4,83 pp`; `M_total` corrigido **14,25 pp**, limiar **69,8%**; regime simétrico: variância por aposta ×1,32 (SD ×1,15).

---

# 2. Amostra operacional

*Fonte primária: `docs/v2.1/drafts/sec2_amostra.md`. Simulações executadas: `docs/v2.1/scripts/sim_dependencia.py` (log `docs/v2.1/logs/sim_dependencia.log`; CSVs `docs/v2.1/results/sim_dependencia_correlacoes.csv` e `sim_dependencia_nefetivo.csv`) e `docs/v2.1/scripts/sim_cobertura_piloto.py` (log e CSV citados na §4). Todas as afirmações matemáticas foram rederivadas no rascunho a partir da estrutura de sobreposição, não aceites por autoridade. Base: V2 §4 (em especial §4.1, §4.7) e §5.4.1 (C-OP1/C-OP2).*

## 2.1 Verificação independente da derivação da V2 §4.1 (n/11 e n/15)

**Modelo base (V2 §4.1.1).** Preço em log segue passeio aleatório com incrementos i.i.d. por minuto, drift zero, `ΔP_t ~ N(0, σ²)`. Aposta CALL aberta no minuto `t`, expiração `D = 15`: desfecho `Y_t = 1{S_t > 0}`, `S_t = Σ_{j=0}^{14} ΔP_{t+j}`.

**Passo 1 — correlação de desfecho.** `S_t` e `S_{t+k}` são normais bivariadas de média zero com correlação de preço `ρ_preço(k) = (D−k)/D` (fração de incrementos compartilhados). Para normal bivariada de média zero, `P(S_t > 0, S_{t+k} > 0) = 1/4 + arcsin(ρ_preço)/(2π)`, logo `Corr(Y_t, Y_{t+k}) = (2/π)·arcsin((D−k)/D)`, `k < D`; 0, `k ≥ D`. Reprodução numérica (integração analítica + Monte Carlo executado em `sim_dependencia.py`, 4.000 caminhos × 3.000 min, seed 7; CSV `sim_dependencia_correlacoes.csv`):

| lag k | `(15−k)/15` | Corr analítica | Corr empírica (esta missão) | V2 §4.1.2 |
|---:|---:|---:|---:|---:|
| 1 | 0,933 | 0,7662 | 0,7663 | 0,7663 |
| 2 | 0,867 | 0,6675 | 0,6674 | 0,6674 |
| 5 | 0,667 | 0,4646 | 0,4647 | 0,4647 |
| 10 | 0,333 | 0,2163 | 0,2161 | 0,2161 |
| 14 | 0,067 | 0,0425 | 0,0418 | 0,0418 |
| 15 | 0 | 0,0000 | −0,0006 | −0,0006 |
| 30 | 0 | 0,0000 | 0,0011 | 0,0011 |

**A derivação da correlação lag-1 (0,766) está correta e reproduzida até a 4ª casa decimal.** (`p_cond` empírico 0,4994, idêntico ao da V2.)

**Passo 2 — soma das correlações e fator de inflação.** Para `n` apostas consecutivas (1/min), `Var(Ȳ) = (p(1−p)/n) · [1 + 2·Σ_{k=1}^{D−1} (1 − k/n)·ρ_k]`. Para `n >> D`, o fator tende a `1 + 2·Σρ_k` (CSV `sim_dependencia_nefetivo.csv`):

| D (min) | `Σρ_k` | Fator `1+2Σρ_k` | `n_efetivo` | V2 §4.1.3 | Confere? |
|---:|---:|---:|---|---:|---|
| 5 | 1,3902 | 3,78 | n/3,78 | n/3,78 | Sim |
| 10 | 3,1877 | 7,38 | n/7,38 | n/7,38 | Sim |
| **15** | **4,9955** | **10,99** | **n/10,99** | **n/10,99** | **Sim** |
| 30 | 10,4338 | 21,87 | n/21,87 | n/21,87 | Sim |
| 60 | 21,3261 | 43,65 | n/43,65 | n/43,65 | Sim |

Verificação empírica da inflação (esta missão): n=150 → 10,60 (previsto finito 10,65); n=1500 → 10,74 (previsto 10,96). A V2 registra n=150 → 10,22: há uma **divergência de 0,38** no valor de n=150 (o valor desta missão está a 0,05 do previsto finito; o da V2 está a 0,43). Diferença provavelmente de janelamento/semente do piloto — não altera nenhuma conclusão, mas o valor n=150 da V2 **não foi reproduzido** (ver §4.2 e §11). Apostas não-sobrepostas (1/15 min): correlação lag-1 empírica 0,0010 — espaçar elimina a dependência de sobreposição no modelo base, como a V2 afirma.

**Passo 3 — a regra `n/15`.** `n/15` implica fator de inflação 15, quando o correto no modelo base é 10,99: `n/15` subestima o `n_efetivo` em `1 − 10,99/15 = 26,7%` (fator 1,36×), para qualquer `D` neste modelo (a razão `(1+2Σρ_k)/D` tende a ~0,73). **A regra `n/15` é conservadora dentro do modelo base — e só dentro dele.** Ela deixa de ser conservadora (passa a superestimar o `n_efetivo`) em todas as condições que a própria V2 §4.1.3 lista: dependência além da expiração (regime, persistência de sinal), rajadas, drift/habilidade (`p_cond ≠ 0,5`, onde a fórmula `(2/π)·arcsin(ρ)` não vale — exige bivariada não-centrada) e divergência de corretora. **Conclusão da verificação: n/11 e n/15 estão corretos como piso do modelo base; nenhum dos dois é uma correção definitiva.**

**Hipóteses do modelo base (limites de validade, a declarar junto a qualquer uso de n/11 ou n/15):** (i) incrementos i.i.d. gaussianos, drift zero; (ii) grade uniforme de 1 aposta/min; (iii) desfecho depende só do sinal de `S_t`; (iv) nenhuma dependência além de `D`; (v) um único preço (sem divergência). Fora dessas hipóteses, o fator de inflação é **maior** que 10,99 e desconhecido — deve ser **medido** (correlograma empírico dos desfechos, §2.3).

## 2.2 Quanto o Wilson sobre observações brutas subestima a incerteza

O C-OP1 da V2 justifica "≥ 1.000 pontos" com o IC de Wilson sobre `n` bruto: com `f_flip ≈ 8%`, n = 1.000 dá Wilson 95% de 6,47%–9,85% (±1,7 pp). Esse cálculo trata 1.000 observações correlacionadas como 1.000 independentes. Com o fator de inflação do modelo base, 1.000 observações brutas valem (recálculo no log `sim_dependencia.log`, secção D):

| | n bruto | `n_efetivo` | IC 95% de Wilson (`p̂ = 0,57`) | Largura | Exclui `p* = 55,56%`? |
|---|---|---:|---|---|---|
| Ingênuo (V2) | 1.000 | 1.000 (suposto) | [53,91%, 60,04%] | 6,13 pp | Não (já não exclui) |
| Modelo base | 1.000 | **91** | [46,75%, 66,68%] | **19,94 pp** | Não |
| Conservador | 1.000 | **67** | [45,09%, 68,16%] | **23,07 pp** | Não |

O exemplo que mostra a inversão de decisão usa `p̂ = 0,60` (o caso da V2 §2.3.3, exemplo A):

| | n | IC 95% de Wilson (`p̂ = 0,60`) | Exclui `p* = 55,56%`? |
|---|---|---|---|
| Ingênuo | 1.000 | [56,93%, 62,99%] | **Sim** — pareceria vantagem |
| Modelo base (`n_eff` = 91) | 91 | [49,73%, 69,46%] | **Não** |
| Conservador (`n_eff` = 67) | 67 | [48,04%, 70,88%] | **Não** |

**O IC ingênuo é 3,25× mais estreito que o correto no modelo base (6,06 pp vs. 19,74 pp) e 3,76× no conservador.** Um candidato com `p̂ = 60%` em 1.000 apostas sobrepostas pareceria excluir o breakeven com folga — e não exclui nada: o limite inferior correto (49,7%) está 5,8 pp **abaixo** do breakeven. O mesmo vale para a precisão de `f_flip` (a justificativa do C-OP1):

| | n | IC 95% de Wilson (`f̂ = 8%`) | Largura |
|---|---|---|---|
| Ingênuo (V2) | 1.000 | [6,47%, 9,85%] | 3,37 pp |
| Modelo base | 91 efetivos | [3,98%, 15,42%] | 11,44 pp |
| Conservador | 67 efetivos | [3,56%, 16,99%] | 13,43 pp |

Em termos de custo de divergência (§1, fator adverso total): o IC de `f_flip` com `n_eff = 91` implica `C_div` entre 3,98 pp e 15,42 pp — uma incerteza de 11,4 pp sobre um custo que a margem total tenta conter em ~10 pp. **O C-OP1, como escrito (1.000 pontos brutos), não entrega a precisão que sua própria justificativa promete — por fator ~11 no tamanho efetivo.**

Reprodução adicional (esta missão, `sim_cobertura_piloto.py`, R=500, 30 dias): o Wilson ingênuo cobre o valor verdadeiro em apenas **37,4%** das réplicas para um IC 90% nominal no cenário S0 (V2 §4.3: 37,5% — reproduzido), com largura 0,0142 em EV (V2: 0,0079 em `p_cond` — idêntico após a conversão ×1,8). Ver §4 para o estudo completo.

## 2.3 Como calcular o tamanho efetivo e o IC adequado sob dependência

**Método recomendado: variância do estimador sob dependência, estimada por correlograma + bootstrap por blocos — com o estudo de cobertura (§4) como juiz.**

1. **`n_efetivo` por soma das autocorrelações (diagnóstico, não veredito).** Estimar `ρ̂_k = Corr(Y_t, Y_{t+k})` nos dados de desenvolvimento (ou do forward, descritivamente) por lag até 30 dias, com IC por lag; então `n_efetivo = n / [1 + 2·Σ_{k≥1} (1 − k/n)·ρ̂_k]`, truncando a soma onde `ρ̂_k` deixa de ser distinguível de zero (critério pré-registrado: IC exclui 0 ou impacto na variância > 5% — V2 §4.2.1 C1). Limites: o correlograma estimado tem variância própria; com `n_efetivo` pequeno, a estimativa de `ρ̂_k` para lags longos é ruidosa; e o método supõe estacionariedade fraca da série de desfechos. Por isso ele **descreve** a dependência, mas o IC decisório vem do item 2.
2. **IC decisório: bootstrap por blocos na escala de dependência demonstrada** (V2 §4.2, critérios C1–C6). Unidade: bloco de tempo de entrada; estatística: EV por aposta (`r_i`) ou taxa de acerto; percentil 5/95 com `n_resamples ≥ 10.000`. O tamanho do bloco é decidido pelo estudo de cobertura (§4): o bloco deve exceder a maior escala com autocorrelação material (C1) **e** haver `B ≥ 30` blocos (C2). O mês (B=12 em 12 meses) não cumpre C2 — ver §2.4.
3. **Sensibilidade obrigatória: subamostra não-sobreposta + Wilson** (V2 §4.2 método (j)): 1 aposta a cada 15 min, IC de Wilson sobre as `n/15` apostas espaçadas. É um **limite inferior** de incerteza (vale sob independência residual; se regimes persistirem, nem ele é válido), não o IC decisório. Nesta missão, a subamostra recupera a cobertura nominal em S0–S3 (ver §4.3.1 e a divergência DV-A3, §10.5: o rascunho cita 90,8–91,4%, mas o CSV regista 89,8% em S2) mas **falha** sob regime (S4: 72,6%; S7: 19,6% — CSV `sim_cobertura_piloto.csv`) — ela corrige a sobreposição, não o regime.
4. **O que ainda precisa ser validado pelo estudo de cobertura (§4.4 da V2, executado em versão reduzida na §4):** qual tamanho de bloco cumpre cobertura 87–93% e falso positivo ≤ 7,5% em **todos** os cenários, incluindo os adversariais (S4–S7); se nenhum bloco cumprir, o plano B do §4.5 (bloco maior, bootstrap estacionário ou inferência por subamostra + mais meses). Até o estudo completo (R ≥ 1.000, 12 meses, 9 cenários), nenhum IC dependência-ciente pode ser citado como validado.

## 2.4 Requisitos recalculados (C-OP1 e C-OP2)

**Princípio: o requisito é expresso em observações efetivas e em blocos/calendário, nunca em contagem bruta.** Dois requisitos distintos, que a V2 funde num só "1.000 pontos":

**(A) Precisão da divergência (o que o C-OP1 realmente justifica).** Para o IC 95% de `f_flip ≈ 8%` ter meia-largura de ±1,7 pp (a precisão citada na justificativa do C-OP1), é preciso `n_efetivo ≈ 1.000` (aproximação normal: `n = z²·p(1−p)/hw² = 978`; Wilson exato: n=1.000 dá [6,47%, 9,85%]). Em observações brutas:

| | `n_efetivo` exigido | Brutas (base, ×10,99) | Brutas (conservador, ×15) |
|---|---|---:|---:|---:|
| Precisão `f_flip` ±1,7 pp | 1.000 | **10.991** | **15.000** |

Em calendário, depende do **quadro de amostragem** — que a V2 não especifica e que precisa ser fixado (é a maior ambiguidade do C-OP1):

| Quadro de amostragem | 10.991 brutas | 15.000 brutas |
|---|---:|---:|
| Observação contínua 1/min (1.440/dia) | 7,6 dias | 10,4 dias |
| Pontos não-sobrepostos 1/15 min (96/dia) | 114 dias | 156 dias |
| Sinais do candidato ~5/dia | 2.198 dias (**6,0 anos**) | 3.000 dias (**8,2 anos**) |

Se "pontos de decisão" forem os instantes observados continuamente (cada minuto é um instante em que uma decisão *poderia* ser tomada), o requisito é barato (8–11 dias). Se forem só os sinais do candidato (~5/dia), é **inalcançável em 6 meses** — e o C-OP1 como escrito seria insatisfazível por construção. **O C-OP1 reescrito deve declarar o quadro de amostragem.** Recomendação: observação contínua (todos os minutos em que o candidato *poderia* decidir, com os 4 preços) para a medição de divergência — e contagem separada para os trades do candidato.

**(B) Poder do teste de EV operacional (o que o C-OP3 exige, mas o C-OP1 não cobre).** Detectar `p_cond = 58%` vs. `p* = 55,56%` com poder 80% a alfa 5% unilateral exige **2.551 apostas independentes** (exato, verificado em `sim_dependencia.py`, secção C: n=2.551 → poder 0,8012; n=2.543 → 0,7943, abaixo de 80%; V2 §4.7.1 — confere; aproximação normal 2.543; bicaudal 3.240, poder 0,8006). Em brutas:

| | `n_efetivo` exigido | Brutas (base) | Brutas (conservador) |
|---|---|---:|---:|---:|
| Poder 80% (58% vs 55,56%) | 2.551 | **28.038** | **38.265** |

Em calendário a 5 trades/dia do candidato: **15,4 anos** (base) — o teste de EV operacional sobre os trades do candidato, em 12 meses de forward (1.825 trades, `n_efetivo ≈ 166` base / 122 conservador), tem poder próximo do alfa para a vantagem realista de 2,4 pp. **Conclusão honesta: com a frequência plausível de sinais do candidato, o veredito operacional B6b será quase sempre "SEM PODER-OPERACIONAL", não aprovação ou reprovação — a menos que (i) o candidato opere com frequência muito maior, (ii) a vantagem real seja muito maior que 2,4 pp, ou (iii) o critério aceite explicitamente o veredito por subamostra espaçada com o preço declarado de descartar 14/15 das apostas (V2 §4.5, plano B3(ii)).** Nenhuma dessas três vias pode ser escolhida silenciosamente: é decisão de Kauã/Atlas, com os números acima na mesa.

**(C) C-OP2 — cobertura temporal.** A exigência "≥ 6 meses distintos" é insuficiente como está, por dois motivos: (i) 6 meses dão **6 blocos mensais**, 5× abaixo do piso de 30 blocos para quantis estáveis (V2 §4.2.1 C2) — com blocos semanais, 6 meses dão 26 blocos, ainda abaixo de 30; são necessários **≥ 30 semanas (≈ 7 meses)** para 30 blocos semanais, ou **≥ 30 meses** para 30 blocos mensais (incompatível com B5 em 12 meses — ver V2 §4.5 B3(iii)); (ii) "≥ 100 pontos por regime/sessão" está em pontos **brutos** — com `n_efetivo ≈ n/11`, 100 pontos brutos valem ~9 efetivos. **C-OP2 reescrito:** ≥ 12 meses distintos de observação (sobrepostos ao forward, como na V2) **e** ≥ 30 blocos do método decisório **e** ≥ 3 regimes com `n_efetivo ≥ 100` cada (≈ 1.100 pontos brutos por regime no modelo base) **e** todas as sessões operadas com `n_efetivo ≥ 100` cada. Se o método decisório for o bloco semanal, o piso de blocos exige ≥ 30 semanas — o que 12 meses cumprem com folga (52).

**Resumo dos requisitos recalculados (C-OP1/C-OP2):**

| Requisito | V2 (bruto) | Recalculado (efetivo + blocos + calendário) |
|---|---|---|
| C-OP1 (divergência) | ≥ 1.000 pontos | `n_efetivo ≥ 1.000` de pontos de decisão (quadro contínuo 1/min) = **10.991 brutas (base) / 15.000 (cons.)**, ≈ 8–11 dias de observação contínua |
| C-OP1 (trades do candidato) | — (não separado) | Se medido só nos sinais do candidato: **inalcançável em 6 meses** a 5/dia — declarar o quadro |
| C-OP2 (tempo) | ≥ 6 meses | **≥ 12 meses** distintos, sobrepostos ao forward, **e ≥ 30 blocos** do método decisório |
| C-OP2 (densidade) | ≥ 100 pontos/regime e sessão | `n_efetivo ≥ 100` por regime e por sessão (≈ 1.100 brutos cada, base) |
| C-OP3 (poder, interface) | IC inferior da EV > 0 | Exige `n_efetivo ≥ 2.551` = **28.038 brutas (base)**; a 5 trades/dia, o forward de 12 meses dá `n_efetivo ≈ 166` — veredito esperado: SEM PODER |

## 2.5 Decisão recomendada e alterações na V2

**Decisão recomendada (D2):** Reescrever C-OP1 e C-OP2 em observações efetivas (`n_efetivo` medido por correlograma, IC por bootstrap por blocos) e em blocos/calendário (≥ 12 meses e ≥ 30 blocos), declarando o quadro de amostragem da divergência e reconhecendo que o poder do teste operacional exige 2.551 observações efetivas — sem o que nenhum IC sobre contagem bruta pode sustentar veredito.

**Alterações necessárias na especificação V2:**

1. **C-OP1:** "≥ 1.000 pontos de decisão observados" → "`n_efetivo ≥ 1.000` de pontos de decisão observados (quadro de amostragem declarado: observação contínua 1/min), correspondendo a ≈ 11.000 pontos brutos no modelo base (15.000 no conservador)"; a justificativa de Wilson passa a citar os ICs com `n_efetivo` (§2.2).
2. **C-OP2:** "≥ 6 meses" → "≥ 12 meses distintos, sobrepostos ao forward, com ≥ 30 blocos do método decisório"; "≥ 100 pontos" → "`n_efetivo ≥ 100`" por regime e por sessão.
3. **C-OP3 (interface):** acrescentar o piso de poder `n_efetivo ≥ 2.551` (28.038 brutas, base) como condição de **poder** do teste — abaixo dele, o status é SEM PODER-OPERACIONAL, não aprovação nem reprovação (V2 §5.8 caso (c)).
4. **V2 §4.1.3:** manter `n/11` (piso) e `n/15` (aproximação conservadora) com as hipóteses do modelo base declaradas ao lado (§2.1) e com a correção do valor n=150 (10,60 medido aqui vs. 10,22 na V2 — divergência a registrar).
5. **V2 §5.6:** o exemplo "n = 1.000 dá IC 6,5%–9,8%" passa a dizer "n_efetivo = 1.000"; o exemplo "110 trades num mês" (IC 4,36%–14,82% — reproduzido aqui) passa a citar `n_efetivo ≈ 10` e o IC correspondente, [~1%, ~40%] (Wilson com n=10, k=1: [0,2%, 40,4%] — ordem de grandeza, não precisão).
6. **Demais critérios que usam contagem bruta:** C-OP5 ("≥ 2/3 dos meses", mês com < 30 pontos = "sem avaliação") passa a usar `n_efetivo` por mês e o piso de 30 passa a ser em observações efetivas; B4-3/F1 ("≥ 30 trades descritivos") mantém-se como **descritivo**, com o rótulo "sem validade estatística" e a nota de que 30 brutas sobrepostas valem `n_efetivo ≈ 2,7`.

**Números mais importantes (executados, salvo indicação):** correlação lag-1 **0,766** reproduzida (empírico 0,7663); `Σρ_k = 4,9955`, fator de inflação **10,99** → `n_efetivo = n/11` confirmado, `n/15` conservador por 1,36×; 1.000 brutas = **91 efetivas** (base) / **67** (conservador); Wilson 95% com `p̂ = 0,60`: [56,93%, 62,99%] com n=1.000 vs. **[49,73%, 69,46%]** com `n_eff` = 91 (inversão de decisão); poder exato **2.551** independentes = **28.038** brutas (base); candidato a 5/dia em 12 meses: `n_efetivo ≈ 166`.

---

# 3. R1 binário

*Fonte primária: `docs/v2.1/drafts/sec3_r1.md`. Simulações **executadas** nesta missão: `docs/v2.1/scripts/sim_r1_nulos.py` (46,5 s; log `docs/v2.1/logs/sim_r1_nulos.log`; CSVs `docs/v2.1/results/sim_r1_nulos.csv` e `sim_r1_nulos_detalhe.csv`). Ambiente: Python 3.12.3, numpy 2.5.5, `~/workspace/orion/.venv/bin/python`. Nenhum dado real de mercado (séries sintéticas). Nenhuma implementação no sistema de produção, nenhum acesso ao holdout.*

## 3.1 O que está em questão

A V2 §2.2 especifica o gerador do R1 binário (`strategies/r1_binary.py`, proposto): sorteio uniforme **com reposição** de instantes de entrada, estratificado por bloco-dia, com o multiconjunto de direções e payouts embaralhado dentro do bloco. A V2 §2.2.5 item 3 registra como limitação conhecida que o método **não preserva a autocorrelação da sequência de sinais** ("se a hipótese for que a rajada em si carrega a informação, o teste adequado é outro (permutação de blocos de sinais — questão aberta para a fase B)"). O Atlas aponta o problema com mais força: o sorteio com reposição permite sobreposição, mas **destrói a sequência temporal e os agrupamentos dos sinais** — pode comparar a estratégia com uma referência artificialmente diferente. Ele quer a comparação com alternativas que preservem os agrupamentos: deslocamento circular ou permutação de blocos.

**Confirmação prévia no código real (só leitura).** Verificado `strategies/r1.py:25-82` (`generate_random_entries`): ocupação por intervalo fechado `[entrada, entrada+d]`, pegada `d+1`, `ValueError` se a soma das pegadas excede `n_rows` — **nenhum parâmetro permite sobreposição**; e `learning/adapters.py:141-191` (`r1_eval`): estatística spot (retorno contínuo long-only com fee/slippage), chamada sem `try/except` em `learning/lab.py` (abortando o experimento sem registro — V2 §2.1.2(d) confirmada). A contradição da V1 (N-07 vs. §9.6) está confirmada no código: o gerador binário tem de ser novo. O que esta seção decide é **qual** gerador — entre os três candidatos abaixo — produz um nulo justo.

## 3.2 Os três métodos comparados

| Método | Sorteio | Preserva | Destrói |
|---|---|---|---|
| **(a) Uniforme com reposição por bloco-dia** (V2 §2.2.6) | Cada aposta observada é re-sorteada uniformemente dentro do mesmo dia, com reposição; direções e payouts embaralhados dentro do dia | Contagem por dia (exata); multiconjuntos de direção e payout por dia; sobreposição (por reposição) | **Ordem e rajadas dentro do dia**; alinhamento sinal→instante; associação instante→payout individual |
| **(b) Deslocamento circular** | Um único offset aleatório `k` aplicado a **toda** a sequência de sinais: `entrada* = (entrada + k) mod (T−D)`; direções e payouts viajam com o sinal | **Tudo na sequência**: ordem, rajadas, espaçamentos, sobreposição, contagens por dia (a menos da borda de wrap), autocorrelação do sinal | Só o alinhamento sinal→preço (é exatamente o que o teste deve destruir); o offset pode cruzar fronteiras de regime/dia |
| **(c) Permutação de blocos-dia** | Os blocos-dia inteiros de sinais são embaralhados: os sinais do dia `d` vão para o dia `π(d)`, preservando horários relativos intra-dia; direções e payouts viajam com o sinal | Rajadas e estrutura **intra-dia**; contagem por dia (como multiconjunto de dias); sobreposição intra-dia | Alinhamento entre dias (regime do dia, deriva do dia); associação dia→sinais |

Variante de payout testada para (a) e (c): **shuffle** (multiconjunto embaralhado, como na V2 §2.2.4) vs. **payout do instante** (o `q` da réplica é o payout do instante sorteado, não o da aposta original). Para (b) o payout é sempre o do novo instante (o payout viaja com o sinal, mas o sinal mudou de instante — ver §3.5).

## 3.3 Desenho das simulações (executadas)

- **Série:** 10 dias M1 (`T = 14.415 min`, expiração `D = 15 min`, `N_ELIG = 14.400` para que a permutação de dias preserve a elegibilidade).
- **Estratégia-teste (sem habilidade, em todos os cenários):** sinais CALL sempre, em rajadas (Markov: `P(sinal|anterior) = 0,6`, `P(sinal|~anterior) = 0,03` — taxa estacionária ~7%, ~1.000 sinais/10 dias, autocorrelação lag-1 do indicador de sinal ≈ 0,54, até 15 simultâneos). Os sinais são independentes dos retornos futuros por construção — é um nulo verdadeiro.
- **Cenários nulos:** **S-N1 (nulo puro):** passeio aleatório, drift 0, payout fixo 0,80; `EV_verdadeira = −0,10/aposta`. **S-N2 (clustering de volatilidade):** `σ_t` Markov 2 estados (calmo 0,5 / tempestade 2,0; durações médias 1 dia / 6 h); sinais mais frequentes na tempestade (0,20 vs. 0,02/min) + rajadas; drift 0; payout fixo 0,80. **S-N3 (covariância payout × acerto):** episódios de drift Markov (6 h; +0,20 / −0,20 / 0); payout do instante `q = 1,00` em episódio de alta, `0,60` em queda, `0,80` plano; `Cov(p,q) ≠ 0` por construção (a CALL acerta mais quando o payout é maior); `EV_verdadeira ≈ −0,065/aposta`.
- **R1 por dataset:** `N_rep = 200` réplicas; p-valor `(1 + #{EV_rep ≥ EV_obs})/(1 + 200)`, unilateral superior; estatística EV por aposta em stakes.
- **Réplicas de datasets:** `R_ds = 100` por cenário (erro padrão da taxa de falso positivo a 5%: 2,2 pp; IC 95% de Wilson para 5/100: [2,0%, 11,2%]; para 16/100: [10,1%, 24,4%]). Seeds: mestra 7; dataset `d` do cenário `s` usa `seed = 7 + 100·s + d`. Comando: `python docs/v2.1/scripts/sim_r1_nulos.py`.

**Ressalva de precisão (preservada — ver §10):** `R_ds = 100` dá erro padrão de **±2,2 pp** na taxa de falso positivo — suficiente para condenar o sorteio uniforme, insuficiente para distinguir deslocamento circular de permutação de blocos; falta repetir com `R_ds ≥ 500`, cenário de regime longo (5 dias) e seleção AR(1) (§3.7).

## 3.4 Resultados — taxa de falso positivo e uniformidade dos p-valores

Fonte: `docs/v2.1/results/sim_r1_nulos.csv` (conferido contra `docs/v2.1/logs/sim_r1_nulos.log`).

| Cenário | Método | FP empírica (p < 0,05) | p médio | KS vs. uniforme (D; crit. 0,136) |
|---|---|---:|---:|---|
| S-N1 (puro) | (a) uniforme + shuffle | **0,16** | 0,500 | 0,126 (não rejeita) |
| S-N1 | (a) uniforme + instante | **0,17** | 0,507 | 0,125 (não rejeita) |
| S-N1 | **(b) circular** | **0,05** | 0,503 | 0,069 |
| S-N1 | **(c) blocos-dia + shuffle** | **0,04** | 0,504 | 0,059 |
| S-N1 | **(c) blocos-dia + instante** | **0,04** | 0,504 | 0,058 |
| S-N2 (vol) | (a) uniforme + shuffle | **0,13** | 0,518 | **0,151 (rejeita)** |
| S-N2 | (a) uniforme + instante | **0,15** | 0,519 | **0,156 (rejeita)** |
| S-N2 | **(b) circular** | **0,03** | 0,498 | 0,074 |
| S-N2 | **(c) blocos-dia + shuffle** | **0,02** | 0,495 | 0,074 |
| S-N2 | **(c) blocos-dia + instante** | **0,02** | 0,500 | 0,075 |
| S-N3 (payout) | (a) uniforme + shuffle | **0,31** | 0,360 | **0,291 (rejeita)** |
| S-N3 | (a) uniforme + instante | **0,16** | 0,527 | **0,166 (rejeita)** |
| S-N3 | **(b) circular** | **0,06** | 0,512 | 0,106 |
| S-N3 | (c) blocos-dia + shuffle | **0,18** | 0,323 | **0,277 (rejeita)** |
| S-N3 | **(c) blocos-dia + instante** | **0,06** | 0,506 | 0,066 |

**Leitura:**

1. **O método (a) da V2 fabrica significância sob o nulo.** FP de 16–17% no nulo puro (3,2× o alfa nominal de 5%; IC 95% [10%, 24%] — exclui 5%) e 13–15% sob clustering de volatilidade, com o teste KS rejeitando a uniformidade dos p-valores em S-N2. O mecanismo é exatamente o que a V2 §2.2.5 item 3 registra como limitação: o sorteio uniforme destrói as rajadas. Diagnóstico estrutural (1 dataset S-N2, n=1.181 sinais): autocorrelação lag-1 do indicador de sinal observada **0,543**; réplicas (a): **0,071**; réplicas (b)/(c): **0,543** (preservada exatamente). Máximo de simultâneos: observado 15; (a): 9,6; (b)/(c): 15,0. Réplicas sem rajadas têm **menos sobreposição efetiva** e, por isso, uma distribuição nula de EV **mais estreita** que a da estratégia real: a EV observada cai nas caudas com frequência demais — e o p-valor mente. O p médio de (a) continua ~0,50 (a distribuição é simétrica), mas é **superdispersa** (forma de U): o teste KS com R_ds=100 nem sempre rejeita, mas a FP o condena.
2. **(b) e (c) são justos nos três cenários.** FP de 0,02–0,06 em todos os cenários (todos compatíveis com 5% dado R_ds=100), p médio 0,495–0,512, KS nunca rejeita. Preservar a sequência (b) ou os blocos (c) preserva a variância nula correta.
3. **O payout embaralhado é um segundo viés, independente.** Em S-N3, (a)+shuffle tem FP **0,31** e p médio 0,360 (o nulo está deslocado: as réplicas têm EV centrada no payout médio, não na EV verdadeira com `Cov(p,q)`); (c)+shuffle tem FP 0,18. Com **payout do instante**, (a) cai para 0,16 (resta só o viés das rajadas) e (c) cai para 0,06. **As duas correções são necessárias e independentes:** preservar rajadas **e** associar o payout ao instante sorteado. Embaralhar o multiconjunto de payouts (V2 §2.2.4) só é inofensivo se `Cov(p,q) = 0` — hipótese empírica que a V2 §4.6.2 já proíbe assumir sem testar.

## 3.5 Como associar o payout ao instante sorteado

- **Sortear o instante e manter o payout do instante original: errado.** É o que o shuffle faz: o payout viaja com a aposta original, não com o instante sorteado. Se o payout varia com horário/volatilidade (e a probabilidade de acerto também varia com elas), o shuffle quebra `Cov(p,q)` e desloca o centro da distribuição nula (S-N3: p médio 0,360 em vez de 0,50; FP 0,31).
- **Sortear o instante e tomar o payout do instante sorteado: correto.** O payout é uma propriedade do **instante** (o que a corretora oferecia naquele minuto), não da aposta. A réplica deve usar `q(entry*)`, o payout observado no instante sorteado — o que exige que o payout esteja registrado por minuto (ou por instante elegível), não só por aposta observada. Em S-N3, essa escolha sozinha reduz a FP de (c) de 0,18 para 0,06 e a de (a) de 0,31 para 0,16.
- **Deslocamento circular (b):** o payout viaja com o sinal deslocado, mas o sinal mudou de instante — o payout que viaja é o do instante **original**. Para (b) ser correto em S-N3, é preciso **reatribuir** o payout pelo novo instante (`q(entry*)`), como implementado aqui (FP 0,06). A variante "payout viaja com o sinal" em (b) equivale ao shuffle (q independente do novo instante) e herdaria o viés — não foi executada separadamente porque o mecanismo é o mesmo demonstrado em (a)/(c)+shuffle, mas fica registrado: **em nenhum método o payout pode viajar com a aposta original.**
- **Consequência para o contrato de dados:** o R1 binário precisa de uma série de payout por instante (`q(t)` por minuto elegível, V2 §3.4.3/§3.4.4), não só do `q_i` por aposta observada. Sem `q(t)`, o payout-do-instante é inexequível — e o R1 fica restrito a células de payout aproximadamente constante, com a restrição registrada.

## 3.6 Preservação comparada (resumo)

| Elemento | (a) uniforme | (b) circular | (c) blocos-dia |
|---|---|---|---|
| Frequência global de sinais | Exata (por construção) | Exata | Exata |
| Frequência por dia | Exata (estratificada) | Aproximada (wrap na borda) | Exata (como multiconjunto) |
| Direção CALL/PUT por dia | Exata (multiconjunto/dia) | Exata (viaja com o sinal) | Exata (viaja com o sinal) |
| Payout (multiconjunto) | Exato | — (usa `q` do novo instante) | Exato se shuffle; `q` do instante se instante |
| Rajadas / autocorrelação do sinal | **Destruída** (ac1 0,54 → 0,07) | **Preservada** (0,54) | **Preservada** (0,54) |
| Sobreposição / max. simultâneos | Subestimada (15 → 9,6) | Preservada (15) | Preservada (15) |
| Alinhamento sinal→preço | Destruído (é o teste) | Destruído (é o teste) | Destruído (é o teste) |
| Dependência entre dias | Destruída (sorteio intra-dia) | Preservada (sequência intacta) | **Destruída** (dias embaralhados) |
| Validade do nulo (FP medida) | **Injusto (13–31%)** | **Justo (3–6%)** | **Justo com payout-do-instante (2–6%); injusto com shuffle sob `Cov(p,q)≠0` (18%)** |

Limite de (c): se a dependência relevante viver **entre** dias (regime de dias, deriva persistente), a permutação de dias destrói parte da estrutura — o nulo fica mais estreito que o justo. Neste estudo, com regimes de 6 h (intra-dia), (c) passou; com regimes de 5 dias, (c) pode falhar como (a) falha aqui — é o teste a fazer antes de congelar (ver §3.7). Limite de (b): o offset único move todos os sinais juntos — se o offset cair numa região de regime diferente, a réplica inteira vive noutro regime; com `R_ds` grande isso se equilibra, mas cada réplica individual é "a estratégia noutro período". (b) e (c) são complementares: (b) preserva tudo exceto o alinhamento global; (c) preserva a estrutura intra-dia e destrói a inter-dia.

## 3.7 Decisão recomendada e o que falta demonstrar

**Decisão recomendada (D3):** Adotar o deslocamento circular (b) como método primário do R1 binário e a permutação de blocos-dia com payout do instante (c') como sensibilidade obrigatória, descartando o sorteio uniforme com reposição (a) da V2 como gerador decisório, e exigindo payout do instante sorteado em qualquer método.

**Alterações necessárias na especificação V2:**

1. **V2 §2.2.4/§2.2.6:** substituir o gerador canônico (a) por (b) como primário e (c') como sensibilidade; (a) passa a "método de contraste (não decisório)". A invariante "frequência por bloco exata" passa a ser "sequência de sinais preservada (ordem, rajadas, espaçamentos)".
2. **V2 §2.2.4 (payout):** substituir "multiconjunto de payouts embaralhado" por "payout do instante sorteado `q(entry*)`"; registrar o requisito de série `q(t)` por instante elegível (§3.5).
3. **V2 §2.2.5 item 3:** a limitação das rajadas deixa de ser "conhecida e aceita" e passa a ser o motivo da troca de gerador, com os números desta seção (FP 0,16–0,17 no nulo puro).
4. **V2 §2.6 caso 4:** o critério "p-valor ~uniforme em 200 repetições" passa a ser o teste de aceitação do gerador (FP empírica a 5% + KS), executado nos três cenários nulos desta seção antes do congelamento.

**O que ainda precisa ser demonstrado antes de congelar o R1:** (i) repetir o estudo com `R_ds ≥ 500` e `N_rep ≥ 1.000` (esta missão: 100 e 200 — a precisão da FP é ±2,2 pp, suficiente para condenar (a), insuficiente para distinguir (b) de (c)); (ii) cenário com regime longo (5 dias, S7 da V2 §4.4.2) para testar (c) onde ela pode falhar; (iii) cenário com seleção de apostas (sinal AR(1) com limiar, V2 §4.4.1) — sinais que só ocorrem quando o sinal é forte; (iv) equivalência entre (b) e (c') em células reais de desenvolvimento (mesmos dados, mesmos N, p-valores dentro de tolerância pré-registrada); (v) o custo computacional de (b)/(c') em `n` de M1 (a linearidade `O(n)` por réplica mantém-se — o sorteio é substituído, não acrescentado).

**Números mais importantes (executados aqui):** FP no nulo puro: (a) **0,16–0,17**, (b) **0,05**, (c) **0,04** (alfa nominal 5%, `R_ds` = 100, `N_rep` = 200); sob clustering de volatilidade: (a) 0,13–0,15 (KS rejeita uniformidade), (b) 0,03, (c) 0,02; sob `Cov(p,q) ≠ 0`: (a)+shuffle **0,31**, (c)+shuffle 0,18, (c)+instante **0,06**, (b) **0,06**; rajadas: ac1 do sinal 0,543 observada vs. 0,071 nas réplicas (a) vs. 0,543 em (b)/(c).

---

# 4. Reexecução das simulações

*Fonte primária: `docs/v2.1/drafts/sec4_sims.md`. Simulações **executadas** nesta missão: `docs/v2.1/scripts/sim_dependencia.py` (4,3 s) e `docs/v2.1/scripts/sim_cobertura_piloto.py` (29,4 s); logs `docs/v2.1/logs/sim_dependencia.log` e `sim_cobertura_piloto.log`; CSVs `docs/v2.1/results/sim_dependencia_*.csv` e `sim_cobertura_piloto*.csv`. Ambiente: Python 3.12.3, numpy 2.5.5, `~/workspace/orion/.venv/bin/python`. Seed mestra: **7** (mesma convenção do spot).*

## 4.1 Os scripts originais não existem — declaração

Busca executada em 09/12/2026 em `docs/` e em todo o repositório (excluído `.venv`): **não existe `sim_dependencia.py` nem `sim_cobertura_piloto.py`** em lugar nenhum. A V2 §4 afirma que "todos os números citados como 'medidos' nesta seção vêm desses dois scripts", e o Apêndice da V2 registra honestamente que o montador **não** os re-executou. Consequência: até esta missão, correlações, cobertura do piloto e resultados de Monte Carlo da V2 §4 eram números **reportados, não reproduzidos**. Os scripts desta seção são **recriações** a partir das fórmulas e do desenho escrito da V2 §4/§4.4 — o que foi reproduzido (fórmulas, desenho, parâmetros) está identificado abaixo; o que foi reconstruído (código, sementes, escolhas de implementação) também. Os scripts são material de análise do adendo, não código de produção.

## 4.2 Recálculo independente das fórmulas analíticas da V2 §4

| Afirmação da V2 | Verificação | Resultado |
|---|---|---|
| Corr. lag-1 `= (2/π)·arcsin(14/15) = 0,766` | Recálculo analítico + Monte Carlo (4.000 caminhos × 3.000 min) | **Confere.** Analítico 0,7662; empírico **0,7663** (V2: 0,7663) |
| Correlações lag 2/5/10/14 | Idem | **Conferem até a 4ª casa:** 0,6674 / 0,4647 / 0,2161 / 0,0418 (idênticas às da V2) |
| Corr. lag 15 e 30 = 0 | Idem | Confere: −0,0006 e 0,0011 (V2: idênticos) |
| `p_cond` empírico = 0,4994 | Idem | **Confere exatamente: 0,4994** |
| `Σρ_k = 4,996`, fator 10,99, `n_eff = n/11` (D=15) | Soma exata | **Confere:** `Σρ_k = 4,9955`, fator **10,9911** |
| Tabela D=5/10/30/60 (3,78 / 7,38 / 21,87 / 43,65) | Soma exata | **Confere integralmente** (3,7803 / 7,3755 / 21,8676 / 43,6522) |
| Inflação da variância n=150 → 10,22; n=1500 → 10,73 | Monte Carlo (janelas de n apostas) | **Parcial:** n=1500 → **10,74** (confere); n=150 → **10,60** (previsto finito 10,65) vs. **10,22** da V2 — **divergência de 0,38, não reproduzida**. Provável diferença de janelamento/semente do piloto original; não altera nenhuma conclusão, mas o valor 10,22 não deve ser citado como reproduzido |
| Apostas não-sobrepostas: corr. lag-1 ≈ 0 | Monte Carlo (1/15 min) | Confere: 0,0010 |
| Poder exato: n = 2.551 (58% vs. 55,56%, poder 80%, alfa 5% unil.) | Binomial exato (via `lgamma`) | **Confere:** n=2.551 → poder **0,8012** (n=2.543 → 0,7943, abaixo de 80%) |
| Poder bicaudal: n ≈ 3.240 | Idem | Confere: n=3.240 → poder 0,8006 |
| `n_bruto` = 28.038 (base) / 38.265 (cons.) | 2.551 × 10,99 / × 15 | Confere: 28.038 / 38.265 |
| Wilson 80/1.000 → 6,47%–9,85% | Recálculo | **Confere** |
| Wilson 9/110 → 4,36%–14,82% | Recálculo | **Confere** (valor do montador no Apêndice da V2) |

**Resumo da §4.2: as fórmulas analíticas da V2 §4 estão corretas; o Monte Carlo de correlações reproduz os números da V2 até a 4ª casa decimal (inclusive `p_cond` = 0,4994). A única divergência analítica é o valor n=150 da inflação (10,60 aqui vs. 10,22 na V2).**

## 4.3 Estudo de cobertura — versão executada (REDUZIDA E DECLARADA)

O estudo completo do §4.4 da V2 (R = 1.000 por cenário e método, 12 meses por réplica, 9 cenários, ~10 métodos, 10.000 resamples) não foi executado aqui: o custo dominante é o bootstrap por réplica, e o tempo desta missão não comporta a versão completa com 12 meses. **O que segue é uma versão reduzida declarada — não o estudo completo — e não deve ser apresentada como tal.** Em particular, **o bootstrap mensal não foi testado** (só 1 bloco em 30 dias — ver §10).

| Parâmetro | V2 §4.4 (completo) | Executado aqui |
|---|---|---|
| Réplicas R | ≥ 1.000 (2.000 em S3) | **500** (erro padrão da cobertura 1,34 pp; do FP 0,97 pp) |
| Horizonte T por réplica | 12 meses (525.600 min) | **30 dias (43.200 min)**, como o piloto §4.3 |
| Cenários | S0–S8 (9) | **S0, S2, S3, S4, S7 (5)** — faltam S1 (payout variável), S5 (seleção AR(1)), S6 (GARCH+regime), S8 (empates por tick) |
| Métodos | (a)–(j) (~10) | **5:** Wilson ingênuo, Wilson/subamostra não-sobreposta, BB dia, BB 6h, BB semana |
| Resamples bootstrap | ≥ 10.000 | **2.000** (como o piloto) |
| Estatística / IC | EV por aposta, IC 90% | Idem (percentil 5/95 por blocos de entrada) |

Geradores (V2 §4.4.1): passeio aleatório por minuto, `σ = 1`, CALL a cada minuto, expiração 15 min, payout fixo `q = 0,80`. S0: `μ = 0` (p=0,5; EV=−0,10). S2: `μ` tal que p=0,58 (EV=+0,044). S3: `μ` tal que p=p*=0,5556 (EV=0 — o caso limiar). S4: drift Markov ±0,10, duração média 4 h. S7: drift Markov ±0,10, duração média 5 dias. Seeds: mestra 7; réplica `r` do cenário `c` usa `seed = 7 + 1000·c + r`.

### 4.3.1 Resultados: cobertura empírica do IC 90% e falso positivo

Fonte: `docs/v2.1/results/sim_cobertura_piloto.csv` (conferido contra `docs/v2.1/logs/sim_cobertura_piloto.log`).

| Cenário | Método | Cobertura | FP (`IC_inf(EV) > 0`) | Largura média (EV) |
|---|---|---:|---:|---:|
| S0 (nulo) | Wilson ingênuo | **0,374** | 0,000 | 0,0142 |
| S0 | Wilson/subamostra (1/15) | 0,914 | 0,000 | 0,0551 |
| S0 | BB dia (30 blocos) | 0,908 | 0,000 | 0,0461 |
| S0 | BB 6h (120 blocos) | 0,908 | 0,000 | 0,0467 |
| S0 | BB semana (5 blocos) | 0,782 | 0,000 | 0,0399 |
| S2 (vantagem) | Wilson ingênuo | 0,392 | (poder) 0,994 | 0,0141 |
| S2 | Wilson/subamostra | 0,898 | 0,840 | 0,0544 |
| S2 | BB dia | 0,878 | 0,932 | 0,0453 |
| S2 | BB 6h | 0,892 | 0,936 | 0,0458 |
| S2 | BB semana | 0,788 | 0,928 | 0,0396 |
| S3 (limiar EV=0) | Wilson ingênuo | 0,394 | **0,272** | 0,0142 |
| S3 | Wilson/subamostra | 0,908 | **0,038** | 0,0548 |
| S3 | BB dia | 0,888 | **0,066** | 0,0459 |
| S3 | BB 6h | 0,908 | **0,050** | 0,0463 |
| S3 | BB semana | 0,824 | **0,084** | 0,0416 |
| S4 (regime 4h) | Wilson ingênuo | 0,238 | 0,000 | 0,0142 |
| S4 | Wilson/subamostra | 0,726 | 0,000 | 0,0551 |
| S4 | BB dia | 0,876 | 0,000 | 0,0753 |
| S4 | BB 6h | 0,864 | 0,000 | 0,0702 |
| S4 | BB semana | 0,802 | 0,000 | 0,0676 |
| S7 (regime 5d) | Wilson ingênuo | 0,042 | **0,162** | 0,0141 |
| S7 | Wilson/subamostra | 0,196 | **0,120** | 0,0548 |
| S7 | BB dia | 0,516 | 0,060 | 0,1446 |
| S7 | BB 6h | 0,320 | 0,088 | 0,0855 |
| S7 | BB semana | 0,694 | 0,038 | 0,2406 |

### 4.3.2 O que reproduz o piloto da V2 — e o que não reproduz

**Reproduzido:** (i) Wilson ingênuo em S0: cobertura **0,374** (V2 §4.3: 0,375) — o IC ingênuo é destruído pela dependência, como previsto; (ii) **todas as larguras**: Wilson 0,0142 em EV = 0,0079 em `p_cond` × 1,8 (V2: 0,0079); subamostra 0,0551 = 0,0306 × 1,8 (V2: 0,0306); BB dia 0,0461 = 0,0256 × 1,8 (V2: 0,0256); BB 6h 0,0467 = 0,0260 × 1,8 (V2: 0,0260) — **as larguras do piloto reproduzem-se exatamente** (a menos da conversão EV ↔ `p_cond`); (iii) subamostra e BB 6h recuperam a cobertura nominal em S0 (0,914 / 0,908 vs. V2: 0,895 / 0,890 — dentro de ~1 erro padrão do piloto, R=200).

**NÃO reproduzido:** a cobertura do **BB dia em S0: 0,908 aqui vs. 0,855 na V2** — diferença de 5,3 pp, ou ~4 erros padrão do R=500 desta missão (1,34 pp) e ~2,5 do piloto (2,1 pp). Com as larguras idênticas (0,0461 vs. 0,0256×1,8), a diferença está na **implementação do bootstrap** (a V2 não registra se reamostrava blocos com reposição de (soma, contagem), se usava percentil simples ou BCa, nem a semente) ou no próprio piloto original. **Conclusão honesta: o número 0,855 do piloto da V2 para o BB dia não foi reproduzido e não pode ser citado como evidência — nem a favor nem contra o método.** O mesmo vale, por extensão, para todos os números de cobertura do piloto: as larguras reproduzem, as coberturas só parcialmente. O estudo completo (§4.4) é indispensável — e é ele, não o piloto, que decidirá o método.

**Leituras que a versão reduzida já sustenta:**
- A subamostra não-sobreposta corrige a **sobreposição**, não o **regime**: S0 0,914 e S3 0,908, mas S4 0,726 e S7 0,196. Ela é limite inferior de incerteza, nunca método decisório único.
- O BB dia e o BB 6h passam na faixa [87%, 93%] em S0–S3 (0,878–0,914), mas o BB 6h fica em 0,864 em S4 (abaixo de 87% por 0,6 pp — dentro do erro, R=500) e ambos falham em S7 — como a V2 prevê ("o método deve falhar aqui").
- Em S7 **nenhum** método passa (melhor: BB semana, 0,694, com largura 0,2406 — 17× a largura ingênua): regimes de 5 dias exigem blocos maiores que o dia e mais meses de forward. É o resultado que o plano B1 do §4.5 existe para tratar.
- **FP em S0/S4 é ~0 para todos os métodos porque `EV_verdadeira = −0,10` está longe de zero** (a 7 desvios-padrão da média): S0/S4 medem cobertura, não aprovação. O cenário que mede falso positivo de aprovação é **S3 (EV=0)** — e é nele que o Wilson ingênuo mostra FP **0,272** (5,4× o alfa nominal) contra 0,038–0,084 dos métodos dependência-cientes. **Correção de desenho para o estudo completo: reportar a FP por cenário e julgar o método pela FP em S3 (e S1), não pela FP agregada — e incluir variantes de S4/S7 com EV=0 (drift centrado no limiar) para medir FP sob regime.**
- Poder em S2: subamostra 0,840; BB dia 0,932; BB 6h 0,936 — os métodos de bloco não compram cobertura com perda relevante de poder.
- Consistência com a §2: o Wilson ingênuo em S0 (0,374) é o mesmo número citado na §2.2 (37,4% vs. 37,5% da V2); a cobertura da subamostra em S2 é 0,898 — ver DV-A3 (§10.5).

## 4.4 O limite de falso positivo de 7,5% — justificação ou substituição

A V2 §4.4.5 aprova o método decisório se a taxa empírica de falsos positivos for **≤ 7,5%** (1,5× o alfa nominal de 5%). O Atlas questiona: por que aceitar 7,5% quando o alfa é 5%? A análise abaixo (cálculo exato binomial, rascunho §4.4) mostra que o problema do critério da V2 não é o número 7,5% — é **aplicá-lo à estimativa pontual**.

**O critério pontual é frouxo na fronteira.** Com R réplicas, a taxa empírica `F̂P` tem erro padrão `√(0,05·0,95/R)` sob FP verdadeira de 5%. A probabilidade de um método com FP verdadeira **7,5%** passar no critério pontual (`F̂P ≤ 7,5%`) é:

| R | P(passar \| FP verdadeira 5%) | P(passar \| FP verdadeira 7,5%) |
|---:|---:|---:|
| 200 (piloto) | 0,956 | 0,568 |
| 500 | 0,992 | 0,510 |
| 1.000 | ~1,000 | **0,531** |
| 2.000 | ~1,000 | 0,522 |

Um método com FP verdadeira de 7,5% — 50% acima do nominal — passa no critério da V2 em **~53% dos estudos**, qualquer que seja R: o critério pontual não distingue 5% de 7,5% nem com R infinito (a fronteira é o próprio limiar). O número de réplicas necessário para distinguir 5% de 7,5% com poder 80% a alfa 5% (unilateral, aproximação normal) é **R ≈ 539** — mas "distinguir" exige um teste, não um limiar pontual.

**Critério proposto (substitui o pontual, preserva o número 7,5%):** exigir que o **limite superior do IC 95% (Wilson) da taxa empírica de falso positivo seja ≤ 7,5%**. Características operacionais (calculadas exatamente, binomial):

| R | P(passar \| FP verdadeira 5%) | P(passar \| FP verdadeira 6%) | P(passar \| FP verdadeira 7,5%) |
|---:|---:|---:|---:|
| 200 | 0,213 | 0,083 | 0,015 |
| 500 | 0,553 | 0,200 | 0,017 |
| 1.000 | 0,889 | 0,428 | 0,021 |
| 2.000 | **0,996** | 0,733 | **0,021** |

Com **R = 2.000**, um método com FP verdadeira de 5% passa em 99,6% dos estudos e um com 7,5% passa em 2,1% — o critério separa os dois casos com nitidez. Com R = 1.000, a separação já é boa (88,9% vs. 2,1%), mas um método bom tem 11% de chance de ser reprovado por azar do estudo — aceitável como conservador, não como ideal. **Recomendação: R ≥ 2.000 no cenário S3 (o mais sensível) e R ≥ 1.000 nos demais; critério de aceitação = limite superior do IC 95% da FP ≤ 7,5%.** O número 7,5% sobrevive — não mais como tolerância pontual, e sim como **teto do limite superior**: a taxa verdadeira pode estar até 7,5% com 95% de confiança, o que é a leitura honesta de "1,5× o alfa" como margem de incerteza do estudo, não como licença para 7,5% de fato.

**Observação sobre o critério alternativo "limite superior < 5%":** com 0 falsos positivos observados em R réplicas, o limite superior de Clopper-Pearson é `1 − 0,05^(1/R)` ≈ `3/R` (regra de três): R=1.000 → 0,30%; R=200 → 1,49%. Exigir o limite superior abaixo de 5% **reprova um método com FP verdadeira exatamente 5% em ~97,5% dos estudos** (só passa se a taxa observada ficar ~2,5% ou menos) — é um critério de **superioridade** (FP < 5% demonstrado), não de **não-inferioridade** (FP ≤ 5% compatível). Ele é defensável como padrão mais duro, mas muda a pergunta: passaria a exigir prova de que a FP é **menor** que o nominal, o que nenhum método com FP verdadeira = 5% consegue demonstrar com R factível. Não recomendado como critério de aceitação; útil como **relato** (reportar o limite superior ao lado da pontual).

**Cobertura:** manter a faixa [87%, 93%] para o IC 90% com R ≥ 1.000 (erro padrão 0,95 pp; a faixa fica a ~3,2 erros padrão de 90% — um método com cobertura verdadeira 90% raramente sai da faixa por acaso, como a V2 §4.4.3 já calcula; confere).

## 4.5 Decisão recomendada e alterações na V2

**Decisão recomendada (D4):** Congelar o desenho do estudo completo do §4.4 com R ≥ 2.000 em S3 (R ≥ 1.000 nos demais), T = 12 meses, 9 cenários, e o critério de falso positivo reformulado como limite superior do IC 95% ≤ 7,5% — sem aceitar nenhum método de bloco como decisório antes desse estudo.

**Alterações necessárias na especificação V2:**

1. **V2 §4.4.5:** substituir "falso positivo ≤ 7,5% (estimativa pontual)" por "limite superior do IC 95% (Wilson) da taxa empírica de falso positivo ≤ 7,5%, com R ≥ 2.000 em S3 e R ≥ 1.000 nos demais cenários de nulo".
2. **V2 §4.4.3:** R = 2.000 em S3 (era "recomendado se o custo permitir" — passa a obrigatório, pelos números da §4.4); registrar o custo medido antes de fixar R nos demais cenários.
3. **V2 §4.4.4 item 2:** reportar a FP **por cenário**, julgada em S3 (EV=0); acrescentar variantes de S4/S7 com EV=0 para medir FP sob regime; registrar que FP ≈ 0 em S0/S4/S7 com EV=−0,10 não é evidência de FP baixa.
4. **V2 §4.3 (piloto):** corrigir o status dos números — larguras reproduzidas exatamente; cobertura do BB dia **não** reproduzida (0,908 aqui vs. 0,855 na V2); valor n=150 da inflação (10,60 vs. 10,22) divergente. O piloto continua como evidência de executabilidade do desenho, não como evidência de cobertura de nenhum método.
5. **V2 §4.2.1 C3:** acrescentar que a cobertura deve ser demonstrada com o critério de FP do item 1 acima, e que o estudo completo é pré-requisito do congelamento do método em B3 (B3-6).

**O que ainda falta (não feito nesta missão):** o estudo completo — 12 meses, 9 cenários, R ≥ 1.000/2.000, 10.000 resamples, métodos (a)–(j) incluindo BB mensal, circular, estacionário, subsampling e BCa, e as variantes S1/S5/S6/S8. Estimativa de custo a medir antes de fixar R: o bootstrap domina o custo (≈ 6 s por cenário com R=500 e 2.000 resamples nesta máquina; escalar para R=1.000, 12 meses e 10.000 resamples multiplica por ~40× — vetorização por contagens agregadas por bloco, V2 §4.2, é pré-requisito).

**Números mais importantes (executados aqui):** correlações reproduzidas até a 4ª casa (lag-1 **0,7663**); `n_eff = n/10,99` confirmado; poder exato **2.551** confirmado; piloto reproduzido: Wilson ingênuo cobre **37,4%** (V2: 37,5%) e larguras exatas; BB dia **não** reproduzido (0,908 vs. 0,855); FP em S3: Wilson **0,272**, subamostra 0,038, BB dia 0,066, BB 6h 0,050; S7: nenhum método passa (melhor 0,694); critério proposto: limite superior do IC 95% da FP ≤ 7,5% com **R ≥ 2.000** em S3 (passa 99,6% se FP verdadeira é 5%, 2,1% se é 7,5%).

---

# 5. Coerência C-OP

*Fonte primária: `docs/v2.1/drafts/sec5_cop.md`. Trabalho exclusivamente documental e de álgebra; nenhuma implementação, nenhum acesso ao holdout. Base: V2 §5.4.1 (C-OP1–C-OP9), §5.5 (margem), §3.6 (modos do simulador), §4.6 (payout variável) e §2.4.1 (EV vs. taxa de acerto).*

## 5.1 O que C-OP3 e C-OP4 exigem segundo a V2 (transcrição fiel)

**C-OP3 — Teste primário: EV operacional por aposta** (V2 §5.4.1). Duas pernas conjuntivas: (3a) `IC_inf(EV_op) > 0`, com `EV_op = (1/n)·Σ r_i`, `r_i ∈ {+q_i, −1, 0}`, `q_i` = payout REALIZADO por aposta; IC por bootstrap por blocos na escala de dependência demonstrada. (3b) `IC_inf(p_op) > p*(q_p10) + margem_residual`, `margem_residual = 2 pp`, `q_p10` = percentil 10 do payout observado, `p*(q) = 1/(1+q)`. Justificativa da V2: "o teste primário é o EV, não a taxa de acerto contra um `p*` único — porque o payout varia por aposta. O `q_p10` impede que um payout médio favorável esconda as horas em que o payout cai."

**C-OP4 — Margem que sobrevive à divergência medida** (V2 §5.4.1): veredito só se `IC_inf(p_ref) > p* + M_total`, `M_total = 2 pp + C_div + C_payout + C_lat`, com cada termo **medido** em B6a/B6b (limite superior do IC 95%, não estimativa pontual). `C_payout = p*(q_p10) − p*(q_nominal)` (V2 §5.5.3); `C_div` pela fórmula da V2 §5.5.3 (ver §1 — corrigida); `C_lat` pela queda de `p_cond` na sensibilidade `t+1` (B3) ou na latência real medida (B6b).

**Ambiguidades declaradas antes da álgebra** (a V2 não as resolve): (i) C-OP4 escreve "`p*`" sem dizer a qual payout ele se refere — o exemplo do §5.5.3 usa `55,6% = p*(80%)`, isto é, `p*(q_nominal)`; adota-se essa leitura aqui e propõe-se fixá-la (§5.5). (ii) C-OP3 (3b) escreve "`p_op`" sem dizer se é `p_cond` ou `p_all` (V2 §1: com empates, as duas definições diferem) — outra leitura a fixar. (iii) A justificativa de C-OP4 cita "§5.5.4", que **não existe** (§5.5 tem 5.5.1–5.5.3) — confirmado na V2 (linha da tabela C-OP4, §5.4.1). (iv) B6b-2 fala em reavaliação "em modo-divergência (decisões do forward reavaliadas com preço real de corretora...)", mas no §3.6.2 o modo-divergência usa P2/P4 como **cenários**, e preço real de corretora é o **modo-corretora** (§3.6.3) — a reavaliação de B6b é, pela definição da própria V2, uma reavaliação em modo-corretora, não em modo-divergência (confirmado: a V2 §5.7 usa "Reavaliação em modo-divergência" para B6b).

## 5.2 Onde cada custo entra — álgebra dos critérios

Defina: `EV_ref` = EV em modo-referência (P1/P3, payout assumido); `EV_op` = EV com os 4 preços observados (P2/P4, `q_i` realizado). A reavaliação B6b-2 transforma cada decisão do forward: o desfecho muda (troca de `P1/P3` para `P2/P4`) e o payoff muda (troca de `q_nominal` para `q_i`). Logo, por aposta: `EV_op − EV_ref = [efeito divergência] + [efeito payout] + [efeito latência]`, onde o efeito latência entra porque `P2` é observado em `t_entrada_broker = t_decisão + latência` (V2 §3.1.2), e as decisões perdidas por latência saem da amostra (C-OP6). Tabela de incidência (✓ = o custo está dentro da estatística; M = o custo entra como margem somada ao limiar):

| Custo | C-OP3 (3a) EV_op | C-OP3 (3b) `p_op > p*(q_p10)+2pp` | C-OP4 `p_ref > p*+M_total` |
|---|---|---|---|
| Divergência (P2/P4 vs P1/P3) | ✓ (nas viradas medidas) | ✗ (não entra — `p_op` já é operacional, sem margem de divergência) | M (`C_div`) |
| Payout realizado (q_i vs q_nominal) | ✓ (por aposta, `r_i`) | M (usa `q_p10`, o pior decil, como se valesse p/ todas) | M (`C_payout = p*(q_p10) − p*(q_nominal)`) |
| Latência (P2 atrasado; decisões perdidas) | ✓ (P2 no instante real; perdidas fora da amostra) | ✗ | M (`C_lat`, da sensibilidade `t+1` ou da latência real) |
| Empates (tie rule, `e`) | ✓ (`r_i = 0`) | ? (p_op sem definição `p_cond`/`p_all` — ambíguo) | ✗ (não entra; `p*` ignora `e` — correto só p/ `p_cond`, V2 §1) |
| Margem residual 2 pp | ✗ | M (os 2 pp) | M (os 2 pp dentro de `M_total`) |

Separação referência/operacional: C-OP3 é um teste **operacional** (estatística calculada com P2/P4 e `q_i`); C-OP4 é um teste **de referência com margem prospectiva** (estatística `p_ref`, limiar inflado pelos custos medidos). Os dois testes usam dados diferentes e respondem perguntas diferentes — e é precisamente por isso que a conjunção deles precisa ser justificada, não presumida. **Consistência com a §1:** o `C_div` de C-OP4 é o `C_div` corrigido da §1 (limite superior do IC de `f_adv − f_fav`); com o exemplo-base, `M_total` é 14,25 pp (não 10,3 pp) e o limiar de C-OP4 é 69,8% (não 65,9%) — a §5.3 abaixo usa os números da V2 e, entre parênteses, os corrigidos.

## 5.3 Há dupla contagem? — demonstração

**Resposta curta: não há dupla contagem aritmética dentro de uma mesma estatística (nenhum custo é somado duas vezes ao mesmo número), mas há dupla imposição estrutural: o ajuste de payout pelo pior decil e a margem residual de 2 pp são exigidos duas vezes (uma em C-OP3 (3b), outra em C-OP4), e a perna (3b) de C-OP3 é um teste de estresse rotulado como parte do teste primário.**

**Demonstração 1 — o que NÃO é dupla contagem.** `C_div`, `C_payout` e `C_lat` não são somados a `EV_op`: a perna (3a) usa `EV_op` tal como medida, sem penalização adicional. E não são somados duas vezes a `p_ref`: C-OP4 os soma uma vez, em `M_total`. Um candidato que passa em (3a) e falha em C-OP4 não teve nenhum custo "contado duas vezes" no sentido aritmético — ele falhou em dois testes diferentes. A leitura "C-OP3 mede o custo realizado, C-OP4 impõe a margem prospectiva sobre a referência" é **coerente como descrição dos papéis** — e é a leitura que esta seção fixa como a correta.

**Demonstração 2 — o que É dupla imposição (e quanto).** A perna (3b) impõe, sobre a estatística **operacional** `p_op`, o limiar `p*(q_p10) + 2 pp`. O C-OP4 impõe, sobre a estatística **de referência** `p_ref`, o limiar `p*(q_nominal) + 2 pp + C_div + C_payout + C_lat`, onde `p*(q_nominal) + C_payout = p*(q_p10)`. Ou seja: `limiar (3b) = p*(q_p10) + 2 pp` (sobre `p_op`); `limiar (C-OP4) = p*(q_p10) + 2 pp + C_div + C_lat` (sobre `p_ref`). O termo `p*(q_p10)` e os `2 pp` aparecem nos **dois** limiares. Como `p_op ≤ p_ref` aproximadamente (divergência adversa reduz o acerto operacional), a perna (3b) é quase sempre **mais** exigente que C-OP4 quando `C_div + C_lat` é pequeno, e C-OP4 domina quando é grande — mas o candidato tem de passar nas duas. O efeito prático é que a margem residual de 2 pp e o ajuste de payout pelo pior decil **barram o candidato duas vezes**, por duas estatísticas diferentes, sem que nenhuma das duas barras corresponda ao EV.

**Demonstração 3 — a perna (3b) pode vetar um candidato com EV positiva (exemplo numérico, números da V2 §4.6.3).** Payouts: metade a 70%, metade a 90%; `p_cond = 57%` igual nos dois grupos; empates desprezíveis. `EV_op = 0,5·(0,57·0,70 − 0,43) + 0,5·(0,57·0,90 − 0,43) = +0,0260/aposta` → (3a) PASSA (se o IC permitir); `p*(q_p10 = 70%) = 1/1,70 = 58,82%`; limiar (3b) = 58,82% + 2 pp = 60,82%; `p_op = 57% < 60,82%` → (3b) FALHA. O candidato lucra 2,6% por aposta e é reprovado pela perna (3b) — porque (3b) testa "a taxa de acerto venceria o breakeven **se todos os payouts fossem o do pior decil**", o que é um **teste de estresse**, não o teste de expectativa positiva. A V2 §2.4.1 já estabelece que, com payout variável, **não existe um único `p*`** e a estatística primária é a EV — a perna (3b) contradiz §2.4.1 ao reintroduzir um `p*` único (o do pior decil) como gate. O mesmo exemplo mostra ainda que (3b) é incoerente com empates: `p_op` sem definição (`p_cond` ou `p_all`) não tem limiar bem definido quando `e > 0` (V2 §1).

**Demonstração 4 — exemplo completo da conjunção (números da V2 §5.5.3).** Candidato: `IC_inf(p_ref) = 62%`, `IC_inf(p_op) = 58%`, `IC_inf(EV_op) > 0`, `q_nominal = 80%`, `q_p10 = 70%`, `C_div = 3,98 pp` (V2; 7,95 pp corrigido — §1), `C_lat = 1,0 pp`. (3a) EV_op: PASSA por hipótese. (3b) 58% > 58,82% + 2 pp = 60,82%? NÃO. (C-OP4) 62% > 55,56% + (2 + 3,98 + 3,27 + 1,0) = 65,81%? NÃO. O candidato passa no teste de expectativa positiva e falha nas duas margens. Com `C_div` corrigido (7,95 pp), C-OP4 exigiria 69,81% (69,8% na §1, com `C_payout = 3,3 pp` arredondado — diferença de 0,03 pp, DV-A2, §10.5). **A decisão do veredito operacional é tomada pelas margens, não pelo EV — o que inverte a hierarquia declarada pela própria V2 ("o teste primário é o EV").** Isso não é necessariamente errado (margens são proteção), mas tem de ser declarado como tal: na conjunção atual, C-OP3 (3a) é quase irrelevante — quem decide é o máximo entre os limiares de (3b) e C-OP4.

**Demonstração 5 — latência: dupla imposição potencial, não demonstrada (ambiguidade a fixar).** A EV operacional (3a) já contém a latência realizada (`P2` no instante real; decisões perdidas fora da amostra, sob o teste de viés de C-OP6). Se `C_lat` em C-OP4 for o custo da **latência real medida**, ele é imposto duas vezes (uma dentro de `EV_op`, outra como margem sobre `p_ref`). Se `C_lat` for a **sensibilidade `t+1`** (atraso de 1 candle em modo-referência), é outra quantidade — um estresse, não o custo realizado — e não há dupla contagem, mas há uma margem de estresse somada a uma medição realizada sem distinção no texto. A V2 §5.5.3 define `C_lat` como "queda medida de `p_cond` na sensibilidade `t+1` (B3) **ou** na latência real medida (B6b)" — as duas leituras são incompatíveis e a V2 não escolhe. **Fixar uma só** (§5.5).

## 5.4 Coerência dos demais critérios

| Critério | Veredito | Fundamento |
|---|---|---|
| C-OP1 (volume) | **Reescrever** (interface com §2) | "≥ 1.000 pontos" em contagem bruta não entrega a precisão citada; passa a `n_efetivo ≥ 1.000` + quadro de amostragem declarado (ver §2.4) |
| C-OP2 (tempo) | **Reescrever** (interface com §2) | 6 meses dão 6 blocos mensais (< 30, V2 §4.2.1 C2); "≥ 100 pontos" em brutos valem ~9 efetivos; passa a ≥ 12 meses + ≥ 30 blocos + `n_efetivo ≥ 100` por regime/sessão (ver §2) |
| C-OP3 | **Reescrever** (ver §5.3) | Manter (3a) como teste primário único; (3b) vira sensibilidade/estresse reportada, não gate; fixar `p_op` (`p_cond`) |
| C-OP4 | **Manter com correções** | Manter como margem prospectiva sobre `p_ref`; fixar `p* := p*(q_nominal)`; `C_div` corrigido (§1); `C_lat` com leitura única (§5.3/§5.5); corrigir a referência "§5.5.4" (inexistente) para §5.5.3 |
| C-OP5 (estabilidade) | **Reescrever o piso** | "EV operacional positivo em ≥ 2/3 dos meses" com `n_efetivo` mensal ~14 (150 trades/mês a 5/dia) quase não discrimina: com EV verdadeira +4,4%/aposta, `P(mês positivo) = 0,573` e `P(≥4 de 6 meses positivos) = 0,489`, contra 0,344 sob EV = 0. O critério é quase uma moeda — e "nenhum mês significativamente negativo" é quase vacuo (o IC mensal é largo demais para excluir 0). Reescrever em `n_efetivo` por mês e calibrar a fração (ou aceitar o critério como descritivo, não decisório). *Estes números são cálculo analítico do especialista, não verificados por simulação nesta missão — ver §11.* |
| C-OP6 (latência) | **Manter** | Papel próprio e sem sobreposição: qualidade dos dados (p95 ≤ janela, perdidas < 5%) + teste de viés de seleção. Interface: sem o teste de viés, a EV_op de C-OP3 é calculada sobre amostra selecionada — C-OP6 é a licença de C-OP3, não um custo |
| C-OP7 (liquidação/empates) | **Manter** | Papel próprio (regra verificada por escrito + `e` medido). Interface: com `e` material, C-OP3 (3b) é indefinido — mais um motivo para remover (3b) como gate |
| C-OP8 (método) | **Manter** (interface com §3/§4) | Papel próprio: cobertura demonstrada + R1 complementar + `m` incluindo a reavaliação B6b. Interface: depende dos resultados das §3 e §4; nenhum método aprovado até o estudo completo |
| C-OP9 (reprodutibilidade) | **Manter** | Papel próprio, sem sobreposição com nenhum outro critério |

**Lacuna encontrada:** nenhum critério C-OP exige a **distribuição da distância ao strike** (V2 §3.1.4: métrica obrigatória de todo relatório de backtest binário) no pacote operacional — sem ela, não se sabe que fração dos acertos operacionais vive dentro da incerteza de divergência. Propor C-OP7b ou inclusão em C-OP9: o pacote operacional inclui a distribuição `|P3 − P1|` (p10/p25/p50) e a fração de acertos a menos de 10 bps do strike.

## 5.5 Decisão recomendada e alterações na V2

**Decisão recomendada (D5):** Manter C-OP3 (só a perna da EV operacional) como teste primário e C-OP4 como margem prospectiva sobre a referência, removendo a perna (3b) como gate (vira sensibilidade) e fixando a leitura única de `C_lat` — porque o ajuste de payout pelo pior decil e os 2 pp residuais são hoje impostos duas vezes, e a perna (3b) pode vetar um candidato com EV positiva.

**Alterações necessárias na especificação V2 (textos propostos):**

1. **C-OP3 (reescrito):** "EV operacional por aposta (`r_i ∈ {+q_i, −1, 0}`, payout realizado por aposta), com `IC_inf(EV_op) > 0` (bootstrap por blocos na escala demonstrada). **Sensibilidade obrigatória (não gate):** `IC_inf(p_cond,op)` vs. `p*(q_p10) + 2 pp`, reportada com as duas definições de `p` e com `e` ao lado; se a sensibilidade falhar enquanto (3a) passa, o veredito registra 'aprovado com sensibilidade de payout reprovada', não reprovação."
2. **C-OP4 (reescrito):** "Veredito só se `IC_inf(p_ref) > p*(q_nominal) + M_total`, `M_total = 2 pp + C_div + C_payout + C_lat`, com `C_div` pelo §1 (limite superior do IC 95% de `f_adv − f_fav`), `C_payout = p*(q_p10) − p*(q_nominal)` e `C_lat` = **[uma só leitura, a fixar por Kauã/Atlas: (i) custo da latência real medida OU (ii) margem de estresse `t+1` — nunca as duas, nunca 'ou' sem escolha]**."
3. **C-OP1/C-OP2:** reescrita conforme §2 (efetivos + blocos).
4. **C-OP5:** reescrita do piso em `n_efetivo` mensal, com a calibração da fração refeita após a medição de B6a (ou rebaixado a descritivo).
5. **B6b-2:** corrigir "modo-divergência" para **modo-corretora** (V2 §3.6.3), com a reavaliação usando P2/P4 observados e `q_i` realizado.
6. **Correções de referência:** "§5.5.4" → "§5.5.3" (justificativa de C-OP4); "§5.7 B3" em C-OP3 → "§4.4.5/§4.5 (método decidido pelo estudo de cobertura)".
7. **Lacuna:** incluir no pacote operacional (C-OP9 ou C-OP7) a distribuição da distância ao strike (V2 §3.1.4).

**Conclusão sobre dupla contagem (resposta direta):** não há soma dupla de um mesmo custo numa mesma estatística; **há** dupla imposição do ajuste de payout (`q_p10`) e dos 2 pp residuais (em (3b) e em C-OP4) e uma perna (3b) que veta EV positiva (+2,6%/aposta no exemplo) — quantificada na §5.3: no exemplo-base, o candidato passa em (3a) e falha em (3b) (57% < 60,82%) e em C-OP4 (62% < 65,81% com `C_div` da V2; 62% < 69,81% com `C_div` corrigido).

---

# 6. Auditoria das contagens

*Fonte primária: `docs/v2.1/drafts/sec6_contagens.md`. Trabalho exclusivamente documental e de conferência; nenhuma implementação, nenhum acesso ao holdout. Método: cada identificador foi extraído da fonte original por script (não copiado à mão do mapeamento da V2) e confrontado com o mapeamento G1–G12 da V2 §6.2; as somas foram recalculadas por script. Fontes: (a) V1 §2.1, tabela C-01–C-80 ("80 únicos: 63 da Etapa 1 + 17 E1–E17"); (b) Revisão Integrada §6.2, tabela E1–E17; (c) V1 §2.2, entradas N-01–N-45 (com N-04 e N-17 desdobrados em a/b); (d) `DIAGNOSTICO_ATUALIZACAO_ORION.md` §§2–4 (63 linhas de problemas); (e) V2 §6.2.1–§6.2.3 (grupos G1–G12). A tabela completa item por item (127 identificadores) está no **Apêndice A**.*

## 6.1 Resultado da conferência item por item

**A divisão 111 em escopo / 16 fora de escopo CONFERE item por item.** Os 127 identificadores aparecem exatamente uma vez cada no mapeamento da V2 §6.2: nenhum duplicado, nenhum faltante, nenhum identificador divergente entre a V2 e a fonte original (C-01–C-80 e N-01–N-45, com os desdobramentos N-04a/N-04b e N-17a/N-17b, conferem caractere a caractere). As somas por grupo conferem com as declaradas (G1 16, G2 18, G3 9, G4 11, G5 9, G6 21, G7 9, G8 13, G9 2, G10 3, G11 6, G12 10) e os subtotais conferem (65 C + 46 N = 111 em escopo; 15 C + 1 N = 16 fora; total 80 C + 47 N = 127). A classificação por gravidade da V1 §2.4 (22 bloqueadores, 76 importantes, 29 menores) também confere (C: 11+49+20; N: 11+27+9).

**A classificação em escopo/fora de escopo foi verificada contra a fonte original de cada item (título e defeito), não só contra o rótulo do grupo — e não foi encontrada nenhuma classificação errada.** Os casos-limite examinados com atenção: C-33/E14, C-35/E16 e C-36/E17 em G11 (fora) vs. C-34/E15 em G6 (em escopo) — a divisão é coerente (E15 é o teste do coletor, mecanismo reutilizado para M1; E14/E16 são fixtures do seletor spot e regressão do WF 1d, sem análogo binário); C-11 (F4-BASE) em G4 (em escopo) — é um gap da base spot, mantido em escopo como lição de construção da base binária (B0), não como reparo do spot; C-09 (H1) em G4 — a guarda `open_holdout` nasce no caminho binário; N-44/N-45 em G4 — escolha de avaliação e unicidade de experimento, pertencem à identidade/governança binária.

## 6.2 A única divergência encontrada: a proveniência do "63 da Etapa 1"

A V2 §6.2.3 (e a V1 §2.1) afirmam que os 80 conhecidos são "63 da Etapa 1 + 17 E1–E17". Essa afirmação **só é verdadeira com dobras (folding) que nenhum dos dois documentos declara**. A contagem de linhas do documento da Etapa 1 (`DIAGNOSTICO_ATUALIZACAO_ORION.md` §§2–4) é 63 linhas — mas essas 63 linhas **não** correspondem a 63 itens C:

| Item da Etapa 1 (doc) | Destino na lista C | Efeito na conta |
|---|---|---|
| M4 ("manifesto duplicado") | Dobra em **C-72** (VERIF-OK) | A V1 §2.3 REF-E refuta M4 como escrito (não há `manifest.json` duplicado); a divergência real manifesto/espelho é o caso de C-72. Não é um item C próprio |
| M6/D8 ("manifesto delta sem `coverage`") | Dobra em **C-40** (T1) | O defeito é o mesmo de T1 (manifesto "sem cobertura de gaps"); uma só entrada C |
| G-LUFFY ("gates do Luffy sem efeito") | **Sem correspondente C** | A V1 §2.4 registra G-LUFFY como "herdado sem re-verificação", fora dos 80. É fato de governança (resolvido pela auditoria passar ao Atlas e pela Fase 4 suspensa, V2 §6.5), não problema contado |
| (ausentes no doc da Etapa 1) | **C-62** (F-R1-5), **C-69** (ADX fora de `compute_all`), **C-70** (warm-up 35/200/250) | Entram na lista C pela re-verificação dos auditores F1/F2 da V1 (nota da V1 §2.1: Auditor 1 acrescenta ADX e warm-up; Auditor 2 acrescenta F-R1-5), não como linhas do doc consolidado da Etapa 1 |

A conta que fecha: 63 linhas do doc − M4 (dobra) − M6/D8 (dobra) − G-LUFFY (sem correspondente) = **60 itens C distintos** + 3 acréscimos dos auditores (C-62, C-69, C-70) = **63 itens C "da Etapa 1"** + 17 itens E = **80**. **Correção proposta:** a V2 deve declarar essa dobra numa nota de proveniência (ver §6.5). O total 127 e a divisão 111/16 **não mudam** — muda só a rastreabilidade da afirmação "63 da Etapa 1". Nenhum problema real se perde: M4/M6-D8 estão cobertos por C-72/C-40 e G-LUFFY está resolvido como governança (§6.5 da V2).

## 6.3 Correspondência E1–E17 → C-01–C-80 (para rastreabilidade)

Os 17 erros novos da Revisão Integrada não têm IDs próprios na lista C: foram renumerados na união da V1 §2.1. A correspondência, verificada pelos títulos:

| E | C | E | C | E | C |
|---|---|---|---|---|---|
| E1 | C-08 | E7 | C-27 | E13 | C-64 |
| E2 | C-22 | E8 | C-28 | E14 | C-33 |
| E3 | C-23 | E9 | C-29 | E15 | C-34 |
| E4 | C-24 | E10 | C-30 | E16 | C-35 |
| E5 | C-25 | E11 | C-31 | E17 | C-36 |
| E6 | C-26 | E12 | C-32 | | |

Nota: os IDs C codificam **gravidade** (C-01–C-11 bloqueadores, C-12–C-62 importantes, C-63–C-80 menores), não a ordem da auditoria — por isso E13 (menor) é C-64 e E14 (alto) é C-33. A tabela acima é a ponte entre as duas numerações.

## 6.4 Os 16 fora de escopo, por grupo

**G11 — Spot-only: critérios, B3/FIIs e testes do seletor spot (6 itens).** C-33 (E14: testes do seletor codificam `wf_windows = 6`), C-35 (E16: sem regressão do WF 1d), C-36 (E17: A10 compara líquido com benchmark bruto), C-41 (WF-1: aritmética do walk-forward errada para B3/FIIs, ~45%), C-43 (PROV: proventos mistos sem marcação), C-67 (TOKEN-QS: token Brapi na query string). Motivo agregado: o seletor binário é novo (C-33/C-35 não se aplicam), A10 não tem análogo binário (C-36) e B3/FIIs estão fora do universo binário (C-41/C-43/C-67). O que fica devendo ao spot, se a Fase 4 for retomada: fixtures que passam verde sobre o critério bugado, WF 1d sem regressão, comparação líquido/bruto não declarada, aritmética de WF errada para B3/FIIs, proventos comparáveis sem marcação e token em query string. As **lições** (não codificar valor bugado em fixture; declarar assimetrias; marcar proventos) estão incorporadas a G1/G3/G10.

**G12 — Higiene, documentação e dívida do spot suspenso (10 itens).** C-52 (DOCS: documentos desatualizados que contradizem o código — inclui o erro MACD ETH 1d WF 2/3 vs. 1/3 no banco, sem mudança de veredito), C-53 (D2/I7: atestação da âncora desatualizada), C-54 (D6: convenção de contagem nunca declarada — 21.923 vs. 21.925 vs. 21.927), C-60 (MORTO: código morto e placeholders), C-73 (FLOCK: lock sem fcntl devolve `True` sem prova de exclusividade fora do Linux), C-75 (UNUSED-IMPORTS), C-76 (ABS-PATH: caminhos absolutos), C-79 (ONE-SHOT: scripts one-shot/demo no caminho de execução, incl. `primeira_carga_fase3.py`, que escreve no banco real), C-80 (SLEEPS: testes concorrentes dependem de `sleep`), N-43 (docstring de `core/__init__.py` desatualizada). Motivo agregado: nenhum deles bloqueia binárias; a única guarda binária é **não importar nem executar** esses scripts no caminho binário (gate B0-6). A documentação binária nasce nova e não herda esses documentos.

## 6.5 Somatório final

| | C (conhecidos) | N (novos) | Total |
|---|---|---|---|
| EM ESCOPO (G1–G10) | 65 | 46 | **111** |
| FORA DE ESCOPO (G11–G12) | 15 | 1 | **16** |
| **Total** | **80** | **47** | **127** |

Verificação por grupo: G1 16 + G2 18 + G3 9 + G4 11 + G5 9 + G6 21 + G7 9 + G8 13 + G9 2 + G10 3 = 111; G11 6 + G12 10 = 16; 111 + 16 = 127. Gravidade (V1 §2.4, conferida): 22 bloqueadores, 76 importantes, 29 menores. Contagens finais (verificadas por script): por fonte — Etapa 1: 63 itens C (60 do doc + 3 dos auditores); E1–E17: 17 itens C; novos binários: 47 itens N; total **127**. Em escopo: **111** (65 C + 46 N). Fora de escopo: **16** (15 C + 1 N).

## 6.6 Decisão recomendada e alterações na V2

**Decisão recomendada (D6):** Manter a divisão 111 em escopo / 16 fora de escopo da V2 §6.2, que confere item por item, acrescentando apenas a nota de proveniência da §6.2 sobre a dobra M4/M6-D8 e a exclusão de G-LUFFY da conta dos 80 conhecidos.

**Alterações necessárias na especificação V2:**

1. **V2 §6.2.3:** acrescentar a nota de proveniência: "Os 63 itens 'da Etapa 1' são 60 linhas do documento da Etapa 1 com correspondente C + 3 acréscimos da re-verificação (C-62, C-69, C-70); M4 dobra em C-72 e M6/D8 dobra em C-40 (mesmo defeito, uma só entrada); G-LUFFY não é item contado — é fato de governança resolvido em §6.5."
2. **V2 §6.2:** incluir a tabela de correspondência E→C da §6.3 (ou referência a ela) para rastreabilidade entre a Revisão Integrada e a lista C.
3. **Nenhuma mudança** nos grupos, nos totais (111/16/127) ou na lista de itens — a conferência item por item não encontrou duplicata, falta ou classificação errada.

---

# 7. Decisões técnicas recomendadas (consolidadas)

Uma por linha, com a seção de origem. "Recomendada" significa: proposta ao Atlas/Kauã; nenhuma delas autoriza execução — B0 continua não autorizada (§0.3).

- (D1 — §1) Substituir `C_div = f_flip × 0,5` por `C_div = f_flip × (2α − 1)`, com `α = f_adv/f_flip` medido por direção a partir de viradas observadas (reavaliação pareada com os 4 preços) e com IC por blocos, usando o limite superior do IC como termo da margem — e, até `α` ser medido, usar o limite adverso `α = 1` (`C_div = f_flip`).
- (D2 — §2) Reescrever C-OP1 e C-OP2 em observações efetivas (`n_efetivo` medido por correlograma, IC por bootstrap por blocos) e em blocos/calendário (≥ 12 meses e ≥ 30 blocos), declarando o quadro de amostragem da divergência (recomendado: observação contínua 1/min) e reconhecendo que o poder do teste operacional exige 2.551 observações efetivas.
- (D3 — §3) Adotar o deslocamento circular (b) como método primário do R1 binário e a permutação de blocos-dia com payout do instante (c') como sensibilidade obrigatória, descartando o sorteio uniforme com reposição (a) da V2 como gerador decisório, e exigindo payout do instante sorteado em qualquer método.
- (D4 — §4) Congelar o desenho do estudo completo do §4.4 com R ≥ 2.000 em S3 (R ≥ 1.000 nos demais), T = 12 meses, 9 cenários, e o critério de falso positivo reformulado como limite superior do IC 95% ≤ 7,5% — sem aceitar nenhum método de bloco como decisório antes desse estudo.
- (D5 — §5) Manter C-OP3 (só a perna da EV operacional) como teste primário e C-OP4 como margem prospectiva sobre a referência, removendo a perna (3b) como gate (vira sensibilidade reportada) e fixando a leitura única de `C_lat` (escolha entre (i) latência real medida e (ii) estresse `t+1`, por Kauã/Atlas).
- (D6 — §6) Manter a divisão 111 em escopo / 16 fora de escopo da V2 §6.2, que confere item por item, acrescentando apenas a nota de proveniência da §6.2 sobre a dobra M4/M6-D8 e a exclusão de G-LUFFY da conta dos 80 conhecidos.
- (D7 — §1) Medir `C_div` por viradas observadas (reavaliação pareada), nunca por `σ_d` como substituto; reportar `f_flip`, `α` e `C_div` por direção (CALL/PUT), ativo, expiração, sessão e regime, com `n` e `n_efetivo` ao lado.
- (D8 — §1) No regime simétrico, tratar a divergência como alargamento de IC (variância por aposta ×1,32 no exemplo-base), não como custo em pp — o critério deve exigir o IC alargado (bootstrap por blocos sobre os retornos operacionais).
- (D9 — §2) Fixar `f_flip` em `P(flip)` com a fórmula exata `P(flip) = 1/2 − arcsin(σ_15/√(σ_15²+σ_d²))/π` no caso gaussiano (aproximação `0,318·σ_d/σ_15` só para `σ_d/σ_15 ≤ 0,25`) e medir `σ_d` por regime e por faixa de `σ_15`, com `Corr(Δd, R)` e `Corr(|Δd|, σ_15)` reportadas.
- (D10 — §2) Acrescentar ao C-OP3 o piso de poder `n_efetivo ≥ 2.551` (28.038 brutas, base) como condição de poder — abaixo dele, o status é SEM PODER-OPERACIONAL, não aprovação nem reprovação.
- (D11 — §3) Exigir série de payout por instante (`q(t)` por minuto elegível) como requisito do contrato de dados do R1; sem `q(t)`, o R1 fica restrito a células de payout aproximadamente constante, com a restrição registrada.
- (D12 — §4) Reportar a taxa de falso positivo por cenário no estudo completo, julgada em S3 (EV=0), e incluir variantes de S4/S7 com EV=0 para medir FP sob regime; FP ≈ 0 em S0/S4/S7 com EV=−0,10 não conta como evidência de FP baixa.
- (D13 — §5) Reescrever C-OP5 em `n_efetivo` por mês e recalibrar a fração (≥ 2/3 dos meses) após a medição de B6a — ou rebaixar C-OP5 a descritivo, não decisório.
- (D14 — §5) Corrigir B6b-2 de "modo-divergência" para **modo-corretora** (V2 §3.6.3) e corrigir a referência "§5.5.4" (inexistente) para §5.5.3 na justificativa de C-OP4.
- (D15 — §5) Incluir no pacote operacional (C-OP9 ou C-OP7) a distribuição da distância ao strike (V2 §3.1.4): `|P3 − P1|` (p10/p25/p50) e a fração de acertos a menos de 10 bps do strike.
- (D16 — §4/§2) Não aceitar nenhum método de IC dependência-ciente (bloco, subamostra ou outro) como decisório antes do estudo completo de cobertura (§4.4 da V2, desenho congelado na D4); até lá, o piloto vale só como evidência de executabilidade do desenho.

---

# 8. Alterações necessárias na especificação V2 (lista consolidada)

Referências a seção/linha da V2 quando possível; as demais remetem à seção deste adendo que as fundamenta.

1. V2 §5.5.2 — fixar `f_flip := P(flip)`; declarar a ambiguidade F1/F2; adotar a fórmula exata de `P(flip)` (gaussiano) e a validade da aproximação (§1.8 item 1).
2. V2 §5.5.3 — substituir `C_div ≈ f_flip × 0,5` por `C_div = (f_adv − f_fav) × 100 = f_flip × (2α − 1) × 100`; reescrever a tabela de custos com os três regimes e os valores corrigidos (§1.5); `M_total` do exemplo-base passa a 14,25 pp e o limiar a 69,8% (§1.8 item 3).
3. V2 §5.5 — acrescentar termo de alargamento de IC para o regime simétrico em `M_total` (§1.8 item 3).
4. V2 §5.4.1, C-OP1 — reescrever em `n_efetivo ≥ 1.000` com quadro de amostragem declarado (§2.5 item 1); justificativa de Wilson passa a citar ICs com `n_efetivo` (§2.2).
5. V2 §5.4.1, C-OP2 — "≥ 6 meses" → "≥ 12 meses distintos, sobrepostos ao forward, com ≥ 30 blocos do método decisório"; "≥ 100 pontos" → "`n_efetivo ≥ 100`" por regime e por sessão (§2.5 item 2).
6. V2 §5.4.1, C-OP3 — acrescentar piso de poder `n_efetivo ≥ 2.551` (SEM PODER-OPERACIONAL abaixo dele) (§2.5 item 3); reescrever como teste primário único da EV operacional, com (3b) como sensibilidade obrigatória não-gate e `p_op := p_cond` (§5.5 item 1).
7. V2 §5.4.1, C-OP4 — fixar `p* := p*(q_nominal)`; `C_div` pelo §1 (limite superior do IC 95% de `f_adv − f_fav`); `C_lat` com leitura única a fixar (§5.5 item 2); corrigir "§5.5.4" → "§5.5.3".
8. V2 §5.4.1, C-OP5 — reescrever o piso em `n_efetivo` mensal e recalibrar a fração após B6a (ou rebaixar a descritivo) (§5.5 item 4).
9. V2 §5.4.2 (B6a) — acrescentar as medições (i)–(vii) da §1.7 (`μ_d`, `α`, quantis de `|Δd|`, por direção/regime; latência e payout realizados; regra de grade).
10. V2 §4.1.3 — manter `n/11` (piso) e `n/15` (conservador) com as hipóteses do modelo base declaradas ao lado e a correção do valor n=150 (10,60, não 10,22) (§2.5 item 4).
11. V2 §5.6 — "n = 1.000 dá IC 6,5%–9,8%" passa a dizer "`n_efetivo` = 1.000"; o exemplo "110 trades num mês" passa a citar `n_efetivo ≈ 10` e o IC correspondente (§2.5 item 5).
12. V2 §2.2.4/§2.2.6 — substituir o gerador canônico (a) por (b) como primário e (c') como sensibilidade; (a) passa a "método de contraste (não decisório)"; invariante passa a ser "sequência de sinais preservada" (§3.7 item 1).
13. V2 §2.2.4 (payout) — substituir "multiconjunto de payouts embaralhado" por "payout do instante sorteado `q(entry*)`"; registrar o requisito de série `q(t)` por instante elegível (§3.7 item 2).
14. V2 §2.2.5 item 3 — a limitação das rajadas deixa de ser "conhecida e aceita" e passa a ser o motivo da troca de gerador, com os números da §3.4 (§3.7 item 3).
15. V2 §2.6 caso 4 — o critério "p-valor ~uniforme em 200 repetições" passa a ser o teste de aceitação do gerador (FP empírica a 5% + KS), executado nos três cenários nulos da §3.4 antes do congelamento (§3.7 item 4).
16. V2 §4.4.5 — substituir "falso positivo ≤ 7,5% (estimativa pontual)" por "limite superior do IC 95% (Wilson) da taxa empírica de falso positivo ≤ 7,5%, com R ≥ 2.000 em S3 e R ≥ 1.000 nos demais cenários de nulo" (§4.5 item 1).
17. V2 §4.4.3 — R = 2.000 em S3 passa a obrigatório; registrar o custo medido antes de fixar R nos demais cenários (§4.5 item 2).
18. V2 §4.4.4 item 2 — reportar a FP por cenário, julgada em S3 (EV=0); acrescentar variantes de S4/S7 com EV=0 (§4.5 item 3).
19. V2 §4.3 (piloto) — corrigir o status dos números: larguras reproduzidas exatamente; cobertura do BB dia não reproduzida (0,908 vs. 0,855); valor n=150 da inflação divergente (10,60 vs. 10,22); o piloto vale como evidência de executabilidade, não de cobertura (§4.5 item 4).
20. V2 §4.2.1 C3 — acrescentar que a cobertura deve ser demonstrada com o critério de FP do item 16 acima, e que o estudo completo é pré-requisito do congelamento do método em B3 (B3-6) (§4.5 item 5).
21. V2 §5.7 B6b-2 — corrigir "modo-divergência" para **modo-corretora** (§5.5 item 5).
22. V2 §5.4.1, C-OP3 — corrigir "§5.7 B3" → "§4.4.5/§4.5 (método decidido pelo estudo de cobertura)" (§5.5 item 6).
23. V2 §6.2.3 — acrescentar a nota de proveniência do "63 da Etapa 1" (60 linhas do doc + 3 acréscimos dos auditores; M4 dobra em C-72; M6/D8 dobra em C-40; G-LUFFY não é item contado) (§6.6 item 1).
24. V2 §6.2 — incluir a tabela de correspondência E→C da §6.3 (ou referência a ela) (§6.6 item 2).
25. V2 (pacote operacional, C-OP9 ou C-OP7) — incluir a distribuição da distância ao strike (V2 §3.1.4) (§5.5 item 7).
26. V2 (critérios que usam contagem bruta) — C-OP5 passa a usar `n_efetivo` por mês (piso de 30 em efetivas); B4-3/F1 ("≥ 30 trades descritivos") mantém-se como descritivo com o rótulo "sem validade estatística" e a nota de que 30 brutas sobrepostas valem `n_efetivo ≈ 2,7` (§2.5 item 6).

---

# 9. Questões que continuam sem resposta (consolidadas)

- (Q1 — §1) Qual é o `α` real (fração adversa das viradas) por direção (CALL/PUT), ativo, expiração, sessão e regime? Só a medição em B6a/B6b responde; até lá, vale o limite adverso `α = 1`.
- (Q2 — §1) Qual é o viés médio `μ_d` da divergência por direção, e como `σ_d` varia por regime e por faixa de `σ_15`? Qual é `Corr(Δd, R)` e `Corr(|Δd|, σ_15)`?
- (Q3 — §1) Qual é a regra real de arredondamento de grade da corretora (casa de grade, direção do arredondamento do strike) e o seu viés médio por direção?
- (Q4 — §1) A divergência é adversa precisamente quando `|R|` é grande (seleção adversa, V2 §3.7 R-PE-02/R-PE-03)? Qual é a cauda conjunta `(Δd, R)`?
- (Q5 — §2) Qual é o quadro de amostragem oficial de C-OP1 — observação contínua 1/min (recomendado) ou só os sinais do candidato? Se forem só os sinais, o C-OP1 é insatisfazível — quem decide a via (frequência maior, vantagem maior, ou veredito por subamostra espaçada descartando 14/15 das apostas)?
- (Q6 — §2) Com 5 trades/dia, o veredito operacional B6b será quase sempre SEM PODER-OPERACIONAL — Kauã/Atlas aceitam esse veredito como resultado normal, ou mudam a frequência, a vantagem exigida ou o critério?
- (Q7 — §3) Deslocamento circular (b) vs. permutação de blocos-dia (c'): qual é o justo quando `R_ds ≥ 500` e `N_rep ≥ 1.000`? E sob regime longo (5 dias, S7) e sob seleção AR(1) com limiar?
- (Q8 — §3) (b) e (c') dão p-valores equivalentes em células reais de desenvolvimento (mesmos dados, mesmos N, tolerância pré-registrada)? Qual é o custo computacional de (b)/(c') em `n` de M1?
- (Q9 — §3) A série de payout por instante `q(t)` existe / pode ser registada por minuto elegível? Sem ela, o R1 fica restrito a células de payout aproximadamente constante.
- (Q10 — §4) Qual tamanho de bloco cumpre cobertura 87–93% e FP (limite superior do IC 95%) ≤ 7,5% em **todos** os cenários do estudo completo, incluindo S1, S5, S6 e S8 e o bootstrap mensal (não testado aqui)?
- (Q11 — §4) Qual é o custo real do estudo completo (R ≥ 1.000/2.000, 12 meses, 10.000 resamples) e a vetorização por contagens agregadas por bloco é suficiente para o tornar exequível?
- (Q12 — §5) `C_lat` é (i) o custo da latência real medida ou (ii) a margem de estresse `t+1`? A V2 não escolhe; a escolha é de Kauã/Atlas.
- (Q13 — §5) Qual é a calibração de C-OP5 em `n_efetivo` mensal — que fração de meses positivos discrimina EV +4,4%/aposta de EV = 0, ou C-OP5 passa a descritivo?
- (Q14 — §5) A sensibilidade (3b) reprovada com (3a) aprovada regista-se como "aprovado com sensibilidade de payout reprovada" — que consequência prática tem esse registo (gate G-OP, B6b, ou nenhuma)?
- (Q15 — §1/§4) O que explica a divergência de cobertura do BB dia (0,908 aqui vs. 0,855 na V2) — implementação do bootstrap (reamostragem de (soma, contagem)? percentil simples ou BCa?) ou o piloto original? A V2 não regista a implementação nem a semente do piloto.

---

# 10. Limitações e incertezas (consolidadas, incluindo as ressalvas dos especialistas)

## 10.1 Ressalvas que condicionam cada seção (não as esconder)

- **§3 (R1):** `R_ds = 100` dá erro padrão de **±2,2 pp** na taxa de falso positivo — suficiente para condenar o sorteio uniforme, insuficiente para distinguir deslocamento circular de permutação de blocos; falta repetir com `R_ds ≥ 500`, cenário de regime longo (5 dias) e seleção AR(1).
- **§4 (sims):** estudo em versão **REDUZIDA declarada** (R=500, 30 dias, 5/9 cenários, 2.000 resamples) — não é o estudo completo do §4.4 da V2; o bootstrap mensal **não foi testado** (só 1 bloco em 30 dias). Os scripts originais da V2 **não existem** — os entregues são reconstruídos, e o adendo declara isso (§4.1).
- **§2 (amostra):** o C-OP1 como escrito é insatisfazível se "pontos" forem só os sinais do candidato (~5/dia → 6,0 anos para `n_eff = 1.000`); o rascunho recomenda observação contínua 1/min como quadro de amostragem.
- **§6 (contagens):** a divisão 111/16 confere item por item, mas a proveniência "63 da Etapa 1" só fecha com dobras não declaradas (M4→C-72, M6/D8→C-40, G-LUFFY sem correspondente, C-62/C-69/C-70 vindos dos auditores) — a nota de proveniência deve constar (§6.2).
- **§4:** cobertura do bootstrap por dia do piloto **NÃO foi reproduzida** (0,908 aqui vs. 0,855 na V2) — divergência registada (§4.3.2).

## 10.2 Limitações gerais

- **Nenhum dado real de mercado ou de corretora foi usado neste adendo.** Todas as simulações usam séries sintéticas (passeio aleatório / drift Markov / volatilidade Markov). Os resultados valem para os cenários nulos controlados testados, não para o mercado real.
- **Nenhum número deste adendo prova vantagem operacional.** O adendo corrige fórmulas, critérios e geradores; a vantagem, se existir, só pode ser demonstrada pelo forward (B5/B6b) com os critérios corrigidos.
- **As fórmulas da §1 são derivadas sob gaussianidade e independência** (`R` e `Δd` normais independentes, `e ≈ 0`); fora dessas hipóteses (caudas, grade discreta, correlação `Δd–R`), os valores tabelados são aproximações — a medição pareada (§1.7) é o estimador primário, não a fórmula.
- **O `n_efetivo` e o fator 10,99 valem no modelo base** (incrementos i.i.d., drift zero, grade 1/min, um único preço); fora dele, o fator é maior e desconhecido — deve ser medido (§2.1).
- **O estudo de cobertura reduzido (§4.3) tem R=500, 30 dias e 5 cenários:** os seus números de cobertura/FP têm erro padrão de 1,34 pp / 0,97 pp e não cobrem S1, S5, S6, S8 nem o bootstrap mensal; nenhum método pode ser declarado decisório com base nele.
- **Os números de C-OP5 (§5.4) são cálculo analítico do especialista, não verificados por simulação** nesta missão.
- **O valor n=150 da inflação da V2 (10,22) não foi reproduzido** (10,60 aqui); a causa provável (janelamento/semente do piloto original) não foi demonstrada — o piloto original não existe para comparação.
- **A variante "payout viaja com o sinal" do deslocamento circular (§3.5) não foi executada separadamente** — a sua equivalência ao shuffle é argumento por mecanismo, não resultado medido.
- **A tabela de contagens (§6/Apêndice A) audita a V2 contra as fontes citadas;** não re-audita os defeitos em si no código — a classificação "em escopo/fora" foi verificada contra título e defeito da fonte original, não por re-execução.

## 10.3 O que este adendo NÃO faz

Não autoriza B0, não constrói nada, não coleta dados, não abre o holdout, não altera nenhum documento existente (V2, V1, rascunhos, scripts, logs, resultados), não faz commits e não declara nenhuma estratégia aprovada, nenhum método de IC aprovado e nenhum veredito operacional.

## 10.4 Consistência interna verificada (e onde ela falha)

Verificada antes da entrega: `C_div` corrigido da §1 (7,95 pp, limite adverso) é o mesmo usado na §5 (exemplo completo: C-OP4 exigiria 69,81% com `C_payout = 3,27 pp`; 69,8% na §1 com `C_payout = 3,3 pp` — ver DV-A2); `n_efetivo = n/10,99` da §2 é o mesmo usado na §4 (poder 2.551 → 28.038 brutas) e na §5 (C-OP5, `n_efetivo` mensal ~14); as taxas de falso positivo da §3 (R1: (a) 0,16–0,17 no nulo puro) e da §4 (IC: Wilson 0,272 em S3) medem objetos diferentes (gerador de nulo vs. IC de EV) e não se contradizem — ambas condenam o método ingênuo/uniforme; o Wilson ingênuo em S0 (0,374) é o mesmo número nas §2.2 e §4.3.1. As divergências encontradas estão na §10.5 — nenhuma foi resolvida em silêncio.

## 10.5 Divergências entre rascunhos (registadas, não resolvidas)

- **DV-A1 — `C_div` corrigido: 7,95 pp vs. 7,80 pp (§1, interna).** O rascunho §1 usa 7,95 pp (fórmula linear `0,318·σ_d/σ_15`) como `C_div` no limite adverso, mas o `P(flip)` exato que ele próprio calcula é 7,80%. Causa provável: o rascunho herdou a aproximação da V2 para o valor headline e reservou o valor exato para a tabela de `P(flip)`. Impacto: `M_total` 14,25 pp vs. 14,10 pp; limiar 69,8% vs. 69,7%. Este adendo cita os dois valores e recomenda a fórmula exata (§1.8 item 1); o número a congelar em B6a é o medido, não qualquer dos dois.
- **DV-A2 — `C_payout`: 3,3 pp (§1) vs. 3,27 pp (§5).** Arredondamento: `p*(70%) − p*(80%) = 58,82% − 55,56% = 3,26–3,27 pp`. Impacto: 0,03 pp em `M_total` (14,25 vs. 14,22 pp; limiar 69,8% vs. 69,78% na §1 e 69,81% na §5.3). Causa: arredondamento a uma casa na §1. Valor exato a usar: 3,27 pp.
- **DV-A3 — Cobertura da subamostra em S0–S3: 90,8–91,4% (§2) vs. CSV.** O rascunho §2 afirma que a subamostra "recupera a cobertura nominal em S0–S3 (90,8–91,4%)", mas `sim_cobertura_piloto.csv` regista S0 0,914, S2 **0,898** e S3 0,908 — isto é, 89,8–91,4%. Causa provável: o rascunho §2 citou de memória o intervalo S0/S3 e omitiu S2 (0,898, abaixo de 90% por 0,2 pp, dentro do erro padrão de 1,34 pp). O valor correto é o do CSV, citado na §4.3.1; a conclusão ("recupera a cobertura nominal") mantém-se dentro do erro.
- **DV-A4 — Inflação da variância n=150: 10,22 (V2) vs. 10,60 (esta missão).** Divergência entre a V2 e os rascunhos §2/§4 (que concordam entre si: 10,60, previsto finito 10,65). Causa provável: janelamento/semente do piloto original, que não existe para comparação. O valor 10,22 não deve ser citado como reproduzido.
- **DV-A5 — Cobertura do BB dia em S0: 0,855 (V2) vs. 0,908 (esta missão).** Divergência de 5,3 pp com larguras idênticas (§4.3.2). Causa provável: implementação do bootstrap não registada na V2 (reamostragem de (soma, contagem)? percentil simples ou BCa? semente?) ou o piloto original. O número 0,855 não pode ser citado como evidência — nem a favor nem contra o método.
- **DV-A6 — `M_total` simétrico: 6,3 pp (§1) é condicional.** O rascunho §1 apresenta `M_total = 6,3 pp` no regime simétrico, mas o próprio texto diz que o limiar de 61,9% só vale se o IC usado já for o IC alargado — o que a fórmula `M_total` não contém. Não é uma divergência numérica entre rascunhos, mas uma inconsistência interna da §1 que este adendo preserva como ressalva: no regime simétrico, `M_total` em pp subestima a proteção necessária se o IC não for alargado.

---

# 11. Declaração final

## 11.1 O que foi verificado por execução (scripts reconstruídos, seeds/versões/comandos registados)

- **Correlações e `n_efetivo` (§2/§4.2):** lag-1 0,7663, lags 2/5/10/14 até à 4ª casa, `p_cond` 0,4994, `Σρ_k = 4,9955`, fator 10,9911, tabelas D=5/10/30/60, poder exato 2.551 (0,8012) e 3.240 bicaudal (0,8006), Wilson 80/1.000 e 9/110 — todos conferem com a V2. Fontes: `docs/v2.1/scripts/sim_dependencia.py`, `docs/v2.1/logs/sim_dependencia.log`, `docs/v2.1/results/sim_dependencia_correlacoes.csv`, `sim_dependencia_nefetivo.csv`.
- **Cobertura do piloto, versão reduzida (§4.3):** Wilson ingênuo em S0 0,374 (V2: 0,375); todas as larguras reproduzidas exatamente (após conversão EV ↔ `p_cond` ×1,8); FP em S3: Wilson 0,272, subamostra 0,038, BB dia 0,066, BB 6h 0,050; S7: nenhum método passa (melhor 0,694). Fontes: `docs/v2.1/scripts/sim_cobertura_piloto.py`, `docs/v2.1/logs/sim_cobertura_piloto.log`, `docs/v2.1/results/sim_cobertura_piloto.csv`.
- **R1 binário, três nulos (§3.4):** FP no nulo puro (a) 0,16–0,17, (b) 0,05, (c) 0,04; sob volatilidade (a) 0,13–0,15 (KS rejeita), (b) 0,03, (c) 0,02; sob `Cov(p,q)≠0` (a)+shuffle 0,31, (c)+shuffle 0,18, (c)+instante 0,06, (b) 0,06; diagnóstico estrutural ac1 0,543 vs. 0,071 (a) vs. 0,543 (b)/(c). Fontes: `docs/v2.1/scripts/sim_r1_nulos.py`, `docs/v2.1/logs/sim_r1_nulos.log`, `docs/v2.1/results/sim_r1_nulos.csv`.
- **Contagens (§6):** 111/16/127 conferem item por item (127 linhas, Apêndice A); correspondência E→C verificada; a proveniência "63 da Etapa 1" só fecha com as dobras da §6.2. Fonte: `docs/v2.1/drafts/sec6_contagens.md`.

## 11.2 O que continua reportado / não reproduzido

- **Os scripts originais da V2 (`sim_dependencia.py`, `sim_cobertura_piloto.py`) não existem** — os scripts deste adendo são reconstruídos a partir do desenho escrito da V2; as escolhas de implementação (sementes, reamostragem, janelamento) são desta missão, não da V2.
- **Cobertura do BB dia no piloto da V2 (0,855) não reproduzida** (0,908 aqui) — DV-A5; **valor n=150 da inflação (10,22) não reproduzido** (10,60 aqui) — DV-A4.
- **O estudo completo de cobertura do §4.4 da V2 não foi executado** (versão reduzida: R=500, 30 dias, 5/9 cenários, 2.000 resamples; bootstrap mensal não testado; faltam S1, S5, S6, S8 e os métodos (a)–(j) completos).
- **Os números da §1 (C_div, M_total, α por viés) são derivados por cálculo analítico/integração numérica do especialista, não executados por simulação** nesta missão; os números de C-OP5 (§5.4) são cálculo analítico não verificado por simulação; a variante "payout viaja com o sinal" do deslocamento circular (§3.5) não foi executada separadamente.
- **A distinção (b) vs. (c) no R1 não foi resolvida** (`R_ds = 100`, ±2,2 pp); faltam `R_ds ≥ 500`, regime longo (5 dias) e seleção AR(1).
- **Nenhum dado real de corretora existe** para validar `α`, `μ_d`, `σ_d` por regime ou a regra de grade — todos os valores de divergência deste adendo são fórmulas e cenários, não medições.

## 11.3 Status final

**B0 continua NÃO AUTORIZADA.** Este adendo responde aos 6 pontos do Atlas com derivações verificadas, simulações executadas (em versão reduzida declarada onde aplicável) e uma auditoria item por item — e deixa, em aberto e com números, tudo o que ainda falta demonstrar antes de qualquer construção: o estudo completo de cobertura, a repetição do R1 com `R_ds ≥ 500`, a medição real de `α`/`μ_d`/grade em B6a, e as decisões de Kauã/Atlas listadas na §7 (em especial a leitura única de `C_lat`, o quadro de amostragem de C-OP1 e a via para o problema de poder da §2.4-B). Nenhuma decisão deste adendo entra na especificação sem aprovação.

---

# Apêndice A — Tabela completa das contagens (127 itens)

*Extraída do rascunho `docs/v2.1/drafts/sec6_contagens.md` §6.4, sem alteração de conteúdo. Regra de classificação (V2 §6.2): EM ESCOPO = afeta componente realmente reaproveitado/adaptado ou a nova arquitetura binária; FORA DE ESCOPO = só afeta o sistema spot não reutilizado.*

| ID | Fonte | Grupo | Escopo | Título na fonte original — motivo do grupo |
|---|---|---|---|---|
| C-01 | Etapa 1 | G1 | EM ESCOPO | B5 — veredicto sem IC — afeta o veredicto binário (B5 sem IC) — corrigir no caminho binário |
| C-02 | Etapa 1 | G1 | EM ESCOPO | B5b — hipóteses motoras com IC negativo — afeta o veredicto binário (B5 sem IC) — corrigir no caminho binário |
| C-03 | Etapa 1 | G1 | EM ESCOPO | EVO-1 — evolução propõe a partir de "sem evidência" — afeta o veredicto binário (B5 sem IC) — corrigir no caminho binário |
| C-12 | Etapa 1 | G1 | EM ESCOPO | EVO-2 — evolução sem checagem de amostra por regime nem IC — afeta o veredicto binário (B5 sem IC) — corrigir no caminho binário |
| C-13 | Etapa 1 | G1 | EM ESCOPO | I13 — `bootstrap_eval` engole `ValueError` em `None` — afeta o veredicto binário (B5 sem IC) — corrigir no caminho binário |
| C-14 | Etapa 1 | G1 | EM ESCOPO | I15 — `_global_confidence` com `or 0` — afeta o veredicto binário (B5 sem IC) — corrigir no caminho binário |
| C-15 | Etapa 1 | G1 | EM ESCOPO | PF-None — PF `None` = "com evidência de vantagem" — afeta o veredicto binário (B5 sem IC) — corrigir no caminho binário |
| C-16 | Etapa 1 | G1 | EM ESCOPO | PF-3 — 3 semânticas de PF — afeta o veredicto binário (B5 sem IC) — corrigir no caminho binário |
| C-17 | Etapa 1 | G1 | EM ESCOPO | SEL-PF — PF de regime do seletor ≠ PF do motor — afeta o veredicto binário (B5 sem IC) — corrigir no caminho binário |
| C-18 | Etapa 1 | G1 | EM ESCOPO | SEL-MIX — linha de regime herda IC/R1/WF globais — afeta o veredicto binário (B5 sem IC) — corrigir no caminho binário |
| C-55 | Etapa 1 | G1 | EM ESCOPO | M11 — motivo do critério 1 não distingue "bootstrap ausente" de "IC ≤ 0" — afeta o veredicto binário (B5 sem IC) — corrigir no caminho binário |
| C-56 | Etapa 1 | G1 | EM ESCOPO | M12 — ordenação em `recommend` só segura por invariante implícita — afeta o veredicto binário (B5 sem IC) — corrigir no caminho binário |
| C-63 | Etapa 1 | G1 | EM ESCOPO | PF-inf — PF `inf` passa no critério 2 — afeta o veredicto binário (B5 sem IC) — corrigir no caminho binário |
| N-20 | V1 §2.2 (novo) | G1 | EM ESCOPO | PF e expectância são a mesma condição sob stake/payout fixos — afeta o veredicto binário (B5 sem IC) — corrigir no caminho binário |
| N-30 | V1 §2.2 (novo) | G1 | EM ESCOPO | IC de Wilson da taxa de acerto existe, mas nunca chega ao seletor — afeta o veredicto binário (B5 sem IC) — corrigir no caminho binário |
| N-33 | V1 §2.2 (novo) | G1 | EM ESCOPO | Motor e evolução citam R1/IC que nunca avaliam; no binário herdarão a taxa de acerto errada — afeta o veredicto binário (B5 sem IC) — corrigir no caminho binário |
| C-04 | Etapa 1 | G2 | EM ESCOPO | FAM-1 — família não única na prática — núcleo estatístico reutilizado/adaptado (família, R1, bootstrap, pisos) |
| C-07 | Etapa 1 | G2 | EM ESCOPO | A7-1 — piso do R1 torna A7 insatisfazível (m ≥ 6) — núcleo estatístico reutilizado/adaptado (família, R1, bootstrap, pisos) |
| C-19 | Etapa 1 | G2 | EM ESCOPO | SAMP-1 — `learn()` sem mínimo global — núcleo estatístico reutilizado/adaptado (família, R1, bootstrap, pisos) |
| C-20 | Etapa 1 | G2 | EM ESCOPO | BIN-1 — nulo binomial 50% inadequado — núcleo estatístico reutilizado/adaptado (família, R1, bootstrap, pisos) |
| C-27 | E7 | G2 | EM ESCOPO | E7 — R3 omite `n_months`; R4 sem denominador — núcleo estatístico reutilizado/adaptado (família, R1, bootstrap, pisos) |
| C-28 | E8 | G2 | EM ESCOPO | E8 — família 2m conta binomiais nunca-decisórios — núcleo estatístico reutilizado/adaptado (família, R1, bootstrap, pisos) |
| C-29 | E9 | G2 | EM ESCOPO | E9 — A2 aceita 12 meses esparsos — núcleo estatístico reutilizado/adaptado (família, R1, bootstrap, pisos) |
| C-31 | E11 | G2 | EM ESCOPO | E11 — reexecução parcial mistura Ns sem gate — núcleo estatístico reutilizado/adaptado (família, R1, bootstrap, pisos) |
| C-49 | Etapa 1 | G2 | EM ESCOPO | M13 — sem regressão de determinismo do bootstrap — núcleo estatístico reutilizado/adaptado (família, R1, bootstrap, pisos) |
| C-61 | Etapa 1 | G2 | EM ESCOPO | NMONTHS — `n_months`: docstring vs código — núcleo estatístico reutilizado/adaptado (família, R1, bootstrap, pisos) |
| C-62 | Etapa 1 | G2 | EM ESCOPO | F-R1-5 — derivação de seed acopla N entre reexecuções — núcleo estatístico reutilizado/adaptado (família, R1, bootstrap, pisos) |
| C-64 | E13 | G2 | EM ESCOPO | E13 — Holm "reportada" não existe no laboratório — núcleo estatístico reutilizado/adaptado (família, R1, bootstrap, pisos) |
| C-65 | Etapa 1 | G2 | EM ESCOPO | R1-DOC — docstring do R1 não diz "unilateral" — núcleo estatístico reutilizado/adaptado (família, R1, bootstrap, pisos) |
| N-07 | V1 §2.2 (novo) | G2 | EM ESCOPO | R1 não representa apostas binárias e quebra com exceção — núcleo estatístico reutilizado/adaptado (família, R1, bootstrap, pisos) |
| N-09 | V1 §2.2 (novo) | G2 | EM ESCOPO | Nulo binomial p0=0,5 é o nulo errado para binárias — núcleo estatístico reutilizado/adaptado (família, R1, bootstrap, pisos) |
| N-26 | V1 §2.2 (novo) | G2 | EM ESCOPO | Bootstrap mensal inadequado para M1/15 min; IC é sobre expectância, não sobre p̂ — núcleo estatístico reutilizado/adaptado (família, R1, bootstrap, pisos) |
| N-27 | V1 §2.2 (novo) | G2 | EM ESCOPO | Pisos de amostra (30 trades, 12 meses) perdem o sentido em M1 — núcleo estatístico reutilizado/adaptado (família, R1, bootstrap, pisos) |
| N-31 | V1 §2.2 (novo) | G2 | EM ESCOPO | Escalabilidade: bootstrap e R1 explodem com n de M1 — núcleo estatístico reutilizado/adaptado (família, R1, bootstrap, pisos) |
| C-05 | Etapa 1 | G3 | EM ESCOPO | SEL-1 — WF exige exatamente 6 janelas — critérios do seletor reescritos para o binário |
| C-06 | Etapa 1 | G3 | EM ESCOPO | SEL-2 — reprovação R1–R4 não existe — critérios do seletor reescritos para o binário |
| C-21 | Etapa 1 | G3 | EM ESCOPO | COST-1 — sensibilidade a custos só no desenho — critérios do seletor reescritos para o binário |
| C-23 | E3 | G3 | EM ESCOPO | E3 — SEL-1B: arredondamento não decidido — critérios do seletor reescritos para o binário |
| C-25 | E5 | G3 | EM ESCOPO | E5 — A6 traz números só de cripto — critérios do seletor reescritos para o binário |
| C-26 | E6 | G3 | EM ESCOPO | E6 — A11 autocontraditória — critérios do seletor reescritos para o binário |
| C-30 | E10 | G3 | EM ESCOPO | E10 — dependência invertida: SEL-2 precisa de COST-1, plano ordena o inverso — critérios do seletor reescritos para o binário |
| N-08 | V1 §2.2 (novo) | G3 | EM ESCOPO | Critérios do seletor (A1–A12/R1–R4) não traduzem para payoff binário — critérios do seletor reescritos para o binário |
| N-29 | V1 §2.2 (novo) | G3 | EM ESCOPO | Custos modelados como fee+slippage sobre preço não existem em binárias — critérios do seletor reescritos para o binário |
| C-08 | E1 | G4 | EM ESCOPO | E1 — identidade sem parâmetros metodológicos — identidade/descritor/governança do caminho binário (nasce com a guarda) |
| C-09 | Etapa 1 | G4 | EM ESCOPO | H1 — holdout lido sem `open_holdout` — identidade/descritor/governança do caminho binário (nasce com a guarda) |
| C-11 | Etapa 1 | G4 | EM ESCOPO | F4-BASE — Fase 4 sem base no repositório — identidade/descritor/governança do caminho binário (nasce com a guarda) |
| C-22 | E2 | G4 | EM ESCOPO | E2 — WF 1d (250/125) é override só de script — identidade/descritor/governança do caminho binário (nasce com a guarda) |
| C-24 | E4 | G4 | EM ESCOPO | E4 — SEL-1B e as 1d: "impossibilidade" vale só para avaliações registradas — identidade/descritor/governança do caminho binário (nasce com a guarda) |
| C-32 | E12 | G4 | EM ESCOPO | E12 — destino dos testes H1 não decidido; script do freeze fora do inventário — identidade/descritor/governança do caminho binário (nasce com a guarda) |
| C-46 | Etapa 1 | G4 | EM ESCOPO | G1 — escopo `experimento` sem verificação em produção — identidade/descritor/governança do caminho binário (nasce com a guarda) |
| N-10 | V1 §2.2 (novo) | G4 | EM ESCOPO | Identidade sem dimensão de expiração/payout: variantes binárias colapsam — identidade/descritor/governança do caminho binário (nasce com a guarda) |
| N-35 | V1 §2.2 (novo) | G4 | EM ESCOPO | Governança sem escopo para binárias/corretora — identidade/descritor/governança do caminho binário (nasce com a guarda) |
| N-44 | V1 §2.2 (novo) | G4 | EM ESCOPO | `_choose_evaluation` favorece a variante de menor expiração — identidade/descritor/governança do caminho binário (nasce com a guarda) |
| N-45 | V1 §2.2 (novo) | G4 | EM ESCOPO | `_resultado_existente` assume 1 experimento por hipótese — identidade/descritor/governança do caminho binário (nasce com a guarda) |
| N-04a | V1 §2.2 (novo) | G5 | EM ESCOPO | O esquema não modela operação binária em nenhum ponto — motor binário novo (payoff, expiração, stake, liquidação) |
| N-04b | V1 §2.2 (novo) | G5 | EM ESCOPO | Backtest e R1 simulam retorno spot; o payoff binário é uma função degrau, sem expiração fixa — motor binário novo (payoff, expiração, stake, liquidação) |
| N-05 | V1 §2.2 (novo) | G5 | EM ESCOPO | Backtest investe 100% do capital por trade, sem stake (all-in) — motor binário novo (payoff, expiração, stake, liquidação) |
| N-06 | V1 §2.2 (novo) | G5 | EM ESCOPO | Máquina de estados de posição única descarta sinais sobrepostos — motor binário novo (payoff, expiração, stake, liquidação) |
| N-18 | V1 §2.2 (novo) | G5 | EM ESCOPO | Fuso horário e alinhamento de expiração não existem — motor binário novo (payoff, expiração, stake, liquidação) |
| N-19 | V1 §2.2 (novo) | G5 | EM ESCOPO | Execução no close seguinte custa 1 minuto: 6,7% da vida da opção — motor binário novo (payoff, expiração, stake, liquidação) |
| N-28 | V1 §2.2 (novo) | G5 | EM ESCOPO | Sinais de fronteira perdidos; janelas liquidam apostas antes da expiração — motor binário novo (payoff, expiração, stake, liquidação) |
| N-37 | V1 §2.2 (novo) | G5 | EM ESCOPO | Métricas de equity (Sharpe/Calmar/CAGR/time-in-market/B&H) não têm sentido binário — motor binário novo (payoff, expiração, stake, liquidação) |
| N-38 | V1 §2.2 (novo) | G5 | EM ESCOPO | Enum de sinais não tem CALL/PUT/AGUARDAR — motor binário novo (payoff, expiração, stake, liquidação) |
| C-34 | E15 | G6 | EM ESCOPO | E15 — teste do coletor não cobre Q2 — lab/coleta/qualidade M1 (granularidade inicial do novo objetivo) |
| C-38 | Etapa 1 | G6 | EM ESCOPO | Q1 — volume zero real nos dados — lab/coleta/qualidade M1 (granularidade inicial do novo objetivo) |
| C-39 | Etapa 1 | G6 | EM ESCOPO | Q2 — fallback troca timeframe silenciosamente — lab/coleta/qualidade M1 (granularidade inicial do novo objetivo) |
| C-40 | Etapa 1 | G6 | EM ESCOPO | T1 — `data_manifest` não persistido — lab/coleta/qualidade M1 (granularidade inicial do novo objetivo) |
| C-42 | Etapa 1 | G6 | EM ESCOPO | GAPS — gaps truncados em 10, qualidade ignorada pelo lab — lab/coleta/qualidade M1 (granularidade inicial do novo objetivo) |
| C-44 | Etapa 1 | G6 | EM ESCOPO | PERF — `fetch_all` em toda chamada + gargalo em `record_contexts` — lab/coleta/qualidade M1 (granularidade inicial do novo objetivo) |
| C-45 | Etapa 1 | G6 | EM ESCOPO | IDX — `verify_integrity` O(n), sem índices além de PK/`seq` — lab/coleta/qualidade M1 (granularidade inicial do novo objetivo) |
| C-70 | Etapa 1 | G6 | EM ESCOPO | Warm-up 35/200/250 — pisos divergentes — lab/coleta/qualidade M1 (granularidade inicial do novo objetivo) |
| N-01 | V1 §2.2 (novo) | G6 | EM ESCOPO | O laboratório trava em M1: `periods_per_year_for` não conhece `1m` — lab/coleta/qualidade M1 (granularidade inicial do novo objetivo) |
| N-02 | V1 §2.2 (novo) | G6 | EM ESCOPO | M1 via Coinbase é possível, mas a coleta de 2 anos custa 3.504 requisições sem resume — lab/coleta/qualidade M1 (granularidade inicial do novo objetivo) |
| N-11 | V1 §2.2 (novo) | G6 | EM ESCOPO | Latência e cache: TTL de 15 min e chave sem timeframe tornam o dado "ao vivo" defasado ou trocado — lab/coleta/qualidade M1 (granularidade inicial do novo objetivo) |
| N-12 | V1 §2.2 (novo) | G6 | EM ESCOPO | Walk-forward em M1 explode: 484 janelas com o default atual — lab/coleta/qualidade M1 (granularidade inicial do novo objetivo) |
| N-13 | V1 §2.2 (novo) | G6 | EM ESCOPO | VWAP e OBV sem âncora: em M1 viram "VWAP de 2 anos" — lab/coleta/qualidade M1 (granularidade inicial do novo objetivo) |
| N-14 | V1 §2.2 (novo) | G6 | EM ESCOPO | Escala M1: ~1 milhão de contextos, dedup O(n) e verificação O(n) sem índices — lab/coleta/qualidade M1 (granularidade inicial do novo objetivo) |
| N-15 | V1 §2.2 (novo) | G6 | EM ESCOPO | Qualidade em alta frequência: 1 minuto faltante já é gap; revisões de candle não existem; gaps invisíveis ao backtest — lab/coleta/qualidade M1 (granularidade inicial do novo objetivo) |
| N-16 | V1 §2.2 (novo) | G6 | EM ESCOPO | Não existe caminho de coleta M1 ponta a ponta — lab/coleta/qualidade M1 (granularidade inicial do novo objetivo) |
| N-17a | V1 §2.2 (novo) | G6 | EM ESCOPO | Warm-up e lookbacks em linhas mudam de unidade com o timeframe — lab/coleta/qualidade M1 (granularidade inicial do novo objetivo) |
| N-17b | V1 §2.2 (novo) | G6 | EM ESCOPO | Indicadores e regime (ctx-v1) nunca validados para M1 — lab/coleta/qualidade M1 (granularidade inicial do novo objetivo) |
| N-32 | V1 §2.2 (novo) | G6 | EM ESCOPO | SELL ignora volume; MACD ignora volume por completo — lab/coleta/qualidade M1 (granularidade inicial do novo objetivo) |
| N-40 | V1 §2.2 (novo) | G6 | EM ESCOPO | `standardize` não valida espaçamento regular nem completude — lab/coleta/qualidade M1 (granularidade inicial do novo objetivo) |
| N-41 | V1 §2.2 (novo) | G6 | EM ESCOPO | Chunk Coinbase sem asserção de contagem nem margem no limite de 300 — lab/coleta/qualidade M1 (granularidade inicial do novo objetivo) |
| C-47 | Etapa 1 | G7 | EM ESCOPO | I14 — monitor/relatórios não explicam os `null`s de bootstrap — decisão/calibração/risco/monitor binários (módulos novos) |
| C-48 | Etapa 1 | G7 | EM ESCOPO | MON-2 — degradação sem IC — decisão/calibração/risco/monitor binários (módulos novos) |
| C-66 | Etapa 1 | G7 | EM ESCOPO | MON-1 — snapshot sem avaliação inventa `max_drawdown=0.0` — decisão/calibração/risco/monitor binários (módulos novos) |
| N-21 | V1 §2.2 (novo) | G7 | EM ESCOPO | Não existe estimador de probabilidade calibrada em lugar nenhum — decisão/calibração/risco/monitor binários (módulos novos) |
| N-22 | V1 §2.2 (novo) | G7 | EM ESCOPO | `risk/` spot é inaplicável a binárias — decisão/calibração/risco/monitor binários (módulos novos) |
| N-23 | V1 §2.2 (novo) | G7 | EM ESCOPO | `RiskManager` não persiste estado: restart esquece o circuito do dia — decisão/calibração/risco/monitor binários (módulos novos) |
| N-24 | V1 §2.2 (novo) | G7 | EM ESCOPO | Seletor "ficar_de_fora" não vira AGUARDAR sem mudar o contrato — decisão/calibração/risco/monitor binários (módulos novos) |
| N-25 | V1 §2.2 (novo) | G7 | EM ESCOPO | Monitor não detecta degradação de calibração — decisão/calibração/risco/monitor binários (módulos novos) |
| N-34 | V1 §2.2 (novo) | G7 | EM ESCOPO | Evolução por substring de título não sobrevive a binárias — decisão/calibração/risco/monitor binários (módulos novos) |
| C-10 | Etapa 1 | G8 | EM ESCOPO | N1 — `-0.0` quebra a cadeia de hashes — infraestrutura compartilhada tocada pelo caminho binário |
| C-37 | Etapa 1 | G8 | EM ESCOPO | N2 — `np.timedelta64` quebra o hash — infraestrutura compartilhada tocada pelo caminho binário |
| C-57 | Etapa 1 | G8 | EM ESCOPO | GOD — funções longas / god class — infraestrutura compartilhada tocada pelo caminho binário |
| C-58 | Etapa 1 | G8 | EM ESCOPO | DUP — duplicação de lógica — infraestrutura compartilhada tocada pelo caminho binário |
| C-59 | Etapa 1 | G8 | EM ESCOPO | DEP — dependências sem pin nem lock — infraestrutura compartilhada tocada pelo caminho binário |
| C-68 | Etapa 1 | G8 | EM ESCOPO | SET-FREEZE — `set` não congelado em `_freeze_value` — infraestrutura compartilhada tocada pelo caminho binário |
| C-69 | Etapa 1 | G8 | EM ESCOPO | ADX fora de `compute_all` — infraestrutura compartilhada tocada pelo caminho binário |
| C-71 | Etapa 1 | G8 | EM ESCOPO | CLEAR-RO — `clear_read_only` sem registro — infraestrutura compartilhada tocada pelo caminho binário |
| C-72 | Etapa 1 | G8 | EM ESCOPO | VERIF-OK — `verify_integrity` dá `ok` com mismatches recuperáveis — infraestrutura compartilhada tocada pelo caminho binário |
| C-74 | Etapa 1 | G8 | EM ESCOPO | M10 — "âncora externa" é espelho local — infraestrutura compartilhada tocada pelo caminho binário |
| C-77 | Etapa 1 | G8 | EM ESCOPO | GITIGNORE — não cobre `evidencias/`, `*.sqlite` fora de `storage/`, `*.log` — infraestrutura compartilhada tocada pelo caminho binário |
| C-78 | Etapa 1 | G8 | EM ESCOPO | NO-FROZENDICT — `learning/engine.py` não usa `FrozenDict` — infraestrutura compartilhada tocada pelo caminho binário |
| N-42 | V1 §2.2 (novo) | G8 | EM ESCOPO | Config sem validação; janela 11h–17h sem uso — infraestrutura compartilhada tocada pelo caminho binário |
| N-03 | V1 §2.2 (novo) | G9 | EM ESCOPO | B3/FIIs em M1 são impossíveis nas fontes atuais — decisão de escopo do novo objetivo (universo, 1d) |
| N-39 | V1 §2.2 (novo) | G9 | EM ESCOPO | Séries 1d no novo objetivo: para que servem? — decisão de escopo do novo objetivo (universo, 1d) |
| C-50 | Etapa 1 | G10 | EM ESCOPO | TEST-FRACO — testes fracos ou ausentes por módulo — testes do caminho binário |
| C-51 | Etapa 1 | G10 | EM ESCOPO | BORDA — sem teste de borda de congelamento/corte nem truncamento — testes do caminho binário |
| N-36 | V1 §2.2 (novo) | G10 | EM ESCOPO | Simulação e testes não cobrem o mundo binário — testes do caminho binário |
| C-33 | E14 | G11 | FORA | E14 — testes do seletor codificam `wf_windows = 6` — só afeta o seletor spot / B3-FIIs — fora do universo binário |
| C-35 | E16 | G11 | FORA | E16 — sem regressão do WF 1d — só afeta o seletor spot / B3-FIIs — fora do universo binário |
| C-36 | E17 | G11 | FORA | E17 — A10 compara líquido com benchmark bruto — só afeta o seletor spot / B3-FIIs — fora do universo binário |
| C-41 | Etapa 1 | G11 | FORA | WF-1 — aritmética do walk-forward errada para B3/FIIs — só afeta o seletor spot / B3-FIIs — fora do universo binário |
| C-43 | Etapa 1 | G11 | FORA | PROV — proventos mistos sem marcação comparável — só afeta o seletor spot / B3-FIIs — fora do universo binário |
| C-67 | Etapa 1 | G11 | FORA | TOKEN-QS — token Brapi via env em query string — só afeta o seletor spot / B3-FIIs — fora do universo binário |
| C-52 | Etapa 1 | G12 | FORA | DOCS — documentos desatualizados que contradizem o código — higiene/documentação do spot suspenso — não bloqueia binárias |
| C-53 | Etapa 1 | G12 | FORA | D2/I7 — atestação da âncora desatualizada — higiene/documentação do spot suspenso — não bloqueia binárias |
| C-54 | Etapa 1 | G12 | FORA | D6 — convenção de contagem nunca declarada — higiene/documentação do spot suspenso — não bloqueia binárias |
| C-60 | Etapa 1 | G12 | FORA | MORTO — código morto e placeholders — higiene/documentação do spot suspenso — não bloqueia binárias |
| C-73 | Etapa 1 | G12 | FORA | FLOCK — `_try_exclusive_lock` devolve `True` sem fcntl — higiene/documentação do spot suspenso — não bloqueia binárias |
| C-75 | Etapa 1 | G12 | FORA | UNUSED-IMPORTS — imports não usados — higiene/documentação do spot suspenso — não bloqueia binárias |
| C-76 | Etapa 1 | G12 | FORA | ABS-PATH — caminhos absolutos no código — higiene/documentação do spot suspenso — não bloqueia binárias |
| C-79 | Etapa 1 | G12 | FORA | ONE-SHOT — scripts one-shot/demo commitados — higiene/documentação do spot suspenso — não bloqueia binárias |
| C-80 | Etapa 1 | G12 | FORA | SLEEPS — testes concorrentes dependem de `time.sleep` — higiene/documentação do spot suspenso — não bloqueia binárias |
| N-43 | V1 §2.2 (novo) | G12 | FORA | Docstring do `core/__init__.py` desatualizada — higiene/documentação do spot suspenso — não bloqueia binárias |

*Fim do Apêndice A — 127 itens (111 em escopo, 16 fora). Verificação: G1 16 + G2 18 + G3 9 + G4 11 + G5 9 + G6 21 + G7 9 + G8 13 + G9 2 + G10 3 = 111; G11 6 + G12 10 = 16; 111 + 16 = 127.*
