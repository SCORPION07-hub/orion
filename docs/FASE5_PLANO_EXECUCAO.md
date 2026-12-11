# ORION — Plano de execução da Fase 5

**Status: PLANO. Este documento não autoriza execução, coleta, acesso a
corretora nem validação.** Ele existe para ser aprovado, corrigido ou
rejeitado por Kauã/Atlas antes de qualquer passo. Cada etapa descrita
exige autorização separada (§7).

**Decisão que origina o plano** (Atlas, repassada por Kauã em
11/12/2026): primeiro preparar o plano de execução da Fase 5 —
identificando como obter dados reais da corretora e como validar o
motor sem distorcer os resultados — e só depois executar com critérios
fechados.

> "O ORION já aprendeu a dizer quando não operar. Agora precisamos
> descobrir, com evidências, se ele também consegue identificar quando
> existe uma oportunidade verdadeira." — Atlas

**Base factual:** `docs/RELATORIO_FINAL_FASE4.md`,
`docs/FASE4_PRE_REGISTRO.md`, `docs/FASE4_RESULTADOS_EXPERIMENTO.md`,
`docs/FASE4_DADOS_M1.md`,
`docs/PROPOSTA_ORION_OPCOES_BINARIAS_V2.2.md`,
`docs/AUDITORIA_AMPLIACAO_ORION.md` §2.2,
`docs/RELATORIO_ENCERRAMENTO_FASE3.md`. Branch `fase4-motor-binario`,
HEAD `12da2c5`. Holdout protegido (`storage/history_4y/`) fora de
todas as etapas.

---

## Resumo executivo

A Fase 4 aprovou o motor tecnicamente e **não demonstrou
rentabilidade**: 24/24 testes pré-registrados em AGUARDAR. A única
hipótese não refutada é **reversão à média (Bollinger+RSI)**, com o
melhor resultado em **ETH, expiração 15 min** (EV pontual +6,0%/trade a
payout 0,80, win rate 58,9%, p Holm = 0,024, mas n_eff = 380, muito
abaixo do piso de poder 2.551, e ci_low = 53,9% < 60,6% exigidos).

A Fase 5 proposta tem quatro etapas com portões numéricos fechados:

| Etapa | O que é | Duração estimada | Pergunta que responde |
|---|---|---|---|
| **A** | Teste confirmatório em histórico M1 estendido (24 meses intocados, preço de referência Coinbase) | 1–2 semanas | A hipótese sobrevive fora dos 45 dias que a geraram? |
| **B** | Forward paper 24/7 em preço de referência, motor congelado, registro antes do desfecho | ~10 meses até n_eff = 2.551 | Há vantagem em dados futuros, sem olhar para trás? |
| **C** | Observação manual da corretora em conta demo (divergência, payout real, latência, mecânica) | 10–17 semanas de sessões, em paralelo com B | Quanto a corretora cobra da vantagem de referência? |
| **D** | Veredito combinado com critérios fechados | 2 semanas após B+C | Existe oportunidade verdadeira, sim/não/sem evidência? |

Três fatos que moldam o plano inteiro:

1. **Não existe API oficial da Olymp Trade** e os termos oficiais
   punem automação (§3.1, verificado diretamente nos documentos
   oficiais nesta preparação). A única via de dados da corretora
   compatível com os termos e com os limites do ORION é **observação
   manual pelo próprio Kauã na conta demo dele**, com registro
   estruturado. Captura automatizada, leitura via navegador logado e
   APIs não oficiais são avaliadas e **recomendadas contra** (§3.2).
2. **O calendário honesto é longo.** Com a frequência real de sinais
   da estratégia (ETH: 9,4 sinais/dia, 8,4 efetivos/dia em operação
   24/7), atingir o piso de poder de 2.551 observações efetivas leva
   **~302 dias** de forward contínuo — e isso só dá poder de 80% se a
   vantagem verdadeira for grande (EV ≈ +4,4%/trade). Para EV = +2%,
   o poder nesse tamanho é ~30% e o n necessário seria 12.343
   efetivas (~4 anos). A Etapa A existe exatamente para não gastar um
   ano de forward numa hipótese que o histórico intocado já refuta.
3. **Preço de referência ≠ preço da corretora, e a diferença é
   desconhecida.** Nenhum veredito de "oportunidade verdadeira" pode
   sair só da Etapa B. O veredito final (Etapa D) exige a margem de
   divergência **medida** na Etapa C, não o parâmetro declarado de
   hoje.

Nenhuma etapa promete vantagem. O resultado mais provável, a priori,
continua sendo "sem evidência" ou "refutado" — e o plano é desenhado
para que esses desfechos sejam conclusões legítimas e baratas, não
fracassos do processo.

---

## 1. Ponto de partida

### 1.1 O que a Fase 4 estabeleceu

- Motor binário A–J construído, auditado (0 críticos, 11 importantes
  corrigidos), suíte 1.255 testes OK. Decisão CALL/PUT/AGUARDAR com
  gate `ci_low > p* + margem`, risco obrigatório, registro
  append-only com hash-chain.
- Experimento pré-registrado: 24 testes (BTC/ETH × 4 estratégias ×
  expirações 5/10/15 min), dados Coinbase M1 de 45 dias
  ([2026-10-27, 2026-12-11) UTC, 64.800 candles/ativo, zero lacunas),
  walk-forward 5 folds com purge/embargo, Holm sobre a família.
- Tendência/momentum/Donchian perdem consistentemente em M1
  (EV −14% a −21%/trade a payout 0,80, piores que o aleatório).
  **Descartadas como candidatas**; não voltam na Fase 5 sem hipótese
  nova pré-registrada.
- Reversão à média (Bollinger 20/2σ + RSI 14 extremos): EV pontual
  positivo em 5/6 células; ETH 5 e 15 min com p Holm = 0,024. Sem
  poder (n_eff 380–462 ≪ 2.551) e sem calibração demonstrada
  (Brier ≈ 0,246–0,253).
- Frequência real da estratégia de reversão (grade de decisão de
  5 min, 24/7): ETH 422 sinais/45 dias = **9,4/dia**, n_eff/dia =
  **8,4** (divisor de dependência ≈ 1,11 a 15 min de expiração);
  BTC 462/45 = 10,3/dia, 9,2 efetivos/dia.
- Coinbase M1 tem profundidade histórica verificada desde 2015 (BTC)
  e 2016 (ETH), teto de 300 candles/requisição, sem chave
  (`docs/FASE4_DADOS_M1.md` §2). Histórico longo existe; qualidade e
  relevância de regime de anos antigos são outra questão (§5.2).
- Divergência referência×corretora, payout efetivo, latência e
  liquidação reais: **desconhecidos**. A margem atual do gate
  (`margin_base` 0,03 + `divergence_margin` 0,02 no motor; 0,05 no
  experimento) é parâmetro declarado, não medição.

### 1.2 A armadilha que o plano precisa evitar

A hipótese de reversão foi **selecionada porque pareceu boa** nos
45 dias. O EV pontual de +6,0% (ETH 15 min) é, por construção, uma
estimativa otimista do efeito verdadeiro (winner's curse): entre
24 células, a melhor tende a estar acima do seu valor real. Tratar
+6,0% como o efeito esperado para dimensionar a Fase 5 seria
autoengano. Por isso:

- O dimensionamento usa a grade de EV da V2.2 (+4,4% como âncora de
  poder, +2%/+1% como cenários realistas), nunca o +6,0% pontual.
- A Etapa A testa a hipótese em dados que **não participaram** da
  seleção. Como a seleção usou dados independentes dos da Etapa A, o
  teste confirmatório mantém seu alfa — mas a estimativa de efeito
  que vale é a da Etapa A em diante, não a dos 45 dias.
- Nenhum parâmetro da estratégia é reajustado em nenhuma etapa.
  Qualquer mudança = nova versão + novo pré-registro + relógio
  reiniciado (§5.1).

---

## 2. Hipótese primária e família de testes (fechadas a priori)

### 2.1 Hipótese primária única

> **H1:** A estratégia de reversão à média
> `mean_reversion_bollinger_rsi` exatamente como implementada e
> testada na Fase 4 — Bollinger período 20, 2σ; RSI Wilder 14,
> extremos 30/70; grade de decisão de 5 min; janela trailing de
> 300 candles; decisão no fechamento do candle t usando só dados
> ≤ t; entrada de referência no open de t+1 — aplicada a **ETH**
> (referência Coinbase ETH-USD) com **expiração de 15 minutos** tem
> valor esperado positivo por operação, líquido dos custos medidos
> da corretora (divergência, payout realizado, latência realizada).

Justificativa da escolha (a partir dos resultados da Fase 4, sem
reotimização): ETH 15 min é a célula com maior EV pontual (+6,0%),
win rate 58,9%, p Holm = 0,024, Brier 0,246 (< 0,25) e maioria de
folds acima do breakeven — a única que passou em todos os critérios
exceto poder e ci_low. A expiração de 15 min é também a hipótese
inicial original do projeto, não uma escolha posterior aos dados.
BTC e as expirações de 5/10 min **não** entram na família
confirmatória: são secundárias descritivas (§2.3).

### 2.2 Família confirmatória e alfa

- **Família confirmatória: m = 1 teste** (H1 acima). Um único teste
  primário dispensa correção por multiplicidade dentro da fase e
  maximiza poder — ao custo de não poder alegar nada sobre as outras
  células.
- **Alfa total: 0,05 unilateral** para o teste de EV primário,
  consistente com a convenção da V2.2 e da Fase 4, gasto ao longo das
  análises interinas da Etapa B por regra de gasto de alfa
  (§5.4). *Decisão para o Atlas:* se preferir alfa 0,025 unilateral
  (equivalente bilateral 0,05), o n_eff alvo sobe de 2.551 para
  **3.239** (+27%) e o forward de ~302 para ~384 dias. O plano
  recomenda manter 0,05 unilateral pela consistência com todo o
  desenho anterior, declarando-o explicitamente no pré-registro.
- A Etapa A é **triagem** (screening): seu resultado decide continuar
  ou parar, mas não é alegação confirmatória e não "gasta" nem
  "recicla" alfa da Etapa B. A alegação final, se houver, nasce do
  forward (B) combinado com a medição da corretora (C).
- **Ledger de valores-p:** todo cálculo de valor-p da Fase 5 —
  confirmatório, secundário, exploratório, por fold, por regime — é
  registrado no ledger append-only existente, com contexto. Exploração
  fora do pré-registro é rotulada exploratória e não sustenta
  alegação (regra herdada da Fase 4 e da ressalva I-73).

### 2.3 Secundárias (descritivas, sem alegação)

Registradas e reportadas, sem poder de aprovar nada: BTC reversão
15 min; ETH reversão 5/10 min; baselines (sempre-CALL, sempre-PUT,
aleatório com seed fixa, momentum simples) nas mesmas janelas;
estratificação por regime de volatilidade e por bloco de horário;
sensibilidade a payout (grade 0,70–0,90 e payout real registrado) e
a empate=perda. Se uma secundária parecer excelente, ela vira
hipótese para uma fase futura com pré-registro próprio — nunca
promovida retroativamente dentro da Fase 5.

---

## 3. Dados reais da corretora: como obter

### 3.1 Verificação documental — o que os termos oficiais dizem

Nesta preparação, os documentos oficiais foram **lidos diretamente**
na fonte (hub legal oficial da Olymp Trade), superando a limitação
registrada na auditoria de ampliação, onde as cláusulas vinham de
fonte secundária (BeCoin). Acessos em 11/12/2026:

- **Service Agreement, Part 1** (vigente desde 01/02/2017, atualizado
  em 01/03/2023): `olymptrade.com/pages/about/legal/service-agreement-part-one/`
- **Trading Transactions Policy, Part 1** (vigente desde 01/02/2017,
  atualizado em 01/12/2023):
  `olymptrade.com/pages/about/legal/trading-transactions-policy-part-one/`

O que está **verificado diretamente** e importa para o plano:

| Tema | O que o documento oficial estabelece |
|---|---|
| API oficial | **Nenhuma API pública oficial encontrada** (sem portal de desenvolvedor, chaves ou endpoints documentados). A Policy §2.1 diz que a interação cliente↔empresa, incluindo mensagens, é feita **exclusivamente via Trading Terminal**. |
| Automação | Service Agreement §8.3(b): o cliente responde por danos causados pelo uso de *"robotized and automated transaction algorithms and/or special software tools"* que violem integridade/honestidade/justiça. Sanções (§8.3–8.5): dedução dos danos da conta, bloqueio de transações, anulação de operações, encerramento do serviço com ou sem devolução de fundos, proibição de nova conta. |
| Feed de cotações | §1.4.3: o cliente não usará as características técnicas do sistema de atualização do feed de cotações nem erros/vulnerabilidades do terminal para extrair renda. Policy §1.4: a única fonte confiável do feed é o servidor da empresa; cotações no terminal podem não exibir todos os ticks; gráficos são indicativos; preço exibido = (ask+bid)/2; sem garantia de execução ao preço do gráfico. |
| Arquivamento de informações | §10.6: informações fornecidas pela empresa só podem ser usadas para as transações do acordo; o cliente **não tem direito de disseminar, alterar, complementar nem armazenar em arquivos separados**. Leitura literal é restritiva até para arquivamento sistemático de cotações (ver §3.3). |
| Senha/conta | §1.4.8 e §4.4.1: não transferir dados da conta/senha a terceiros. Qualquer ferramenta de terceiro logada na conta viola isto por construção. |
| Preço do ativo | §2.15: a taxa do ativo é **determinada unilateralmente pela empresa** com base em provedores de liquidez, bancos centrais e plataformas independentes (não nomeados). |
| OTC | §2.41 (confirmado no oficial; antes era fonte secundária): ativos OTC são **cotados pela própria empresa** a partir de fontes OTC; as operações **não são transmitidas a provedores de liquidez e são executadas por conta da empresa** — ela é fonte do preço e contraparte. |
| Liquidação | Policy §4.2: renda no fechamento = S×(100+K)/100, onde K é o **índice de rentabilidade dinâmico** da operação, entre −100 e +100, **sem exceder o máximo indicado antes da abertura**; K = 0 se a cotação final for igual à da abertura (**empate devolve o stake — confirmado no oficial**); K pode variar até o fechamento conforme cotação, volatilidade e expiração. Ou seja: o payout realizado pode ser **menor** que o máximo exibido antes da entrada — registrar os dois (§3.3). |
| Execução | Policy §1.7: ordem executada aos **últimos preços cotados no servidor** no momento do recebimento; cada operação recebe código de identificação. §2.3: processamento normalmente 0–5 s. §3.6: pedido pode ser cancelado se houver **mudança significativa da taxa** entre envio e processamento. §1.5: cotação fora de mercado pode ter o resultado cancelado. |
| Situações excepcionais | Policy §6.2–6.3 (confirmado no oficial): em torno de indicadores macro, decisões de bancos centrais, volatilidade rápida etc., a empresa pode **reduzir índices de rentabilidade, rejeitar pedidos, restringir frequência, limitar expirações e suspender** a negociação total ou parcialmente. Recusa/suspensão e payout cortado são categorias de dado, não ruído. |
| Discrepância terminal×servidor | §8.7: em divergência entre terminal e servidor, vale o servidor. O preço que o Kauã lê na tela é uma aproximação do preço que liquida. |

O que **continua não verificado** (não usar como premissa):

- Se a conta **demo** usa exatamente o mesmo feed, os mesmos payouts
  e a mesma mecânica de liquidação da conta real. Fontes secundárias
  afirmam demo gratuita com 10.000 unidades virtuais recarregáveis e
  "condições reais de mercado" segundo a própria empresa, mas também
  registram payout de demo possivelmente diferente do status real.
  **Tratar demo como aproximação a validar (Etapa C0), não como
  sinônimo do live.** Todo veredito da Fase 5 vale, no máximo, para
  as condições medidas em demo.
- Qual instrumento da plataforma corresponde a "ETH" para fins do
  motor (ETH/USD regular ou variante OTC), quais expirações estão
  disponíveis para ele (15 min existe?), qual payout é exibido e o
  que o histórico da plataforma mostra por operação (strike, preço de
  liquidação, timestamps). Isso é a Etapa C0 (reconhecimento), não
  premissa.
- Nome de qualquer provedor de cotações, latência numérica do feed,
  regra tick-a-tick de liquidação. Não publicados.

### 3.2 Vias de obtenção avaliadas

| Via | Viabilidade | Qualidade do dado | Risco (ToS/conta/segurança) | Recomendação |
|---|---|---|---|---|
| **(a) Protocolo manual em conta demo** — Kauã opera/observa pessoalmente e registra em formulário estruturado | Alta: conta demo já existe e é usada por ele; nenhum software novo na plataforma | Média-alta para os campos que a plataforma exibe (strike, liquidação, payout, resultado no histórico); timestamps de tela têm precisão de segundos; erro de transcrição é o risco principal, mitigável (§3.3) | Baixo: é o uso normal da plataforma pelo próprio titular, sem automação. Ressalva literal do §10.6 sobre arquivar informações — mitigação: registrar o mínimo necessário (operações próprias + observações amostradas), sem coleta contínua de feed; opcionalmente pedir esclarecimento escrito ao suporte antes da Etapa C (§7) | **RECOMENDADA — via principal e única da Fase 5** |
| **(b) Captura de tela + OCR** da plataforma demo do Kauã | Média: OCR de preço/payout em layout variável é frágil; exige pipeline de captura contínua | Baixa-média: erros silenciosos de leitura (dígito trocado) contaminam exatamente as caudas que importam; timestamp da captura ≠ timestamp do servidor | Médio-alto: coleta automatizada sistemática de cotações tensiona §1.4.3/§10.6 e pode ser lida como "special software tools" (§8.3(b)), ainda que só observe. Print **manual**, tirado pelo Kauã para conferência de uma operação própria, é outra coisa — e entra no protocolo (a) como evidência | **Contra** como coleta; prints manuais de conferência, sim |
| **(c) Leitura automatizada via navegador logado** (DOM/websocket do terminal, só observação) | Tecnicamente possível, operacionalmente frágil (layout/protocolo mudam sem aviso) | Alta no papel (tick a tick), mas é o feed do terminal, que a Policy §1.4 declara não confiável/incompleto | **Alto:** automação sobre a conta logada é exatamente o padrão que §8.3(b) pune; compartilhar sessão/senha com ferramenta viola §4.4.1; detecção comportamental pode bloquear a conta do Kauã (inclusive a real, mesmo login). A distinção "só observar, não ordenar" não está escrita nos termos como porto seguro | **Contra. Fora da Fase 5** |
| **(d) APIs não oficiais / engenharia reversa de websocket** (bibliotecas comunitárias que imitam o app) | Existem bibliotecas de terceiros; instáveis, sem manutenção garantida | Desconhecida e não auditável; autenticam com credenciais/sessão do cliente | **Altíssimo:** violação direta dos termos, risco de banimento definitivo (§8.5/8.5.1), risco de segurança (entregar credencial a código de terceiro), e qualquer dado assim obtido nasce contaminado juridicamente para fins do projeto | **Contra, explicitamente. Não usar, não implementar contorno** |
| (e) Republicadores terceiros do feed (ex.: OTCharts) | Pago para acesso completo; cobertura focada em pares OTC | Não auditável; relógio e metodologia próprios; não é a conta do Kauã (sem payout/strike/liquidação das operações dele) | Baixo para a conta, mas o dado não prova nada sobre a execução real do Kauã | Contra como fonte de veredito; no máximo curiosidade exploratória rotulada, fora dos critérios |

Conclusão da seção: **a Fase 5 mede a corretora do único jeito
compatível com os termos e com os limites do ORION — o Kauã, na
conta demo dele, operando e registrando manualmente.** O custo dessa
escolha é velocidade (amostras pequenas, sessões humanas), e o plano
inteiro é dimensionado para essa realidade em vez de fingir o
contrário.

### 3.3 Protocolo manual recomendado (desenho)

**Princípio:** o motor decide e registra **antes**; o Kauã executa na
demo apenas sinais que caírem dentro das sessões programadas e
registra o que a plataforma fez. Fora de sessão, o forward paper
(Etapa B) segue sozinho em preço de referência — nenhum sinal é
"perdido" para a estatística de referência, e nenhum sinal fora de
sessão entra na amostra da corretora (sem viés de escolher os
convenientes: a janela de sessão é definida por horário, nunca por
resultado).

**Campos por operação demo executada** (formulário estruturado,
preenchido em duas passagens: entrada e fechamento):

| Campo | Fonte | Observação |
|---|---|---|
| `decision_id` | Motor (registry) | Liga a operação à decisão registrada antes do desfecho |
| Ativo/instrumento na plataforma | Tela | Nome exato exibido (ex.: ETH/USD ou variante OTC) |
| Direção (CALL/PUT), expiração escolhida | Kauã/motor | Expiração alvo 15 min; registrar a efetivamente aceita |
| Payout máximo exibido antes da entrada (%) | Tela | Policy §4.2: teto, não garantia |
| Timestamp da decisão (motor) | Registry | UTC, relógio sincronizado (§3.4) |
| Timestamp do clique de entrada | Kauã (relógio da sessão) | Precisão de 1 s |
| Timestamp de confirmação/aceite | Plataforma/histórico | Se exibido; senão, "não exibido" |
| Strike (preço de abertura da operação) | Plataforma/histórico | P2, o preço que vale |
| Cotação exibida no instante da decisão (se legível) | Tela | P2⁰ aproximado; separa divergência de latência (§4) |
| Preço de liquidação/expiração | Plataforma/histórico | P4 |
| K realizado (%) e resultado (ganho/perda/empate) | Histórico | Empate = K 0, stake devolvido |
| Stake demo e saldo antes/depois | Plataforma | Conferência aritmética do resultado |
| Recusa/cancelamento/mensagem de erro | Tela | Categoria própria (Policy §3.6/§6.3), nunca descartar em silêncio |
| Print manual de conferência | Kauã | Entrada e fechamento, quando viável |

**Campos por observação de cotação pareada** (sessões da Etapa C,
grade fixa de 5 min, independente de sinal): timestamp UTC,
instrumento, cotação exibida na plataforma, payout máximo exibido
para expiração de 15 min naquele instante, e — preenchidos depois,
automaticamente, a partir da Coinbase — preço de referência no mesmo
instante (P1) e 15 min depois (P3). Observação pareada não exige
operar; é o que viabiliza amostra de divergência em semanas, não
anos.

**Carga de trabalho realista:** sessão de 90 min gera 18 observações
pareadas (grade de 5 min) e, em média, 0,6 sinais primários ETH
(9,4/dia ÷ 24 × 1,5 h) — ou seja, a maioria das sessões terá zero ou
uma operação demo. Preenchimento: ~1 min por observação, ~3 min por
operação (duas passagens). Sessão completa ≈ 90 min de presença +
~20 min de registro/conferência. Ritmo proposto: **5 sessões/semana
em blocos de horário rotativos** (cobrir manhã/tarde/noite e, se
possível, fim de semana, quando ativos OTC têm comportamento
próprio) — decisão do Kauã (§8), com alternativa de 3/semana
alongando a Etapa C de ~10 para ~17 semanas.

**Controles de erro de transcrição:**

1. Formulário com validação de formato e faixas (preço > 0, payout
   0–100, timestamps monotônicos, direção/expiração de lista fechada).
2. Reconciliação semanal com o histórico da plataforma: toda operação
   registrada tem de existir no histórico com mesmo strike/resultado;
   divergência vira registro de correção append-only, nunca edição.
3. Conferência aritmética automática: saldo depois − saldo antes =
   resultado declarado; K realizado consistente com ganho/perda.
4. Amostra de auditoria: ≥ 20% das operações com print conferido por
   segunda leitura (Debi) contra o formulário.
5. Taxa de erro de campo auditada < 0,5% como critério de qualidade
   da Etapa C (§5.5); acima disso, a etapa pausa e o protocolo é
   corrigido antes de continuar (sem descartar dados já coletados —
   eles são marcados com a qualidade medida).

### 3.4 Timestamps, sincronização e latência

- Todos os timestamps do projeto em **UTC, precisão de 1 s** no
  registro manual e de 1 min na grade de candles de referência.
  Relógio do computador do Kauã sincronizado por NTP; desvio medido
  no início de cada sessão contra uma fonte de tempo e registrado
  (critério: |desvio| < 1 s; sessão com desvio maior é marcada e suas
  observações pareadas são estratificadas, não apagadas).
- O relógio da plataforma pode diferir do UTC e do relógio local: a
  Etapa C0 mede e registra o fuso/offset exibido pela plataforma.
  Nunca assumir que "o horário da tela" é UTC.
- **Latência decisão→entrada** decomposta em três trechos medidos por
  operação: decisão do motor → clique do Kauã (humana, dominante);
  clique → confirmação da plataforma (processamento, Policy §2.3:
  normalmente 0–5 s); e, quando a cotação da decisão (P2⁰) for
  legível, movimento de preço entre decisão e strike. Reportar
  mediana e p95 de cada trecho. A latência humana de segundos a
  dezenas de segundos é parte do sistema real que está sendo
  validado — não é defeito do protocolo; o estresse t+1 da V2.2
  continua como sensibilidade prospectiva separada.

---

## 4. Estudo de divergência referência × corretora

### 4.1 O que medir

Para cada observação pareada i (grade de 5 min nas sessões, mais
todas as operações demo executadas), com os quatro preços da V2.2:

- P1 = referência Coinbase no instante da observação/decisão;
  P2⁰ = cotação da corretora exibida nesse instante (quando legível);
  P2 = strike efetivo (operações executadas);
  P3 = referência 15 min depois; P4 = liquidação da corretora
  (operações) ou cotação exibida 15 min depois (observações).

Quantidades estimadas, todas com intervalo de confiança e n efetivo
declarado (observações dentro da mesma sessão são autocorrelacionadas;
o n que vale é o efetivo, estimado por blocos de sessão):

1. **Viés médio** de d = ln(P_corretora / P_referência), em bps,
   na entrada e na expiração separadamente.
2. **Dispersão** σ_d (desvio-padrão de d) e quantis |d| p50/p90/p99
   (caudas importam mais que a média para virada de desfecho).
3. **Assimetria por direção (α):** entre os desfechos que **viram**
   ao trocar referência por corretora (win_ref ≠ win_op na
   reavaliação pareada), fração adversa α = viradas contra o trader /
   viradas totais, por direção CALL/PUT.
4. **Custo de divergência em pp de acerto:**
   C_div = (p_ref − p_op) × 100 = f_adv − f_fav em pontos
   percentuais, estimado na reavaliação pareada de todas as
   observações/sinais com quatro preços. É este número — com seu
   limite superior de IC — que alimenta a margem (§4.3).
5. **Correlação com volatilidade:** σ_d e |d| estratificados por
   tercil de volatilidade realizada M1 (Coinbase) e por bloco de
   horário/dia da semana; correlação de Spearman reportada.
6. **Payout realizado:** distribuição do payout máximo exibido e do
   K realizado; q_p10 (10º percentil) para o termo C_payout;
   frequência de payout cortado/recusa/suspensão (categorias da
   Policy §6.3) por bloco de horário.
7. **Latência:** medianas e p95 dos trechos do §3.4.

### 4.2 Tamanho de amostra para precisão declarada

Cálculos analíticos (aproximação normal; declarados como desenho,
não medição). Para a fração de viradas f, a meia-largura do IC95 é
≈ 1,96·√(f(1−f)/n); para o viés médio, ≈ 1,96·σ_d/√n:

| Alvo de precisão | Hipótese | n necessário |
|---|---|---|
| f com meia-largura ≤ 1,5 pp | f = 5% | 812 |
| f com meia-largura ≤ 1,0 pp | f = 5% | 1.825 |
| Viés médio com meia-largura ≤ 1 bp | σ_d = 10 bps | 385 |
| Viés médio com meia-largura ≤ 1 bp | σ_d = 20 bps | 1.537 |
| σ_d com erro relativo ≤ 4% | — | ≈ 313 |
| σ_d com erro relativo ≤ 2,5% | — | 800 |

**Meta fechada da Etapa C: ≥ 900 observações pareadas válidas**
(≈ 50 sessões de 90 min na grade de 5 min), distribuídas em ≥ 40
sessões, ≥ 4 blocos de horário e ≥ 8 semanas corridas, **mais ≥ 60
operações demo executadas** (sinais de reversão ETH ou BTC dentro de
sessão; BTC entra só para mecânica/divergência, nunca para a
hipótese). Com 900 observações: f estimado a ±1,4 pp (se f = 5%),
viés a ±0,65 bp (se σ_d = 10 bps) ou ±1,3 bp (se σ_d = 20 bps),
σ_d a ±2,4% relativo — antes do desconto por autocorrelação intra-
sessão, que será estimado e reportado como n_eff. Se o n_eff final
ficar abaixo de 500, a etapa é declarada **inconclusiva por amostra**
e o veredito combinado não pode aprovar oportunidade (§5.6).

Estes números são o custo honesto da via manual. A alternativa
(coleta automatizada) foi rejeitada por risco de termos/conta
(§3.2), não por falta de vontade de amostra maior.

### 4.3 Da margem-parâmetro à margem-medida

Hoje o gate usa margem declarada (0,05 no experimento). Ao fim da
Etapa C, a margem total passa a ser **medida**, na decomposição da
V2.2 (§5):

**M_total = 2 pp (resíduo) + C_div^medido + C_payout + C_lat^{t+1}**

- C_div^medido = limite superior do IC95 de (f_adv − f_fav) em pp,
  da reavaliação pareada (inclui a latência realizada, como a V2.2
  demonstra — não somar latência realizada de novo).
- C_payout = p*(q_p10) − p*(q_nominal), com q_nominal = payout
  máximo mediano exibido e q_p10 o 10º percentil do K realizado
  positivo. Se o K realizado for sistematicamente menor que o máximo
  exibido, é aqui que isso aparece.
- C_lat^{t+1} = estresse prospectivo de deslocar todas as entradas
  do forward em +1 candle M1 em modo-referência (decisão do Atlas na
  V2.2: estresse, não medição; recalculado sobre as decisões do
  forward, não herdado).

**Critério de fechamento da Etapa C** (todos): meta de amostra do
§4.2 atingida ou inconclusividade declarada; taxa de erro de
transcrição auditada < 0,5%; reconciliação com histórico ≥ 95% das
operações demo (restante explicado); estimativas 1–7 do §4.1
reportadas com IC e n_eff; M_total medido calculado e congelado
para a Etapa D. Se **C_div^medido (limite superior) > 3 pp** ou
**M_total > 6 pp**, a conclusão registrada é que, no tamanho de
efeito plausível (win rate ~56–59%), a divergência consome a
vantagem de referência — a Etapa D não pode declarar oportunidade
verdadeira com esses números, e o caminho é encerrar ou redesenhar
com nova autorização, não afrouxar o limiar.

Nota de honestidade sobre o gate: com win rate verdadeiro de 58% e
n_eff = 2.551, o ci_low unilateral 95% esperado é ≈ 56,4% — abaixo
de p* + qualquer margem ≥ 1 pp a payout 0,80. Ou seja, o gate
`ci_low(p_ref) > p* + M_total` (formulação C-OP4) é quase
inalcançável para efeitos realistas, como a V2.2 já mostrava
(M_total ilustrativo de 14,2 pp sob hipóteses adversas ⇒ limiar de
69,8%). Por isso o **teste primário da Etapa D é sobre o EV
operacional** (formulação C-OP3: IC_inf(EV_op) > 0, com divergência,
payout e latência realizados dentro da estatística), e a formulação
C-OP4 entra como sensibilidade de estresse reportada, não como
portão. *Decisão para o Atlas confirmar* (§8): se ele preferir
C-OP4 como portão, o plano deve registrar que o desfecho esperado é
AGUARDAR quase certamente, qualquer que seja o sinal.

---

## 5. Validação forward sem distorção

### 5.1 Congelamento

Antes da Etapa B começar (e antes da Etapa A coletar qualquer dado):

- **Hash de congelamento** registrado em documento de pré-registro da
  Fase 5: commit do motor (`12da2c5` ou sucessor aprovado),
  parâmetros exatos da estratégia primária, grade de decisão, janela,
  regra de entrada/expiração, estimador de probabilidade e seus
  dados de calibração, margens, alfa, regra de gasto de alfa, n_eff
  alvo, critérios de parada e de veredito. O hash cobre código +
  configuração; qualquer alteração posterior é **nova versão**, exige
  novo pré-registro e **reinicia o relógio** da validação (dados
  anteriores viram desenvolvimento rotulado, nunca somam à amostra
  confirmatória da nova versão).
- Estimador de probabilidade calibrado **somente** com dados
  anteriores ao forward (45 dias da Fase 4 e, se a Etapa A for
  aprovada, o histórico estendido — declarado no pré-registro) e
  congelado junto. Recalibrar no forward é proibido; calibração é
  **medida** no forward, não ajustada nele.
- Registro de cada decisão **antes do desfecho**, no registry
  append-only com hash-chain existente: timestamp, ativo, direção ou
  AGUARDAR com motivos, probabilidade e IC, payout de cenário,
  qualidade dos dados, versão/hash do motor. Desfecho reconciliado
  depois, em registro novo ligado ao `decision_id`, sem edição
  retroativa. AGUARDAR também é registrado — a taxa de abstenção faz
  parte do resultado.
- Âncora externa periódica do registry (hash final + contagem
  publicados fora do arquivo, ex.: commit semanal no repositório),
  fechando a limitação conhecida de truncamento de sufixo da
  hash-chain (backlog da Fase 4).

### 5.2 Etapa A — histórico estendido em referência (triagem)

- **Período fechado a priori:** 24 meses imediatamente anteriores à
  janela da Fase 4, **[2024-10-27, 2026-10-27) UTC**, Coinbase M1
  ETH-USD (BTC coletado junto só para secundárias). Período intocado
  pelo projeto; não é o holdout protegido (que é outro dataset,
  spot, e continua fechado — sobreposição de calendário não é acesso
  ao holdout; se o Atlas discordar dessa leitura, a Etapa A cai e o
  plano segue só com forward, ao custo de ~1 ano a mais para a mesma
  informação).
- Coleta paginada conforme o método já validado (300 candles/req,
  pausa ≥ 0,15 s, parada em 429, manifesto com SHA-256): ~1.051.200
  candles/ativo, ~3.504 requisições/ativo, ordem de 1 h/ativo.
  Qualidade exigida: ≥ 99,9% dos minutos presentes, lacunas e
  volume-zero registrados e tratados pela regra pré-registrada
  (candle de volume zero não gera sinal; lacuna na janela de
  indicadores ou entre entrada e expiração ⇒ decisão AGUARDAR
  rotulada, nunca interpolação silenciosa).
- Análise exatamente como o experimento da Fase 4 (grade 5 min,
  entrada open t+1, expiração 15 min, walk-forward com
  purge/embargo, R1 circular, binomial vs breakeven sobre n_eff,
  Brier), família de triagem = 1 teste primário + secundárias
  descritivas. Tamanho esperado: ~6.850 sinais brutos, n_eff ≈ 6.160
  — poder ≈ 99% para EV +4,4%, ≈ 84% para EV +3%, ≈ 54% para
  EV +2% (aproximação da V2.2). Reportar também por ano e por tercil
  de volatilidade: vantagem concentrada num único regime/ano é
  sinal de fragilidade, não de edge.
- **Portão de saída da Etapa A (fechado):**
  - **Continua** para B/C se: EV_ref pontual (cenário payout 0,80)
    > 0 **e** p_R1 < 0,05 **e** nenhum ano isolado responde por
    > 70% do lucro bruto acumulado.
  - **Encerra a hipótese** (refutada em referência) se: IC95 do
    EV_ref inteiramente < 0, ou EV pontual ≤ −2%/trade.
  - **Inconclusivo** (EV > 0 mas p_R1 ≥ 0,05, ou concentração
    excessiva): default é **parar**; continuar exige decisão
    explícita registrada de Kauã/Atlas assumindo o custo do forward
    com probabilidade a priori menor.
- A Etapa A não prova nada sobre a corretora nem sobre o futuro:
  prova, no máximo, que a hipótese não era artefato dos 45 dias.
  Regime de 2024–2026 pode não se repetir; é triagem barata, não
  veredito.

### 5.3 Etapa B — forward paper em referência

- Motor congelado rodando 24/7 sobre Coinbase M1 ao vivo (API
  pública, polling econômico da grade de 5 min, candle corrente
  incompleto nunca gera sinal), decidindo e registrando antes do
  desfecho. Sem corretora, sem ordens, sem dinheiro — paper puro.
- **Alvo de amostra fechado: n_eff = 2.551** sinais primários
  (ETH reversão 15 min), esperado em **~302 dias** à frequência da
  Fase 4 (8,4 efetivos/dia). Se a frequência real divergir, o alvo
  continua sendo n_eff, não o calendário: o prazo estica ou encolhe,
  o critério não muda. Teto de calendário: se em **18 meses** o
  n_eff não atingir 2.551, a etapa fecha como **sem poder** e o
  veredito é "sem evidência suficiente", não prorrogação automática.
- Poder declarado a priori (alfa 0,05 unilateral, n_eff = 2.551):
  EV +4,4% ⇒ 80%; EV +3% ⇒ ~52%; EV +2% ⇒ ~30%; EV +1% ⇒ ~13%.
  Ou seja: o forward dimensionado detecta vantagem **grande**;
  vantagem pequena e real provavelmente terminará em "sem
  evidência" — e isso é o desenho honesto, não falha de execução.
  Detectar EV +2% com 80% de poder exigiria 12.343 efetivas
  (~4,0 anos a 8,4/dia), fora do escopo proposto.
- Qualidade monitorada mensalmente, com relatório: completude de
  candles ≥ 99% dos minutos; 100% das decisões registradas antes do
  desfecho; desvio de relógio < 1 s; falhas de coleta registradas
  como AGUARDAR por qualidade, nunca como ausência de sinal.
  Mês com completude < 95% é marcado como degradado e estratificado
  na análise (não apagado).

### 5.4 Sem optional stopping: gasto de alfa e paradas

- Análises interinas de eficácia **somente** nos marcos de informação
  pré-registrados: n_eff = 638 / 1.276 / 1.913 / 2.551
  (25/50/75/100% do alvo), com fronteiras de O'Brien-Fleming por
  gasto de alfa (Lan-DeMets) calculadas e **congeladas no
  pré-registro** antes do início. Fora desses marcos, ninguém olha
  o EV acumulado para decidir continuar/parar — relatórios mensais
  são só de qualidade/frequência/calibração descritiva, sem teste de
  eficácia.
- **Parada por futilidade:** no marco de 50% ou 75%, se o poder
  condicional (dado o EV observado até ali) para rejeitar H0 no
  alvo final for < 10%, a Etapa B para e o veredito é "sem evidência
  suficiente (futilidade)". Parada por futilidade não infla alfa.
- **Parada por dano de processo:** violação de protocolo (decisão
  registrada depois do desfecho, mudança de código sem nova versão,
  lacuna de registro) pausa a etapa até auditoria; dados do período
  violado são marcados e excluídos da amostra confirmatória por
  regra pré-registrada, com o fato reportado — nunca exclusão
  silenciosa de período desfavorável.
- Proibido: reajustar parâmetro, trocar ativo/expiração, "pausar em
  regime ruim" ou qualquer seleção posterior ao início. Regime é
  estratificação descritiva, não filtro novo.

### 5.5 Etapa C — observação da corretora em demo

Executa o protocolo do §3.3 e o estudo do §4, em paralelo com a
Etapa B (começa após a Etapa C0 de reconhecimento: 2–3 sessões para
confirmar instrumento ETH correspondente, disponibilidade de
expiração de 15 min, campos exibidos no histórico, fuso da
plataforma e comportamento do payout exibido — sem testar hipótese
nenhuma). Se a expiração de 15 min não existir para o instrumento,
ou o instrumento for OTC com comportamento incompatível, a etapa
**para e volta para decisão** — não se troca a hipótese para caber
na plataforma sem novo pré-registro.

Portões de qualidade da Etapa C: erro de transcrição auditado
< 0,5% dos campos; reconciliação ≥ 95%; desvio de relógio < 1 s em
≥ 95% das sessões; cobertura de blocos de horário conforme §4.2.
Falha persistente em qualquer portão pausa a coleta para correção
do protocolo.

### 5.6 Etapa D — veredito combinado (critérios fechados)

"Oportunidade verdadeira" só é declarada se **todos** os critérios
abaixo forem cumpridos. Qualquer um falhando ⇒ o veredito é um dos
outros dois, conforme a definição.

1. **Eficácia em referência:** teste primário da Etapa B rejeita
   H0: EV_ref ≤ 0 no alfa gasto acumulado (fronteira do marco final
   ou interino, §5.4), com n_eff alvo atingido ou parada por
   eficácia válida.
2. **Eficácia operacional:** estimador combinado de EV_op —
   desfechos do forward reavaliados com a distribuição medida de
   divergência/payout/latência da Etapa C, por bootstrap pareado
   sobre as duas amostras (método congelado no pré-registro) — com
   **IC95 inferior > 0**. Sensibilidade C-OP4
   (ci_low(p_ref) > p* + M_total medido) reportada ao lado.
3. **Calibração:** no forward, Brier skill score vs climatologia
   > 0, erro de calibração esperado (ECE) ≤ 0,03 e inclinação de
   calibração entre 0,8 e 1,25. Probabilidade que não calibra não
   sustenta gate de EV, mesmo com win rate alto.
4. **Divergência tolerável:** C_div^medido (limite superior IC95)
   ≤ 3 pp e M_total medido ≤ 6 pp (§4.3).
5. **Payout viável:** q_p10 do K realizado positivo ≥ 0,75
   (breakeven ≤ 57,1% no pior decil); abaixo disso, o custo
   estrutural exige win rate fora do plausível para esta estratégia.
6. **Qualidade e protocolo:** portões dos §5.3/§5.5 cumpridos, zero
   violações de protocolo não resolvidas, ledger de valores-p
   completo e íntegro.
7. **Robustez mínima:** EV_ref pontual positivo em pelo menos 2 dos
   3 tercis de volatilidade e sem dependência de um único mês
   (> 50% do lucro bruto num mês ⇒ falha).

Definições de desfecho:

- **Oportunidade verdadeira (condições demo medidas):** critérios
  1–7 cumpridos. Significa: há evidência estatística de EV positivo
  líquido dos custos medidos em demo, para esta estratégia/ativo/
  expiração, neste período. **Não** autoriza dinheiro real, não
  garante o live (payout/feed podem diferir) e não se estende a
  outras estratégias. Qualquer passo além exige autorização nova e
  específica.
- **Refutado:** IC95 do EV_op inteiramente < 0, ou Etapa A encerrou
  a hipótese, ou divergência/payout medidos tornam o EV operacional
  negativo mesmo sob o limite superior do EV_ref. A hipótese é
  arquivada com o registro completo; não se tenta salvá-la com
  parâmetro novo dentro da Fase 5.
- **Sem evidência suficiente:** todo o resto — poder não atingido,
  futilidade, inconclusividade da Etapa C, calibração insuficiente.
  O motor continua em AGUARDAR para esta hipótese. "Sem evidência"
  não é "quase aprovado": é o veredito final da fase, salvo nova
  autorização com desenho novo.

Baselines e sensibilidades acompanham o veredito (sempre-CALL/PUT,
aleatório, momentum; payout real registrado vs grade; empate=perda;
estresse t+1), para que um EV positivo não seja confundido com
direção do período ou com artefato de cenário de payout.

---

## 6. Governança, autorizações e riscos

### 6.1 Papéis

- **Kauã:** autoridade final; aprova o plano e cada autorização;
  opera pessoalmente a conta demo nas sessões da Etapa C e registra
  no formulário; decide ritmo de sessões dentro do desenho aprovado.
- **Atlas:** liderança técnica; revisa este plano, o pré-registro da
  Fase 5 e os relatórios de portão; palavra final sobre critérios
  estatísticos e sobre declarar ou não oportunidade verdadeira.
- **Debi:** implementação (coleta histórica, loop forward paper,
  formulário/validações, análises), integridade dos registros,
  relatórios de qualidade e de portão; não altera critério sem
  decisão registrada.

### 6.2 Pontos de autorização separados

Nenhuma autorização cobre a seguinte. Cada uma é um ato explícito de
Kauã (com revisão do Atlas nos itens técnicos):

1. **Aprovar este plano** (com as decisões do §8).
2. **Autorizar a Etapa A** (coleta histórica Coinbase + análise de
   triagem), após pré-registro commitado.
3. **Autorizar o início da Etapa B** (forward paper) e da **Etapa C**
   (sessões demo), após portão da Etapa A e congelamento registrado.
4. **Autorizar o veredito da Etapa D** e qualquer consequência dele.
   Dinheiro real, ordens automatizadas e acesso ao holdout **não**
   estão em nenhuma autorização desta fase e exigiriam decisão
   separada, fora deste plano.

### 6.3 Limites permanentes da Fase 5

Sem dinheiro real. Sem ordens automatizadas (o Kauã clica, ou não há
operação). Sem automação sobre a plataforma da corretora em nenhuma
forma (§3.2). Sem acesso ao holdout protegido. Sem alteração
autônoma de estratégia, parâmetro ou critério. Sem apagar ou
reescrever registro desfavorável. Sem prometer vantagem em nenhuma
comunicação — interna ou externa.

### 6.4 Riscos e mitigações

| Risco | Impacto | Mitigação no desenho |
|---|---|---|
| Termos da corretora / bloqueio de conta | Perda da conta do Kauã (demo e real, mesmo login); dados contaminados | Só via manual pelo titular; zero automação; registro mínimo necessário; esclarecimento escrito opcional ao suporte antes da Etapa C; parar imediatamente se a plataforma sinalizar qualquer restrição |
| Demo ≠ live (feed/payout/mecânica) | Veredito não transfere para dinheiro real | Veredito rotulado "condições demo medidas"; C0 documenta o que a demo mostra; nenhuma extrapolação no relatório final |
| Winner's curse / hipótese falsa | ~1 ano de forward para concluir "sem evidência" | Etapa A como triagem barata antes do forward; parada por futilidade; poder declarado por tamanho de efeito |
| Mudança de regime/payout durante a coleta longa | EV medido mistura regimes; payout cortado em eventos (Policy §6.3) | Estratificação por volatilidade/bloco; payout e recusas registrados por operação; critério de robustez §5.6.7; mudança estrutural da plataforma pausa e volta para decisão |
| Lacunas/falhas de coleta (Coinbase, VM, rede) | Amostra enviesada se falha correlacionar com volatilidade | Completude monitorada; falha = AGUARDAR rotulado; mês degradado estratificado; âncora externa do registry |
| Erro humano de transcrição | Divergência medida errada nas caudas | Validação de formulário, reconciliação com histórico, auditoria por print ≥ 20%, portão de erro < 0,5% |
| Hipóteses múltiplas disfarçadas (olhar secundárias, regimes, horários até achar algo) | Falso positivo com verniz de rigor | Família confirmatória m = 1; ledger de todos os valores-p; secundárias descritivas; promoção só com pré-registro novo |
| Optional stopping / pressão por resultado | Alfa real maior que o declarado | Marcos e fronteiras congelados; relatórios mensais sem eficácia; futilidade pré-definida |
| Cansaço do Kauã nas sessões | Etapa C incompleta ou enviesada para horários convenientes | Blocos rotativos definidos a priori; alternativa de ritmo menor com prazo maior declarada; inconclusividade por amostra é desfecho previsto, não vergonha |

---

## 7. Cronograma e esforço realistas

| Etapa | Duração | Esforço Debi | Esforço Kauã | Dependências |
|---|---|---|---|---|
| Aprovação do plano + pré-registro Fase 5 | 2–5 dias | Redação do pré-registro, congelamento, fronteiras de gasto de alfa | Decisões do §8 | Atlas revisar critérios |
| A — histórico estendido | 1–2 semanas | Coleta (~1 h/ativo de máquina), análise, relatório de portão | Leitura do relatório | Autorização 2; API Coinbase estável |
| C0 — reconhecimento demo | 2–3 sessões (1 semana) | Checklist e formulário | 2–3 sessões de ~1 h | Autorização 3; instrumento/expiração existirem |
| B — forward paper | ~10 meses até n_eff 2.551 (teto 18 meses) | Loop 24/7, monitoramento mensal de qualidade, marcos interinos | Nenhum rotineiro; leitura dos relatórios | Etapa A aprovada; VM/rede estáveis |
| C — observação corretora | ~10 semanas a 5 sessões/semana; ~17 a 3/semana | Validação/reconciliação semanal, estudo de divergência | Sessões de 90 min + ~20 min de registro (7,5 h/semana no ritmo cheio) | C0 aprovado; em paralelo com B |
| D — veredito combinado | 2 semanas | Estimador combinado, relatório final, auditoria dos registros | Decisão final com Atlas | B e C fechadas |

Caminho crítico: a Etapa B. Mesmo com tudo correndo bem, o veredito
final sai **cerca de 12 meses depois** da autorização do forward.
Quem aprovar este plano aprova esse calendário — ou reduz o alvo de
poder explicitamente, assumindo o poder menor no pré-registro
(ex.: n_eff = 1.000 em ~118 dias detecta EV +4,4% com poder de apenas
~45%; o plano **não** recomenda essa redução, apenas a registra como
opção consciente).

---

## 8. Decisões que Kauã/Atlas precisam tomar para aprovar o plano

1. **Aprovar a arquitetura em etapas A→B/C→D** e o papel da Etapa A
   como triagem (incluindo a leitura de que histórico M1 intocado de
   2024–2026 não é acesso ao holdout protegido).
2. **Hipótese primária única** ETH reversão 15 min, família m = 1,
   secundárias apenas descritivas.
3. **Alfa:** 0,05 unilateral (n_eff alvo 2.551, ~302 dias) ou 0,025
   unilateral (n_eff 3.239, ~384 dias).
4. **Via de dados da corretora:** protocolo manual em demo como via
   única; automação/OCR/navegador logado/API não oficial fora da
   fase. E se vale pedir esclarecimento escrito ao suporte da
   corretora sobre registro manual de observações antes da Etapa C.
5. **Ritmo de sessões do Kauã:** 5×90 min/semana (~10 semanas de
   Etapa C) ou 3×90 min/semana (~17 semanas), com blocos de horário
   rotativos.
6. **Teste primário operacional (C-OP3) vs gate C-OP4:** confirmar
   EV_op como critério e C-OP4 como sensibilidade, dado que o gate
   com margem medida é quase inalcançável para efeitos realistas
   (§4.3).
7. **Limiares propostos:** C_div ≤ 3 pp, M_total ≤ 6 pp, q_p10 ≥ 0,75,
   ECE ≤ 0,03, robustez por tercis/mês (§5.6) — aprovar ou ajustar
   **antes** do pré-registro, nunca depois dos dados.
8. **Calendário:** aceitar ~12 meses até o veredito no desenho
   recomendado, ou reduzir poder explicitamente.
9. **Destino dos dados demo** coletados (onde ficam formulário,
   prints e registry; prints podem conter dados da conta — tratar
   como material privado, fora de repositório público).

Com essas decisões tomadas, o próximo artefato é o **pré-registro da
Fase 5** (documento separado, commitado antes de qualquer coleta),
contendo hash de congelamento, fronteiras de gasto de alfa calculadas,
esquema do formulário e código de análise da Etapa A revisado antes
de rodar sobre os dados.

---

## Apêndice — fontes e rastreabilidade

**Documentos do projeto:** `docs/RELATORIO_FINAL_FASE4.md`;
`docs/FASE4_PRE_REGISTRO.md` (+ adendo);
`docs/FASE4_RESULTADOS_EXPERIMENTO.md` (tabela da família primária,
frequências e n_eff usados no §1.1/§5.3);
`docs/FASE4_DADOS_M1.md` (profundidade e método de coleta Coinbase,
janela dos 45 dias); `docs/PROPOSTA_ORION_OPCOES_BINARIAS_V2.2.md`
(poder por EV: 2.551 efetivas a EV +4,4%, 12.343 a +2%, 49.418 a
+1%; margem M_total e decomposição C_div/C_payout/C_lat);
`docs/AUDITORIA_AMPLIACAO_ORION.md` §2.2 (estado anterior da
verificação documental, superado pelo §3.1 deste plano);
`docs/RELATORIO_ENCERRAMENTO_FASE3.md` (limitações registradas).

**Fontes oficiais externas** (lidas diretamente em 11/12/2026):
Service Agreement Part 1 e Trading Transactions Policy Part 1 da
Olymp Trade, URLs no §3.1. Cláusulas citadas conferidas no texto
oficial: SA §1.4.3, §1.4.8, §2.15, §2.41, §4.4.1, §8.3–8.5, §8.7,
§10.6; Policy §1.4–1.7, §2.1, §2.3, §3.6, §3.10, §4.2, §6.2–6.3.
Ausência de API oficial: nenhum portal/documentação oficial
encontrado; Policy §2.1 (interação exclusivamente via terminal) é a
evidência documental correspondente. Características da conta demo
(saldo virtual, gratuidade, "condições reais") constam apenas de
fontes secundárias e da comunicação comercial da empresa —
**não verificadas** neste plano e tratadas como tal.

**Números derivados neste plano** (frequências de sinal, prazos,
poderes, tamanhos de amostra do §4.2): aritmética analítica sobre os
resultados publicados da Fase 4 e da V2.2, declarada como desenho.
Nenhum dado novo foi coletado, nenhum código do motor foi alterado e
o holdout não foi tocado na preparação deste documento.
