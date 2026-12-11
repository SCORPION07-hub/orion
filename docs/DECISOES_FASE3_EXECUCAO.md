# Decisões da execução da Fase 3 — ORION

**Status:** documento vivo. Cada decisão registra opções consideradas e
justificativa. **Estas decisões foram tomadas pela Debi (coordenadora da
execução) sob a autorização geral do Kauã de 10/12/2026 (19:09)** — "corrigir
TODOS os defeitos do ORION, decidindo todas as pendências (P-01–P-52, 7
decisões contestadas do Atlas, erratas B5)". **NÃO são aprovações do Atlas.**
O Atlas vai revisá-las no final. Nada aqui deve ser apresentado como
aprovação do Atlas.

**Critério de decisão (aplicado a todas):** mérito técnico; falha fechada
(fail-closed); nenhuma mudança de critério para facilitar aprovação; na
dúvida, a opção mais conservadora; histórico append-only preservado
(correção gera novo registro, nunca reescreve); nada decidido sem evidência
nos documentos (diagnóstico, plano, revisão integrada, auditoria) ou no
código/banco.

**REGRA ANTI-MASCARAMENTO (correção direta do Kauã, 10/12/2026, 19:35) —
vale acima de tudo neste documento e em toda a execução:** "é pra vc
resolver os problemas nao pra vc mascarar eles". PROIBIDO mascarar — nenhum
destes conta como "resolvido": (a) reetiquetar um defeito como "achado aberto
documentado" e declarar a missão concluída; (b) afrouxar, mudar ou
reinterpretar um critério, limiar ou teste para que ele passe; (c) contornar
o defeito em vez de corrigir a causa raiz (workaround, exceção, atalho,
exceção silenciosa); (d) ajustar parâmetro para salvar estratégia descartada
ou melhorar número; (e) esconder, suavizar ou omitir falha em relatório,
commit ou documento. COMO RESOLVER DE VERDADE: cada problema se resolve na
causa raiz, com código, metodologia ou dado corrigido e teste que prova a
correção; se resistir, buscar outra abordagem, reconstruir o componente,
refazer a metodologia — não pular para o próximo deixando o anterior
"documentado". Só o PROVADO impossível pode ser encerrado sem correção de
código — e o encerramento, nesse caso, É a resolução: provar com busca
exaustiva e evidência (ex.: o experimento de 90% não existe em nenhum
registro — a correção é remover a alegação falsa e registrar a prova da
busca). Documentar sem provar não vale. O veredito "ORION não demonstra
vantagem estatística" não é defeito a mascarar nem a fabricar: resolver,
nesse ponto, é garantir que motor, critérios e validação estão íntegros e
detectariam vantagem SE ela existisse — e reportar o veredito real, seja ele
qual for. A re-auditoria final verifica explicitamente a ausência de
mascaramento (nenhum critério afrouxado para passar, nenhum teste contornado,
nenhuma correção apenas cosmética, nenhum problema estacionado em lista); se
encontrar mascaramento, o trabalho não está concluído. Esta regra REVOGA a
válvula de escape anterior ("achado aberto documentado" como forma de
encerrar item sem correção). Itens já entregues foram re-auditados contra
esta regra em 10/12/2026 (ver log de coordenação `/tmp/fase3-etapa1-coord-log.md`):
resolvidos de verdade (N1/N2, B5, EVO-1, E1, A7-1, FAM-1/U17, Holm, WF-1,
vocabulário forward, COST-1, SEL-1, PF-3, SEL-2-parcial, BIN-1-parcial);
NÃO resolvidos — pendentes com dono e prazo na Wave 2, não estacionados:
fiação do gate E11 no seletor, fiação forward do `recommend()` (SEL-2, exige
cálculo de blocos A8/R4 + extensão da `evidence_table`), F-R1-1/F-R1-2 nos
scripts (`run_exp2.py`, `reevaluate_lab.py:230`), EVO-ERRATA, docstring
"15 tabelas" em `monitor.py:252`; SOB VERIFICAÇÃO: E2 (congelamento
registrado, não imposto por recusa — confirmar na re-auditoria que nenhum
tamanho não-congelado entra silenciosamente em avaliação real) e D-X1
(`test_structure` — atualização só vale com justificativa de arquitetura
aprovada e proibições de `binance`/`ccxt`/`yfinance` intactas).

---

## P-01 — DH-§8.1 / DH-F4.2 — Substituir o gate morto do Luffy

**Decisão:** Atlas como auditor; Kauã como autoridade final. O veredito NÃO
VERIFICADO da Fase 3 é **preservado**, não apagado. Aplicar a substituição
documental (G-LUFFY) com a ressalva registrada.

**Opções consideradas:** (a) Atlas como auditor (proposta do diagnóstico §1);
(b) outra forma a definir. **Justificativa:** a revisão VERIFICOU a decisão 1
do Atlas (coerente com a saída do Luffy e o gate morto). Ressalva: o Atlas
audita decisões que ele próprio propôs (2–12); a independência repousa só em
Kauã como autoridade final — aceitável, mas registrado: não há auditor
independente neste ciclo.

## P-02 — DH-F4.1 — Autorizar o início da Fase 4

**Decisão:** NÃO autorizada. A Fase 4 continua sem autorização. A base da
Fase 4 (F4-BASE: diretórios, documentos, scripts de pacote) pode ser criada
como infraestrutura preparatória (ver P-06–P-10), mas nenhum experimento
forward, nenhuma coleta forward e nenhum uso do holdout.

**Justificativa:** a ordem do Kauã de 10/12/2026 (19:09) autoriza corrigir
defeitos, não iniciar a Fase 4; a autorização de 18:11 já dizia "Não iniciar
a Fase 4".

## P-03 — DH-§8.2 / DH-F4.12 — Pré-aprovar o texto canônico das 14 erratas B5

**Decisão:** APROVADO — executar as 14 erratas com os textos finais
revisados da revisão integrada §2.1 (`docs/B5_ERRATAS_CANONICAS.json`), com
**uma correção de identificador**: a errata E-B5-13/seq 26 usa o id do banco
`ac2fe96b-453a-403e-8bec-3b8ba6bcc9bb` (os docs citam `…-9bec-…`, errado em
todos eles — verificado no banco real, statement idêntico). Incluir as 2
revisões B5b (§2.2) — revisão, não revogação (ver P-34).

**Justificativa:** as 14 afirmações são demonstradamente falsas (todas com
R1 p > 0,05; 6 com bootstrap None; 8 com IC negativo); a revisão conferiu os
números no banco; o script foi validado numa cópia /tmp (14/14, originais
intactos, guarda de idempotência corrigida e revalidada).

## P-04 — Texto substituto do critério B5 (plano §3.3, item 2) e vínculo `errata_de:`

**Decisão:** APROVADO o texto substituto da revisão §2.3 como novo critério
objetivo do B5, e o vínculo `errata_de:<learning_id>` em
`evidence_refs_json` e/ou `AnalysisReport`. Sem coluna `correction_of`
(`learnings` não a tem; nenhuma ALTER TABLE em tabela append-only).

**Justificativa:** o critério do plano, como escrito, é inexequível (X5);
o substituto da revisão é verificável por consulta.

## P-05 — Correção das 17 referências §6.1/§6.2 do plano

**Decisão:** APROVADO — aplicar o mapa da revisão §2.4 (destino correto:
§10.1 para a série "nº N", §10.2 para a série A).

**Justificativa:** correção factual verificada pela revisão; sem ela, a
leitura do plano nas fases A–F erra o destino das referências.

## P-06 — DH-F4.7 — 7 instantes de congelamento por série

**Decisão:** os 7 instantes são os da tabela publicada em FASE4 §4.2.1.2.
NÃO ler os manifestos de `storage/history_4y/` para obtê-los (o holdout
nunca é acessado). `docs/FREEZE_FORWARD_v1.json` é gerado a partir da
tabela publicada, com a fonte declarada no próprio arquivo.

**Justificativa:** os valores já são públicos no documento; relê-los do
holdout violaria o limite duro.

## P-07 — DH-F4.8 — Exceção `!storage/forward/` no `.gitignore` e retenção

**Decisão:** APROVADO — confirmar a exceção e a retenção dos lotes como
desenhado (lotes como fonte de verdade, acumulado derivado).

## P-08 — DH-F4.13 — Emenda aditiva do vocabulário `forward`

**Decisão:** APROVADO — abordagem aditiva (`segment="forward"` em `lab.py`
+ `contracts.py`, sem mudar os segmentos existentes).

## P-09 — DH-F4.4 — Holdout no pacote de auditoria

**Decisão:** NÃO. O pacote leva hashes + relatório de execução, nunca o
holdout.

## P-10 — DH-F4.9 — Hospedagem do agendador de coleta

**Decisão:** ADIADA. Nenhuma coleta forward está autorizada; nenhum host é
escolhido agora. O desenho assume cron nesta VM como hipótese de trabalho,
a confirmar quando (e se) a Fase 4 for autorizada.

## P-11 — G1 — Isenções aos chamadores legítimos de `run_experiment`/`learn()`

**Decisão:** impor `require()` sem exceção. O inventário de chamadores
legítimos (plano, fase A) é a lista de quem deve ter aprovação vinculada;
nenhum caminho de gravação fica isento.

**Justificativa:** a isenção seria uma porta para repetir o defeito que o
G1 corrige.

## P-12 — E12 — Script do freeze no inventário H1

**Decisão:** o script do freeze (a criar numa fase futura autorizada) entra
no inventário H1 e segue a mesma regra: sessão com aprovação, ou leitura
só de manifestos, sem séries. Não existe script de freeze no repo hoje.

## P-13 — DH-§8.4 / DH-F4.5 — N das simulações do R1

**Decisão:** **N = 100.000** (recomendação da revisão §3.4.4).

**Opções consideradas:** (a) N=10.000 (Atlas); (b) N=100.000 (revisão).
**Justificativa:** potência 0,995 vs 0,677 no marco de 12 meses;
resolução no limiar k ≤ 32 vs k ≤ 2; custo re-medido 245,2 s/rodada
(~4,1 min), aceitável para uma rodada de avaliação. A limitação de
N=10.000 (k ≤ 2, potência 0,677) fica registrada como alternativa
rejeitada.

## P-14 — DH-§8.4 / DH-F4.5 — Repartição de alfa

**Decisão:** confirmada 0,01 (12 meses) / 0,04 (24 meses), como provisória
no desenho. Sem alteração.

## P-15 — DH-B.2 — Regra única R-FAM e tabela do livro-razão (U17)

**Decisão:** APROVADO a regra R-FAM (§3.5.4): **m=14 nos registros
históricos e nas erratas; m=15 para decisões futuras e para a janela
histórica como um todo**. Autorizada a tabela nova do livro-razão (U17),
append-only, com o rigor da Fase 2.

**Justificativa:** reescrever `family_m` no banco seria reescrever o
passado; a recorrigição com outro m é reinterpretação documentada, nunca
UPDATE. Verificado numa cópia: m=15 vs m=14 não muda nenhum veredito
histórico (15/15).

## P-16 — E8 — Família decisória: m (R1 apenas) ou 2m

**Decisão:** manter **2m** (Bonferroni `p·2m`) como correção decisiva.

**Justificativa:** 2m é conservadorismo deliberado já presente no seletor;
relaxar para m enfraqueceria o critério. O preço (mais conservador) fica
registrado. O livro-razão registra o fator por evento.

## P-17 — DH-§8.5 — Reparo do WF `== 6` (SEL-1)

**Decisão:** opção **(b2)**: regra `ceil(2W/3)` com pré-condição
separada `wf_windows ≥ 4` (recomendação técnica do especialista, a partir
da análise quantificada W=1–14). Esclarecimento D-X14 (Wave 3/4): a
fórmula canônica é `ceil(2W/3)` com a pré-condição separada — o texto
anterior escrevia `max(4, ceil(2W/3))`, ambíguo; o exemplo trabalhado
da própria decisão ("3/4 em W=4") e o código usam `ceil(2W/3)` com a
pré-condição separada. O código já estava certo; nenhuma mudança de
comportamento.

**Opções consideradas:** (a) `==` → `>=` — sozinha não é reparo (29% em
W=14; insatisfazível em W=2–3); (b) `>=` + piso proporcional — sofre
não-monotonicidade sem a pré-condição separada; (c) janelas fixas — exige
E2/P-22 e descarta evidência; (d) blocos A8 como substituto — única
estrutural para 1d, mas exige cálculo novo de blocos + P-19. (b2) dá
10/14 (71%) no segmento de 4 anos e 3/4 em W=4.

## P-18 — DH-F4.3 (C6) — Contrato da reprovação (SEL-2)

**Decisão:** manter o mapeamento de `reprovar` via `evidence_summary`
(sem ampliar o enum de `action`) **E** exigir marcador legível por
máquina (`decision_code` + `rejection_criteria`) e acessor único
(`verdict_of`), com teste de que consumidores distinguem reprovar de
inconclusivo.

**Justificativa:** o mapeamento sozinho é insuficiente — uma reprovação
gravada como `action="ficar_de_fora"` é indistinguível de um inconclusivo
para quem lê só `action` (provado por protótipo). O marcador fecha a
lacuna sem mudança de contrato.

## P-19 — DH-F4.5 — Limiares A1–A12/R1–R4, PF `inf`, A6 ×1,5, A4

**Decisão:** APROVADOS os limiares como propostos na Fase 4, **com as
correções da revisão**: A6 por mercado (E5); A11 conjuntivo vs. aprovação
restrita (E6); R3 com `n_months ≥ 12` e R4 sobre blocos avaliados (E7); A2
contra meses esparsos (E9); A10 com benchmark bruto declarado (E17); e a
documentação formal da limitação de resolução do A7 (§3.4.5). PF `inf`
(sem perdas) **não** passa sozinho no critério 2 — sem perdas observadas
não é evidência (mesmo tratamento do PF-None). Multiplicador A6 ×1,5.
Efeito mínimo A4 = 0,2%/trade (ver P-29).

## P-20 — DH-§8.6 / DH-F4.6 — Custos B3/FIIs e proventos

**Decisão:** emolumentos ~0,03% confirmados (verificados com a tabela B3:
0,0300% total, ADTV ≤ R$ 3 mi); slippage 10 bps mantido como hipótese de
trabalho documentada, **com medição obrigatória antes do congelamento**
(medir o spread médio observado nas séries — sem fonte, "conservador" é
afirmação sem número); proventos ajustados como default (o tratamento
histórico é desconhecido — registrado).

## P-21 — E1 — Estender o descritor do experimento

**Decisão:** APROVADO e já implementado (commit `c1843be`): `_descriptor`
com `r1_n_sims`, `r1_seed_base`, `bootstrap_n_resamples`,
`bootstrap_seed`, `wf_train_size`, `wf_test_size`, `family_m`. Mudar
qualquer um produz experimento novo, nunca UPDATE.

## P-22 — E2 — Congelar os tamanhos de WF por timeframe

**Decisão:** APROVADO — `wf_1h = (4320, 2160)`, `wf_1d = (250, 125)`,
incluídos no descritor e no `result_summary`; corrigir RELATORIO_FASE3
§3.2.

## P-23 — E11 / D-31 — Gate de atomicidade da reexecução

**Decisão:** APROVADO — tudo-ou-nada por conjunto de avaliações;
enquanto houver mistura de Ns, o seletor recusa-se a decidir
(falha fechada).

## P-24 — D-30 (U17) — Teto de m por marco como invariante do livro-razão

**Decisão:** APROVADO — registrar os tetos (m ≤ 50/200 com N=10.000;
m ≤ 500/2.000 com N=100.000). Com N=100.000 decidido, os tetos
operativos são 500/2.000.

## P-25 — D-27 (Holm) — Implementar Holm no lab ou remover "reportada"

**Decisão:** implementar Holm no lab (campo no `result_summary`,
reportado; Bonferroni continua decisivo).

## P-26 — BIN-1 — Hipótese nula alternativa para o binomial

**Decisão:** o binomial permanece permanentemente como métrica
complementar rotulada; **nenhum nulo alternativo é proposto nesta rodada**
(nenhum foi proposto e validado; inventar um agora seria adivinhar). A
lacuna fica aberta e documentada. A quarentena (rótulo + guarda de
leitura) entra independentemente dela.

## P-27 — E10 / D-21 — Reordenar SEL-2/COST-1 e reposicionar DH-F4.5

**Decisão:** APROVADO — COST-1/A6 antes de SEL-2; DH-F4.5 no portão de
entrada da fase B; limiares provisórios marcados como tais até o
congelamento.

## P-28 — DH-C.1 / §10.2 A1 — Piso SAMP-1 de existência em `learn()`

**Decisão:** **piso 5** (recomendação da revisão §4.7), valendo para o
global; sem global registrado, não há célula (células gated pelo global).

**Justificativa:** o piso 10 perdeu o fundamento (binomial, proibido como
decisório por Kauã); o 5 reusa o limiar que o sistema já endossa (piso de
regime), elimina a inversão regime 5 > global 0 e descarta só os 6 casos
estruturalmente vazios.

## P-29 — DH-F4.5 (A4) — Efeito mínimo

**Decisão:** confirmado A4 = 0,2%/trade.

## P-30 — Onde vive a classe (SAMP-1 §4.4.5)

**Decisão:** via (i) — campo novo `evidence_class` no contrato
`LearningRecord` (recomendação da revisão). A classe é dado que decide
comportamento de consumidores; dado que decide comportamento merece campo,
não substring — o modo de falha do B5 era exatamente ler texto sem campo.

## P-31 — Perna de n da classe negativa (SAMP-1 §4.4.2)

**Decisão:** manter sem exigir n ≥ 30 (recomendação da revisão). PETR4
(n=14) permanece "negativa" em vez de "sem poder".

## P-32 — DH-C.2 / A10 (I14) — Acessor mediado (c) ou fallback (a)

**Decisão:** acessor mediado **(c)** (§5.9 da revisão) — satisfaz a intenção
da decisão 11 do Atlas sem mudar o contrato. Fallback (a) só se (c) se
mostrar inviável na implementação.

## P-33 — DH-C.3 (U04) — IC (de PF e por célula) como critério futuro

**Decisão:** descritivo nesta rodada. O IC de PF/por célula NÃO vira
critério; só com DH-F4.5 futura.

## P-34 — DH-C.4 (B5b) — Hipótese motora exige IC positivo para existir?

**Decisão:** NÃO. As 2 hipóteses motoras são **revisadas** (citam o IC, §2.2
da revisão), não revogadas. Elas são explicitamente hipóteses a validar, e
o motor corrigido cita o IC. Se uma decisão futura exigir IC positivo para
a existência da hipótese, a revogação será a escolha correta — não agora.

## P-35 — Enum separado para força da negativa (SAMP-1 §4.4.4)

**Decisão:** manter `baixa` para todas as classes não-positivas. Sem novo
enum; não bloqueia nada.

## P-36 — Teste de entradas aleatórias por célula (SAMP-1 §4.4.3)

**Decisão:** ADIADO — trabalho novo pré-registrado, fora desta rodada. A
perna R1 por célula fica "n/a por célula".

## P-37 — Sequenciamento SAMP-1 × U06 (X2)

**Decisão:** confirmado — a fase C pode usar o cálculo de poder da revisão
§4.5 como insumo documentado, sem aguardar a implementação de U06 na
fase E.

## P-38 — DH-§8.3 (H1) — Cargas passadas + destino dos testes

**Decisão:** opção **(A)** — cargas passadas validadas retroativamente como
fato consumado, com registro append-only da exceção + proibição de
repetição. Testes de regressão: **(ii) reescrever com fixtures
sintéticas** — remove a dependência do holdout da suíte por completo
(exigido pelo limite duro "nunca acessar o holdout"; (i) manteria leituras
do holdout na suíte; (iii) perderia a cobertura dos testes). Os valores
reais da regressão ficam preservados como referência com hash no documento
H1.

## P-39 — DH-D.2 (Q1/U05) — Destino do volume zero

**Decisão:** **quarentena** — candles com volume zero são excluídos da
geração de sinais (BUY e SELL) e dos backtests, com a exclusão registrada
no manifesto. Sinalização mínima no manifesto entra de qualquer forma.

**Justificativa:** um candle sem nenhum trade não tem descoberta de preço;
qualquer sinal sobre ele é espúrio. O TrendRSI já bloqueava BUY com
ratio 0, mas SELL (só EMA) operava sobre candles sem volume.

## P-40 — DH-D.3 (PROV) — Tratamento de proventos

**Decisão:** ajustado como default; séries com tratamentos diferentes são
marcadas como incomparáveis no manifesto e o lab recusa comparação entre
tratamentos.

## P-41 — DH-E.1 (U05) — Limiar de divergência entre fontes

**Decisão:** divergência além do limiar → quarentena + decisão humana.
Limiar: ver P-42.

## P-42 — DH-F4.11 (V9) — Limiar de alerta de salto de preço

**Decisão:** adotados os valores propostos ±30% (1h cripto) / ±25% (1d),
como provisórios até medição (são propostas do desenho, não valores
medidos — a revisão só registrou que "limiares a calibrar" não nomeava o
V9).

## P-43 — DH-E.3 (U13) — Mecanismo de âncora externa

**Decisão:** OpenTimestamps como primeira opção, **com a validação técnica
como item de trabalho**: instalar/usar cliente `ots`, carimbar um
checkpoint, verificar o carimbo contra a blockchain via calendário
público, e registrar o que conta como validação (critério, responsável,
prazo). Se o OTS se mostrar inviável, o fallback é gist. Até lá, o nome
correto continua "espelho local" (M10).

## P-44 — DH-E.4 (U10) — Pré-registro do estudo de regime

**Decisão:** ADIADO — U10 é upgrade, fora do escopo de correção de
defeitos; o pré-registro só será decidido quando o estudo for autorizado.

## P-45 — DH-E.5 (U11) — Limiares do monitor v1 (§4.6.2)

**Decisão:** adotados os valores de §4.6.2 como **provisórios**, marcados
como tais no relatório do monitor.

## P-46 — DH-E.6 (U15) — Cada ativo novo

**Decisão:** cada ativo novo exige sua própria decisão com pré-registro; o
protocolo em si não precisa de decisão. Nenhuma expansão de universo nesta
rodada.

## P-47 — DH-E.7 (U16) — Pré-registro do estudo de sazonalidade/horário

**Decisão:** ADIADO — U16 é upgrade, fora do escopo de correção de
defeitos.

## P-48 — DH-E.8 (DH-F4.10) — Publicação descritiva antes do patamar 2

**Decisão:** silêncio total até o primeiro veredito forward. Nenhum boletim
nesta rodada.

## P-49 — DH-E.9 (DH-F4.14) — Envio ao auditor

**Decisão:** processo vigente mantido — anexação manual pelo Kauã +
confirmação ("já"), com log de envio. Sem mudança de código.

## P-50 — DH-F.1 (DUP) — Fundir `trend_rsi.py` e `trend_rsi_breakout.py`

**Decisão:** NÃO fundir (plano §6.1 nº 4). As demais duplicações (DUP) são
unificadas com testes de equivalência por call site.

## P-51 — Correções documentais (D-32/D-33/D-34/E4)

**Decisão:** APROVADAS as quatro: (a) RELATORIO_FASE3 §5.3 WF MACD ETH 1d
para 1/3; (b) `n_rows` da resposta à §15 §2.1 para 17.544/731/502; (c)
defeitos (f1)/(f2) da resposta à §15 (§4.2/§5 cortada e distribuição de n
das células); (d) reformulação da conclusão da resposta §6 sobre as 1d.

## P-52 — `symbol`/`timeframe` do `AnalysisReport` consolidado

**Decisão:** APROVADO — `symbol="CONSOLIDADO"`, `timeframe="—"`, com o
`summary` declarando o escopo.

---

## Outras decisões (fora da lista P-01–P-52)

### D-X1 — `test_structure` × `streamlit` (falha pré-existente da suíte)

**Decisão:** alterar o teste para admitir `streamlit` e `plotly` como
dependências do painel (dashboard aprovado por Kauã, commit `4af852c`).
Mantida a proibição de `binance`/`ccxt`/`yfinance` e demais dependências
não autorizadas. A intenção do teste é barrar dependências de execução/
corretora e fontes não aprovadas, não o painel somente-leitura aprovado.

### D-X2 — `_verdict` exige IC positivo E R1 (desvio de desenho)

**Decisão:** manter IC positivo **E** R1 corrigido < 0,05 (implementação
do Especialista 2, commit `d353461`). A Fase 4 §4.1.3 (d) exigia só o IC.
**Justificativa:** mais rigoroso, falha fechada; os 14 replays passam nos
dois desenhos; o R1 já é calculado e armazenado, então exigi-lo não custa
nada e fecha o buraco "R1 ignorado" que o diagnóstico encontrou.

### D-X3 — Correção do identificador E-B5-13

**Decisão:** o id correto é o do banco (`ac2fe96b-453a-403e-8bec-…`); todos
os docs (revisão, diagnóstico §5, plano §3.3, resposta à §15) citam
`…-9bec-…`, errado. A errata usa o id do banco; a correção está
documentada em `docs/B5_ERRATAS_CANONICAS.json` (`correcoes_de_identificador`).

### D-X4 — Escopo: upgrades U01–U20

**Decisão:** os 20 upgrades, como itens independentes, estão FORA do escopo
desta ordem (a ordem é corrigir defeitos, não construir capacidades novas).
As partes de upgrade que o plano ata à correção de um defeito entram como
parte dessa correção: U17 (livro-razão, parte de FAM-1), U03 (sensibilidade
a custos, parte de COST-1), U04 (IC de PF/por célula, parte de SEL-MIX),
U12 (cache, parte de PERF). Os demais upgrades ficam para decisão futura.

### D-X5 — B-10 (restore destrutivo, bloqueador novo da auditoria)

**Decisão:** B-10 é puxado para a frente da Wave 2 (primeiro item, prioridade
de bloqueador), em vez da Wave 1. **Justificativa:** o mapeamento recomendou
puxá-lo para a Wave 1, mas o W1-B1 está editando `core/memory.py` (DDL U17)
em paralelo; o B-10 vive em `restore()` no mesmo arquivo. A prioridade é
preservada (primeiro da Wave 2) sem risco de conflito de edição.

---

## Registro de alterações

- 10/12/2026 (coordenação): criação com P-01–P-52 decididos e D-X1–D-X4.
  Base: autorização geral do Kauã de 10/12/2026 (19:09). Revisão do Atlas
  pendente no final.
- 10/12/2026 (Wave 2a, I-68): F-R1-1/F-R1-2 resolvidos de verdade nos
  scripts — `run_exp2.py` (R1 corrigido `min(1, p·2·m)`, m=15, ×30;
  binomial fora do caminho decisório, complementar ×30) e
  `reevaluate_lab.py` (R1 corrigido m=14, ×28; binomial complementar
  ×28; Holm estendido aos 28 valores-p) — com testes red-green em
  `tests/test_wave2a_h1_r1.py` (25 testes, todos verdes). Os itens
  "F-R1-1/F-R1-2 nos scripts" saem da lista de pendentes do
  anti-mascaramento acima e passam para a lista de resolvidos. Sem
  mudança de critério para facilitar aprovação: os vereditos
  históricos não mudam (EXP-2 segue DESCARTADA; EXP-1 segue sem
  célula aprovada).

## D-X6 — E2: impor o congelamento de WF no lab (não só registrar)

**Decisão:** `run_experiment` RECUSA (fail-closed) tamanhos WF que não sejam
os pares congelados (`wf_1h=(4320,2160)`, `wf_1d=(250,125)`) para o
timeframe. Jobs sintéticos (`simulation.py`, 100/50) passam por override
EXPLÍCITO, registrado no descritor (visível, nunca silencioso).

**Justificativa:** a verificação da Wave 2a (W2-C, commit `b852649`) provou
que tamanhos não-congelados entram em avaliações reais via ciclos de
simulação (`simulation.py:120` passa `job["train"]/job["test"]` sem
validar) — "registrado, não imposto" não fecha o defeito E2. A recusa com
override explícito preserva os jobs sintéticos e fecha o caminho real.
Implementação na Wave 2b (`learning/lab.py` + `learning/simulation.py`).
Decidida pela Debi sob autorização geral do Kauã de 10/12/2026 (19:09);
NÃO é aprovação do Atlas.

## D-X7 — G1: chamadores de produção autorizam a hipótese que executam

**Decisão:** `learning/simulation.py::run_cycle` e
`learning/sensitivity.py::run_cost_sensitivity` devem autorizar a hipótese
que executam (`authorize(..., action_id="experimento:<hypothesis_id>")`)
antes de chamar `run_experiment`. Sem atalho, sem aprovação genérica. Os 9
testes com `PermissionError` após a fiação do gate (W2-C, `b852649`) são o
comportamento correto, não regressão — os testes devem autorizar em seus
helpers. Implementação na Wave 2b. Decidida pela Debi sob autorização geral
do Kauã de 10/12/2026 (19:09); NÃO é aprovação do Atlas.

## Esclarecimento P-35 (coordenador, 11/12/2026 — consequência decidida, não critério novo)

Com a P-35 aplicada no `learn()` (Wave 2b, commit `d2be878`): célula sem
IC próprio é sempre `baixa` e NÃO gera hipótese motora — o motor passa a
propor só a hipótese global. É consequência direta de P-35 + SAMP-1
§4.4.3 (IC herdado não conta para a célula) + EVO-1 (propor só a partir
de evidência positiva). A opção (b) — exceção para célula com IC herdado
positivo + n≥30 + R1 significativo — foi REJEITADA por contradizer a
letra da P-35. Global com IC positivo mas R1 não significativo vira
`sem_poder` → `baixa`; global com PF `inf` vira `sem_poder` → `baixa`
(o classificador exige PF finito > 1). Decidido pela Debi sob autorização
geral do Kauã de 10/12/2026 (19:09); NÃO é aprovação do Atlas.

## RE-AUDITORIA FINAL (11/12/2026) — veredito: FASE 3 NÃO CONCLUÍDA

Re-auditoria independente (commit `fdddea4`, `docs/FASE3_REAUDITORIA_FINAL.md`):
**72/120 corrigidos, 47 NÃO CORRIGIDOS, 1 fora de escopo decidido (I-38).**
Wave 1: 16/16. Wave 2: 46/50. Wave 3: 2/18. Wave 4: 8/36.
Suíte: 988 testes OK sob `python3` do sistema. Nenhum mascaramento encontrado.
Pendentes: I14, I-09, I-59, I-68 (Wave 2) + 16 menores (Wave 3) + 27 (Wave 4).
Decisão do coordenador: executar as Waves 3 e 4 agora, com dono por item,
sob a autorização geral do Kauã de 10/12/2026 (19:09). Nenhum relatório
intermediário ao agente principal; o relatório final único sai só quando
restarem ZERO defeitos conhecidos E nenhuma re-auditoria apontar mascaramento.
Todas as decisões abaixo foram tomadas pela Debi sob essa autorização;
NÃO são aprovações do Atlas — o Atlas as revisa no final.

## D-X8 — I-09: `risk/` resolve-se por INTEGRAÇÃO, não por dormência

A dormência declarada em `risk/__init__.py` (`DORMANT = True`, C `c025e7e`)
é disposição documentada, não correção da causa raiz (re-auditoria §1, I-09).
**Decisão:** integrar o módulo de verdade — (a) corrigir I-35 na causa raiz
(`position_size()` consulta o bloqueio por drawdown; chamadores consultam
`allow_new_trade`/`.blocked` antes de abrir posição), (b) dar ao `risk/` um
caminho de chamador real (autoridade única de dimensionamento usada pela
simulação e pela demo), com testes provando que o bloqueio por drawdown
bloqueia de fato (a demo deve ficar dentro do limite), (c) remover o flag
de dormência quando a integração pousar. Rejeitadas: manter dormente como
"resolução" e remover o módulo (o gerenciamento de risco é componente
desenhado do ORION). Decidida pela Debi sob autorização geral do Kauã de
10/12/2026 (19:09); NÃO é aprovação do Atlas.

## D-X9 — M-27: corrigir a mistura MTM/liquidação no Calmar em código

Documentar a mistura como "convenção" não a corrige (re-auditoria §1, M-27).
**Decisão:** corrigir `strategies/metrics.py::calmar_ratio` para base
consistente — numerador E denominador em MTM (Calmar padrão: retorno
anualizado da curva de equity MTM / drawdown máximo da mesma curva) —
documentar a base escolhida e medir o efeito contra o valor antigo
(~0,15% alegado). Rejeitado: manter a mistura documentada como convenção
sem decisão do Atlas. Decidida pela Debi sob autorização geral do Kauã de
10/12/2026 (19:09); NÃO é aprovação do Atlas.

## D-X10 — I-28/I-29: MACD BTC 1h — INVESTIGAR rebaixado a INCONCLUSIVO; frase corrigida

I-28: o veredito INVESTIGAR apoia-se numa janela única com PF 134,50, que
o próprio diagnóstico identifica como artefato de 2 perdas mínimas
(`docs/DIAGNOSTICO_MACD_BTC1H.md:161`). Nenhuma reavaliação com mais
janelas é possível sem holdout/forward, ambos não autorizados.
**Decisão:** rebaixar INVESTIGAR para **INCONCLUSIVO (sem evidência)** no
diagnóstico e na reavaliação do lab, registrando o artefato e que a
investigação aguarda dados forward. Não é mascaramento: o artefato está
documentado e o veredito fica mais fraco, não mais forte.
I-29: corrigir a frase do resumo do diagnóstico ("perdeu menos") para a
formulação fiel ao corpo ("quando perde, perde mais"), sem nenhuma alegação
de vantagem por trade. Decidida pela Debi sob autorização geral do Kauã de
10/12/2026 (19:09); NÃO é aprovação do Atlas.

## D-X11 — I-33/I-36/I-37: correção por execução, UMA vez cada, com pré-registro

Estes três itens só se corrigem executando o caminho no banco real — e
executar é operação, não só código. **Decisão:** autorizada UMA execução de
cada, nesta ordem: (1) o especialista PREPARA (script chamador + autorização
G1 + pré-registro escrito + prova fim a fim numa CÓPIA do banco real);
(2) o coordenador revisa e dá o go-ahead explícito no log de coordenação;
(3) só então executa no banco real, com backup fresco via API antes e
verificação depois. I-33: uma execução de `run_cycle` (evolução Nível 2)
no banco real, com o resultado registrado honestamente seja ele qual for.
I-36: aplicar os critérios de avanço às 17 hipóteses (transições append-only
em `hypothesis_states`); os critérios são revisados primeiro (D-X23).
I-37: uma execução do monitor sobre as avaliações reais, com o primeiro
relatório de monitoramento em `storage/reports/`. Saídas só-arquivo podem
ser produzidas pelo especialista; nenhuma escrita no banco real sem o
go-ahead do coordenador. Decidida pela Debi sob autorização geral do Kauã
de 10/12/2026 (19:09); NÃO é aprovação do Atlas.

## D-X12 — M-19: `evidencias/` versionado deliberadamente; demais evidências ignoradas

**Decisão:** `evidencias/` (pacote forward, F4-BASE) é versionado
deliberadamente — registrar a decisão aqui e no `.gitignore` (comentário)
— e acrescentar regras próprias de ignore para os demais locais de
evidência que NÃO devem ser versionados. A ausência de regra própria era
o defeito; a decisão explícita é a correção. Decidida pela Debi sob
autorização geral do Kauã de 10/12/2026 (19:09); NÃO é aprovação do Atlas.

## D-X13 — M-26: `win_rate_ci` (Wilson) entra como INFORMAÇÃO, não como portão

**Decisão:** fiar `win_rate_ci` no `evidence_summary` (exibido e registrado),
sem criar nenhum critério novo de aprovação — nenhum limiar muda, nenhum
veredito muda por causa dele nesta rodada. Se um dia virar critério, será
decisão explícita nova. Decidida pela Debi sob autorização geral do Kauã
de 10/12/2026 (19:09); NÃO é aprovação do Atlas.

## D-X14 — P-17: esclarecimento da fórmula (o exemplo trabalhado governa)

A re-auditoria (§1, B-04) notou: o texto da P-17 escreve
`max(4, ceil(2W/3))`, mas o exemplo trabalhado da própria decisão
("3/4 em W=4") e o código usam `ceil(2W/3)` com a pré-condição separada
`wf_windows ≥ 4`. **Decisão:** a fórmula canônica é `ceil(2W/3)` com a
pré-condição `wf_windows ≥ 4`; o texto da P-17 fica corrigido para ela.
O código já está certo; nenhuma mudança de comportamento. Decidida pela
Debi sob autorização geral do Kauã de 10/12/2026 (19:09); NÃO é aprovação
do Atlas.

## D-X15 — I-72: sincronizar o `.venv` com os pins (proibição era só da re-auditoria)

A re-auditoria registrou a correção do `.venv` como "proibida nesta
tarefa" — a proibição valia para a tarefa de auditoria (não tocar no
ambiente durante a verificação), não para a missão. **Decisão:**
sincronizar o `.venv` com os pins de `requirements.txt` (numpy==1.26.4,
pandas==2.1.4 etc.), provar que os dourados I-49 passam nos DOIS
intérpretes, corrigir o comentário falso de `requirements.txt` ("os
testes rodam" no `.venv`) e acrescentar uma verificação de versões
(teste ou script que afirma que as versões instaladas conferem com os
pins). Decidida pela Debi sob autorização geral do Kauã de 10/12/2026
(19:09); NÃO é aprovação do Atlas.

## D-X16 — I-73: quantificar a família efetiva (levantamento, não palpite)

**Decisão:** fazer o levantamento dos olhares exploratórios (banco:
`experiments`/`evaluations`; histórico git; scripts que calcularam
valores-p fora do lab) e registrar a família efetiva `m_eff` — ou, se
não for quantificável, um limite documentado com a implicação explícita
para os valores-p passados. Todos os olhares futuros passam pelo
livro-razão (U17, já implementado). Decidida pela Debi sob autorização
geral do Kauã de 10/12/2026 (19:09); NÃO é aprovação do Atlas.

## D-X17 — I-38: CONFIRMADO fora de escopo (P-44/D-X4)

Adaptação a regime é o upgrade U10, não defeito corrigível nesta fase;
volta quando (e se) o estudo for autorizado. Sem dono de correção nesta
onda. Decidida pela Debi sob autorização geral do Kauã de 10/12/2026
(19:09); NÃO é aprovação do Atlas.

## D-X18 — M-03: append-only — modelo de ameaça documentado + triggers provados

**Decisão (posição de partida; o especialista deve tentar mais e registrar
a tentativa):** os triggers `trg_*_no_update`/`no_delete` são a barreira
contra clientes SQL; proteção em nível de arquivo é permissão de SO, fora
do escopo desta fase. A correção é: (a) testes provando que os triggers
bloqueiam UPDATE/DELETE, (b) modelo de ameaça documentado, (c) permissões
restritivas do arquivo verificadas (0600). Se o especialista demonstrar
uma barreira em processo viável (ex.: authorizer), implementa-a em vez
disso e registra a mudança. Decidida pela Debi sob autorização geral do
Kauã de 10/12/2026 (19:09); NÃO é aprovação do Atlas.

## D-X19 — I-69: estudo de cobertura do bootstrap por simulação controlada

**Decisão:** implementar o estudo (S4 da auditoria): simular distribuições
conhecidas, calcular os ICs de 90% do bootstrap do spot e medir a cobertura
empírica; reportar o número medido honestamente, seja ele qual for. Sem
estudo, a cobertura segue não demonstrada. Decidida pela Debi sob
autorização geral do Kauã de 10/12/2026 (19:09); NÃO é aprovação do Atlas.

## D-X20 — I-70/M-06: defaults perigosos do backtest legado — fail-closed

**Decisão:** o caminho do lab exige prova de warm-up (portão) e custos
explícitos; o backtest legado direto deixa de aceitar silenciosamente
`warm_up=0` e custo zero — passa a exigir parâmetros explícitos (falha
fechada na ausência deles). Atualizar os chamadores existentes e provar o
novo comportamento com testes. Nenhuma avaliação silenciosa sem warm-up
ou sem custo. Decidida pela Debi sob autorização geral do Kauã de
10/12/2026 (19:09); NÃO é aprovação do Atlas.

## D-X21 — I-59: aplicar a reordenação da P-27 ao plano

**Decisão:** aplicar ao `docs/PLANO_ATUALIZACAO_ORION.md` a ordem decidida
na P-27 (COST-1/A6 antes de SEL-2; DH-F4.5 no portão de entrada da fase B).
A reordenação é documental; o caminho vivo é a Fase 4 (não autorizada,
P-02) — aplicá-la ao plano NÃO autoriza a Fase 4. Decidida pela Debi sob
autorização geral do Kauã de 10/12/2026 (19:09); NÃO é aprovação do Atlas.

## D-X22 — M-24: `verify_integrity` não escreve por padrão

**Decisão:** trocar o default de `verify_integrity(persist=True)` para
`persist=False` — a verificação não muta o sujeito que verifica, salvo
pedido explícito. Atualizar os chamadores. Decidida pela Debi sob
autorização geral do Kauã de 10/12/2026 (19:09); NÃO é aprovação do Atlas.

## D-X23 — I-36: revisar os critérios de avanço antes de aplicá-los

**Decisão:** revisar primeiro os critérios de avanço de hipótese (se
inexequíveis, corrigi-los por decisão documentada) e só depois aplicar as
transições às 17 hipóteses (D-X11). Nenhuma transição sem critério
executável. Decidida pela Debi sob autorização geral do Kauã de 10/12/2026
(19:09); NÃO é aprovação do Atlas.

## D-X24 — I-67: ordem de fontes B3 — Brapi primeiro nos dois caminhos

**Decisão:** alinhar os dois caminhos a Brapi-primeiro (Brapi é a fonte B3
configurada, com credencial; Yahoo como fallback), em `data/collector.py`
e em `data/history.py::fetch_b3_history`, com testes provando a ordem nos
dois. Decidida pela Debi sob autorização geral do Kauã de 10/12/2026
(19:09); NÃO é aprovação do Atlas.

## D-X25 — OTS: novo carimbo do manifesto (hash mudou com M-13)

O manifesto `docs/memory_checkpoints.json` mudou de hash
(`fe8b37cb…` → `3eef4ac0…`) com o backfill do `publication_commit`
(M-13). O recibo `.ots` e a `PROVA_ANCORA_EXTERNA.md` §8 atestam
o hash antigo; o gate G4.1 item 4 falha por isso. **Decisão:**
autorizado novo carimbo OTS do manifesto atual (mesma classe de
ação do carimbo da Wave 2c, já autorizado e executado): verificar
o hash imediatamente antes de carimbar (se mudou, carimbar o
hash corrente e registrá-lo), `ots stamp` + `ots verify`, e nova
§9 em `docs/PROVA_ANCORA_EXTERNA.md`. Decidida pela Debi sob
autorização geral do Kauã de 10/12/2026 (19:09); NÃO é aprovação
do Atlas.

## D-X26 — I-33: execução como especificada BLOQUEADA (B1/B2 provados)

Evidência: `docs/FASE3_I33_PRE_REGISTRO.md` §4 (provas em cópia).
B1: os 15 jobs originais não podem ser reconstruídos — o segmento
de desenvolvimento só existe no arquivo de 4 anos (proibido,
H1/P-38); os CSVs de 2 anos cobrem outra janela cuja segunda
metade É o holdout. B2: a sub-janela de 12 meses está rejeitada
PERMANENTEMENTE como veículo — 8/15 jobs recusados (série curta
para o warm-up) e os 7 restantes DUPLICAM trades nas células de
regime (medido: trend_rsi BTC 1h 561 vs 379 reais; macd 108 vs
72; V2 327 vs 224; ETH 1d 19 vs 16); executá-la corromperia o
registro de aprendizado. **Decisão:** (1) corrigir B3 e B4 em
código (ver D-X27 e o defeito novo B3); (2) provar o ciclo
corrigido fim a fim em cópias/sintético; (3) a execução no banco
real aguarda dados forward (coleta = Fase 4, não autorizada).
O item fica registrado abertamente como "execução pendente de
dados forward" — o defeito (sem chamador; ciclo nunca executado)
resolve-se no nível do código (chamador existe + ciclo provado +
bloqueadores de código corrigidos); a execução em si é trabalho
futuro, não declarado como feito. A observação do §5 (re-registro
via `learn()` sem novos experimentos) NÃO está autorizada — é
operação à parte, com decisão própria, para o Atlas pesar (o
mecanismo de erratas B5 já corrige as alegações falsas; um
segundo mecanismo de re-enunciado precisa de decisão explícita).
Decidida pela Debi sob autorização geral do Kauã de 10/12/2026
(19:09); NÃO é aprovação do Atlas.

## D-X27 — B4: `run_cycle` aceita o segmento `forward`

`learning/simulation.py::_ALLOWED_SEGMENTS` hoje só aceita
`desenvolvimento`/`validacao`; dados forward exigiriam o segmento
`forward` (vocabulário P-08) e rotulá-los de outro jeito seria
falsa rotulagem. **Decisão:** acrescentar `forward` aos segmentos
permitidos de `run_cycle`. Só código; provar em sintético/cópia;
nenhuma execução no banco real. Decidida pela Debi sob
autorização geral do Kauã de 10/12/2026 (19:09); NÃO é aprovação
do Atlas.

## D-X28 — I-36: R-T1–R-T4 APROVADAS; go-ahead para as 15 transições

Lido o documento `docs/FASE3_I36_CRITERIOS_E_TRANSICOES.md`
(verificação independente 15/15 dos critérios de replicação;
o defeito real é a ausência da função de transição). **Decisão:**
aprovar R-T1 (replicação segue FASE1 §8.3 passo 5, direto, sem
`em_validacao` — o experimento já ocorreu), R-T2 (motoras só
avançam com avaliação em validação; hoje 0 → permanecem em
`proposta`), R-T3 (escopo de aprovação `mudanca_estado_hipotese`),
R-T4 (`refutada` é final). "Confirmada" aqui significa que a
replicação executou e os números conferem com o experimento
original — NÃO significa vantagem provada (menor p R1 bruto
0,1528; nenhuma recomendação muda; 7/7 seguem `ficar_de_fora`).
**Go-ahead:** executar as 15 transições APÓS os leftovers e a
regressão do coordenador; a execução é do coordenador (backup
fresco via API + script + verificação), não dos agentes. Decidida
pela Debi sob autorização geral do Kauã de 10/12/2026 (19:09);
NÃO é aprovação do Atlas.

## D-X29 — B3 (segundo aspecto): `recommend()` devolve veredito, não exceção, em conjunto inconsistente

O banco armazenado tem `family_m` misto (V2 m=1, demais m=14) —
fato histórico, não reescrito (append-only). O gate E11 recusa
decidir sobre conjuntos mistos, mas hoje o faz levantando
`ValueError` no meio da decisão: `recommend(BTC, 1h)` levanta em
vez de responder, e o seletor fica sem conseguir decidir o
principal ativo. **Decisão:** `recommend()` (e o caminho forward)
sobre conjunto inconsistente (`family_m` ou N) devolve
`ficar_de_fora` com motivo explícito registrado no
`evidence_summary` — nunca levanta no meio da decisão. A recusa
permanece (nenhuma aprovação sobre conjunto misto); só a
expressão muda, de exceção para veredito. O pré-voo do
`run_cycle` (correção do B3) continua recusando ANTES de qualquer
escrita. Isso não afrouxa critério: nenhuma aprovação é concedida.
Decidida pela Debi sob autorização geral do Kauã de 10/12/2026
(19:09); NÃO é aprovação do Atlas.
