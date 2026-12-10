# PROPOSTA ORION — OPÇÕES BINÁRIAS V2.2

**Adendo complementar à V2/V2.1 — estudo técnico direcionado pedido pelo Atlas, repassado por Kauã em 09/12/2026.**

| Campo | Valor |
|---|---|
| Documento | `docs/PROPOSTA_ORION_OPCOES_BINARIAS_V2.2.md` |
| Status | **RASCUNHO — NÃO COMMITADO. B0 NÃO AUTORIZADA.** |
| Data | 09/12/2026 (montagem em 10/12/2026) |
| HEAD | `104bc33` (inalterado; nenhum commit, nenhuma alteração de código, banco, configurações, testes ou documentos existentes) |
| Natureza | Trabalho exclusivamente documental e de simulação reproduzível. Nenhuma implementação no sistema. Nenhum acesso ao holdout (`storage/history_4y/`). |
| Autoria | 5 rascunhos de especialistas (só-leitura) + montagem e verificação independente pela Debi |
| Ambiente | Python 3.12.3, numpy 2.5.5, `~/workspace/orion/.venv/bin/python`. Seed mestra **7** (mesma da V2.1). |

---

## 0. Capa — o que a V2.2 é, o que mudou em relação à V2.1, status e notação

### 0.1 O que a V2.2 é

A V2.2 é o estudo técnico direcionado que o Atlas pediu antes de qualquer aprovação da B0, em resposta à V2.1 (revisão de 09/12/2026, repassada pelo Kaua). Ela responde a 5 perguntas, uma por especialista, todas por simulação reproduzível e cálculo analítico — nenhuma por implementação:

1. **Amostra operacional por cenário** (Especialista 1): recalcular a amostra operacional — o fator n/10,99 foi derivado de decisões a cada minuto com expiração de 15 min e não pode ser aplicado automaticamente a ~5 trades/dia. Simular 5/dia espaçadas, concentradas, em rajadas, entre regimes e dependência entre dias/semanas, com autocorrelação e n_efetivo por cenário.
2. **Poder do teste de EV** (Especialista 2): recalcular o poder — 2.551 foi derivado para payout fixo 80% e acerto 58%. Calcular o poder do teste de EV por operação com payout variável, empates/reembolsos, diferentes taxas de acerto, vantagens econômicas verdadeiras, dependência temporal e frequências — sem substituir o teste de EV por binomial com payout médio.
3. **Reavaliação dos 15,4 anos** (Especialista 5): em que condições os 15,4 anos são corretos, superestimados ou subestimados, com cenários e intervalos, sem fator arbitrário.
4. **R1 e validação — estudo ampliado** (Especialista 3): circular como primário, blocos como comparação, estudo ampliado com regimes longos e seleção de sinais pendentes, sem declarar método aprovado antes de FP e cobertura.
5. **C-OP3/C-OP4 e C_lat** (Especialista 4): coerência da divisão C-OP3/C-OP4 com a decisão do Atlas — C-OP4 usará C_lat exclusivamente como estresse t+1; C-OP3 já contém a latência realizada.

Entrega complementar: scripts reproduzíveis, seeds, versões, comandos, logs e CSVs; amostra por cenário, poder por vantagem, tempo de coleta por frequência, limitações e decisões. **Separar executado de analítico e de hipótese** — em todo o relatório.

### 0.2 O que mudou em relação à V2.1

| Item da V2.1 | Estado após a V2.2 |
|---|---|
| Fator de dependência n/10,99 aplicado a 5 trades/dia (§2.1, §2.4B) | **Corrigido.** O 10,99 é exato para decisão contínua a cada minuto (reproduzido até a 4ª casa decimal, §1) e superestima a dependência em todos os padrões de ~5/dia medidos, por 3,2×–11,4×. O divisor é propriedade do padrão de operação, não do ativo — tem de ser medido por padrão (§1, §7). |
| Piso de poder 2.551 efetivas (§2.4B) | **Confirmado como âncora exata no caso em que foi derivado** (payout fixo 80%, p_cond=58%, e=0; binomial exato reexecutado: n=2.551 → poder 0,8012; §2). **Reexpresso por EV**: 2.551 vale só para EV≈+4,4%; a grade por EV é 197.757 (+0,5%) / 49.418 (+1%) / 12.343 (+2%) / 3.080 (+4%) (§2). |
| "15,4 anos" para poder 80% a 5/dia (§2.4B) | **Corrigido para um intervalo: 1,3–4,8 anos** a 5 trades/dia, EV=+4,4%, poder 80%, conforme o padrão (divisor 0,96–3,47). Superestimado por 3,2×–11,4× nesse caso. Para EV≤2%, o prazo volta a ser inalcançável (6,8–23,5 anos) — a conclusão da V2.1 estava errada no mecanismo e certa no espírito para vantagens pequenas (§3). |
| Veredito B6b "SEM PODER-OPERACIONAL quase sempre" (§2.4B) | **Reescrito por padrão e por EV.** Cai como afirmação estrutural (um candidato espaçado com EV≈+4,4% atinge poder 80% em ~1,3 ano); mantém-se como veredito esperado do forward de 12 meses para EV≤2% em qualquer padrão e para rajadas mesmo com EV≈+4,4% (§3, §7). |
| R1: circular (b) primário, blocos-dia (c') sensibilidade (V2.1 §3.7) | **Mantido como recomendação, ainda sem aprovação.** Ampliado para R_ds=500, N_rep=1.000, 5 cenários nulos (regime longo de 5 dias, seleção AR(1) por limiar). (b) e (c') são empiricamente equivalentes (diferença de FP indistinguível de zero em todos os cenários); (b) falha o gate em S-N4 por 1 dataset (k=26 vs k_max=25) — artefacto de fio de navalha, não evidência contra (b). Uniforme (a) condenado em todos os cenários (FP 0,126–0,288). Payout viajando com a aposta condenado (FP até 0,410–0,520). **Nenhum método declarado aprovado** (§4). |
| Cobertura BB dia: divergência 0,908/0,888 (V2.1) vs 0,855 (V2) | **Não explicada por nenhuma hipótese de implementação testada.** Estimativa apertada a R=2.000: S0 0,890, S3 0,883 — o 0,908 era um R=500 com sorte a favor. Ruído Monte Carlo (R=200) passa a ser compatível (p=0,136), mas sem o código do piloto original (inexistente no repositório) a hipótese de implementação não pode ser fechada. O 0,855 continua sem poder ser citado. BB dia cumpre os critérios reformulados em S0/S3 a R=2.000 — o que **não** é aprovação (§4). |
| C-OP4 / C_lat: "[uma só leitura, a fixar: (i) latência real medida OU (ii) estresse t+1]" (V2.1 §5.5 item 2) | **Resolvido: (ii), por decisão do Atlas.** A decisão é coerente como regra — mas a justificativa "evitar dupla contagem" não se sustenta como enunciada: a leitura realizada também seria coerente (teorema da tradução, §5.2.3). A armadilha real de dupla contagem é outra: C_div^medido já absorve a latência realizada (§5). M_total passa a ser heterogêneo (traduções realizadas + estresse prospectivo). Texto normativo proposto na §5.5. |
| M_total = 14,25 pp; limiar 69,81% (V2.1, C_payout=3,30 arredondado) | **Valor exato: M_total = 14,22 pp; limiar 69,78%** (C_payout exato 3,27 pp). Diferença de 0,03 pp, por arredondamento (DV-A2, §5, Apêndice). |
| V2 §4.3: BB dia 0,855 descrito como "~4 erros padrão" de distância | **Corrigido.** O correto é o EP combinado: 5,3 pp são 1,89 EP combinados, não 4 (§4.7.1). |

### 0.3 Status

- **B0 continua NÃO AUTORIZADA.** Nada neste documento autoriza implementação, operação real, acesso ao holdout ou alteração de qualquer critério de produção.
- **Nenhum método é declarado aprovado neste documento.** O R1 (circular e blocos) passa em 9 das 10 células método×cenário a R_ds=500, mas a aprovação exige R_ds=2.000 e os itens da §4.8. O BB dia passa em S0/S3 a R=2.000, mas a aprovação exige o estudo completo (9 cenários, 12 meses). O teste de EV é o método decisório para C-OP3 por especificação da V2/V2.1, não por aprovação nova desta V2.2.
- **Direção do novo ORION: aprovada pelo Atlas (revisão da V1). Arquitetura: não aprovada como especificação final.** A V2.2 é insumo para essa decisão, não a decisão.
- **Decisões de escopo pendentes de Kauã/Atlas** (§7, §9): aceitar o veredito SEM PODER / aumentar frequência / exigir vantagem maior / mudar o critério (V2.1 §9/Q6, com os preços corrigidos); poder 90% vs 80%; bicaudal vs unilateral; como tratar o IC largo do estresse C_lat a 5 trades/dia.

### 0.4 Notação (herdada da V2.1 §0.4, com os acréscimos da V2.2)

`p_cond` = taxa de acerto condicional (empates excluídos do denominador); `p_all` = taxa de acerto sobre todas as apostas; `e` = fração de empates; `q` = payout (fração do stake); `p*(q) = 1/(1+q)` = breakeven por nível de payout; `EV` = valor esperado por aposta (stake=1); `M_total` = margem total de C-OP4, em pontos percentuais (pp) de taxa de acerto; `n_efetivo` = número de observações independentes equivalentes (`n_bruto / d`); `d` = divisor de dependência (fator de inflação da variância); `IC_inf`/`IC_sup` = limites do intervalo de confiança; `FP` = taxa de falso positivo; `R_ds` = nº de datasets no estudo de R1; `N_rep` = nº de réplicas de R1 por dataset; `D` = expiração (15 min, hipótese principal); `C_div` = custo de divergência; `C_lat` = custo/estresse de latência (nesta V2.2, exclusivamente o estresse t+1, salvo indicação explícita); `C_payout` = custo de payout; `f_flip` = fração de desfechos que viram ao deslocar a entrada; `α` = fração adversa das viradas.

### 0.5 Separação executado / analítico / hipótese — convenção do relatório

- **EXECUTADO** — produzido por um script desta missão (ou da V2.1, quando indicado), com seed, versão, comando e log citados. Reproduzível byte a byte (ver Apêndice).
- **ANALÍTICO** — derivado por álgebra neste relatório ou nos rascunhos, com fórmula e valores mostrados. Não é medição.
- **HIPÓTESE** — distribuição, parâmetro ou cenário declarado para o estudo, a medir em dados reais. Não é fato sobre o mercado.
- **REPORTADO** — herdado da V2/V2.1 sem reexecução. Nada reportado é apresentado como reproduzido — salvo onde o Apêndice regista reexecução pelo montador.

Os rascunhos dos 5 especialistas estão em `docs/v2.2/drafts/` (`sec1_amostra.md`, `sec2_poder.md`, `sec3_anos.md`, `sec4_r1.md`, `sec5_cop.md`). Este relatório os integra, confronta e verifica; onde um rascunho corrige outro ou a V2.1, isso está registado nas §8–§10, não escondido.

---

## 1. Amostra operacional por cenário

**Fonte:** Especialista 1, `docs/v2.2/drafts/sec1_amostra.md`. **Executado:** `docs/v2.2/scripts/sim_amostra_cenarios.py` (56,8 s na entrega; 37,2 s na reexecução do montador), seed mestra 7, 400 réplicas × 180 dias por cenário, 5 trades/dia (n=900 por réplica), expiração D=15 min, payout q=0,80 fixo (contexto), empates e=0 por construção.

### 1.1 Veredito em uma frase

O 10,99 **superestima a dependência em todos os padrões de ~5 operações/dia simulados** (o divisor real fica entre ~1,0 e ~3,5, não 11) — mas **não é um teto conservador universal**: ele é exato para operação a cada minuto, e um padrão com rajadas mais densas ou alinhamento de regime mais forte que o simulado pode excedê-lo. **O divisor é propriedade do padrão de operação (estratégia × mercado), não do ativo — tem de ser medido por padrão, nunca importado de outro.**

### 1.2 Cenário-limite R0: reprodução do 10,99 (executado)

Reprodução exata do desenho da V2.1 §2.1 / `sim_dependencia.py` parte B: 4.000 caminhos × 3.000 min, seed 7, 1 decisão CALL/min, D=15 min. Σρ_k = 4,9955; fator de inflação analítico **10,9911**; inflação empírica n=150 → **10,60** (previsto finito 10,65), n=1500 → **10,74** (previsto 10,96); `p_cond` empírico 0,4994; não-sobrepostas (1/15 min): corr lag-1 0,0010. **O 10,99 está REPRODUZIDO até a 4ª casa decimal, e o valor n=150 = 10,60 da V2.1 também** (o valor 10,22 da V2 continua NÃO reproduzido, como já registado na V2.1 §2.1). A comparação da §1.4 parte portanto de uma referência confirmada, não contestada.

Fórmula de sobreposição (analítica, verificada pelo montador — Apêndice): ρ(k) = (2/π)·arcsin((15−k)/15); lag-1 = 0,7662.

### 1.3 Desenho comum (executado)

Log-preço em grade M1, 180 dias × 1.440 min/dia (mercado 24/7, cripto). Incremento por minuto `N(0, 1) + drift por minuto` (drift 0 no modelo base; componentes de dia/semana/regime conforme o cenário). Direção conforme o cenário (CALL sempre, salvo indicação); expiração D=15 min; desfecho `Y = 1{dir · S > 0}`, `S` = soma dos 15 incrementos entrada → expiração. Métricas (lag em TRADES): ρ_k = Corr(Y_i, Y_{i+k}) por pooling das 400 réplicas (~360 mil pares por lag; SE ≈ 0,0017); fator de inflação do correlograma `F(K) = 1 + 2·Σ_{k=1..K} (1 − k/n)·ρ_k` com corte pré-registrado K_trunc (primeiro lag a partir do qual |ρ_k| < 2·SE por 3 lags consecutivos); **divisor empírico** = Var(Ȳ_r) entre as 400 réplicas ÷ p̄(1−p̄)/n — medida direta de Var(Ȳ), sem hipótese de truncamento. **O divisor reportado é o empírico**; o do correlograma é a decomposição que explica de onde vem a dependência.

### 1.4 Tabela consolidada de tamanho de amostra por cenário (executado)

Divisor = empírico (variância entre réplicas); F_trunc e F(200) ao lado como checagem. Razão = divisor / 10,99.

| Cenário (5 trades/dia) | ρ_1 | ρ_5 | ρ_10 | F_trunc (K) | F(200) | **Divisor d** | n_eff / trade bruto | d ÷ 10,99 | Dias p/ n_eff=1.000 (C-OP1) | Dias p/ n_eff=2.551 (poder C-OP3) | n_eff em 12 meses |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| R0 — 1 decisão/min (limite) | 0,766 | 0,465 | 0,216 | 10,99 (analítico) | — | **10,99** | 0,091 | 1,00 | 2.198 (6,0 a) | 5.621 (**15,4 a**) | **166** |
| (a) espaçadas | −0,002 | −0,000 | −0,000 | 1,00 (0) | 0,94 | **0,96** | 1,04 | 0,09 | **192** | **490 (1,3 a)** | **1.899** |
| (b) concentradas 2h | +0,000 | −0,002 | −0,001 | 1,00 (0) | 0,98 | **1,00** | 1,00 | 0,09 | 200 | 510 (1,4 a) | 1.824 |
| (b2) 2h + drift local | +0,032 | −0,001 | +0,000 | 1,16 (4) | 1,12 | **1,11** | 0,90 | 0,10 | 222 | 567 (1,6 a) | 1.641 |
| (c) rajadas 1–3 min | +0,540 | +0,002 | −0,003 | 3,18 (4) | 3,31 | **3,30** | 0,30 | 0,30 | 661 (1,8 a) | 1.685 (4,6 a) | 553 |
| (c2) rajadas 1 min | +0,614 | −0,001 | +0,001 | 3,71 (4) | 3,71 | **3,47** | 0,29 | 0,32 | 694 (1,9 a) | 1.770 (4,8 a) | 526 |
| (e) drift dia+semana | +0,099 | +0,028 | +0,025 | 2,49 (32) | 2,49 | **2,47** | 0,41 | 0,22 | 493 (1,3 a) | 1.259 (3,4 a) | 740 |
| (d) regimes trend-foll. | +0,044 | +0,015 | +0,012 | 1,74 (28)† | 1,98 | **1,99** | 0,50 | 0,18 | 397 (1,1 a) | 1.013 (2,8 a) | 919 |
| (d2) regimes, dir. aleatória | +0,000 | −0,001 | +0,000 | 1,00 (0) | 0,97 | **0,97** | 1,04 | 0,09 | 193 | 493 (1,4 a) | 1.890 |

† F_trunc subestima em (d) pelo corte da cauda longa — ver §1.5. O divisor correto é o empírico / F(200).

Fonte: `docs/v2.2/results/sim_amostra_cenarios_resumo.csv` (1 linha por cenário, com divisores, SEs e calendário) e `sim_amostra_cenarios_correlograma.csv` (ρ_k, lags 1–200, por cenário).

### 1.5 Leituras por cenário (executado, com as checagens analíticas do rascunho)

- **(a)/(b) — espaçar elimina a sobreposição.** Sem sobreposição e sem drift, trades espaçados são independentes (divisor ≈ 1,0). Concentrar 5 trades em 2h **não cria dependência nenhuma** no modelo base — o que importa é o espaçamento ser ≥ 15 min, não a janela do dia. (b) ≡ (a) sob passeio aleatório puro.
- **(b2) — drift local compartilhado.** Condições intradiárias compartilhadas criam dependência real, mas pequena para a magnitude simulada (drift de 15 min com DP = 1,0 ≈ 0,26·σ_15): divisor ≈ 1,1.
- **(c)/(c2) — rajadas.** O padrão de ~5/dia com maior dependência de curto alcance (ρ_1 = 0,54 / 0,61), mas o divisor fica em **≈ 3,3–3,5** — 3,2×–3,3× abaixo do 10,99 — porque a correlação morre no lag 5 (a rajada acaba). Checagem analítica: a fórmula de sobreposição da V2.1 prevê cada lag (ρ_1 ≈ 0,8 × 0,674 = 0,54, observado 0,5404; Σρ ≈ 1,10 → F ≈ 3,2, observado 3,18). Para o divisor se aproximar de 10,99 seria preciso operar a cada minuto durante muitas horas seguidas (o próprio R0), não 5 trades/dia em rajada.
- **(e) — drift dia+semana.** Mesmo com trades perfeitamente espaçados (sem sobreposição), drift compartilhado por dia e por semana gera **divisor ≈ 2,5** — maior que o da rajada em alcance (35 lags vs 4), menor em magnitude. Espaçar elimina a dependência de sobreposição, **não** a de componentes compartilhados. Refutação empírica, neste modelo, da leitura ingénua de "espaçar resolve" (V2.1 §2.1: válida só no modelo base sem drift). Checagem analítica por componentes de variância (probit): divisor ≈ 2,64 vs 2,47 simulado.
- **(d) — regimes trend-following.** Divisor **≈ 2,0**, com cauda longa (ρ ainda 0,012 no lag 10, ~0,003 no lag 30, até ~lag 100). **O corte pré-registrado falha aqui:** F_trunc = 1,744 (K=28) subestima o divisor porque a cauda fina e longa soma ~0,23 — sob decaimento geométrico lento, o corte por significância individual subestima o divisor; F(200) ≈ divisor empírico é o número correto. Lição metodológica para a §2 e para qualquer medição futura: o corte tem de ser justificado pelo decaimento, não por um limiar de significância por lag — ou o divisor empírico (variância entre réplicas) tem de acompanhar o correlograma como checagem obrigatória. Atenção: `p_médio` = 0,6024 neste cenário, **por construção** (a direção é alinhada com o drift do regime) — não é uma descoberta sobre estratégias reais.
- **(d2) — o achado mecanístico mais importante.** Regimes e drifts idênticos a (d), mas direção sorteada independentemente por trade: a dependência **desaparece** (divisor ≈ 1,0). A dependência de regime não é propriedade do mercado sozinho: ela só existe quando o sinal **se alinha ao regime** (ou quando a direção persiste). Qualquer afirmação sobre "dependência de regime" tem de especificar a estratégia.

### 1.6 Consequências para a V2.1 §2.4

- **Muda:** o veredito "SEM PODER-OPERACIONAL quase sempre" da V2.1 era artefato do fator 10,99 aplicado a 5/dia. Com o divisor do próprio padrão, um candidato espaçado atinge n_eff = 1.000 em ~200 dias e 2.551 em ~1,3 ano; um candidato em rajadas, em ~1,8 e ~4,6 anos.
- **Não muda:** (i) o requisito continua a ser expresso em **observações efetivas** (n_eff ≥ 1.000 para C-OP1, ≥ 2.551 para o poder do C-OP3) — só o multiplicador bruto→efetivo é por padrão; (ii) 12 meses de forward a 5/dia em rajadas ainda dão n_eff ≈ 550, muito abaixo de 2.551 — o veredito SEM PODER continua plausível para padrões de rajada, mas já não para padrões espaçados; (iii) nada disto é medição em dados reais: são números de modelo sintético (ver §6), e o divisor do candidato real tem de ser medido na sua própria sequência de trades.
- **Implicação para C-OP1/C-OP2:** o quadro de amostragem continua a precisar de declaração (V2.1 §2.4), e agora com um motivo a mais: o divisor da divergência (observação contínua 1/min) e o divisor dos trades do candidato (5/dia, padrão próprio) são números diferentes, medidos em sequências diferentes. Não há um único "fator de dependência do ORION". A regra `n/15` da V2 superestima a dependência ainda mais que o 10,99 em todos os cenários aqui (15 vs divisores 1,0–3,5).

### 1.7 Correção feita durante a execução (registada, não escondida)

A primeira execução somava o correlograma só em lags amostrados (1, 2, 3, 5, 10, …) e subestimou F em (d)/(e) (ex.: (e) F(50) = 2,03 vs divisor empírico 2,47). A causa foi identificada — lags intermédios omitidos da soma — e o script passou a calcular **todos os lags inteiros 1–200**; após a correção, F_trunc/F(200) e o divisor empírico concordam dentro do erro de Monte Carlo em todos os cenários, salvo o corte de cauda de (d) (§1.5), que é uma limitação do critério de corte, não do cálculo. Os CSVs e o log finais são os da segunda execução.

---

## 2. Poder estatístico do teste de EV

**Fonte:** Especialista 2, `docs/v2.2/drafts/sec2_poder.md` (leu o rascunho do Especialista 1 integralmente antes de entregar; os divisores assumidos foram confrontados com os empíricos — ver §2.9 e §10). **Executado:** `docs/v2.2/scripts/sim_poder_ev.py` (104,6 s na entrega; 88,8 s na reexecução do montador), Monte Carlo com R=400 caminhos por célula, seed 7. **Analítico:** fórmulas fechadas de EV, variância e poder (aproximação normal com crítico t), divisores por espaçamento derivados da fórmula de correlação da V2.1 §2.1, e todas as tabelas de n_efetivo. **Hipótese:** distribuições de payout variável (uniforme 70–90%, discreta 70/80/90) e cenário de Cov(p,q)≠0 (κ=±0,6); fração de empates e=2%/5%; grade de 1 decisão/min e espaçamentos de 2/5/15 min; ausência de dependência além da expiração no modelo base.

### 2.1 Veredito em uma frase

O piso da V2.1 — **2.551 efetivas** para poder 80% — **se mantém quase exato no caso em que foi derivado** (payout fixo 80%, p_cond=58%, sem empates: 2.544 pela aproximação normal, 2.551 exato) e **muda pouco** com payout variável independente (±0,3%) e com empates a p_cond fixo (+2% a +5%); ele **cresce muito** quando a vantagem econômica cai (porque o que o teste detecta é a EV, não a taxa de acerto) e **cresce 34%** sob seleção adversa entre payout e acerto (Cov(p,q)<0).

### 2.2 Desenho do teste de EV por operação

Retorno por operação (stake=1): `r_i = +q_i` (vitória), `−1` (derrota), `0` (empate, reembolso). Hipóteses, unilateral, α=5%: H0: E[r] ≤ 0; H1: E[r] > 0. Estatística: `t = r̄ / (s / √n_efetivo)`, rejeita H0 ⟺ t > t_{0,95; n_efetivo−1}. O teste usa `n_efetivo` — não `n` bruto — no denominador. Usar `n` bruto é exatamente o erro do Wilson ingênuo da V2.1 §2.2: com 1.000 brutas sobrepostas (n_eff=91), o IC ingênuo é 3,25× mais estreito que o correto. O quantil t foi implementado sem scipy (beta incompleta por fração contínua) e verificado: t0,95(df=10)=1,8125; df=30 → 1,6973; df=100 → 1,6602; df=1000 → 1,6464 — todos exatos até a 4ª casa.

Variância por aposta, com empates e payout variável (definições fixas da V2/V2.1): `E[r] = (1−e)·(E_q[p(q)·(1+q)] − 1)`; `E[r²] = (1−e)·(E_q[p(q)·q² + (1−p(q))])`; `Var(r) = E[r²] − E[r]²`. Sob H0, o nulo justo é `p0(q) = 1/(1+q)` **por nível de payout** (não pela média). Com payout fixo q=0,80 e e=0: Var0(r) = q = 0,80 (σ0=0,8944); sob a alternativa p_cond=58%: σ1=0,8884. Poder (aproximação normal com crítico t, validada pelo MC na §2.7): `poder(n_eff) = 1 − Φ((t_{0,95}·σ0 − μ·√n_eff)/σ1)`; `n_eff(poder) = ((t_{0,95}·σ0 + z_poder·σ1)/μ)²`. **O poder depende de μ, σ0 e σ1 — não de p_cond isoladamente.**

### 2.3 A âncora 2.551 — exata, e por quê (executado + verificado pelo montador)

Com payout fixo e sem empates, `r̄` é função linear da contagem de vitórias — o teste de EV **é** o teste binomial nesse caso especial. Reexecução (script, seção B1): binomial exato, p0=55,56%, p1=58%, α=5% unilateral: n=2.543 → poder 0,7943; **n=2.551 → poder 0,8012**; n=2.555 → 0,7933 (o poder exato não é monótono em n por discretização do crítico). A aproximação normal do teste de EV dá n80=2.544 — 7 trades abaixo do exato: **erro de aproximação, não de método**. O montador recalculou independentemente o binomial exato (log-espaço, Apêndice) e confirma: n=2.551 → poder 0,8012; n=2.543 → 0,7943; n=2.555 → 0,7933. A aproximação normal independente do montador dá 2.543,1 — diferença < 0,1% face aos 2.544 do rascunho. **O 2.551 da V2.1 está confirmado como âncora exata do teste de EV no caso fixo/sem empates.**

### 2.4 Por que não um teste binomial (proibição respeitada)

O teste binomial com payout médio é **proibido como método** nesta missão e em toda a V2.2, por três motivos demonstrados na §2.8: (i) ele testa `p_cond > 1/(1+q̄)`, que **não** equivale a `E[r]>0` quando q varia ou Cov(p,q)≠0; (ii) ele ignora a variância extra do payout variável e dos empates; (iii) ele ignora a dependência (usa n bruto). O binomial aparece abaixo **só** como comparação didática do erro, nunca como recomendação.

### 2.5 Tabela consolidada de poder por vantagem econômica (analítico; âncora executada)

Poder 80%/90%, payout fixo q=0,80, e=0 (CSV `sim_poder_ev_nefetivo.csv`, 60 linhas). Escala: o n_eff cresce com `1/EV²` (dobrar a EV divide o n por ~4). EV=+0,5% exige **64×** o n de EV=+4,0%. Poder 90% custa **+38%** de n sobre poder 80% em toda a grade (fator (z90/z80)² ≈ 1,385).

| EV verdadeira por aposta | p_cond necessária (q=0,80) | n_efetivo (poder 80%) | n_efetivo (poder 90%) |
|---:|---:|---:|---:|
| +0,5% | 55,83% | **197.757** | 273.890 |
| +1,0% | 56,11% | **49.418** | 68.433 |
| +2,0% | 56,67% | **12.343** | 17.087 |
| +4,0% | 57,78% | **3.080** | 4.260 |
| **+4,4% (caso V2.1: p_cond=58%)** | 58,00% | **2.544** (≈2.551 exato) | 3.519 |

Grade por taxa de acerto (QFIX, e=0; CSV `sim_poder_ev_por_pcond.csv`): p_cond=55% → EV −1,00% (**abaixo do breakeven 55,56%: nunca rejeita H0 com poder acima de α, não importa o n**); 58% → +4,40% → 2.544/3.519; 60% → +8,00% → 767/1.058; 65% → +17,00% → 168/230. **p_cond sem q é número órfão.** Com empates a p_cond fixa, n80 sobe ~5% (e=5%: 58% → 2.678; 60% → 807; 65% → 177).

### 2.6 Payout variável, empates e covariância (analítico + MC)

Cenários de payout (**hipóteses declaradas, a medir**): QFIX q=0,80 fixo; QUNI q ~ Uniforme[0,70; 0,90] independente; QDIS q ∈ {0,70; 0,80; 0,90}, probs 25/50/25, independente; QADV q ∈ {0,70; 0,90}, 50/50, p(q)=p̄−0,6·(q−0,80) (adversa); QFAV idem com +0,6 (favorável).

- **Payout variável independente: efeito desprezível.** QUNI/QDIS ficam dentro de **±0,3%** do QFIX em toda a grade (EV=1%: 49.418 → 49.533 / 49.476). Motivo: com E[q]=0,80 fixo, a EV não muda e a variância só ganha o termo `p·Var(q)` — Var(q)=0,0033 contra Var(r)≈0,79. **O que importa é a covariância, não a variância do payout.**
- **Empates — o sinal do efeito depende do que se fixa** (os dois fatos não se contradizem): **a EV fixa**, empates reduzem o n (EV=+0,5%: e=0 → 197.757; e=2% → 193.800; e=5% → 187.865, −5,0%); **a p_cond fixa**, empates aumentam o n (p_cond=58%: e=0 → 2.544; e=2% → 2.596; e=5% → 2.678, +5,3%). O efeito é **pequeno (±5%)** nas duas leituras — não é ele que decide o veredito. O erro a evitar é confundir as leituras.
- **Cov(p,q)≠0 — o efeito que realmente importa.** A p_cond média fixa (58%, e=0): QFIX EV +4,40% → 2.544; QUNI/QDIS +4,40% → 2.550/2.548 (+0,2%); **QADV EV +3,80% → 3.406 (+34%)**; QFAV EV +5,00% → 1.983 (−22%). Com a mesma taxa de acerto média (58%), a seleção adversa **corta 0,60 pp de EV** e exige **862 efetivas a mais**. A EV fixa: QADV exige p_cond média maior para a mesma EV (EV=+4,0%: QFIX 57,78% vs QADV 58,11%), mas o n_eff é quase idêntico (3.080 vs 3.073) — **a covariância age sobre a EV, não sobre o n diretamente.** Um candidato avaliado só por p_cond média e payout médio pode parecer ter EV=+4,4% e ter, de fato, +3,8% — e o teste com n=2.551 teria poder 69%, não 80% (§2.8).

Onde o 2.551 se mantém, onde cresce e onde cai (poder 80%): caso V2.1 exato **2.551** (âncora); payout variável independente 2.548–2.550 (**mantém**, ±0,2%); empates e=2%/5% (p=58% fixo) 2.596/2.678 (+2%/+5%); seleção adversa QADV 3.406 (**+34%**); seleção favorável 1.983 (−22%); EV=+2,0% 12.343 (×4,8); EV=+1,0% 49.418 (×19,4); EV=+0,5% 197.757 (×77,5); EV=+8,0% 767 (×0,30); EV=+17% 168 (×0,066); poder 90% em vez de 80% ×1,385 (+38%). **Síntese: o 2.551 é robusto a payout variável independente e a empates, frágil à covariância payout×acerto, e dominado pela EV: ele é o n para EV≈4,4%, não um número universal. Qualquer discussão de "n suficiente" sem declarar a EV alvo é vazia.**

### 2.7 Poder por frequência — o forward de 12 meses (analítico + MC)

Poder do teste (QFIX, e=0) em função do n_efetivo disponível (CSV `sim_poder_ev_poder.csv`):

| n_efetivo | Poder (p=58%, EV 4,4%) | Poder (p=60%, EV 8,0%) | Poder (QADV p=58%, EV 3,8%) |
|---:|---:|---:|---:|
| 100 | 0,120 | 0,219 | 0,106 |
| **166** (12 meses a 5/dia, d=10,99) | **0,152** | **0,305** | **0,132** |
| 250 | 0,190 | 0,405 | 0,162 |
| 500 | 0,291 | 0,639 | 0,241 |
| 1.000 | 0,464 | 0,885 | 0,380 |
| 2.551 | 0,801 | 0,998 | 0,693 |
| 5.000 | 0,968 | 1,000 | 0,915 |

O forward de 12 meses do candidato a 5 trades/dia entrega n_eff≈166 (V2.1 §2.4B, divisor 10,99) — poder **15%** para a vantagem realista de 4,4%, e **30%** mesmo para EV=8,0%. Com o divisor do próprio padrão (§1), 12 meses a 5/dia dão n_eff entre 526 (rajada 1 min) e 1.899 (espaçadas) — poder para EV=4,4% entre **0,30** e **0,69**, e para EV=2,0% entre **0,13** e **0,25**. O veredito de 12 meses continua SEM PODER para EV≤2% em qualquer padrão, e para rajadas mesmo com EV=4,4% — mas um candidato espaçado com EV=4,4% chega a poder 0,69 em 12 meses e a 0,80 em ~1,3 ano (§3).

**Verificação por Monte Carlo (executado).** Desenho: passeio aleatório de preço (drift zero) + shift por trade `a(q)=√15·Φ⁻¹(p_cond(q))`; empates sorteados independentemente do desfecho; teste t com n_eff=n_bruto/divisor; R=400 caminhos por célula, seed 7 (CSV `sim_poder_ev_mc.csv`, 16 células). Veredito: nenhuma divergência sistemática. Desvio médio ≈ +0,002; desvio máximo 0,074 (M4, n=1.000) — compatível com o erro de Monte Carlo (SE ≈ 0,02–0,025 por célula, R=400; 16 células, alguns desvios de ~2–3 SE são esperados). O tamanho empírico (M0: 0,040 vs 0,050 nominal) confirma que o teste com n_eff **mantém α** sob a dependência de sobreposição — o que o teste com n bruto não faz (V2.1 §2.2: cobertura de 37% para IC 90% nominal). A fórmula analítica de poder está validada para uso nas tabelas de decisão; o MC não foi rodado para n_eff>10.000 (custo computacional) — esses valores são analíticos, não executados.

### 2.8 Comparação didática — o erro do binomial com payout médio (analítico)

O que o teste binomial (p0=55,56%, p1=p̄, payout médio 0,80) **alegaria** vs o poder real do teste de EV (CSV `sim_poder_ev_didatico_binomial.csv`):

| Cenário (p̄=58%) | EV verdadeira | n que o EV-test exige (80%) | Poder que o binomial alega nesse n | Poder real do EV-test em n=2.551 |
|---|---:|---:|---:|---:|
| QUNI | +4,40% | 2.550 | 0,795 (≈correto) | 0,800 |
| QDIS | +4,40% | 2.548 | 0,793 (≈correto) | 0,800 |
| **QADV** | **+3,80%** | **3.406** | **0,888 (superestima)** | **0,693** |
| **QFAV** | **+5,00%** | **1.983** | **0,702 (subestima)** | **0,880** |

Sob seleção adversa, o binomial recomendaria 2.551 trades alegando poder ~80–89%, quando o poder real é **69%** — o candidato seria aprovado como "testado" sem estar. Com payout independente, o binomial quase acerta — o que o torna **mais perigoso**: ele parece funcionar nos casos fáceis e falha silenciosamente no caso que importa (Cov≠0). Esta é a demonstração pedida pelo Atlas de por que o teste de EV não pode ser substituído pelo binomial.

### 2.9 Divisores de dependência usados — e confronto com o Especialista 1

Divisores **desta seção** (CSV `sim_poder_ev_divisores.csv`), derivados da fórmula de correlação da V2.1 §2.1 `ρ(k)=(2/π)·arcsin((15−k)/15)`, D=15 min, para **espaçamento contínuo** entre decisões (analítico, salvo 10,99 e 1,00, executados):

| Espaçamento entre decisões | Divisor d | Origem |
|---:|---:|---|
| 1 min (contínuo) | **10,99** | V2.1 §2.1, executado (reproduzido pelo Esp. 1, R0) |
| 2 min | 5,59 | derivado da mesma fórmula |
| 5 min | 2,36 | derivado da mesma fórmula |
| ≥15 min (não-sobrepostas) | **1,00** | V2.1 §2.1, executado (corr lag-1 0,0010) |
| conservador | 15,00 | V2.1 §2.1 (n/15) |

**Confronto com o Especialista 1 (§1, lido pelo Especialista 2 antes de entregar).** Os divisores empíricos dele são por **padrão de operação a 5 trades/dia** (não por espaçamento contínuo), e por isso não são o mesmo objeto que os da tabela acima — mas são consistentes com ela em magnitude e a confirmam onde se sobrepõem: (a)/(b)/(d2) 0,96/1,00/0,97 ↔ d=1,00 (≥15 min) — **confirma**; (b2) 1,11 — entre 1,00 e 2,36, sem equivalente contínuo; (e) 2,47 ≈ d=2,36 (espac. 5 min) — **coincidência numérica, mecanismos diferentes** (drift dia/semana vs sobreposição); (d) 1,99 — sem equivalente contínuo (dependência de regime, não de sobreposição); (c)/(c2) 3,30/3,47 — entre 2,36 (5 min) e 5,59 (2 min), **ordem de grandeza confirma**. Três pontos do §1 que afetam esta seção: (i) o 10,99 é exato para decisão contínua a cada minuto e superestima a dependência em **todos** os padrões de 5/dia (3,2×–11×); (ii) espaçar elimina a dependência de sobreposição, **não** a de componentes compartilhados ((e) dá d=2,47 com trades perfeitamente espaçados — o divisor 1,00 só vale no modelo base sem drift); (iii) o corte do correlograma por significância individual **falha sob decaimento lento** (§1.5) — os divisores derivados desta seção não usam truncamento (soma analítica exata até o lag 14), por isso não sofrem esse viés — mas qualquer medição futura pelo método do correlograma sofre.

**O que prevalece:** para decisões contínuas com espaçamento fixo, os divisores desta tabela; para padrões de ~5/dia, os divisores empíricos do Especialista 1 (§1.4). Nenhum fator fixo — nem 10,99, nem 15, nem 3,5 — substitui a medição no padrão do candidato real.

**Calendário por divisor de espaçamento contínuo (analítico; CSV `sim_poder_ev_calendario.csv`, 96 linhas)** — tempo para atingir n_eff(poder 80%), QFIX, e=0:

| EV | n_eff 80% | 1 trade/dia, d=1 | 5/dia, d=1 | 5/dia, d=2,36 | 5/dia, d=10,99 | 5/dia, d=15 | 20/dia, d=10,99 |
|---|---:|---:|---:|---:|---:|---:|---:|
| +0,5% | 197.757 | 542 a | 108 a | 256 a | 1.191 a | 1.625 a | 298 a |
| +1,0% | 49.418 | 135 a | 27 a | 64 a | 298 a | 406 a | 74 a |
| +2,0% | 12.343 | 34 a | 6,8 a | 16 a | 74 a | 102 a | 19 a |
| +4,0% | 3.080 | 8,4 a | 1,7 a | 4,0 a | 19 a | 25 a | 4,6 a |

Leitura: **só EV≥4% é testável dentro de uma década**, e só com frequência alta ou espaçamento que elimine a dependência. Os números com d=10,99 a 5/dia reproduzem a V2.1 (15,4 anos para o caso 58%: 2.544×10,99/5/365 = 15,3 anos — a diferença de 0,1 ano é o arredondamento 2.544 vs 2.551). A correção pelo divisor por padrão está na §2.10 e na §3.

### 2.10 Correção pelo divisor por padrão (Especialista 1, §1.4)

Para a frequência operacional realista (5 trades/dia, padrão próprio), os divisores empíricos do §1 mudam o calendário do caso V2.1 (n_eff=2.551, EV=+4,4%):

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

**O que muda:** o "15,4 anos" cai para **1,3–4,8 anos** conforme o padrão. O veredito "SEM PODER quase sempre" era artefato do 10,99 aplicado a 5/dia. **O que não muda:** (i) o requisito em observações efetivas (n_eff≥2.551 para poder 80% a EV=4,4%) — só o multiplicador bruto→efetivo é por padrão; (ii) para EV≤2%, mesmo o padrão espaçado exige 6,8 anos (d=1) a 5/dia — o veredito SEM PODER continua o esperado no forward de 12 meses; (iii) nada disto é medição em dados reais.

---

## 3. Reavaliação dos 15,4 anos

**Fonte:** Especialista 5, `docs/v2.2/drafts/sec3_anos.md` (leu os rascunhos dos Especialistas 1 e 2). **Executado (fonte primária, citado com origem):** divisores por padrão do §1; n_efetivo por EV do §2. **Analítico (derivado neste rascunho, sem execução nova de Monte Carlo):** todas as tabelas de tempo de coleta — aritmética `anos = n_eff × d / (f × 365)` sobre os números executados acima — e os fatores de sensibilidade. Script `docs/v2.2/scripts/calc_anos_v22.py`, log `docs/v2.2/logs/calc_anos_v22.log`, CSV `docs/v2.2/results/calc_anos_cenarios.csv` (90 linhas: 5 EVs × 6 divisores × 3 frequências). **Hipótese:** que o divisor medido a 5 trades/dia valha a 1 ou 20 trades/dia (não foi medido — ver §3.6); as distribuições de payout/empates do §2 (QADV, e=2%/5%); a estacionariedade de EV, p_cond, q e e ao longo de anos de coleta.

### 3.1 Veredito em uma frase

**Os 15,4 anos são a resposta correta a uma pergunta que o candidato real não faz:** eles valem exatamente se o candidato operar a cada minuto (divisor 10,99) com vantagem de EV=+4,4% — e, fora dessas duas hipóteses juntas, o tempo real fica entre **1,3 e 4,8 anos** a 5 trades/dia para a mesma vantagem (divisor medido por padrão, 0,96–3,47), ou **muito acima** de 15,4 anos se a vantagem for menor que ~+2,5% (6,8 anos já com EV=+2% e divisor ≈1; 27 anos com EV=+1%).

### 3.2 O que a V2.1 afirmou — e a decomposição das hipóteses por trás dos 15,4 anos

A V2.1 §2.4(B) calcula: poder 80% para detectar `p_cond = 58%` vs `p* = 55,56%` exige `n_eff = 2.551` apostas independentes (binomial exato); com o fator de inflação do modelo base (×10,99), isso são 28.038 brutas; a 5 trades/dia, **15,4 anos** — e, em 12 meses de forward (1.825 trades, n_eff ≈ 166), poder próximo do alfa. Recomputado neste rascunho (log `calc_anos_v22.log`): `2.551 × 10,99 / (5 × 365) = 15,36 anos` (com o n analítico 2.544: 15,32 anos — o Especialista 2 registra 15,3 na sua §5). O montador confirma independentemente: 15,36 anos (n=2.551) e 15,32 anos (n=2.544). **A conta fecha; o que está em questão são as hipóteses que ela embute.**

| # | Hipótese embutida nos 15,4 anos | Origem | Status após os itens 1 e 2 |
|---|---|---|---|
| H1 | Vantagem exigida EV = **+4,4%/aposta** (p_cond = 58%, q = 0,80 fixo, e = 0) | V2.1 §2.4(B) | É **uma** vantagem, não a vantagem. O n_eff escala com 1/EV² (§2.5): EV=+2% → 12.343; EV=+1% → 49.418; EV=+0,5% → 197.757. |
| H2 | Divisor de dependência **d = 10,99** (1 decisão/min, expiração 15 min) aplicado a um candidato de **5 trades/dia** | V2.1 §2.1 | **Falsa para 5/dia.** O 10,99 é exato para decisão contínua a cada minuto (§1.2) e superestima a dependência em todos os padrões de 5/dia medidos: 3,2×–11,4× (§1.4). |
| H3 | Frequência constante de **5 trades/dia, 365 dias/ano** | V2.1 §2.4(B) | Convenção de calendário (cripto 24/7). Se a operação for só em dias úteis (261 dias/ano), o tempo multiplica por **1,40** (§3.5). Se a frequência real for menor que 5/dia, o tempo cresce na proporção inversa. |
| H4 | Poder **80%**, teste **unilateral**, α = 5% | V2.1 §2.4(B); §2.2 | Convenção mantida nas tabelas; poder 90% custa **+38%** de n (fator 1,385, §2.5); bicaudal custa **+27%** (3.240 vs 2.551, §2.10 nota 7). |
| H5 | Payout **fixo** q = 0,80, Cov(p,q) = 0, empates e = 0 | V2.1 §2.4(B) | Payout variável independente muda o n em ±0,3% (§2.6 — irrelevante). **Cov(p,q) adversa é o que pesa:** a p_cond média fixa de 58%, n_eff vai de 2.544 a **3.406 (+34%)** (§2.6). Empates a p_cond fixa: +2% (e=2%) a +5% (e=5%) no n (§2.6). |
| H6 | Nenhuma dependência além da sobreposição de 15 min (sem regimes, sem drift compartilhado, sem divergência de corretora, sem volatilidade clustering) | Modelo base, V2.1 §2.1 | O modelo base é o **piso**, não o teto: regimes alinhados e drift dia/semana **somam** dependência mesmo sem sobreposição (§1: (d) d=1,99 e (e) d=2,47 com trades espaçados). Volatilidade clustering e divergência de corretora não foram modeladas em nenhum dos dois itens — o divisor real do candidato pode exceder o medido (§3.6). |
| H7 | EV, p_cond, q, e **constantes** ao longo de toda a coleta | Implícita | Hipótese de trabalho dos dois itens. Com regimes, o poder efetivo cai (a variância entre regimes soma-se à variância dentro — §2.10 nota 5). Coletar por 5–15 anos atravessa regimes que o teste agregado não distingue. |

**Leitura da decomposição:** os 15,4 anos são o produto de H1 × H2 × H3 (`2.551 × 10,99 / 1.825 por ano`). H1 e H2 são as duas alavancas que decidem tudo — e H2 está demonstradamente errada para 5/dia, enquanto H1 é uma escolha de vantagem, não um fato sobre o candidato. Nenhuma das duas pode ser lida como propriedade do mercado.

### 3.3 Tabela consolidada de tempo estimado de coleta por frequência (analítico sobre números executados)

Fórmula: `anos = n_eff × d / (f × 365)`, com n_eff executado do §2 (QFIX, e=0) e d executado do §1. Os divisores representativos são os **medidos**: d≈1 cobre (a) 0,96 / (b) 1,00 / (d2) 0,97 (usa-se 1,00; o intervalo exato da §3.4 usa 0,961); d≈2 é (d) regimes trend-following, 1,99; d≈2,5 é (e) drift dia+semana, 2,47; d≈3,5 é (c2) rajadas de 1 min, 3,47 (pior medido); d=10,99 é o limite R0; d=15,00 é o conservador n/15. **Atenção de leitura:** os divisores foram medidos a 5 trades/dia; as colunas de 1 e 20 trades/dia usam-nos como **cenário** (parâmetro), não como medição — ver §3.6.

**Tabela principal — 5 trades/dia, poder 80% (poder 90% entre parênteses):**

| EV | p_cond (q=0,80) | n_eff 80% (90%) | d≈1 | d≈2 | d≈2,5 | d≈3,5 | d=10,99 | d=15 |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| +0,5% | 55,83% | 197.757 (273.890) | **108 a** (150 a) | 216 a (299 a) | 268 a (371 a) | 376 a (521 a) | 1.191 a (1.649 a) | 1.625 a |
| +1,0% | 56,11% | 49.418 (68.433) | **27 a** (38 a) | 54 a (75 a) | 67 a (93 a) | 94 a (130 a) | 298 a (412 a) | 406 a |
| +2,0% | 56,67% | 12.343 (17.087) | **6,8 a** (9,4 a) | 13,5 a (18,6 a) | 16,7 a (23,1 a) | 23,5 a (32,5 a) | 74 a (103 a) | 101 a |
| +4,0% | 57,78% | 3.080 (4.260) | **1,7 a** (2,3 a) | 3,4 a (4,7 a) | 4,2 a (5,8 a) | 5,9 a (8,1 a) | 18,5 a (25,7 a) | 25,3 a |
| **+4,4%** | **58,00%** | **2.544 (3.519)** | **1,4 a** (1,9 a) | **2,8 a** (3,8 a) | **3,4 a** (4,8 a) | **4,8 a** (6,7 a) | **15,3 a** (21,2 a) | **20,9 a** |

Fonte: `calc_anos_cenarios.csv`. Com o n exato 2.551 em vez do analítico 2.544, a linha de +4,4% fica 1,40 / 2,78 / 3,45 / 4,85 / 15,36 / 20,96 anos — diferença < 0,3%, irrelevante para qualquer conclusão.

**Por frequência — EV=+4,4% e EV=+2,0% (poder 80%; poder 90% entre parênteses):**

| EV | Divisor | 1 trade/dia | 5 trades/dia | 20 trades/dia |
|---|---|---:|---:|---:|
| +4,4% | d≈1 | 7,0 a (9,6 a) | **1,4 a** (1,9 a) | 0,35 a (0,48 a) |
| +4,4% | d≈2 | 13,9 a (19,2 a) | **2,8 a** (3,8 a) | 0,69 a (0,96 a) |
| +4,4% | d≈2,5 | 17,2 a (23,8 a) | **3,4 a** (4,8 a) | 0,86 a (1,2 a) |
| +4,4% | d≈3,5 | 24,2 a (33,5 a) | **4,8 a** (6,7 a) | 1,2 a (1,7 a) |
| +4,4% | d=10,99 | 76,6 a (106 a) | **15,3 a** (21,2 a) | 3,8 a (5,3 a) |
| +2,0% | d≈1 | 33,8 a (46,8 a) | **6,8 a** (9,4 a) | 1,7 a (2,3 a) |
| +2,0% | d≈2 | 67,3 a (93,2 a) | **13,5 a** (18,6 a) | 3,4 a (4,7 a) |
| +2,0% | d≈3,5 | 117 a (162 a) | **23,5 a** (32,5 a) | 5,9 a (8,1 a) |
| +2,0% | d=10,99 | 372 a (514 a) | **74 a** (103 a) | 18,6 a (25,7 a) |

**Ler a coluna de 20/dia com a ressalva da §3.6:** o divisor a 20/dia não foi medido. Vinte trades/dia espaçados por 72 min ao longo de 24 h teriam d≈1 por construção (sem sobreposição); concentrados em 2 h (1 a cada 6 min), o espaçamento cai para a faixa em que o Especialista 2 deriva d=2,36 (5 min) a d=5,59 (2 min) pela fórmula de correlação da V2.1 §2.1 (analítico, §2.9) — ou seja, a coluna de 20/dia com d≈1 só vale se os 20 trades forem espaçados; se forem concentrados, o divisor correto está entre 2,4 e 5,6 e o tempo real é 2,4×–5,6× o da coluna d≈1. A frequência ajuda **na proporção inversa só se o espaçamento não colapsar**.

**O que muda com cada alavanca (tudo mais constante, a 5/dia, EV=+4,4%):** frequência 5 → 20/dia divide o tempo por 4 (1,4 a → 0,35 a com d≈1) — **se** o divisor não subir com a concentração; 5 → 1/dia multiplica por 5 (1,4 a → 7,0 a com d≈1; 15,3 a → 76,6 a com d=10,99). Vantagem exigida maior: EV +2% → +4,4% divide o tempo por ~4,9 (6,8 a → 1,4 a com d≈1), porque n_eff ∝ 1/EV²; EV +4,4% → +8% (p_cond = 60%) divide por mais ~3,3 (n_eff = 767): 1,4 a → 0,42 a com d≈1. A vantagem é a alavanca mais forte que existe — e a única que não depende de operar mais. Dependência real menor que a do modelo de 1 minuto: trocar d=10,99 pelo divisor do padrão divide o tempo por 10,99/d: **11,4×** (d=0,96), **5,5×** (d=1,99), **4,4×** (d=2,47), **3,2×** (d=3,47). É a maior correção single da V2.1, e ela sozinha tira os 15,4 anos do mapa.

### 3.4 Quando os 15,4 anos são corretos, superestimados ou subestimados

**Corretos — as hipóteses que precisam ser verdadeiras ao mesmo tempo.** Os 15,4 anos são corretos se **e somente se** (a menos de arredondamento) valerem em conjunto: (i) a vantagem a detectar é EV=+4,4% (p_cond=58%, q=0,80, e=0, Cov(p,q)=0); (ii) o divisor é 10,99 — isto é, o candidato opera **a cada minuto** durante janelas longas (o cenário R0); (iii) a frequência é 5/dia, 365 dias/ano; (iv) poder 80%, unilateral, α=5%. Basta **uma** delas falhar para o número mudar — e (ii) falha por construção para qualquer candidato de ~5/dia. Generalizando: 15,4 anos são exatos, a 5/dia e poder 80%, para a vantagem de equilíbrio EV* da tabela abaixo (analítico: `EV* = 4,4% × √(2.544 / n_eff*)`, `n_eff* = 15,4×5×365/d` — verificado pelo montador, Apêndice):

| Divisor | n_eff* para 15,4 anos a 5/dia | EV* em que 15,4 anos são exatos |
|---:|---:|---:|
| d≈1 | 28.105 | **EV* = +1,32%** |
| d≈2 (1,99) | 14.123 | **EV* = +1,87%** |
| d≈2,5 (2,47) | 11.379 | **EV* = +2,08%** |
| d≈3,5 (3,47) | 8.099 | **EV* = +2,47%** |
| d=10,99 | 2.557 | **EV* = +4,39%** (≈ o caso V2.1) |
| d=15,00 | 1.874 | **EV* = +5,13%** |

Leitura: com divisor ≈1, os 15,4 anos seriam a resposta certa **para uma vantagem de +1,3%** — não para +4,4%. A V2.1 acertou o número para a combinação errada de hipóteses.

**Superestimados — e por quanto (a 5/dia, EV=+4,4%, poder 80%):**

| Condição | Tempo real | Fator de superestimação |
|---|---|---:|
| Padrão espaçado (a), d=0,96 | **1,3 ano** (490 dias, §1.4) | **11,4×** |
| Concentradas 2 h (b), d=1,00 | **1,4 ano** (510 dias) | **11,0×** |
| 2 h + drift local (b2), d=1,11 | **1,6 ano** (567 dias) | **9,9×** |
| Regimes trend-following (d), d=1,99 | **2,8 anos** (1.013 dias) | **5,5×** |
| Drift dia+semana (e), d=2,47 | **3,4 anos** (1.259 dias) | **4,4×** |
| Rajadas 1–3 min (c), d=3,30 | **4,6 anos** (1.685 dias) | **3,3×** |
| Rajadas 1 min (c2), d=3,47 | **4,8 anos** (1.770 dias) | **3,2×** |
| EV=+8% (p_cond=60%), d≈1 | **0,42 ano** (n_eff=767) | **37×** |
| Frequência 20/dia espaçados, EV=+4,4%, d≈1 | **0,35 ano** | **44×** (com a ressalva da §3.6) |

**Intervalo revisado (a resposta pedida): a 5 trades/dia, EV=+4,4%, poder 80%, o tempo de coleta é de 1,3 a 4,8 anos conforme o padrão de dependência** — mínimo (a) espaçadas, d=0,96 (1,34 ano com o n exato 2.551); máximo (c2) rajadas de 1 min, d=3,47 (4,85 anos). Com o n analítico 2.544: 1,34–4,84 anos. O 15,4 anos está superestimado por **3,2× a 11,4×** nesse caso. (Verificado pelo montador: 2.551×0,961/1.825 = 1,34 ano; 2.551×3,470/1.825 = 4,85 anos.)

**Subestimados — e por quanto:**

| Condição | Tempo real | Fator de subestimação vs. 15,4 anos |
|---|---|---:|
| EV=+2,0% (d≈1, 5/dia) | **6,8 anos** — ainda abaixo de 15,4 | — (ainda superestimado) |
| EV=+1,0% (d≈1, 5/dia) | **27 anos** | **1,8×** |
| EV=+0,5% (d≈1, 5/dia) | **108 anos** | **7,0×** |
| EV=+1,0% (d≈3,5, 5/dia) | **94 anos** | **6,1×** |
| EV=+0,5% (d≈3,5, 5/dia) | **376 anos** | **24×** |
| Cov(p,q) adversa QADV (p̄=58%, n_eff=3.406), d=10,99, 5/dia | **20,5 anos** | **1,34×** |
| Cov(p,q) adversa, d≈1–3,5, 5/dia | **1,8–6,5 anos** (vs. 1,3–4,8 sem Cov) | **1,34×** sobre o intervalo revisado |
| Empates e=5% a p_cond=58% fixa (n_eff=2.678), d=10,99 | **16,1 anos** | **1,05×** |
| Frequência 1/dia (EV=+4,4%, d=10,99) | **76,6 anos** | **5,0×** |
| Poder 90% em vez de 80% (EV=+4,4%, d=10,99) | **21,2 anos** | **1,38×** |
| Poder 90%, intervalo revisado (d=0,96–3,47) | **1,9–6,7 anos** | **1,38×** sobre o intervalo |
| Teste bicaudal (EV=+4,4%, d=10,99) | **19,5 anos** (n_eff=3.240) | **1,27×** |
| Só dias úteis, 261 dias/ano (qualquer cenário) | ×**1,40** sobre o tempo | **1,40×** |
| Divisor real > 10,99 (rajadas mais densas que (c2), regime mais persistente que (d), volatilidade clustering, divergência de corretora — **não medido**) | Desconhecido, acima de 15,4 anos | Não quantificável — ver §3.6 |

**O ponto de viragem:** a 5/dia, os 15,4 anos passam de superestimados a subestimados quando a vantagem cai abaixo de EV* ≈ **+1,3%** (d≈1) a **+2,5%** (d≈3,5) — tabela da §3.4. Abaixo disso, nem o divisor corrigido salva o prazo: EV=+1% exige 27–94 anos a 5/dia em qualquer padrão medido, e EV=+0,5% exige 108–376 anos. A conclusão da V2.1 ("inalcançável") estava errada no **mecanismo** (culpava o divisor) e certa no **espírito** para vantagens pequenas: para EV≤2%, o veredito de 12 meses continua sendo SEM PODER em qualquer padrão (§3.5).

### 3.5 O que isso implica para o veredito B6b "SEM PODER-OPERACIONAL quase sempre"

A V2.1 §2.4(B) conclui: "com a frequência plausível de sinais do candidato, o veredito operacional B6b será quase sempre SEM PODER-OPERACIONAL, não aprovação ou reprovação". A frase tem duas leituras — e elas têm destinos diferentes:

- **Leitura estrutural ("nunca haverá poder") — CAI.** O "quase sempre" era artefato do fator 10,99 aplicado a 5/dia. Com o divisor do próprio padrão, um candidato espaçado com EV≈+4,4% atinge poder 80% em ~1,3 ano e já tem poder **0,69** em 12 meses (§2.10); um candidato em rajadas, poder 0,30–0,31 em 12 meses e 0,80 em 4,6–4,8 anos. O poder deixa de ser inalcançável por construção e passa a ser uma questão de **calendário e padrão** — mensurável, não estrutural.
- **Leitura de 12 meses ("no forward de 12 meses, o veredito esperado é SEM PODER") — MANTÉM-SE, com qualificações por padrão e por EV.** Poder em 12 meses a 5/dia, EV=+4,4% (§2.10, calculado sobre os n_eff do §1): (a) 0,69; (b) 0,68; (b2) 0,64; (d) 0,44; (e) 0,38; (c) 0,31; (c2) 0,30; V2.1 (d=10,99) 0,15. Para EV=+2,0%: poder 0,13–0,25 em qualquer padrão; para EV=+8,0% (p_cond=60%): 0,30 com d=10,99 (§2.7). Ou seja: **em 12 meses, SEM PODER é o veredito esperado para EV≤2% em qualquer padrão, e para padrões de rajada mesmo com EV≈+4,4% — mas não para um candidato espaçado com EV≈+4,4%, que chega a 0,69 e cruza 0,80 em ~1,3 ano.**

| Cenário (12 meses de forward, 5/dia) | Poder (EV=+4,4%) | Poder (EV=+2%) | B6b se mantém? |
|---|---|---|---|
| Espaçadas (a)/(b), d≈1 | 0,68–0,69 | 0,13–0,25 | **Não** para EV≈4,4% (poder atingível em ~1,3 a); **sim** para EV≤2% |
| 2 h + drift (b2), d=1,11 | 0,64 | ~0,2 | **Não** para EV≈4,4% (~1,6 a); **sim** para EV≤2% |
| Regimes (d), d=1,99 | 0,44 | ~0,15–0,2 | **Parcial**: 2,8 anos para poder 80% — SEM PODER em 12 meses, mas não "quase sempre" |
| Drift dia+semana (e), d=2,47 | 0,38 | ~0,15 | **Parcial**: 3,4 anos — idem |
| Rajadas (c)/(c2), d=3,3–3,5 | 0,30–0,31 | ~0,13 | **Sim** em 12 meses (4,6–4,8 anos para poder 80%) |
| V2.1 (d=10,99) | 0,15 | — | Era o caso que gerou o "quase sempre" — **não se aplica a 5/dia** |

**Consequência para a especificação:** o status SEM PODER-OPERACIONAL deve ser declarado **por padrão e por EV declarada** (§2, D2.3), com o prazo para poder 80% ao lado — "SEM PODER em 12 meses; poder 80% em ~1,3 ano neste padrão" é informação; "SEM PODER quase sempre" sem qualificação é desinformação. O C-OP1 (n_eff ≥ 1.000) tem o mesmo perfil: a 5/dia, 192 dias (a) a 694 dias (c2) — alcançável em < 2 anos em qualquer padrão medido (§1.4), contra 6,0 anos com d=10,99.

**Decisão de escopo que fica para Kauã/Atlas (não tomada aqui):** com os números acima na mesa, as quatro vias da V2.1 §9/Q6 continuam abertas, mas com os preços corrigidos — (i) **aceitar o veredito** SEM PODER como resultado normal do forward de 12 meses (ele continua sendo o esperado para EV≤2% e para rajadas); (ii) **aumentar a frequência** (20/dia espaçados dividem o tempo por 4 — mas só se o divisor for medido no novo padrão, §3.6); (iii) **exigir vantagem maior** (a alavanca mais forte: EV +2% → +4,4% divide o tempo por ~4,9; mas exigir +4,4% de um candidato real é uma escolha de escopo, não um fato); (iv) **mudar o critério** (ex.: veredito por subamostra espaçada descartando 14/15 das apostas, V2 §4.5 plano B3(ii), ou aceitar SEM PODER com prazo declarado em vez de veredito binário). Nenhuma destas vias pode ser escolhida silenciosamente — e nenhuma é recomendada por este rascunho, que só entrega os preços.

### 3.6 Intervalos revisados (resumo)

| Caso | Intervalo revisado | Intervalo da V2.1 (para comparação) |
|---|---|---|
| Tempo de coleta, 5/dia, EV=+4,4%, poder 80% | **1,3–4,8 anos** (d=0,96–3,47) | 15,4 anos (d=10,99) |
| Idem, poder 90% | **1,9–6,7 anos** | 21,2 anos |
| Idem, com Cov(p,q) adversa QADV | **1,8–6,5 anos** | 20,5 anos |
| Idem, EV=+2,0%, poder 80% | **6,8–23,5 anos** | 74 anos |
| Idem, EV=+1,0%, poder 80% | **27–94 anos** | 298 anos |
| Idem, EV=+0,5%, poder 80% | **108–376 anos** | 1.191 anos |
| C-OP1 (n_eff=1.000), 5/dia | **192–694 dias** (0,5–1,9 ano) | 6,0 anos |
| n_eff em 12 meses de forward, 5/dia | **526–1.899** (vs. 166 na V2.1) | 166 |

**Frase de bolso:** a 5 trades/dia, o tempo para poder 80% é **`n_eff(EV) × d / 1.825` anos** — com n_eff da grade do §2 e d do padrão do candidato. Para a vantagem do caso V2.1 (+4,4%): **1,3–4,8 anos**. Para vantagens realistas menores (+1–2%): **7–94 anos** — aí sim, inalcançável no prazo de um forward.

---

## 4. R1 e validação — estudo ampliado

**Fonte:** Especialista 3, `docs/v2.2/drafts/sec4_r1.md`. **Executado:** `docs/v2.2/scripts/sim_r1_ampliado.py` (1.137,1 s na entrega; 1.659,9 s na reexecução do montador, 3 CSVs byte-idênticos — ver Apêndice) e `docs/v2.2/scripts/sim_cobertura_ampliado.py` (92,2 s na entrega; 85,7 s na reexecução do montador, 3 CSVs byte-idênticos). R_ds=500 datasets por cenário, N_rep=1.000 réplicas de R1 por dataset, seed mestra 7. Nenhum dado real de mercado (séries sintéticas). **Critério de aceitação por método/cenário (V2.1 §4.4, preservado):** limite superior do IC 95% (Wilson) da FP ≤ 7,5%, mais KS de uniformidade dos p-valores (crit. 1,36/√R_ds = 0,061 a R_ds=500). O critério é aplicado por cenário — FP ≈ 0 num cenário com EV longe de zero não conta como evidência.

### 4.1 Veredito em uma frase

Com R_ds=500 em 5 cenários nulos, **(b) circular e (c') blocos-dia com payout do instante são justos e empiricamente equivalentes** (FP pontual 0,034–0,052, todas compatíveis com 5%; nenhuma diferença pareada distinguível de zero); **o uniforme (a) está condenado em todos os cenários** (FP 0,126–0,288) e **o payout viajando com a aposta está condenado** (FP até 0,410–0,520); **nenhum método é declarado aprovado** — (b) falha o gate em S-N4 por 1 dataset (artefacto de fio de navalha; o gate a R_ds=500 reprova um método bom em 45% dos estudos) e faltam R_ds=2.000, o stress de regime de taxa de sinais e a equivalência em células reais.

### 4.2 O que a V2.1 deixou pendente (e o que este estudo faz)

A V2.1 §3.7 listou o que faltava antes de congelar o R1: (i) repetir com R_ds ≥ 500 e N_rep ≥ 1.000; (ii) cenário de regime longo (5 dias, S7); (iii) cenário com seleção de apostas (sinal AR(1) com limiar); (iv) equivalência (b) vs (c') em células reais; (v) custo computacional. Este estudo executa (i), (ii) e (iii), mais o tratamento do payout por instante no método circular (variante nunca executada na V2.1) e a comparação pareada (b) vs (c'). Não executa (iv) — exige dados de desenvolvimento, fora do escopo documental — nem (v) em produção (os scripts são material de análise, não código de produção; o custo é reportado como tempo de simulação, não como benchmark do motor).

**Re-verificação da V2.1 (executada pelo Especialista 3 e reexecutada independentemente pelo montador).** Antes de ampliar, os dois scripts da V2.1 foram re-executados a partir de cópias em `/tmp` (sem tocar nos originais) e reproduziram os CSVs **byte-idênticos** (`sim_r1_nulos.csv`, `sim_r1_nulos_detalhe.csv`, `sim_cobertura_piloto.csv`, `sim_cobertura_piloto_detalhe.csv`; logs `docs/v2.2/logs/recheck_v21_sim_r1_nulos.log` e `recheck_v21_sim_cobertura_piloto.log`). O montador reexecutou os dois scripts da V2.1 a partir de cópias próprias em /tmp (venv do repositório) e confirma: os 4 CSVs saíram **byte-idênticos** aos de `docs/v2.1/results/` (ver Apêndice, item V-5). Os números da V2.1 usados como base estão, portanto, verificados por reexecução dupla.

### 4.3 Desenho do estudo ampliado (pré-registrado no rascunho)

**Métodos (6).** Estatística em todos: EV por aposta em stakes; p-valor `(1 + #{EV_rep ≥ EV_obs})/(1 + N_rep)`, unilateral superior.

| Código | Método | Payout da réplica |
|---|---|---|
| (a) | Uniforme com reposição por bloco-dia + shuffle (dir, q) intra-dia | embaralhado (V2 §2.2.4) — **controle negativo** |
| (a') | Uniforme com reposição por bloco-dia + dir embaralhada intra-dia | **do instante sorteado** `q(entry*)` |
| (b) | **Deslocamento circular** (primário candidato) | **do instante sorteado** `q(entry*)` |
| (b') | Deslocamento circular + payout **viajando com o sinal** | do instante **original** `q(entry)` — variante errada, para isolar o efeito do payout no circular |
| (c) | Permutação de blocos-dia + shuffle de q intra-dia (origem) | embaralhado |
| (c') | Permutação de blocos-dia (sensibilidade) | **do instante sorteado** `q(entry*)` |

O fatorial método × payout está agora completo para os três geradores: cada gerador tem uma variante shuffle e uma variante instante — na V2.1, (b') não existia (o §3.5 assumiu, sem executar, que herdaria o viés do shuffle; aqui isso é testado).

**Cenários nulos (5).** Todos com estratégia sem habilidade por construção (sinais independentes dos retornos futuros). Expiração D = 15 min em todos.

| Cenário | Série / sinais | O que testa |
|---|---|---|
| S-N1 (V2.1) | 10 dias M1; passeio aleatório drift 0; CALL sempre em rajadas Markov (0,6/0,03); q=0,80 fixo; EV_verd=−0,10 | nulo puro |
| S-N2 (V2.1) | 10 dias; σ_t Markov 2 estados (0,5/2,0; 1 dia/6 h); sinais mais frequentes na tempestade + rajadas; q=0,80 | clustering de volatilidade |
| S-N3 (V2.1) | 10 dias; drift Markov 6 h (+0,20/−0,20/0); q por episódio (1,00/0,60/0,80); Cov(p,q)≠0 | payout embaralhado |
| **S-N4 (novo)** | **60 dias M1; drift Markov ±0,20/0 com duração média 5 DIAS (7.200 min); q por regime (1,00/0,60/0,80); sinais em rajadas como S-N1; CALL sempre** | **regime longo: (c) destrói o alinhamento sinal→regime do dia e a dependência ENTRE dias; (b) preserva a sequência** |
| **S-N5 (novo — seleção)** | **10 dias; score x_t AR(1), φ=0,95, x_0 ~ N(0, 1/(1−φ²)), σ_est=3,194; sinal emitido no minuto t se \|x_t\| > L = 1,5·σ_est = 4,79; direção CALL se x_t>0, PUT se x_t<0; sem rajada adicional (a persistência do AR(1) gera as rajadas); preço passeio aleatório drift 0 INDEPENDENTE de x_t; q=0,80 fixo** | **seleção de sinais por limiar — procedimento definido explicitamente aqui (frequência, direção e filtros estão na definição; sem procedimento definido não haveria estudo)** |

S-N5 realizado (dataset 0): n=1.699 sinais, fração CALL 0,450, excursão média acima do limiar 3,95 min, 430 excursões/10 dias. Frequência e direção são, portanto, propriedades emergentes do procedimento (limiar + AR(1)), não parâmetros livres — e é assim que devem ser reportadas em qualquer repetição.

**Réplicas, sementes e precisão.** R_ds = 500 datasets por cenário (EP da FP a 5%: 0,97 pp; IC 95% de Wilson para 25/500: [3,4%; 7,3%]). N_rep = 1.000 réplicas de R1 por dataset (granulação do p-valor 0,001; erro Monte Carlo do p-valor a p=0,05: 0,69 pp). Seeds: mestra 7; dataset `d` do cenário `s` (ordem S-N1..S-N5): `seed = 7 + 1.000·s + d`. Os datasets 0–99 de S-N1/S-N2/S-N3 usam as mesmas seeds e o mesmo consumo de RNG que a V2.1 (geradores copiados *verbatim*) — são os mesmos datasets; os 400 restantes são novos. A RNG das réplicas difere da V2.1 (geração vetorizada em blocos), pelo que a FP nos primeiros 100 datasets deve ser próxima da V2.1, não idêntica. Comparação (b) vs (c'): pareada nos mesmos datasets — diferença de FP com IC 95% de Wald para proporções pareadas + McNemar exato (bilateral) sobre os pares discordantes.

**Otimização (numérica, não metodológica).** A EV das réplicas é calculada em blocos vetorizados (matrizes `N_rep × n`) a partir de arrays de vitória pré-computados por instante (`Wc[t]`, `Wp[t]`; empate = derrota para CALL e para PUT). Os métodos são os mesmos da V2.1, apenas gerados em lote. Verificação de sanidade no script (`check_lote_vs_laco`): a média das réplicas (c') num dataset S-N3 fica a < 0,08 da EV observada, como exige um nulo justo.

### 4.4 Resultados — taxa de falso positivo e uniformidade (executado)

Fonte: `docs/v2.2/results/sim_r1_ampliado.csv` (p-valores por dataset em `sim_r1_ampliado_pvalues.csv`). R_ds=500, N_rep=1.000, alfa nominal 5%, KS crit. 0,061. "PASSA/FALHA" = limite superior do IC 95% (Wilson) da FP ≤ 7,5% — ver a ressalva de potência na §4.8: a R_ds=500, um método com FP verdadeira 5% passa neste gate em apenas 55% dos estudos.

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

\* S-N4 (b): o "FALHA" é um artefacto de fio de navalha — k=26 contra k_max=25 do gate (limite superior 0,0751 vs teto 0,0750). Um dataset a mais ou a menos inverte o veredicto; a comparação pareada (§4.5) mostra que (b) e (c') são indistinguíveis em S-N4. Ver §4.8.

**Leitura (executado):**

0. **Sanidade dos cenários.** As médias de EV observada por cenário são S-N1 −0,105, S-N2 −0,102, S-N3 −0,067, S-N4 −0,066 e S-N5 −0,101 — próximas das EV verdadeiras (−0,10; −0,10; −0,065; —; −0,10), com n médio de sinais 1.006 / 1.555 / 1.003 / 6.033 / 1.920. Os cenários medem o que dizem medir.
1. **(a) é condenado em todos os cenários, com R_ds=500.** FP 0,126–0,288 (2,5×–5,8× o nominal), KS rejeita a uniformidade em todos os cenários. A V2.1 (R_ds=100: 0,13–0,17 no nulo puro) é confirmada e alargada: sob seleção (S-N5) a FP chega a 0,220.
2. **(b) e (c') são justos nos cinco cenários.** FP pontual 0,034–0,052 (todas compatíveis com 5%), p médio 0,488–0,527, KS nunca rejeita. A selecção por limiar AR(1) não quebra nenhum dos dois (S-N5: 0,046 e 0,044) — e o p-médio volta a ~0,50 a R_ds=500, resolvendo o artefacto do smoke test (limitação 6 da §4.9).
3. **O regime longo (S-N4) NÃO quebrou (c').** Era o teste que a V2.1 §3.6 marcava como o que podia condenar a permutação de blocos-dia: FP 0,050, KS 0,036 — indistinguível do nominal. A explicação quantitativa está na §4.6: (c) destrói de facto a correlação entre dias, mas só na fracção mínima de rajadas que cruzam a meia-noite; a variância nula é dominada pela estrutura intra-dia, que (c) preserva. Ressalva: o cenário stressa regimes de *preço* de 5 dias, não regimes de *taxa de sinais* de vários dias — esse segundo stress continua por executar (§4.8).
4. **Os dois vieses são independentes e cada um, sozinho, basta para falhar.** (a') tem o payout correcto mas destrói as rajadas → FP 0,126–0,164. (b') e (c)-shuffle preservam as rajadas mas quebram `Cov(p,q)` → FP 0,148–0,520. Só (b) e (c') — as duas correcções juntas — passam. Em S-N5, (a) e (a') coincidem exactamente (FP 0,220, k=110) porque q é constante — o shuffle de payout é um no-op quando não há variação de payout, como deve ser.

### 4.5 Comparação pareada (b) vs (c') (executado)

Mesmos datasets; diferença FP(b) − FP(c') com IC 95% de Wald para proporções pareadas + McNemar exacto bilateral. Fonte: `sim_r1_ampliado_pareado.csv`.

| Cenário | FP (b) | FP (c') | Diferença | IC 95% | McNemar p | Discordantes (b/c') |
|---|---:|---:|---:|---|---:|---:|
| S-N1 | 0,036 | 0,038 | −0,002 | [−0,018; +0,014] | 1,000 | 8 / 9 |
| S-N2 | 0,038 | 0,034 | +0,004 | [−0,008; +0,016] | 0,754 | 6 / 4 |
| S-N3 | 0,044 | 0,046 | −0,002 | [−0,015; +0,011] | 1,000 | 5 / 6 |
| S-N4 | 0,052 | 0,050 | +0,002 | [−0,007; +0,011] | 1,000 | 3 / 2 |
| S-N5 | 0,046 | 0,044 | +0,002 | [−0,013; +0,017] | 1,000 | 8 / 7 |

**Nenhuma diferença é distinguível de zero em nenhum cenário.** Os ICs pareados (±1,1–1,6 pp) são mais apertados que os ICs independentes, porque os métodos partilham os datasets — e mesmo assim incluem zero com folga. (b) e (c') são empiricamente equivalentes como geradores de nulo nestes cinco cenários. Isto resolve a questão deixada pela V2.1 ("insuficiente para distinguir (b) de (c)"): com R_ds=500, a resposta é que **não há diferença a distinguir** — pelo menos até ~1,5 pp.

### 4.6 O payout por instante: fatorial completo (executado)

A V2.1 §3.5 afirmou, sem executar, que a variante "payout viaja com o sinal" no circular herdaria o viés do shuffle. Executado aqui ((b') vs (b)):

| Cenário | (b) instante | (b') travel | (c) shuffle | (c') instante |
|---|---:|---:|---:|---:|
| S-N1 (q fixo) | 0,036 | 0,036 | 0,042 | 0,038 |
| S-N2 (q fixo) | 0,038 | 0,036 | 0,036 | 0,034 |
| S-N3 (Cov≠0, 6 h) | **0,044** | **0,148** | **0,164** | **0,046** |
| S-N4 (Cov≠0, 5 dias) | **0,052** | **0,410** | **0,520** | **0,050** |
| S-N5 (q fixo) | 0,046 | 0,048 | 0,042 | 0,044 |

Com q fixo, todas as variantes de payout coincidem (como devem — não há `Cov(p,q)` para quebrar). Com `Cov(p,q)≠0`, o payout que viaja com a aposta (shuffle ou travel) **desloca o centro da distribuição nula para baixo**: a réplica mantém o q alto dos regimes de alta mas re-sorteia o acerto (~50%), por isso a EV observada — que beneficia da covariância — parece significativa com frequência demais (p médio 0,30 em S-N3 e 0,13–0,14 em S-N4). O efeito cresce com a duração do regime: 0,148–0,164 em S-N3 (6 h) contra 0,410–0,520 em S-N4 (5 dias) — porque, com regimes longos, o q é quase constante dentro do dia e o shuffle intra-dia degenera em "q viaja com o sinal" ((c)-shuffle ≡ (b') em S-N4, a menos da aleatorização das entradas). **Hipótese da V2.1 §3.5 confirmada por execução.** Consequência prática, inalterada: **em nenhum método o payout pode viajar com a aposta original** — o R1 precisa da série `q(t)` por instante elegível, e sem ela fica restrito a células de payout aproximadamente constante.

**Preservação estrutural (diagnóstico, executado).** Dataset 0 de cada cenário, 20 réplicas por método (ac1 = autocorrelação lag-1 do indicador de sinal; max. simultâneos = máximo de apostas abertas numa janela de 15 min): em S-N2/S-N4/S-N5, (b) e (c) preservam ac1 (0,585/0,575/0,713) e max. simultâneos (14/15/15) como o observado; (a) destrói ambos (ac1 0,001–0,033; max. simult. 7,0–8,4). **Correlação nas fronteiras de dia** (pares 23:59→00:00), agregada sobre 50 datasets: observada +0,48 a +0,73; (b) preserva em expectativa (+0,52 a +0,77); (c) destrói-a (~0); (a) destrói toda a autocorrelação. Isto confirma a tabela de preservação da V2.1 §3.6 com números — e explica por que (c) passa apesar do defeito: a correlação de fronteira é real, mas representa uma fracção mínima dos pares adjacentes (~1/96 em 10 dias); destruí-la não altera a variância nula o suficiente para inflacionar a FP nestes cenários.

### 4.7 Cobertura dos intervalos de confiança — investigação da divergência 0,888/0,908 vs 0,855 (executado)

**Corrigir o pareamento antes de investigar.** A V2 §4.3 regista BB dia = **0,855** no Cenário A (BM puro, R=200, 30 dias, IC 90% de p_cond, largura 0,0256 em p) e 0,860 no Cenário B (drift por regime). A V2.1 obteve BB dia **S0 = 0,908** e **S3 = 0,888** (R=500). O número "0,888" da tarefa é o S3 da V2.1 — **não há número S3 na V2 para comparar**. O par correto é **S0 0,908 vs 0,855** (Cenário A); S3 0,888 vs Cenário B 0,860 é apenas aproximado (cenários diferentes: S3 tem EV=0 com drift constante; o Cenário B tem drift por regime com p marginal 0,5). Esta secção investiga ambos os pares, com o S0 como principal.

**Correção à V2.1 §4.3.2 (analítico, verificado pelo montador — Apêndice):** a diferença de 5,3 pp foi ali descrita como "~4 erros padrão do R=500 (1,34 pp) e ~2,5 do piloto (2,1 pp)". Essa leitura compara a diferença com cada EP isoladamente; o correto é o **EP combinado** √(1,34² + 2,49²) = 2,83 pp — 5,3 pp são **1,89 EP combinados**, não 4. A divergência era, portanto, menos decisiva do que a V2.1 afirmou. Os cálculos exactos estão em `sim_cobertura_ampliado_analitico.csv` (H1d: teste de duas proporções 454/500 vs 171/200, z=2,05, p bilateral=0,0405 — significativo a 5%, mas tangencial).

**Desenho da investigação (executado).** Script `docs/v2.2/scripts/sim_cobertura_ampliado.py` (92,2 s na entrega; 85,7 s na reexecução do montador). Geradores copiados da V2.1: S0 (μ=0, EV=−0,10) e S3 (μ tal que p=1/1,8, EV=0); CALL a cada minuto, expiração 15 min, q=0,80 fixo, T=30 dias, IC 90%.

**Re-verificação exacta da base.** A variante `base_percentil` replica a V2.1 exactamente (mesmo consumo de RNG por réplica): primeiros 500 réplicas, S0: **0,908** — idêntico à V2.1. S3 com o mapeamento de sementes da V2.1 (s_idx=2): **0,888, FP 0,066, largura 0,0459** — idêntico à V2.1. (O run principal usou s_idx=1 para S3 e obteve 0,880 nos primeiros 500 — outra amostra de Monte Carlo do mesmo estimador, Δ0,8 pp dentro do ruído.)

Hipóteses testadas por execução sobre S0 e S3:

| Hipótese | Variação executada | Resultado |
|---|---|---|
| H1 — ruído Monte Carlo | R=2.000 (base, seed 7); varredura de sementes {7, 8, 11, 13, 21} a R=500; cobertura dos primeiros 200 | ver §4.7.1 |
| H2 — n_resamples | 200 vs 2.000 vs 10.000 | 0,878 / 0,890 / 0,892 (S0, R=2.000) — 200 resamples custa ~1,2 pp, não 3,5 pp |
| H3 — método de IC | percentil vs BCa vs básico (pivotal) | 0,890 / 0,892 / 0,891 (S0, R=2.000) — indistinguíveis |
| H4 — unidade reamostrada | pares (soma, contagem) vs médias de bloco com peso igual | 0,890 vs 0,890 (S0, R=2.000) — sem efeito |
| H5 — definição de bloco | tempo de entrada vs tempo de expiração (t+D) | 0,890 vs 0,885 (S0, R=2.000) — sem efeito |
| H6 — semente | varredura de sementes (H1) | S0 base: 0,910–0,914 a R=500; nenhuma semente perto de 0,855 |

**Resultados — cobertura do BB dia (executado).** Fonte: `docs/v2.2/results/sim_cobertura_ampliado.csv` (detalhe por réplica em `sim_cobertura_ampliado_detalhe.csv`).

**Base (percentil, soma-contagem, entrada, 2.000 resamples), R=2.000:**

| Cenário | Cobertura | FP (IC_inf(EV) > 0) | Largura média (EV) |
|---|---|:|---:|
| S0 (EV=−0,10) | **0,890** | 0,000 | 0,0460 |
| S3 (EV=0) | **0,883** | 0,061 | 0,0457 |

**Varredura de sementes (R=500, base):** S0 0,910 / 0,912 / 0,912 / 0,914 (seeds 8/11/13/21; seed 7: 0,908); S3 0,882 / 0,884 / 0,884 / 0,886. A dispersão entre sementes a R=500 é de ~0,4 pp — nenhuma estimativa se aproxima de 0,855. **Nenhuma variante testada produz 0,855**: o mínimo observado em qualquer variante/cenário/semente é 0,872 (BCa, S3, seed 13, R=500) e, a R=2.000, o mínimo é 0,877 (percentil com 200 resamples, S0).

**Leitura — a divergência NÃO foi explicada por nenhuma hipótese de implementação testada.** Mas a estimativa apertada muda o tamanho do problema: a cobertura verdadeira da implementação V2.1 em S0 é **0,890** (R=2.000; IC 95% [0,876; 0,903]), não 0,908 — o 0,908 era um R=500 com sorte a favor (+1,8 pp). A distância ao piloto passa de 5,3 pp para **3,5 pp**, e o teste de duas proporções 1.780/2.000 vs 171/200 dá **p bilateral = 0,136** (H1g) — já não significativo a 5%. Analiticamente: se a cobertura verdadeira é 0,890, um piloto R=200 observar ≤0,855 tem probabilidade **7,5%** (H1f) — invulgar, mas plausível; observar ≤0,870 tem probabilidade 21,1%. Conclusão honesta: **ruído Monte Carlo (R=200) é compatível com a divergência, mas não a explica de forma conclusiva** — e nenhuma das hipóteses de implementação testadas (BCa, básico, peso igual, bloco de expiração, n_resamples) a explica. O que falta para explicá-la: o código do piloto original da V2, que **não existe no repositório** (a V2.1 já o declarou recriado, não original) — sem ele, não se pode testar a hipótese restante (detalhe de implementação não registado: outra definição de bloco, outro gerador de séries, ou um cenário A diferente do S0). **O número 0,855 continua sem poder ser citado como evidência — nem a favor nem contra o método** (posição da V2.1 §4.3.2, mantida).

**Efeito colateral — BB dia em S0/S3 com R=2.000.** Cobertura S0 0,890 e S3 0,883, ambas dentro da faixa [87%, 93%] (V2 §4.2.1 C3); FP em S3 0,061, com limite superior do IC 95% (Wilson) ≈ 0,072 ≤ 7,5% — **o BB dia cumpre os critérios reformulados da V2.1 em S0/S3 a R=2.000**. Isto NÃO aprova o método: os critérios exigem o estudo completo (§4.8: 9 cenários, 12 meses), e S4/S7 continuam por executar — em S7, na V2.1, nenhum método passou (melhor cobertura 0,694). O resultado aqui é apenas que S0/S3 deixam de ser o obstáculo.

### 4.8 O que falta para cumprir os critérios de aprovação de cada método

Critério (V2.1 §4.4, preservado): limite superior do IC 95% (Wilson) da FP ≤ 7,5% **em cada cenário nulo**, mais KS sem rejeição. Estado após este estudo (R_ds=500):

| Método | S-N1 | S-N2 | S-N3 | S-N4 | S-N5 | Falta |
|---|---|---|---|---|---|---|
| (a)/(a') | FALHA | FALHA | FALHA | FALHA | FALHA | nada — **descartado como decisório** (confirmado com R_ds=500) |
| (b) circular + inst. | PASSA | PASSA | PASSA | FALHA\* (k=26) | PASSA | **repetir S-N4 com R_ds≥2.000** (ver abaixo) |
| (b') travel | PASSA† | PASSA† | FALHA | FALHA | PASSA† | nada — **variante errada, descartada** |
| (c) shuffle | PASSA† | PASSA† | FALHA | FALHA | PASSA† | nada — **variante errada, descartada** |
| (c') blocos + inst. | PASSA | PASSA | PASSA | PASSA | PASSA | equivalência em células reais (iv) |

\* FALHA por 1 dataset (k=26 vs k_max=25); pareado indistinguível de (c').
† "PASSA" só porque q é fixo nestes cenários — a variante está condenada pelos cenários com Cov(p,q)≠0, onde falha.

**O gate a R_ds=500 não tem potência para aprovar.** Cálculo exacto (binomial, critério limite superior ≤ 7,5%):

| R_ds | k_max para passar | P(passar \| FP verd. 5%) | P(passar \| FP verd. 6%) | P(passar \| FP verd. 7,5%) |
|---:|---:|---:|---:|---:|
| 500 | 25 (5,0%) | **55,3%** | 20,1% | 1,7% |
| 1.000 | 58 (5,8%) | 88,9% | 42,8% | 2,1% |
| 2.000 | 126 (6,3%) | 99,6% | 73,3% | 2,1% |

Ou seja: a R_ds=500, um método **bom** (FP verdadeira 5%) é reprovado por azar do estudo em 45% das vezes — foi o que aconteceu a (b) em S-N4. O "PASSA" continua informativo (um método com FP 7,5% só passa em 1,7%), mas o "FALHA" com FP pontual ~5% é inconclusivo. **O que falta, por método:**
- **(b) e (c'):** repetir S-N3 e S-N4 com **R_ds=2.000** (o estudo completo da V2.1 §4.4 já exige R≥2.000 em S3); executar o stress que falta — **regime de taxa de sinais de vários dias** (a taxa de sinais varia por semana, não só o preço), que é o cenário onde (c) pode de facto falhar e (b) não; e a equivalência (b) vs (c') em células reais de desenvolvimento (V2.1 §3.7 item iv), com tolerância pré-registada. Só depois disto se pode falar em congelar o R1.
- **(a), (b'), (c)-shuffle:** nada falta — estão descartados; (a) fica como método de contraste (não decisório), (b') e (c)-shuffle como demonstração do viés de payout.
- **Cobertura (BB dia):** cumprir C3 exige o estudo completo (§4.4: 9 cenários, 12 meses, R≥1.000/2.000) — S0/S3 a R=2.000 passam (§4.7), S4/S7 e o BB mensal continuam por executar.

**Nenhum método é declarado aprovado neste estudo.** (b) e (c') passam em 9 das 10 células método×cenário a R_ds=500 (a décima é o fio de navalha de S-N4), mas a aprovação exige R_ds=2.000 e os dois itens acima.

### 4.9 Custo

`sim_r1_ampliado.py`: 1.137,1 s (~19 min) para 5 cenários × 500 datasets × 6 métodos × 1.000 réplicas, em 1 CPU partilhada; `sim_cobertura_ampliado.py`: 92,2 s. O custo escala linearmente com `R_ds × N_rep × n_sinais` — repetir S-N3/S-N4 com R_ds=2.000 custaria ~4× o tempo destes cenários (~25 min para os dois juntos).

---

## 5. C-OP3/C-OP4 e a decisão sobre C_lat

**Fonte:** Especialista 4, `docs/v2.2/drafts/sec5_cop.md`. **Natureza:** trabalho exclusivamente documental e de álgebra. Nenhuma implementação no sistema. **Verificação numérica:** `docs/v2.2/scripts/calc_lat_stress.py` (somente stdlib), log `docs/v2.2/logs/calc_lat_stress.log`, CSV `docs/v2.2/results/calc_lat_stress.csv`. Nenhum dado real de corretora; as probabilidades de virada da §5.6 são cálculo analítico sob o modelo-base da V2.1 §2 (passeio aleatório gaussiano, drift zero), não medição. **Objeto:** verificar a coerência da divisão C-OP3/C-OP4 com a decisão do Atlas (repassada por Kauã em 09/12/2026): **C-OP4 usará `C_lat` EXCLUSIVAMENTE como estresse `t+1`; C-OP3 já contém a latência realizada.** Base: V2.1 (§1 e §5), V2 (§3.1, §3.2.3–§3.2.4, §3.6, §5.4.1, §5.5).

### 5.1 Veredito em uma frase

A decisão é coerente como regra — o estresse `t+1` é uma quantidade prospectiva distinta do custo realizado, medida contra outra baseline — mas a justificativa "evitar dupla contagem" não se sustenta como stated: a leitura realizada também seria coerente (tradução, como o `C_div`), de modo que a decisão é uma escolha de rigor e de semântica, não a correção de um erro aritmético; e ela deixa dois pontos por fixar (o estresse tem de ser recalculado em B6b sobre as decisões do forward, não herdado de B3, e o `M_total` passa a ser heterogêneo — termos realizados + estresse — o que exige reescrever sua descrição).

### 5.2 Definições (fixadas antes da álgebra)

Seja `i` uma decisão do forward, tomada em `t_i` (sinal da vela `i`), expiração `D` minutos (hipótese principal: 15 min; V2 §3.2.3: o atraso relativo é `1/D`). Para CALL (PUT espelhado):

- `win_ref_i = 1{P3_i > P1_i}`; `p_ref = mean(win_ref_i)`.
- `λ_i ≥ 0` = latência realizada da decisão `i`: `t_entrada,i = t_decisão,i + λ_i` (V2 §3.1.2). `P2_i` é o preço de corretora observado em `t_entrada,i`; `P4_i` é o preço de corretora na liquidação, com a expiração contada a partir de `t_entrada,i` (V2 §3.2.4: `t_exp = t_entrada + D`).
- `P2_i^0` = preço de corretora no instante da decisão (`λ = 0`) — **só existe se B6b registrar a cotação da corretora em `t_decisão`, além do strike executado `P2_i`** (ver §5.5). `P4_i^0` análogo.
- `win_op_i^0 = 1{P4_i^0 > P2_i^0}` (operacional sem latência); `p_op^0`.
- `win_op_i = 1{P4_i > P2_i}` (operacional com latência realizada); `p_op`.
- `q_i` = payout realizado da aposta `i`; `q_nominal` = payout de referência; `q_p10` = percentil 10 do payout observado.
- `r_i^op = +q_i` (vitória), `−1` (derrota), `0` (empate); `EV_op = (1/n)·Σ r_i^op`. `EV_ref` análogo com P1/P3 e `q_nominal`.

Custos de latência — duas quantidades diferentes, a não confundir:

| Quantidade | Definição | Natureza | Baseline |
|---|---|---|---|
| `C_lat^real` (latência realizada) | `(p_op^0 − p_op) × 100` [pp] | Medida, observada | Preços de corretora, `λ = 0` vs `λ` realizado |
| `C_lat^{t+1}` (estresse `t+1`) | `(p_ref − p_{t+1}) × 100` [pp], onde `p_{t+1}` é a taxa de acerto com cada entrada deslocada de +1 vela M1 em **modo-referência** (V2 §3.2.3) | Contrafactual, prospectiva | Preços de referência, atraso 0 vs 1 vela |

E o termo de divergência medido pela reavaliação pareada da V2.1 §1.7: `C_div^medido = (p_ref − p_op) × 100` — reavaliação pareada com os 4 preços **observados**, isto é, com `P2` no instante realizado `t+λ`. Ver §5.5: ele **não separa** divergência de latência.

A decisão do Atlas, em notação fixada: **`C_lat := C_lat^{t+1}` em C-OP4, e somente ele; `C_lat^real` não entra em `M_total`.**

### 5.3 Demonstração algébrica (analítico)

**§5.3.1 Decomposição da EV operacional (onde cada custo entra).** Em dois passos, sem empates (`p_cond`; com empates, usar `p_cond` e tratar `r_i = 0` à parte — V2.1 §5.1 ambiguidade (ii)):

**Passo 1 — efeito payout.** Seja `EV_op^{q_nom}` a EV operacional com payout `q_nominal` em todas as apostas: `EV_op − EV_op^{q_nom} = mean[(q_i − q_nominal)·win_op_i]` — o efeito do payout realizado, por aposta. Negativo quando o payout realizado cai abaixo do nominal nas vitórias.

**Passo 2 — efeito taxa de acerto.** `EV_op^{q_nom} − EV_ref = (1 + q_nominal)·(p_op − p_ref)` — cada ponto percentual de taxa de acerto vale `(1+q)` de EV por aposta (a vitória vale `+q`, a derrota `−1`; virar um desfecho muda o payoff em `1+q`).

**Passo 3 — decomposição da taxa de acerto.** `p_ref − p_op = (p_ref − p_op^0) + (p_op^0 − p_op) = C_div^{λ=0}/100 + C_lat^real/100`, onde `C_div^{λ=0} = (p_ref − p_op^0) × 100` é o custo de divergência a latência zero. Logo:

> `EV_op − EV_ref = mean[(q_i − q_nom)·win_op_i] − (1+q_nom)·(C_div^{λ=0} + C_lat^real)/100`

**Conclusão:** a latência realizada está dentro de `EV_op` por dois canais — (i) o strike `P2` é observado em `t+λ`, de modo que o movimento de preço durante `λ` já está incorporado ao desfecho `win_op_i`; (ii) as decisões perdidas por latência saem da amostra (o que é seleção, não custo — ver C-OP6, §5.7). Em unidades de EV, 1 pp de `C_lat^real` custa `(1+q)/100` por aposta (1,8%/aposta a `q = 0,80`).

**§5.3.2 A latência realizada já está em C-OP3 — demonstração.** C-OP3 (3a) exige `IC_inf(EV_op) > 0`, com `EV_op` calculado com os 4 preços observados e `q_i` realizado (V2 §5.4.1). Pela decomposição do §5.3.1, `EV_op` contém `C_lat^real` (via `p_op`) e o efeito do payout realizado (via `q_i`). Não há nenhum termo de latência somado a `EV_op`: a perna (3a) usa `EV_op` "tal como medida, sem penalização adicional" (V2.1 §5.3, Demonstração 1). A latência realizada, portanto, **morde uma vez** — dentro da estatística testada — e não como margem sobre ela. O mesmo vale para a divergência realizada e para o payout realizado: os três custos medidos estão dentro de `EV_op`.

**§5.3.3 Teorema da tradução — a leitura realizada NÃO seria dupla contagem.** Este é o ponto em que a demonstração diverge da formulação da tarefa, e ele precisa ser registrado com a álgebra completa, porque decide o que a decisão do Atlas realmente faz.

C-OP4 testa outra estatística: `IC_inf(p_ref) > p*(q_nominal) + M_total`. `p_ref` **não contém** nenhum dos custos — nem divergência, nem payout, nem latência. Cada termo de `M_total` é, portanto, uma **tradução**: ele converte o limiar sobre a estatística de referência num limiar sobre a estatística operacional. Demonstração (primeira ordem, `p_cond`, sem empates):

> `p_ref = p_op + (C_div^{λ=0} + C_lat^real)/100` (do §5.3.1, passo 3).
> C-OP4 com a leitura realizada (`C_lat = C_lat^real`, `C_div = C_div^{λ=0}`, `C_payout = p*(q_p10) − p*(q_nominal)`) é:
> `p_op + (C_div^{λ=0} + C_lat^real)/100 > p*(q_nominal) + 2pp + C_div^{λ=0} + C_payout + C_lat^real`
> ⟺ **`p_op > p*(q_p10) + 2 pp`**.

Os termos realizados **cancelam exatamente**: na leitura realizada, C-OP4 equivale a exigir, sobre a taxa de acerto operacional, o breakeven do pior decil de payout mais os 2 pp residuais — e nada mais. A latência realizada não morde duas vezes: ela morde uma vez, dentro de `EV_op` (C-OP3), e em C-OP4 ela aparece apenas como a tradução que leva `p_ref` a `p_op`. O mesmo argumento vale para `C_div` — e é por isso que a V2.1 §1.8 item 5 põe o `C_div` **realizado e medido** (limite superior do IC de `f_adv − f_fav`) em `M_total` sem que isso seja dupla contagem. **A leitura realizada de `C_lat` seria coerente pelo mesmo motivo; a decisão do Atlas não corrige um erro aritmético — ela troca uma tradução por um estresse.** (Ver §5.4.)

Corolário: a conjunção C-OP3 (3a) ∧ C-OP4 (leitura realizada) equivale aproximadamente a `p_op > max(p*(q̄), p*(q_p10) + 2pp)`, onde `q̄` é o payout médio realizado — dois limiares diferentes sobre a mesma estatística operacional, um pelo payout médio, outro pelo pior decil mais resíduo. Não há soma dupla de um mesmo custo numa mesma estatística (V2.1 §5.3, Dem. 1).

**§5.3.4 O estresse `t+1` é outra quantidade — demonstração.** `C_lat^{t+1}` difere de `C_lat^real` em **dois** aspectos independentes, não só na magnitude:

**(a) Baseline diferente.** `C_lat^real` é medido contra a baseline "corretora a `λ = 0`" (`p_op^0`); `C_lat^{t+1}` é medido contra a baseline "referência sem atraso" (`p_ref`), em modo-referência, sem nenhum preço de corretora. A diferença entre as duas baselines é a interação divergência×latência: o custo de atrasar a entrada depende do nível de divergência no instante atrasado, e o estresse em modo-referência exclui essa interação por construção. Escrevendo `C_lat^{ref}(δ)` para o custo de um atraso `δ` em modo-referência e `C_lat^{real}(δ)` para o mesmo atraso sobre preços de corretora: `C_lat^{real}(δ) = C_lat^{ref}(δ) + I(δ)`, onde `I(δ)` é a interação (ordem de grandeza: o deslocamento da divergência durante `δ`). O estresse `t+1` estima `C_lat^{ref}(60s)`; o custo realizado é `C_lat^{real}(λ)` com `λ` em segundos. **Nenhuma das duas quantidades estima a outra** — nem em expectativa, nem como limite superior.

**(b) Objeto diferente.** `C_lat^real` é uma medição sobre o que aconteceu (`λ_i` observados, decisões perdidas excluídas, C-OP6 como licença). O estresse `t+1` é um contrafactual sobre o que aconteceria: ele reexecuta **todas** as decisões com atraso de 1 vela — inclusive as que, na realidade, teriam sido perdidas por latência — e mede a fragilidade da vantagem ao atraso. Ele mede, ao mesmo tempo, fragilidade do pipeline **e** concentração temporal do edge do sinal (quanto do edge vive no primeiro minuto — ver §5.8(a)).

**Conclusão do §5.3.4:** somar `C_lat^{t+1}` a `M_total` não duplica C-OP3, porque `C_lat^{t+1}` não está em `EV_op`: `EV_op` contém o atraso realizado de segundos, não o contrafactual de 60 s em modo-referência. E somar `C_lat^real` a `M_total` **também** não duplicaria C-OP3 (§5.3.3). A decisão do Atlas é coerente — mas o que a torna coerente é a **diferença de objeto e de baseline**, não a evitação de uma dupla contagem que, na leitura realizada, não existiria.

**§5.3.5 O `C_div` medido já absorve a latência realizada — a armadilha real.** A reavaliação pareada da V2.1 §1.7 mede `C_div^medido = (p_ref − p_op) × 100` com `P2` observado no instante realizado `t+λ`. Pela decomposição do §5.3.1:

> `C_div^medido = C_div^{λ=0} + C_lat^real` (exato, sem termo de interação separado — a interação está absorvida na definição de `C_lat^real` contra a baseline corretora).

Consequências:

1. **Sem `P2^0`, divergência e latência realizada não são separáveis.** Atribuir `C_div^{λ=0}` e `C_lat^real` separadamente exige que B6b registre a cotação da corretora no instante da decisão (`P2^0`), além do strike executado (`P2`). Se B6b registrar só o strike executado, o único número mensurável é o combinado `C_div^medido`.
2. **A armadilha de dupla contagem que realmente existe é esta:** somar um `C_lat^real` medido separadamente a um `C_div^medido` que já o contém contaria a latência realizada duas vezes em `M_total`. A decisão do Atlas **evita elegantemente essa armadilha**: o estresse `t+1` é medido em modo-referência, sem nenhum preço de corretora, logo não pode se sobrepor a `C_div^medido`. Este é um argumento genuíno a favor da decisão — e o único, nesta seção, que usa a palavra "dupla contagem" com precisão.
3. Com o `C_div^medido` (combinado) em `M_total` e `C_lat = C_lat^{t+1}`, a equivalência do §5.3.3 fica: C-OP4 ⟺ **`IC_inf(p_op) > p*(q_p10) + 2 pp + C_lat^{t+1}`** (primeira ordem; a versão rigorosa usa os ICs, não as estimativas pontuais — ver §5.9). Isto é: **todo o estresse `t+1` é margem adicional sobre a taxa de acerto operacional**, além do pior decil de payout e dos 2 pp. A decisão do Atlas torna C-OP4 mais exigente que a leitura realizada pelo valor integral do estresse — não pela diferença (estresse − realizada).

**§5.3.6 Síntese da demonstração.**

| Afirmação | Status |
|---|---|
| Latência realizada está dentro de `EV_op` (C-OP3), via `P2` em `t+λ` e `q_i` | **Demonstrado** (§5.3.1–§5.3.2) |
| Somar `C_lat^real` a `M_total` seria dupla contagem | **Falso** — seria tradução; os termos cancelam (§5.3.3). A formulação da tarefa neste ponto não se sustenta |
| Somar `C_lat^{t+1}` a `M_total` duplica C-OP3 | **Falso** — objeto e baseline diferentes (§5.3.4) |
| `C_lat^{t+1}` é margem adicional integral sobre `p_op` (além de `q_p10` + 2 pp) | **Demonstrado** (§5.3.5, equivalência) |
| A decisão do Atlas é coerente como regra | **Sim**, com as correções das §5.4 e §5.9 (escopo do estresse; heterogeneidade de `M_total`) |
| Somar `C_lat^real` a um `C_div^medido` que já o contém seria dupla contagem | **Verdadeiro** — a armadilha real (§5.3.5); a decisão a evita |

### 5.4 Verificação contra a V2.1 §5

**O que muda:**

| Item da V2.1 §5 | Efeito da decisão do Atlas |
|---|---|
| §5.5 item 2: `C_lat` = "[uma só leitura, a fixar por Kauã/Atlas: (i) latência real medida OU (ii) estresse `t+1`]" | **Resolvido: (ii).** O colchete fecha-se. A redação proposta está na §5.9. |
| §5.3 Demonstração 5 ("dupla imposição potencial, não demonstrada") | **Resolvida.** A ambiguidade "sensibilidade `t+1` (B3) **ou** latência real (B6b)" da V2 §5.5.3 desaparece: é só a primeira, e a §5.3.4 demonstra que ela não duplica C-OP3. |
| V2 §5.5.3, linha de `C_lat`: "queda medida de `p_cond` na sensibilidade `t+1` (B3) ou na latência real medida (B6b)" | **Muda o texto, não o número ilustrativo.** O "1 pp" do exemplo continua válido como valor ilustrativo do estresse — mas agora é explicitamente o estresse, não "ou" um ou outro. |
| Descrição de `M_total` como "cada termo medido" (V2 §5.4.1, V2.1 §1.8 item 3) | **Muda a semântica.** `M_total` passa a ser heterogêneo: `C_div` e `C_payout` são traduções de custos realizados medidos; `C_lat` é um estresse prospectivo. A descrição tem de dizer isso (§5.9). |
| Atribuição do estresse a B3 (V2 §5.5.3) | **Muda o escopo** — ver §5.4, correção C1: o estresse que entra em C-OP4 tem de ser recalculado em B6b sobre as decisões do forward. O valor de B3 vira diagnóstico. |

**O que NÃO muda:**

| Item da V2.1 §5 | Efeito |
|---|---|
| Dupla imposição de `q_p10` e dos 2 pp (Dem. 2) e perna (3b) como sensibilidade, não gate (D5 item 1) | **Nada muda.** A dupla imposição é entre (3b) e C-OP4; `C_lat` não participa dela. Com (3b) como sensibilidade, ela continua resolvida exatamente como a V2.1 a resolveu. |
| Demonstração 3 (perna (3b) veta EV de +2,6%/aposta) e Demonstração 4 (exemplo completo) | **Aritmética inalterada.** Demo 3 não usa `C_lat`. Demo 4 usa `C_lat = 1,0 pp` — agora lido como estresse; `M_total = 2 + 7,95 + 3,27 + 1,00 = 14,22 pp`, limiar 69,78% (a V2.1 registra 69,81% com `C_payout = 3,30` arredondado — diferença de 0,03 pp, DV-A2; verificado no script, tabela D — e pelo montador, Apêndice). Nova leitura da Demo 4 pela equivalência do §5.3.5: C-OP4 ⟺ `p_op > 58,82% + 2 pp + 1,00 pp = 61,82%`; o candidato (`p_op = 58%`) falha por 3,82 pp. |
| `C_div` corrigido (§1 da V2.1): `f_flip·(2α−1)`, limite superior do IC | **Nada muda.** Inclusive: é o `C_div^medido` (combinado, §5.3.5) que entra em `M_total`. |
| `C_payout = p*(q_p10) − p*(q_nominal)` | **Nada muda** (verificado: `58,8235% − 55,5556% = 3,27 pp`). |
| C-OP6, C-OP7, C-OP8, C-OP9 (§5.4 da V2.1) | **Nada muda** (ver §5.7 para C-OP6). |
| Hierarquia declarada ("o teste primário é o EV") | **Nada muda — e continua invertida na prática** (V2.1 §5.3, Dem. 4): quem decide o veredito operacional é o máximo entre os limiares de C-OP4 e da sensibilidade (3b); C-OP3 (3a) raramente é o binding. A decisão sobre `C_lat` não altera isso; se alguma coisa, agrava-o, porque o estresse é margem adicional (§5.3.5). |

**Correções à decisão, tal como enunciada (não à sua coerência).** A decisão é coerente como regra, mas o enunciado repassado deixa dois pontos por fixar — e a justificativa implícita ("evitar dupla contagem") é imprecisa. Correções propostas (a incorporar ao texto normativo da §5.9):

**C1 — Escopo/período do estresse (lacuna real).** A V2 §5.5.3 atribui a sensibilidade `t+1` a **B3** (desenvolvimento). C-OP4 é um critério de **B6b** (forward). Se o `C_lat` de C-OP4 for o valor de B3, `M_total` mistura períodos — o que contradiz C-OP2 (a observação deve se sobrepor aos meses do forward) e a própria lógica de C-OP4 (margem sobre o `p_ref` do forward). **Correção:** `C_lat^{t+1}` entra em C-OP4 calculado em B6b, sobre as mesmas decisões e o mesmo período do `p_ref` de C-OP4, em modo-referência; o valor de B3 é diagnóstico e alerta precoce, nunca termo de `M_total`.

**C2 — Justificativa correta.** Não escrever que a leitura realizada "seria dupla contagem" — a §5.3.3 demonstra que não seria. A justificativa correta é: (i) o estresse é uma quantidade prospectiva distinta, que mede fragilidade a atrasos piores que os observados e concentração temporal do edge (§5.3.4, §5.8(a)); (ii) ele é mensurável sem sobreposição com `C_div^medido`, porque não usa preços de corretora (§5.3.5); (iii) ele torna C-OP4 mais exigente pelo valor integral do estresse (§5.3.5). Escrever a decisão com essa justificativa evita que um leitor futuro "corrija" a leitura realizada de volta com base num argumento falso.

**C3 — Heterogeneidade de `M_total`.** Reescrever a descrição de `M_total` em V2 §5.4.1 e §5.5.3: não "cada termo medido", e sim "dois termos de tradução de custos realizados medidos (`C_div`, `C_payout`) + margem residual (2 pp) + um termo de estresse prospectivo (`C_lat^{t+1}`)". Sem isso, a próxima revisão voltará a tratar `C_lat` como custo medido.

### 5.5 O `C_div` medido e a separação (ver §5.3.5)

Sem `P2^0`, divergência e latência realizada não são separáveis. Se B6b registrar a cotação da corretora no instante da decisão (`P2^0`), a especificação pode reportar `C_div^{λ=0}` e `C_lat^real` separadamente — como **diagnóstico**, nunca como termos adicionais de `M_total` (somá-los a `C_div^medido` seria dupla contagem, §5.3.5). Sem `P2^0`, só o combinado `C_div^medido` existe.

### 5.6 Ordem de grandeza do estresse (analítico, modelo-base; executado no script)

Sob o modelo-base da V2.1 §2 (passeio aleatório gaussiano, drift zero), as janelas `S_t` e `S_{t+δ}` têm correlação `ρ = (D−δ)/D`, e a probabilidade de o desfecho virar é `P(flip) = arccos(ρ)/π` (mesma identidade da V2.1 §2.1). Executado no script desta missão (CSV `calc_lat_stress.csv`, tabela A; verificado pelo montador, Apêndice):

| Atraso `δ` | D = 5 min | D = 10 min | D = 15 min |
|---|---:|---:|---:|
| 5 s (p95-alvo de C-OP6) | 5,82% | 4,11% | **3,36%** |
| 15 s | 10,11% | 7,13% | 5,82% |
| 30 s | 14,36% | 10,11% | 8,24% |
| 60 s = estresse `t+1` | 20,48% | 14,36% | **11,69%** |

Leitura: a 15 min, o estresse `t+1` vira ~11,7% dos desfechos, contra ~3,4% de uma latência realizada de 5 s — ~3,5× mais viradas em número, antes de qualquer seleção adversa. Mas virada não é custo: sob o nulo (sem edge), as viradas são simétricas e `E[C_lat^{t+1}] = 0`. O custo é `C_lat^{t+1} = f_flip^{t+1}·(2α_{t+1} − 1)`, com `α_{t+1}` a fração adversa das viradas — a mesma estrutura do `C_div` corrigido (V2.1 §1.4). Sob seleção adversa (V2 §3.2.3, R-PE-03: o minuto de atraso é o minuto em que o preço se moveu na direção do sinal), `α_{t+1} > 0,5`. Limite de referência: se o atraso destruísse **todo** o edge sem invertê-lo, `p_{t+1} = 50%` e `C_lat^{t+1} = p_ref − 50%` (ex.: `p_ref = 58%` → 8 pp); com inversão adversa, pode exceder esse valor. A curva `C_lat(δ)` — quanto do edge morre com cada `δ` — é desconhecida sem medição: **não se pode inferir o custo realizado a partir do estresse, nem o estresse a partir do custo realizado.**

### 5.7 C-OP6 não se sobrepõe a nenhum dos dois

C-OP6 (V2 §5.4.1) exige latência p95 dentro da janela pré-registrada (5 s), fração de decisões perdidas < 5% e teste de viés (perdidas não correlacionadas com volatilidade realizada). Ele não é um custo e não entra em `M_total`: é a **licença** de C-OP3 — sem o teste de viés, `EV_op` é calculada sobre amostra selecionada (V2.1 §5.4). A decisão sobre `C_lat` não altera C-OP6: o estresse `t+1` não captura seleção (ele reexecuta todas as decisões, §5.3.4(b)), e a latência realizada não captura fragilidade a atrasos futuros. Os três objetos — custo realizado (em `EV_op`), estresse (em `M_total`), qualidade/seleção (C-OP6) — são disjuntos. Nenhum deles substitui outro.

### 5.8 Casos-limite

**(a) Latência realizada zero — C-OP4 ainda faz sentido? Sim.** Com `λ_i = 0` para todas as decisões, `p_op = p_op^0` e `C_lat^real = 0`: C-OP3 (3a) não é afetada pela latência, e C-OP4 continua a exigir `IC_inf(p_op) > p*(q_p10) + 2 pp + C_lat^{t+1}` (§5.3.5). O estresse não depende de `λ` — ele é calculado em modo-referência, sobre as decisões, e mede **fragilidade do edge ao atraso**, não o atraso ocorrido. Dois motivos pelos quais ele continua informativo mesmo com latência zero: (i) a latência de paper pode subestimar a latência ao vivo (o estresse protege contra a degradação do pipeline); (ii) mesmo com execução instantânea garantida, um estresse grande significa que o edge vive no primeiro minuto — a estratégia é frágil a qualquer imperfeição de execução, e o veredito deve registrar isso. O que **não** faria sentido com latência zero seria um `C_lat` realizado (`C_lat^real = 0` entraria como termo nulo em `M_total` e C-OP4 perderia toda proteção contra latência futura). A decisão do Atlas é, neste caso-limite, a leitura que preserva a proteção.

**(b) Estresse `t+1` maior que a latência realizada observada — o que implica?** É o caso esperado, não a exceção: a 15 min, o estresse vira ~11,7% dos desfechos contra ~3,4% de uma latência de 5 s (§5.6), e a latência realizada está limitada por C-OP6 (p95 ≤ 5 s). Implicações: (1) **C-OP4 fica mais exigente que a leitura realizada pelo valor integral do estresse** (§5.3.5): a barreira sobre `p_op` é `p*(q_p10) + 2 pp + estresse`, não `+ (estresse − realizada)`. A latência realizada cancela na tradução e não aparece na barreira. (2) **Não implica que a latência realizada esteja subestimada.** As duas são quantidades diferentes, em baselines diferentes (§5.3.4): comparar os números só faz sentido se ambos estiverem em pp de `p_cond`, sobre as mesmas decisões e o mesmo período — e mesmo assim a comparação não autoriza inferir uma a partir da outra, porque a curva `C_lat(δ)` é desconhecida (§5.6). (3) **Se o estresse fosse MENOR que a realizada** (possível entre amostras ou regimes diferentes, já que o estresse é modo-referência e a realizada é modo-corretora): C-OP4 não deixaria buraco — a realizada continua dentro de `EV_op` e C-OP3 (3a) continua a testá-la. A margem apenas exigiria menos robustez adicional. Não há, portanto, nenhuma condição de consistência do tipo "estresse ≥ realizada" a impor; impor uma seria confundir as duas quantidades. (4) **Quantificação (executado, tabela C do CSV):** com `C_div = 7,95 pp` e `C_payout = 3,27 pp`, o limiar de C-OP4 vai de 68,78% (`C_lat = 0`) a 69,78% (1 pp), 71,78% (3 pp), 73,78% (5 pp) e 76,78% (8 pp). Cada ponto de estresse custa exatamente 1 pp de limiar.

**(c) O `C_lat` como estresse `t+1` depende da frequência de sinais? A estimativa pontual, não; a precisão com que ela é medida, sim — e mais três dependências indiretas:**

1. **Estimativa pontual:** o estresse é uma quantidade por decisão (`p_ref − p_{t+1}` sobre as decisões do candidato). A frequência não o reescala: `M_total` é em pp de taxa de acerto, não em contagem. Um candidato com 5 trades/dia e outro com 500/dia têm o mesmo `C_lat^{t+1}` se tiverem o mesmo perfil temporal de edge.
2. **Precisão (a dependência que importa):** o estresse é uma diferença pareada; seu erro-padrão é `SE = √[Var(D)/n_efetivo]`, com `D_i = win_ref_i − win_delayed_i ∈ {−1, 0, +1}` e `Var(D) ≈ f_flip` (executado, tabela B do CSV; `f_flip^{t+1} = 11,69%` a 15 min):

   | `C_lat^{t+1}` pontual | `n_efetivo = 166` (12 meses a 5/dia, V2.1) | `n_efetivo = 2.551` (piso de poder, V2.1 §2.4) |
   |---:|---:|---:|
   | 0 pp | sup. 95% = **4,37 pp** | sup. 95% = 1,11 pp |
   | 1 pp | sup. 95% = **5,36 pp** | sup. 95% = 2,11 pp |
   | 3 pp | sup. 95% = 7,35 pp | sup. 95% = 4,11 pp |
   | 5,85 pp (`α = 0,75`) | sup. 95% = **10,15 pp** | sup. 95% = 6,95 pp |

   A 5 trades/dia, mesmo um estresse pontual de 1 pp entra em `M_total` como **5,36 pp** (limite superior do IC, como a V2 exige para os termos de `M_total`) — o ruído de medição domina o termo. O limiar de C-OP4 iria a 74,14% nesse caso (tabela C). **Interação direta com o achado de poder da V2.1 §2:** a 5 trades/dia, o termo de estresse é, na prática, insatisfazível — não pelo estresse em si, mas pela incerteza sobre ele. É decisão de Kauã/Atlas (aceitar o veredito SEM PODER, aumentar frequência, ou tratar o estresse por estimativa pontual com regra explícita — ver §6, L3). **Atualização do montador (§10, DV-1):** com os divisores revisados do §1, o n_efetivo de 12 meses a 5/dia é 526–1.899, não 166 — o limite superior para um estresse pontual de 1 pp passa a 2,29–3,45 pp (analítico, derivado da tabela B). A conclusão qualitativa mantém-se (o ruído domina o termo a 5/dia), mas o número 5,36 pp é o do divisor 10,99, não o do padrão do candidato.
3. **Colisão de entradas atrasadas:** com sinais a cada minuto, a entrada atrasada da decisão `i` coincide com a entrada da decisão `i+1`. O estresse continua bem definido como contrafactual por decisão (cada decisão avaliada isoladamente), mas deixa de representar um caminho de execução factível — é uma margem por decisão, não uma simulação de P&L com atraso. Declarar isso no relatório (ver §5.9, regra R7).
4. **Correlação entre viradas:** as viradas do estresse são correlacionadas entre apostas sobrepostas (o mesmo minuto de preço afeta várias entradas atrasadas) — o IC do estresse tem de ser por blocos, nunca Wilson sobre `n` bruto (mesmo motivo da V2.1 §2). E o perfil temporal do edge pode variar com a frequência (sinais densos tendem a ter edge de curtíssimo prazo) — hipótese a registrar, não fato.

**(d) Cenários em que a separação realizada/prospectiva se confunde.** Quatro cenários — cada um com a regra que restaura a separação:

**D1 — Forward com execução simulada (paper com atraso modelado).** Se o sistema de paper "executa" com um atraso modelado `λ_sim` (ou usa o close de `t+1` como fill), a "latência realizada" de `EV_op` é uma escolha de modelo, não uma observação. O estresse `t+1` calculado sobre essa base mede então um atraso **adicional** de 1 vela além do modelado — e a margem passa a proteger contra `λ_sim + 1 vela`, o que pode exceder qualquer latência plausível ao vivo. **Regra:** a baseline do estresse é o modelo de execução do próprio forward, e deve ser declarada; se o modelo já atrasa 1 vela, o estresse `t+1` é indefinido como "adicional" (seria um estresse `t+2`) e a especificação tem de dizer qual atraso total o estresse representa.

**D2 — Reavaliação em modo-divergência (cenários) em vez de modo-corretora (observado).** V2.1 §5.1 ambiguidade (iv): B6b-2 fala em "modo-divergência", mas a reavaliação de B6b é, pela definição da própria V2 (§3.6.3), modo-corretora. Se a reavaliação usar P2/P4 como **cenários** (§3.6.2) em vez de preços observados, `EV_op` contém divergência e latência **simuladas** — e a separação realizada/prospectiva colapsa, porque o "realizado" é ele próprio um cenário. **Regra:** a separação desta seção só vale em modo-corretora com preços e timestamps observados; em modo-cenário, todos os termos são estresses e devem ser rotulados como tal, e C-OP3 é um teste de cenário, não operacional.

**D3 — Latência dependente de regime / decisões perdidas (C-OP6).** Se a latência é maior nos minutos voláteis (onde vive o edge), o custo realizado é dependente de regime — e o estresse `t+1`, calculado uniformemente sobre todas as decisões, subestima o custo no regime volátil. Além disso, o estresse reexecuta decisões que na realidade seriam perdidas, logo **não captura seleção**. **Regra:** reportar o estresse por regime/sessão (mesma estratificação de `C_div`, V2.1 §1.7) e manter o teste de viés de C-OP6 como obrigatório e não-redundante; nenhum dos dois substitui o outro.

**D4 — Regra do relógio de expiração (§3.2.4) e modo de expiração (§3.4.6).** O estresse `t+1` desloca entrada **e** expiração (`t_exp = t_entrada + D`). Se a expiração fosse contada a partir de `t_decisão`, o trade atrasado teria janela `[t+1, t+D]` (exposição mais curta) — outro estresse, com outro valor. O mesmo vale para expiração rolante vs. boundary. **Regra:** o estresse usa a mesma regra de expiração da avaliação-base; qualquer desvio é outra sensibilidade, com outro nome.

### 5.9 Texto normativo proposto (pronto para incorporar à V2/V2.1)

**Substituição em V2 §5.4.1, C-OP4:**

> **C-OP4 — Margem que sobrevive às condições observadas e ao estresse de latência.** Veredito só se `IC_inf(p_ref) > p*(q_nominal) + M_total`, com `M_total = 2 pp + C_div + C_payout + C_lat`, onde:
> - `C_div` = limite superior do IC 95% (bootstrap por blocos) de `(f_adv − f_fav) × 100`, medido por reavaliação pareada com os 4 preços observados (V2.1 §1.7). É o termo **combinado** divergência + latência realizada, salvo se B6b registrar `P2^0` (ver R5);
> - `C_payout = p*(q_p10) − p*(q_nominal)`, com `q_p10` o percentil 10 do payout observado;
> - **`C_lat = C_lat^{t+1}`** = limite superior do IC 95% (bootstrap por blocos, sobre a diferença pareada) de `(p_ref − p_{t+1}) × 100`, onde `p_{t+1}` é a taxa de acerto condicional das mesmas decisões do forward com cada entrada deslocada de +1 vela M1 em modo-referência (V2 §3.2.3), calculada em B6b sobre o mesmo período e escopo do `p_ref` de C-OP4.
> `M_total` é, portanto, heterogêneo: `2 pp + C_div + C_payout` traduzem custos realizados medidos; `C_lat^{t+1}` é um **estresse prospectivo**, não um custo medido.

**Substituição em V2 §5.5.3, linha de `C_lat`:**

> | `C_lat` | Queda de `p_cond` no estresse de entrada atrasada `t+1` (V2 §3.2.3), calculada em B6b sobre as decisões do forward, em modo-referência, com expiração contada a partir da entrada atrasada (§3.2.4). **Não é a latência realizada**: a latência realizada já está dentro de `EV_op` (C-OP3) e, sem `P2^0`, dentro de `C_div^medido`. Valor ilustrativo: se o estresse `t+1` custar 1 pp, `C_lat = 1 pp`. |

**Regra de leitura única (inserir em V2 §5.4.1, após C-OP4, e em V2.1 §5.5 item 2):**

> **Regra de leitura única de `C_lat` (R-LAT).** Em toda a especificação, `C_lat` significa exclusivamente o estresse `t+1` definido em §5.9. É proibido: (i) usar a latência realizada como termo de `M_total`, sozinha ou somada ao estresse; (ii) usar o valor da sensibilidade `t+1` de B3 (desenvolvimento) como termo de C-OP4 em B6b; (iii) interpretar `C_lat` como estimativa do custo da latência realizada, ou como limite superior dele. A latência realizada é medida e reportada (B6a/B6b, com p50/p95 e fração de perdidas — C-OP6), mas **não entra em `M_total`**. Qualquer documento que escreva `C_lat` com outro sentido deve declarar o desvio explicitamente.

**Regras de apoio (R1–R7):**

- **R1 (definições de `p`):** em C-OP3 e C-OP4, `p` significa `p_cond` (empates excluídos do denominador); `e` é reportado ao lado (V2.1 §5.1 (ii)).
- **R2 (IC do estresse):** o IC de `C_lat^{t+1}` é bootstrap por blocos sobre o vetor da diferença pareada `D_i = win_ref_i − win_delayed_i`, na escala de dependência demonstrada (V2.1 §4); entra em `M_total` o limite superior do IC 95%. Wilson sobre `n` bruto é proibido aqui pelo mesmo motivo da V2.1 §2.
- **R3 (estratificação):** `C_lat^{t+1}` é reportado por expiração (5/10/15 min), por direção (CALL/PUT) e por regime/sessão, como `C_div`; o termo de `M_total` é o do escopo do candidato (ativo, expiração, horários).
- **R4 (expiração):** o estresse usa a mesma regra de expiração da avaliação-base (contada a partir da entrada atrasada, §3.2.4; mesmo modo rolante/boundary, §3.4.6).
- **R5 (separação, se desejada):** se B6b registrar a cotação da corretora no instante da decisão (`P2^0`), a especificação pode reportar `C_div^{λ=0}` e `C_lat^real` separadamente — como **diagnóstico**, nunca como termos adicionais de `M_total` (somá-los a `C_div^medido` seria dupla contagem, §5.3.5). Sem `P2^0`, só o combinado `C_div^medido` existe.
- **R6 (baseline do forward):** se o forward executar com atraso modelado (D1), declarar o modelo como baseline do estresse; o estresse mede o atraso adicional de 1 vela além dele.
- **R7 (rótulo):** o relatório de B6b declara: "`C_lat` é estresse prospectivo `t+1`, não custo realizado; `M_total` = traduções realizadas + estresse". A reavaliação de B6b é em modo-corretora (§3.6.3), não modo-divergência (correção V2.1 §5.5 item 5, mantida).

---

## 6. Limitações (consolidadas, incluindo as ressalvas de cada especialista)

### 6.1 Do estudo de amostra (§1)

1. **Preço sintético gaussiano, i.i.d. por minuto (salvo os drifts declarados).** Não há volatilidade clustering (GARCH), saltos, caudas pesadas, microestrutura (bid-ask bounce, arredondamento de grade) nem sazonalidade intradiária de volatilidade. Volatilidade clustering, em particular, cria dependência entre desfechos mesmo sem sobreposição e sem drift — os divisores de (a)/(b) ≈ 1,0 valem no modelo base, não no mercado.
2. **Um único preço.** Não há divergência de corretora (V2.1 §1): os 4 preços, `f_flip` e `α` não entram aqui. A divergência tem a sua própria estrutura de dependência (viradas correlacionadas entre apostas sobrepostas — V2.1 §1.4) e somaria ao divisor, não o substituiria.
3. **Empates e = 0, payout fixo q = 0,80.** Empates reais (preço de expiração igual ao strike, grade discreta) e payout variável por operação não foram modelados; afetam o EV e a variância por aposta, não a estrutura de correlação dos desfechos — mas a tradução divisor → poder do teste de EV (§2) tem de os incluir.
4. **Regimes e drifts com magnitudes escolhidas pelo especialista, não medidas.** `15·μ_d ~ N(0, 1,5²)`, `15·μ_w ~ N(0, 1²)`, drift de tendência `|N(0, 2)|`, P(ficar) = 0,85, drift local `N(0, 1²)` — são ordens de grandeza plausíveis para demonstrar o mecanismo, não estimativas de BTC/ETH. Os divisores de (d)/(e)/(b2) escalam com essas magnitudes: drifts maiores ou regimes mais persistentes dão divisores maiores, sem teto a priori.
5. **Direção CALL sempre (salvo (d)/(d2)).** Estratégias reais alternam CALL/PUT com regras próprias; a persistência da direção é ela mesma uma fonte de dependência (ver (d2): direção independente por trade apaga a dependência de regime). O divisor do candidato real depende da sua regra de direção.
6. **Janela de 180 dias, 400 réplicas.** Os divisores empíricos têm erro de Monte Carlo de ±0,07–0,25 (SE reportada no CSV-resumo); a cauda de (d) além de 200 lags não foi somada (F(200) ≈ divisor empírico indica que o resíduo é pequeno, mas não foi demonstrado lag a lag).
7. **Sem latência, sem custos, sem seleção de sinais.** O estudo mede a dependência dos desfechos dada a sequência de entradas; não mede o que acontece quando a entrada depende do preço em tempo real (latência) ou quando o candidato só opera em condições selecionadas (a seleção pode concentrar os trades nos regimes de maior dependência).
8. **Os números são de modelo, não de mercado.** Nenhum divisor desta seção pode ser citado como "o divisor do ORION" ou "o divisor do BTC": são ordens de grandeza por padrão de operação, para decidir *como* medir — a medição no candidato real, com os seus trades e os seus regimes, continua por fazer (e é ela que alimenta C-OP1/C-OP3).

### 6.2 Do estudo de poder (§2)

1. **Aproximação normal:** as tabelas de n_eff usam a aproximação normal com crítico t; o erro medido na âncora é <0,3% em n, mas cresce para n_eff pequeno (<100) e EV muito pequena — onde a discretização do teste exato domina. Os valores de n_eff>10.000 são analíticos, não executados por MC.
2. **Modelo base de dependência:** sobreposição de 15 min com incrementos i.i.d. gaussianos, drift zero, sem dependência além da expiração (regimes, persistência de sinal, divergência de corretora). Fora dele, o divisor real é **maior** que 10,99 e desconhecido — deve ser medido (§1). Os divisores intermediários derivados (2,36 e 5,59) são analíticos, não executados; a fórmula `ρ(k)` vale para p_cond=0,50 e drift zero — com p_cond≠0,50 exige bivariada não-centrada. E o corte do correlograma por significância individual subestima o divisor sob decaimento lento (§1.5: F_trunc=1,74 vs empírico 1,99 em regimes) — qualquer medição futura pelo correlograma precisa da checagem pelo divisor empírico.
3. **Payout e empates hipotéticos:** as distribuições QUNI/QDIS/QADV/QFAV e e=2%/5% são hipóteses declaradas, não medições. O κ=±0,6 é ilustrativo: a covariância real pode ser maior, menor ou de outro sinal — e o n_eff se move com ela (§2.6). Sem medição de payout por operação, nenhum n desta grade é aplicável a um candidato real.
4. **Empates independentes:** o modelo trata o empate como sorteio independente do desfecho latente (P(vitória)=(1−e)·p_cond). Se empates se concentrarem perto do strike (o caso real — V2.1 §1), a variância e a EV mudam; o efeito é de 2ª ordem para e≤5%, mas não foi modelado.
5. **Estacionariedade:** EV, p_cond, q e e constantes no tempo. Com regimes, o poder efetivo cai (a variância entre regimes soma à variância dentro) — o teste agregado superestima o poder. É por isso que o C-OP2 exige n_efetivo por regime (§7, D2.3).
6. **MC com R=400:** SE ≈ 0,02–0,025 por célula; diferenças <0,05 entre analítico e MC não são distinguíveis de ruído. O estudo de cobertura completo (R≥1.000, 12 meses, 9 cenários) é objeto da V2.1 §4.4, não desta seção.
7. **Teste unilateral, α=5% fixo:** bicaudal exigiria n ~27% maior (V2.1 §2.4B: 3.240 vs 2.551). Se o Atlas exigir bicaudal, toda a grade deve ser recalculada — os fatores de escala são os mesmos, mas os números absolutos mudam.

### 6.3 Do estudo de tempo de coleta (§3)

1. **Divisores medidos só a 5 trades/dia, em modelo sintético.** As colunas de 1 e 20 trades/dia da §3.3 são **extrapolações analíticas**: o divisor a 1/dia ou 20/dia não foi medido por ninguém. A 1/dia, a sobreposição some, mas o mecanismo de (e) — drift compartilhado por semana — atravessa dias e pode deixar d > 1 mesmo com 1 trade/dia (não quantificado). A 20/dia, tudo depende do espaçamento (§3.3). Nenhum número desta seção pode ser citado como "o tempo do ORION".
2. **Modelo sintético gaussiano, i.i.d. por minuto (salvo os drifts declarados).** Sem volatilidade clustering, saltos, caudas pesadas, microestrutura ou sazonalidade intradiária (§6.1.1). O divisor real do candidato pode exceder 3,47 — e, em princípio, exceder 10,99.
3. **Um único preço; sem divergência de corretora.** A divergência tem a sua própria estrutura de dependência (viradas correlacionadas — V2.1 §1.4) e **soma** ao divisor, não o substitui. O tempo de coleta para o veredito **operacional** (B6b, com P2/P4) é maior que o tempo para o veredito em referência — sem medição de `f_flip`/`α`, não há número.
4. **Empates e payout hipotéticos.** QADV (κ=±0,6) e e=2%/5% são hipóteses declaradas do §2, não medições. A covariância real pode ser maior, menor ou de outro sinal — e o tempo move-se com ela (§3.4).
5. **Estacionariedade ao longo de anos.** Coletar por 1,3–4,8 anos (ou 27–94) atravessa regimes; o teste agregado superestima o poder se a EV variar por regime (§6.2.5). O C-OP2 exige n_eff por regime justamente por isso — e o tempo por regime é maior que o tempo agregado.
6. **Poder 80% é convenção, não lei.** Poder 90% custa +38%; bicaudal, +27%; os dois juntos, +76% (`1,385 × 1,27 = 1,76`). Se o Atlas exigir poder 90% bicaudal, o intervalo de +4,4% passa a **2,4–8,5 anos** (analítico: 1,34×1,76=2,36 a 4,85×1,76=8,54).
7. **`n_eff` pequeno e discretização.** A aproximação normal do §2 tem erro < 0,3% na âncora, mas cresce para `n_eff` pequeno e EV muito pequena (§6.2.1); os valores de `n_eff` > 10.000 são analíticos, não executados por Monte Carlo (§2.7).
8. **Calendário de 365 dias/ano.** Vale para cripto 24/7. Operação só em sessões ou dias úteis multiplica todos os tempos por ~1,40.

### 6.4 Do estudo de R1 e cobertura (§4)

1. **Séries sintéticas.** Todos os cenários usam passeio aleatório gaussiano com parâmetros escolhidos, não dados reais. Os resultados valem para os mecanismos testados (rajadas, regime, seleção, Cov(p,q)), não para o mercado.
2. **R_ds=500, N_rep=1.000.** A FP tem EP ~0,97 pp; diferenças (b) vs (c') abaixo de ~3 pp não são distinguíveis — ver os ICs pareados da §4.5. O critério do limite superior do IC 95% ≤ 7,5% protege contra aprovar um método mau, não contra reprovar um bom por azar do estudo (§4.8: um método com FP verdadeira 5% passa em 99,6% dos estudos a R=2.000; a R=500, a probabilidade de passar é 55,3%).
3. **Cobertura medida só em S0/S3, T=30 dias.** S4/S7 (regime) e os cenários S1/S5/S6/S8 do §4.8 não foram re-executados aqui; o BB mensal não foi testado (1 bloco em 30 dias — sem sentido).
4. **Divergência 0,888/0,908 vs 0,855 não explicada** (§4.7): sem o código do piloto original, a hipótese de implementação não pode ser fechada.
5. **Seleção S-N5 é um procedimento, não o mercado.** O AR(1) com limiar é a especificação da V2 §4.4.1; outras seleções (limiar assimétrico, selecção por volatilidade, filtros de horário) podem comportar-se de forma diferente — e a selecção real, com dados de desenvolvimento, é o item (iv) da V2.1 §3.7, fora deste estudo.
6. **p-médio com R_ds pequeno.** No smoke test (R_ds=20), o p-médio de S-N5 foi 0,60–0,69 em todos os métodos — artefacto da flutuação da média de EV_obs da amostra de 20 datasets (EV_obs média −0,117 vs −0,10 verdadeiro), não viés dos métodos. A R_ds=500 o p-médio voltou a ~0,50, como previsto.

### 6.5 Do estudo de C-OP3/C-OP4 (§5)

- **L1 — A curva `C_lat(δ)` é desconhecida.** O estresse `t+1` não estima o custo realizado, nem o limita superiormente (§5.3.4, §5.6). A única forma de conhecer a relação entre atraso e custo é medi-la: registrar `λ_i` por decisão e estimar `C_lat^real` (com `P2^0`, R5) por faixa de `λ`. Até lá, nenhuma afirmação do tipo "o estresse cobre a latência realizada" é válida.
- **L2 — O estresse mede duas fragilidades ao mesmo tempo** (pipeline e concentração temporal do edge, §5.3.4(b)) e não as separa. Um estresse grande pode significar "execução lenta" ou "edge de primeiro minuto" — o relatório deve registrar as duas leituras, não escolher uma.
- **L3 — Poder: o termo de estresse a 5 trades/dia é dominado por ruído** (§5.8(c), tabela B). Com `n_efetivo ≈ 166`, um estresse pontual de 1 pp vira 5,36 pp de termo em `M_total` (limiar 74,14%). Opções para Kauã/Atlas — **não decididas aqui**: (i) aceitar o veredito SEM PODER-OPERACIONAL quando o IC do estresse for largo demais; (ii) exigir frequência maior; (iii) usar a estimativa pontual do estresse com regra explícita (e declarar a perda de cobertura). Qualquer das três muda C-OP4 materialmente; nenhuma pode ser escolhida em silêncio. (Atualização do montador, §10 DV-1: com os divisores revisados do §1, o limite superior passa a 2,29–3,45 pp a 5/dia — a conclusão qualitativa mantém-se.)
- **L4 — Modelo-base das probabilidades de virada (§5.6).** Os 11,69% (t+1) e 3,36% (5 s) valem sob passeio aleatório gaussiano sem drift; com drift, habilidade ou caudas, os valores mudam. São referência analítica, não medição — o estresse que entra em `M_total` é sempre o medido sobre as decisões do forward, nunca o da tabela.
- **L5 — Equivalências de primeira ordem.** As equivalências dos §5.3.3 e §5.3.5 usam `p_cond` sem empates e ignoram a variação de `q_i` dentro do termo de taxa de acerto (o efeito payout está separado no Passo 1 do §5.3.1). Com empates materiais (`e` grande) ou payout fortemente correlacionado com o desfecho, a tradução exata exige a decomposição completa por aposta — o que não muda nenhuma conclusão qualitativa, mas muda os números.
- **L6 — Interação com a V2.2 (amostra/poder).** A tabela B usa `n_efetivo = 166` (12 meses a 5/dia, V2.1 §2.4) e `2.551` (piso de poder). Com os divisores revisados do §1, a tabela B deve ser refeita para o padrão do candidato — a estrutura (SE pareada ∝ `1/√n_efetivo`) não muda. (Feito pelo montador na §10, DV-1.)
- **L7 — Pergunta aberta para o Atlas:** o estresse deve ser exigido por expiração (5/10/15 min separadamente) ou só na expiração principal (15 min)? A 5 min, o atraso de 1 vela é 20% do horizonte e vira 20,48% dos desfechos sob o nulo — o estresse é estruturalmente maior em expirações curtas, e um único `C_lat` global esconderia isso (ver R3).

### 6.6 Limitações transversais (montador)

- **Nenhum número desta V2.2 é medição em dados reais de mercado ou de corretora.** Todos os divisores, poderes, tempos, FPs e coberturas são de modelo sintético gaussiano ou de álgebra sobre hipóteses declaradas. A aplicação a um candidato real exige medir: o divisor no padrão do candidato (§1), a Cov(p,q) e a distribuição de payout por operação (§2), `f_flip`/`α` e a latência realizada com `P2^0` (§5), e a FP/cobertura em células reais de desenvolvimento (§4).
- **O universo inicial é BTC e ETH via Coinbase** (revisão do Atlas sobre a V1); EUR/USD via Dukascopy só depois de provar estabilidade e qualidade do feed. Nada nesta V2.2 mede nenhum dos dois.
- **A expiração de 15 min é a hipótese inicial principal, não verdade estabelecida** (V2 §3.2.3); comparar 5 e 10 min com dados adequados continua pendente. O estresse `t+1` é estruturalmente maior em expirações curtas (§5.6, L7).
- **A V2.2 não altera o plano da Fase 4 spot, que fica em suspenso sob o novo objetivo** (não cancelado). Nenhuma decisão desta V2.2 se aplica ao spot sem reavaliação.

---

## 7. Decisões técnicas recomendadas

**Status de todas as decisões abaixo: RECOMENDADAS, não aprovadas. Nenhuma entra na especificação sem aprovação do Atlas e de Kauã. B0 continua NÃO AUTORIZADA.**

### 7.1 Amostra e poder (Especialistas 1 e 2)

**D2.1 — O piso de poder do C-OP3 passa a ser expresso por EV, não por p_cond.** Reescrever a interface do C-OP3 (V2.1 §2.4B): "n_eff ≥ 2.551" vale **apenas** para EV≈+4,4% (p_cond=58% a q=0,80, e=0). A especificação deve trazer a grade da §2.5 (EV 0,5/1/2/4% → n_eff) e exigir que o candidato declare sua EV alvo **antes** do forward — sem EV declarada, não há n suficiente definível.

**D2.2 — Cov(p,q) passa a ser medição obrigatória.** Antes de qualquer veredito de poder, medir a covariância entre payout realizado e acerto por operação (e por direção CALL/PUT). Se Cov<0 com magnitude material, o n_eff deve ser recalculado com a EV efetiva (§2.6) — usar p_cond média e payout médio é o erro demonstrado na §2.8.

**D2.3 — Status SEM PODER-OPERACIONAL: quando é o veredito esperado.** Manter a regra da V2.1 §2.4B: abaixo do n_eff(poder 80%) para a EV declarada, o status é SEM PODER-OPERACIONAL. Com os números desta seção **e** os divisores do §1, isso será o resultado esperado do forward de 12 meses para EV≤2%/aposta em qualquer padrão, e para padrões de rajada mesmo com EV≈+4,4% — mas **não** para um candidato espaçado com EV≈+4,4%, que atinge poder 0,69 em 12 meses e 0,80 em ~1,3 ano. A especificação deve dizer isso por padrão e por EV, para que "sem poder" não seja lido nem como fracasso do candidato nem como veredito universal.

**D2.4 — Divisores por padrão entram na especificação como tabela dupla.** Adotar (i) a tabela de espaçamento contínuo da §2.9 (1,00 / 2,36 / 5,59 / 10,99 / 15,00) e (ii) a tabela por padrão de 5/dia do §1.4 (0,96–3,47), com a origem de cada divisor — e medir o divisor no padrão do candidato real antes de qualquer veredito de poder.

**D2.5 — Bicaudal vs unilateral a decidir pelo Atlas.** Toda a grade assume unilateral α=5% (mesma hipótese da V2.1). Se o Atlas exigir bicaudal, multiplicar os n_eff por ~1,27 e reemitir as tabelas.

**D1 (implícita no §1) — O divisor é medido por padrão, nunca importado.** Nenhum fator fixo — nem 10,99, nem 15, nem 3,5 — substitui a medição no padrão do candidato real. O divisor empírico (variância entre réplicas / entre períodos) acompanha obrigatoriamente qualquer medição por correlograma, como checagem contra o viés de truncamento sob decaimento lento (§1.5).

### 7.2 Tempo de coleta e veredito B6b (Especialista 5)

**D3.1 — O "15,4 anos" deixa de ser citado como fato sobre o candidato.** Toda menção passa a trazer as hipóteses (H1–H7, §3.2) e o intervalo por padrão (§3.6). A V2.1 §2.4(B) é corrigida: o tempo para poder 80% a 5/dia, EV=+4,4%, é **1,3–4,8 anos** (divisor do padrão), não 15,4 anos.

**D3.2 — O piso de poder do C-OP3 passa a ser expresso por EV e por padrão.** Adotar a grade da §3.3 (EV × divisor → anos) na interface do C-OP3 (V2.1 §2.4B, D2.1): sem EV declarada e sem divisor medido no padrão do candidato, não há prazo definível — e o status é SEM PODER-OPERACIONAL **com o prazo para poder 80% declarado ao lado**.

**D3.3 — O veredito B6b "SEM PODER quase sempre" é reescrito por padrão e por EV** (§3.5): mantém-se como veredito esperado de 12 meses para EV≤2% em qualquer padrão e para rajadas com EV≈4,4%; cai como afirmação estrutural para padrões espaçados com EV≈4,4%.

**D3.4 — Frequência e vantagem são decisões de escopo, não de cálculo.** Qualquer via (aceitar o veredito / aumentar frequência / exigir vantagem maior / mudar o critério — V2.1 §9/Q6) exige decisão explícita de Kauã/Atlas com os preços da §3.3–§3.4 na mesa, e qualquer aumento de frequência exige **nova medição do divisor no novo padrão** antes de recalcular o prazo.

### 7.3 R1 e cobertura (Especialista 3)

- **(D3-confirmação)** Manter a decisão recomendada da V2.1 §3.7 (circular (b) como primário, blocos-dia com payout do instante (c') como sensibilidade obrigatória, uniforme (a) descartado como decisório), agora suportada por R_ds=500 em 5 cenários em vez de R_ds=100 em 3 — com a ressalva de que (b) e (c') são empiricamente equivalentes nestes cenários (§4.5), pelo que a escolha entre eles como primário é, por agora, uma questão de princípio (preservação total da sequência) e não de evidência de FP.
- **(D3a — novo)** Acrescentar à V2 §2.2.4 a proibição explícita de payout viajando com a aposta: a variante (b') falha com FP 0,148 (S-N3) e 0,410 (S-N4) — a hipótese da V2.1 §3.5 está agora demonstrada por execução, não assumida.
- **(D3b — novo)** Repetir S-N3/S-N4 com R_ds=2.000 para (b)/(c') antes de qualquer congelamento do R1 — o gate a R_ds=500 reprova um método bom em 45% dos estudos (§4.8).
- **(D3c — novo)** Acrescentar ao plano do estudo completo um cenário de regime de taxa de sinais de vários dias — o stress que falta para distinguir (b) de (c') onde (c) pode de facto falhar.
- **(D4 — mantida)** Nenhum método de bloco/IC entra no caminho decisório antes do estudo completo do §4.8; o BB dia passa em S0/S3 a R=2.000 (§4.7), o que não é aprovação.
- **(Q15 — resposta parcial)** A divergência de cobertura do BB dia (0,908/0,888 vs 0,855) **não foi explicada** por nenhuma hipótese de implementação testada; com a estimativa apertada (0,890 a R=2.000) o ruído Monte Carlo passa a ser compatível (p=0,14), mas sem o código do piloto original a hipótese de implementação não pode ser fechada — o número 0,855 continua sem poder ser citado.

### 7.4 C-OP3/C-OP4 e C_lat (Especialista 4)

- **C1 — Escopo do estresse:** `C_lat^{t+1}` entra em C-OP4 calculado em B6b, sobre as mesmas decisões e o mesmo período do `p_ref` de C-OP4, em modo-referência; o valor de B3 é diagnóstico e alerta precoce, nunca termo de `M_total` (§5.4).
- **C2 — Justificativa correta:** não escrever que a leitura realizada "seria dupla contagem" (§5.3.3 demonstra que não seria); a justificativa é (i) o estresse é quantidade prospectiva distinta, (ii) mensurável sem sobreposição com `C_div^medido`, (iii) torna C-OP4 mais exigente pelo valor integral do estresse (§5.4).
- **C3 — Heterogeneidade de `M_total`:** reescrever a descrição de `M_total` — "dois termos de tradução de custos realizados medidos (`C_div`, `C_payout`) + margem residual (2 pp) + um termo de estresse prospectivo (`C_lat^{t+1}`)" (§5.4).
- **R-LAT e R1–R7:** adotar a regra de leitura única e as regras de apoio da §5.9 (texto normativo pronto).
- **L3 (decisão pendente de Kauã/Atlas):** como tratar o IC largo do estresse a 5 trades/dia — (i) aceitar SEM PODER quando o IC for largo demais; (ii) exigir frequência maior; (iii) usar a estimativa pontual com regra explícita e declarar a perda de cobertura (§5.8(c), §6.5 L3).
- **L7 (pergunta aberta para o Atlas):** o estresse deve ser exigido por expiração (5/10/15 min separadamente) ou só na expiração principal (15 min)? (§6.5 L7).

---

## 8. Alterações necessárias na especificação V2/V2.1 (lista consolidada, item por item)

**Status: PROPOSTAS. Nenhuma alteração entra na especificação sem aprovação do Atlas e de Kauã. O texto normativo é reproduzido onde o especialista o entregou; onde não há texto normativo, a alteração é descrita como decisão a redigir.**

### 8.1 Amostra operacional (V2.1 §2, §2.4)

| # | Alteração | Origem | Texto / conteúdo |
|---|---|---|---|
| A1.1 | V2.1 §2.1: o fator 10,99 deixa de ser apresentado como o fator de dependência do candidato; passa a ser o **limite de decisão contínua a cada minuto (R0)**, reproduzido até a 4ª casa decimal | §1.2, D1 | "O fator 10,99 é exato para 1 decisão/min com expiração de 15 min (Σρ=4,9955). Para padrões de ~5 trades/dia, o divisor medido fica entre 0,96 e 3,47 conforme o padrão (tabela §1.4) e tem de ser medido no padrão do candidato." |
| A1.2 | V2.1 §2.4(B): corrigir o calendário — 15,4 anos → **1,3–4,8 anos** a 5/dia, EV=+4,4%, poder 80% | §3.6, D3.1 | Tabela §3.3 (EV × divisor → anos) passa a ser a tabela de referência; toda menção ao "15,4 anos" traz as hipóteses H1–H7 (§3.2). |
| A1.3 | V2.1 §2.4: o quadro de amostragem passa a declarar **dois divisores diferentes** — o da divergência (observação contínua 1/min) e o dos trades do candidato (padrão próprio) | §1.6 | Não há um único "fator de dependência do ORION". |
| A1.4 | Medição futura do divisor: o **divisor empírico** (variância entre réplicas/períodos) acompanha obrigatoriamente qualquer medição por correlograma, como checagem contra o viés de truncamento sob decaimento lento | §1.5, D1 | O corte do correlograma por significância individual subestima o divisor sob decaimento geométrico lento (em (d): F_trunc=1,74 vs empírico 1,99). |

### 8.2 Poder do teste de EV (V2 §4.7, §5.4.1; V2.1 §2.4B)

| # | Alteração | Origem | Texto / conteúdo |
|---|---|---|---|
| A2.1 | Interface do C-OP3: o piso de poder passa a ser expresso **por EV, não por p_cond** | §2.5, D2.1 | "n_eff ≥ 2.551" vale apenas para EV≈+4,4% (p_cond=58% a q=0,80, e=0). A especificação traz a grade EV 0,5/1/2/4% → n_eff 197.757/49.418/12.343/3.080 (poder 80%) e exige que o candidato declare sua EV alvo antes do forward. |
| A2.2 | **Cov(p,q) passa a ser medição obrigatória** antes de qualquer veredito de poder | §2.6, D2.2 | Medir a covariância entre payout realizado e acerto por operação (e por direção CALL/PUT). Se Cov<0 com magnitude material, recalcular n_eff com a EV efetiva — usar p_cond média e payout médio é o erro demonstrado na §2.8. |
| A2.3 | Status SEM PODER-OPERACIONAL declarado **por padrão e por EV**, com o prazo para poder 80% ao lado | §2.7, §3.5, D2.3/D3.3 | "SEM PODER em 12 meses; poder 80% em ~1,3 ano neste padrão" — em vez de "SEM PODER quase sempre" sem qualificação. |
| A2.4 | **Tabela dupla de divisores** na especificação | §2.9, D2.4 | (i) espaçamento contínuo (1,00 / 2,36 / 5,59 / 10,99 / 15,00); (ii) padrão de 5/dia (§1.4: 0,96–3,47), cada um com a sua origem. Medir o divisor no padrão do candidato real antes de qualquer veredito de poder. |
| A2.5 | **Bicaudal vs unilateral** a decidir pelo Atlas | §2.10 nota 7, D2.5 | Se bicaudal, multiplicar os n_eff por ~1,27 e reemitir as tabelas. (Decisão pendente — §9.) |

### 8.3 Veredito B6b (V2.1 §2.4B, §9/Q6)

| # | Alteração | Origem | Texto / conteúdo |
|---|---|---|---|
| A3.1 | Reescrever o veredito B6b "SEM PODER quase sempre" **por padrão e por EV** | §3.5, D3.3 | Mantém-se como veredito esperado de 12 meses para EV≤2% em qualquer padrão e para rajadas com EV≈4,4%; cai como afirmação estrutural para padrões espaçados com EV≈4,4%. |
| A3.2 | As quatro vias da V2.1 §9/Q6 passam a ser **decisões de escopo explícitas, com os preços corrigidos** | §3.5, D3.4 | Aceitar o veredito / aumentar frequência / exigir vantagem maior / mudar o critério — nenhuma pode ser escolhida silenciosamente; aumento de frequência exige nova medição do divisor no novo padrão. |

### 8.4 R1 e cobertura (V2 §2.2.4, §4.4.1; V2.1 §3.7, §4.4)

| # | Alteração | Origem | Texto / conteúdo |
|---|---|---|---|
| A4.1 | **Proibição explícita de payout viajando com a aposta** em V2 §2.2.4 | §4.6, D3a | A variante (b') falha com FP 0,148 (S-N3) e 0,410 (S-N4). Em nenhum método o payout pode viajar com a aposta original — o R1 precisa da série `q(t)` por instante elegível, e sem ela fica restrito a células de payout aproximadamente constante. |
| A4.2 | Repetir S-N3/S-N4 com **R_ds=2.000** para (b)/(c') antes de qualquer congelamento do R1 | §4.8, D3b | O gate a R_ds=500 reprova um método bom em 45% dos estudos. |
| A4.3 | Acrescentar ao plano do estudo completo um cenário de **regime de taxa de sinais de vários dias** | §4.8, D3c | O stress que falta para distinguir (b) de (c') onde (c) pode de facto falhar. |
| A4.4 | **Correção à V2.1 §4.3.2:** a distância 0,908 vs 0,855 é **1,89 EP combinados, não ~4** | §4.7 | EP combinado √(1,34² + 2,49²) = 2,83 pp; 5,3 pp = 1,89 EP. Teste de duas proporções a R=2.000: p=0,136 (não significativo). |
| A4.5 | Manter a decisão recomendada da V2.1 §3.7 (circular primário, blocos sensibilidade, uniforme descartado) — **ainda sem aprovação** | §4.8, D3-confirmação | Suportada agora por R_ds=500 em 5 cenários; (b) e (c') empiricamente equivalentes (§4.5), pelo que a escolha como primário é questão de princípio (preservação total da sequência), não de evidência de FP. |

### 8.5 C-OP3/C-OP4 e C_lat (V2 §5.4.1, §5.5.3; V2.1 §5.5 item 2) — texto normativo entregue pelo Especialista 4

| # | Alteração | Origem | Texto normativo (reproduzido da §5.9) |
|---|---|---|---|
| A5.1 | Substituição em V2 §5.4.1, C-OP4 — `C_lat` é exclusivamente o estresse `t+1`; `M_total` heterogêneo | §5.9 | "C-OP4 — Margem que sobrevive às condições observadas e ao estresse de latência. Veredito só se `IC_inf(p_ref) > p*(q_nominal) + M_total`, com `M_total = 2 pp + C_div + C_payout + C_lat`, onde: `C_div` = limite superior do IC 95% (bootstrap por blocos) de `(f_adv − f_fav) × 100`, medido por reavaliação pareada com os 4 preços observados (V2.1 §1.7). É o termo combinado divergência + latência realizada, salvo se B6b registrar `P2^0` (ver R5); `C_payout = p*(q_p10) − p*(q_nominal)`, com `q_p10` o percentil 10 do payout observado; `C_lat = C_lat^{t+1}` = limite superior do IC 95% (bootstrap por blocos, sobre a diferença pareada) de `(p_ref − p_{t+1}) × 100`, onde `p_{t+1}` é a taxa de acerto condicional das mesmas decisões do forward com cada entrada deslocada de +1 vela M1 em modo-referência (V2 §3.2.3), calculada em B6b sobre o mesmo período e escopo do `p_ref` de C-OP4. `M_total` é, portanto, heterogêneo: `2 pp + C_div + C_payout` traduzem custos realizados medidos; `C_lat^{t+1}` é um estresse prospectivo, não um custo medido." |
| A5.2 | Substituição em V2 §5.5.3, linha de `C_lat` | §5.9 | "`C_lat` — Queda de `p_cond` no estresse de entrada atrasada `t+1` (V2 §3.2.3), calculada em B6b sobre as decisões do forward, em modo-referência, com expiração contada a partir da entrada atrasada (§3.2.4). Não é a latência realizada: a latência realizada já está dentro de `EV_op` (C-OP3) e, sem `P2^0`, dentro de `C_div^medido`. Valor ilustrativo: se o estresse `t+1` custar 1 pp, `C_lat = 1 pp`." |
| A5.3 | Regra de leitura única de `C_lat` (R-LAT) — inserir em V2 §5.4.1, após C-OP4, e em V2.1 §5.5 item 2 | §5.9 | "Em toda a especificação, `C_lat` significa exclusivamente o estresse `t+1` definido em A5.1. É proibido: (i) usar a latência realizada como termo de `M_total`, sozinha ou somada ao estresse; (ii) usar o valor da sensibilidade `t+1` de B3 (desenvolvimento) como termo de C-OP4 em B6b; (iii) interpretar `C_lat` como estimativa do custo da latência realizada, ou como limite superior dele. A latência realizada é medida e reportada (B6a/B6b, com p50/p95 e fração de perdidas — C-OP6), mas não entra em `M_total`. Qualquer documento que escreva `C_lat` com outro sentido deve declarar o desvio explicitamente." |
| A5.4 | Regras de apoio R1–R7 | §5.9 | R1 (p = p_cond; e reportado ao lado); R2 (IC do estresse por bootstrap por blocos sobre a diferença pareada; Wilson sobre n bruto proibido); R3 (estratificação por expiração, direção e regime/sessão); R4 (mesma regra de expiração da avaliação-base); R5 (separação com `P2^0` só como diagnóstico); R6 (baseline do forward declarada se houver atraso modelado); R7 (rótulo no relatório de B6b; reavaliação em modo-corretora, não modo-divergência). |
| A5.5 | Correção do valor de `M_total` / limiar da Demonstração 4 da V2.1 | §5.4 | Com `C_payout` exato 3,27 pp: `M_total = 14,22 pp`, limiar **69,78%** (a V2.1 registra 69,81% com 3,30 arredondado — diferença de 0,03 pp, DV-A2). |
| A5.6 | Escopo do estresse: recalculado em B6b, não herdado de B3 | §5.4, C1 | O valor de B3 é diagnóstico e alerta precoce, nunca termo de `M_total`. |
| A5.7 | Justificativa da decisão reescrita (C2) | §5.4, C2 | Não escrever que a leitura realizada "seria dupla contagem". Justificativa correta: estresse prospectivo distinto; mensurável sem sobreposição com `C_div^medido`; torna C-OP4 mais exigente pelo valor integral do estresse. |

### 8.6 Correções a números e leituras da V2.1 (sem alteração de especificação)

| # | Correção | Origem |
|---|---|---|
| A6.1 | "15,4 anos" → intervalo **1,3–4,8 anos** (EV=+4,4%, 5/dia, poder 80%) | §3 |
| A6.2 | "SEM PODER quase sempre" (estrutural) → veredito de 12 meses por padrão e por EV | §3.5 |
| A6.3 | Distância BB dia 0,908 vs 0,855: **1,89 EP combinados**, não ~4 | §4.7 |
| A6.4 | `M_total` 14,25 pp / limiar 69,81% → **14,22 pp / 69,78%** (C_payout exato) | §5.4 |
| A6.5 | Cobertura verdadeira do BB dia em S0: **0,890** (R=2.000), não 0,908 (R=500 com sorte a favor) | §4.7 |

---

## 9. Questões que continuam sem resposta

1. **Qual é o divisor do candidato real?** Volatilidade clustering, divergência de corretora, microestrutura e seleção de sinais não foram modelados; o divisor real pode exceder 3,47 — e, em princípio, 10,99 (§6.1, §6.3). Sem medição no padrão do candidato, nenhum prazo desta V2.2 é aplicável a ele.
2. **Qual é a Cov(p,q) real, e a distribuição real de payout e empates por operação?** O κ=±0,6 e e=2%/5% são hipóteses; a covariância real pode ser maior, menor ou de outro sinal — e o n_eff move-se com ela (§6.2.3, §6.3.4).
3. **Qual é a curva `C_lat(δ)` — quanto do edge morre com cada atraso?** O estresse `t+1` não estima o custo realizado, nem o limita (§6.5 L1). Só se mede registrando `λ_i` por decisão e estimando `C_lat^real` (com `P2^0`) por faixa de `λ`.
4. **O estresse `t+1` deve ser exigido por expiração ou só na principal (15 min)?** A 5 min, o atraso de 1 vela é 20% do horizonte e vira 20,48% dos desfechos sob o nulo (§6.5 L7). Pergunta aberta para o Atlas.
5. **Como tratar o IC largo do estresse a 5 trades/dia?** Aceitar SEM PODER quando o IC for largo demais; exigir frequência maior; ou usar a estimativa pontual com regra explícita e declarar a perda de cobertura (§6.5 L3). Nenhuma das três pode ser escolhida em silêncio.
6. **O regime longo de taxa de sinais quebra (c')?** O stress executado (S-N4) foi de regimes de *preço* de 5 dias; o stress de regime de *taxa de sinais* de vários dias continua por executar — é o cenário onde (c) pode de facto falhar e (b) não (§4.8, D3c).
7. **(b) e (c') são equivalentes em células reais de desenvolvimento?** Item (iv) da V2.1 §3.7, fora do escopo documental desta V2.2; exige dados de desenvolvimento e tolerância pré-registada (§4.8).
8. **O BB dia (e o BB mensal) cumprem os critérios no estudo completo?** S0/S3 a R=2.000 passam; S4/S7 (em S7, na V2.1, nenhum método passou — melhor cobertura 0,694) e o BB mensal continuam por executar (§4.8).
9. **Por que o piloto da V2 obteve BB dia 0,855?** Nenhuma hipótese de implementação testada explica; o código do piloto original não existe no repositório. Ruído Monte Carlo (R=200) é compatível (p=0,136), mas não conclusivo (§4.7). Sem o código, a pergunta não pode ser fechada.
10. **Poder 90% ou 80%? Unilateral ou bicaudal?** Convenções mantidas (80%, unilateral) por continuidade com a V2.1; poder 90% custa +38% de n, bicaudal +27%, os dois juntos +76% — o intervalo de +4,4% passaria a 2,4–8,5 anos (§6.3.6). Decisão do Atlas.
11. **Qual das quatro vias da V2.1 §9/Q6?** Aceitar o veredito / aumentar frequência / exigir vantagem maior / mudar o critério — com os preços corrigidos (§3.5). Decisão de escopo de Kauã/Atlas.
12. **O que acontece com divisores e poder fora do modelo gaussiano?** Saltos, caudas pesadas, GARCH, sazonalidade intradiária e microestrutura não foram modelados em nenhum dos cinco estudos (§6.1.1, §6.3.2).

---

## 10. Divergências registradas entre rascunhos

Verificação feita pelo montador sobre os números que se cruzam. Divergência aqui significa: dois rascunhos (ou um rascunho e a V2.1) que afirmam números ou leituras diferentes sobre o mesmo objeto. Onde há apenas diferença de objeto (ex.: divisor por espaçamento contínuo vs por padrão), isso é registrado como confronto reconciliado, não como divergência.

### DV-1 — Tabela B do Especialista 4 (IC do estresse) usa o n_eff da V2.1, já revisto pelos Especialistas 1 e 2 — DIVERGÊNCIA DE BASE, RECONCILIADA PELO MONTADOR

A tabela B do sec5 (§5.8(c)) usa `n_efetivo = 166` (12 meses a 5/dia, V2.1 §2.4, divisor 10,99) e 2.551. Com os divisores revisados do §1, o n_eff de 12 meses a 5/dia é **526–1.899**, não 166. O próprio Especialista 4 antecipou isso (L6: "Se o estudo V2.2 de amostra/poder revisar esses números, a tabela B deve ser refeita"). **Refeita pelo montador (analítico, derivado da tabela B: SE pareada ∝ 1/√n_eff; SE(166)=2,6524 pp para C_lat pontual 1 pp):**

| Padrão (5/dia) | n_eff em 12 meses | SE do estresse | Limite superior 95% p/ C_lat pontual = 1 pp | Limiar C-OP4 correspondente |
|---|---|---:|---:|---:|
| (a) espaçadas | 1.899 | 0,78 pp | **2,29 pp** | 71,07% |
| (d) regimes trend-foll. | 919 | 1,13 pp | 2,85 pp | 71,63% |
| (c2) rajadas 1 min | 526 | 1,49 pp | **3,45 pp** | 72,23% |
| V2.1 (d=10,99, tabela B original) | 166 | 2,65 pp | **5,36 pp** | 74,14% |

**Conclusão:** o limite superior do termo de estresse a 5/dia passa a **2,29–3,45 pp** (em vez de 5,36 pp). A conclusão qualitativa do Especialista 4 mantém-se — o ruído de medição continua a dominar o termo a 5/dia (um estresse pontual de 1 pp entra como 2,3–3,5 pp) — mas o número 5,36 pp é o do divisor 10,99, não o do padrão do candidato. A decisão pendente L3 (§6.5) mantém-se, com os números corrigidos.

### DV-2 — Divisores do Especialista 2 (§2.9) vs medidos pelo Especialista 1 (§1.4) — CONFRONTO REGISTRADO, SEM DIVERGÊNCIA NUMÉRICA

Os divisores do Especialista 2 são por **espaçamento contínuo** (2,36 a 5 min; 5,59 a 2 min — analíticos, derivados da fórmula de correlação); os do Especialista 1 são por **padrão de operação a 5 trades/dia** (empíricos). Não são o mesmo objeto. Onde se sobrepõem, confirmam-se: (a)/(b)/(d2) ≈ 1,00 ↔ d=1,00 (≥15 min); (c)/(c2) 3,30/3,47 entre 2,36 e 5,59. A coincidência (e) 2,47 ≈ 2,36 (5 min) é **coincidência numérica, mecanismos diferentes** (drift dia/semana vs sobreposição) — registrada como tal pelos dois especialistas. **O que prevalece:** espaçamento contínuo → tabela do §2.9; padrão de ~5/dia → tabela do §1.4; candidato real → medição no seu padrão.

### DV-3 — Intervalo de anos do Especialista 5 (§3.6) vs §5 do Especialista 1 — CONCORDAM (diferença só de arredondamento e de n)

Especialista 1 (§1.4): 490–1.770 dias (1,3–4,8 anos) com n exato 2.551 e divisores 0,961/3,470. Especialista 5 (§3.6): 1,34–4,85 anos com n exato 2.551; 1,34–4,84 anos com n analítico 2.544. Verificado pelo montador: 2.551×0,961/1.825 = 1,343 ano; 2.551×3,470/1.825 = 4,850 anos; 2.544×0,961/1.825 = 1,340; 2.544×3,470/1.825 = 4,837. **Sem divergência.**

### DV-4 — "15,3 anos" (Especialista 2, §2.9) vs "15,36 anos" (Especialista 5, §3.2) vs "15,4 anos" (V2.1) — CONCORDAM (diferença de n analítico vs exato)

2.544×10,99/(5×365) = 15,32 anos (Especialista 2: "15,3"); 2.551×10,99/(5×365) = 15,36 anos (Especialista 5; V2.1 arredonda para 15,4). Diferença < 0,3%, irrelevante para qualquer conclusão. **Sem divergência.**

### DV-5 — Especialista 4 contesta a justificativa da decisão do Atlas (não a decisão) — CONTESTAÇÃO COM DEMONSTRAÇÃO

A decisão do Atlas (C-OP4 usará C_lat exclusivamente como estresse t+1) foi **confirmada como coerente** (§5.3.4, §5.3.6). O que o Especialista 4 contesta, com demonstração algébrica completa (§5.3.3, teorema da tradução), é a **justificativa** "evitar dupla contagem": a leitura realizada também seria coerente — os termos realizados cancelam exatamente em C-OP4 (`p_op > p*(q_p10) + 2 pp`). A armadilha real de dupla contagem é outra (§5.3.5): `C_div^medido` já absorve a latência realizada, de modo que somar um `C_lat^real` medido separadamente a ele contaria a latência duas vezes — e a decisão do Atlas evita elegantemente essa armadilha, porque o estresse é medido em modo-referência, sem preços de corretora. **Nenhuma recomendação do Atlas foi contestada; a justificativa foi corrigida (C2, §5.4) e dois pontos foram fixados (C1 escopo, C3 heterogeneidade).**

### DV-6 — (b) "FALHA" em S-N4 vs (c') "PASSA" — ARTEFACTO DE FIO DE NAVALHA, NÃO DIVERGÊNCIA DE MÉTODO

Especialista 3 (§4.4): (b) em S-N4 tem k=26 contra k_max=25 (limite superior 0,0751 vs teto 0,0750); (c') tem k=25 e passa. A comparação pareada (§4.5) mostra diferença +0,002 com IC 95% [−0,007; +0,011] e McNemar p=1,000 — **indistinguíveis**. O gate a R_ds=500 reprova um método bom (FP verdadeira 5%) em 45% dos estudos (§4.8). **Leitura correta: não há evidência contra (b) em S-N4; há falta de potência do gate.** Repetir com R_ds=2.000 (D3b).

### DV-7 — Cobertura S0: 0,908 (V2.1, R=500) vs 0,890 (V2.2, R=2.000) — RESOLVIDA COMO RUÍDO DE AMOSTRA

O 0,908 era um R=500 com sorte a favor (+1,8 pp); a estimativa apertada é 0,890 (IC 95% [0,876; 0,903]). A divergência com o piloto da V2 (0,855) passa de 5,3 pp para 3,5 pp e deixa de ser significativa a 5% (p=0,136), mas **não foi explicada** por nenhuma hipótese de implementação (§4.7). O número 0,855 continua sem poder ser citado.

### DV-8 — M_total / limiar da Demonstração 4: 14,25 pp / 69,81% (V2.1) vs 14,22 pp / 69,78% (V2.2) — DIFERENÇA DE ARREDONDAMENTO

C_payout exato = 58,8235% − 55,5556% = 3,26797 pp (verificado pelo montador, Apêndice). A V2.1 arredondou para 3,30 pp; a V2.2 usa 3,27 pp. M_total: 14,25 → 14,22 pp; limiar: 69,81% → 69,78%. Diferença de 0,03 pp, sem consequência decisória. (Nota do montador: com o valor exato sem arredondamento intermédio, o limiar é 69,7736% → 69,77%; a V2.2 arredonda C_payout para 3,27 primeiro e obtém 69,7756% → 69,78%. Diferença residual de 0,004 pp, irrelevante.)

### DV-9 — n80 da âncora: 2.544 (Especialista 2) vs 2.543,1 (montador) — SEM DIVERGÊNCIA

O montador recalculou independentemente a aproximação normal (Apêndice): 2.543,1 — diferença de 0,9 trade (0,04%) face aos 2.544 do rascunho, atribuível ao crítico t vs z. O valor exato (binomial) é 2.551 nos dois cálculos. **Sem divergência.**

### DV-10 — Leitura da V2.1 §4.3.2 sobre a divergência de cobertura — CORRIGIDA

A V2.1 descreveu 5,3 pp como "~4 erros padrão". O correto é o EP combinado: 1,89 EP (§4.7). A divergência era menos decisiva do que a V2.1 afirmou. Registrado como correção (A4.4, §8.4), não como divergência entre rascunhos da V2.2.

---

## Apêndice — Verificação do montador (o que foi verificado e como)

### V-1. Reexecução de todos os scripts V2.2 a partir dos arquivos entregues

Método: cópias dos 6 scripts em `/tmp/v22recheck2/docs/v2.2/scripts/` (originais intactos), executados com o venv do repositório (`~/workspace/orion/.venv/bin/python`, Python 3.12.3, numpy 2.5.5), seed mestra 7. Saídas comparadas com `cmp` (byte a byte) contra `docs/v2.2/results/`. `calc_anos_v22.py` lê como entrada os CSVs entregues (`sim_poder_ev_nefetivo.csv`, `sim_poder_ev_por_pcond.csv`, `sim_amostra_cenarios_resumo.csv`) — cópias deles foram colocadas no diretório de resultados da réplica, como o script exige; `calc_lat_stress.py` foi executado a partir de uma raiz de repositório simulada (`/tmp/v22recheck2/repo`), porque escreve por caminho relativo.

| Script | Tempo (entrega / reexecução) | CSVs | Resultado |
|---|---|---|---|
| `sim_amostra_cenarios.py` | 56,8 s / 37,2 s | `sim_amostra_cenarios_resumo.csv`, `sim_amostra_cenarios_correlograma.csv`, `sim_amostra_cenarios_referencia.csv` | resumo e correlograma **byte-idênticos**; referencia com diferença só de arredondamento de ponto flutuante — ver V-1a |
| `sim_poder_ev.py` | 104,6 s / 88,8 s | 7 CSVs `sim_poder_ev_*.csv` | **todos byte-idênticos** |
| `sim_cobertura_ampliado.py` | 92,2 s / 85,7 s | `sim_cobertura_ampliado.csv`, `sim_cobertura_ampliado_detalhe.csv`, `sim_cobertura_ampliado_analitico.csv` | **todos byte-idênticos** |
| `sim_r1_ampliado.py` | 1.137,1 s / 1.659,9 s | `sim_r1_ampliado.csv`, `sim_r1_ampliado_pvalues.csv`, `sim_r1_ampliado_pareado.csv` | **todos byte-idênticos** |
| `calc_anos_v22.py` | — / < 1 s | `calc_anos_cenarios.csv` | **byte-idêntico** |
| `calc_lat_stress.py` | — / < 1 s | `calc_lat_stress.csv` | **byte-idêntico** |

**Total: 17 dos 18 CSVs da V2.2 saíram byte-idênticos na reexecução do montador.**

**V-1a. A única diferença: `sim_amostra_cenarios_referencia.csv`.** Na segunda cadeia de reexecução, este CSV diferiu da versão entregue **apenas nos últimos 1–2 dígitos significativos da coluna empírica** (diferença absoluta máxima 7,1×10⁻¹⁵; coluna analítica idêntica; todos os valores impressos no log a 4 casas decimais idênticos: lag-1 0,7663, lag-2 0,6674, lag-14 0,0418, lag-15 −0,0006, lag-30 0,0011, p_cond 0,4994). Causa: ordem de redução de ponto flutuante do numpy (soma paralela), que varia com o threading da máquina — não é diferença de método, seed ou dados. Na primeira cadeia de reexecução (antes do reinício do runtime, §V-6), este mesmo CSV saiu **byte-idêntico**. Nenhum número citado neste relatório (todos a 4 casas decimais ou menos) é afetado.

**V-1b. Incidente de execução.** A primeira cadeia de reexecução foi interrompida por um reinício do runtime durante o `sim_r1_ampliado.py` (após ~15 min dos ~19 min do script), que apagou `/tmp` com os arquivos regenerados. Os resultados observados antes da interrupção (13 CSVs byte-idênticos: amostra, poder e cobertura) foram registrados e mantidos como observação; a cadeia foi refeita integralmente após o reinício (`/tmp/v22recheck2`), incluindo a reexecução dos três scripts rápidos, e é essa segunda cadeia que consta na tabela acima. Os tempos da segunda cadeia são maiores (R1: 1.659,9 s vs 1.137,1 s) por contenção de CPU na VM partilhada.

### V-2. Recálculo independente das fórmulas analíticas citadas

Recalculado pelo montador em Python (stdlib, log-espaço para o binomial exato), independentemente dos scripts dos especialistas:

| Fórmula / número | Esperado (rascunhos / V2.1) | Recalculado pelo montador | Status |
|---|---|---|---|
| Empate: `p_cond* = 1/(1+q)` (q=0,80) | 55,56% | 55,5556% | ✓ |
| Empate: `p_all* = (1−e)/(1+q)` (q=0,80, e=5%) | 52,78% | 52,7778% | ✓ |
| T-06 EV (p_cond=54%, e=5%, q=0,80) | −2,66%/trade | 0,95×(0,54×1,8−1) = −0,0266 | ✓ |
| Tabela de payout (breakeven) | 70%→58,8%; 80%→55,6%; 85%→54,1%; 90%→52,6%; 95%→51,3%; 60%→62,5%; 75%→57,1% | 58,82%; 55,56%; 54,05%; 52,63%; 51,28%; 62,50%; 57,14% | ✓ (arredondamentos a 1 casa) |
| Wilson 0,60, n=1.000 | [56,93; 62,99] | [56,93; 62,99] | ✓ |
| Wilson 0,60, n_eff=91 | [49,73; 69,46] | [49,73; 69,46] | ✓ |
| lag-1 (2/π)·arcsin(14/15) | 0,7662 | 0,76623 | ✓ |
| Σρ (lags 1–14) e fator R0 | 4,9955 / 10,9911 | 4,9955 / 10,9911 | ✓ |
| Binomial exato: n=2.551, p0=55,56%, p1=58% | poder 0,8012 | 0,8012 (k=1.459) | ✓ |
| Binomial exato: n=2.543 / n=2.555 | 0,7943 / 0,7933 | 0,7943 / 0,7933 | ✓ |
| Aproximação normal n80 (EV=+4,4%) | 2.544 | 2.543,1 | ✓ (dif. 0,9 trade, 0,04%) |
| 15,4 anos (2.551×10,99/1.825) | 15,36 anos | 15,3619 anos | ✓ |
| 15,4 anos com n analítico 2.544 | 15,32 anos | 15,3198 anos | ✓ |
| Intervalo revisado (2.551×d/1.825) | 1,34–4,85 anos (d=0,961–3,470) | 1,3433–4,8504 anos | ✓ |
| EV* em que 15,4 anos são exatos (d=1 / 1,99 / 2,47 / 3,47 / 10,99 / 15) | 1,32% / 1,87% / 2,08% / 2,47% / 4,39% / 5,13% | 1,32% / 1,87% / 2,08% / 2,47% / 4,39% / 5,13% | ✓ |
| P(flip) t+1, D=15 / 5 s, D=15 | 11,69% / 3,36% | 11,6886% / 3,3568% | ✓ |
| P(flip) t+1, D=5 / D=10 | 20,48% / 14,36% | 20,4833% / 14,3566% | ✓ |
| C_payout = p*(70%) − p*(80%) | 3,27 pp | 3,26797 pp | ✓ |
| M_total / limiar (Demo 4, C_payout exato) | 14,22 pp / 69,78% | 14,2180 pp / 69,7736% (69,78% com C_payout arredondado a 3,27 primeiro) | ✓ (dif. residual 0,004 pp, ver DV-8) |
| Fator poder 90% / bicaudal | 1,385 / 1,270 | 1,3852 / (1,27 reportado) | ✓ |
| SE pareada do estresse (tabela B, n_eff=166) | 2,6524 pp | 0,3419/√166 = 0,02654 → 2,65 pp | ✓ |
| Limite superior estresse 1 pp, n_eff=1.899 / 526 (DV-1) | 2,29 / 3,45 pp (montador) | 1+1,6449×2,6524×√(166/n) | ✓ (analítico, derivado da tabela B) |

### V-3. Números herdados da V2.1 reutilizados neste relatório, conferidos contra a V2.1 e os CSVs

- **15,4 anos:** V2.1 §2.4(B) — recomputado: 15,36 anos (n exato) / 15,32 anos (n analítico). ✓
- **2.551:** V2.1 §2.4(B) — binomial exato reexecutado pelo Especialista 2 e recalculado pelo montador: poder 0,8012. ✓
- **10,99:** V2.1 §2.1 — reproduzido pelo Especialista 1 (R0) até a 4ª casa decimal e recalculado pelo montador (Σρ=4,9955, F=10,9911). ✓
- **FP do R1 (V2.1, R_ds=100):** uniforme 0,13–0,17 no nulo puro; circular 0,05; blocos 0,04 — confirmada e alargada pelo estudo ampliado (§4.4). ✓
- **Cobertura BB dia (V2.1):** S0 0,908 / S3 0,888 a R=500 — reproduzidos exatamente pela variante `base_percentil` do estudo ampliado (§4.7). ✓
- **C_div = 7,95 pp, C_payout = 3,27 pp, M_total = 14,22 pp, limiar 69,78%:** verificados no script `calc_lat_stress.py` (tabela D) e recalculados pelo montador (V-2). ✓
- **HEAD 104bc33:** confirmado por `git rev-parse HEAD` (104bc33abd17a723663e1dcb663dacd09fc47271). Os documentos V2/V2.1 e `docs/v2.1/`, `docs/v2.2/` constam como não rastreados (`??`) — nenhum commit foi feito nesta missão. ✓

### V-4. Nenhum método declarado aprovado sem cumprir os critérios; B0 segue NÃO AUTORIZADA

Verificado pelo montador em todo o relatório: (i) o R1 (b)/(c') passa em 9 das 10 células a R_ds=500, mas a §4.8 declara explicitamente que nenhum método é aprovado — faltam R_ds=2.000, o stress de regime de taxa de sinais e a equivalência em células reais; (ii) o BB dia cumpre os critérios reformulados em S0/S3 a R=2.000, mas a §4.7 declara explicitamente que isto não é aprovação — falta o estudo completo (9 cenários, 12 meses, S4/S7, BB mensal); (iii) o teste de EV é método decisório de C-OP3 por especificação da V2/V2.1, não por aprovação nova desta V2.2; (iv) todas as decisões das §7–§8 estão marcadas como RECOMENDADAS/PROPOSTAS, não aprovadas; (v) a B0 é declarada NÃO AUTORIZADA na capa (§0.3), nas §7–§8 e neste apêndice. Nenhuma frase deste relatório autoriza implementação, operação real, acesso ao holdout ou alteração de critério de produção.

### V-5. Re-verificação da V2.1 pelo montador (além do Especialista 3)

O montador reexecutou os dois scripts da V2.1 a partir de cópias próprias em `/tmp/v21recheck` (venv do repositório): `sim_r1_nulos.py` (63,6 s) e `sim_cobertura_piloto.py` (40,3 s). Resultado: os 4 CSVs saíram **byte-idênticos** aos de `docs/v2.1/results/` (`sim_r1_nulos.csv`, `sim_r1_nulos_detalhe.csv`, `sim_cobertura_piloto.csv`, `sim_cobertura_piloto_detalhe.csv`). A afirmação do Especialista 3 na §4.2 está, portanto, confirmada por reexecução independente do montador.

### V-6. O que o montador NÃO verificou

- Os rascunhos dos especialistas não foram re-derivados do zero: as simulações foram reexecutadas (V-1) e as fórmulas analíticas recalculadas (V-2), mas as escolhas de desenho (cenários, magnitudes de drift, distribuições hipotéticas de payout/empates, limiares) são dos especialistas e foram aceitas como declaradas, com as limitações registradas na §6.
- A equivalência (b) vs (c') em células reais (item iv da V2.1 §3.7) e o estudo completo de cobertura (9 cenários, 12 meses) não existem — não há o que verificar.
- O código do piloto original da V2 (cobertura 0,855) não existe no repositório — a hipótese de implementação para a divergência de cobertura não pode ser fechada (§4.7, §9 item 9).

---

### Mapa de scripts, logs e CSVs (seeds e comandos de reprodução)

Ambiente comum: Python 3.12.3, numpy 2.5.5, `~/workspace/orion/.venv/bin/python`, seed mestra **7**, HEAD 104bc33. Todos os comandos a partir de `~/workspace/orion`, salvo indicação.

| # | Script | Log (entregue) | CSVs (entregues, em `docs/v2.2/results/`) | Comando de reprodução |
|---|---|---|---|---|
| 1 | `docs/v2.2/scripts/sim_amostra_cenarios.py` (434 linhas; seeds por cenário derivadas da mestra 7 via `SeedSequence(7).spawn(8)` — valores no log) | `docs/v2.2/logs/sim_amostra_cenarios.log` | `sim_amostra_cenarios_resumo.csv` (9 linhas: 1 por cenário, com divisores, SEs e calendário); `sim_amostra_cenarios_correlograma.csv` (ρ_k, lags 1–200, por cenário); `sim_amostra_cenarios_referencia.csv` (R0, lags 1–30) | `~/workspace/orion/.venv/bin/python docs/v2.2/scripts/sim_amostra_cenarios.py > docs/v2.2/logs/sim_amostra_cenarios.log 2>&1` |
| 2 | `docs/v2.2/scripts/sim_poder_ev.py` (507 linhas; quantil t implementado sem scipy) | `docs/v2.2/logs/sim_poder_ev.log` | `sim_poder_ev_divisores.csv` (5 linhas); `sim_poder_ev_nefetivo.csv` (60 linhas); `sim_poder_ev_por_pcond.csv` (60 linhas); `sim_poder_ev_poder.csv` (45 linhas); `sim_poder_ev_didatico_binomial.csv` (4 linhas); `sim_poder_ev_mc.csv` (16 linhas); `sim_poder_ev_calendario.csv` (96 linhas) | `~/workspace/orion/.venv/bin/python docs/v2.2/scripts/sim_poder_ev.py` |
| 3 | `docs/v2.2/scripts/calc_anos_v22.py` (147 linhas; cálculo analítico sobre CSVs executados; nenhum sorteio; seed mestra 7 registada por convenção) | `docs/v2.2/logs/calc_anos_v22.log` | `calc_anos_cenarios.csv` (90 linhas: 5 EVs × 6 divisores × 3 frequências) | `~/workspace/orion/.venv/bin/python docs/v2.2/scripts/calc_anos_v22.py > docs/v2.2/logs/calc_anos_v22.log 2>&1` |
| 4 | `docs/v2.2/scripts/sim_r1_ampliado.py` (562 linhas; R_ds=500, N_rep=1.000; seeds `7 + 1.000·s + d`) | `docs/v2.2/logs/sim_r1_ampliado.log` | `sim_r1_ampliado.csv` (30 linhas: 5 cenários × 6 métodos); `sim_r1_ampliado_pvalues.csv` (p-valores por dataset); `sim_r1_ampliado_pareado.csv` (5 linhas) | `~/workspace/orion/.venv/bin/python docs/v2.2/scripts/sim_r1_ampliado.py > docs/v2.2/logs/sim_r1_ampliado.log 2>&1` |
| 5 | `docs/v2.2/scripts/sim_cobertura_ampliado.py` (355 linhas; R=2.000, seeds {7, 8, 11, 13, 21}) | `docs/v2.2/logs/sim_cobertura_ampliado.log` | `sim_cobertura_ampliado.csv` (28 linhas); `sim_cobertura_ampliado_detalhe.csv` (36.000 linhas); `sim_cobertura_ampliado_analitico.csv` | `~/workspace/orion/.venv/bin/python docs/v2.2/scripts/sim_cobertura_ampliado.py > docs/v2.2/logs/sim_cobertura_ampliado.log 2>&1` |
| 6 | `docs/v2.2/scripts/calc_lat_stress.py` (116 linhas; somente stdlib; sem seeds — cálculo determinístico; sem dados reais; sem holdout) | `docs/v2.2/logs/calc_lat_stress.log` | `calc_lat_stress.csv` (tabelas A, B, C, D) | `python3 docs/v2.2/scripts/calc_lat_stress.py` (a partir da raiz do repositório) |
| — | (re-verificação V2.1, Especialista 3 + montador) | `docs/v2.2/logs/recheck_v21_sim_r1_nulos.log`, `recheck_v21_sim_cobertura_piloto.log` | `docs/v2.1/results/sim_r1_nulos.csv`, `sim_r1_nulos_detalhe.csv`, `sim_cobertura_piloto.csv`, `sim_cobertura_piloto_detalhe.csv` | cópias em /tmp dos scripts `docs/v2.1/scripts/sim_r1_nulos.py` e `sim_cobertura_piloto.py`, venv do repositório |

**Rascunhos dos especialistas (fonte deste relatório):** `docs/v2.2/drafts/sec1_amostra.md` (424 linhas), `sec2_poder.md` (565 linhas), `sec3_anos.md` (391 linhas), `sec4_r1.md` (501 linhas), `sec5_cop.md` (605 linhas).

**Documentos-base:** `docs/PROPOSTA_ORION_OPCOES_BINARIAS_V2.md` (V2), `docs/PROPOSTA_ORION_OPCOES_BINARIAS_V2.1.md` (V2.1, 965 linhas).

---

*Fim da V2.2. Rascunho não commitado; HEAD 104bc33; B0 NÃO AUTORIZADA. Próximo passo: revisão do Atlas (via Kauã).*
