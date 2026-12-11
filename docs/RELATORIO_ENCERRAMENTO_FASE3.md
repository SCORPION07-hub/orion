# ORION — Relatório de encerramento da Fase 3

**Data:** 11/12/2026  
**Branch:** `fase3-etapa1`  
**HEAD de código/documentação anterior a este relatório:** `8359b1b`  
**Decisão de encerramento:** Kauã, 11/12/2026 às 08:25 (America/Rio_Branco)  
**Parecer técnico:** Atlas — **Fase 3 aceita com ressalvas**

## 1. Decisão e alcance do encerramento

Após o parecer do Atlas, o Kauã decidiu encerrar a Fase 3 sem abrir outra
sequência de revisões e correções por ressalvas que não comprometam
funcionamento, integridade ou segurança.

As limitações e recomendações do parecer ficam registradas neste documento.
Elas não foram corrigidas nesta rodada e não devem ser tratadas como se
tivessem sido resolvidas. Uma ressalva só deve reabrir a Fase 3 se surgir
**defeito crítico comprovado** que comprometa funcionamento, integridade,
segurança ou a confiabilidade das conclusões da fase. Melhorias desejáveis,
refinos metodológicos e integrações futuras pertencem a uma fase posterior
expressamente autorizada.

**Fase 4 NÃO está autorizada. B0 NÃO está autorizada.** Este encerramento
também não autoriza coleta forward, acesso ao holdout, operações reais,
execução automática ou ampliação de escopo.

### Interrupção da missão de correções

Uma missão de correções chegou a ser iniciada minutos antes da decisão de
encerramento. Ela foi interrompida imediatamente. Antes da parada, houve
alterações não commitadas em oito arquivos rastreados:
`config/assets.py`, `data/schemas.py`, `docs/PROVA_ANCORA_EXTERNA.md`,
`learning/engine.py`, `learning/selector.py`, `learning/simulation.py`,
`risk/__init__.py` e `risk/manager.py`.

Todas essas alterações foram revertidas. Não houve commit dessa missão, não
houve escrita no banco real e nenhuma correção de código foi aplicada. Os
quatro arquivos untracked pré-existentes foram preservados. O único commit
deste encerramento é documental e contém somente este relatório.

## 2. O que foi entregue

O inventário consolidado da Fase 3 contém **120 defeitos deduplicados**:

- **118 corrigidos**;
- **I-33 corrigido em código**, com execução literal pendente de dados
  forward adequados (D-X26); a execução como originalmente especificada foi
  provada inviável sem contaminar ou duplicar registros, e a coleta forward
  depende de autorização futura;
- **I-38 fora de escopo por decisão registrada** (adaptação a regime tratada
  como evolução futura, não como defeito desta fase);
- **0 defeito conhecido sem correção ou decisão registrada**.

A contagem detalhada é, portanto, **118 + I-33 + I-38 = 120**. O resumo da
2ª re-auditoria usa “119/120” contando o I-33 entre os corrigidos e depois o
qualifica separadamente; este relatório usa o detalhamento por linha para não
contar o mesmo item duas vezes.

A 2ª re-auditoria independente não encontrou mascaramento. O Atlas revisou
as decisões P-01–P-52, D-X1–D-X29, os 12 itens reservados ao julgamento dele
e a auditoria de ampliação, aceitando a Fase 3 com as ressalvas registradas
na seção 5.

### Testes

A suíte completa foi reproduzida em 11/12/2026 nos dois intérpretes do
projeto, sem alteração ou afrouxamento de testes para a reprodução:

| Intérprete | Comando | Resultado |
|---|---|---:|
| Python 3.12.3 do sistema | `python3 -m unittest discover -s tests` | **1.128 testes, OK** |
| Python 3.12.3 do `.venv` | `.venv/bin/python -m unittest discover -s tests` | **1.128 testes, OK** |

Falhas: **0**. Erros: **0**. Evidências e durações estão em
`docs/FASE3_RELATORIO_TESTES_FINAL.md` e nos logs versionados em
`evidencias/`.

## 3. Veredito científico

O veredito científico permanece honesto e inalterado:

> **O ORION não demonstrou vantagem estatística. As 7 recomendações avaliadas
> continuam `ficar_de_fora`.**

Testes verdes, memória íntegra e ausência de mascaramento demonstram
qualidade e confiabilidade do processo; não demonstram que exista sinal
explorável. Nenhuma estratégia foi aprovada para operação. “Confirmada”, no
contexto das hipóteses revisadas, significa replicação conferida, não
estratégia lucrativa.

## 4. Estado preservado

- Branch preservada: `fase3-etapa1`, sem push e sem merge neste encerramento.
- HEAD anterior ao commit deste relatório: `8359b1b`.
- Commit da 2ª re-auditoria final: `4f82da1`.
- Checkpoints e manifesto preservados. O checkpoint mais recente registrado é
  `2ab07f8c-e301-4200-bd33-38aebab1416f`; o manifesto atual e o espelho local
  permanecem conforme `docs/PROVA_ANCORA_EXTERNA.md`.
- Banco real não foi alterado por este encerramento.
- Holdout não foi acessado por este encerramento.
- Os quatro arquivos untracked pré-existentes foram preservados e continuam
  aguardando disposição:
  - `docs/AUDITORIA_AMPLIACAO_ORION.md` — 670 linhas, 207.503 bytes;
  - `docs/DIAGNOSTICO_FMP_MCP.md` — 317 linhas, 21.446 bytes;
  - `dashboard/SPACE_BUILD.md` — 65 linhas, 3.653 bytes;
  - `dashboard/space_data.json` — 47.039 linhas, 1.094.992 bytes.

## 5. Limitações conhecidas e recomendações futuras

As ressalvas abaixo são limitações reais. Registrá-las não as corrige. A
justificativa para não reabrir a Fase 3 é que, no estado atual — sistema
analítico, sem operação real, sem estratégia aprovada e com veredito
`ficar_de_fora` — elas não invalidam o funcionamento, a integridade dos
registros ou a conclusão científica da fase. Se qualquer uma passar a afetar
uma decisão operacional, uma alegação de vantagem ou a integridade dos dados,
a condição de reabertura muda.

### 5.1 M-24 — `verify_integrity(persist=False)` ainda pode persistir em falha

- **Estado atual:** o padrão é não persistir, mas existe exceção conhecida:
  quando a verificação encontra falha, o relatório/travamento pode ser
  persistido mesmo com `persist=False`. O Atlas contestou essa contradição.
- **Por que não compromete esta fase:** o comportamento é conhecido e
  delimitado ao caminho de falha; ele não altera o veredito de integridade,
  não reescreve registros históricos e não cria vantagem ou recomendação. A
  escrita funciona como trilha do travamento, embora viole a semântica
  esperada do parâmetro.
- **Recomendação futura:** tornar `persist=False` estritamente sem escrita e
  criar operação explícita, separada e autorizada para registrar falhas.
- **Condição para reabrir:** prova de que a escrita inesperada corrompe o
  banco, impede recuperação, altera evidências ou é acionada em caminho
  rotineiro de leitura.

### 5.2 P-31 — resultado observado negativo versus evidência estatística negativa

- **Estado atual:** a classificação pode rotular amostras pequenas como
  negativas sem separar suficientemente “o resultado observado foi negativo”
  de “há evidência estatística de que a estratégia é negativa”. O Atlas
  contestou parcialmente a decisão.
- **Por que não compromete esta fase:** nenhuma estratégia foi aprovada e o
  rótulo não substitui os gates de evidência positiva. O risco principal é
  interpretativo: concluir ausência de vantagem com mais força do que a
  amostra permite.
- **Recomendação futura:** separar explicitamente resultado observado,
  ausência de evidência e evidência estatística negativa, incorporando poder
  amostral e incerteza aos rótulos e textos.
- **Condição para reabrir:** prova de que o rótulo atual descartou
  indevidamente uma estratégia com evidência relevante, aprovou uma
  conclusão falsa ou foi usado como prova estatística em decisão da fase.

### 5.3 P-39 — volume zero ainda não é tratado por fonte e mercado

- **Estado atual:** a política vigente é predominantemente universal:
  volume zero/ausente tende a quarentena ou bloqueio. O Atlas reabriu P-39
  porque, conforme a fonte e o mercado, volume pode ser indisponível ou não
  representar número de negócios.
- **Por que não compromete esta fase:** a política atual é conservadora e
  rastreável; ela pode descartar dados válidos e reduzir amostra, mas não
  inventa preços nem cria sinais a partir de candles sem descoberta de preço.
  O veredito científico já é de ausência de vantagem demonstrada.
- **Recomendação futura:** definir semântica por fonte/mercado (Coinbase,
  Yahoo e Brapi; cripto, ações B3 e FIIs), distinguindo zero observado,
  ausência, indisponibilidade e ausência de negociação, com impacto medido
  sobre avaliações passadas sem reescrever histórico.
- **Condição para reabrir:** prova de que a regra universal contaminou uma
  avaliação, removeu sistematicamente dados decisivos a ponto de inverter um
  veredito ou permitiu execução/sinal sobre dado inválido.

### 5.4 I-69 — intervalo bootstrap nominal de 90% não está calibrado

- **Estado atual:** o estudo mediu cobertura global de **0,868** para um
  intervalo nominal de **0,90**, com cenários ainda piores. O IC não deve ser
  tratado como calibrado em qualquer situação.
- **Por que não compromete esta fase:** o IC não é a única barreira de
  aprovação e nenhuma estratégia foi aprovada. A limitação está registrada e
  a conclusão da fase é negativa/conservadora (`ficar_de_fora`), não uma
  alegação de vantagem sustentada pelo IC.
- **Recomendação futura:** exibir a limitação onde o IC for reportado,
  investigar métodos de calibração e reavaliar cobertura sob dependência
  serial, heterocedasticidade e regimes diferentes, com simulações
  reproduzíveis.
- **Condição para reabrir:** prova de que a subcobertura alterou um veredito,
  sustentou uma alegação de vantagem ou fez um gate aprovar o que deveria
  reprovar.

### 5.5 I-73 — governança de valores-p exploratórios ainda incompleta

- **Estado atual:** `m_eff=30` foi aceito para a família formal examinada. O
  intervalo histórico **122–136** expressa incerteza sobre olhares e cálculos
  passados; não é contagem exata. Ainda não há garantia completa de registro
  de todos os cálculos exploratórios futuros de valores-p, inclusive os que
  não terminam em decisão.
- **Por que não compromete esta fase:** a incerteza foi declarada, a família
  formal está registrada e nenhum veredito positivo depende de tratar
  122–136 como exato. O risco é de governança futura e de pesquisas fora do
  laboratório escaparem silenciosamente da família.
- **Recomendação futura:** registrar todos os cálculos exploratórios de
  valores-p em livro-razão append-only, com método, contexto, resultado e
  decisão associada ou ausência dela.
- **Condição para reabrir:** descoberta de cálculos exploratórios relevantes
  omitidos que alterem correções por multiplicidade ou qualquer veredito da
  Fase 3.

### 5.6 I-09/D-X8 — RiskManager ainda não é consultado pelo motor

- **Estado atual:** o `RiskManager` funciona no manager e na demo, incluindo
  bloqueios demonstrados, mas o motor de análise/simulação ainda não o
  consulta antes de recomendar uma operação como elegível.
- **Por que não compromete esta fase:** o ORION não executa operações reais,
  nenhuma estratégia está aprovada e o seletor mantém 7/7 `ficar_de_fora`. A
  lacuna é arquitetural e operacional futura, não uma ordem indevida emitida
  nesta fase.
- **Recomendação futura:** antes de qualquer avanço operacional, integrar o
  risco ao caminho do motor, com estado explícito, motivos rastreáveis,
  comportamento seguro diante de ausência/inconsistência e testes dos
  bloqueios no caminho de recomendação.
- **Condição para reabrir:** qualquer uso operacional, recomendação tratada
  como elegível para execução ou prova de que a ausência do gate alterou uma
  conclusão de risco da Fase 3.

### 5.7 M-27 — Calmar histórico preservado, sem recálculo versionado

- **Estado atual:** valores antigos de Calmar permanecem como fato histórico
  append-only. A metodologia atual usa base MTM consistente, mas os
  indicadores derivados antigos não foram recalculados em nova versão
  identificada para comparação.
- **Por que não compromete esta fase:** Calmar não é critério de aprovação e
  nenhum veredito depende dos valores antigos. Preservar o histórico evita
  reescrita silenciosa; a limitação é comparabilidade entre versões.
- **Recomendação futura:** recalcular em nova versão metodológica identificada,
  preservando os valores originais e registrando diferenças e limitações.
- **Condição para reabrir:** prova de que algum Calmar antigo influenciou
  seleção, aprovação, ranking decisório ou alegação pública de desempenho.

### 5.8 D-X28 — “confirmada” não significa lucrativa

- **Estado atual:** hipóteses marcadas como `confirmada` tiveram replicação
  conferida; isso não significa vantagem estatística nem estratégia
  lucrativa. A distinção está na documentação, mas pode não estar explícita em
  todas as superfícies do painel e relatórios.
- **Por que não compromete esta fase:** nenhuma estratégia foi aprovada e o
  veredito científico continua `ficar_de_fora`. O risco é de leitura humana
  indevida do rótulo, não de cálculo ou execução.
- **Recomendação futura:** exibir a definição junto ao estado em painel e
  relatórios: “confirmada = replicação conferida; não é prova de vantagem”.
- **Condição para reabrir:** evidência de que o rótulo foi usado para aprovar,
  divulgar ou operar uma estratégia como se fosse lucrativa.

### 5.9 OTS — confirmação em bloco pendente

- **Estado atual:** há recibo OpenTimestamps submetido para o manifesto
  atual, aguardando confirmação em bloco. Conforme
  `docs/PROVA_ANCORA_EXTERNA.md`, o recibo é evidência de submissão, não
  prova temporal concluída.
- **Por que não compromete esta fase:** a integridade interna continua
  apoiada na cadeia de hashes, no manifesto versionado e no espelho local. A
  pendência afeta a força da âncora externa, não o conteúdo ou os vereditos.
- **Recomendação futura:** quando houver confirmação, executar upgrade e
  verificação, registrando resultado e data; até lá, manter o estado como
  “submetido, aguardando confirmação”.
- **Condição para reabrir:** divergência entre manifesto, espelho e recibo,
  falha de verificação após confirmação ou necessidade de usar o OTS como
  prova externa decisiva.

### 5.10 Arquivos untracked aguardando disposição

- **Estado atual:** os quatro arquivos listados na seção 4 permanecem fora do
  git. Eles não foram adicionados, ignorados ou apagados neste encerramento.
- **Por que não compromete esta fase:** não fazem parte do HEAD de código, não
  alteram testes nem banco e sua existência está registrada. O risco é
  organizacional: perder trabalho útil ou versionar material temporário sem
  critério.
- **Recomendação futura:** decidir individualmente, com origem e finalidade
  registradas, se cada arquivo deve ser versionado, arquivado fora do repo ou
  descartado.
- **Condição para reabrir:** prova de que algum arquivo contém evidência
  indispensável ausente do HEAD, dado sensível exposto ou código necessário
  para reproduzir um resultado da Fase 3.

## 6. Ressalvas interpretativas registradas

As decisões abaixo foram ratificadas pelo Atlas com ressalvas de
interpretação. Elas permanecem convenções, hipóteses ou limites provisórios —
não certezas científicas e não autorizações para a próxima fase.

| Item | Interpretação vigente | O que não inferir |
|---|---|---|
| P-14 | Divisão de alfa 0,01/0,04 permanece provisória. | Não tratar a divisão como estatisticamente validada em definitivo. |
| P-16 | Fator `2m` é conservador e deve permanecer explícito no livro-razão. | Não tratar `2m` como contagem exata de hipóteses independentes. |
| P-19 | Limiares são desenho provisório. | Não tratar limiares como autorização da Fase 4 nem como verdades calibradas. |
| P-20 | Slippage de 10 bps é hipótese de custo. | Não tratar 10 bps como custo medido de execução. |
| P-28 | Piso 5 permite existência/registro mínimo. | Não tratar piso 5 como evidência suficiente. |
| P-29 | 0,2%/trade é efeito mínimo definido. | Não tratar o efeito mínimo como vantagem comprovada. |
| P-34 | Hipóteses podem existir sem IC positivo. | Não apresentar hipótese sem IC positivo como evidência de vantagem. |
| P-42 | Alertas de ±30% e ±25% são provisórios. | Não tratar os percentuais como limites calibrados. |
| P-43 | OTS é mecanismo aceito, ainda pendente de confirmação. | Não tratar submissão OTS como prova temporal concluída. |
| P-45 | Limiares do monitor são provisórios. | Não tratar alertas do monitor como diagnóstico calibrado de degradação. |
| P-50 | Não fundir estratégias se isso apagar diferenças comportamentais. | Não presumir equivalência entre implementações parecidas sem teste. |
| D-X2 | Exigência conjunta de IC e R1 permanece. | Não relaxar um dos critérios porque o outro passou. |
| D-X18 | Triggers e permissões protegem contra ataques específicos. | Não declarar o banco inviolável. |
| D-X24 | Brapi primeiro, Yahoo como fallback. | Não aceitar fallback sem validação de qualidade e atualidade. |

Para qualquer item desta tabela, a condição de reabertura da Fase 3 é a
mesma: defeito crítico comprovado que comprometa funcionamento, integridade,
segurança ou a confiabilidade de uma conclusão da fase. Caso contrário, o
tema pertence a uma fase futura autorizada.

## 7. Encerramento

A Fase 3 está encerrada por decisão do Kauã, após correção total dos defeitos
conhecidos, re-auditoria independente sem mascaramento, reprodução da suíte
com 1.128 testes OK e parecer do Atlas aceitando a fase com ressalvas.

O estado final é deliberadamente conservador: fundação corrigida e auditável,
limitações conhecidas registradas, nenhuma vantagem estatística demonstrada,
nenhuma estratégia aprovada e **Fase 4 e B0 não autorizadas**.
