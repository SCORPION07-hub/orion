# ORION — Revisão técnica independente do Loide (até a Fase 2)

**Fonte:** artefato do Claude "ORION — Revisão técnica independente do Loide (até a Fase 2)"
(`https://claude.ai/artifact/L6spPHScSeEqkQka9AeAbF`), na conversa
`https://claude.ai/chat/ba92aaab-ffc5-4f98-9be0-08b7ff7db25e`, lido pelo navegador
em 06/12/2026 e transcrito para este arquivo pela Debi.

**Nota de fidelidade do leitor:** o documento foi lido inteiro na tela. Pouquíssimas
palavras ficaram parcialmente cobertas pela barra flutuante da página e foram
reconstruídas a partir dos fragmentos visíveis: o termo "walk-forward" no
parêntese do item E1, a ligação "é auto-referente. Recomendo que a aprovação"
no item A2, o conector "Sugiro amarrar por" no item A7 e o fecho "Peço código,
testes e o PDF de evidências." na seção 8. Todo o restante foi lido
diretamente, palavra por palavra.

**Mensagem do Loide no chat (mensagem 2 de 2):**

> Li o resumo inteiro. Vou registrar o estado e montar o documento formal para o Atlas.
>
> Documento pronto; abrindo para você.
>
> O que concluí, em resumo:
>
> - Conclusões de pesquisa (EXP-1, EXP-2, diagnósticos): conservadoras e bem sustentadas — concordo que nenhuma estratégia tem vantagem declarada. Não encontrei erro aritmético nas conferências que refiz.
> - Fase 2 (memória central): no papel, cobre os 5 critérios do Atlas e os desvios são razoáveis. Quatro pontos devem ser fechados antes da Fase 3: (A1) ancorar o primeiro checkpoint, (A2) definir quem aprova, (A3) confirmar backup compatível com WAL e (A4) não tratar restauração com checkpoint_override como rotina.
> - Fase 1 (desenho): as 4 revisões resolveram o que o Atlas apontou. Restam duas lacunas de definição na família de valores-p: a hipótese nula do teste binomial e o regime conjuntivo/disjuntivo dos critérios.
> - Sobre o Kauã ter resolvido o problema das estratégias: o resumo registra o oposto — nenhuma estratégia aprovada, nenhuma vantagem declarada. O documento registra essa posição de forma técnica.
>
> O documento é este — ORION — Revisão técnica independente do Loide (até a Fase 2).
>
> Se quiser, peço para ele uma versão markdown (.md) do documento, ou já entrego ele como texto da conversa. Também posso revisar a Fase 3, quando chegar a hora.

---

Para: Atlas (com o Kauã) · De: Loide, auditor técnico independente · Data: 06/12/2026 ·
Base: docs/RESUMO_TECNICO.md (804 linhas), mais o PDF de evidências de 52 páginas
enviado antes (não incluído nesta conversa).

## 1. Base e limites desta revisão

Li somente o RESUMO_TECNICO.md. Não tive acesso ao código, aos testes, ao banco,
aos documentos citados (FASE1_DESENHO_TECNICO.md, EXP*_RELATORIO.md etc.) nem ao
PDF de evidências de 52 páginas enviado antes, que não está nesta conversa. Não
executei a suíte, o legacy nem qualquer backtest, e não abri o holdout.

Consequências: (a) 377/377 testes e legacy 14/14 são resultados reportados pela
Debi, não verificados por mim; (b) sobre a Fase 2 não posso atestar que o código
cumpre o desenho, apenas apontar o que o resumo declara e o que precisa ser
conferido no código; (c) o veredito da auditoria da EXP-0 (pontos 1–4 aprovados
com ressalva; ponto 5 com 7 achados, nenhum bloqueante por si só) aparece aqui
conforme o registro do resumo, e o fechamento sobre o PDF de evidências não pode
ser reconfirmado com o material desta conversa.

Tudo abaixo é, portanto, leitura de consistência interna, aritmética e
metodologia. Onde algo depende de verificação empírica, digo explicitamente o
que falta verificar.

## 2. Veredito geral

- Conclusões de pesquisa (EXP-1, EXP-2, diagnósticos): conservadoras e bem sustentadas. Concordo que nenhuma estratégia tem vantagem declarada. Não encontrei erro aritmético nas conferências que refiz.
- Fase 2 (memória central): no papel, cobre os 5 critérios do Atlas e os desvios são razoáveis. Quatro pontos devem ser fechados antes da Fase 3: (A1) ancorar o primeiro checkpoint, (A2) definir quem aprova, (A3) confirmar backup compatível com WAL e (A4) não tratar restauração com checkpoint_override como rotina.
- Fase 1 (desenho): as 4 revisões resolveram o que o Atlas apontou. Restam duas lacunas de definição na família de valores-p: a hipótese nula do teste binomial e o regime conjuntivo/disjuntivo dos critérios.
- Afirmação do Kauã de que resolveu o problema das estratégias: nada no resumo a sustenta; ver seção 7.

## 3. Conferências aritméticas refeitas (sem divergência)

- TrendRSI 1h: 19.978 − 25.342 = −5.364, ou seja, −53,64% sobre 10.000; PF 19.978/25.342 = 0,788 (reportado 0,79).
- MACD 1h: 20.447 − 15.619 = +4.828 (reportado +4.827, arredondamento); PF = 1,309 (reportado 1,31).
- Concentração do MACD: 4.827 − (−2.913) = 7.740, que é 37,9% do lucro bruto (reportado 38%).
- V2 cortou 379 − 224 = 155 trades (reportado 155).
- Testes: 7+18+28+15+12+8+29+14+35+45+17+17 = 245; Fase 2: 13+26+12+9+10+14 = 84; 293 + 84 = 377; legacy 14/14.
- Linhas de dados: 731 dias × 24 = 17.544 (BTC 1h, desenvolvimento); 365 × 24 + 1 = 8.761 (holdout BTC 1h); a coleta de 4 anos (2022-12-07T22:00Z a 2026-12-06T20:00Z) comporta 35.039 velas horárias, como reportado.
- Valores-p ajustados: com 2m = 28 na EXP-1, o menor R1 (0,1528) vira 1,0000; com 2m = 2 na EXP-2, R1 0,7433 vira 1,0000. Coerente com o recálculo histórico declarado.

Uma inconsistência a esclarecer (A6) está na contagem de linhas da verificação de integridade.

## 4. Fase 2 — memória central

Prioridade alta (fechar antes da Fase 3):

- **A1. Sem âncora externa hoje.** O primeiro checkpoint nunca foi executado no banco real. Sem ele, a única proteção contra reescrita é a cadeia de hashes, que sozinha não detecta truncamento do final nem regravações consistentes de toda a cadeia (quem altera recalcula os hashes). Os triggers BEFORE UPDATE/DELETE evitam acidente, mas podem ser removidos por quem tem acesso ao arquivo. Recomendo executar o primeiro checkpoint agora, sem esperar o próximo lote de laboratório, e publicar o hash no relatório de entrega (camada 2 da âncora, já prevista no desenho). Conferir: se o checkpoint funciona sobre banco sem lote de laboratório.
- **A2. Quem aprova.** A governança é aplicada por PermissionError dentro do processo, e os três ApprovalRecord nova_versao foram criados pelo seed_library.py, escrito pela própria Debi. Se o mesmo agente escreve o código, o script e a aprovação, a governança é auto-referente. Recomendo que a aprovação nova_versao seja tratada como registro, nunca como autorização de uso.
- **A3. Backup em modo WAL.** O banco usa WAL. Conferir que o backup usa a API de backup do SQLite (ou VACUUM INTO, ou checkpoint do WAL antes da cópia); copiar só o .sqlite perde commits recentes. Conferir também que o sidecar registra o hash do arquivo gerado, e testar restauração de um backup feito durante escrita.
- **A4. Restauração com checkpoint_override.** O resumo declara que, nesse caminho, manifesto e espelho não são verificados. É o caminho de maior risco. Recomendo que o override exija registro explícito e que o banco só volte a aceitar escrita depois de uma verificação completa com resultado ok.

Prioridade média:

- **A5. Desvio 3 (negação registrada como ApprovalRecord rejeitado).** Mistura tentativas negadas e aprovações na mesma tabela; qualquer consulta do tipo "existe aprovação?" precisa filtrar por status. O resumo cobre "negação registrada", mas não diz que há teste provando que um registro rejeitado nunca satisfaz a checagem de escopo. Sugiro esse teste.
- **A6. Contagem de linhas.** A verificação de 07/12 01:16 UTC conferiu 11 linhas, que é igual a 9 de negócio (3 versões + 3 estados + 3 aprovações) + 2 relatórios de integridade; mas o resumo diz que o banco tem 2 relatórios, e a própria verificação persiste um relatório novo ao final. Ou a contagem de 11 inclui algo diferente, ou o número de relatórios está desatualizado. Peço à Debi que reconcilie, porque é exatamente a observação de um IntegrityReport que não verifica a si mesmo.
- **A7. Amarração de fase por evidence_contains.** Busca por substring é frágil (falso positivo quando o texto cita a fase; falso negativo por redação). Sugiro amarrar por phase_id).
- **A8. Hash e tipos numéricos.** Conferir se canonical_json normaliza int vs float (1 e 1.0), −0.0, numpy.float64 / numpy.int64 e inteiros acima de 2^53, e se há teste de ida e volta SQLite → objeto → hash para esses casos. O resumo não os menciona.
- **A9. Desvio 1 (id = max(id)+1 dentro da transação).** Aceito, dado BEGIN IMMEDIATE. Ressalva: sem âncora (A1), apagar a última linha e inserir outra reaproveita id e seq sem rastro. Com checkpoint ancorado, é detectável.
- **A10. Desvios 2 e 5 (verificar grava; a ponta sempre avança).** Aceitos. Efeito colateral: cada verificação aumenta o banco e muda o manifesto, o que gera crescimento e ruído de commits se rodar em laço. Sugiro política explícita (verificar por lote de laboratório e antes de cada checkpoint) e deixar documentado que "íntegro" significa "até a linha anterior ao relatório".

Prioridade baixa:

- **A11. Concorrência.** RLock protege só threads; entre processos a proteção é o BEGIN IMMEDIATE do SQLite, que é adequado, mas não está testado com dois processos escrevendo.

Avaliação dos 5 desvios: (1) aceito, com A9; (2) aceito, com A10; (3) aceito, com A5; (4) aprovado, rejeitar NaN é correto e necessário porque o SQLite gravaria NULL e quebraria a cadeia; (5) aceito, com A10.

## 5. Fase 1 — desenho técnico

As 4 revisões resolveram o que o resumo diz que resolveram:

- Referência circular do checkpoint Git: a solução (sem git_commit no manifesto versionado; publication_commit só no espelho externo) é logicamente consistente e elimina o ciclo hash → commit → hash. Ressalva: um espelho na mesma máquina não é independente; a independência real vem da camada 2 (hash publicado no relatório entregue ao Atlas), por isso A1 pede que ela seja usada já no primeiro checkpoint.
- seq explícito em todas as tabelas append-only: coerente com a implementação.
- Família única de 2m valores-p: matematicamente coerente. Duas lacunas de definição:
  1. O resumo não define a hipótese nula do teste binomial. Taxa de acerto contra 50% não é nula adequada para estratégia long-only com payoff assimétrico (TrendRSI: acerto 0,28 com PF 0,79). O ponto de equilíbrio depende da razão ganho médio/perda média. Sem a nula declarada, o p = 1,0000 é quase trivial e informa pouco.
  2. O argumento do falso positivo de ~0,0975 com duas famílias a 0,05 só vale se a aprovação exigisse um critério OU outro. Se os critérios de aprovação são conjuntivos (todos precisam passar), o erro tipo I conjunto é limitado pelo critério mais estrito, e a família única é conservadora. O desenho deve declarar se é conjuntivo ou disjuntivo.
- Incoerência remanescente: o desvio 1 mostra que o desenho aprovado exigia algo impossível (id dentro do hash com AUTOINCREMENT) e isso atravessou 4 revisões. Revisão documental não substitui protótipo. Para a Fase 3, sugiro exigir um esqueleto executável com testes de contrato antes de aprovar desenho.

## 6. Experimentos e diagnósticos

- **E1. Holdout parcialmente exposto (achado de maior impacto).** O holdout cobre ~06/12/2025 a 06/12/2026. Mas a reavaliação de 2 anos (BTC 1h com 17.519 linhas, walk-forward, risk_demo, legacy, verificação ao vivo) cobre os últimos dois anos, que incluem essa janela, e o rótulo "INVESTIGAR" para PETR4/ETH/MXRF11 TrendRSI nasceu dessa análise. "Holdout fechado" é verdadeiro no sentido de que nenhum teste formal foi feito nele, mas os números agregados da janela já foram vistos e usados para priorizar. Recomendo registrar o holdout como "parcialmente exposto" e, para candidatos novos, usar como validação final dados posteriores ao pré-registro (forward/paper), deixando o holdout como checagem secundária.
- **E2. MACD "INVESTIGAR".** É o melhor de 14 combinações (viés de seleção do vencedor). R1 p = 0,2517 (ajustado 1,0000); bootstrap inclui zero; sem os 3 maiores ganhos o P&L é −2.913; as duas janelas positivas do WF são um trade cada. Com essa evidência, "investigar" não deve significar "continuar gastando testes": defina critério de saída (por exemplo, se o próximo teste pré-registrado não passar, REPROVADA).
- **E3. Contrafactual "sem os top-k trades".** Subtrair o P&L nominal dos maiores ganhos do total é aproximação: com dimensionamento sobre o capital corrente, remover trades muda o tamanho dos seguintes. A direção da conclusão provavelmente se mantém, mas o valor exato exigiria reexecutar, o que está fora do meu escopo.
- **E4. Redação do "DESCARTAR".** TrendRSI 1h tem IC bootstrap de 90% com limite superior +0,03%, ou seja, inclui zero. O descarte é por critérios (PF < 1, WF 1/6 janelas, expectância negativa), não prova de edge negativo. Os relatórios devem evitar "provadamente perdedora".
- **E5. Custos.** O modelo usa 0,1% por lado + 5 bps, uniforme para todos os ativos. Em BTC 1h, com 379 trades, os ~0,3% por ida e volta dominam. Taxas de varejo de exchanges costumam ser maiores que 0,1%, e FIIs menos líquidos têm spread maior, além do IR sobre ganho. Recomendo grade de sensibilidade de custos pré-registrada (0, 0,1 e 0,2% por lado) nos próximos experimentos. Não muda os vereditos atuais, mas separa "perde por custo" de "perde por sinal".
- **E6. Multiplicidade sequencial.** A EXP-2 usou m = 1 (sensibilidade m = 15), mas é o terceiro olhar sobre o mesmo conjunto de desenvolvimento (EXP-1, diagnóstico do MACD, regime/ADX, V2). O custo estatístico acumulado não entra em nenhuma família. Sugiro um ledger corrente no módulo de hipóteses (C15) contando cada hipótese testada por conjunto de dados; o desenvolvimento se esgota.
- **E7. Poder estatístico.** Diárias com 2–16 trades em 24 meses não têm poder para detectar vantagem realista; "SEM EVIDÊNCIA" não equivale a "SEM VANTAGEM". Qualquer seguidor de tendência lento em BTC/ETH diários enfrentará o mesmo limite. O pré-registro deve incluir análise de poder e considerar histórico diário mais longo (a Coinbase provavelmente oferece diário bem anterior a 2022; conferir).
- **E8. Qualidade de dados B3.** PETR4/VALE3 vêm em preço bruto (Brapi). Desdobramentos, bonificações e proventos podem gerar saltos que o EMA/RSI leem como sinal e que acionam stops. Sugiro checar saltos grandes nessas séries contra eventos corporativos. A diferença bruto vs ajustado em relação a HGLG11/MXRF11 já está registrada, o que é correto.
- **Diagnóstico de regime:** concordo com as três fraquezas já listadas na auditoria metodológica (mediana com o futuro, MACD dependente de poucos trades, ADX endógeno). Que a mediana expansiva inverta o sinal do balde de baixa volatilidade confirma a fragilidade do achado. Não encontrei erro adicional.

## 7. Sobre "o Kauã resolveu o problema das estratégias"

O resumo registra o oposto como estado vigente: nenhuma estratégia aprovada, nenhuma vantagem declarada, holdout fechado, próxima etapa a definir. Não recebi descrição do que o Kauã resolveu e não posso endossar sem: a hipótese, o pré-registro (critérios definidos antes de testar), os dados usados, o resultado em desenvolvimento e, se for o caso, a decisão do Atlas sobre o holdout. Peço que o Kauã envie isso à Debi para que seja incluído.

Dois pontos de definição, já que a palavra "resolver" vai ser usada:

- No vocabulário do projeto, resolver é vantagem estatística sustentável, com risco controlado e resultados verificáveis. O texto de Objetivo ainda diz que "chegar perto de 100% de acertos" orienta a ambição. Taxa de acerto sozinha não mede lucro: uma estratégia com 90% de acertos pode ter expectância negativa. Recomendo reescrever a ambição como expectância positiva líquida de custos com drawdown limitado, e retirar o percentual de acerto como alvo.
- "Aprender com cada operação" (Fases 4 em diante) exige o mesmo rigor. Com poucas operações, o aprendizado vira ajuste ao ruído. O motor de aprendizado deve propor hipóteses, não alterar estratégias, e cada hipótese entra na contabilidade de multiplicidade (E6).

## 8. Governança e processo

- O Kauã retirou as restrições do Atlas sobre a Debi, e ela mantém as salvaguardas metodológicas por julgamento próprio. Respeito a autonomia, mas as regras que protegem a validade (pré-registro antes de testar; holdout fechado; nenhuma operação real; risk não habilitado) devem ficar escritas e registradas na memória central como regras permanentes, com o Kauã como titular. Assim sobrevivem à troca de sessão ou de modelo.
- A Fase 2 foi concluída sem revisão do Atlas (limite de mensagens em 06/12). A Fase 3 não deve começar sem revisão do Atlas.
- Para ser independente, o auditor precisa de acesso ao que audita. Peço código, testes e o PDF de evidências.

## 9. Resposta aos 4 itens do pedido

1. Fase 2: sem descumprimento evidente no que o resumo mostra; os 5 critérios parecem cobertos pelos testes listados no resumo.
2. Fase 1: as revisões resolveram os três pontos citados (referência circular, família de 2m valores-p, seq). Restam a nula do binomial e a declaração conjuntivo/disjuntivo.
3. Experimentos: nenhum erro aritmético encontrado; leituras a corrigir ou registrar em E1–E8, com destaque para E1.
4. Documento formal: este.

## 10. Condições recomendadas antes da Fase 3

1. Executar e ancorar o primeiro checkpoint (A1).
2. Confirmar backup compatível com WAL e testar restauração (A3, A4).
3. Definir identidade e origem do aprovador (A2) e reconciliar a contagem de linhas (A6).
4. Declarar a hipótese nula do binomial e o regime conjuntivo/disjuntivo dos critérios (seção 5).
5. Registrar o holdout como parcialmente exposto e definir validação forward (E1).
6. Gravar as salvaguardas como regras permanentes sob titularidade do Kauã (seção 8).
7. Revisão da Fase 2 pelo Atlas.

Nenhuma conclusão deste documento promete resultado financeiro. Nenhuma estratégia tem vantagem declarada.
