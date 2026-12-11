# ORION — Pré-registro consolidado da Fase 5 (V3)

**Status: PRÉ-REGISTRO V3, documento vigente, desenho congelado.
Este documento não autoriza acesso a corretora, dinheiro real ou
ordens.** A Etapa B (forward paper) foi autorizada explicitamente
pelo proprietário (Kauã) em 11/12/2026 às 11:59
("inicie a etapa b junto com as outras eu autorizo"), após o
registro desta versão e a confirmação de prontidão — a mudança de
governança vale antes da execução afetada.

**Versões anteriores preservadas:** `docs/FASE5_PRE_REGISTRO.md`
(V1, commits `05a2284` + emenda `a53d289`) e
`docs/FASE5_PRE_REGISTRO_V2.md` (V2, commit `b72293d`) permanecem
intactas como registro histórico. Esta V3 as substitui como
documento vigente e é autossuficiente. Em divergência entre
versões, vale a V3.

**Base:** diretriz técnica oficial de execução integral da Fase 5
(Atlas/Kauã, 11/12/2026), plano `docs/FASE5_PLANO_EXECUCAO.md`
(`d011499`), análise `docs/FASE5_ANALISE_EV_OPERACIONAL.md`
(`c844420`), Etapa A executada e auditada
(`docs/FASE5_ETAPA_A_RESULTADO.md`, `6dbdcaa`;
`docs/FASE5_ETAPA_A_FECHAMENTO_E_PRONTIDAO_B.md`, `a8835cf`) e
validação operacional da Etapa B
(`docs/FASE5_ETAPA_B_VALIDACAO_OPERACIONAL.md`, `b8c5d06`).
Branch `fase4-motor-binario`. As Fases 3 e 4 não são reabertas.

> Pergunta da fase: o ORION já aprendeu a dizer quando não operar;
> agora é preciso descobrir, com evidências prospectivas, se ele
> também consegue identificar quando existe uma oportunidade
> verdadeira **no mercado de referência**.

> **Limitação obrigatória:** a validação usa exclusivamente dados
> de referência da Coinbase e cenários hipotéticos de payout.
> Resultados obtidos com Coinbase **não comprovam rentabilidade
> nem execução real na Olymp Trade ou em qualquer outra
> corretora**. Payout hipotético nunca é apresentado como payout
> observado. O veredito final é restrito ao mercado de referência,
> à estratégia/ativo/expiração/período avaliados, e não autoriza
> dinheiro real.

> **Cláusula de congelamento:** registrada esta versão, o desenho
> da Fase 5 fica congelado. Não haverá nova sequência de revisões
> secundárias; o desenho só é reaberto diante de defeito material
> comprovado, com decisão registrada e nova versão do pré-registro
> antes de qualquer execução afetada. Esta V3 vale antes de
> qualquer execução afetada pela mudança nela registrada: a Etapa
> B ainda não foi iniciada e nenhum dado prospectivo foi coletado.

## 0. Mudança de governança registrada nesta versão

A diretriz oficial de 11/12/2026 **retira a Olymp Trade como
dependência da Fase 5**:

1. A **Etapa C é removida** como etapa e como dependência
   operacional. Não haverá observação manual em demo, reconhecimento
   C0 nem coleta de qualquer dado da plataforma.
2. **Proibidos nesta fase:** OCR, captura de tela, automação de
   navegador, API não autorizada, engenharia reversa, leitura
   automatizada de conta logada e armazenamento de dados da Olymp
   Trade ou de qualquer corretora.
3. Não se espera autorização de corretora para continuar a
   validação independente. A solicitação de esclarecimento prevista
   na V2 (Anexo A da V2) deixa de ser requisito da fase; enviá-la ou
   não é decisão do Kauã fora deste desenho, sem efeito sobre ele.
4. A validação usa **exclusivamente** dados de referência Coinbase
   ETH-USD M1 e parâmetros hipotéticos de pagamento previamente
   documentados neste documento (§5).
5. Consequência estatística, sem flexibilizar rigor: o critério
   operacional C-OP3 da V2, que dependia de divergência e payout
   **medidos** em demo, deixa de ser aplicável. Nenhum substituto
   por margem presumida pode declarar oportunidade operacional. O
   critério confirmatório passa a ser o de **referência** já
   congelado na V2 (§7), complementado pelos critérios de
   calibração, robustez e qualidade também já congelados (§9), e
   as sensibilidades a payout/custos/latência/divergência passam a
   ser **cenários hipotéticos pré-declarados** (§5), nunca
   medições, nunca vetos escolhidos depois dos dados e nunca
   cenário favorável selecionado para declarar sucesso.
6. Hipótese, estratégia, parâmetros, alfa, alvo de n_eff, marcos,
   fronteiras, futilidade, teto de calendário, hash de
   congelamento, ledger e limites permanentes **não mudam**.

Qualquer coleta futura de dados de corretora, em qualquer forma,
exige novo pré-registro e autorização separada. Não pode ser
acrescentada a esta fase depois de ver o resultado do forward.

## 1. Hipótese, unidade confirmatória e família

### 1.1 Hipótese primária

> **H1:** a estratégia `mean_reversion_bollinger_rsi` da Fase 4,
> aplicada a ETH com referência Coinbase ETH-USD M1 e expiração de
> 15 minutos, tem valor esperado positivo por operação em preço de
> referência, no cenário primário de payout hipotético 0,80 com
> empate devolvendo o stake.

- **H0:** EV de referência ≤ 0 no cenário primário.
- Família confirmatória: **um único teste primário** — o teste
  sequencial de eficácia em referência da Etapa B (§7), avaliado
  uma única vez na Etapa D junto aos critérios do §9. Nenhuma
  outra célula pode ser promovida dentro da Fase 5.
- BTC, expirações de 5/10 min, regimes, horários, baselines e
  sensibilidades são secundários descritivos. Todo valor-p
  calculado na fase entra no ledger (§8.4), inclusive exploratório.
- Significância de teste de alinhamento temporal (R1) **não** é
  evidência de vantagem econômica e nunca é critério de validação.

### 1.2 Estratégia e parâmetros exatos

Classe `MeanReversionBollingerRsi`, família `reversao`, parâmetros:

| Parâmetro | Valor congelado |
|---|---:|
| Bollinger: período | 20 candles M1 |
| Bollinger: desvios-padrão | 2,0 |
| RSI de Wilder: período | 14 |
| RSI: limiar inferior | 30,0 |
| RSI: limiar superior | 70,0 |
| Janela trailing entregue à estratégia | 300 candles M1 fechados |
| Grade de decisão | 5 min, alinhada a múltiplos de 300 s desde a epoch UTC |
| Decisão | no fechamento do candle `t`, usando somente dados ≤ `t` |
| Entrada de referência | open do candle `t+1` |
| Expiração | 15 min após `entry_ts`; preço de referência = close do candle M1 que termina em `entry_ts + 900 s` |

Regra de sinal, sem alteração: CALL se o close de `t` estiver
abaixo da banda inferior e RSI < 30; PUT se estiver acima da
banda superior e RSI > 70; caso contrário, sem sinal primário.
Empate de referência é categoria própria e, no cenário primário,
devolve o stake (EV 0 na operação); empate=perda é sensibilidade
obrigatória.

### 1.3 O que conta como sinal primário

A unidade confirmatória é o **sinal primário elegível**: direção
CALL/PUT emitida pela estratégia na grade de 5 min, com qualidade
de dados aprovada e com candle de entrada e de expiração
existentes e contíguos para rotulagem. Bloqueios posteriores do
motor (probabilidade, gate de EV, contexto ou risco) são
registrados, mas não retiram o sinal da amostra confirmatória — a
hipótese é sobre a estratégia, e filtrar a amostra pelo gate
depois de ver o desenho mudaria a hipótese. O subconjunto em que
o motor emite CALL/PUT é secundário descritivo. Decisões do motor
CALL/PUT/AGUARDAR são todas registradas (§6.2).

### 1.4 Estimador de probabilidade

`ProbabilityEstimator(min_n_eff=30, overlap_divisor=1.11, z=1.96)`,
shrinkage Beta(1,1), sem pooling entre direções para liberar gate.
Treino somente com outcomes primários anteriores ao forward:
janela da Etapa A e os 45 dias da Fase 4, nessa ordem temporal,
com período declarado. Recalibrar durante o forward é proibido;
calibração é medida no forward (§9), não ajustada nele.

## 2. Independência da Etapa A em relação ao holdout

Resumo do registro da V2 (§2), sem reabrir: somente com metadados
já publicados, o holdout cobre dez/2025–dez/2026; a janela
originalmente proposta se sobrepunha a ele e foi retirada. A
Etapa A executada usou janela inteiramente anterior ao holdout,
com margem de segurança: **[2023-11-05, 2025-11-05) UTC**, mais
300 candles M1 de aquecimento imediatamente anteriores. O holdout
protegido não foi aberto, consultado nem usado em nenhuma etapa
desta fase, e continua proibido.

## 3. Etapas da fase

### 3.1 Etapa A — triagem histórica (concluída)

Executada com autorização separada do Kauã em 11/12/2026 e
fechada com auditoria pontual do portão. Resultado preservado,
sem reexecução nem ajuste de estratégia a partir dele:

- Coleta Coinbase ETH-USD M1 da janela do §2: 1.052.940 candles,
  completude de 100%, zero lacunas.
- 7.136 sinais primários (3.972 wins / 3.159 losses / 5 empates);
  win rate decisiva 55,70% contra breakeven de 55,56% a payout
  0,80; EV de referência +0,26%/operação; IC95 bootstrap em blocos
  de 7 dias [−1,91%, +2,44%], cruzando zero; n_eff = 6.512 pelo
  método congelado `effective_n_from_entry_times`; p_R1 circular
  ≈ 1,0×10⁻⁵ (alinhamento temporal, não vantagem econômica);
  p binomial secundário contra breakeven = 0,414, não
  significativo; concentração máxima numa metade temporal de
  50,08%; metades com EV +0,32% e +0,20%.
- **Portão: CONTINUA**, critérios comprovados por evidência
  (`docs/FASE5_ETAPA_A_FECHAMENTO_E_PRONTIDAO_B.md`). Triagem
  aprovada não é vantagem demonstrada: o efeito observado é muito
  menor que o efeito de desenho (+4,4%) e o intervalo cruza zero.

A Etapa A não prova nada sobre corretora nem sobre o futuro. Ela
só evitou gastar cerca de um ano de forward numa hipótese que o
histórico anterior ao holdout já refutasse.

### 3.2 Etapa B — forward paper em referência (autorizada)

Autorizada explicitamente pelo Kauã em 11/12/2026 às 11:59, após
o registro desta V3 e a confirmação de prontidão operacional.

- Motor congelado (§8) rodando 24/7 sobre Coinbase ETH-USD M1 ao
  vivo; candle incompleto nunca gera sinal; decisão registrada
  antes do desfecho no registry append-only com hash-chain,
  incluindo CALL, PUT e AGUARDAR, motivos, probabilidade,
  incerteza, qualidade, payout de cenário 0,80 e hash de
  congelamento.
- Desfecho registrado somente após a janela de 15 minutos, em
  registro novo ligado ao `decision_id`, sem edição retroativa.
  Falhas, lacunas e indisponibilidade da fonte são registradas;
  candle, sinal ou resultado ausente nunca é inventado.
- **Alvo fechado: n_eff = 2.551 sinais primários elegíveis.**
  Frequência esperada da Fase 4: 9,4 sinais/dia, 8,4 efetivos/dia
  ⇒ ≈ 302 dias. Se a frequência real divergir, o alvo continua
  sendo n_eff, não o calendário.
- **Teto de calendário: 18 meses** desde o primeiro sinal forward.
  Sem atingir n_eff = 2.551 e sem parada válida por eficácia ou
  futilidade, a Etapa B fecha como sem poder ⇒ INCONCLUSIVA, sem
  prorrogação automática.
- Qualidade mensal obrigatória, sem teste de eficácia fora dos
  marcos do §7: completude ≥ 99% dos minutos; 100% das decisões
  registradas antes do desfecho; desvio de relógio < 1 s, com
  bloqueio de decisões a partir de 1 s ou desvio desconhecido
  (grade vira lacuna registrada, nunca sinal fabricado; retorno
  só após sincronização confirmada); falha de coleta vira
  AGUARDAR rotulado por qualidade. Mês com completude < 95% é
  marcado degradado e estratificado, nunca apagado.
  Monitoramento mensal trata só de qualidade, frequência e
  calibração descritiva.
- Recuperação após reinicialização, queda de rede ou substituição
  de máquina sem perda, alteração ou duplicação de decisões,
  conforme validação operacional registrada
  (`docs/FASE5_ETAPA_B_VALIDACAO_OPERACIONAL.md`): retomada
  idempotente a partir do registry, grades perdidas como lacunas
  registradas, unicidade de sequência inclusive com múltiplas
  instâncias, bloqueio de inicialização quando a integridade não
  puder ser comprovada.
- Âncora externa semanal do registry (hash final + contagem em
  commit semanal), fechando a limitação conhecida de truncamento
  de sufixo da hash-chain. A âncora precisa ser executada e
  commitada de fato.
- Não alterar estratégia, parâmetros, filtros, limiares ou
  critérios durante a coleta. Falha material que comprometa a
  integridade interrompe a coleta, preserva os dados e é
  documentada (§7.4).

### 3.3 Etapa C — removida

Removida pela diretriz oficial (§0). Não executa, não é
dependência e nenhum dado de corretora é coletado, armazenado ou
esperado nesta fase. Os estimandos de divergência exibida/efetiva,
q_p10 e C-OP3/C-OP4 das versões anteriores ficam como registro
histórico do desenho anterior e **não** são critérios desta fase.

### 3.4 Etapa D — avaliação final

Após a Etapa B fechar (alvo, eficácia, futilidade, teto ou
interrupção formal), a Etapa D avalia os critérios do §9 **uma
única vez**, em até 2 semanas de análise, com o pipeline
preparado em `scripts/fase5/etapa_d/`. Não há olhares interinos de
eficácia fora dos marcos do §7. Nenhum dado novo entra depois do
fechamento da Etapa B para "melhorar" o veredito. A avaliação
final exige autorização separada (§11).

## 4. Teste sequencial, poder e futilidade

### 4.1 Estatística primária de referência

Para os sinais primários do forward, com payout de cenário 0,80 e
empate devolvendo stake, o EV_ref por operação é
`EV_ref = 1,8 · p_cond − 1` na aproximação sem empates, onde
`p_cond` é a taxa de acerto condicional. O teste sequencial usa a
estatística Z padronizada do EV_ref acumulado sobre n_eff, com
H0: EV_ref ≤ 0 (equivalentemente `p_cond ≤ 1/1,8 = 55,56%` no
cenário sem empates). Empates são reportados e a sensibilidade
empate=perda acompanha todo marco.

### 4.2 Marcos e fronteiras O'Brien-Fleming

Análises interinas de eficácia somente em frações de informação
25/50/75/100% do alvo, isto é, n_eff acumulado de
**638 / 1.276 / 1.913 / 2.551**. Gasto de alfa Lan-DeMets
O'Brien-Fleming, alfa total 0,05 unilateral:

| Marco | n_eff | Alfa acumulado gasto | Fronteira Z | p nominal unilateral |
|---:|---:|---:|---:|---:|
| 25% | 638 | 0,000089 | 3,755 | 0,000087 |
| 50% | 1.276 | 0,005575 | 2,545 | 0,005464 |
| 75% | 1.913 | 0,023625 | 2,020 | 0,021692 |
| 100% | 2.551 | 0,050000 | 1,725 | 0,042264 |

Cruzar a fronteira em qualquer marco é parada válida por eficácia
em referência. Fora dos marcos, é proibido testar eficácia para
decidir continuar, parar, trocar qualquer coisa ou comunicar
"tendência de resultado".

### 4.3 Poder declarado

Poder sequencial aproximado em n_eff = 2.551, alfa 0,05 unilateral,
payout 0,80, pela grade de EV da V2.2:

| EV verdadeiro | p_cond implicado | Poder aproximado |
|---:|---:|---:|
| +1,0%/trade | 56,11% | 14% |
| +2,0%/trade | 56,67% | 29% |
| +3,0%/trade | 57,22% | 51% |
| +4,0%/trade | 57,78% | 72% |
| +4,4%/trade | 58,00% | 79% |
| +6,0%/trade | 58,89% | 96% |

O desenho detecta vantagem grande em preço de referência.
Vantagem pequena e real provavelmente termina INCONCLUSIVA. Com
EV da ordem do observado na Etapa A (+0,26%), o poder é de poucos
por cento e o desfecho esperado é futilidade ou inconclusão —
propriedade do desenho aprovado, declarada antes do forward.
Detectar EV +2% com 80% de poder exigiria cerca de 12.343
observações efetivas (V2.2), fora do escopo aprovado. O EV pontual
de +6,0% da Fase 4 não é usado para dimensionar nada, por
winner's curse.

### 4.4 Futilidade e dano de processo

- **Futilidade:** nos marcos de 50% e 75%, se o poder condicional
  sob a tendência observada para cruzar a fronteira final for
  < 10%, a Etapa B para como futilidade. Aproximadamente, isso
  corresponde a Z < 0,58 no marco de 50% e Z < 0,94 no marco de
  75%; a fórmula de poder condicional registrada no código é a que
  vale, com os valores reportados. Parada por futilidade não
  infla alfa e produz INCONCLUSIVA (futilidade), salvo se o
  critério de não validação do §9 também for cumprido.
- **Dano de processo:** decisão registrada depois do desfecho,
  mudança de código/configuração sem nova versão, lacuna de
  registro ou quebra de hash-chain pausa a etapa até auditoria.
  Dados do período violado são marcados e excluídos da amostra
  confirmatória por esta regra prévia, com o fato e o tamanho da
  exclusão reportados. Exclusão silenciosa de período desfavorável
  é proibida; exclusão por violação documentada é obrigatória.
  Falha material de integridade ou segurança que impeça a
  avaliação produz INTERROMPIDA (§9).

## 5. Cenários hipotéticos de payout e custos

Validação independente de corretora: todos os pagamentos abaixo
são **cenários hipotéticos pré-declarados**, identificados como
tal em qualquer relatório. Nenhum é payout observado, oferecido
ou realizado.

- **Cenário primário:** payout 0,80, empate devolve stake. É o
  cenário do teste confirmatório (§4) e do critério de EV (§9).
- **Grade de payout:** 0,70 / 0,75 / 0,80 / 0,85 / 0,90, com
  breakeven `p_cond* = 1/(1+q)` de 58,82% / 57,14% / 55,56% /
  54,05% / 52,63%. EV exato por cenário, incluindo empates.
- **Empate como perda:** sensibilidade obrigatória a payout 0,80.
- **Divergência hipotética:** fração adversa de viradas
  c ∈ {0; 0,5; 1; 2; 3} pontos percentuais dos sinais decisivos,
  aplicada como `EV_c = ((wins − c·n_dec)·0,80 − (losses +
  c·n_dec)) / n`. É parâmetro de estresse declarado, não medição
  de divergência de corretora alguma.
- **Custo fixo hipotético:** {0; 0,5%; 1%} do stake por operação,
  subtraído do EV.
- **Latência (estresse):** entrada atrasada em 1 candle (open do
  candle `t+2`) mantendo a expiração original, recomputada dos
  candles registrados. A entrada de desenho já é o open de `t+1`;
  o estresse não é somado duas vezes a nenhum custo.
- A conclusão deve mostrar como muda ao longo dos cenários. É
  proibido escolher o cenário mais favorável para declarar
  sucesso: cenários são sensibilidade publicada, e o veredito se
  refere ao cenário primário no mercado de referência.

## 6. Avaliação estatística da Etapa D

Aplicar exatamente os critérios congelados, sem escolher métricas
depois de observar os resultados. O pipeline preparado
(`scripts/fase5/etapa_d/avaliar_etapa_d.py`) calcula, sobre os
sinais primários reconciliados do forward:

- distribuição CALL/PUT/AGUARDAR, lacunas por motivo e desfechos;
- n bruto, decisivos, empates e n_eff
  (`effective_n_from_entry_times`, piso de não-sobreposição);
- win rate decisiva contra breakeven de 55,56%;
- EV por operação a payout 0,80 e intervalos por bootstrap em
  blocos calendário de 7 dias, B = 20.000, seed 20261211
  (IC95 bilateral e limites unilaterais de 95%);
- Z sequencial final e marcos registrados, sem reabrir marcos;
- dependência temporal: autocorrelação do pnl decisivo nos lags
  1–5 e leitura conjunta com o bootstrap em blocos;
- concentração por metade temporal e por mês calendário
  (participação no lucro bruto);
- estabilidade por tercil de volatilidade pré-decisão (largura
  relativa das bandas de Bollinger registrada na decisão), por
  direção e por bloco de horário UTC;
- calibração: Brier, Brier skill contra climatologia, ECE nos bins
  fixos [0; 0,50), [0,50; 0,55), [0,55; 0,60), [0,60; 0,65),
  [0,65; 1] e inclinação de calibração, sobre a probabilidade
  prevista registrada na decisão; sem probabilidade registrada,
  calibração é inconclusiva declarada, nunca fabricada;
- sensibilidades do §5 e baselines descritivos (sempre-CALL,
  sempre-PUT, aleatório com seed fixa, momentum simples quando os
  candles da grade permitirem);
- secundários sem poder de aprovar: binomial contra breakeven
  sobre n_eff e R1 circular (min_shift = 3, 100.000 simulações,
  seed 20261211), com a distinção explícita de que R1 mede
  alinhamento temporal, não vantagem econômica.

Métodos, sementes e simulações são os preservados das versões
anteriores. Todo valor-p calculado entra no ledger (§8.4).

## 7. Congelamento, hash, ledger e baselines

### 7.1 Hash de congelamento

O congelamento cobre o pacote `binary/` inteiro no HEAD `d011499`
e a configuração canônica da hipótese. Algoritmo: SHA-256 sobre um
manifesto UTF-8 com uma linha `HEAD d011499`, uma linha
`<caminho> <sha256-do-arquivo>` para cada `binary/*.py` em ordem
lexicográfica e uma linha `CONFIG_JSON <json canônico com chaves
ordenadas e separadores compactos>`, terminando com quebra de
linha.

**Hash de congelamento da Fase 5:**
`c24ca800f010b9776fb7331db5f6ca1e5dc0f7a7ad9f5a593ac276bb48cd0c7d`

Configuração canônica congelada (idêntica à da V2):

```json
{"asset":"ETH-USD","decision_grid_minutes":5,"decision_rule":"close do candle t; grade alinhada a epoch UTC multiplo de 300s","engine":{"divergence_margin":0.02,"expiry_minutes":15,"margin_base":0.03,"min_strength":0.15,"quality":{"max_stale_seconds":120,"min_candles":60,"recent_gap_lookback_seconds":3600},"register_risk_decision":true,"risk_limits":{"block_extreme_volatility":true,"context_divergence_er":0.5,"cooldown_seconds":900,"max_consecutive_losses":3,"max_decisions_per_day":20,"max_stale_seconds":120.0,"min_payout":0.7},"tie_is_loss":false,"warmup_candles":60},"entry_rule":"open do candle t+1","expiry_minutes":15,"expiry_rule":"close do candle M1 que termina em entry_ts+900s","probability_estimator":{"min_n_eff":30.0,"overlap_divisor":1.11,"z":1.96},"reference_source":"Coinbase Exchange public candles ETH-USD granularity=60","strategy":{"family":"reversao","name":"mean_reversion_bollinger_rsi","params":{"num_std":2.0,"period":20,"rsi_high":70.0,"rsi_low":30.0,"rsi_period":14}},"trailing_candles":300}
```

Qualquer alteração em `binary/*.py` ou na configuração acima é
nova versão: exige novo pré-registro, novo hash e reinício do
relógio de validação. Dados coletados sob versão anterior viram
desenvolvimento rotulado e não somam à amostra confirmatória da
nova versão. Código de coleta/análise não pode alterar a
semântica congelada.

### 7.2 Registro antes do desfecho

Toda decisão da grade — sinal primário, AGUARDAR do motor e
AGUARDAR por qualidade — é registrada antes do desfecho com
timestamp, ativo, preço de referência, indicadores/contexto,
direção/motivos, probabilidade e incerteza quando houver,
qualidade, payout de cenário, versão e hash de congelamento.
Desfecho e correções entram como registros novos ligados por
`decision_id`; nenhum registro é editado ou apagado.

### 7.3 Baselines e sensibilidades obrigatórias

Acompanham B e D, sem poder de aprovar nada: sempre-CALL,
sempre-PUT, aleatório com seed fixa registrada, momentum simples
da Fase 4; grade de payout e cenários do §5; empate=perda;
estresse de latência do §5; estratificação por tercil de
volatilidade, bloco de horário e direção. Secundária excelente
vira hipótese para fase futura com pré-registro próprio, nunca
promoção retroativa.

### 7.4 Ledger de valores-p

Todo cálculo de valor-p da Fase 5 — primário, interino,
secundário, exploratório, por metade, regime, horário ou
sensibilidade — é registrado no ledger append-only com contexto,
método, amostra, seed quando houver e hash de congelamento.
Exploração fora deste pré-registro é rotulada exploratória e não
sustenta alegação.

## 8. Critérios completos de desfecho

Classificações possíveis, restritas ao mercado de referência:
**VALIDADA**, **NÃO VALIDADA**, **INCONCLUSIVA** e
**INTERROMPIDA**. Não flexibilizar critério para conseguir
aprovação. A conclusão informa o que foi demonstrado e o que
continua sem demonstração — em particular, nada sobre corretora,
payout real, latência real ou rentabilidade executável.

**VALIDADA (escopo: referência Coinbase, cenário primário)**
somente se todos os critérios abaixo forem cumpridos
simultaneamente:

1. **Eficácia em referência:** fronteira sequencial do §4.2
   cruzada em marco válido, com alvo atingido ou parada por
   eficácia.
2. **EV de referência:** limite inferior unilateral de 95%
   (percentil 5 do bootstrap em blocos de 7 dias, §6) do EV_ref a
   payout hipotético 0,80 acima de zero.
3. **Calibração:** no forward, Brier skill score contra
   climatologia > 0, ECE ≤ 0,03 nos bins fixos do §6 e inclinação
   de calibração entre 0,8 e 1,25.
4. **Robustez:** EV_ref pontual positivo em ao menos 2 dos 3
   tercis de volatilidade do forward e nenhum mês responde por
   > 50% do lucro bruto acumulado.
5. **Qualidade/protocolo:** portões da Etapa B cumpridos, decisões
   registradas antes do desfecho, zero violações não resolvidas,
   ledger completo e íntegro, hash de congelamento conferindo do
   início ao fim.
6. **Sensibilidades publicadas:** cenários do §5 reportados ao
   lado do primário, sem seleção de cenário favorável.

Significado fechado: evidência estatística prospectiva de EV
positivo em preço de referência, no cenário hipotético primário,
para esta estratégia/ativo/expiração/período. Não autoriza
dinheiro real, não comprova execução nem rentabilidade em
corretora, não se estende a outras estratégias e não é promessa
de lucro.

**NÃO VALIDADA** se o limite superior do IC95 bilateral do EV_ref
no fechamento da Etapa B for < 0 — evidência prospectiva contra a
hipótese no cenário primário. Hipótese não validada é arquivada
com registro completo; não se tenta salvá-la com parâmetro, ativo,
expiração ou filtro novos dentro da Fase 5.

**INCONCLUSIVA** é todo o resto: futilidade, teto de calendário
sem poder, fronteira não cruzada, limite inferior do EV_ref sem
superar zero sem critério de não validação cumprido, calibração
insuficiente ou não estimável, robustez não cumprida, qualidade
insuficiente. Sem prorrogação de coleta para "tentar de novo"
dentro da Fase 5. O motor permanece em AGUARDAR para esta
hipótese. INCONCLUSIVA não é "quase validada".

**INTERROMPIDA** se falha material de integridade ou segurança
impedir a avaliação: quebra de hash-chain não resolvida, decisão
registrada depois do desfecho em escala que contamine a amostra,
mudança de código/configuração sem nova versão, ou parada por
dano de processo sem recuperação auditável. Os dados e o fato são
preservados e documentados.

## 9. Calendário honesto

| Etapa | Estado / duração de desenho | Dependência |
|---|---|---|
| A — triagem histórica | **concluída**, portão CONTINUA | — |
| B — forward paper | ≈ 302 dias esperados até n_eff 2.551; teto 18 meses | autorizada pelo Kauã em 11/12/2026 |
| C — corretora | **removida** (§0, §3.3) | nenhuma |
| D — avaliação final | 2 semanas após B fechar | B fechada/interrompida + autorização |

Caminho crítico: Etapa B. Veredito cerca de 10–12 meses após
autorizar o forward, se a frequência se repetir e não houver
parada antecipada válida; teto de 18 meses. Quem autorizar a
execução aprova esse calendário e o poder do §4.3 sem redução
posterior para acelerar. A Fase 5 só está concluída após a coleta
autorizada concluída segundo estes critérios, ou interrupção
formal documentada, com avaliação final executada e relatório
consolidado entregue.

## 10. Governança, autorizações e limites

### 10.1 Papéis

- **Kauã:** autoridade final; autoriza cada execução
  separadamente, em especial o início da Etapa B.
- **Atlas:** liderança técnica; revisa pré-registro, relatórios de
  portão e o veredito; palavra final sobre critérios
  estatísticos.
- **Debi:** implementação de coleta/análise sob autorização,
  integridade dos registros, relatórios de qualidade/portão e
  conferência do hash; não altera critério, parâmetro ou limiar
  sem decisão registrada e novo pré-registro quando exigido.

### 10.2 Pontos de autorização separados

Nenhuma autorização cobre a seguinte:

1. Aprovar este pré-registro V3 quanto à mudança de governança.
   Esta aprovação não autoriza nenhum dos itens 2–3.
2. Autorizar o início da Etapa B (forward paper) — **autorizado
   pelo Kauã em 11/12/2026 às 11:59**.
3. Autorizar a avaliação/veredito da Etapa D e qualquer
   consequência.

Etapa A já foi autorizada e executada sob a V2. Este documento,
sozinho, não autoriza nenhum dos itens 2–3.

### 10.3 Congelamento do desenho

Registrada esta V3, o desenho da Fase 5 está **congelado**: sem
nova sequência de revisões secundárias, sem ajuste de critério,
limiar, método de intervalo ou teto por conveniência. O desenho
só é reaberto diante de **defeito material comprovado**, com
decisão registrada de Kauã/Atlas e nova versão do pré-registro
antes de qualquer execução afetada.

### 10.4 Limites permanentes

Sem dinheiro real. Sem ordens reais ou automatizadas. Sem conexão
do motor a corretora para operar. Sem OCR, captura de tela,
automação de navegador, API não autorizada ou coleta/armazenamento
de dados de corretora em nenhuma forma. Sem acesso ao holdout
protegido. Sem modificação do motor congelado durante a
validação. Sem alteração retroativa de registros. Sem aplicação
automática de estratégias sugeridas por evolução. Sem prometer
vantagem em comunicação interna ou externa.

### 10.5 Riscos residuais declarados

Preço de referência Coinbase pode diferir do preço executável em
qualquer corretora por divergência, latência, spread e regras de
liquidação desconhecidas nesta fase — por isso o veredito é só de
referência. Payout real pode ser menor que o cenário primário;
a grade do §5 mostra a sensibilidade, não resolve o fato. Regime
pode mudar durante a coleta longa; estratificações e robustez
mitigam, não eliminam. Bootstrap em blocos tem limitação de
cobertura conhecida sob dependência serial. n_eff é piso de
não-sobreposição, não garantia de independência. Winner's curse
permanece: a hipótese foi selecionada por parecer boa em 45 dias,
e o desenho inteiro existe para não transformar isso em
autoengano. Riscos operacionais do serviço (auto-start após
reboot não comprovável nesta VM, sonda de relógio a confirmar no
dia da autorização, API pública sem garantia) estão registrados
na validação operacional e não alteram critério algum.

## Anexo — Rastreabilidade

- Plano: `docs/FASE5_PLANO_EXECUCAO.md` (`d011499`).
- Pré-registros anteriores: V1 `docs/FASE5_PRE_REGISTRO.md`
  (`05a2284`, emenda `a53d289`), V2
  `docs/FASE5_PRE_REGISTRO_V2.md` (`b72293d`).
- Análise EV operacional e simulações:
  `docs/FASE5_ANALISE_EV_OPERACIONAL.md` (`c844420`), scripts,
  seed 20261211, CSVs e logs em `docs/fase5_analise/`.
- Etapa A: prontidão `35fe3fb`, resultado `6dbdcaa`, fechamento
  auditável e prontidão B `a8835cf`; artefatos em
  `storage/fase5/etapa_a/` com manifesto SHA-256 e ledger de
  valores-p.
- Etapa B: scripts em `scripts/fase5/etapa_b/`, validação
  operacional `b8c5d06` (38 verificações, ambiente isolado).
- Etapa D: pipeline em `scripts/fase5/etapa_d/`, testado com
  dados sintéticos e dry-run mecânico sobre os sinais da Etapa A,
  sem conclusão.
- Hash de congelamento reproduzível pelo algoritmo do §7.1:
  `c24ca800f010b9776fb7331db5f6ca1e5dc0f7a7ad9f5a593ac276bb48cd0c7d`.
