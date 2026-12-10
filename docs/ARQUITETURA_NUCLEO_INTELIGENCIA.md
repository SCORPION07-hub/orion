# ORION — Arquitetura do Núcleo de Inteligência (aprendizado contínuo)

**Origem:** proposta do Atlas, enviada à Debi em 06/12/2026, após o Kaua confirmar que a ideia recuperada (aprendizado contínuo) é exatamente a dele.

**Estado:** PROPOSTA — aguardando aprovação do Kaua. Nenhum código ou módulo está autorizado por esta proposta. Não começar a programar antes da aprovação da arquitetura, das regras e das etapas.

**Ideia do Kaua (recuperada):** o ORION precisa aprender com a própria experiência, não apenas executar instruções. Ciclo: observar o mercado, analisar estratégias, executar ou simular operações, avaliar o resultado, guardar conhecimento, evoluir. Memória com operações, erros, acertos, estratégias e versões, contexto de mercado, aprendizados e desempenho. O problema não é a estratégia, é o conhecimento.

## Decisão central

O ORION terá um núcleo central de inteligência que aprende com os resultados de todos os módulos, sem modificar livremente as estratégias ou comprometer a integridade dos testes.

## Fluxo do núcleo

- **Fontes de informação:** BTC · ETH · B3 · FIIs · preços · volume · liquidez · volatilidade
- **Memória central:** operações · erros · acertos · estratégias · contexto · resultados
- **Análise:** comparação e identificação de padrões
- **Aprendizado:** hipóteses e conhecimento acumulado
- **Validação:** backtest, walk-forward e estatística
- **Seleção:** escolha baseada em evidências e risco
- **Decisão do ORION:** simular · recomendar · operar futuramente, mediante autorização
- Resultados retornam à memória e alimentam o próximo ciclo.

## 1. Os módulos do sistema

Dez módulos independentes, que conversam por interfaces definidas. Nenhum deve depender de alterações internas improvisadas nos outros.

1. **Coletor de mercado** — receber dados de preços, volume, liquidez e volatilidade
2. **Contextualizador** — identificar as condições de mercado em cada momento
3. **Registro de operações** — registrar todas as operações simuladas e reais
4. **Memória central** — preservar histórico, erros, acertos e conhecimento
5. **Biblioteca de estratégias** — controlar todas as estratégias e suas versões
6. **Analisador de resultados** — comparar resultados e identificar padrões
7. **Motor de aprendizado** — formular hipóteses a partir das experiências
8. **Laboratório de validação** — testar hipóteses e estratégias
9. **Seletor inteligente** — avaliar qual estratégia apresenta melhor evidência em cada condição
10. **Governança e risco** — impedir alterações indevidas, controlar exposição e exigir aprovações

## 2. Como funcionará a memória de aprendizado

Banco de conhecimento estruturado, consultável e auditável — não frases como "essa estratégia funcionou".

O que será armazenado:

- **Operações** — entrada, saída, horário, ativo, resultado e custos
- **Erros** — condições em que houve perda e possíveis causas
- **Acertos** — condições em que houve resultado positivo
- **Estratégias** — nome, versão, parâmetros e regras
- **Contexto** — tendência, volatilidade, volume e liquidez
- **Aprendizados** — hipóteses, descobertas e evidências
- **Desempenho** — retorno, drawdown, PF, expectativa e risco
- **Experimentos** — configuração, dados utilizados e resultados de cada teste

**Regra fundamental: histórico imutável.** O ORION nunca deve apagar uma operação ruim, reescrever um resultado ou substituir uma versão antiga de estratégia. Uma correção gera um novo registro, preservando o anterior.

Cada operação terá um identificador único e ficará vinculada a: estratégia e versão utilizadas; dados disponíveis no momento da decisão; condições de mercado; regras que produziram o sinal; custos e execução; resultado final; avaliação posterior.

Assim, o ORION poderá investigar não apenas se ganhou ou perdeu, mas em quais circunstâncias e por quais motivos.

## 3. Como o aprendizado acontecerá

- **Observar** — coletar e registrar os dados do mercado sem utilizar informações futuras.
- **Analisar** — consultar as estratégias disponíveis e verificar quais condições favorecem cada uma.
- **Executar ou simular** — gerar operações de acordo com as regras autorizadas e registrar todas as decisões.
- **Avaliar** — calcular lucro, prejuízo, custos, risco, drawdown e demais métricas.
- **Guardar** — registrar o resultado e relacioná-lo às experiências anteriores.
- **Aprender** — identificar padrões, formular hipóteses e indicar possíveis melhorias.
- **Validar e evoluir** — testar as hipóteses em dados adequados. Só depois de aprovadas poderão virar novas versões.

O ORION pode aprender imediatamente com uma operação encerrada, mas não deve concluir que uma estratégia é boa ou ruim por causa de poucas operações.

## 4. Integração com o ORION existente

Nada do trabalho já realizado será jogado fora. O núcleo receberá os resultados por meio de adaptadores, sem alterar o funcionamento interno das estratégias. Nenhum desses componentes será modificado durante a criação da arquitetura.

- BTC v1 TrendRSI — estratégia histórica de referência
- BTC v1 MACD — estratégia em investigação, sem vantagem comprovada
- V2 Breakout — estratégia descartada, preservada para aprendizado
- Backtest — produzir resultados reproduzíveis
- Walk-forward — verificar consistência em diferentes períodos
- R1 — testar a significância dos resultados
- Bootstrap — avaliar incerteza e distribuição dos resultados
- Risk — controlar exposição e risco, quando formalmente autorizado

A V2 não deve ser apagada porque falhou. Ela é um exemplo valioso de uma hipótese testada e refutada.

## 5. Como o ORION decidirá se uma estratégia é boa

Uma estratégia não será aprovada somente porque apresentou lucro. Critérios propostos:

- **Expectativa** — ganha mais do que perde em média?
- **Profit Factor** — os ganhos compensam as perdas?
- **Drawdown** — quanto pode perder durante uma sequência ruim?
- **Walk-forward** — funciona em diferentes períodos?
- **R1** — o resultado supera o acaso segundo o teste utilizado?
- **Bootstrap** — qual é a incerteza da expectativa?
- **Custos** — continua viável depois de taxas e slippage?
- **Regimes** — funciona em diferentes condições de mercado?
- **Amostra** — existem operações suficientes para sustentar a conclusão?

Estados das estratégias:

- **NOVA:** ainda não foi avaliada.
- **EM INVESTIGAÇÃO:** existem sinais interessantes, mas faltam evidências.
- **VALIDADA:** passou pelos critérios previamente definidos.
- **REPROVADA:** falhou nos critérios.
- **EM MONITORAMENTO:** já foi validada, mas continua sendo acompanhada.

Uma estratégia validada pode perder sua validade se o mercado mudar. E nenhuma classificação significa garantia de lucro.

## 6. O mecanismo que impede o ORION de aprender errado

Regras obrigatórias:

- Nunca utilizar dados futuros para construir uma decisão passada.
- Separar dados de desenvolvimento, validação e holdout.
- Registrar todas as hipóteses testadas, inclusive as que falharam.
- Controlar múltiplas tentativas para evitar encontrar resultados positivos por acaso.
- Não ajustar parâmetros repetidamente até conseguir um resultado positivo.
- Não misturar resultados reais com simulados.
- Não alterar estratégias aprovadas sem criar uma nova versão.
- Preservar os testes anteriores para que os resultados sejam reproduzíveis.

O ORION precisa aprender a distinguir conhecimento verdadeiro de coincidência estatística.

## 7. Como a inteligência poderá escolher estratégias

O objetivo não é encontrar uma única estratégia vencedora para todos os momentos. É descobrir qual estratégia apresenta melhores evidências para cada condição de mercado.

Exemplo ilustrativo (não são resultados comprovados do ORION):

- Tendência forte — Estratégia A — evidência favorável
- Mercado lateral — Estratégia B — evidência favorável
- Volatilidade extrema — Estratégia C — ainda não validada
- Mercado sem direção — nenhuma — ficar de fora

O seletor deverá considerar também risco, custos, liquidez e incerteza. Se não houver evidência suficiente, a decisão correta será não operar.

## 8. O que o ORION poderá aprender sozinho?

Três níveis de autonomia (a autonomia cresce conforme a confiabilidade do sistema, nunca antes dela):

- **Nível 1 — Aprendizado automático** — registrar operações, calcular resultados, atualizar estatísticas e identificar padrões.
- **Nível 2 — Pesquisa automática** — criar hipóteses, comparar estratégias e propor experimentos para aprovação.
- **Nível 3 — Mudanças controladas** — criar novas versões, validar e solicitar autorização antes de substituir estratégias ou permitir operações reais.

## 9. Passo a passo de construção

Oito fases. Nenhuma fase autoriza automaticamente operações reais.

- **Fase 0** — Auditoria do ORION atual — inventário e estado dos módulos
- **Fase 1** — Arquitetura e contratos — aprovação do Kauã
- **Fase 2** — Memória central — histórico íntegro e testes
- **Fase 3** — Integração das estratégias — v1, MACD e V2 registradas
- **Fase 4** — Ciclo de aprendizado — operações simuladas alimentando a memória
- **Fase 5** — Laboratório de validação — backtest, WF, R1 e bootstrap integrados
- **Fase 6** — Seletor inteligente — comparação e escolha com critérios fixos
- **Fase 7** — Simulação contínua — monitoramento, auditoria e avaliação de estabilidade

## 10. Como vamos trabalhar: Atlas, Debi e Kauã

- **Kauã:** define objetivos e aprova mudanças.
- **Atlas:** desenha a arquitetura, define critérios, revisa resultados e questiona conclusões.
- **Debi:** implementa exclusivamente o que foi aprovado e apresenta evidências dos testes.

Toda entrega terá um relatório contendo: o que mudou, o que foi preservado, quais testes foram executados, quais falharam e o que ainda não está comprovado.

## 11. O que precisa ser aprovado pelo Kauã

Decisões principais para aprovação:

- Memória central permanente e auditável.
- Aprendizado com operações simuladas e reais, mantendo os históricos separados.
- Biblioteca de todas as estratégias e versões.
- Motor de aprendizado independente dos analisadores.
- Validação obrigatória antes de aceitar melhorias.
- Seletor de estratégias baseado em evidências.
- Autonomia limitada, sem alterações ou operações reais sem autorização.
- Desenvolvimento dividido nas oito fases propostas.

**Estado atual: aguardando aprovação do Kauã.**

## Conclusão do Atlas

O ORION não deve ser apenas uma coleção de indicadores e estratégias. Deve ser um sistema de conhecimento experimental, capaz de lembrar o que aconteceu, investigar por que aconteceu e testar se realmente aprendeu alguma coisa.

A meta de chegar perto de 100% de acertos pode orientar nossa ambição, mas o critério de sucesso será uma vantagem estatística sustentável, com risco controlado — não uma taxa de acerto prometida.
