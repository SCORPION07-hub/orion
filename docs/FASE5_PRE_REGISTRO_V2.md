# ORION — Pré-registro consolidado da Fase 5 (V2)

**Status: PRÉ-REGISTRO V2, documento vigente, desenho congelado.
Este documento não autoriza coleta, forward, teste histórico, acesso
a corretora, dinheiro real ou ordens.** Cada execução exige
autorização separada de Kauã, com revisão técnica do Atlas quando
aplicável (§11). Nenhuma autorização de execução está concedida por
este registro.

**Versão anterior preservada:** `docs/FASE5_PRE_REGISTRO.md`
(commits `05a2284` + emenda de precisão `a53d289`) permanece intacta
no repositório como registro histórico. Esta V2 a substitui como
documento vigente e é autossuficiente: o desenho completo está aqui,
com referências explícitas ao que mudou e por quê (§0.3).

**Base:** plano aprovado em princípio em
`docs/FASE5_PLANO_EXECUCAO.md` (commit `d011499`), decisões do Atlas
repassadas por Kauã em 11/12/2026, análise pontual
`docs/FASE5_ANALISE_EV_OPERACIONAL.md` (commit `c844420`) e aprovação
da mudança metodológica pelo Atlas/Kauã em 11/12/2026 (§0.3),
`docs/RELATORIO_FINAL_FASE4.md` e
`docs/PROPOSTA_ORION_OPCOES_BINARIAS_V2.2.md`. Branch
`fase4-motor-binario`. As Fases 3 e 4 não são reabertas.

> Pergunta da fase: o ORION já aprendeu a dizer quando não operar;
> agora é preciso descobrir, com evidências, se ele também consegue
> identificar quando existe uma oportunidade verdadeira.

> **Cláusula de congelamento:** registrada esta versão, o desenho da
> Fase 5 fica congelado. Não haverá nova sequência de revisões
> secundárias; o desenho só é reaberto diante de defeito material
> comprovado, com decisão registrada e nova versão do pré-registro
> antes de qualquer execução afetada.

## 0. Decisões fechadas e resultado dos três pontos prévios

### 0.1 Decisões do Atlas incorporadas sem rediscussão

- Hipótese primária única, família confirmatória **m = 1**: ETH,
  reversão à média Bollinger+RSI exatamente como na Fase 4, expiração
  de **15 minutos**.
- **Alfa = 0,05 unilateral**, alvo **n_eff = 2.551**, sem redução de
  poder para acelerar o calendário.
- Limiares de aprovação mantidos: **q_p10 ≥ 0,75**,
  **ECE ≤ 0,03** e robustez mínima (§9). `C_div_op` e `M_total`
  continuam calculados e publicados, mas **não são vetos
  independentes de aprovação** (§0.3, §4.4–§4.5); permanece o
  bloqueio por medição se o limite inferior unilateral de 95% de
  C_div_op superar 3 pp.
- Coleta da corretora somente **manual, em conta demo, 3 sessões por
  semana × 90 minutos**, e somente após esclarecimento formal claro
  da Olymp Trade (§3). Sem autorização clara, a Etapa C — incluindo o
  reconhecimento C0 — **não executa**.
- **C-OP3** (EV operacional líquido) é o critério operacional
  principal: limite inferior unilateral de 95% do EV_op > 0, por
  decomposição, avaliado **uma única vez** após o fechamento das
  Etapas B e C (§9.1–§9.2). **C-OP4** (gate
  `ci_low(p_ref) > p* + M_total`) é sensibilidade de estresse, nunca
  portão substituto escolhido depois dos dados.

### 0.2 Os três pontos resolvidos neste documento

1. **Olymp Trade:** não foi encontrada, nas fontes oficiais
   pesquisadas, permissão formal para registrar e armazenar
   privadamente observações sistemáticas da demo em arquivo separado.
   Ao contrário, a cláusula 10.6 do Service Agreement é literalmente
   restritiva quanto a armazenar informações em arquivos separados.
   Recomendações oficiais de manter um diário de operações não são
   autorização formal e não resolvem a tensão com a cláusula. A
   Etapa C fica, portanto, bloqueada até resposta escrita clara ao
   texto do Anexo A, enviado pelo próprio Kauã (§3).
2. **Divergência, q_p10 e bootstrap:** divergência de preços
   **exibidos** e divergência de preços **efetivos de execução** são
   estimandos separados, com campos, usos e consequências próprios
   (§4). A precisão-alvo de q_p10, a regra quando o IC cruza 0,75 e o
   bootstrap estratificado por sessões estão fechados no §5.
3. **Etapa A × holdout:** a janela originalmente proposta,
   [2024-10-27, 2026-10-27), **não é independente do holdout** e foi
   retirada. Somente com metadados já publicados, o holdout cobre
   dez/2025–dez/2026; a janela proposta se sobrepunha a ele por cerca
   de 10,7 meses no mesmo ativo. Fonte/granularidade diferentes não
   bastam. A Etapa A sobrevive apenas redesenhada para uma janela
   inteiramente anterior ao holdout, com margem de segurança:
   **[2023-11-05, 2025-11-05) UTC** (§2 e §6.1).

### 0.3 Da V1 à V2 — emenda de precisão, análise e mudança aprovada

Histórico registrado, sem reescrever a V1:

1. **Emenda de precisão (V1, `a53d289`).** O Atlas apontou que o
   mínimo anterior de 30 operações ETH válidas não oferece precisão
   para o critério "limite superior unilateral de 95% de C_div_op
   ≤ 3 pp": mesmo com zero divergências adversas em 30 operações
   independentes, o limite superior exato unilateral de 95%
   (Clopper-Pearson) é `1 − 0,05^(1/30) ≈ 9,5%`, e as 20.000
   reamostragens do bootstrap não criam observações independentes.
   A emenda fixou critério de precisão por número efetivo de
   operações (piso `n_eff ≥ 99`), piso exato de incerteza e regra de
   inconclusão por imprecisão.
2. **Consequência declarada.** À frequência esperada de ≈ 0,6 sinal
   ETH por sessão, `n_eff ≥ 99` exige ≈ 182 sessões, muito além do
   teto de 78 sessões; no teto, o esperado é `n_eff ≈ 43` e piso
   exato ≈ 6,7 pp mesmo com zero eventos adversos. O veto de
   precisão tornava o desfecho inconclusivo por construção, mesmo
   com divergência verdadeira zero.
3. **Análise pontual (`c844420`).** Simulações de cobertura e poder
   (`docs/FASE5_ANALISE_EV_OPERACIONAL.md`; scripts, seed e saídas no
   Anexo B) mostraram: (i) o bootstrap por sessões percentil/BCa tem
   cobertura de 12–89% para a fração adversa nestes tamanhos —
   colapsa com zero eventos — e contaminava o IC do EV_op da V1;
   (ii) Clopper-Pearson com `n_eff` plug-in e a posterior hierárquica
   beta-binomial têm cobertura ≥ 98% na grade simulada —
   conservadores, não exatos sob agrupamento por sessão; (iii) o
   veto `M_total ≤ 6 pp` contém o `U_final` de C_div_op e bloquearia
   pelo mesmo motivo; (iv) testar diretamente o EV operacional
   líquido, incorporando a incerteza no intervalo, controla o falso
   positivo (1,9–3,8% sob EV_op = 0) sem exigir precisão impossível.
4. **Aprovação do Atlas/Kauã (11/12/2026), três condições:**
   (a) retirar os dois vetos de precisão — `C_div_op ≤ 3 pp` e
   `M_total ≤ 6 pp` — mantendo ambos calculados e publicados;
   (b) manter proteção contra divergência comprovadamente ruim: se o
   limite **inferior** unilateral de 95% de C_div_op superar 3 pp,
   não se declara oportunidade verdadeira (bloqueio por medição);
   (c) C-OP3 passa a ser o critério operacional principal — limite
   inferior unilateral de 95% do EV operacional > 0, incorporando
   incerteza de referência, divergência, resíduo efetivo e payout —
   avaliado uma única vez, após o fechamento das Etapas B e C.

**Poder limitado, declarado:** mesmo com a mudança, o poder
operacional estimado é de **37–55% para EV_op de +4,4%** e
**14–16% para +2%**, condicionais aos cenários simulados, não
garantias universais. O desfecho inconclusivo continua bastante
provável. A mudança elimina a inconclusão por construção; não
promete aprovação.

Fora as três mudanças acima e seus reflexos consistentes
(§4.4–§4.7, §5.3, §6.3–§6.4, §7.3, §9, §10), o desenho da V1
permanece: hipótese, alfa, hash de congelamento, Etapas A/B/C/D,
gasto de alfa, futilidade, teto de 78 sessões, ledger, governança e
Anexo A.

## 1. Hipótese, unidade confirmatória e família

### 1.1 Hipótese primária

> **H1:** a estratégia `mean_reversion_bollinger_rsi` da Fase 4,
> aplicada a ETH com referência Coinbase ETH-USD M1 e expiração de
> 15 minutos, tem valor esperado operacional positivo por operação,
> líquido de divergência de preços, payout efetivamente oferecido/
> realizado e latência realizada medidos em conta demo.

- **H0:** EV operacional ≤ 0.
- Família confirmatória: **um único teste primário** (C-OP3 na Etapa
  D, sustentado pelo teste sequencial de eficácia em referência da
  Etapa B; §7–§9). Nenhuma outra célula pode ser promovida dentro da
  Fase 5.
- BTC, expirações de 5/10 min, regimes, horários, baselines e
  sensibilidades são secundários descritivos. Todo valor-p calculado
  na fase entra no ledger (§8.4), inclusive exploratório.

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

Regra de sinal, sem alteração: CALL se o close de `t` estiver abaixo
da banda inferior e RSI < 30; PUT se estiver acima da banda superior
e RSI > 70; caso contrário, sem sinal primário. Empate de referência
é categoria própria e, no cenário primário, devolve o stake
(EV 0 na operação); empate=perda é sensibilidade obrigatória.

### 1.3 O que conta como sinal primário

A unidade confirmatória é o **sinal primário elegível**: direção
CALL/PUT emitida pela estratégia na grade de 5 min, com qualidade de
dados aprovada e com candle de entrada e de expiração existentes e
contíguos para rotulagem. Bloqueios posteriores do motor
(probabilidade, gate de EV, contexto ou risco) são registrados, mas
não retiram o sinal da amostra confirmatória — a hipótese é sobre a
estratégia, e filtrar a amostra pelo gate depois de ver o desenho
mudaria a hipótese. O subconjunto em que o motor emite CALL/PUT é
secundário descritivo.

Na Etapa C, uma operação demo só é executada se, além de sinal
primário elegível, o risco do motor permitir e o Kauã estiver em
sessão programada. Sinal elegível não executado é registrado com o
motivo; nunca é substituído por outro sinal escolhido a posteriori.

### 1.4 Estimador de probabilidade

`ProbabilityEstimator(min_n_eff=30, overlap_divisor=1.11, z=1.96)`,
shrinkage Beta(1,1), sem pooling entre direções para liberar gate.
Treino somente com outcomes primários anteriores ao forward: janela
redesenhada da Etapa A e os 45 dias da Fase 4, nessa ordem temporal,
com período declarado. Se a Etapa A não for autorizada/executada, o
treino é só os 45 dias da Fase 4. Recalibrar durante o forward é
proibido; calibração é medida no forward (§9), não ajustada nele.

## 2. Independência da Etapa A em relação ao holdout

### 2.1 Evidência permitida e usada

Esta seção usa somente metadados e documentação já disponíveis. O
conteúdo de `storage/history_4y/` não foi aberto, lido ou consultado
para este pré-registro.

Metadados publicados relevantes:

- A divisão do experimento spot é 24 meses de desenvolvimento +
  12 meses de holdout + 250 candles de aquecimento
  (`docs/FASE1_DESENHO_TECNICO.md` §5.4; `strategies/holdout.py`:
  holdout são os últimos 12 meses do histórico; desenvolvimento, os
  24 meses anteriores).
- O desenvolvimento publicado cobre dez/2023–dez/2025 (BTC 1h:
  2023-12-06T20:00Z a 2025-12-06T19:00Z, 17.544 linhas; ETH 1d:
  2023-12-05 a 2025-12-04, 731 linhas) e o holdout é declarado como
  os 12 meses seguintes, **dez/2025–dez/2026**
  (`docs/DIAGNOSTICO_REGIME_PRE_REGISTRO.md`,
  `docs/FASE3_I33_PRE_REGISTRO.md`,
  `docs/AUDITORIA_CONSOLIDACAO_ORION.md`).
- Os instantes de congelamento por série são 04–06/dez/2026; para
  ETH 1d, 2026-12-05T00:00:00Z
  (`docs/FASE4_ARQUITETURA_TECNICA.md` §4.2.1). Logo, pela regra de
  divisão, o início do holdout de ETH é aproximadamente
  2025-12-05, e o início mais cedo entre as séries fica no começo de
  dez/2025.

### 2.2 A janela original não é independente

A janela proposta no plano, [2024-10-27, 2026-10-27), contém
integralmente o trecho de dez/2025 a 2026-10-27 — cerca de 10,7
meses dentro do período do holdout — para o mesmo ativo, ETH.

Granularidade M1 versus 1d/1h e coleta nova na Coinbase **não**
criam independência: candles M1 agregam para 1h/1d e revelam o
caminho de preços do período protegido. Testar a hipótese nesse
trecho seria obter informação sobre o período do holdout por outra
porta. A janela original está, portanto, **retirada**.

### 2.3 Janela redesenhada que garante independência temporal

A Etapa A redesenhada usa somente:

- **Janela de avaliação:** [2023-11-05T00:00:00Z,
  2025-11-05T00:00:00Z), Coinbase ETH-USD M1.
- **Aquecimento:** no máximo os 300 candles M1 imediatamente
  anteriores a 2023-11-05T00:00:00Z, usados só para indicadores,
  nunca pontuados.
- **Fronteira dura:** decisão, entrada e expiração de todo sinal
  pontuado devem estar dentro da janela; sinal cuja expiração cruze
  2025-11-05T00:00:00Z é descartado e registrado.
- **Margem de segurança:** o fim da janela fica 30 dias antes do
  início aproximado mais cedo do holdout (começo de dez/2025),
  absorvendo qualquer ambiguidade de fronteira entre séries sem
  precisar consultar o holdout.

Com isso, nenhum candle avaliado pertence ao período do holdout, e a
independência temporal é garantida só com metadados. Ressalva
honesta: parte da janela se sobrepõe ao período de desenvolvimento
spot já conhecido em granularidades maiores; ela é independente do
**holdout** e intocada em M1 para esta hipótese, mas não é um período
do qual o projeto nunca viu nenhuma agregação. Como hipótese,
parâmetros e critérios já estão congelados antes da coleta, isso não
permite ajuste; afeta apenas a interpretação de regime (§6.1).

Se Kauã/Atlas considerarem essa ressalva inaceitável, a alternativa
pré-declarada é o caminho exclusivamente forward (B/C/D, sem Etapa
A), com o calendário do §10 sem a triagem — decisão registrada antes
de qualquer coleta, nunca depois de ver resultado algum.

## 3. Esclarecimento formal da Olymp Trade

### 3.1 O que as fontes oficiais dizem — e o que não dizem

Pesquisa em fontes oficiais feita para este pré-registro
(11/12/2026):

1. **Service Agreement, Part 1** (vigente desde 01/02/2017,
   atualizado em 01/03/2023),
   `https://olymptrade.com/pages/about/legal/service-agreement-part-one/`:
   - Cláusula 10.6: informações fornecidas ao cliente só podem ser
     usadas para as transações do acordo; o cliente não tem direito
     de disseminá-las, alterá-las, complementá-las **ou armazená-las
     em arquivos separados** (trecho-chave: "store it in separate
     archives"). Leitura literal: arquivo privado sistemático de
     cotações/payouts/resultados não está autorizado pelo texto.
   - Cláusula 8.3(b): responsabilidade por danos decorrentes de
     algoritmos de transação robotizados/automatizados e ferramentas
     especiais que violem integridade, honestidade e justiça;
     sanções incluem dedução, bloqueio e anulação (§8.3–§8.5).
   - Cláusula 1.4.3: proibido usar características técnicas do
     sistema de atualização do feed de cotações ou erros/
     vulnerabilidades do terminal para extrair renda.
   - Nenhuma cláusula localizada autoriza expressamente registrar e
     armazenar privadamente observações da conta demo para análise
     pessoal. A palavra "demo" não aparece como regime de exceção no
     acordo pesquisado.
2. **Central de ajuda oficial:**
   - "What is a demo account?"
     (`https://plus.olymptrade.com/en/help/category/account-types/what-is-a-demo-account`):
     demo é réplica da conta real com fundos virtuais, para praticar
     e testar estratégias. Não trata de registro/armazenamento de
     observações.
   - "Limitations of demo trading"
     (`https://plus.olymptrade.com/en/help/category/account-types/limitations-of-demo-trading`):
     demo usa dados de mercado reais sem risco financeiro; não trata
     de armazenamento.
   - "Live trading tips"
     (`https://plus.olymptrade.com/en/help/category/account-types/live-trading-tips`):
     recomenda manter um diário de operações com motivos e
     resultados. É recomendação educacional genérica — **não é
     permissão formal**, não menciona arquivo sistemático de
     cotações exibidas/payouts amostrados e não revoga a cláusula
     10.6.

**Conclusão documental:** não existe, nas fontes oficiais
pesquisadas, autorização clara para o protocolo da Etapa C. Existe
uma cláusula restritiva e uma recomendação educacional em tensão
com ela. Portanto, esclarecimento formal prévio é obrigatório.

Não verificado e não usado como premissa: igualdade demo = live em
feed, payout e liquidação; instrumento ETH exato e disponibilidade
de expiração de 15 min; campos do histórico; qualquer prática de
suporte não publicada.

### 3.2 Condição de execução da Etapa C

A Etapa C (incluindo C0) só pode começar se **todas** as condições
abaixo forem cumpridas:

1. Kauã envia, da própria conta e pelos canais oficiais, o texto do
   Anexo A (ou versão aprovada por ele/Atlas sem enfraquecer as
   perguntas).
2. A resposta escrita da Olymp Trade é arquivada privadamente com
   data, canal e protocolo, e classificada conforme §3.3.
3. A classificação é **autorização clara** para todos os elementos
   essenciais: registro manual, armazenamento privado em arquivo
   separado, observações amostradas de preços exibidos e payouts,
   resultados das próprias operações demo, prints manuais de
   conferência e análise privada sem redistribuição/comercialização.
4. Kauã autoriza separadamente o início da Etapa C depois disso.

Ninguém acessa a conta do Kauã por ele, nenhuma credencial é
compartilhada e nada é enviado à corretora pela Debi.

### 3.3 Classificação da resposta e consequências

| Resposta | Classificação | Consequência fechada |
|---|---|---|
| "Sim, é permitido" explícito, cobrindo registro manual + armazenamento privado + observações amostradas + prints, sem automação | **Autorização clara** | Etapa C pode ser autorizada separadamente, nos limites respondidos. Qualquer condição imposta vira limite do protocolo; se a condição inviabilizar um campo essencial, aplica-se o §4.6. |
| Sim parcial (ex.: diário das próprias operações, mas não arquivo de cotações/payouts amostrados; ou sem prints) | **Autorização parcial = não clara para o desenho completo** | Etapa C não executa como desenhada. Só redesenho com novo pré-registro/adendo aprovado antes de coletar, declarando o que deixa de ser mensurável e o efeito no veredito (§4.6, §9.3). |
| Resposta genérica ("consulte os termos", "use a demo para praticar"), evasiva ou contraditória | **Ambígua = sem autorização** | Etapa C não executa. Uma única reformulação de esclarecimento é permitida; persistindo ambiguidade, vale o caminho sem Etapa C (§9.3). |
| "Não é permitido" em qualquer elemento essencial | **Negativa** | Etapa C cancelada nesta fase. Sem contorno técnico. Veredito máximo conforme §9.3. |
| Sem resposta após envio comprovado e uma cobrança razoável | **Sem resposta = sem autorização** | Etapa C não executa enquanto não houver resposta clara. O forward B pode correr; o veredito fica limitado pelo §9.3. |

Silêncio, recomendação de diário na ajuda e uso normal da demo
**não** contam como autorização.

## 4. Divergência exibida versus divergência efetiva

### 4.1 Preços e instantes

Para cada observação pareada em sessão, na grade de 5 min:

- `T`: instante da observação (UTC), alinhado à grade.
- `P_ref_dec`: close Coinbase do candle M1 que termina em `T`.
- `P_ref_entry`: open Coinbase do candle que começa em `T`.
- `P_ref_expiry`: close Coinbase do candle que termina em `T+15min`.
- `Q_disp_entry`: cotação da corretora **exibida** na tela em `T`,
  lida manualmente pelo Kauã.
- `Q_disp_expiry`: cotação exibida em `T+15min`, lida manualmente.
- `q_disp`: payout máximo exibido em `T` para o instrumento e
  expiração de 15 min.

Para cada operação demo executada, adicionalmente:

- `t_decision`, `t_click`, `t_accept` (se exibido), `t_expiry`:
  timestamps UTC com precisão de 1 s; relógio local sincronizado por
  NTP e desvio registrado por sessão.
- `Q_disp_click`: cotação exibida no clique, se legível.
- `P_broker_entry`: strike efetivo registrado pela plataforma.
- `P_broker_expiry`: preço de liquidação registrado pela plataforma.
- `q_disp_entry`: payout máximo exibido antes da entrada.
- `K_real`: índice realizado (%) e resultado ganho/perda/empate;
  recusa/cancelamento é categoria própria, nunca descarte silencioso.
- Direção, instrumento exato, expiração aceita, stake demo, saldos
  antes/depois e print manual quando autorizado e viável.

### 4.2 Estimandos de divergência exibida

Sobre as observações pareadas válidas:

- `d_disp_entry = ln(Q_disp_entry / P_ref_dec)`, em bps.
- `d_disp_expiry = ln(Q_disp_expiry / P_ref_expiry)`, em bps.
- Viés médio, dispersão σ, quantis de |d| (p50/p90/p99), por entrada
  e expiração, com IC por bootstrap de sessões (§5.3).
- Resultado hipotético exibido: CALL vence se
  `Q_disp_expiry > Q_disp_entry`; PUT, se `<`; igualdade é empate.
  Resultado de referência: CALL vence se
  `P_ref_expiry > P_ref_entry`; PUT, se `<`.
- **C_div_disp:** custo líquido de virada de desfecho, em pp de
  acerto, ponderado pela distribuição de direção e tercil de
  volatilidade dos sinais primários da Etapa A (ou da Fase 4, se não
  houver Etapa A), conforme §4.4. Reportar também fração total de
  viradas `f_flip` e assimetria adversa `α_disp`.

A divergência exibida mede o que a tela mostra contra a referência.
Ela **não** é, sozinha, o custo operacional: a Policy oficial
registra que, em discrepância terminal×servidor, vale o servidor.

### 4.3 Estimandos de divergência efetiva

Sobre as operações demo executadas e reconciliadas:

- `d_eff_entry = ln(P_broker_entry / P_ref_entry_sinal)`, onde
  `P_ref_entry_sinal` é o open de referência da entrada do sinal.
- `d_eff_expiry = ln(P_broker_expiry / P_ref_expiry_sinal)`.
- Discrepância de execução:
  `x_entry = ln(P_broker_entry / Q_disp_click)` quando `Q_disp_click`
  existir, e `x_expiry = ln(P_broker_expiry / Q_disp_expiry_op)`,
  onde `Q_disp_expiry_op` é a cotação exibida lida na expiração da
  operação.
- **C_div_eff:** fração adversa menos favorável de viradas entre o
  desfecho efetivo da corretora e o desfecho de referência do mesmo
  sinal, em pp, com `α_eff` correspondente. Inclui latência humana e
  de processamento realizadas; latência realizada não é somada de
  novo em nenhum termo.
- Latências decompostas: decisão→clique, clique→aceite (se houver
  timestamp) e decisão→aceite; mediana e p95.

A divergência efetiva é a quantidade operacionalmente relevante,
mas sua amostra é a das operações executadas em sessão — muito menor
que a das observações pareadas. Por isso ela entra no veredito pelo resíduo efetivo do estimador
decomposto do §9.1 e pela publicação do §4.4, não como estimativa
isolada fingindo precisão.

### 4.4 C_div operacional que entra no veredito

**C_div_op** é estimado por bootstrap pareado (§5.3) assim:

1. Reamostrar sessões inteiras da Etapa C, preservando observações
   pareadas e operações executadas de cada sessão.
2. Para cada observação pareada, construir preços pseudo-efetivos
   `Q*_entry = Q_disp_entry · exp(x_entry*)` e
   `Q*_expiry = Q_disp_expiry · exp(x_expiry*)`, sorteando o par
   `(x_entry*, x_expiry*)` das operações executadas ETH da amostra
   reamostrada, estratificado por tercil de volatilidade quando
   houver ao menos 10 operações no estrato; caso contrário, do
   conjunto ETH completo. Operações BTC servem só como sensibilidade
   de mecânica, nunca para o C_div_op primário.
3. Calcular o desfecho pseudo-efetivo e o de referência para CALL e
   PUT; ponderar pelas proporções de direção dos sinais primários
   dentro do tercil de volatilidade correspondente e reponderar os
   tercis para a distribuição dos sinais primários.
4. `C_div_op = 100 × (f_adversa − f_favorável)`, em pp.

C_div_op, C_div_disp, C_div_eff, `f_flip` e `α` são calculados e
publicados com intervalos pelo método do §5.3/§4.7. C_div_op **não
é veto por precisão**: nenhum limite superior fixo de C_div_op é
exigido para declarar oportunidade. Permanece o bloqueio por
medição: se o limite **inferior** unilateral de 95% de C_div_op
superar 3 pp, oportunidade verdadeira não pode ser declarada nesta
fase (divergência provadamente acima do limiar), sem que isso,
sozinho, refute a hipótese. A incerteza de C_div_op entra no
intervalo do EV_op pelo estimador decomposto do §9.1; nenhum dos
estimandos acima substitui C_div_op na publicação.

### 4.5 Margem total medida

`M_total = 2 pp + max(0, U_final de C_div_op) + C_payout + C_lat_t+1`

- 2 pp: resíduo fixo do plano.
- `U_final`: limite superior do §4.7 (bootstrap com piso exato);
  margem calculada com intervalo artificialmente estreito é proibida.
- `C_payout = 100 × max(0, p*(q_p10_adj_inf) − p*(q_nominal))`, onde
  `p*(q) = 1/(1+q)`, `q_nominal` é a mediana do payout máximo
  exibido nas observações pareadas ETH e `q_p10_adj_inf` é o limite
  inferior de 95% do q_p10 ajustado definido no §5.1.
- `C_lat_t+1`: estresse prospectivo de deslocar a entrada de
  referência dos sinais do forward em +1 candle M1; termo igual ao
  limite superior unilateral de 95% da perda de acerto nesse
  estresse, em pp, calculado por bootstrap em blocos de 7 dias sobre
  os sinais do forward. É estresse para C-OP4/M_total, não medição;
  a latência realizada já está em C_div_eff/C-OP3.

M_total continua calculado e publicado como sensibilidade
(C-OP4), **sem critério de aprovação associado**: nenhum limite
fixo de M_total é exigido para declarar oportunidade. O termo
`U_final` acima segue o método de intervalo publicado do §4.7,
para que a sensibilidade não seja calculada com intervalo
artificialmente estreito.

### 4.6 Se só uma divergência for mensurável

Os pisos de estimabilidade do C-OP3 (§9.1) são: **≥ 900
observações pareadas válidas, ≥ 50 sessões e ≥ 30 operações ETH
válidas reconciliadas**. Abaixo de qualquer piso, C-OP3 não é
estimável e vale o teto de veredito do §9.3.

- **Só exibida mensurável** (sem operações executadas suficientes ou
  sem strike/liquidação): o resíduo efetivo não é estimável e o
  piso de operações não é cumprido. Resultado máximo: eficácia em
  referência + divergência exibida descritiva. Veredito da fase:
  **sem evidência suficiente** operacional. Nunca declarar
  oportunidade só com preço de tela.
- **Só efetiva mensurável** (sem grade de observações pareadas): o
  piso de observações pareadas não é cumprido e a decomposição do
  §9.1 não é estimável. C_div_eff é reportado descritivamente com
  seu intervalo pelo método do §4.7; veredito máximo **sem
  evidência suficiente** operacional. Estimar todo o custo só das
  operações executadas não é critério nesta fase (poder de 3–15%
  nas simulações da análise).
- **Nenhuma mensurável / Etapa C não autorizada:** EV operacional
  não é estimável; vale o §9.3.
- Observações pareadas válidas < 900, sessões < 50 ou operações
  ETH válidas < 30 ao fim do teto do §6.3: Etapa C **inconclusiva
  por amostra** para fins operacionais; C-OP3 não é estimável.
  Imprecisão de C_div_op acima dos pisos, isolada, **não** encerra a
  Etapa C como inconclusiva: a incerteza entra no IC do EV_op
  (§4.7, §9.1).

### 4.7 Método de intervalo publicado de C_div_op e referência de precisão

O gargalo de precisão de C_div_op é a amostra de operações ETH
executadas, que alimenta a discrepância efetiva `x` do §4.4. Sem
operações efetivas suficientes, nenhum bootstrap — com qualquer
número de réplicas — sustenta um limite superior estreito. Na V2,
o critério de precisão e o piso `n_eff ≥ 99` **deixam de ser
condição de aprovação** e passam a ser o método de intervalo
publicado de C_div_op e a referência de precisão reportada. A
incerteza assim medida entra no IC do EV_op (§9.1), em vez de ser
comparada a um limiar fixo inalcançável no teto de coleta.

**Evento adverso e contagens.** Para cada operação ETH válida e
reconciliada, `a_i = 1` se o desfecho efetivo da corretora for pior
que o desfecho de referência do mesmo sinal (ganho→empate/perda ou
empate→perda), e `a_i = 0` caso contrário; `k_adv = Σ a_i` sobre as
`n` operações válidas. Viradas favoráveis `k_fav` são contadas e
reportadas, mas **não** geram crédito no piso abaixo: como o custo
líquido satisfaz `f_adversa − f_favorável ≤ f_adversa`, um limite
superior válido para a fração adversa é, conservadoramente, um
limite superior para o custo líquido. O piso é, por construção,
conservador; a estimativa pontual e o bootstrap continuam usando o
líquido.

**Número efetivo de operações.** Operações da mesma sessão
compartilham regime, payout e condições de execução, e suas
expirações se sobrepõem; não são independentes. Com tamanhos de
cluster `m_j` (operações válidas por sessão) e tamanho médio
ponderado `m* = Σ m_j² / Σ m_j`:

```
DEFF  = 1 + (m* − 1) · ρ
n_eff = n / DEFF
```

`ρ` é a correlação intra-sessão (ICC) de `a_i`, estimada por ANOVA
de um fator (método dos momentos) sobre as sessões com ao menos uma
operação válida. Como eventos adversos são raros e o ICC estimado é
instável com poucos eventos, vale o piso conservador pré-declarado
`ρ_usado = min(0,50; max(ρ_estimado; 0,10))`; se `k_adv + k_fav < 5`,
`ρ_estimado` é considerado não estimável e usa-se `ρ_usado = 0,30`.
À frequência esperada de ≈ 0,6 sinal ETH por sessão (§6.3),
`m* ≈ 1,3` e o DEFF esperado fica entre ≈ 1,03 e ≈ 1,10; o valor
realizado é o que entra no critério, reportado com `n`, `m*` e `ρ`.

**Piso exato de incerteza e regra de combinação.** O limite
superior publicado de C_div_op é:

```
U_piso  = 100 × Beta⁻¹(0,95; k_eff + 1, n_eff − k_eff),  k_eff = k_adv / DEFF
U_final = max(U_bootstrap, U_piso)
```

onde `U_bootstrap` é o percentil 95 do bootstrap pareado do §4.4 e
`Beta⁻¹` é o quantil da distribuição Beta — a forma generalizada do
limite exato unilateral de Clopper-Pearson (idêntica ao exato quando
`DEFF = 1`). O bootstrap complementa, **nunca** produz limite
superior menor que `U_piso`. Com zero eventos adversos,
`U_piso = 100 × (1 − 0,05^(1/n_eff))`: vale ≈ 9,5 pp com
`n_eff = 30` (o mínimo antigo, insuficiente), ≈ 6,2 pp com
`n_eff = 47` e só atinge 3 pp com
`n_eff ≥ ln(0,05)/ln(0,97) ≈ 98,4`, ou seja, **99 operações
efetivas com zero eventos adversos**.

**Dimensionamento.** `n_eff` mínimo para `U_piso ≤ 3 pp`, por taxa
adversa observada (contagem contínua `k = taxa × n_eff`; com
contagens inteiras os valores vizinhos são equivalentes — ex.:
`k_adv = 1` exige `n_eff ≥ 157`, `k_adv = 2` exige `≥ 208`):

| Taxa adversa observada | n_eff mínimo p/ U_piso ≤ 3 pp |
|---:|---:|
| 0% | 99 |
| 0,5% | ≈ 140 |
| 1,0% | ≈ 216 |
| 1,5% | ≈ 377 |
| 2,0% | ≈ 829 |

O valor `n_eff ≥ 99` permanece registrado como **referência de
precisão**: é o tamanho efetivo a partir do qual um limite superior
de 3 pp seria sequer alcançável com zero eventos adversos. Ele
**não** é condição de aprovação na V2; os pisos que condicionam a
estimabilidade do C-OP3 são os do §4.6/§9.1.

**Coleta e teto.** A meta base e o teto do §6.3 não mudam (50
sessões base; teto de **78 sessões** a 3 × 90 min/semana, o mesmo
teto da extensão de q_p10 do §5.2). A única extensão permitida é a
de precisão de q_p10 (§5.2), decidida somente pela largura do IC,
nunca por resultado. Não há extensão para perseguir `n_eff ≥ 99`:
a precisão alcançada é reportada e sua incerteza entra no EV_op.

**Calendário honesto.** À frequência da Fase 4 (≈ 0,6 sinal ETH
elegível por sessão de 90 min; ≈ 1,8/semana), atingir `n_eff = 99`
com DEFF ≈ 1,10 exige ≈ 109 operações brutas ≈ **182 sessões ≈
61 semanas** — muito além do teto de 78 sessões (≈ 26 semanas), no
qual o esperado é ≈ 47 operações brutas e `n_eff ≈ 43`. Nesse
ponto, mesmo com zero eventos adversos, `U_piso ≈ 6,7 pp > 3 pp`.
Cenário central (taxa adversa 0,5–1,0%): `n_eff` de 140–216,
≈ 86–132 semanas. Cenário adverso (1,5–2,0%): `n_eff` de 377–829,
inatingível em coleta manual neste desenho. Conclusão declarada:
**sob a frequência esperada de sinais, um limite superior de
C_div_op ≤ 3 pp não é alcançável dentro do teto** — foi exatamente
por isso que o veto de precisão foi retirado na V2 (§0.3). A
largura honesta do intervalo publicado (≈ 6,7 pp de piso mesmo com
zero eventos no teto esperado) é carregada para dentro do IC do
EV_op; ela não é escondida, comparada a limiar fixo nem contornada
afrouxando método.

**Regra de leitura fechada.**

- **Bloqueio por medição:** limite **inferior** unilateral de 95%
  de C_div_op > 3 pp ⇒ oportunidade verdadeira não pode ser
  declarada nesta fase. É divergência provadamente acima do limiar,
  distinta de imprecisão; sozinha, não refuta a hipótese sem o EV
  operacional (§9.2).
- **Imprecisão publicada:** `U_final > 3 pp` com limite inferior
  ≤ 3 pp significa apenas que a amostra não prova divergência
  pequena — e, na V2, isso **não** encerra a Etapa C como
  inconclusiva se os pisos de estimabilidade do §9.1 forem
  cumpridos. A incerteza entra no IC do EV_op; se esse IC cruzar
  zero no teto, o desfecho é sem evidência suficiente (§9.2), sem
  prorrogação de coleta para "tentar de novo" dentro da Fase 5.
- Nunca se aprova por intervalo artificialmente estreito, por
  bootstrap sem piso, nem por extrapolação da divergência exibida.

A precisão de C_div_op é reportada com `n`, `n_eff`, `k_adv`,
`k_fav`, `U_piso`, `U_bootstrap` e `U_final`, ao lado do limite
inferior unilateral de 95% usado no bloqueio por medição.

## 5. q_p10, precisão estatística e bootstrap por sessões

### 5.1 Estimandos de payout

- **`q_offer_p10`:** percentil 10 do payout máximo exibido
  (`q_disp`) para ETH, expiração de 15 min, nas observações pareadas
  válidas. É o estimando primário de precisão, porque tem amostra da
  grade de observações.
- **`q_real_p10`:** percentil 10 de `K_real/100` entre operações demo
  ETH executadas com ganho (`K_real > 0`). É secundário e
  condicional a ganho; com a amostra executável em sessões, seu IC
  será largo e ele não sustenta sozinho o limiar.
- **Haircut de payout:** para operações ETH com ganho,
  `h = q_disp_entry − K_real/100`. Reportar mediana, p90 e limite
  superior unilateral de 95% de `h` por bootstrap de sessões.
- **`q_p10_adj = q_offer_p10 − max(0, limite superior 95% de h)`**:
  payout de pior decil ajustado pelo corte realizado observado. É
  este estimando que enfrenta o limiar de 0,75.

Frequências de recusa, cancelamento, payout cortado e suspensão são
reportadas por bloco de horário; operação recusada não entra em
`q_real_p10` nem é apagada do registro.

### 5.2 Precisão necessária e tamanho de amostra

O limiar é `q_p10_adj ≥ 0,75` (breakeven de 57,14% nesse payout).
Para que o limiar seja decidível, a precisão-alvo fechada é:

> **Meia-largura do IC95 de `q_offer_p10` ≤ 0,02** (2 pp de payout),
> estimada por bootstrap estratificado de sessões.

Justificativa: com meia-largura maior que 0,02, uma estimativa
pontual de 0,77 — já 2 pp acima do limiar — ainda cruzaria 0,75 e o
critério viraria loteria de amostragem; com 0,02, o desenho distingue
"claramente acima", "claramente abaixo" e "cruzando" sem fingir
precisão que a coleta manual não tem.

Dimensionamento analítico (aproximação por densidade no quantil,
`SE(q_p10) ≈ sqrt(0,1·0,9) / (f(q_p10)·sqrt(n_eff))`): se o payout
exibido tiver desvio-padrão de 0,05/0,075/0,10, o `n_eff` necessário
para meia-largura 0,02 é aproximadamente **71/158/281** observações
efetivas. Como observações dentro da sessão são correlacionadas
(payout pode ficar constante por blocos), o `n_eff` que vale é o
efetivo entre sessões, estimado pelo bootstrap — não as 900 linhas
brutas.

Regra fechada de coleta para q_p10:

- Meta base da Etapa C: **≥ 900 observações pareadas válidas em
  ≥ 50 sessões** (18 por sessão; 3 sessões/semana ⇒ ≈ 17 semanas).
- Ao atingir 50 sessões, calcular a meia-largura do IC95 de
  `q_offer_p10`. Se > 0,02, estender em blocos de 9 sessões
  (3 semanas), somente por precisão, até no máximo **78 sessões /
  1.404 observações / ≈ 26 semanas**. A extensão depende só da
  largura do IC, nunca de o estimador estar acima ou abaixo de 0,75.
- Se, no teto, a meia-largura continuar > 0,02, q_p10 é
  **inconclusivo por precisão** e o critério de payout não é
  cumprido.

Regra de decisão frente ao limiar 0,75, usando o IC95 de
`q_p10_adj`:

- **Passa:** limite inferior do IC95 ≥ 0,75.
- **Falha (payout inviável):** limite superior do IC95 < 0,75.
- **Cruza o limiar:** inconclusivo; após o teto de extensão, conta
  como critério **não cumprido** para declarar oportunidade e é
  reportado como "sem evidência suficiente" nesse critério — nunca
  arredondado para aprovação.

### 5.3 Bootstrap por blocos/sessões

Método primário para os estimandos descritivos da Etapa C (viés,
σ, quantis de |d|, `f_flip`, `α`, C_div_disp, C_div_eff, C_div_op
publicado, `q_offer_p10`, `q_real_p10`, haircut, latências), com as
restrições de validade abaixo para frações adversas raras e para o
EV_op:

- **Unidade de reamostragem:** a sessão inteira (todas as
  observações pareadas e operações executadas daquela sessão),
  preservando dependência intra-sessão, sobreposição de expirações e
  constância de payout dentro da sessão.
- **Estratificação:** reamostrar sessões com reposição dentro de cada
  estrato de bloco de horário local (06–10, 10–14, 14–18, 18–22,
  America/Rio_Branco), mantendo o número de sessões por estrato.
  Sessões de fim de semana são marcadas e sua proporção é preservada
  dentro do estrato quando houver ao menos 4 sessões de fim de
  semana no estrato; caso contrário, são reportadas separadamente.
- **Réplicas:** B = 20.000, seed fixa registrada no relatório de
  análise. Intervalos primários: percentil (2,5%/97,5% para IC95
  bilateral; percentil 95 para limites superiores unilaterais;
  percentil 5 para limites inferiores unilaterais).
- **Convergência/estabilidade:** dividir as réplicas em duas metades;
  se qualquer extremo decisório diferir entre metades por mais de
  0,1 pp (C_div/M_total) ou 0,001 (payout), aumentar para
  B = 50.000 com a mesma seed estendida e reportar o erro Monte
  Carlo dos extremos. Sem estabilidade, o estimando é inconclusivo.
- **Sensibilidades obrigatórias:** blocos de 2 sessões consecutivas e
  blocos de semana calendário; BCa quando computável. Divergência
  material entre primário e sensibilidades é reportada e o critério
  usa o resultado primário, sem escolher o mais favorável.
- **Piso exato sobre o bootstrap (§4.7):** para o C_div_op
  publicado, o limite superior é
  `U_final = max(U_bootstrap, U_piso)`, com `U_piso` o limite de
  Clopper-Pearson generalizado sobre o `n_eff` de operações do
  §4.7. Réplicas não criam observações independentes: com zero
  eventos adversos, o percentil do bootstrap pode colapsar perto de
  zero e **não** pode ser reportado como limite superior sem o piso
  ao lado.
- **Bootstrap percentil/BCa não é método decisório para fração
  adversa nem para o EV_op:** as simulações da análise (Anexo B)
  mediram cobertura de 12–89% do limite superior unilateral de 95%
  da fração adversa nestes tamanhos, com colapso para zero quando
  não há eventos adversos. Onde esse colapso pode ocorrer, valem o
  piso exato acima, a camada paramétrica Beta de Jeffreys e a
  posterior hierárquica beta-binomial do estimador decomposto do
  §9.1 — métodos com cobertura demonstrada ≥ 98% na grade simulada
  (conservadores, não exatos sob agrupamento).
- **Limitação I-69:** o bootstrap do projeto já mostrou cobertura
  abaixo do nominal em outro contexto (0,868 contra 0,90). Portanto,
  ICs deste pré-registro são tratados como aproximações com limitação
  declarada: nenhum critério passa por margem menor que o erro Monte
  Carlo somado à instabilidade entre sensibilidades, e o relatório
  final deve repetir a limitação. Isso não reabre a Fase 3; apenas
  impede tratar o IC nominal como calibrado.

Para a Etapa B, EV_ref e calibração usam bootstrap em blocos móveis
de 7 dias calendário sobre os sinais primários, B = 20.000, mesma
regra de estabilidade. O teste sequencial de eficácia (§7) é o
guardião do alfa; o bootstrap é estimação, não segundo teste
escolhido a posteriori.

## 6. Etapas, portões e calendário

### 6.1 Etapa A — triagem histórica redesenhada

Executa somente com autorização separada. Coleta Coinbase ETH-USD M1
da janela do §2.3 (BTC só para secundárias descritivas, se
autorizado), paginação de 300 candles/requisição, pausa ≥ 0,15 s,
parada imediata em HTTP 429, manifesto com SHA-256 por arquivo,
origem e horário de coleta registrados.

Qualidade fechada: ≥ 99,9% dos minutos da janela presentes; lacuna na
janela de indicadores, entre decisão e entrada ou entre entrada e
expiração ⇒ sinal descartado e registrado, sem interpolação; candle
de volume zero é sinalizado e não gera sinal primário na grade
afetada. Completude abaixo de 99,9% ⇒ Etapa A inconclusiva por
dados, sem troca de janela.

Análise idêntica ao desenho primário: grade de 5 min, janela trailing
de 300 candles, entrada open `t+1`, expiração 15 min, payout de
cenário 0,80 para EV_ref, R1 circular com `min_shift = 3` grades,
100.000 simulações, seed fixa registrada, binomial contra breakeven
sobre n_eff apenas como secundário, Brier descritivo. Metades
temporais fechadas: [2023-11-05, 2024-11-05) e
[2024-11-05, 2025-11-05). Reportar também por tercil de volatilidade
realizada M1.

Tamanho esperado se a frequência da Fase 4 se repetir
(9,4 sinais/dia; divisor de dependência ≈ 1,11): ≈ 6.850 sinais
brutos e n_eff ≈ 6.160 em 731 dias. Poder aproximado do teste
binomial de referência nesse n_eff: EV +4,4% ⇒ 98,7%; +3% ⇒ 83,9%;
+2% ⇒ 54,3%; +1% ⇒ 22,0%. Frequência real pode diferir por regime;
o portão não muda por causa disso.

**Portão de saída da Etapa A (fechado):**

- **Continua** para B (e C, se autorizada): EV_ref pontual > 0 a
  payout 0,80 **e** p_R1 < 0,05 **e** nenhuma metade temporal
  responde por > 70% do lucro bruto acumulado **e** n_eff ≥ 1.000.
- **Encerra a hipótese como refutada em referência:** IC95 bilateral
  do EV_ref (bootstrap em blocos de 7 dias) inteiramente < 0, ou
  EV_ref pontual ≤ −2%/trade.
- **Inconclusivo:** qualquer outro resultado, incluindo n_eff <
  1.000 ou qualidade insuficiente. Default fechado: **parar**.
  Continuar exige decisão explícita registrada de Kauã/Atlas
  assumindo o custo do forward com probabilidade a priori menor;
  sem essa decisão, a Fase 5 termina em "sem evidência suficiente"
  ou "refutado", conforme o caso.

A Etapa A não prova nada sobre corretora nem sobre o futuro. Ela só
evita gastar cerca de um ano de forward numa hipótese que o histórico
anterior ao holdout já refuta.

### 6.2 Etapa B — forward paper em referência

Executa somente com autorização separada, após portão da Etapa A ou
decisão explícita de caminho exclusivamente forward.

- Motor congelado (§8) rodando 24/7 sobre Coinbase ETH-USD M1 ao
  vivo; candle incompleto nunca gera sinal; decisão registrada antes
  do desfecho no registry append-only com hash-chain, incluindo
  AGUARDAR, motivos, probabilidade, qualidade, payout de cenário
  0,80 e hash de congelamento.
- Desfecho reconciliado depois, em registro novo ligado ao
  `decision_id`, sem edição retroativa.
- **Alvo fechado: n_eff = 2.551 sinais primários elegíveis.**
  Frequência esperada da Fase 4: 9,4 sinais/dia, 8,4 efetivos/dia ⇒
  ≈ 302 dias. Se a frequência real divergir, o alvo continua sendo
  n_eff, não o calendário.
- **Teto de calendário: 18 meses** desde o primeiro sinal forward.
  Sem atingir n_eff = 2.551 e sem parada válida por eficácia ou
  futilidade, a Etapa B fecha como sem poder ⇒ "sem evidência
  suficiente", sem prorrogação automática.
- Qualidade mensal obrigatória, sem teste de eficácia fora dos
  marcos do §7: completude ≥ 99% dos minutos; 100% das decisões
  registradas antes do desfecho; desvio de relógio < 1 s; falha de
  coleta vira AGUARDAR rotulado por qualidade. Mês com completude
  < 95% é marcado degradado e estratificado, nunca apagado.
- Âncora externa periódica do registry (hash final + contagem em
  commit semanal), fechando a limitação conhecida de truncamento de
  sufixo da hash-chain.

### 6.3 Etapa C — observação manual da corretora em demo

Executa somente se §3.2 for cumprido e houver autorização separada.
Começa por C0 (2–3 sessões de reconhecimento, já sob a autorização
formal): confirmar instrumento ETH correspondente, existência de
expiração de 15 min, campos exibidos no histórico, fuso/offset da
plataforma e comportamento do payout exibido. Se não houver
expiração de 15 min para o instrumento, ou o instrumento for OTC
incompatível com a hipótese, a etapa para e volta para decisão — não
se troca ativo, expiração ou hipótese para caber na plataforma sem
novo pré-registro.

Desenho fechado:

- **3 sessões/semana × 90 min** de janela de entrada, em blocos de
  horário locais rotativos pré-declarados antes do início, cobrindo
  06–10, 10–14, 14–18 e 18–22 (America/Rio_Branco), com sessões de
  fim de semana incluídas na rotação. A escala de sessões é fixada
  antes da primeira sessão; troca de horário por conveniência é
  registrada como desvio, e sessão perdida não é substituída por
  horário escolhido após ver o mercado.
- Observações pareadas na grade de 5 min: 18 entradas por sessão
  (minutos 0, 5, …, 85), com leitura de expiração 15 min depois de
  cada uma; presença total pode chegar a 105 min por sessão.
- Operações demo: somente sinais primários elegíveis ETH dentro da
  janela, permitidos pelo risco, executados manualmente pelo Kauã.
  BTC pode ser executado nas mesmas sessões somente para mecânica de
  execução, se não competir com um sinal ETH simultâneo; BTC não
  entra em q_p10, C_div_op nem na hipótese.
- Meta base: **≥ 900 observações pareadas válidas, ≥ 50 sessões,
  ≥ 8 semanas corridas, ≥ 8 sessões por bloco de horário** e, para
  a estimabilidade operacional, os pisos do §4.6/§9.1: **≥ 30
  operações ETH válidas reconciliadas** (além das ≥ 900 pareadas e
  ≥ 50 sessões acima). O antigo piso de precisão `n_eff ≥ 99` não é
  mais meta nem condição de aprovação (§4.7); a precisão alcançada
  é reportada e entra no IC do EV_op. Extensão somente pela regra
  de precisão de q_p10 (§5.2), dentro do teto de **78 sessões**; se
  algum piso de estimabilidade não for atingido no teto, C-OP3 não
  é estimável e vale o teto de veredito do §9.3.
- Controles: formulário com validação de formato/faixas;
  reconciliação semanal com o histórico da plataforma; conferência
  aritmética de saldo/K; auditoria por print de ≥ 20% das operações
  quando prints forem autorizados; taxa de erro de campo auditada
  < 0,5%; reconciliação ≥ 95% das operações; desvio de relógio < 1 s
  em ≥ 95% das sessões. Falha persistente pausa a coleta para
  correção do protocolo, sem descartar dados já coletados.
- Prints e formulário são material privado do Kauã, fora de
  repositório público. O relatório usa agregados e estimativas, não
  dados identificáveis da conta.

Expectativa honesta de carga: à frequência da Fase 4, uma sessão de
90 min contém em média ≈ 0,6 sinal ETH e ≈ 1,2 sinal ETH+BTC. No
teto de 78 sessões o esperado é ≈ 47 operações ETH brutas
(`n_eff ≈ 43`): acima do piso de estimabilidade de 30 operações,
mas com incerteza de divergência larga, que entra integralmente no
IC do EV_op. O poder operacional resultante é o declarado no
§0.3/§7.3 — inconclusão continua provável. Não atingir piso de
estimabilidade, ou o IC do EV_op cruzar zero no teto, leva a
**sem evidência suficiente**, não a afrouxar critério, prorrogar o
teto ou aprovar por intervalo estreito.

### 6.4 Etapa D — veredito combinado

Após B fechar (alvo, eficácia, futilidade ou teto) e C fechar,
inconcluir ou ser declarada não executável, a Etapa D avalia o
C-OP3 **uma única vez** e aplica os critérios do §9 em até
2 semanas de análise. Não há olhares interinos no EV_op antes
disso, para não gastar alfa fora do desenho sequencial da Etapa B.
Nenhum dado novo entra depois do fechamento de B/C para "melhorar"
o veredito.

## 7. Teste sequencial, poder e futilidade

### 7.1 Estatística primária de referência

Para os sinais primários do forward, com payout de cenário 0,80 e
empate devolvendo stake, o EV_ref por operação é
`EV_ref = 1,8 · p_cond − 1` na aproximação sem empates, onde
`p_cond` é a taxa de acerto condicional. O teste sequencial usa a
estatística Z padronizada do EV_ref acumulado sobre n_eff, com H0:
EV_ref ≤ 0 (equivalentemente `p_cond ≤ 1/1,8 = 55,56%` no cenário
sem empates). Empates são reportados e a sensibilidade empate=perda
acompanha todo marco.

### 7.2 Marcos e fronteiras O'Brien-Fleming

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
em referência; a Etapa C ainda precisa fechar para o veredito
operacional. Fora dos marcos, é proibido testar eficácia para
decidir continuar, parar, trocar qualquer coisa ou comunicar
"tendência de resultado". Relatórios mensais tratam só de qualidade,
frequência e calibração descritiva sem teste de eficácia.

### 7.3 Poder declarado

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

Esse é o poder em preço de referência (Etapa B). O poder
**operacional** do critério principal C-OP3, que ainda carrega a
incerteza de divergência/resíduo/payout da Etapa C, é menor:
**37–55% para EV_op de +4,4%** e **14–16% para +2%** no teto de
coleta, com falso positivo de 1,9–3,8% sob EV_op = 0 — números
condicionais aos cenários simulados da análise (Anexo B), não
garantias universais. Se a divergência exibida capturar menos do
custo do que o hipotetizado nas simulações, o poder realizado cai;
só os dados da Etapa C dirão. O desfecho inconclusivo continua
bastante provável.

O desenho detecta vantagem grande. Vantagem pequena e real
provavelmente termina em "sem evidência suficiente". Detectar
EV +2% com 80% de poder exigiria cerca de 12.343 observações
efetivas (V2.2), fora do escopo aprovado. O EV pontual de +6,0% da
Fase 4 não é usado para dimensionar nada, por winner's curse.

### 7.4 Futilidade e dano de processo

- **Futilidade:** nos marcos de 50% e 75%, se o poder condicional
  sob a tendência observada para cruzar a fronteira final for
  < 10%, a Etapa B para como futilidade. Aproximadamente, isso
  corresponde a Z < 0,58 no marco de 50% e Z < 0,94 no marco de 75%;
  a fórmula de poder condicional registrada no código de análise é a
  que vale, com os valores reportados. Parada por futilidade não
  infla alfa e produz "sem evidência suficiente (futilidade)",
  salvo se o critério de refutação do §9.2 também for cumprido.
- **Dano de processo:** decisão registrada depois do desfecho,
  mudança de código/configuração sem nova versão, lacuna de registro
  ou quebra de hash-chain pausa a etapa até auditoria. Dados do
  período violado são marcados e excluídos da amostra confirmatória
  por esta regra prévia, com o fato e o tamanho da exclusão
  reportados. Exclusão silenciosa de período desfavorável é
  proibida; exclusão por violação documentada é obrigatória.

## 8. Congelamento, hash, ledger e baselines

### 8.1 Hash de congelamento

O congelamento cobre o pacote `binary/` inteiro no HEAD `d011499` e a
configuração canônica da hipótese. Algoritmo: SHA-256 sobre um
manifesto UTF-8 com uma linha `HEAD d011499`, uma linha
`<caminho> <sha256-do-arquivo>` para cada `binary/*.py` em ordem
lexicográfica e uma linha `CONFIG_JSON <json canônico com chaves
ordenadas e separadores compactos>`, terminando com quebra de linha.

**Hash de congelamento da Fase 5:**
`c24ca800f010b9776fb7331db5f6ca1e5dc0f7a7ad9f5a593ac276bb48cd0c7d`

Configuração canônica congelada:

```json
{"asset":"ETH-USD","decision_grid_minutes":5,"decision_rule":"close do candle t; grade alinhada a epoch UTC multiplo de 300s","engine":{"divergence_margin":0.02,"expiry_minutes":15,"margin_base":0.03,"min_strength":0.15,"quality":{"max_stale_seconds":120,"min_candles":60,"recent_gap_lookback_seconds":3600},"register_risk_decision":true,"risk_limits":{"block_extreme_volatility":true,"context_divergence_er":0.5,"cooldown_seconds":900,"max_consecutive_losses":3,"max_decisions_per_day":20,"max_stale_seconds":120.0,"min_payout":0.7},"tie_is_loss":false,"warmup_candles":60},"entry_rule":"open do candle t+1","expiry_minutes":15,"expiry_rule":"close do candle M1 que termina em entry_ts+900s","probability_estimator":{"min_n_eff":30.0,"overlap_divisor":1.11,"z":1.96},"reference_source":"Coinbase Exchange public candles ETH-USD granularity=60","strategy":{"family":"reversao","name":"mean_reversion_bollinger_rsi","params":{"num_std":2.0,"period":20,"rsi_high":70.0,"rsi_low":30.0,"rsi_period":14}},"trailing_candles":300}
```

Reprodução, a partir da raiz do repositório no commit `d011499`:

```bash
python3 - <<'PY'
import hashlib, json, pathlib
root = pathlib.Path('.')
config = json.loads('''{"asset":"ETH-USD","decision_grid_minutes":5,"decision_rule":"close do candle t; grade alinhada a epoch UTC multiplo de 300s","engine":{"divergence_margin":0.02,"expiry_minutes":15,"margin_base":0.03,"min_strength":0.15,"quality":{"max_stale_seconds":120,"min_candles":60,"recent_gap_lookback_seconds":3600},"register_risk_decision":true,"risk_limits":{"block_extreme_volatility":true,"context_divergence_er":0.5,"cooldown_seconds":900,"max_consecutive_losses":3,"max_decisions_per_day":20,"max_stale_seconds":120.0,"min_payout":0.7},"tie_is_loss":false,"warmup_candles":60},"entry_rule":"open do candle t+1","expiry_minutes":15,"expiry_rule":"close do candle M1 que termina em entry_ts+900s","probability_estimator":{"min_n_eff":30.0,"overlap_divisor":1.11,"z":1.96},"reference_source":"Coinbase Exchange public candles ETH-USD granularity=60","strategy":{"family":"reversao","name":"mean_reversion_bollinger_rsi","params":{"num_std":2.0,"period":20,"rsi_high":70.0,"rsi_low":30.0,"rsi_period":14}},"trailing_candles":300}''')
lines = ['HEAD d011499']
for p in sorted((root / 'binary').glob('*.py')):
    lines.append(f"{p.as_posix()} {hashlib.sha256(p.read_bytes()).hexdigest()}")
lines.append('CONFIG_JSON ' + json.dumps(
    config, ensure_ascii=False, sort_keys=True, separators=(',', ':')))
manifest = '\n'.join(lines) + '\n'
print(manifest)
print(hashlib.sha256(manifest.encode()).hexdigest())
PY
```

Qualquer alteração em `binary/*.py` ou na configuração acima é nova
versão: exige novo pré-registro, novo hash e reinício do relógio de
validação. Dados coletados sob versão anterior viram desenvolvimento
rotulado e não somam à amostra confirmatória da nova versão. Código
de coleta/análise criado depois deste pré-registro não pode alterar
a semântica congelada; ele é revisado contra este documento antes de
rodar sobre dados da fase.

### 8.2 Registro antes do desfecho

Toda decisão da grade — sinal primário, AGUARDAR do motor e AGUARDAR
por qualidade — é registrada antes do desfecho com timestamp,
direção/motivos, probabilidade e IC quando houver, qualidade, payout
de cenário, versão e hash de congelamento. Desfecho, operação demo e
correções entram como registros novos ligados por `decision_id`;
nenhum registro é editado ou apagado.

### 8.3 Baselines e sensibilidades obrigatórias

Acompanham A, B e D, sem poder de aprovar nada: sempre-CALL,
sempre-PUT, aleatório com seed fixa registrada, momentum simples da
Fase 4; payout em grade 0,70–0,90 e payout medido; empate=perda;
estresse de entrada t+1; estratificação por tercil de volatilidade,
bloco de horário e direção. Secundária excelente vira hipótese para
fase futura com pré-registro próprio, nunca promoção retroativa.

### 8.4 Ledger de valores-p

Todo cálculo de valor-p da Fase 5 — primário, interino, secundário,
exploratório, por metade, regime, horário ou sensibilidade — é
registrado no ledger append-only com contexto, método, amostra,
seed quando houver e hash de congelamento. Exploração fora deste
pré-registro é rotulada exploratória e não sustenta alegação.

## 9. Critérios completos de desfecho

### 9.1 Estimador operacional primário (C-OP3)

O EV operacional é estimado por decomposição, com B = 20.000
tiragens e seed registrada:

```
EV_op = (p_ref − c_disp − c_x) · (1 + q) − 1
```

onde:

1. `p_ref` vem do bootstrap em blocos móveis de 7 dias dos sinais
   primários do forward (Etapa B);
2. `c_disp` é o custo líquido de virada da divergência **exibida**,
   estimado das observações pareadas ponderadas por direção/tercil
   de volatilidade dos sinais, com incerteza por bootstrap
   estratificado de sessões (§5.3) acrescido de camada paramétrica
   Beta de Jeffreys sobre a fração adversa efetiva das pareadas —
   para não colapsar com zero viradas;
3. `c_x` é o resíduo exibido→efetivo, com posterior hierárquica
   beta-binomial (grade sobre `p_adv` e ICC `ρ`, prior de Jeffreys
   em `p_adv`, uniforme em `ρ`) sobre as operações executadas, e
   Beta de Jeffreys para a fração favorável;
4. `q` vem das tiragens do payout oferecido nas observações
   pareadas, ajustado pelo haircut realizado (§5.1).

Latência realizada está dentro de `c_x` e não é somada de novo; o
estresse t+1 permanece exclusivo do C-OP4. As Etapas B e C são
amostras independentes; nenhuma fonte de incerteza é contada duas
vezes nem omitida: referência, divergência exibida, resíduo efetivo
e payout entram todos nas tiragens. O método de intervalo é o
validado por cobertura nas simulações da análise (Anexo B);
bootstrap por sessões percentil/BCa **não** é usado onde colapsa
com zero eventos (§5.3).

**Pisos de estimabilidade:** ≥ 900 observações pareadas válidas,
≥ 50 sessões e ≥ 30 operações ETH válidas reconciliadas. Abaixo de
qualquer piso, C-OP3 não é estimável e vale o teto de veredito do
§9.3. C-OP3 é avaliado **uma única vez**, após o fechamento das
Etapas B e C. Sensibilidades obrigatórias ao lado do primário:
empate=perda, blocos de 2 sessões/semana, BTC só mecânica, C-OP4
com M_total publicado.

Se a Etapa C não existir ou não cumprir os pisos, C-OP3 não é
estimável e nenhum substituto por margem presumida pode ocupar o
lugar dele.

### 9.2 Desfechos

**Oportunidade verdadeira (condições demo medidas)** somente se
todos os critérios abaixo forem cumpridos simultaneamente:

1. **Eficácia em referência:** fronteira sequencial do §7.2 cruzada
   em marco válido, com alvo ou parada por eficácia.
2. **Eficácia operacional C-OP3 (critério principal):** limite
   **inferior unilateral de 95%** (percentil 5 das tiragens) do
   EV_op > 0, pelo estimador decomposto do §9.1. C-OP4 é reportado
   ao lado como sensibilidade.
3. **Calibração:** no forward, Brier skill score contra climatologia
   > 0, **ECE ≤ 0,03** com bins fixos de probabilidade prevista
   [0; 0,50), [0,50; 0,55), [0,55; 0,60), [0,60; 0,65), [0,65; 1],
   e inclinação de calibração entre 0,8 e 1,25.
4. **Divergência publicada, sem veto de precisão:** C_div_op e
   M_total calculados e publicados com intervalos honestos
   (§4.4–§4.5, §4.7), e **bloqueio por medição** não disparado —
   limite inferior unilateral de 95% de C_div_op ≤ 3 pp. Nenhum
   limite superior fixo de C_div_op ou de M_total é exigido.
5. **Payout:** regra do §5.2 cumprida com limite inferior do IC95 de
   `q_p10_adj` ≥ **0,75**.
6. **Qualidade/protocolo:** portões de B e C cumpridos, zero
   violações não resolvidas, ledger completo e íntegro, hash de
   congelamento conferindo do início ao fim.
7. **Robustez:** EV_ref pontual positivo em ao menos 2 dos 3 tercis
   de volatilidade do forward e nenhum mês responde por > 50% do
   lucro bruto acumulado.

Significado fechado: evidência estatística de EV positivo líquido
dos custos medidos **em demo**, para esta estratégia/ativo/
expiração/período. Não autoriza dinheiro real, não garante live,
não se estende a outras estratégias e não é promessa de lucro.

**Refutado** se qualquer um ocorrer:

- Etapa A encerra a hipótese pelo portão do §6.1; ou
- limite superior unilateral de 95% do EV_op < 0; ou
- limite superior do IC95 do EV_ref no fechamento de B < 0; ou
- payout/divergência medidos tornam o EV operacional negativo mesmo
  sob o limite superior do EV_ref, pela combinação do §9.1.

Divergência acima do limiar, sozinha (bloqueio por medição do
§4.4), não refuta a hipótese sem o EV operacional.

Hipótese refutada é arquivada com registro completo. Não se tenta
salvá-la com parâmetro, ativo, expiração ou filtro novos dentro da
Fase 5.

**Sem evidência suficiente** é todo o resto: futilidade, teto de
calendário sem poder, Etapa A inconclusiva sem decisão de continuar,
Etapa C não autorizada/inconclusiva ou pisos de estimabilidade do
§9.1 não cumpridos, bloqueio por medição de divergência (§4.4) sem
critério de refutação cumprido, calibração insuficiente, IC do
EV_op cruzando zero no teto de coleta, qualidade insuficiente ou
critério de robustez não cumprido sem refutação. Sem prorrogação de
coleta para "tentar de novo" dentro da Fase 5. O motor permanece em
AGUARDAR para esta hipótese. "Sem evidência" não é "quase aprovado".

### 9.3 Efeito da ausência da Etapa C

Sem Etapa C executada com os pisos de estimabilidade do §9.1
cumpridos — por falta de autorização clara, negativa, ambiguidade,
silêncio, amostra insuficiente ou inviabilidade do instrumento —
**oportunidade verdadeira é impossível de declarar nesta fase**,
qualquer que seja o resultado em referência. O veredito máximo é:

- "eficácia em referência demonstrada, sem evidência operacional",
  classificado como **sem evidência suficiente** para a pergunta da
  Fase 5; ou
- "refutado" se um critério de refutação em referência for cumprido.

Redesenhar a fase sem Etapa C, trocar a fonte de preços da corretora
ou aceitar margem presumida exige novo pré-registro e autorização
separada. Nenhuma dessas trocas pode ser feita depois de ver o
resultado do forward.

## 10. Calendário honesto

| Etapa | Duração fechada de desenho | Dependência |
|---|---:|---|
| Esclarecimento Olymp Trade | tempo de resposta da corretora; sem prazo presumido | Envio pelo Kauã |
| A — triagem histórica redesenhada | 1–2 semanas | Autorização separada |
| C0 — reconhecimento demo | 2–3 sessões | Autorização clara §3 + autorização separada |
| B — forward paper | ≈ 302 dias esperados até n_eff 2.551; teto 18 meses | Portão de A ou decisão forward-only + autorização |
| C — observação demo | ≈ 17 semanas base; até ≈ 26 semanas (78 sessões) só por precisão de q_p10 (§5.2); pisos de estimabilidade do §9.1 esperados dentro do teto, com incerteza de divergência larga entrando no IC do EV_op — poder operacional de 37–55% a EV_op +4,4% (§7.3), inconclusão provável | C0 aprovado; em paralelo com B |
| D — veredito | 2 semanas após B/C fecharem | B e C fechadas/inconclusivas/não executáveis |

Caminho crítico: Etapa B. Veredito cerca de 12 meses após autorizar
o forward, se a frequência se repetir e não houver parada antecipada
válida. Quem autorizar a execução aprova esse calendário e os
poderes do §7.3 — referência e operacional — sem redução posterior
para acelerar.

## 11. Governança, autorizações e limites

### 11.1 Papéis

- **Kauã:** autoridade final; envia o esclarecimento à Olymp Trade da
  própria conta; autoriza cada etapa separadamente; executa
  pessoalmente as sessões demo e o registro manual.
- **Atlas:** liderança técnica; revisa este pré-registro, relatórios
  de portão e o veredito; palavra final sobre critérios estatísticos.
- **Debi:** implementação de coleta/análise sob autorização,
  integridade dos registros, relatórios de qualidade/portão e
  conferência do hash; não altera critério, parâmetro ou limiar sem
  decisão registrada e novo pré-registro quando exigido.

### 11.2 Pontos de autorização separados

Nenhuma autorização cobre a seguinte:

1. Aprovar este pré-registro V2 — **aprovado pelo Atlas/Kauã em
   11/12/2026** quanto ao desenho e à mudança metodológica (§0.3).
   Esta aprovação não autoriza nenhum dos itens 2–6.
2. Enviar o esclarecimento à Olymp Trade (ato do Kauã).
3. Autorizar a Etapa A (coleta histórica Coinbase + triagem).
4. Autorizar o início da Etapa B (forward paper).
5. Autorizar C0 e a Etapa C, somente após autorização clara da
   corretora (§3.2).
6. Autorizar a análise/veredito da Etapa D e qualquer consequência.

Este documento, sozinho, não autoriza nenhum dos itens 2–6.

### 11.2.1 Congelamento do desenho

Registrada esta V2, o desenho da Fase 5 está **congelado**: sem
nova sequência de revisões secundárias, sem ajuste de critério,
limiar, método de intervalo ou teto por conveniência. O desenho só
é reaberto diante de **defeito material comprovado**, com decisão
registrada de Kauã/Atlas e nova versão do pré-registro antes de
qualquer execução afetada. Dados coletados sob versão anterior
viram desenvolvimento rotulado e não somam à amostra confirmatória
de uma eventual nova versão (§8.1).

### 11.3 Limites permanentes

Sem dinheiro real. Sem ordens automatizadas. Sem automação sobre a
plataforma da corretora em nenhuma forma: sem OCR de coleta, sem
leitura automatizada de navegador logado, sem API não oficial, sem
engenharia reversa, sem compartilhar credencial/sessão. Sem acesso
ao holdout protegido. Sem alteração autônoma de estratégia,
parâmetro, critério ou limiar. Sem apagar ou reescrever registro
desfavorável. Sem prometer vantagem em comunicação interna ou
externa. Qualquer sinal de restrição da plataforma pausa a Etapa C
imediatamente e volta para decisão.

### 11.4 Riscos residuais declarados

Demo pode diferir de live em feed, payout e liquidação; o veredito
vale só para condições demo medidas. Regime e payout podem mudar
durante a coleta longa; estratificações e critérios de robustez
mitigam, não eliminam. Erro humano de transcrição é controlado, não
zerado. Bootstrap tem limitação de cobertura conhecida (§5.3); o
método decisório do EV_op é o validado por simulação na grade
declarada, e fora dela a cobertura não está demonstrada. Cauda
adversa não amostrada em 78 sessões e mudança de regime de
divergência/payout não são resolvidos por este desenho; o veredito
vale para o período e as condições demo medidas.
Winner's curse permanece: a hipótese foi selecionada por parecer boa
em 45 dias, e o desenho inteiro existe para não transformar isso em
autoengano.

## Anexo A — Texto exato da solicitação à Olymp Trade

Enviar pelo Kauã, da própria conta, por canal oficial. Não anexar
credenciais, documentos ou dados de conta além do que o próprio canal
oficial já associa à sessão dele.

### A.1 Português

**Assunto:** Esclarecimento sobre registro manual e armazenamento
privado de observações da conta demo

Olá, equipe Olymp Trade.

Sou cliente e uso a conta demo para praticar e testar estratégias.
Antes de iniciar um estudo pessoal de longo prazo, peço um
esclarecimento formal, por escrito, sobre o que é permitido.

Pretendo, somente na minha conta demo e de forma totalmente manual:

1. observar, em sessões programadas de até 90 minutos, 3 vezes por
   semana, os preços exibidos na tela e o payout máximo exibido para
   um instrumento e uma expiração;
2. anotar manualmente esses valores, com data e hora, em um arquivo
   privado meu (planilha/documento separado da plataforma);
3. quando eu abrir uma operação demo manualmente, anotar também o
   preço de abertura, o preço de fechamento/liquidação, o payout
   exibido antes da entrada, o resultado e o horário;
4. tirar prints manuais ocasionais das minhas próprias operações demo
   apenas para conferir minhas anotações;
5. guardar essas anotações de forma privada, por meses, somente para
   minha análise pessoal de desempenho e de qualidade de execução.

Não usarei robôs, algoritmos automatizados, OCR, scripts, extensões,
APIs não oficiais nem qualquer automação para coletar dados ou abrir
operações. Não compartilharei minha senha ou sessão com terceiros.
Não publicarei, venderei nem redistribuirei os dados coletados. O
acesso às anotações ficará limitado a mim e às minhas ferramentas/
assistentes privados de análise, sem uso comercial ou divulgação.

Perguntas:

1. Esse registro manual e esse armazenamento privado em arquivo
   separado são permitidos pelas regras da Olymp Trade, inclusive
   considerando a cláusula 10.6 do Service Agreement?
2. Há alguma condição, limite de frequência, limite de retenção ou
   campo que eu não deva registrar?
3. Prints manuais das minhas próprias operações demo, só para
   conferência privada, são permitidos?
4. A resposta vale igualmente para a conta demo e para observações
   de preços/payouts exibidos, e não apenas para o histórico das
   minhas operações?

Peço, por favor, uma resposta clara de "permitido" ou "não
permitido" para cada item, com as condições aplicáveis. Se algo não
for permitido, seguirei exatamente a orientação de vocês.

Obrigado.

### A.2 English

**Subject:** Clarification on manually recording and privately
storing demo account observations

Hello Olymp Trade team.

I am a client and I use the demo account to practice and test
strategies. Before starting a long-term personal study, I would like
a formal written clarification on what is allowed.

I intend to do the following only on my demo account and entirely
manually:

1. observe, in scheduled sessions of up to 90 minutes, 3 times per
   week, the prices displayed on screen and the maximum payout
   displayed for one instrument and one expiration;
2. manually write down those values, with date and time, in my own
   private file (a spreadsheet/document separate from the platform);
3. when I manually open a demo trade, also write down the opening
   price, closing/settlement price, payout displayed before entry,
   result, and time;
4. occasionally take manual screenshots of my own demo trades only
   to check my notes;
5. keep these notes privately, for months, solely for my personal
   analysis of performance and execution quality.

I will not use robots, automated algorithms, OCR, scripts,
extensions, unofficial APIs, or any automation to collect data or
open trades. I will not share my password or session with third
parties. I will not publish, sell, or redistribute the collected
data. Access to the notes will be limited to me and my private
analysis tools/assistants, with no commercial use or disclosure.

Questions:

1. Are this manual recording and this private storage in a separate
   file allowed under Olymp Trade rules, including considering
   clause 10.6 of the Service Agreement?
2. Is there any condition, frequency limit, retention limit, or
   field I should not record?
3. Are manual screenshots of my own demo trades, only for private
   checking, allowed?
4. Does the answer apply equally to the demo account and to
   observations of displayed prices/payouts, and not only to the
   history of my own trades?

Please provide a clear "allowed" or "not allowed" answer for each
item, with any applicable conditions. If something is not allowed, I
will follow your guidance exactly.

Thank you.

## Anexo B — Rastreabilidade

- Plano aprovado em princípio: `docs/FASE5_PLANO_EXECUCAO.md`
  (`d011499`). Este pré-registro resolve os três pontos pedidos pelo
  Atlas e pode divergir do plano onde eles exigiram: janela da Etapa
  A redesenhada (§2), Etapa C condicionada a autorização formal
  (§3), divergência exibida/efetiva separada (§4), precisão de q_p10
  e bootstrap por sessões (§5).
- Fase 4: `docs/RELATORIO_FINAL_FASE4.md`,
  `docs/FASE4_PRE_REGISTRO.md`, `docs/FASE4_RESULTADOS_EXPERIMENTO.md`
  (ETH reversão 15 min: n = 422, n_eff = 380, win rate 58,9%,
  EV +6,0% a payout 0,80, p Holm = 0,024, Brier 0,246).
- Poder/margem: `docs/PROPOSTA_ORION_OPCOES_BINARIAS_V2.2.md`
  (2.551 efetivas para EV +4,4%; grade por EV; C-OP3/C-OP4 e
  C_lat somente como estresse t+1 em C-OP4).
- Holdout, somente metadados: `docs/FASE1_DESENHO_TECNICO.md` §5.4,
  `docs/DIAGNOSTICO_REGIME_PRE_REGISTRO.md`,
  `docs/FASE3_I33_PRE_REGISTRO.md`,
  `docs/FASE4_ARQUITETURA_TECNICA.md` §4.2.1. Conteúdo do holdout não
  acessado.
- Fontes oficiais externas consultadas em 11/12/2026: Service
  Agreement Part 1 e páginas oficiais de ajuda citadas no §3.1.
  Nenhuma fonte secundária foi usada como premissa de permissão.
- Cálculos deste documento (fronteiras sequenciais, poder, precisão
  de q_p10, tamanhos esperados) são analíticos/de desenho sobre os
  números publicados da Fase 4 e da V2.2. Nenhum dado novo foi
  coletado, nenhum teste histórico foi executado e nenhum código do
  motor foi alterado na preparação deste pré-registro.
- **V1 preservada:** `docs/FASE5_PRE_REGISTRO.md` (`05a2284` +
  emenda `a53d289`), intacta. Esta V2 registra a mudança
  metodológica aprovada pelo Atlas/Kauã em 11/12/2026 (§0.3) e é o
  documento vigente; em caso de divergência entre V1 e V2, vale a
  V2.
- **Análise e simulações da mudança:**
  `docs/FASE5_ANALISE_EV_OPERACIONAL.md` (commit `c844420`), com
  script `docs/fase5_analise/sim_cobertura_ev.py`, **seed
  20261211**, saídas `docs/fase5_analise/cobertura.csv` e
  `docs/fase5_analise/poder_ev.csv` e logs
  `docs/fase5_analise/sim_log.txt`/`sim_log_ev.txt`. Comandos de
  reprodução:
  `python3 docs/fase5_analise/sim_cobertura_ev.py --reps-cob 1000 --reps-ev 4000`
  e
  `python3 docs/fase5_analise/sim_cobertura_ev.py --reps-cob 0 --reps-ev 4000`
  (a segunda execução regenera `poder_ev.csv` com as variantes de
  Jeffreys; `cobertura.csv` é da primeira). Cobertura, poder e
  falso positivo citados nesta V2 são condicionais aos cenários e
  hipóteses de desenho declarados na análise.
