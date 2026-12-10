# Revisão integrada da Etapa 3 do ORION — documento consolidado

> **Status: RASCUNHO — PROPOSTA, NÃO APROVADA.** Trabalho de consolidação
> (pedido de Kauã, 09/12/2026). Nenhuma implementação: nenhum código, teste,
> dado ou banco foi alterado; nenhum commit foi feito; o holdout não foi
> aberto; nenhuma decisão humana é tomada aqui — tudo que exige autorização
> está na lista de pendências (§7), com o decisor indicado.
>
> **Repositório:** `~/workspace/orion`, HEAD `104bc33` (resposta à §15 do
> Atlas). **Data:** 09/12/2026.
>
> **Fontes consolidadas (lidas integralmente):** os 5 rascunhos de
> especialistas em `/tmp/revisao_integrada/` — `01_b5_erratas.md`,
> `02_r1a7.md`, `03_samp1.md`, `04_i14.md`, `05_auditoria.md` — e os
> documentos-base `docs/PLANO_ATUALIZACAO_ORION.md` (Etapa 2, commit
> `eb128c9`), `docs/RESPOSTA_ATLAS_ETAPA3.md` (commit `104bc33`),
> `docs/DIAGNOSTICO_ATUALIZACAO_ORION.md` (commit `4471584`),
> `docs/FASE4_ARQUITETURA_TECNICA.md`.
>
> **Artefatos de apoio (não commitados, em `/tmp/revisao_integrada/`):**
> `r1_recompute.py`, `r1_n10000.json`, `r1_recompute.log`,
> `calc_samp1.py`, `calc_samp1b.py`, `calc_samp1c.py`, `learnings14.json`,
> cópia somente-leitura `orion_ro.sqlite` e `dev_only/` (closes de
> desenvolvimento truncados; holdout nunca lido).

## Como ler este documento

- **RECOMENDAÇÃO** = proposta técnica dos especialistas; a decisão pertence
  a Kauã (autoridade final) e/ou ao Atlas, conforme indicado.
- **DECISÃO** = só existe quando Kauã/Atlas a tomam; nenhuma decisão do
  Atlas citada aqui como "PROPOSTA" (documento "ORION — DECISÕES TÉCNICAS
  DO ATLAS", 09/12/2026) foi tratada como autorização de execução.
- Números de seção do plano citados como "plano §X" referem-se a
  `docs/PLANO_ATUALIZACAO_ORION.md`; "resposta à §15" refere-se a
  `docs/RESPOSTA_ATLAS_ETAPA3.md`; "diagnóstico" refere-se a
  `docs/DIAGNOSTICO_ATUALIZACAO_ORION.md`.

## Correções transversais aplicadas nesta consolidação

Os rascunhos corrigem erros de documentos anteriores — inclusive do commit
`104bc33`. As correções abaixo valem para todo este documento; os erros
corrigidos **não** são repetidos em nenhuma seção.

| # | Erro corrigido | Correção aplicada aqui |
|---|---|---|
| (a) | Mapa de referências §6.1/§6.2 da resposta à §15: sugeria que a série "nº N" aponta para a lista R1–R7 no início da §6 do plano; a própria resposta se contradiz (l. 46 diz 17 ocorrências; l. 1899 e l. 2218 dizem 11). | A série "nº N" aponta para **§10.1** (mesmo número, conteúdo casa item a item); "§6.2 A?" → **§10.2**. Contagem correta: **17** (13 × §6.1 + 4 × §6.2). Mapa completo em §2.4. |
| (b) | Briefings anteriores citavam o critério B5 do plano como "§3.1". | O critério B5 está na **§3.3 "Ciclo de aprendizado" (linha 830)**, item 2. Usado §3.3 em todo o documento. |
| (c) | Recomendação SAMP-1 da resposta à §15: piso 10, fundado exclusivamente no binomial sob correção ×30. | Fundamento **descartado** por proibição expressa de Kauã (binomial é métrica complementar, BIN-1, nunca decisório). Recomendação **mudou para piso 5** (alinhado ao piso de regime já existente), com a classificação carregando o significado (§4). |
| (d) | Resposta à §15: N=10.000 com limitação documentada (P2) ou N=100.000 (P1). | Recomendação do rascunho 02: **N=100.000** (potência 0,677 → 0,995 no marco de 12m; custo 220 s/rodada). Apresentada como RECOMENDAÇÃO; a decisão é de Kauã/Atlas (§3). |
| (e) | m=14 e m=15 circulam em documentos diferentes sem regra que os reconcilie. | Regra única **R-FAM** (§3.4): m=14 nas erratas B5 e nos registros históricos (fato gravado, nunca reescrito); m=15 para decisões futuras e para a janela histórica como um todo. Os dois números coexistem sem contradição porque corrigem defeitos distintos (B5 vs. FAM-1). |
| (f) | Defeitos do próprio documento de resposta à §15 (commit `104bc33`), encontrados pelo rascunho 03. | (f1) A §4.2/§5 da seção 3 está **cortada no arquivo**: a linha 1130 contém literalmente `[truncated 6019 chars]` — o conteúdo perdido não é recuperável do arquivo e não foi reconstruído. (f2) A distribuição de n das células lista **26 valores para 25 células** verificadas (soma dos n = 779); distribuição verificada: `1, 1, 2, 2, 2, 2, 2, 3, 3, 4, 4, 4, 5, 9, 9, 11, 12, 14, 14, 17, 55, 60, 94, 164, 285` — cinco células com n = 2, não oito. Registrados como defeitos a corrigir no documento (§6, D-R3-1/D-R3-2). |
| (g) | `n_rows` do desenvolvimento na resposta à §15 (§2.1): 17.280 (BTC 1h) e 502–512 (demais 1d). | Valores corretos, conferidos duas vezes pelo caminho do laboratório (rascunho 02, X-R1-1): **17.544** (BTC 1h), **731** (BTC 1d, ETH 1d) e **502** (PETR4, VALE3, HGLG11, MXRF11 1d). Nenhum p-valor muda (reprodução 15/15 exata); só o número escrito no texto estava errado. |

## Divergências entre os rascunhos (registradas, não resolvidas aqui)

Nenhuma divergência foi resolvida em silêncio. As divergências encontradas:

| # | Lado A | Lado B | O que falta para decidir |
|---|---|---|---|
| DV-1 | Rascunho 02 recomenda **N=100.000** para o R1 (§3). | Rascunho 03 assume como premissa herdada **N=10.000** ("decisão A7/R1") e usa N=10.000 na perna R1c das 4 classes (§4). | Decisão de Kauã/Atlas sobre o N (§7, item 2). Se N=100.000 for aprovado, a perna R1c das classes usa o novo N; nenhum número histórico muda (todos os corrigidos são 1,0 em ambos os N). |
| DV-2 | Rascunho 03 recomenda **piso SAMP-1 = 5** (§4). | Rascunho 05 (§8, decisão 10) registra "piso 10 recomendado" — porque a auditoria verificou a resposta à §15, anterior à refação do rascunho 03. | Decisão de Kauã/Atlas sobre o piso (§7, item 9). O piso 10 perdeu o fundamento (binomial); o rascunho 05 não avaliou o piso 5. |
| DV-3 | Rascunho 05 (§8, decisão 11) afirma que "não há solução conhecida que satisfaça simultaneamente 'preservar o contrato' e 'não ler fora da arquitetura'". | Rascunho 04 apresenta a solução (c) — acessor mediado `bootstrap_status()` — que satisfaz a **intenção** da decisão 11 sem tocar no contrato (§5). | Decisão de Kauã/Atlas entre (c) e o fallback (a) (§7, item 12). A afirmação do rascunho 05 fica superada pela investigação do rascunho 04, pendente de decisão. |
| DV-4 | Rascunho 05 (§3) usa n avaliado 17.280 (BTC 1h) e ~730/~500 (1d), herdado da resposta à §15. | Rascunho 02 (§0.3) corrige para 17.544 / 731 / 502. | Nenhuma decisão — correção documental (item (g) acima). As conclusões de WF do rascunho 05 não dependem do n exato (as janelas gravadas foram conferidas no banco). |

---

# 1. Decisões técnicas recomendadas (consolidado)

Tabela de todas as decisões técnicas recomendadas nesta revisão. "Quem decide"
é o decisor humano; "O que destrava" é o trabalho que só anda depois dela.
Nenhuma linha desta tabela é uma decisão tomada — são recomendações aguardando
autorização (§7).

| # | Decisão | Recomendação | Fundamento (uma frase) | Quem decide | O que destrava |
|---|---|---|---|---|---|
| D-01 | Textos das 14 erratas B5 (§2.1) | Aprovar os 14 textos canônicos finais revisados (2 com texto alterado: E-B5-01 e E-B5-09) | 12 erratas conferem campo a campo com o banco; 2 tinham imprecisões corrigidas (D2, D6 do rascunho 01). | Kauã/Atlas (DH-§8.2 / DH-F4.12) | Execução do script one-shot das erratas (fase A). |
| D-02 | Vínculo errata→original | Marcador `errata_de:<learning_id>` em `evidence_refs_json` (sem ALTER TABLE) | `learnings` não tem coluna `correction_of` e o plano proíbe ALTER TABLE; o marcador funciona com o código atual, confirmado em 8 pontos de verificação. | Kauã/Atlas | O script one-shot e o critério objetivo de B5 (texto substituto, §2.3). |
| D-03 | Hipóteses motoras seq 16–17 | **Revisão** (manter como hipótese de investigação com premissa corrigida), não revogação; alternativa de revogação registrada | As hipóteses são hedged (propõem validação, não afirmam vantagem) e a pergunta continua testável; o defeito é a premissa omitida (IC negativo), não a forma. | Kauã/Atlas (DH-C.4) | Fechamento de B5b; qualquer validação futura parte do texto corrigido. |
| D-04 | Critério B5 do plano (§3.3, item 2) | Aprovar o texto substituto (§2.3) | O texto atual exige `correction_of` preenchido — coluna inexistente em `learnings` e cuja criação o próprio plano proíbe. | Kauã/Atlas | Gate de saída da fase A (o critério objetivo, como escrito, é inexequível). |
| D-05 | Referências §6.1/§6.2 do plano | Correção documental: "§6.1 nº N" → "§10.1 nº N"; "§6.2 A?" → "§10.2 A?" (17 ocorrências) | A lista R1–R7 tem 7 itens e as referências citam nº 8–16; o conteúdo casa item a item com §10.1/§10.2. | Kauã/Atlas (revisão documental) | Leitura correta do plano nas fases A–F (o mapa errado aponta para seção inexistente). |
| D-06 | N do R1 | **N = 100.000** simulações | Potência do A7 de 12m contra p_corr verdadeiro 0,006 sobe de 0,677 para 0,995; erro relativo no limiar cai de 54,8% para 17,3%; custo 220 s/rodada. | Kauã/Atlas (DH-§8.4 / DH-F4.5) | Congelamento do R1, reexecução da fase B, qualquer experimento novo. |
| D-07 | Regra única de família (R-FAM) | m=14 nas erratas e nos registros históricos; m=15 para decisões futuras e para a janela histórica como um todo; mesmo fator 2m para R1 e binomial | As erratas corrigem o veredicto sob as regras da época (com m=14 o R1 já era 1,0); a família global real tem 15 combinações. | Kauã/Atlas (DH-B.2) | U17, recorrigição, seletor forward, congelamento de critérios. |
| D-08 | Repartição de alfa 0,01/0,04 | Confirmar a repartição provisória (ou alterar antes do congelamento, nunca depois de observar resultados) | A repartição é provisória (decisão 4 do Atlas); com N=100.000 os tetos de m passam a 500/2.000, eliminando o teto como preocupação prática. | Kauã/Atlas (DH-§8.4 / DH-F4.5) | Congelamento de critérios (C5), SEL-2. |
| D-09 | Documentação formal da limitação de resolução do A7 | Registrar no critério A7: regra de k no limiar, k explícito em cada veredito, banda de fragilidade | Mesmo com N=100.000, a decisão no limiar é uma moeda (~0,45 de passar exatamente no limiar); vereditos de fronteira devem ser rotulados. | Kauã/Atlas | Congelamento de critérios; leitura honesta dos vereditos de 12m. |
| D-10 | Piso SAMP-1 de existência em `learn()` | **Piso 5** (igual ao piso de regime já existente), valendo para o global; sem global registrado, não há célula | O piso 10 perdeu o fundamento (binomial, proibido por Kauã); o 5 reusa um limiar que o sistema já endossa, elimina a inversão regime 5 > global 0 e descarta só os 6 casos estruturalmente vazios, preservando os 6 casos classificáveis por IC. | Kauã (DH-C.1 / §10.2 A1), com parecer do Atlas | Implementação de SAMP-1 na fase C. |
| D-11 | 4 classes de aprendizado (positiva / negativa / sem poder / sem evidência) | Adotar as definições operacionais do §4.4, com o IC como divisor primário e a confiança derivada da classe | As classes são partição exaustiva sem sobreposição, verificáveis sobre campos existentes, sem o binomial em nenhuma perna. | Kauã/Atlas | Correção do veredicto B5 (fase A), EVO-1/EVO-2, SEL-MIX (fase C). |
| D-12 | Onde vive a classe | **Via (i): campo novo `evidence_class` no contrato `LearningRecord`** (recomendação; via (ii) — só formato canônico no statement — como alternativa) | A classe é o dado que decide comportamento de consumidores; dado que decide comportamento merece campo, não substring — o modo de falha do B5 era exatamente ler texto sem campo. | Kauã/Atlas (mudança de contrato) | Implementação de SAMP-1 na fase C. |
| D-13 | I14 — acesso ao bootstrap pelo monitor | **Acessor mediado `bootstrap_status(memory, evaluation_id)` em `learning/adapters.py`** (opção (c)); (d1) como forma; (e1) como segundo passo opcional; (a) só como fallback com aprovação explícita; (b), (d2), (e2)–(e5) rejeitados | Entrega a explicação dos nulls sem tocar no contrato congelado, sem migração e sem tabela nova, com um único ponto de mediação para o esquema de `evaluations`. | Kauã/Atlas (DH-C.2 / A10) | Seção de bootstrap no relatório do monitor (fase C). |
| D-14 | SEL-1 opção B — arredondamento e piso | Registrar `ceil` como parte da decisão e decidir se o piso ≥ 4 vale como `wf_windows ≥ 4` (pré-condição) separado da fração, ou se a não-monotonicidade é aceita e documentada | O texto da decisão não especifica arredondamento; com `ceil` + piso conjugado, 4 janelas exigem 100% (tolerância zero) — endurecimento não-intencional dos casos pequenos. | Kauã/Atlas (DH-§8.5) | Reparo de SEL-1 na fase B; qualquer decisão forward que use WF. |
| D-15 | SEL-2 — marcador de reprovação | Exigir marcador legível por máquina para "reprovar" via `evidence_summary` + teste de que consumidores distinguem reprovar de inconclusivo | Uma reprovação gravada como `action="ficar_de_fora"` é indistinguível de um inconclusivo para quem lê só `action` — a reprovação pode "sumir como ficar_de_fora comum". | Kauã/Atlas (DH-F4.3) | `check_criteria_forward` na fase B. |
| D-16 | A6 por mercado | Reescrever A6 como "custos ×1,5 **por mercado**, aplicados separadamente a `fee_pct` e `slippage_bps` da versão de custos vigente"; remover os números literais (ou marcá-los como "exemplo: cripto") | 0,15%/lado + 7,5 bps é 1,5× dos custos de cripto; aplicado a B3, triplica a taxa e reduz o slippage — não é um estresse de ×1,5. | Kauã/Atlas (DH-F4.5) | COST-1/U03, SEL-2 (A6). |
| D-17 | A11 | Escolher uma das duas redações e apagar a outra: (a) A11 conjuntivo, sem aprovação restrita; ou (b) dois desfechos distintos (aprovação global com ≥ 2 regimes; aprovação restrita com 1 regime e ≥ 30 trades na célula, com IC próprio quando U04 existir) | A11 é autocontraditória: §8.1 diz que todos os critérios são conjuntivos e A11 prevê "a aprovação, se ocorrer" para o caso que ele proíbe. | Kauã/Atlas (DH-F4.5) | Congelamento de critérios, SEL-2. |
| D-18 | R3/R4 | Acrescentar `n_months ≥ 12` à linha R3; definir R4 sobre **blocos avaliados** (ex.: "0 de N blocos avaliados com PF > 1, com N ≥ 3; N ≤ 2 = inconclusivo") e aplicar a mesma regra de denominador a A8 | R3 omite o portão temporal que R1, R2 e R4 trazem; R4 e A8 usam denominadores diferentes sem reconciliar blocos "sem avaliação". | Kauã/Atlas (DH-F4.5) | SEL-2, congelamento de critérios. |
| D-19 | Família decisória: m ou 2m | Decidir explicitamente: (a) família decisória é m (R1 apenas), com justificativa para o binomial não contar como tentativa; ou (b) mantém-se 2m como conservadorismo deliberado, registrando o preço (fator 2 no limiar do R1) | A decisão 8 quarentena o binomial como nunca-decisório, mas a correção do R1 continua ×2m — 2× mais conservadora do que a família de decisões exige; a escolha muda vereditos perto do limiar. | Kauã/Atlas (DH-§8.4 / DH-F4.5) | Congelamento de critérios, U17, SEL-2. |
| D-20 | A2 contra meses esparsos | Definir A2/F3 com dois portões — (i) 12 meses distintos **e** (ii) cobertura mínima — ou, se mantido só (i), corrigir §4.2.6.2 para dizer explicitamente que meses esparsos contam | 12 meses com 1 trade cada, espalhados por 4 anos, passam A2 sem 12 meses de exposição ao mercado. | Kauã/Atlas (DH-F4.5) | Critério A2, estágio F3, SEL-2. |
| D-21 | Sequenciamento SEL-2 × COST-1 e DH-F4.5 | (a) Acrescentar COST-1/U03 (ao menos o cálculo A6) às dependências de SEL-2 e mover A6/COST-1 para antes de SEL-2 na fase B, ou delimitar explicitamente o escopo de SEL-2 na fase B a R1–R4, com A6 como item pendente registrado; (b) mover DH-F4.5 para o gate de entrada da fase B (ou declarar limiares provisórios marcados como tais) | SEL-2 implementa A6, que **é** COST-1/U03; DH-F4.5 é dependência de SEL-2 na §5.3 mas só aparece como gate da fase C. | Kauã/Atlas | Ordem interna da fase B (§8). |
| D-22 | Identidade do experimento (E1) | Incluir no descritor, antes de qualquer reexecução: `wf_train_size`, `wf_test_size`, `r1_n_sims`, `bootstrap_n_resamples`, `family_m` (e, por simetria, `bootstrap_seed` / `r1_seed_base`) | Sem isso, a reexecução com N ou m novos é recusada por `DuplicateExperimentError` — as decisões 4 e 5 não são executáveis via `run_experiment`. | Kauã/Atlas | **Bloqueador técnico da Etapa 4** (ver fecho): fases B e seguintes. |
| D-23 | WF 250/125 por timeframe (E2) | Congelar os tamanhos de WF por timeframe como parâmetros nomeados (ex.: `wf_1h = (4320, 2160)`, `wf_1d = (250, 125)`), incluí-los no descritor (E1) e no `result_summary`, corrigir o RELATORIO_FASE3 §3.2 | Os valores WF 2–3 das 1d só existem por override passado pelo script; nenhum documento congela 250/125 nem justifica o valor. | Kauã/Atlas | Reprodução das 1d, SEL-1B, regressão WF 1d (fase B). |
| D-24 | H1 — destino dos testes | Decidir o destino dos testes de regressão que leem `history_4y/`: (i) sessão com aprovação, (ii) reescrita com fixtures sintéticas, ou (iii) remoção; e incluir o script do freeze no inventário H1 | A decisão 3 (opção A) decide o passado e deixa o futuro em aberto na metade que o plano exigia decidir; o script do freeze é um caminho novo de leitura do holdout criado pela própria fase A. | Kauã/Atlas (DH-§8.3) | Fase D (fechamento H1); fase A (script do freeze). |
| D-25 | Slippage B3 de 10 bps (decisão 9) | Medir ou justificar o slippage de 10 bps (ex.: spread médio observado nas séries) antes do congelamento; registrar que emolumentos variam com ADTV/tipo de operação | Emolumentos ~0,03% verificados com fonte (tabela B3: 0,0300% total, ADTV ≤ R$ 3 mi); o slippage de 10 bps não tem fonte nem medição — "conservador" é afirmação sem número. | Kauã/Atlas (DH-§8.6 / DH-F4.6) | `forward_costs_v1`, COST-1/U03. |
| D-26 | OpenTimestamps (decisão 12) | Definir o que conta como "validação técnica" (critério, responsável, prazo) e nomear V9 (±30%/±25%) na calibração de limiares | Não existe validação técnica no repositório (sem cliente `ots`, sem ensaio, sem teste, sem critério); a escolha do Atlas é uma preferência, não uma validação. | Kauã/Atlas (DH-E.3) | U13 (fase E); destino do volume zero (fase D). |
| D-27 | Holm | Implementar Holm no lab (campo no `result_summary`, calculado junto ao R1) **ou** remover "reportada" da Fase 4 e registrar Holm como disponível-na-biblioteca, não no processo | Fase 4 §4.5.3 afirma Holm "reportada, não decisória", mas nenhum código de `learning/` a chama e nenhuma avaliação a registra. | Kauã/Atlas | Coerência do desenho §4.5.3 (fase B). |
| D-28 | A10 — benchmark bruto | Acrescentar a A10, na tabela §8.1: "benchmark bruto de custos (Fase 4 §4.5.5); a assimetria é intencional e conservadora" | `total_return` é líquido e o B&H diluído é bruto de custos; uma estratégia que replica o B&H reprova A10 pelo valor dos custos — conservadorismo implícito, não declarado na tabela que vira código. | Kauã/Atlas (DH-F4.5) | Congelamento de critérios. |
| D-29 | Efeito mínimo A4 (0,2%/trade) | Confirmar A4 = 0,2%/trade (ou alterar antes do congelamento) | Dele dependem a classe "evidência negativa" (ci_high < δ), a classe "sem poder" (ci_high ≥ δ) e todo o cálculo de poder U06; a alavanca para a classe "sem poder" ser modal é o A4, não o piso. | Kauã/Atlas (DH-F4.5) | SAMP-1 (fase C), U06 (fase E), SEL-2. |
| D-30 | U17 — teto de m como invariante | Registrar o teto de m por marco como invariante do livro-razão (m ≤ 50 aos 12m / ≤ 200 aos 24m com N=10.000; m ≤ 500 / ≤ 2.000 com N=100.000) | Sem o teto como regra, o livro-razão registra m sem travá-lo — e o marco de 12m pode voltar a ser insatisfazível por crescimento silencioso de m. | Kauã/Atlas | U17 (fase B). |
| D-31 | Reexecução atômica (E11) | Gate de saída da fase B: a reexecução com novo N (ou novo m) é tudo-ou-nada por conjunto de avaliações, verificada por teste; enquanto houver mistura, o seletor recusa-se a decidir sobre o conjunto misto (falha fechada) | A tabela de evidências não sabe qual N gerou cada avaliação; p-valores de N diferentes não são comparáveis nem combináveis numa mesma família. | Kauã/Atlas | Fase B (reexecução com N novo). |
| D-32 | Correção do relatório §5.3 (WF MACD ETH 1d) | Corrigir `docs/RELATORIO_FASE3.md` §5.3: MACD ETH 1d WF **1/3** (não 2/3) | Banco (`experiments` seq 7, `result_summary_json`: `wf_windows_pf_gt_1 = 1`) é a fonte autoritativa; as outras 14 linhas conferem coluna a coluna. Nenhum veredito muda. | Kauã/Atlas (correção documental) | Fase F (DOCS). |
| D-33 | `n_rows` da resposta à §15 (X-R1-1) | Corrigir §2.1 da resposta: 17.544 (BTC 1h), 731 (BTC/ETH 1d), 502 (demais 1d) | Ver correção (g) acima. Nenhum número muda. | Kauã/Atlas (correção documental) | Documento de resposta (errata documental). |
| D-34 | Defeitos (f1)/(f2) da resposta à §15 | Corrigir o documento: restaurar ou declarar perdida a §4.2/§5 da seção 3 (linha 1130, `[truncated 6019 chars]`) e corrigir a distribuição de n das células (26 valores → 25) | Ver correção (f) acima. | Kauã/Atlas (correção documental) | Documento de resposta (errata documental). |

---

# 2. As 14 erratas B5 — versão final revisada

**Status: RASCUNHO — PROPOSTA, NÃO APROVADA.** Texto só vale após aprovação
de Kauã/Atlas (DH-§8.2 / DH-F4.12). Até lá, nenhum aprendizado muda de estado
e nenhuma citação dos 14 aprendizados como evidência é válida.

**Ficha de gravação (igual nas 14, para o script one-shot):** cada correção é
um novo `LearningRecord` append-only com `title` = "Errata B5 (E-B5-NN) —
\<título original\>", `statement` = "Texto de correção (canônico final)"
abaixo, `confidence` = `baixa` (a correção afirma ausência de vantagem; o
statement contém "sem evidência de vantagem", logo `_has_positive_evidence`
devolve `False` e `propose_hypotheses` nunca a usará como base —
`learning/engine.py:310–314,342–380`), `evidence_refs` =
(`"errata_de:<learning_id original>"`, `"<evaluation_id de origem>"`).

**Convenções (confirmadas contra o banco):**

- **Subclasse A (bootstrap `None` — ausência de IC):** seq 12, 16, 23, 25,
  26, 28. Meses recalculados de `trades.entry_time` por `experiment_id`
  (distintos `YYYY-MM`): 4, 4, 11, 4, 11, 2 — todos < 12 (`MIN_MONTHS`).
  Veredicto correto: "sem evidência de vantagem — sem intervalo de confiança".
- **Subclasse B (IC negativo):** seq 4, 5, 6, 10, 11, 13, 14, 15. Veredicto
  correto: "sem evidência de vantagem" — o IC 90% inclui zero/negativo.
- **Agravante comum aos 14:** R1 p (bruto) > 0,05 em todos (0,15–0,78). R1 p
  corrigido (Bonferroni, fórmula do diagnóstico §6: `min(1, p·2·family_m)`):
  **1,0 em todos os 14**, com m = 14 (família registrada nas avaliações,
  `family_m = 14`) **e** com m = 15 (decisão 5 do Atlas, ainda proposta;
  menor p bruto 0,1528 × 30 = 4,58 → 1,0). O valor corrigido é cálculo
  derivado da fórmula declarada, não valor armazenado — por isso vem marcado
  como "corrigido (derivado)".
- **Células de regime (seq 5, 6, 11, 14, 15):** não têm avaliação própria nem
  bootstrap próprio — herdam o bootstrap e o R1 p da avaliação global da
  mesma combinação (mesmo `evaluation_id` em `evidence_refs_json`). O
  statement original da célula sequer cita R1 p. A errata registra o R1 p
  herdado e o marca como tal.
- **Causa registrada em cada errata (igual nas 14, linhas conferidas no
  código):** `learning/engine.py:153–162` (`_verdict` só usa expectância e
  PF); `learning/engine.py:208–223` (`_global_confidence`; `or 0` na l. 220);
  `learning/adapters.py:194–219` (`bootstrap_eval` engole `ValueError` em
  `None` sem motivo/`n_months`).
- **O que cada errata revoga:** a alegação "com evidência de vantagem" do
  statement original e qualquer derivação dela. Os números pontuais
  (expectância, PF, n) **não** são revogados como medidas descritivas do
  backtest de desenvolvimento. O registro original é preservado intacto.
- **Valores exatos do bootstrap (conferidos em
  `evaluations.bootstrap_json`):** MACD BTC 1h — ci_low
  −0,005943181841752648, ci_high 0,021430621731516043, 24 meses; TrendRSI
  BTC 1d — ci_low −0,017125979651179776, ci_high 0,14913384907441593, 14
  meses; TrendRSI ETH 1d — ci_low −0,04552513893057345, ci_high
  0,14318099124839664, 14 meses. (Os textos arredondam para 4 casas, como
  no diagnóstico §5.)
- **Derivação das hipóteses motoras (confirmada no código):**
  `learning/engine.py:342–380` (`propose_hypotheses`) só gera hipótese a
  partir de aprendizado com confiança `media`/`alta` **e** evidência
  positiva (`_has_positive_evidence`, l. 310–314). Entre os 14, só seq 4 e
  seq 5 têm confiança `media` — logo, seq 16 deriva do seq 4 (global) e
  seq 17 deriva do seq 5 (consolidação). Os números citados nas hipóteses
  (72 trades / 0,73% / 1,31 e 55 trades / 0,47% / 1,12) são idênticos aos
  dos aprendizados de origem.
- **Contagens de contexto (conferidas):** 28 aprendizados (14 "com
  evidência": 12 `baixa` + 2 `media`; 14 "sem evidência": 8 `baixa` + 6
  `media`); 15 avaliações (9 com bootstrap `NULL`, 60%); 17 hipóteses
  (15 `humano` + 2 `motor`); 0 hipóteses "Investigar:"; 7 recomendações,
  todas `ficar_de_fora`; 0 `analysis_reports`; `correction_of` NULL em
  100% de trades (779/779), evaluations (15/15) e contexts (21.014/21.014);
  total do banco 21.923 linhas.
- **SEL-PF (divergência motor × seletor, citada em E-B5-02/E-B5-03):**
  re-medida na revisão diretamente dos trades (só leitura) —
  consolidação: PF 1,1236 (motor, PnL em moeda) vs 1,2782 (seletor, soma de
  `return_net`); tendência: 2,0741 vs 2,2255. Confere com o diagnóstico §3.
  Na consolidação, o PF do seletor passa o corte 1,2 e o do motor não passa.

**Alterações desta revisão em relação ao rascunho da resposta à §15:**
exatamente 2 — E-B5-01 (precisão na explicação da confiança `media`: o
`or 0` não produz `media`) e E-B5-09 (PF 1,21 é o segundo menor, não o
menor). Os 14 textos canônicos de correção não foram alterados. Demais
acréscimos: fichas de gravação por errata e a nota sobre m = 15 (regra
R-FAM, §3.4: as erratas usam m=14 porque corrigem o veredicto sob as regras
declaradas na época).

## Errata E-B5-01 — seq 4

- **Identificação:** seq 4 · `learning_id` `213ce6d1-66b3-4178-9093-bb01fe4197e8` ·
  macd v1.0.0 · BTC · 1h · global · confiança original: `media` · avaliação de origem
  (`evidence_refs_json`): `80a997d5-fb9f-4be5-a448-616cc201a9bc` · **Subclasse B (IC negativo)**.
- **Statement original (citado literalmente, conferido no banco):** "macd v1.0.0 em BTC 1h (desenvolvimento): 72 trades, expectância 0,73%, PF 1,31, R1 p=0,25 — com evidência de vantagem"
- **O que estava errado:** a afirmação "com evidência de vantagem" foi emitida a partir de
  expectância 0,73% e PF 1,31 (72 trades), sem considerar o intervalo de confiança nem o R1.
  O bootstrap 90% existe e tem limite inferior **ci_low −0,0059** (24 meses; `ci_high`
  0,0214): o intervalo inclui zero e valores negativos, o que contradiz a afirmação de
  vantagem. R1 p (bruto) **0,25** > 0,05; R1 p corrigido (Bonferroni, m = 14, derivado) **1,0**.
  A confiança `media` também é indevida: `media` é o retorno padrão de
  `_global_confidence` (`learning/engine.py:223`) para n ≥ 30 sem segmento de validação —
  a função nunca exige IC positivo para `media`; o `or 0` da l. 220 só mascara o `None`
  do bootstrap ausente no teste de IC positivo (e, com `ci_low` negativo, é inócuo:
  −0,0059 é truthy). **[REVISADO — a versão anterior atribuía a `media` ao `or 0`; a causa citada (linhas) não muda, só a explicação.]**
- **Texto de correção (canônico final):** "Errata B5 (errata_de
  `213ce6d1-66b3-4178-9093-bb01fe4197e8`): o aprendizado macd v1.0.0 em BTC 1h (global), 72
  trades, expectância 0,73%, PF 1,31, **não tem evidência de vantagem — sem evidência de
  vantagem**. O IC 90% do bootstrap tem limite inferior −0,0059 (24 meses) e inclui zero e
  valores negativos; R1 p = 0,25 (bruto), 1,0 corrigido (Bonferroni, m = 14). Expectância e PF
  pontuais positivos não demonstram vantagem sem intervalo de confiança positivo e sem R1
  significativo."
- **O que esta errata revoga:** a alegação "com evidência de vantagem" deste aprendizado e
  qualquer derivação dela — em particular, a premissa das 2 hipóteses motoras (MACD BTC 1h,
  `hypotheses` seq 16–17), que derivam deste aprendizado e do seq 5 (ver §2.2). Os valores
  descritivos (72 trades, expectância 0,73%, PF 1,31) permanecem como medidas do backtest
  de desenvolvimento, sem inferência de vantagem.
- **Ficha de gravação:** title "Errata B5 (E-B5-01) — macd v1.0.0 BTC 1h (global)";
  confidence `baixa`; evidence_refs `("errata_de:213ce6d1-66b3-4178-9093-bb01fe4197e8",
  "80a997d5-fb9f-4be5-a448-616cc201a9bc")`.

## Errata E-B5-02 — seq 5

- **Identificação:** seq 5 · `learning_id` `a05653f3-4cae-489c-909d-388f3bc36ae9` ·
  macd v1.0.0 · BTC · 1h · consolidacao · confiança original: `media` · avaliação de origem
  (`evidence_refs_json`): `80a997d5-fb9f-4be5-a448-616cc201a9bc` (a mesma do seq 4 — a célula
  não tem avaliação própria) · **Subclasse B (IC negativo, herdado do global)**.
- **Statement original (citado literalmente, conferido no banco):** "macd v1.0.0 em BTC 1h (consolidacao): 55 trades, expectância 0,47%, PF 1,12 — com evidência de vantagem"
- **O que estava errado:** a afirmação "com evidência de vantagem" foi emitida a partir de
  expectância 0,47% e PF 1,12 (55 trades), sem IC próprio da célula: a célula herda o
  bootstrap global, cujo limite inferior é **ci_low −0,0059** (global, 24 meses) — negativo,
  contradizendo a afirmação. O statement sequer cita R1 p; o R1 p herdado da avaliação global
  é **0,25** (bruto), **1,0** corrigido (Bonferroni, m = 14, derivado). Agravante registrado no
  diagnóstico §3 (SEL-PF): o PF desta célula diverge entre camadas — 1,12 (motor) vs 1,28
  (seletor) — e o PF do seletor passa o corte 1,2 enquanto o do motor não passa (re-medido
  nesta revisão: 1,1236 vs 1,2782). A confiança `media` é indevida pelo mesmo motivo do
  seq 4 (ver E-B5-01, texto revisado).
- **Texto de correção (canônico final):** "Errata B5 (errata_de
  `a05653f3-4cae-489c-909d-388f3bc36ae9`): o aprendizado macd v1.0.0 em BTC 1h
  (consolidacao), 55 trades, expectância 0,47%, PF 1,12, **não tem evidência de vantagem — sem
  evidência de vantagem**. A célula não tem IC próprio; o IC global herdado tem limite inferior
  −0,0059 e inclui zero e valores negativos; R1 p herdado = 0,25 (bruto), 1,0 corrigido
  (Bonferroni, m = 14). Expectância e PF pontuais positivos não demonstram vantagem sem
  intervalo de confiança positivo próprio da célula e sem R1 significativo."
- **O que esta errata revoga:** a alegação "com evidência de vantagem" deste aprendizado e
  qualquer derivação dela — em particular, a premissa da hipótese motora de consolidação
  (`hypotheses` seq 17), que deriva deste aprendizado (ver §2.2). Os valores descritivos
  (55 trades, expectância 0,47%, PF 1,12) permanecem como medidas do backtest de
  desenvolvimento, sem inferência de vantagem.
- **Ficha de gravação:** title "Errata B5 (E-B5-02) — macd v1.0.0 BTC 1h (consolidacao)";
  confidence `baixa`; evidence_refs `("errata_de:a05653f3-4cae-489c-909d-388f3bc36ae9",
  "80a997d5-fb9f-4be5-a448-616cc201a9bc")`.

## Errata E-B5-03 — seq 6

- **Identificação:** seq 6 · `learning_id` `589a37db-4927-4ce2-8c3c-cad982ea89c9` ·
  macd v1.0.0 · BTC · 1h · tendencia · confiança original: `baixa` · avaliação de origem
  (`evidence_refs_json`): `80a997d5-fb9f-4be5-a448-616cc201a9bc` (a mesma do seq 4 — a célula
  não tem avaliação própria) · **Subclasse B (IC negativo, herdado do global)**.
- **Statement original (citado literalmente, conferido no banco):** "macd v1.0.0 em BTC 1h (tendencia): 17 trades, expectância 1,59%, PF 2,07 — com evidência de vantagem"
- **O que estava errado:** a afirmação "com evidência de vantagem" foi emitida a partir de
  expectância 1,59% e PF 2,07 com apenas 17 trades, sem IC próprio da célula: a célula herda
  o bootstrap global, cujo limite inferior é **ci_low −0,0059** (global, 24 meses) — negativo,
  contradizendo a afirmação. O statement sequer cita R1 p; o R1 p herdado da avaliação global
  é **0,25** (bruto), **1,0** corrigido (Bonferroni, m = 14, derivado). Agravante registrado no
  diagnóstico §3 (SEL-PF): o PF desta célula diverge entre camadas — 2,07 (motor) vs 2,23
  (seletor) (re-medido nesta revisão: 2,0741 vs 2,2255). Amostra de 17 trades não sustenta,
  por si só, nenhuma afirmação de vantagem.
- **Texto de correção (canônico final):** "Errata B5 (errata_de
  `589a37db-4927-4ce2-8c3c-cad982ea89c9`): o aprendizado macd v1.0.0 em BTC 1h (tendencia), 17
  trades, expectância 1,59%, PF 2,07, **não tem evidência de vantagem — sem evidência de
  vantagem**. A célula não tem IC próprio; o IC global herdado tem limite inferior −0,0059 e
  inclui zero e valores negativos; R1 p herdado = 0,25 (bruto), 1,0 corrigido (Bonferroni,
  m = 14). Expectância e PF pontuais positivos, com 17 trades, não demonstram vantagem sem
  intervalo de confiança positivo próprio da célula e sem R1 significativo."
- **O que esta errata revoga:** a alegação "com evidência de vantagem" deste aprendizado e
  qualquer derivação dela. Os valores descritivos (17 trades, expectância 1,59%, PF 2,07)
  permanecem como medidas do backtest de desenvolvimento, sem inferência de vantagem.
- **Ficha de gravação:** title "Errata B5 (E-B5-03) — macd v1.0.0 BTC 1h (tendencia)";
  confidence `baixa`; evidence_refs `("errata_de:589a37db-4927-4ce2-8c3c-cad982ea89c9",
  "80a997d5-fb9f-4be5-a448-616cc201a9bc")`.

## Errata E-B5-04 — seq 10

- **Identificação:** seq 10 · `learning_id` `14801a34-9480-4a97-9f57-6b2025b6dbea` ·
  trend_rsi v1.0.0 · BTC · 1d · global · confiança original: `baixa` · avaliação de origem
  (`evidence_refs_json`): `01640ba5-b9ce-47ac-b7cd-73b71d5e4a1f` · **Subclasse B (IC negativo)**.
- **Statement original (citado literalmente, conferido no banco):** "trend_rsi v1.0.0 em BTC 1d (desenvolvimento): 16 trades, expectância 5,80%, PF 2,05, R1 p=0,15 — com evidência de vantagem"
- **O que estava errado:** a afirmação "com evidência de vantagem" foi emitida a partir de
  expectância 5,80% e PF 2,05 com apenas 16 trades, sem considerar o intervalo de confiança
  nem o R1. O bootstrap 90% existe e tem limite inferior **ci_low −0,0171** (14 meses;
  `ci_high` 0,1491): o intervalo inclui zero e valores negativos, o que contradiz a
  afirmação de vantagem — uma expectância pontual alta com 16 trades não é evidência. R1 p
  (bruto) **0,15** > 0,05; R1 p corrigido (Bonferroni, m = 14, derivado) **1,0**.
- **Texto de correção (canônico final):** "Errata B5 (errata_de
  `14801a34-9480-4a97-9f57-6b2025b6dbea`): o aprendizado trend_rsi v1.0.0 em BTC 1d (global),
  16 trades, expectância 5,80%, PF 2,05, **não tem evidência de vantagem — sem evidência de
  vantagem**. O IC 90% do bootstrap tem limite inferior −0,0171 (14 meses) e inclui zero e
  valores negativos; R1 p = 0,15 (bruto), 1,0 corrigido (Bonferroni, m = 14). Expectância e PF
  pontuais positivos, com 16 trades, não demonstram vantagem sem intervalo de confiança
  positivo e sem R1 significativo."
- **O que esta errata revoga:** a alegação "com evidência de vantagem" deste aprendizado e
  qualquer derivação dela. Os valores descritivos (16 trades, expectância 5,80%, PF 2,05)
  permanecem como medidas do backtest de desenvolvimento, sem inferência de vantagem.
- **Ficha de gravação:** title "Errata B5 (E-B5-04) — trend_rsi v1.0.0 BTC 1d (global)";
  confidence `baixa`; evidence_refs `("errata_de:14801a34-9480-4a97-9f57-6b2025b6dbea",
  "01640ba5-b9ce-47ac-b7cd-73b71d5e4a1f")`.

## Errata E-B5-05 — seq 11

- **Identificação:** seq 11 · `learning_id` `418798c7-6b4d-4db3-9dea-e3a82d591e79` ·
  trend_rsi v1.0.0 · BTC · 1d · consolidacao · confiança original: `baixa` · avaliação de
  origem (`evidence_refs_json`): `01640ba5-b9ce-47ac-b7cd-73b71d5e4a1f` (a mesma do seq 10 — a
  célula não tem avaliação própria) · **Subclasse B (IC negativo, herdado do global)**.
- **Statement original (citado literalmente, conferido no banco):** "trend_rsi v1.0.0 em BTC 1d (consolidacao): 14 trades, expectância 7,04%, PF 2,41 — com evidência de vantagem"
- **O que estava errado:** a afirmação "com evidência de vantagem" foi emitida a partir de
  expectância 7,04% e PF 2,41 com apenas 14 trades, sem IC próprio da célula: a célula herda
  o bootstrap global, cujo limite inferior é **ci_low −0,0171** (global, 14 meses) — negativo,
  contradizendo a afirmação. O statement sequer cita R1 p; o R1 p herdado da avaliação global
  é **0,15** (bruto), **1,0** corrigido (Bonferroni, m = 14, derivado).
- **Texto de correção (canônico final):** "Errata B5 (errata_de
  `418798c7-6b4d-4db3-9dea-e3a82d591e79`): o aprendizado trend_rsi v1.0.0 em BTC 1d
  (consolidacao), 14 trades, expectância 7,04%, PF 2,41, **não tem evidência de vantagem — sem
  evidência de vantagem**. A célula não tem IC próprio; o IC global herdado tem limite inferior
  −0,0171 e inclui zero e valores negativos; R1 p herdado = 0,15 (bruto), 1,0 corrigido
  (Bonferroni, m = 14). Expectância e PF pontuais positivos, com 14 trades, não demonstram
  vantagem sem intervalo de confiança positivo próprio da célula e sem R1 significativo."
- **O que esta errata revoga:** a alegação "com evidência de vantagem" deste aprendizado e
  qualquer derivação dela. Os valores descritivos (14 trades, expectância 7,04%, PF 2,41)
  permanecem como medidas do backtest de desenvolvimento, sem inferência de vantagem.
- **Ficha de gravação:** title "Errata B5 (E-B5-05) — trend_rsi v1.0.0 BTC 1d (consolidacao)";
  confidence `baixa`; evidence_refs `("errata_de:418798c7-6b4d-4db3-9dea-e3a82d591e79",
  "01640ba5-b9ce-47ac-b7cd-73b71d5e4a1f")`.

## Errata E-B5-06 — seq 12

- **Identificação:** seq 12 · `learning_id` `e4d6161e-84b8-4d5c-a6e8-ef9df3ebde42` ·
  macd v1.0.0 · BTC · 1d · global · confiança original: `baixa` · avaliação de origem
  (`evidence_refs_json`): `fb71b7ee-c4a5-498d-96b1-3440294ee774` · **Subclasse A (bootstrap
  `None` — ausência de IC)**.
- **Statement original (citado literalmente, conferido no banco):** "macd v1.0.0 em BTC 1d (desenvolvimento): 4 trades, expectância 13,12%, PF 2,68, R1 p=0,73 — com evidência de vantagem"
- **O que estava errado:** a afirmação "com evidência de vantagem" foi emitida a partir de
  expectância 13,12% e PF 2,68 com apenas 4 trades — e **não existe intervalo de confiança**:
  bootstrap **`None`** porque os trades cobrem apenas **4 meses** (< 12, `MIN_MONTHS`).
  Não há IC positivo, negativo ou qualquer IC: a afirmação foi feita no vazio estatístico.
  R1 p (bruto) **0,73** > 0,05; R1 p corrigido (Bonferroni, m = 14, derivado) **1,0**. Uma
  expectância pontual de 13,12% com 4 trades não é evidência de nada.
- **Texto de correção (canônico final):** "Errata B5 (errata_de
  `e4d6161e-84b8-4d5c-a6e8-ef9df3ebde42`): o aprendizado macd v1.0.0 em BTC 1d (global), 4
  trades, expectância 13,12%, PF 2,68, **não tem evidência de vantagem — sem evidência de
  vantagem; sem intervalo de confiança**. O bootstrap é `None`: os trades cobrem apenas 4
  meses, abaixo do mínimo de 12 meses, e não existe IC; R1 p = 0,73 (bruto), 1,0 corrigido
  (Bonferroni, m = 14). Expectância e PF pontuais positivos, com 4 trades e sem IC, não
  demonstram vantagem."
- **O que esta errata revoga:** a alegação "com evidência de vantagem" deste aprendizado e
  qualquer derivação dela. Os valores descritivos (4 trades, expectância 13,12%, PF 2,68)
  permanecem como medidas do backtest de desenvolvimento, sem inferência de vantagem.
- **Ficha de gravação:** title "Errata B5 (E-B5-06) — macd v1.0.0 BTC 1d (global)";
  confidence `baixa`; evidence_refs `("errata_de:e4d6161e-84b8-4d5c-a6e8-ef9df3ebde42",
  "fb71b7ee-c4a5-498d-96b1-3440294ee774")`.

## Errata E-B5-07 — seq 13

- **Identificação:** seq 13 · `learning_id` `042a8a87-304f-433d-a98c-75c6a1fb9562` ·
  trend_rsi v1.0.0 · ETH · 1d · global · confiança original: `baixa` · avaliação de origem
  (`evidence_refs_json`): `dfdfe366-19b7-4c0a-a3ef-923faf1be1f3` · **Subclasse B (IC negativo)**.
- **Statement original (citado literalmente, conferido no banco):** "trend_rsi v1.0.0 em ETH 1d (desenvolvimento): 16 trades, expectância 3,81%, PF 1,32, R1 p=0,35 — com evidência de vantagem"
- **O que estava errado:** a afirmação "com evidência de vantagem" foi emitida a partir de
  expectância 3,81% e PF 1,32 com apenas 16 trades, sem considerar o intervalo de confiança
  nem o R1. O bootstrap 90% existe e tem limite inferior **ci_low −0,0455** (14 meses;
  `ci_high` 0,1432): o intervalo inclui zero e valores negativos — e é o IC negativo mais
  largo dos 14 (largura 0,1887, contra 0,1663 do seq 10 e 0,0274 do seq 4) — o que contradiz
  a afirmação de vantagem. R1 p (bruto) **0,35** > 0,05; R1 p corrigido (Bonferroni,
  m = 14, derivado) **1,0**.
- **Texto de correção (canônico final):** "Errata B5 (errata_de
  `042a8a87-304f-433d-a98c-75c6a1fb9562`): o aprendizado trend_rsi v1.0.0 em ETH 1d (global),
  16 trades, expectância 3,81%, PF 1,32, **não tem evidência de vantagem — sem evidência de
  vantagem**. O IC 90% do bootstrap tem limite inferior −0,0455 (14 meses) e inclui zero e
  valores negativos; R1 p = 0,35 (bruto), 1,0 corrigido (Bonferroni, m = 14). Expectância e PF
  pontuais positivos, com 16 trades, não demonstram vantagem sem intervalo de confiança
  positivo e sem R1 significativo."
- **O que esta errata revoga:** a alegação "com evidência de vantagem" deste aprendizado e
  qualquer derivação dela. Os valores descritivos (16 trades, expectância 3,81%, PF 1,32)
  permanecem como medidas do backtest de desenvolvimento, sem inferência de vantagem.
- **Ficha de gravação:** title "Errata B5 (E-B5-07) — trend_rsi v1.0.0 ETH 1d (global)";
  confidence `baixa`; evidence_refs `("errata_de:042a8a87-304f-433d-a98c-75c6a1fb9562",
  "dfdfe366-19b7-4c0a-a3ef-923faf1be1f3")`.

## Errata E-B5-08 — seq 14

- **Identificação:** seq 14 · `learning_id` `42d2ddd7-0aff-41b5-b17a-deeb09c30d1a` ·
  trend_rsi v1.0.0 · ETH · 1d · tendencia · confiança original: `baixa` · avaliação de origem
  (`evidence_refs_json`): `dfdfe366-19b7-4c0a-a3ef-923faf1be1f3` (a mesma do seq 13 — a célula
  não tem avaliação própria) · **Subclasse B (IC negativo, herdado do global)**.
- **Statement original (citado literalmente, conferido no banco):** "trend_rsi v1.0.0 em ETH 1d (tendencia): 5 trades, expectância 3,91%, PF 2,14 — com evidência de vantagem"
- **O que estava errado:** a afirmação "com evidência de vantagem" foi emitida a partir de
  expectância 3,91% e PF 2,14 com apenas 5 trades, sem IC próprio da célula: a célula herda o
  bootstrap global, cujo limite inferior é **ci_low −0,0455** (global, 14 meses) — negativo,
  contradizendo a afirmação. O statement sequer cita R1 p; o R1 p herdado da avaliação global
  é **0,35** (bruto), **1,0** corrigido (Bonferroni, m = 14, derivado). Amostra de 5 trades não
  sustenta, por si só, nenhuma afirmação de vantagem.
- **Texto de correção (canônico final):** "Errata B5 (errata_de
  `42d2ddd7-0aff-41b5-b17a-deeb09c30d1a`): o aprendizado trend_rsi v1.0.0 em ETH 1d
  (tendencia), 5 trades, expectância 3,91%, PF 2,14, **não tem evidência de vantagem — sem
  evidência de vantagem**. A célula não tem IC próprio; o IC global herdado tem limite inferior
  −0,0455 e inclui zero e valores negativos; R1 p herdado = 0,35 (bruto), 1,0 corrigido
  (Bonferroni, m = 14). Expectância e PF pontuais positivos, com 5 trades, não demonstram
  vantagem sem intervalo de confiança positivo próprio da célula e sem R1 significativo."
- **O que esta errata revoga:** a alegação "com evidência de vantagem" deste aprendizado e
  qualquer derivação dela. Os valores descritivos (5 trades, expectância 3,91%, PF 2,14)
  permanecem como medidas do backtest de desenvolvimento, sem inferência de vantagem.
- **Ficha de gravação:** title "Errata B5 (E-B5-08) — trend_rsi v1.0.0 ETH 1d (tendencia)";
  confidence `baixa`; evidence_refs `("errata_de:42d2ddd7-0aff-41b5-b17a-deeb09c30d1a",
  "dfdfe366-19b7-4c0a-a3ef-923faf1be1f3")`.

## Errata E-B5-09 — seq 15

- **Identificação:** seq 15 · `learning_id` `0e5c301e-f135-4c51-b72e-c35b6954bdea` ·
  trend_rsi v1.0.0 · ETH · 1d · consolidacao · confiança original: `baixa` · avaliação de
  origem (`evidence_refs_json`): `dfdfe366-19b7-4c0a-a3ef-923faf1be1f3` (a mesma do seq 13 — a
  célula não tem avaliação própria) · **Subclasse B (IC negativo, herdado do global)**.
- **Statement original (citado literalmente, conferido no banco):** "trend_rsi v1.0.0 em ETH 1d (consolidacao): 11 trades, expectância 3,76%, PF 1,21 — com evidência de vantagem"
- **O que estava errado:** a afirmação "com evidência de vantagem" foi emitida a partir de
  expectância 3,76% e PF 1,21 com apenas 11 trades, sem IC próprio da célula: a célula herda
  o bootstrap global, cujo limite inferior é **ci_low −0,0455** (global, 14 meses) — negativo,
  contradizendo a afirmação. O statement sequer cita R1 p; o R1 p herdado da avaliação global
  é **0,35** (bruto), **1,0** corrigido (Bonferroni, m = 14, derivado). PF 1,21 é o
  **segundo menor PF entre os 14** (o menor é 1,12, seq 5, consolidação MACD BTC 1h) — a
  "vantagem" afirmada era, já nos números pontuais, uma das mais fracas do conjunto.
  **[REVISADO — a versão anterior afirmava que PF 1,21 era o menor PF entre os 14; o banco mostra PF 1,12 no seq 5.]**
- **Texto de correção (canônico final):** "Errata B5 (errata_de
  `0e5c301e-f135-4c51-b72e-c35b6954bdea`): o aprendizado trend_rsi v1.0.0 em ETH 1d
  (consolidacao), 11 trades, expectância 3,76%, PF 1,21, **não tem evidência de vantagem — sem
  evidência de vantagem**. A célula não tem IC próprio; o IC global herdado tem limite inferior
  −0,0455 e inclui zero e valores negativos; R1 p herdado = 0,35 (bruto), 1,0 corrigido
  (Bonferroni, m = 14). Expectância e PF pontuais positivos, com 11 trades, não demonstram
  vantagem sem intervalo de confiança positivo próprio da célula e sem R1 significativo."
- **O que esta errata revoga:** a alegação "com evidência de vantagem" deste aprendizado e
  qualquer derivação dela. Os valores descritivos (11 trades, expectância 3,76%, PF 1,21)
  permanecem como medidas do backtest de desenvolvimento, sem inferência de vantagem.
- **Ficha de gravação:** title "Errata B5 (E-B5-09) — trend_rsi v1.0.0 ETH 1d (consolidacao)";
  confidence `baixa`; evidence_refs `("errata_de:0e5c301e-f135-4c51-b72e-c35b6954bdea",
  "dfdfe366-19b7-4c0a-a3ef-923faf1be1f3")`.

## Errata E-B5-10 — seq 16

- **Identificação:** seq 16 · `learning_id` `06ba0c52-bfa8-4666-b88f-63ecafb7b455` ·
  macd v1.0.0 · ETH · 1d · global · confiança original: `baixa` · avaliação de origem
  (`evidence_refs_json`): `8b978bdf-4ef3-4365-b439-9df2e0021e31` · **Subclasse A (bootstrap
  `None` — ausência de IC)**.
- **Statement original (citado literalmente, conferido no banco):** "macd v1.0.0 em ETH 1d (desenvolvimento): 4 trades, expectância 11,24%, PF 2,77, R1 p=0,42 — com evidência de vantagem"
- **O que estava errado:** a afirmação "com evidência de vantagem" foi emitida a partir de
  expectância 11,24% e PF 2,77 com apenas 4 trades — e **não existe intervalo de confiança**:
  bootstrap **`None`** porque os trades cobrem apenas **4 meses** (< 12, `MIN_MONTHS`). Não há
  IC positivo, negativo ou qualquer IC: a afirmação foi feita no vazio estatístico. R1 p
  (bruto) **0,42** > 0,05; R1 p corrigido (Bonferroni, m = 14, derivado) **1,0**. Uma
  expectância pontual de 11,24% com 4 trades não é evidência de nada.
- **Texto de correção (canônico final):** "Errata B5 (errata_de
  `06ba0c52-bfa8-4666-b88f-63ecafb7b455`): o aprendizado macd v1.0.0 em ETH 1d (global), 4
  trades, expectância 11,24%, PF 2,77, **não tem evidência de vantagem — sem evidência de
  vantagem; sem intervalo de confiança**. O bootstrap é `None`: os trades cobrem apenas 4
  meses, abaixo do mínimo de 12 meses, e não existe IC; R1 p = 0,42 (bruto), 1,0 corrigido
  (Bonferroni, m = 14). Expectância e PF pontuais positivos, com 4 trades e sem IC, não
  demonstram vantagem."
- **O que esta errata revoga:** a alegação "com evidência de vantagem" deste aprendizado e
  qualquer derivação dela. Os valores descritivos (4 trades, expectância 11,24%, PF 2,77)
  permanecem como medidas do backtest de desenvolvimento, sem inferência de vantagem.
- **Ficha de gravação:** title "Errata B5 (E-B5-10) — macd v1.0.0 ETH 1d (global)";
  confidence `baixa`; evidence_refs `("errata_de:06ba0c52-bfa8-4666-b88f-63ecafb7b455",
  "8b978bdf-4ef3-4365-b439-9df2e0021e31")`.

## Errata E-B5-11 — seq 23

- **Identificação:** seq 23 · `learning_id` `1dd09e31-c3b5-4513-9fd5-2bf828f5c9f8` ·
  trend_rsi v1.0.0 · HGLG11 · 1d · global · confiança original: `baixa` · avaliação de origem
  (`evidence_refs_json`): `f4ea9977-775d-4025-b916-1e21bdb78b98` · **Subclasse A (bootstrap
  `None` — ausência de IC)**.
- **Statement original (citado literalmente, conferido no banco):** "trend_rsi v1.0.0 em HGLG11 1d (desenvolvimento): 13 trades, expectância 0,39%, PF 1,39, R1 p=0,56 — com evidência de vantagem"
- **O que estava errado:** a afirmação "com evidência de vantagem" foi emitida a partir de
  expectância 0,39% e PF 1,39 (13 trades) — e **não existe intervalo de confiança**: bootstrap
  **`None`** porque os trades cobrem apenas **11 meses** (< 12, `MIN_MONTHS`) — o caso da
  subclasse A mais próximo do portão, e ainda assim abaixo dele. Não há IC positivo, negativo
  ou qualquer IC. R1 p (bruto) **0,56** > 0,05; R1 p corrigido (Bonferroni, m = 14, derivado)
  **1,0**. Uma expectância pontual de 0,39% — a segunda menor dos 14 (a menor é 0,35%,
  seq 26) — com 13 trades e sem IC não é evidência de vantagem.
- **Texto de correção (canônico final):** "Errata B5 (errata_de
  `1dd09e31-c3b5-4513-9fd5-2bf828f5c9f8`): o aprendizado trend_rsi v1.0.0 em HGLG11 1d (global),
  13 trades, expectância 0,39%, PF 1,39, **não tem evidência de vantagem — sem evidência de
  vantagem; sem intervalo de confiança**. O bootstrap é `None`: os trades cobrem apenas 11
  meses, abaixo do mínimo de 12 meses, e não existe IC; R1 p = 0,56 (bruto), 1,0 corrigido
  (Bonferroni, m = 14). Expectância e PF pontuais positivos, com 13 trades e sem IC, não
  demonstram vantagem."
- **O que esta errata revoga:** a alegação "com evidência de vantagem" deste aprendizado e
  qualquer derivação dela. Os valores descritivos (13 trades, expectância 0,39%, PF 1,39)
  permanecem como medidas do backtest de desenvolvimento, sem inferência de vantagem.
- **Ficha de gravação:** title "Errata B5 (E-B5-11) — trend_rsi v1.0.0 HGLG11 1d (global)";
  confidence `baixa`; evidence_refs `("errata_de:1dd09e31-c3b5-4513-9fd5-2bf828f5c9f8",
  "f4ea9977-775d-4025-b916-1e21bdb78b98")`.

## Errata E-B5-12 — seq 25

- **Identificação:** seq 25 · `learning_id` `92259481-1d5c-41ec-8d26-bccd8fba4206` ·
  macd v1.0.0 · HGLG11 · 1d · global · confiança original: `baixa` · avaliação de origem
  (`evidence_refs_json`): `826016d2-cf9d-446f-9fd8-eae864029268` · **Subclasse A (bootstrap
  `None` — ausência de IC)**.
- **Statement original (citado literalmente, conferido no banco):** "macd v1.0.0 em HGLG11 1d (desenvolvimento): 4 trades, expectância 1,25%, PF 3,21, R1 p=0,56 — com evidência de vantagem"
- **O que estava errado:** a afirmação "com evidência de vantagem" foi emitida a partir de
  expectância 1,25% e PF 3,21 com apenas 4 trades — e **não existe intervalo de confiança**:
  bootstrap **`None`** porque os trades cobrem apenas **4 meses** (< 12, `MIN_MONTHS`). Não há
  IC positivo, negativo ou qualquer IC: a afirmação foi feita no vazio estatístico. R1 p
  (bruto) **0,56** > 0,05; R1 p corrigido (Bonferroni, m = 14, derivado) **1,0**. PF 3,21 com 4
  trades é o PF mais alto dos 14 — e o que menos significa: com 4 trades, um único trade
  grande define o PF.
- **Texto de correção (canônico final):** "Errata B5 (errata_de
  `92259481-1d5c-41ec-8d26-bccd8fba4206`): o aprendizado macd v1.0.0 em HGLG11 1d (global), 4
  trades, expectância 1,25%, PF 3,21, **não tem evidência de vantagem — sem evidência de
  vantagem; sem intervalo de confiança**. O bootstrap é `None`: os trades cobrem apenas 4
  meses, abaixo do mínimo de 12 meses, e não existe IC; R1 p = 0,56 (bruto), 1,0 corrigido
  (Bonferroni, m = 14). Expectância e PF pontuais positivos, com 4 trades e sem IC, não
  demonstram vantagem."
- **O que esta errata revoga:** a alegação "com evidência de vantagem" deste aprendizado e
  qualquer derivação dela. Os valores descritivos (4 trades, expectância 1,25%, PF 3,21)
  permanecem como medidas do backtest de desenvolvimento, sem inferência de vantagem.
- **Ficha de gravação:** title "Errata B5 (E-B5-12) — macd v1.0.0 HGLG11 1d (global)";
  confidence `baixa`; evidence_refs `("errata_de:92259481-1d5c-41ec-8d26-bccd8fba4206",
  "826016d2-cf9d-446f-9fd8-eae864029268")`.

## Errata E-B5-13 — seq 26

- **Identificação:** seq 26 · `learning_id` `ac2fe96b-453a-403e-9bec-3b8ba6bcc9bb` ·
  trend_rsi v1.0.0 · MXRF11 · 1d · global · confiança original: `baixa` · avaliação de origem
  (`evidence_refs_json`): `f45dbb7e-3fa3-4c63-89bc-9173cc0945dd` · **Subclasse A (bootstrap
  `None` — ausência de IC)**.
- **Statement original (citado literalmente, conferido no banco):** "trend_rsi v1.0.0 em MXRF11 1d (desenvolvimento): 13 trades, expectância 0,35%, PF 1,45, R1 p=0,64 — com evidência de vantagem"
- **O que estava errado:** a afirmação "com evidência de vantagem" foi emitida a partir de
  expectância 0,35% e PF 1,45 (13 trades) — e **não existe intervalo de confiança**: bootstrap
  **`None`** porque os trades cobrem apenas **11 meses** (< 12, `MIN_MONTHS`). Não há
  IC positivo, negativo ou qualquer IC. R1 p (bruto) **0,64** > 0,05; R1 p corrigido
  (Bonferroni, m = 14, derivado) **1,0**. Uma expectância pontual de 0,35% — a menor dos 14 —
  com 13 trades e sem IC não é evidência de vantagem.
- **Texto de correção (canônico final):** "Errata B5 (errata_de
  `ac2fe96b-453a-403e-9bec-3b8ba6bcc9bb`): o aprendizado trend_rsi v1.0.0 em MXRF11 1d (global),
  13 trades, expectância 0,35%, PF 1,45, **não tem evidência de vantagem — sem evidência de
  vantagem; sem intervalo de confiança**. O bootstrap é `None`: os trades cobrem apenas 11
  meses, abaixo do mínimo de 12 meses, e não existe IC; R1 p = 0,64 (bruto), 1,0 corrigido
  (Bonferroni, m = 14). Expectância e PF pontuais positivos, com 13 trades e sem IC, não
  demonstram vantagem."
- **O que esta errata revoga:** a alegação "com evidência de vantagem" deste aprendizado e
  qualquer derivação dela. Os valores descritivos (13 trades, expectância 0,35%, PF 1,45)
  permanecem como medidas do backtest de desenvolvimento, sem inferência de vantagem.
- **Ficha de gravação:** title "Errata B5 (E-B5-13) — trend_rsi v1.0.0 MXRF11 1d (global)";
  confidence `baixa`; evidence_refs `("errata_de:ac2fe96b-453a-403e-9bec-3b8ba6bcc9bb",
  "f45dbb7e-3fa3-4c63-89bc-9173cc0945dd")`.

## Errata E-B5-14 — seq 28

- **Identificação:** seq 28 · `learning_id` `cbc86d03-1d4a-4cb0-9528-c12cdce3c078` ·
  macd v1.0.0 · MXRF11 · 1d · global · confiança original: `baixa` · avaliação de origem
  (`evidence_refs_json`): `0c78043b-cb36-4210-8615-051f7e063a0f` · **Subclasse A (bootstrap
  `None` — ausência de IC)**.
- **Statement original (citado literalmente, conferido no banco):** "macd v1.0.0 em MXRF11 1d (desenvolvimento): 2 trades, expectância 4,80%, PF 3,15, R1 p=0,78 — com evidência de vantagem"
- **O que estava errado:** a afirmação "com evidência de vantagem" foi emitida a partir de
  expectância 4,80% e PF 3,15 com apenas **2 trades** — a menor amostra dos 14 — e **não
  existe intervalo de confiança**: bootstrap **`None`** porque os trades cobrem apenas **2
  meses** (< 12, `MIN_MONTHS`). Não há IC positivo, negativo ou qualquer IC: a afirmação foi
  feita no vazio estatístico. R1 p (bruto) **0,78** — o maior dos 14 — > 0,05; R1 p corrigido
  (Bonferroni, m = 14, derivado) **1,0**. Dois trades não sustentam nenhuma afirmação sobre
  uma estratégia.
- **Texto de correção (canônico final):** "Errata B5 (errata_de
  `cbc86d03-1d4a-4cb0-9528-c12cdce3c078`): o aprendizado macd v1.0.0 em MXRF11 1d (global), 2
  trades, expectância 4,80%, PF 3,15, **não tem evidência de vantagem — sem evidência de
  vantagem; sem intervalo de confiança**. O bootstrap é `None`: os trades cobrem apenas 2
  meses, abaixo do mínimo de 12 meses, e não existe IC; R1 p = 0,78 (bruto), 1,0 corrigido
  (Bonferroni, m = 14). Expectância e PF pontuais positivos, com 2 trades e sem IC, não
  demonstram vantagem."
- **O que esta errata revoga:** a alegação "com evidência de vantagem" deste aprendizado e
  qualquer derivação dela. Os valores descritivos (2 trades, expectância 4,80%, PF 3,15)
  permanecem como medidas do backtest de desenvolvimento, sem inferência de vantagem.
- **Ficha de gravação:** title "Errata B5 (E-B5-14) — macd v1.0.0 MXRF11 1d (global)";
  confidence `baixa`; evidence_refs `("errata_de:cbc86d03-1d4a-4cb0-9528-c12cdce3c078",
  "0c78043b-cb36-4210-8615-051f7e063a0f")`.

### Resumo das 14 erratas (final revisado)

| Errata | seq | learning_id (curto) | Subclasse | Veredicto correto |
|---|---|---|---|---|
| E-B5-01 | 4 | 213ce6d1… | B — IC negativo (ci_low −0,0059, 24 meses) | sem evidência de vantagem |
| E-B5-02 | 5 | a05653f3… | B — IC negativo herdado (ci_low −0,0059 global) | sem evidência de vantagem |
| E-B5-03 | 6 | 589a37db… | B — IC negativo herdado (ci_low −0,0059 global) | sem evidência de vantagem |
| E-B5-04 | 10 | 14801a34… | B — IC negativo (ci_low −0,0171, 14 meses) | sem evidência de vantagem |
| E-B5-05 | 11 | 418798c7… | B — IC negativo herdado (ci_low −0,0171 global) | sem evidência de vantagem |
| E-B5-06 | 12 | e4d6161e… | A — bootstrap `None` (4 meses) | sem evidência de vantagem; sem IC |
| E-B5-07 | 13 | 042a8a87… | B — IC negativo (ci_low −0,0455, 14 meses) | sem evidência de vantagem |
| E-B5-08 | 14 | 42d2ddd7… | B — IC negativo herdado (ci_low −0,0455 global) | sem evidência de vantagem |
| E-B5-09 | 15 | 0e5c301e… | B — IC negativo herdado (ci_low −0,0455 global) | sem evidência de vantagem |
| E-B5-10 | 16 | 06ba0c52… | A — bootstrap `None` (4 meses) | sem evidência de vantagem; sem IC |
| E-B5-11 | 23 | 1dd09e31… | A — bootstrap `None` (11 meses) | sem evidência de vantagem; sem IC |
| E-B5-12 | 25 | 92259481… | A — bootstrap `None` (4 meses) | sem evidência de vantagem; sem IC |
| E-B5-13 | 26 | ac2fe96b… | A — bootstrap `None` (11 meses) | sem evidência de vantagem; sem IC |
| E-B5-14 | 28 | cbc86d03… | A — bootstrap `None` (2 meses) | sem evidência de vantagem; sem IC |

Subclasse A: 6 erratas (seq 12, 16, 23, 25, 26, 28). Subclasse B: 8 erratas (seq 4, 5, 6, 10,
11, 13, 14, 15). Em todas as 14: R1 p (bruto) > 0,05 e R1 p corrigido (Bonferroni, m = 14,
derivado) = 1,0 (com m = 15, também 1,0). Nenhum dos 14 aprendizados mantém
a alegação "com evidência de vantagem".

### Mecanismo de vínculo — verificação no código e especificação

**`correction_of` é impossível em `learnings` sem ALTER TABLE:**

| Peça | Evidência |
|---|---|
| DDL | `core/memory.py:380–385` — `learnings` tem 9 colunas, sem `correction_of` |
| `EXPECTED_COLUMNS` | `core/memory.py:509–510` — lista de `learnings` sem `correction_of` |
| `_CORRECTION_TABLES` | `core/memory.py:124` — `("trades", "contexts", "evaluations")` |
| `_append` | `core/memory.py:868–902` — só preenche `correction_of` para essas três tabelas; para `learnings` o parâmetro é ignorado |
| `append_learning` | `core/memory.py:1188–1197` — não aceita `correction_of` |
| Banco real | `PRAGMA table_info(learnings)` — mesmas 9 colunas; `correction_of` NULL em 100% de trades/evaluations/contexts (nenhuma errata existe) |

**O marcador `errata_de:<learning_id>` funciona com o código atual:**

| Peça | Evidência |
|---|---|
| `LearningRecord` | `core/contracts.py:418–424` — `evidence_refs: tuple[str, ...]`, sem validação de formato/conteúdo |
| `append_learning` | passa `evidence_refs` direto para `evidence_refs_json`; `_normalize` serializa tuple → JSON canônico; o hash da cadeia cobre o valor |
| Precedente de marcador livre | `scripts/seed_library.py:151` grava `evidence_refs=("docs/FASE1_DESENHO_TECNICO.md", …)` — refs não precisam ser UUIDs |
| Precedente de marcador com prefixo | `core/memory.py:1443–1486` (`get_approval`) — padrão `"action:<id>"` / `"phase:<id>"` já existe em `evidence_refs_json` |
| Consumidores de `learnings.evidence_refs` | `learning/evolution.py:63` e `:194–197` — nenhum valida que refs sejam `evaluation_id`s; nenhum quebra com um marcador |
| Segurança contra re-derivação | `_has_positive_evidence` (`learning/engine.py:310–314`) devolve `False` se o statement contém "sem evidência de vantagem"; com `confidence = baixa`, `propose_hypotheses` nunca as usará |
| Integridade | `verify_integrity` — nada valida o conteúdo de `evidence_refs_json` de `learnings` |
| **Impedimento técnico** | **Nenhum encontrado.** |

**Especificação do vínculo (para o script one-shot):**

1. **Cada errata** é um novo `LearningRecord` (novo `learning_id` UUID, novo `seq`,
   `prev_hash`/`record_hash` pela via normal `Memory._append`):
   - `title`: "Errata B5 (E-B5-NN) — \<título original\>";
   - `statement`: o "Texto de correção (canônico final)" da errata;
   - `confidence`: `baixa`;
   - `evidence_refs`: `("errata_de:<learning_id original>", "<evaluation_id de origem>")`
     — usar o marcador como string exata (não substring) nas consultas:
     `LIKE '%errata_de:<uuid>%'`.
2. **`AnalysisReport` consolidado** (um registro, `analysis_reports`):
   - `findings`: uma linha por errata — "E-B5-NN — errata_de:\<learning_id\> — \<título
     original\> — veredicto corrigido: sem evidência de vantagem [; sem intervalo de
     confiança]";
   - `evaluation_ids`: os 9 `evaluation_id`s distintos de origem
     (`80a997d5-…`, `01640ba5-…`, `fb71b7ee-…`, `dfdfe366-…`, `8b978bdf-…`,
     `f4ea9977-…`, `826016d2-…`, `f45dbb7e-…`, `0c78043b-…`);
   - `segment`: `desenvolvimento`; `strategy_name`/`strategy_version`: `None`;
     `summary`: texto consolidado declarando a retirada das 14 alegações de vantagem
     e a preservação dos números pontuais.
   - **Ponto aberto (proposta, não decisão):** `AnalysisReport` exige `symbol` e
     `timeframe` como `str` (`core/contracts.py:523–524`) — o relatório consolidado
     abrange 15 combinações e não tem um par único. Proposta: `symbol="CONSOLIDADO"`,
     `timeframe="—"`, com o `summary` declarando o escopo. A confirmar no desenho
     do script one-shot (não muda nenhum texto de errata).
3. **Provas de execução (consultas, banco real, somente leitura, após a execução):**
   `SELECT COUNT(*) FROM learnings WHERE statement LIKE '%errata B5%'` = 14;
   `SELECT COUNT(*) FROM learnings WHERE evidence_refs_json LIKE '%errata_de:%'` = 14;
   para cada original: exatamente 1 registro de correção com o marcador;
   `SELECT COUNT(*) FROM analysis_reports` ≥ 1, com `findings_json` contendo os 14
   `learning_id`s; originais intactos (statements das seq 4, 5, 6, 10, 11, 12, 13, 14,
   15, 16, 23, 25, 26, 28 inalterados); `verify_integrity()` = `ok` antes e depois
   (em cópia).
4. **O que o script NÃO faz:** nenhum UPDATE/DELETE; nenhuma reescrita de statement,
   hash ou `prev_hash`; nenhum ALTER TABLE; nenhuma correção do código do motor
   (`_verdict`, `_global_confidence`, `bootstrap_eval`) — isso é a Fase 4 §4.1,
   trabalho separado.

**Ressalva de desenho (honesta):** o marcador `errata_de:` é uma **convenção de
string**, não um campo tipado nem uma foreign key: nada no esquema impede, no
futuro, um registro com marcador malformado ou um `learning_id` inexistente. A
mitigação é procedural: (a) o script one-shot valida cada marcador contra os 14
ids antes de gravar; (b) as consultas de prova acima (por id, não só por
contagem) são o teste de regressão desse vínculo; (c) o `AnalysisReport`
consolidado registra o mapa completo errata→original em `findings`. Se o Atlas
preferir vínculo tipado no futuro, isso exige ALTER TABLE + migração — decisão
nova, fora desta revisão.

## 2.2 Revisão proposta das 2 hipóteses motoras (B5b)

**O que elas afirmam hoje (textos literais do banco, conferidos em `hypotheses`):**

- **Hipótese seq 16** — `hypothesis_id` `bba78816-0490-40ad-8636-13d4b80682ca` ·
  título: "macd v1.0.0 BTC 1h (global): vantagem a validar" ·
  statement: "macd v1.0.0 em BTC 1h (global): 72 trades, expectância 0,73%, PF 1,31 — hipótese: a
  estratégia mantém expectância líquida positiva; validar em segmento de validação com ao menos
  30 trades."
- **Hipótese seq 17** — `hypothesis_id` `c921fdcc-b3d7-4bd7-9356-b8e8f9179f09` ·
  título: "macd v1.0.0 BTC 1h (consolidacao): vantagem em consolidacao a validar" ·
  statement: "macd v1.0.0 em BTC 1h (consolidacao): 55 trades em consolidacao, expectância 0,47%,
  PF 1,12 — hipótese: a vantagem se mantém no regime consolidacao; validar em segmento de
  validação com ao menos 30 trades na célula."

Critérios de aprovação declarados nas duas (idênticos, `approval_criteria_json`,
conferidos): "expectância líquida > 0 com IC 90% do bootstrap com limite inferior > 0 em
segmento de validação", "R1 p-valor corrigido < 0,05", "ao menos 30 trades".

**Por que a premissa está comprometida (conferido):**

1. **Derivam de evidência revogada.** A seq 16 deriva do aprendizado seq 4 (errata E-B5-01) e
   a seq 17 deriva do aprendizado seq 5 (errata E-B5-02) — confirmado pelo código
   (`learning/engine.py:342–380`) e pelos números idênticos.
2. **O IC de desenvolvimento é negativo e nunca foi citado.** O bootstrap da avaliação de
   origem (`80a997d5-fb9f-4be5-a448-616cc201a9bc`) tem **ci_low −0,0059** (valor exato
   −0,005943181841752648; 24 meses; `ci_high` 0,0214).
3. **A premissa contradiz o critério declarado pela própria hipótese.** Os critérios exigem
   `ci_low > 0` no segmento de validação — mas a evidência de desenvolvimento que motivou a
   hipótese tem `ci_low < 0`.
4. **O R1 também não sustenta a premissa.** R1 p (bruto) da avaliação de origem: **0,25**;
   corrigido (Bonferroni, m = 14, derivado): **1,0** — muito acima do limiar 0,05 que a
   própria hipótese declara como critério (com m = 15, também 1,0).
5. **Agravante específico da seq 17 (consolidação):** a célula não tem IC próprio —
   herda o IC global negativo — e o PF da célula diverge entre camadas: 1,12 (motor, citado
   na hipótese) vs 1,28 (seletor; re-medido: 1,1236 vs 1,2782).
6. **O que NÃO está errado nelas:** as hipóteses são hedged — propõem validação, não afirmam
   vantagem como fato — e os critérios que declaram são os corretos (`ci_low > 0`, R1
   corrigido < 0,05, ≥ 30 trades). O defeito é a premissa omitida, não a forma de hipótese
   nem os critérios. O seletor, corretamente, não aprovou nada a partir delas (7/7
   `ficar_de_fora`, conferido em `recommendations`).

**Proposta: REVISÃO (manter como hipótese de investigação com premissa corrigida) — não revogação:**

- **Revogar apagaria uma pergunta legítima e quebraria a rastreabilidade.** "O MACD em BTC
  1h mantém expectância positiva fora da amostra?" continua sendo uma pergunta testável — e
  o MACD BTC 1h é, entre os 14, o caso com maior amostra (72 trades, 24 meses). Revogar a
  hipótese porque a evidência de desenvolvimento é fraca confundiria "sem evidência a favor"
  com "evidência contra": o IC negativo não prova que a estratégia perde, prova que o
  desenvolvimento não demonstrou vantagem.
- **A revisão preserva o histórico e corrige o registro.** O texto original fica preservado
  (append-only, sem reescrita) e um novo registro de revisão, vinculado por referência aos
  `hypothesis_id`s, carrega a premissa corrigida.
- **A revisão não autoriza nada.** As hipóteses revisadas não viram candidatas a aprovação,
  não geram experimento e não entram em validação sem novo pré-registro e nova autorização.
  O status proposto é "hipótese de investigação — premissa corrigida (sem evidência de
  desenvolvimento)": investigável, não endossada.
- **Alternativa considerada e registrada (para decisão de Kauã/Atlas):** revogar as duas
  hipóteses. Seria a escolha correta se o Atlas decidir que hipótese motora só pode existir
  com IC positivo no desenvolvimento (decisão nova, apontada no plano §3.3 B5b). Se essa for
  a decisão, a revogação deve ser registrada como novo registro append-only citando os dois
  `hypothesis_id`s, nunca por DELETE/UPDATE — e as erratas E-B5-01/E-B5-02 continuam válidas
  como estão.

**Rascunho do texto de revisão (canônico proposto, para cada hipótese):**

- **Revisão da hipótese seq 16 (texto proposto):**
  "Revisão B5b (referente a `hypothesis_id` `bba78816-0490-40ad-8636-13d4b80682ca`, derivada
  do aprendizado seq 4, `learning_id` `213ce6d1-66b3-4178-9093-bb01fe4197e8`, corrigido pela
  errata E-B5-01): hipótese de investigação — premissa corrigida (sem evidência de
  desenvolvimento). Texto original preservado. Correção da premissa: o desenvolvimento (macd
  v1.0.0 em BTC 1h, global, 72 trades, expectância 0,73%, PF 1,31) **não demonstrou vantagem**:
  IC 90% do bootstrap com limite inferior −0,0059 (24 meses), incluindo zero e valores
  negativos; R1 p = 0,25 (bruto), 1,0 corrigido (Bonferroni, m = 14). A pergunta 'a estratégia
  mantém expectância líquida positiva fora da amostra?' permanece investigável, mas sem apoio
  do desenvolvimento. Qualquer validação exige novo pré-registro e nova autorização, e só
  aprova se cumprir, no segmento de validação: expectância líquida > 0 com IC 90% com limite
  inferior > 0, R1 p-valor corrigido < 0,05 e ao menos 30 trades. Status: hipótese de
  investigação, não candidata a aprovação."
- **Revisão da hipótese seq 17 (texto proposto):**
  "Revisão B5b (referente a `hypothesis_id` `c921fdcc-b3d7-4bd7-9356-b8e8f9179f09`, derivada
  do aprendizado seq 5, `learning_id` `a05653f3-4cae-489c-909d-388f3bc36ae9`, corrigido pela
  errata E-B5-02): hipótese de investigação — premissa corrigida (sem evidência de
  desenvolvimento). Texto original preservado. Correção da premissa: o desenvolvimento (macd
  v1.0.0 em BTC 1h, consolidacao, 55 trades, expectância 0,47%, PF 1,12 no motor / 1,28 no
  seletor) **não demonstrou vantagem no regime**: a célula não tem IC próprio e herda o IC
  global, com limite inferior −0,0059, incluindo zero e valores negativos; R1 p herdado = 0,25
  (bruto), 1,0 corrigido (Bonferroni, m = 14). A pergunta 'a vantagem se mantém no regime
  consolidacao?' permanece investigável, mas sem apoio do desenvolvimento e sem medida de
  incerteza própria do regime. Qualquer validação exige novo pré-registro e nova autorização,
  e só aprova se cumprir, no segmento de validação e na célula: expectância líquida > 0 com
  IC 90% com limite inferior > 0 (IC próprio da célula, quando existir o cálculo), R1
  p-valor corrigido < 0,05 e ao menos 30 trades na célula. Status: hipótese de investigação,
  não candidata a aprovação."

**O que fica aguardando decisão de Kauã/Atlas (hipóteses):**

1. O texto integral das 2 revisões acima (ou a revogação, como alternativa registrada).
2. Se a decisão for pela revogação: registrar a decisão nova (hipótese motora exige IC
   positivo no desenvolvimento para existir) — sem ela, a revisão é o padrão.
3. Em qualquer caso: nenhum experimento, validação ou aprovação decorre destas hipóteses
   sem novo pré-registro e nova autorização.

**Ficha de gravação (proposta, para o script one-shot):** os 2 registros de revisão são
novos registros append-only (via `hypothesis_states` com evento de revisão, ou novo
registro de revisão citando o `hypothesis_id` em referência — o mecanismo exato segue o
padrão de eventos de estado já existente em `hypothesis_states`; a forma final é detalhe
de implementação do script, a registrar no commit). Nenhum UPDATE/DELETE nas hipóteses
seq 16–17.

## 2.3 Errata do plano — critério B5 (plano §3.3, item 2)

> **Correção de referência (item (b)):** o critério B5 está na **§3.3 "Ciclo de
> aprendizado"** (o item 2 está na linha 830 do plano); a §3.1 é "Cadeia
> estatística". A resposta à §15 (X5) já o cita corretamente como §3.3.

**Texto atual (inexequível) — plano §3.3, B5, critério objetivo item 2, trecho final:**

> "…consulta de prova (banco real, somente leitura):
> `SELECT COUNT(*) FROM learnings WHERE statement LIKE '%errata B5%'` = 14 e
> `SELECT COUNT(*) FROM analysis_reports` ≥ 1 com os 14 ids citados;
> **`correction_of` preenchido nos 14 registros de correção.** Os 14 `learning_id`s
> (§5 do diagnóstico): `213ce6d1-…`, `a05653f3-…`, … (lista completa conferida —
> os 14 ids estão corretos)."

**Por que não funciona (prova pelo esquema):**

1. A tabela `learnings` **não tem coluna `correction_of`** — DDL em
   `core/memory.py:380–385` e `EXPECTED_COLUMNS["learnings"]`
   (`core/memory.py:509–510`); conferido no banco real por
   `PRAGMA table_info(learnings)` (mesmas 9 colunas).
2. `_CORRECTION_TABLES = ("trades", "contexts", "evaluations")`
   (`core/memory.py:124`): `_append` (l. 868–902) só preenche `correction_of`
   para essas três tabelas; `append_learning` (l. 1188–1197) nem aceita
   `correction_of`. Não há caminho no código atual que preencha
   `correction_of` num `LearningRecord`.
3. A única forma de "preencher `correction_of`" seria `ALTER TABLE learnings
   ADD COLUMN correction_of` — o que o próprio plano proíbe em §10.1 nº 18
   e Apêndice B.2 ("sem ALTER TABLE em tabela existente, padrão I2/I3"). O
   critério, como escrito, exige ao mesmo tempo o impossível e o proibido.
4. O plano já antecipava a solução correta e se contradiz: §10.1 nº 18 ("a
   errata cita o original em `evidence_refs` ou campo equivalente, sem ALTER
   TABLE") e Apêndice B.2 — contra §3.3 item 2 ("`correction_of`
   preenchido"). A contradição já estava documentada como X5 na resposta à
   §15; esta errata entrega o texto substituto.

**Texto substituto (proposto para aprovação):**

> "2. As 14 erratas append-only existem: um novo `LearningRecord` de correção por
> aprendizado afetado + um `AnalysisReport` consolidado citando os 14 `learning_id`s
> abaixo; consulta de prova (banco real, somente leitura):
> `SELECT COUNT(*) FROM learnings WHERE statement LIKE '%errata B5%'` = 14;
> `SELECT COUNT(*) FROM learnings WHERE evidence_refs_json LIKE '%errata_de:%'` = 14;
> para cada um dos 14 `learning_id`s originais, exatamente um registro de correção
> com `evidence_refs_json` contendo o marcador `errata_de:<learning_id>` (prova por
> id, não só por contagem); `SELECT COUNT(*) FROM analysis_reports` ≥ 1, com o
> relatório consolidado citando os 14 `learning_id`s em `findings_json` e os 9
> `evaluation_id`s de origem em `evaluation_ids_json`; os 14 registros originais
> intactos (`SELECT statement FROM learnings WHERE seq IN
> (4,5,6,10,11,12,13,14,15,16,23,25,26,28)` devolve os textos originais
> inalterados); `verify_integrity()` = `ok` antes e depois (em cópia).
> **Não existe coluna `correction_of` em `learnings`** (esquema em
> `core/memory.py:380–385,509–510`; `_CORRECTION_TABLES` só cobre
> trades/contexts/evaluations) — o vínculo errata→original vive no marcador
> `errata_de:<learning_id>` em `evidence_refs_json`, sem ALTER TABLE. Os 14
> `learning_id`s (§5 do diagnóstico): [lista inalterada]."

Os 9 `evaluation_id`s de origem (distintos, conferidos): `80a997d5-…`,
`01640ba5-…`, `fb71b7ee-…`, `dfdfe366-…`, `8b978bdf-…`, `f4ea9977-…`,
`826016d2-…`, `f45dbb7e-…`, `0c78043b-…`.

## 2.4 Mapa das 17 ocorrências de "§6.1"/"§6.2" no plano (correção (a))

Contagem conferida por grep: **17 ocorrências** (13 × "§6.1" + 4 × "§6.2").
Não existe §6.1 nem §6.2 no plano (§6 é "Ordem segura de implementação em
fases", com as reordenações R1–R7 no início e as fases A–F).

**Correção ao mapeamento sugerido na resposta à §15:** o rascunho da resposta
(item X6, l. 46–50) sugeriu que a série "nº N" aponta para a lista R1–R7 no
início da §6. **Isso está errado, e a prova é tripla:**

1. A lista R1–R7 tem só 7 itens, mas as referências citam nº 8, 9, 10, 11, 12 e 16 —
   não existe R8–R16 para onde apontar.
2. O conteúdo de cada referência casa exatamente com o item de mesmo número da
   **§10.1 "Resolvidos neste plano"** (tabela de 18 itens) — ver a coluna "Destino
   correto" abaixo, verificada item a item.
3. A própria resposta à §15 já mapeia corretamente em outro trecho (§5, nota
   l. 1899–1903): "A numeração corresponde a **§10.1 (nº 1–18)** e **§10.2
   (A1–A10)**" — a resposta tem o número certo num lugar (17, l. 46) e o mapa
   certo noutro (§5), mas nunca os dois juntos.

**Regra de correção uniforme:** "§6.1 nº N" → **"§10.1 nº N"**; "§6.2 A?" →
**"§10.2 A?"**. Nenhuma referência precisa mudar de número — só de seção.

| # | Linha | Ocorrência | Contexto (resumo) | Destino correto |
|---|---|---|---|---|
| 1 | 1324 | §6.1 nº 12 | §5.2 C17 — G1 dividido (inventário fase A, imposição portão fase B) | **§10.1 nº 12** (G1 dividido) |
| 2 | 1325 | §6.1 nº 10 | §5.2 C18 — M4/M10/M6/D8 puxados para a fase A | **§10.1 nº 10** |
| 3 | 1326 | §6.1 nº 11 | §5.2 C19 — NMONTHS (definição de mês) puxada para a fase A | **§10.1 nº 11** |
| 4 | 1327 | §6.1 nº 8 | §5.2 C20 — M13 = teste (b) do B5, um só teste | **§10.1 nº 8** |
| 5 | 1339 | §6.1 nº 7 | §5.3 A7-1 — FAM-1 circular, decisão DH-§8.4 | **§10.1 nº 7** (FAM-1 ↔ A7-1) |
| 6 | 1373 | §6.1 nº 6 | §5.3 VERIF-OK — ambiguidade de reprodução | **§10.1 nº 6** |
| 7 | 1398 | §6.2 A1 | §5.3 SAMP-1 — valor do mínimo global de existência | **§10.2 A1** (SAMP-1) |
| 8 | 1402 | §6.1 nº 4 | §5.3 DUP — fusão trend_rsi/breakout excluída | **§10.1 nº 4** |
| 9 | 1407 | §6.1 nº 9 | §5.3 DOCS — mesmo arquivo PROVA_ANCORA_EXTERNA.md (D2/I7) | **§10.1 nº 9** |
| 10 | 1460 | §6.1 nº 7 | §5.4 caminho crítico — decisão DH-§8.4 antes da implementação | **§10.1 nº 7** |
| 11 | 1520 | §6.1 nº 6 | §6 Fase A — VERIF-OK, reproduzir primeiro | **§10.1 nº 6** |
| 12 | 1616 | §6.2 A1 | §6 Fase C — SAMP-1, decisão pendente | **§10.2 A1** |
| 13 | 1652 | §6.2 A7 | §6 Fase D — U05/Q1, limiar de divergência e destino | **§10.2 A7** (U05/Q1) |
| 14 | 1702 | §6.1 nº 16 | §6 Fase E — U07 vs DOCS | **§10.1 nº 16** |
| 15 | 1751 | §6.1 nº 4 | §6 Fase F — DUP, fusão excluída | **§10.1 nº 4** |
| 16 | 1829 | §6.1 nº 7 | §7.3 — FAM-1/A7-1, decisão antes da implementação | **§10.1 nº 7** |
| 17 | 1878 | §6.2 A1 | §8 DH-C.1 — SAMP-1, piso de existência | **§10.2 A1** |

Distribuição por seção do plano: §5.2 (4), §5.3 (5), §5.4 (1), §6 (5), §7.3 (1),
§8 (1). Por série: "nº N" = 13 ocorrências (nº 4, 6, 7, 8, 9, 10, 11, 12, 16);
série A = 4 ocorrências (A1 ×3, A7 ×1). Correção: revisão documental do plano
(troca de "§6.1"→"§10.1" e "§6.2"→"§10.2" nas 17 linhas); não muda conteúdo.

---

# 3. Memória de cálculo do R1/A7 e justificativa do N escolhido

**Método da recomputação independente (rascunho 02):** script
`/tmp/revisao_integrada/r1_recompute.py` (escrito do zero; usa o caminho do
laboratório, `learning/adapters.py::r1_eval`); saída completa em
`/tmp/revisao_integrada/r1_n10000.json`; log em `r1_recompute.log`. Banco real
lido só via cópia `orion_ro.sqlite` (`mode=ro`). Os closes do desenvolvimento
foram reconstruídos sem tocar no holdout: leitura só do timestamp da última
linha do CSV (para localizar o corte), varredura em streaming só pela coluna
`timestamp` até o primeiro índice com `ts >= holdout_start` (a varredura para
aí — nenhuma linha do holdout é lida), cópia para `dev_only/` só das linhas
`[dev_start_idx − 250, dev_end_idx)`. **Prova de equivalência:** índices e
closes idênticos ao caminho completo do laboratório para BTC 1h e BTC 1d; e a
reprodução do §3.1 (15/15 p-valores N=1.000 reproduzidos exatamente).

**Parâmetros da recomputação (idênticos aos do laboratório):** `seed_base = 42`;
offsets 0 (TrendRSI) e 1 (MACD, V2); semente da simulação `i`:
`42 + offset·N + i` (`lab.py:377`, `adapters.py::r1_eval`). Custos:
`fee_pct = 0,001`, `slippage_bps = 5,0`; `warm_up = 250`. Durações:
`exit_idx − entry_idx` dos trades; expectância observada = `mean(return_net)`
conferida contra `evaluations.expectancy` (diferença < 1e-12 em todas as 15).
Correção: `p_corr = min(1, p_bruto × 2m)`, para m=14 (×28) e m=15 (×30).

## 3.1 Reprodução com N=1.000 — 15/15 exata

Antes de qualquer N novo, cada avaliação foi recomputada com N=1.000 e
comparada ao `r1_pvalue` registrado (tolerância 1e-9 relativa, a mesma da
carga). **Reprodução exata nas 15/15 (diferença 0,0 em todas).** Isso prova
que o caminho de recomputação é o mesmo do laboratório — os números de
N=10.000 e N=100.000 abaixo são comparáveis aos históricos.

**Cruzamento com o JSON anterior** (`/tmp/resposta_atlas/r1_recompute.json`):
diferença máxima entre os p10k desta recomputação independente e os do JSON
anterior = **0,0**; todos os 15 `k` (N=10.000) conferem. A recomputação
independente **confirma** os números da resposta à §15, não os substitui por
outros.

## 3.2 Piso, mínimo corrigido, teto de m, N mínimo

Fórmulas (`strategies/r1.py:84-90`, `learning/selector.py:230`):
- Valor-p bruto: `p = (1 + k) / (1 + N)`, `k` = nº de simulações com
  expectância ≥ observada. Piso: `1/(N+1)`.
- Correção Bonferroni (Fase 4 §4.5.3): `p_corr = min(1, p × 2m)`.
- Critério A7 (Fase 4 §8.1): `p_corr < 0,01` no marco de 12 meses;
  `p_corr < 0,04` no marco de 24 meses.

**Piso do R1:**

| N | Piso `1/(N+1)` | Valor decimal |
|---|---|---|
| 1.000 (atual) | 1/1001 | ≈ 0,00099900 |
| **10.000** | **1/10001** | **≈ 0,00009999** |
| **100.000** | **1/100001** | **≈ 0,00001000** |

**Mínimo corrigido Bonferroni (caso k = 0):**

| N | m=14 (`28/(N+1)`) | m=15 (`30/(N+1)`) | 12m (< 0,01) | 24m (< 0,04) |
|---|---|---|---|---|
| 1.000 | 0,02797 | 0,02997 | insatisfazível (ambos) | satisfazível (ambos) |
| **10.000** | **0,0027997** | **0,0029997** | **satisfazível** | **satisfazível** |
| **100.000** | **0,0002800** | **0,0003000** | **satisfazível** | **satisfazível** |

**Veredito matemático: com N=10.000, o A7 volta a ser satisfazível nos dois
marcos com m=15** (mínimo corrigido 0,0030 < 0,01 e < 0,04). Margem sobre o
limiar: 3,33× aos 12 meses e 13,33× aos 24 meses. Com N=100.000, as margens
são 33,3× e 133,3×.

**N mínimo que torna m=15 satisfazível aos 12 meses: N = 3.000**
(`30/3001 ≈ 0,009997 < 0,01`; N = 2.999 dá exatamente `30/3000 = 0,01`, que
**não** passa no `<` estrito). Para m=14: N mínimo = 2.800. N=10.000 dá 3,33×
de margem sobre o mínimo de m=15; N=100.000 dá 33,3×.

**Teto de m por marco (condição `2m/(N+1) < alfa`, exata, via `Fraction`):**

| Marco | N = 1.000 | N = 10.000 | N = 100.000 |
|---|---|---|---|
| 12 meses (alfa 0,01) | m ≤ 5 | **m ≤ 50** | **m ≤ 500** |
| 24 meses (alfa 0,04) | m ≤ 20 | **m ≤ 200** | **m ≤ 2.000** |

Com N=10.000, a família atual (m=15) tem folga de crescimento de 3,3× até o
teto de 12 meses e de 13,3× até o de 24 meses. Com N=1.000, m=15 já estourava
o teto de 12 meses (5) — a incompatibilidade A7-1 diagnosticada. **N=10.000
resolve a incompatibilidade estrutural A7-1 para a família atual e para
qualquer crescimento plausível de curto prazo.** O teto volta a ser `m`, não
o piso.

## 3.3 Tabela — os 15 R1 (bruto N=1.000, N=10.000, N=100.000; corrigidos)

`k` = nº de simulações com expectância ≥ observada. Todas as 15 avaliações
são do segmento `desenvolvimento`. `family_m` registrado: 14 em todas, exceto
V2 com m=1 (ver §3.4).

| # | Estratégia / símbolo / TF | n | p bruto N=1.000 (histórico) | p bruto N=1.000 (reproduzido) | p bruto N=10.000 | k (N=10.000) | p bruto N=100.000 | k (N=100.000) | p corr. m=14, N=10.000 | p corr. m=15, N=10.000 | p corr. m=15, N=100.000 | Veredito muda? |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | trend_rsi / BTC 1h | 379 | 0,505495 | 0,505495 | 0,508349 | 5.083 | 0,505655 | 50.565 | 1,0000 | 1,0000 | 1,0000 | Não |
| 2 | macd / BTC 1h | 72 | 0,251748 | 0,251748 | 0,251975 | 2.519 | 0,247758 | 24.775 | 1,0000 | 1,0000 | 1,0000 | Não |
| 3 | trend_rsi_breakout / BTC 1h | 224 | 0,743257 | 0,743257 | 0,735926 | 7.359 | 0,733963 | 73.396 | 1,0000 | 1,0000 | 1,0000 | Não |
| 4 | trend_rsi / BTC 1d | 16 | 0,152847 | 0,152847 | 0,143386 | 1.433 | 0,148469 | 14.846 | 1,0000 | 1,0000 | 1,0000 | Não |
| 5 | macd / BTC 1d | 4 | 0,728272 | 0,728272 | 0,719428 | 7.194 | 0,718083 | 71.808 | 1,0000 | 1,0000 | 1,0000 | Não |
| 6 | trend_rsi / ETH 1d | 16 | 0,345654 | 0,345654 | 0,336766 | 3.367 | 0,329957 | 32.995 | 1,0000 | 1,0000 | 1,0000 | Não |
| 7 | macd / ETH 1d | 4 | 0,424575 | 0,424575 | 0,431557 | 4.315 | 0,429446 | 42.944 | 1,0000 | 1,0000 | 1,0000 | Não |
| 8 | trend_rsi / PETR4 1d | 14 | 0,994006 | 0,994006 | 0,992201 | 9.922 | 0,992750 | 99.275 | 1,0000 | 1,0000 | 1,0000 | Não |
| 9 | macd / PETR4 1d | 2 | 0,614386 | 0,614386 | 0,612039 | 6.120 | 0,603014 | 60.301 | 1,0000 | 1,0000 | 1,0000 | Não |
| 10 | trend_rsi / VALE3 1d | 12 | 0,769231 | 0,769231 | 0,765123 | 7.651 | 0,770962 | 77.096 | 1,0000 | 1,0000 | 1,0000 | Não |
| 11 | macd / VALE3 1d | 4 | 0,425574 | 0,425574 | 0,446755 | 4.467 | 0,445906 | 44.590 | 1,0000 | 1,0000 | 1,0000 | Não |
| 12 | trend_rsi / HGLG11 1d | 13 | 0,562438 | 0,562438 | 0,562344 | 5.623 | 0,564854 | 56.485 | 1,0000 | 1,0000 | 1,0000 | Não |
| 13 | macd / HGLG11 1d | 4 | 0,556444 | 0,556444 | 0,537146 | 5.371 | 0,539295 | 53.929 | 1,0000 | 1,0000 | 1,0000 | Não |
| 14 | trend_rsi / MXRF11 1d | 13 | 0,636364 | 0,636364 | 0,628037 | 6.280 | 0,630674 | 63.067 | 1,0000 | 1,0000 | 1,0000 | Não |
| 15 | macd / MXRF11 1d | 2 | 0,784216 | 0,784216 | 0,782922 | 7.829 | 0,787062 | 78.706 | 1,0000 | 1,0000 | 1,0000 | Não |

**Leitura da tabela:**
- Menor p bruto com N=10.000: 0,143386 (trend_rsi / BTC 1d) — ainda 14× acima
  do limiar mais frouxo (0,01). Com N=100.000, o menor é 0,148469 (o mesmo).
- **Todos os p corrigidos são exatamente 1,0000** (qualquer p bruto
  > 1/30 ≈ 0,0333 satura o `min(1, ·)`), nos dois marcos, nos dois m, nos
  três N.
- Maior variação bruta N=1.000 → N=10.000: 0,0212 (macd / VALE3 1d:
  0,4256 → 0,4468), compatível com o erro de Monte Carlo de N=1.000
  (desvio-padrão ≈ √[p(1−p)/1000] ≈ 0,016 para p ≈ 0,43). Maior variação
  N=10.000 → N=100.000: 0,0090 (macd / PETR4 1d: 0,6120 → 0,6030),
  compatível com o erro de N=10.000 (≈ 0,0049 para p ≈ 0,61; a diferença
  observada é ~1,8 desvios — ruído, não mudança de evidência).
- **Nenhum R1 histórico muda de conclusão com N=10.000 nem com N=100.000:**
  todos os 15 p brutos eram > 0,05 com N=1.000 e continuam > 0,05 em ambos
  os N novos; todos os corrigidos eram 1,0000 e continuam 1,0000.

**O que N=10.000 NÃO muda (e o que muda com N):**
- A fórmula do p-valor e a correção Bonferroni são as mesmas; só a resolução
  da grade muda (passo do `p_corr` com m=15: de `30/1001 ≈ 0,030` para
  `30/10001 ≈ 0,003`, e para `30/100001 ≈ 0,0003` com N=100.000).
- A derivação de seed muda com N (`lab.py:377`:
  `r1_seed = seed_base + offset · r1_n_sims`): todos os p-valores históricos
  mudam e precisam ser reexecutados como **novos registros** (nunca UPDATE).
  Detalhe confirmado: com offset 0 (TrendRSI), as primeiras 1.000 sementes de
  N=10.000 **coincidem** com as de N=1.000 (`42..1041`) — as simulações de
  N=1.000 são um subconjunto das de N=10.000, e as de N=10.000 um subconjunto
  das de N=100.000; com offset 1 (MACD, V2), os fluxos são disjuntos
  (`1042+i` → `10042+i` → `100042+i`). Consequência: para TrendRSI, p10k e
  p100k **não** são confirmações independentes de p1k — são refinamentos que
  contêm as simulações anteriores (ver fragilidade F-R1-5, §3.6).

## 3.4 N=100.000 oferece benefício relevante? — avaliação matemática

### 3.4.1 Resolução no limiar (quantos sucessos k passam)

Regra: `p_corr = (k+1)·2m/(N+1) < alfa`. Maior k que passa, com m=15:

| Marco | N = 1.000 | N = 10.000 | N = 100.000 |
|---|---|---|---|
| 12m (alfa 0,01) | **nenhum** (k=0 já dá 0,0300 > 0,01) | **k ≤ 2** (0,0030 / 0,0060 / 0,0090; k=3 → 0,0120) | **k ≤ 32** (k=32 → 0,0099; k=33 → 0,0102) |
| 24m (alfa 0,04) | **k ≤ 0** (k=1 → 0,0599) | **k ≤ 12** | **k ≤ 132** |

Com m=14, os limites são k ≤ 2 / k ≤ 34 (12m, N=10.000/100.000) e
k ≤ 13 / k ≤ 141 (24m). A diferença m=14 vs m=15 no limiar é de 2 sucessos
em 100.000 — irrelevante (ver §3.5).

### 3.4.2 Erro de Monte Carlo no limiar (exato, binomial)

`p*` = p bruto no limiar (`alfa/2m`); `p̂` tem desvio-padrão
`√[p*(1−p*)/N]`; `P(passar)` = P(K ≤ k_max), K ~ Binomial(N, p*),
calculada exatamente (recorrência da pmf, não aproximação de Poisson).
Marco de 12 meses, m=15 (`p* = 1/3000 ≈ 0,000333`):

| N | desvio-padrão de p̂ no limiar | erro relativo | P(passar \| p verdadeiro no limiar) | P(passar \| p_corr verdadeiro 0,006) |
|---|---|---|---|---|
| 1.000 | 0,000577 | 173% | 0,000 (inalcançável) | 0,000 |
| 10.000 | 0,000183 | **54,8%** | **0,353** | **0,677** |
| 100.000 | 0,0000577 | **17,3%** | **0,454** | **0,995** |

Marco de 24 meses, m=15 (`p* = 0,04/30 ≈ 0,001333`):

| N | desvio-padrão | erro relativo | P(passar \| no limiar) | P(passar \| p_corr 0,006) |
|---|---|---|---|---|
| 10.000 | 0,000365 | 27,4% | 0,427 | ~1,000 |
| 100.000 | 0,000115 | 8,7% | 0,477 | ~1,000 |

**Leitura — o benefício de N=100.000 é real e está na potência do teste,
não no piso:**
- Aos 12 meses com N=10.000, uma estratégia **genuinamente** abaixo do
  limiar com margem (p_corr verdadeiro 0,006, i.e. 40% abaixo de 0,01)
  passa só **68% das vezes** — o veredito de 12 meses é dominado pelo ruído
  de simulação em 1 de cada 3 casos. Com N=100.000, passa **99,5%**.
- P(passar | exatamente no limiar) vai de 0,353 para 0,454 (o limite
  assintótico é ~0,5: no limiar exato, o teste é uma moeda — isso é
  estrutural de qualquer teste por limiar, não um defeito de N).
- O erro relativo no limiar cai 3,16× (54,8% → 17,3% aos 12m; 27,4% → 8,7%
  aos 24m) — exatamente √10, como esperado.
- Aos 24 meses o benefício é menor (o limiar é 4× mais frouxo): N=10.000 já
  dá potência ~1,000 para p_corr 0,006. O ganho de N=100.000 concentra-se
  no marco de 12 meses — que é o marco decisório mais exigente e o primeiro.

### 3.4.3 Custo computacional medido (mesma máquina/ambiente do repositório)

Tempos medidos nesta sessão, com o código ORION existente (`r1_eval`,
Python puro), por avaliação:

| Avaliação | N=1.000 | N=10.000 | N=100.000 |
|---|---|---|---|
| trend_rsi / BTC 1h (379 trades) | 0,94 s | 9,24 s | 92,2 s |
| trend_rsi_breakout / BTC 1h (224 trades) | 0,52 s | 5,30 s | 52,6 s |
| macd / BTC 1h (72 trades) | 0,23 s | 1,97 s | 19,6 s |
| demais 1d (2–16 trades) | 0,03–0,07 s | 0,28–0,67 s | 2,6–6,9 s |
| **Total das 15 avaliações** | **2,3 s** | **22,2 s** | **220,0 s (~3,7 min)** |

Fator medido: ≈ 10× por década de N (22,2/2,3 = 9,7×; 220,0/22,2 = 9,9×)
— custo linear em N e aproximadamente linear no nº de trades. Os valores de
N=1.000 e N=10.000 reproduzem os da resposta à §15 (§3) dentro de ~5%
(2,2 s / 21,9 s lá; 2,3 s / 22,2 s aqui).

### 3.4.4 Veredito sobre N=100.000 e RECOMENDAÇÃO

**N=100.000 oferece benefício relevante — sim, e o benefício é quantificável
na potência do marco de 12 meses** (0,677 → 0,995 para um candidato com
p_corr verdadeiro 0,006), ao custo de ~3,7 min por rodada completa de 15
avaliações em vez de ~22 s. O custo é desprezível em termos absolutos
frente ao que está em jogo: o veredito de 12 meses é a primeira decisão
real da Fase 4, tomada uma vez por janela, após 12 meses de espera — pagar
3,3 min de CPU para não rejeitar por sorte 1 em cada 3 candidatos
genuinamente aprovados é barato. N=10.000 resolve a *satisfazibilidade*
(A7-1); N=100.000 resolve a *confiabilidade da decisão no limiar*.

> **RECOMENDAÇÃO (não decisão): N = 100.000 simulações no R1.**
> Justificativa quantitativa: (1) a potência do A7 de 12 meses contra um
> candidato com p_corr verdadeiro 0,006 sobe de 0,677 (N=10.000) para 0,995
> (N=100.000); (2) o erro relativo de Monte Carlo no limiar cai de 54,8%
> para 17,3% (12m) e de 27,4% para 8,7% (24m); (3) a grade de `p_corr`
> passa de 3 para 33 degraus abaixo do limiar de 12 meses (k ≤ 32 em vez de
> k ≤ 2); (4) o teto de m aos 12 meses sobe de 50 para 500, eliminando o
> teto como preocupação prática; (5) o custo é 220 s por rodada completa
> (pior avaliação 92 s), sem necessidade de paralelização, cache ou mudança
> de algoritmo. A decisão final do N — e do congelamento — pertence a
> Kauã/Atlas, antes de qualquer experimento novo e antes de observar o
> primeiro candidato próximo do limiar.
>
> **Mudança em relação à resposta à §15 (correção (d)):** a resposta
> recomendava N=10.000 com a limitação documentada (P2) ou N=100.000 (P1).
> Esta revisão recomenda **N=100.000**. Se o Atlas preferir N=10.000
> (opção P2), a limitação formal da §3.4.5 vale com k ≤ 2 e erro relativo
> 54,8% — e a potência de 0,677 contra p_corr 0,006 passa a ser uma
> limitação **aceita e documentada**, não um detalhe.

### 3.4.5 Limitação residual FORMAL (vale para qualquer N — documentar no A7)

Mesmo com N=100.000, a decisão no limiar continua sendo uma decisão sobre
uma grade discreta e ruidosa. Documentação formal da limitação, a constar
do critério A7 (Fase 4 §8.1) quando do congelamento:

1. **Regra de decisão no limiar (12 meses, m=15):** com N=100.000, a
   aprovação exige **k ≤ 32** (k=32 → p_corr = 0,0099; k=33 → 0,0102).
   Com N=10.000, a regra seria k ≤ 2. Aos 24 meses, com N=100.000: k ≤ 132.
2. **O k é parte do veredito:** todo veredito A7 registra o `k` explícito
   (nº de simulações ≥ observado) junto com o p-valor — um `p_corr = 0,0099`
   com k=32 não é a mesma evidência que um `p_corr = 0,0003` com k=0, embora
   ambos passem.
3. **Probabilidade de passar no limiar exato ≈ 0,45–0,48** (0,454 aos 12m,
   0,477 aos 24m, com N=100.000): uma estratégia exatamente no limiar passa
   menos da metade das vezes — isso é estrutural de um teste por limiar com
   estimador de Monte Carlo e **não** é eliminado por nenhum N finito; N
   maior só aproxima o valor de 0,5 por baixo e estreita a faixa de p em que
   a moeda é jogada.
4. **Banda de fragilidade:** vereditos com k na vizinhança do corte
   (12m: k ∈ [25, 32]; 24m: k ∈ [110, 132], com N=100.000) são vereditos
   de fronteira — o `k` deve ser exibido e a fragilidade declarada no
   relatório da rodada. (A banda é uma definição de relatório, não um novo
   critério: não muda quem passa — só rotula a fronteira.)
5. **N e alfa não mudam depois de observar resultados:** o N recomendado
   aqui, se aprovado, é fixado no `LabConfig` antes do primeiro experimento
   novo, com a regra de seed correspondente (`42 + offset·N + i`).

## 3.5 Divergência m=14 versus m=15 — inventário e regra única (R-FAM)

### 3.5.1 Origem da divergência

A família real tem **15 combinações** (14 da EXP-1 + a variante V2 da
EXP-2). A EXP-1 declarou `m=14`; a EXP-2 declarou a V2 como família
própria `m=1`. O diagnóstico (FAM-1) estabelece que a família global real
é **m=15** (×30) e que a V2 recebia correção 15× mais leniente que as
demais. A decisão FAM-1 do Atlas (09/12/2026, PROPOSTA) adota m=15. O
problema é que **os dois números circulam em documentos diferentes com
funções diferentes** — m=14 como "o que foi declarado e gravado" e m=15 como
"o que deveria ter sido" — e as erratas B5 usam m=14 enquanto a §2 da
resposta usa m=15.

### 3.5.2 Onde aparece m=14 (inventário completo)

**Banco real (o fato gravado):**
- `evaluations`: 14 avaliações com `family_m = 14` (seq 1–2, 4–15); a V2
  (seq 3) com `family_m = 1`. Conferido por consulta `mode=ro`.

**Código:**
- `scripts/primeira_carga_fase3.py:80-84` — `STRATEGIES` com família 14
  (TrendRSI offset 0, MACD offset 1); `V2 = (..., 1, 1)` (offset 1, m=1).
- `scripts/primeira_carga_fase3.py:14` (docstring) — "(14 combinações,
  família m=14) e EXP-2 (V2 em BTC 1h, m=1)".
- `scripts/reevaluate_lab.py:22` (docstring) — "família m=14 declarada
  antes"; `:83` `FAMILY_SIZE = 14`; `:230` `bonferroni_adjust(p_raw,
  FAMILY_SIZE)` — binomial corrigido ×14; `:310`
  `bonferroni_confidence(FAMILY_SIZE)` — IC `1 − 0,05/14`.
- `learning/lab.py:25` (docstring) — "família declarada antes (EXP-1: m=14;
  EXP-2: m=1)"; `:110` idem no docstring de `LabConfig`.
- Testes (fixtures que reproduzem o declarado, não o correto):
  `tests/test_core_contracts.py:139,161`; `tests/test_core_memory.py:260,375`;
  `tests/test_learning_selector.py:124,139,189,228-230,330,362,413`
  (`family_m=14`; `:229` "com família 2m (m=14) o p corrigido é
  min(1, 0,04·28) = 1,0"); `tests/test_learning_engine.py:108`;
  `tests/test_core_corrections.py:93`.

**Documentos:**
- `docs/DIAGNOSTICO_ATUALIZACAO_ORION.md:22,50,53` (FAM-1, A7-1).
- `docs/PLANO_ATUALIZACAO_ORION.md:84-85,191,227,229,244,252,1589,2022-2023`.
- `docs/FASE1_DESENHO_TECNICO.md:1398,1404,1597,1602`.
- `docs/PLANO_EXPERIMENTOS.md:362`; `docs/REAVALIACAO_LAB_4Y.md:36`.
- `docs/RESPOSTA_ATLAS_ETAPA3.md` **§1 (erratas B5)** — todas as 14 erratas
  usam **m=14**; **§4 (impactos)** `:1829` ("Todos os 15 corrigidos já eram
  1,0 com m = 14 e continuam 1,0").

### 3.5.3 Onde aparece m=15 (inventário completo)

**Código:**
- `scripts/run_exp2.py:70` `FAMILY_SENSITIVITY = 15  # 14 da EXP-1 + esta
  variante (robustez)`; `:168-170` `bonferroni_adjust(p_raw, 15)` (×15, não
  ×30 — ver §3.6, F-R1-2); `:243` impressão "m=15".
- `docs/RESUMO_TECNICO.md:449,459` — "família m = 1, sensibilidade m = 15".
- `docs/PLANO_EXPERIMENTOS.md:804` — "sensibilidade m = 15 reportada".
- `docs/HIPOTESE_VARIANTE_TRENDRSI_BREAKOUT.md:153,158` — "fechamento da
  família da EXP-1 (m = 14, encerrada)"; "corrigido para m = 15 (as 14
  combinações da EXP-1 + esta...)".
- `docs/FASE1_DESENHO_TECNICO.md:1590` — "m = 15 na EXP-2 — a variante
  m = 1 somada à família m = 14".
- `docs/REVISAO_LOIDE_FASE2.md:119` — "E6. Multiplicidade sequencial. A
  EXP-2 usou m = 1 (sensibilidade m = 15), mas é o terceiro olhar sobre o
  mesmo conjunto de desenvolvimento".

**Documentos da revisão (decisão FAM-1 do Atlas):**
- `docs/DIAGNOSTICO_ATUALIZACAO_ORION.md:50` — "família global real seria
  `m=15` (×30)".
- `docs/PLANO_ATUALIZACAO_ORION.md:202-203,220,1128,1338,1867,1968,2049-2051`.
- `docs/RESPOSTA_ATLAS_ETAPA3.md` **§2 (R1/A7)**: `:670,686-714,759,769,
  789,801,840,866-900` — todos os cálculos com m=15; **§3 (SAMP-1)**:
  `:954,982,1047,1072`; **§4**: `:1363,1396-1444,1828`; **§5 (conflitos)**:
  `:1988,1999,2001`.

### 3.5.4 A regra única proposta — R-FAM (RECOMENDAÇÃO, não decisão)

> **(R-FAM) A família é o conjunto de combinações (estratégia × símbolo ×
> timeframe) declaradas no pré-registro da janela, e `m` é o tamanho desse
> conjunto. Toda correção de múltiplas tentativas numa janela usa
> `p_corr = min(1, p × 2m)` com o `m` da janela, para R1 e para binomial,
> no mesmo fator. O `m` é registrado no livro-razão (U17) por janela e
> congelado por janela; crescer `m` recorrigi tudo o que a janela já
> produziu, com revogação append-only quando uma significância se perde.
> O `family_m` gravado numa avaliação é o `m` declarado na época — nunca é
> reescrito; a recorrigição vive numa tabela de reinterpretação (ou num
> novo registro), citando o valor antigo e o novo.**

Aplicação da regra aos três contextos — **sem escolher o número para
facilitar aprovação** (a escolha segue o fato, não o resultado):

| Contexto | m que vale | Por quê (fato, não conveniência) |
|---|---|---|
| Avaliações históricas (EXP-1/EXP-2, o que foi declarado e gravado) | **m=14** (e V2 m=1) | É o `family_m` gravado no banco. Reescrevê-lo seria reescrever o passado. A recorrigição com outro m é reinterpretação documentada, nunca UPDATE. |
| Erratas B5 (o que as erratas afirmam sobre os 14 aprendizados) | **m=14** | As erratas corrigem o veredicto emitido **sob as regras declaradas na época** — e o ponto da errata é que, mesmo com a correção leniente da época (m=14, e V2 com m=1), o R1 já era 1,0. Usar m=15 nas erratas enfraqueceria o argumento (pareceria que só a família maior condena) e misturaria a correção do veredicto com a correção da família, que são dois reparos distintos. **O texto das erratas está correto com m=14 e não deve ser alterado para m=15.** |
| Decisões futuras (Fase 4, janelas novas, seletor forward, livro-razão) | **m=15** para a janela histórica EXP-1+EXP-2 como um todo; e, em geral, o `m` da janela declarada no pré-registro | A família global real é 15 combinações (14 + V2). Qualquer afirmação nova sobre o conjunto histórico — recorrigição, reavaliação, comparação — usa m=15. Para janelas futuras, `m` é o nº de combinações declaradas antes do fechamento da janela (Fase 4 §4.5.3). |

**Por que não "m=15 em tudo, inclusive nas erratas":** porque as erratas
documentam o que estava errado **na época, com as regras da época** — e com
m=14 o R1 já era 1,0. Trocar o m das erratas para 15 não muda nenhum número
(§3.5.5) e apagaria a distinção entre "o veredicto estava errado mesmo sob as
regras declaradas" (B5) e "a família declarada estava errada" (FAM-1). São
dois defeitos; cada um com seu m.

### 3.5.5 Prova numérica: 14 vs 15 não muda nenhum veredito histórico

Recalculei os 15 corrigidos com m=14 (×28) e m=15 (×30), nos três N, nos
três limiares (0,05 do seletor Fase 3; 0,01 e 0,04 do A7). Resultado:

- **Nenhuma avaliação muda de lado em nenhum limiar, em nenhum N.**
  Todos os 15 corrigidos são **1,0000** com m=14 e **1,0000** com m=15
  (o menor p bruto é 0,143386 com N=10.000; 0,143386 × 30 = 4,30 → 1,0;
  0,143386 × 28 = 4,01 → 1,0).
- A V2 é o único caso em que o fator muda de verdade: registrado com m=1
  (×2: 0,7433 × 2 = 1,4866 → 1,0); recorrigido com m=14 (×28 → 1,0) e com
  m=15 (×30 → 1,0). **O número corrigido é 1,0 nos três** — a V2 continua
  DESCARTADA; a recorrigição não resgata ninguém nem condena ninguém de
  novo.
- O MACD BTC 1h (o caso que gerou as 2 hipóteses motoras): bruto 0,2517 →
  corrigido 1,0 com m=14 (×28 = 7,05) e com m=15 (×30 = 7,55). Estado EM
  INVESTIGACAO inalterado; as hipóteses caem por B5 (IC negativo), não por
  FAM-1.
- **Conclusão:** a escolha entre 14 e 15 é metodologicamente obrigatória
  para o futuro (a família tem 15 combinações — negar isso seria manter um
  erro conhecido), mas **numericamente irrelevante para o passado**: os
  fatores ×28 e ×30 só divergem na decisão para p bruto na faixa estreita
  [alfa/30, alfa/28) de cada limiar — [0,00167, 0,00179) para alfa 0,05;
  [0,000333, 0,000357) para alfa 0,01; [0,00133, 0,00143) para alfa 0,04 —
  e nenhum p bruto histórico está abaixo de 0,14.

## 3.6 Os dois marcos (12m alfa 0,01; 24m alfa 0,04) contra o seletor atual

### 3.6.1 O que o código faz hoje

`learning/selector.py` (Fase 3), `check_criteria` (`:189-285`):

- **Correção aplicada como descrito — sim, na fórmula.** `:225-231`:
  `p_corrigido = min(1.0, pvalue * 2 * family_m)`,
  `criterios["r1"] = p_corrigido < R1_ALPHA`. A fórmula é a mesma do desenho
  (Fase 4 §4.5.3). O `family_m` é lido da linha da avaliação (`:167`,
  `:225`) — ou seja, o seletor **confia** no `family_m` declarado por
  experimento; não há validação contra nenhum livro-razão (U17 não existe)
  e não há recusa de `family_m` inconsistente entre avaliações da mesma
  janela. Se `pvalue` ou `family_m` for `None`, o critério reprova
  (falha fechada, `:226-228`) — isso está correto e deve ser preservado.
- **Alfa repartido 0,01/0,04 — NÃO implementado; só desenho.**
  `R1_ALPHA = 0.05` (`selector.py:35`) é um limiar único: o critério 3 da
  §7.2 da Fase 3. Não existe no código nenhuma referência a 0,01, 0,04,
  "marco", "12 meses" ou "24 meses" (`grep` em `learning/`). O seletor
  não distingue marcos, não sabe em que estágio (F0–F3) está a janela e não
  aplica alfa diferente por marco.
- **Reprovação R1–R4 — não existe em código** (SEL-2, já conhecido):
  `check_criteria` só devolve `aprovada`/`sem_evidencia`; não há
  `check_criteria_forward`, não há `reprovar`, e `recommend()` só emite
  `simular`/`recomendar`/`ficar_de_fora`.
- **Holm** — só como análise secundária no desenho (Fase 4 §4.5.3: "Holm
  como correção secundária (reportada, não decisória). Bonferroni decide.");
  em código, Holm só existe em `scripts/reevaluate_lab.py:297` (sobre os
  14 binomiais — ver §3.7).

### 3.6.2 Desenho vs. código (registro)

| Item | Desenho (Fase 4) | Código hoje | Status |
|---|---|---|---|
| Correção `min(1, p×2m)` | §4.5.3, §8.1 A7 | `selector.py:230` — implementada, mesma fórmula | **Código = desenho** |
| Alfa único 0,05 (Fase 3, crit. 3) | — (precedente) | `selector.py:35` `R1_ALPHA = 0.05` | **Código (Fase 3)** |
| Alfa repartido 0,01 (12m) / 0,04 (24m) | §4.5.3, §8.1 A7; Anexo A `:560-574` | **inexistente** | **Só desenho** |
| `m` declarado antes e congelado por janela | §4.5.3 | `family_m` é campo solto por chamada (`lab.py:110,125`); sem congelamento, sem validação | **Só desenho** |
| Livro-razão da família (U17) + teto de m por marco | Plano §3.1 (U17); §3.2 desta seção | **inexistente** | **Só desenho** |
| Crescimento de `m` recorrigi tudo (com revogação) | §4.5.3 | **inexistente** | **Só desenho** |
| Seletor forward (`check_criteria_forward`, A1–A12, R1–R4) | §8.1–§8.2 | **inexistente** (SEL-2) | **Só desenho** |
| N do R1 = 10.000 (ou 100.000, §3.4.4) | Decisão do Atlas (PROPOSTA) | `lab.py:119` `r1_n_sims = 1000` (default); `strategies/r1.py` documenta "1.000 simulações por ativo" | **Código = regra antiga** |
| Binomial só complementar, nunca critério | §4.5.3; decisão do Atlas 06/12/2026 | `selector.py` nunca lê binomial (correto); mas `run_exp2.py` usa binomial corrigido como critério (ver §3.7, F-R1-3) | **Parcial** |

**Consequência prática:** hoje, nenhum código aplica os marcos A7. Se alguém
rodar `check_criteria` sobre uma avaliação forward e ler "r1 passou", estará
lendo o critério da Fase 3 (alfa 0,05, sem marco) — **não** o A7. O A7 só
existe como tabela de limiares (§8.1) até que `check_criteria_forward`
exista e que o N e a repartição sejam congelados por decisão humana. Isso não
é um defeito do seletor da Fase 3 (ele implementa fielmente o desenho da
Fase 3); é um gap de implementação da Fase 4, já mapeado no plano (fase B).

## 3.7 Erros e fragilidades estatísticas adicionais encontradas (F-R1-1 a F-R1-7)

### F-R1-1 (novo, código): `run_exp2.py` usa o R1 **bruto** como critério

`scripts/run_exp2.py:206-209` — check "4. R1 valor-p < 0,05":
`r1 is not None and r1["pvalue"] < 0.05`, sem nenhuma correção. O R1 bruto
entra como critério de aprovação da variante. **Impacto no histórico:
nenhum** (V2: bruto 0,7433 — reprova com ou sem correção). **Impacto como
defeito: real** — o check, como escrito, aprovaria um bruto de 0,04 que
deveria reprovar sob qualquer família (×2 com m=1 → 0,08; ×30 com m=15 →
1,0). É o mesmo erro de família do FAM-1, numa terceira forma (as outras
duas: m=1 na V2 e binomial ×14 em `reevaluate_lab.py`). O plano já prevê a
correção (`test_r1_bruto_nunca_decide`, §3.1 FAM-1); registra-se aqui a
confirmação em código com linha exata.

### F-R1-2 (novo, código): o binomial é corrigido por ×m, não por ×2m

A convenção da família é 2m valores-p (R1 + binomial por combinação) — é o
que o seletor aplica ao R1 (`p×2m`). Mas o binomial é corrigido por ×m:
`scripts/reevaluate_lab.py:230` `bonferroni_adjust(p_raw, FAMILY_SIZE=14)`
(×14, não ×28) e `scripts/run_exp2.py:168-170` (×1 e sensibilidade ×15, não
×2 e ×30). **O binomial é corrigido com metade do rigor do R1.** O mesmo
vale para o IC de sensibilidade (`reevaluate_lab.py:310`:
`1 − 0,05/14`, não `1 − 0,05/28`). **Impacto no histórico: nenhum** —
conferido nesta sessão: os 15 binomiais brutos (0,3125–1,0000) corrigem para
**1,0000 sob ×14, ×28 e ×30** (o menor bruto, 0,3125, já dá 4,375 com ×14).
O defeito é de consistência da regra, não de veredito — mas a regra única
proposta no §3.5.4 ("mesmo fator para R1 e binomial") existe justamente para
fechá-lo: quando o binomial voltar a ser calculado em janelas novas, o
fator deve ser 2m.

### F-R1-3 (confirmado): Holm só nos binomiais, nunca nos 2m

`scripts/reevaluate_lab.py:297` — `holm_adjust` sobre os 14 p-valores
binomiais brutos; os R1 nunca entram no Holm, e o Holm nunca é calculado
sobre os 2m=28 valores-p. Já conhecido (diagnóstico FAM-1); confirmado em
código. Como Holm é secundário e não decisório (Fase 4 §4.5.3), o impacto é
de transparência, não de decisão. Registra-se que, se o Holm for mantido
como secundário na Fase 4, deve cobrir os 2m valores-p da janela — ou ser
removido do relatório com justificativa. Ver também E13 (§6).

### F-R1-4 (confirmado): motor e evolução citam R1 corrigido sem avaliá-lo

`learning/engine.py:42` ("R1 p-valor corrigido < 0,05") e `:261` (cita o
**bruto** `chosen['r1_pvalue']` no statement do aprendizado);
`learning/evolution.py:43` (`_CRITERIA_R1 = "R1 p-valor corrigido (família
2m) < 0,05"`). Nenhum dos dois lê `family_m` nem calcula o corrigido — o
critério é citado como texto, não avaliado. Já conhecido (diagnóstico FAM-1
e B5); confirmado. É o mecanismo que permitiu o B5: o aprendizado afirmava
vantagem citando um R1 que, corrigido, era 1,0.

### F-R1-5 (novo, método): a derivação de seed acopla N entre reexecuções

`lab.py:377` — `r1_seed = seed_base + offset · r1_n_sims`, e a simulação `i`
usa `seed_base + offset·N + i`. Para offset 0 (TrendRSI), mudar N **estende**
o fluxo (as N antigas são prefixo das novas); para offset 1 (MACD, V2),
mudar N **troca** o fluxo inteiro. Consequências: (a) p-valores de N
diferentes para TrendRSI não são estimativas independentes — a comparação
"p10k vs p1k" (§3.3) subestima a variabilidade entre execuções
independentes; (b) qualquer mudança futura de N invalida a comparabilidade
direta dos p-valores antigos com os novos (por isso a reexecução deve ser
novo registro, nunca UPDATE — já previsto no plano §3.1 A7-1); (c) se um dia
se quiser um segundo R1 de confirmação com seed independente (opção P2 da
resposta à §15), ele exige um `seed_base` diferente registrado — não basta
rodar o mesmo N duas vezes (daria o mesmo número). Recomenda-se documentar
a regra de seed junto com o N no congelamento (uma linha no `LabConfig` e
no §8.1), não como detalhe de implementação.

### F-R1-6 (novo, método): o "+1" do p-valor e o piso como viés conhecido

`strategies/r1.py:84-90` — `p = (1+k)/(1+N)`. O "+1" é a correção de
Laplace que impede p=0; o estimador é viesado para cima em ~1/N e o piso é
`1/(N+1)`, não 0. Não é um erro — é a especificação (Atlas, EXP-0) — mas
vale registrar que o piso **não** é um artefato removível: mesmo com
N=100.000, o menor `p_corr` com m=15 é 0,0003, não 0. Qualquer leitura de
"p=0" (ou de significância infinita) a partir do R1 estaria errada por
construção. Nenhuma ação necessária além de documentar.

### F-R1-7 (novo, documental): `n_rows` do desenvolvimento na resposta à §15

Ver correção (g) no cabeçalho (X-R1-1): 17.280/502–512 escritos vs.
17.544/731/502 reais. Errata documental da resposta à §15; nenhum número muda.
Origem provável: 17.280 = 720 dias × 24h (24 × 30 dias), enquanto a janela
real de 24 meses de calendário sobre fev/2024 (bissexto) tem 731 dias
(731 × 24 = 17.544).

## 3.8 O que fica aguardando decisão (nada decidido aqui)

1. **N do R1** — RECOMENDAÇÃO: **100.000** (§3.4.4). Alternativa documentada:
   N=10.000 com a limitação k ≤ 2 e potência 0,677 aceitas e registradas.
   Decisão de Kauã/Atlas, antes do congelamento e antes de qualquer
   experimento novo.
2. **Regra única de família (R-FAM, §3.5.4)** — m=14 nas erratas e nos
   registros históricos (fato gravado); m=15 para decisões futuras e para a
   janela histórica como um todo; mesmo fator 2m para R1 e binomial. A
   decisão entre "m=15 global" e "família separada m=1 para a V2" é a
   DH-B.2 do plano — esta seção recomenda m=15 global, pelos fatos do §3.5.5
   (a V2 pertence ao mesmo conjunto de desenvolvimento; separá-la seria
   manter a leniência que o diagnóstico condenou).
3. **Repartição de alfa 0,01/0,04** — provisória (decisão do Atlas); confirmar
   ou alterar antes do congelamento, nunca depois de observar resultados.
4. **Documentação formal da limitação de resolução (§3.4.5)** no critério A7
   (§8.1), com o k explícito em cada veredito — qualquer que seja o N
   escolhido.
5. **Correções de código F-R1-1 e F-R1-2** — entram na fase B do plano
   (FAM-1/U17), não nesta preparação; os scripts históricos ficam como fato.

---

# 4. Análise completa do SAMP-1

> **Status:** RASCUNHO — auditoria e preparação, NÃO AUTORIZA EXECUÇÃO.
> Refação integral da seção 3 da resposta à §15, reconstruída do zero **sem
> o binomial em nenhuma perna de nenhum critério**. Scripts de cálculo em
> `/tmp/revisao_integrada/calc_samp1.py`, `calc_samp1b.py`, `calc_samp1c.py`
> (não commitados, fora do repositório). Banco real só em `mode=ro`;
> holdout não aberto.

## 4.1 O que mudou em relação à seção 3 anterior — e duas lacunas encontradas

### 4.1.1 O fundamento anterior está descartado por proibição expressa de Kauã

A seção 3 da resposta à §15 recomendava **piso 10** com um único
fundamento: "n = 10 é o menor n em que até um registro perfeito (100% de vitórias)
pode sobreviver à correção de família do binomial ×30" (§2.3). Kauã proibiu
expressamente usar o teste binomial como justificativa decisória: o binomial foi
classificado como métrica complementar (BIN-1) e não aprova nada. **Todo o §2.3
anterior está descartado como fundamento.** Esta refação reconstrói a análise do
zero, sem o binomial em nenhuma perna de nenhum critério. O binomial aparece
abaixo uma única vez, rotulado como métrica complementar, e em nenhum outro lugar.

Consequência imediata: sem o binomial, **não resta nenhuma âncora derivada para
o número 10**. Nos dados históricos, os pisos 5 e 10 são idênticos no global
(não existe nenhum n global entre 5 e 9); a única diferença entre eles estaria
nas células, se o piso valesse para as duas — e essa diferença (cortar 3
células) não tem fundamento estatístico, só aritmético. O número 10, sem o
binomial, é exatamente o "número arbitrário" que a decisão 10 do Atlas proíbe
congelar. A recomendação desta refação **muda** (ver §4.7).

### 4.1.2 Lacunas encontradas na verificação (não inventadas, registradas)

1. **A §4.2 e a §5 da seção 3 anterior não existem no arquivo.**
   `docs/RESPOSTA_ATLAS_ETAPA3.md:1130` contém literalmente o marcador
   `...[truncated 6019 chars]` — o documento foi montado com um corte no meio
   da §4. O que a §4.2 (piso de célula) e a §5 (pontos em aberto) diziam não é
   recuperável a partir do arquivo. Esta refação não reconstrói o que foi
   cortado; registra a perda e cobre os pontos em aberto na §4.8 abaixo.
   (Defeito D-R3-1, ver §6.)
2. **A distribuição de n das células na §1.2 anterior tem um número a mais.**
   Ela lista 26 valores para 25 células. Verificação no banco nesta sessão:
   **25 células** com ≥ 1 trade, soma dos n = 779 = total de trades (prova de
   completude). Distribuição verificada:
   `1, 1, 2, 2, 2, 2, 2, 3, 3, 4, 4, 4, 5, 9, 9, 11, 12, 14, 14, 17, 55, 60,
   94, 164, 285` — cinco células com n = 2, não oito. Nenhuma outra tabela da
   seção anterior depende desse detalhe (as contagens de sobreviventes por piso
   foram recalculadas aqui e conferem com as anteriores). (Defeito D-R3-2,
   ver §6.)

### 4.1.3 Premissas herdadas, não decididas aqui

A1 = 30 trades para **afirmação**; efeito mínimo A4 = 0,2%/trade (proposta,
DH-F4.5 pendente); família global m = 15 (decisão FAM-1); R1 com N = 10.000
(decisão A7/R1) — **ver divergência DV-1**: o rascunho 02 recomenda
N=100.000; se aprovado, a perna R1c das classes abaixo usa o novo N, sem
mudar nenhum número histórico (todos os corrigidos são 1,0 em ambos os N).
A classificação da §4.4 usa o R1 corrigido como perna da classe positiva —
o R1 é o teste de entradas aleatórias, não o binomial; a proibição de Kauã
atinge só o binomial.

## 4.2 A função real de `learn()` — para que serve um registro de aprendizado

### 4.2.1 O que `learn()` faz hoje (código real)

`learning/engine.py:learn()` percorre as avaliações, agrupa por combinação
(estratégia × versão × símbolo × timeframe) e grava, numa única transação:

- **um aprendizado global por combinação**, sem nenhum mínimo de trades
  (piso global hoje: **0**) — os números vêm da avaliação de referência
  (`_choose_evaluation`: maior amostra), não da agregação dos trades;
- **um aprendizado por célula de regime** com **≥ 5 trades**
  (`_MIN_TRADES_REGIME_LEARNING = 5`) — os números vêm da agregação dos
  trades da célula (`aggregate_by_regime`), sem avaliação própria e sem
  bootstrap próprio.

O veredicto (`_verdict`, linhas 153–162) usa **só** expectância > 0 e PF > 1
(ou PF indefinido por ausência de perdas). Não consulta o IC nem o R1 — esse
é o defeito B5, cuja correção é trabalho separado (Fase 4 §4.1) e não desta
seção. A confiança (`_global_confidence`): `baixa` se n < 30; `media` se
n ≥ 30 sem validação; `alta` só com validação + `ci_low > 0`. A confiança da
célula é `media` se n ≥ 30, senão `baixa`.

A inversão do SAMP-1, confirmada no código: **o piso de existência do
registro de regime (5) é maior que o piso de existência do registro global
(0)**. Um aprendizado global existe com 2 trades (MACD MXRF11/PETR4 1d),
enquanto uma célula de regime com 4 trades não existe.

### 4.2.2 Quem consome aprendizados — e quem não consome

Verificado por grep no código (fora de `tests/`):

| Consumidor | O que lê | Filtro que aplica | Consequência |
|---|---|---|---|
| Motor — `engine.py:propose_hypotheses` (l. 361) | `learnings` | confiança `media`/`alta` **e** statement com "com evidência de vantagem"; hipótese global só com n ≥ 30; de regime só com n_célula ≥ 30 | Só aprendizados "positivos" viram hipótese motora |
| Evolução — `evolution.py:propose_from_learnings` (l. 139) | `learnings` | confiança `media`/`alta` (`_CONFIDENCE_RANK`); afirmação de regime exige 30 trades/célula (texto; o n da célula **não** é verificado — defeito EVO-2) | Só aprendizados "positivos" viram proposta |
| Simulação — `simulation.py:143` | indireto, via `propose_from_learnings` | idem | idem |
| **Seletor — `selector.py`** | **não lê `learnings`** | lê `evaluations` (e `forward_decisions` no forward) | O piso de `learn()` **não afeta** nenhuma decisão do seletor |
| **Monitor — `monitor.py`** | **não lê `learnings`** | lê `PerformanceSnapshot` | O piso de `learn()` **não afeta** o monitoramento |

Conclusão: **o aprendizado é a unidade de memória do sistema de
proposta de hipóteses** (motor + evolução), mais leitura humana e auditoria.
Ele não alimenta decisão de aprovação/reprovação (seletor), risco, nem
monitoramento. Todo o seu valor downstream passa por um único portão:
confiança `media`/`alta` + evidência positiva declarada. Um aprendizado que
nunca pode passar por esse portão — porque tem n pequeno demais para ter IC
positivo e R1 significativo — tem valor downstream **zero** como insumo de
hipótese; seu único valor restante é como **trilha de auditoria**
("esta combinação foi avaliada e produziu isto").

### 4.2.3 O que se perde e o que se ganha ao gravar com n pequeno (2–4 trades)

Os 6 casos históricos com n = 2–4 são todos MACD 1d. O que eles contêm de
fato (verificado no banco):

| Combinação | n | meses | σ/trade | Expect. | PF | IC |
|---|---|---|---|---|---|---|
| macd MXRF11 1d | 2 | 2 | 12,74% | +4,80% | 3,15 | None |
| macd PETR4 1d | 2 | 2 | 9,21% | −6,35% | 0,01 | None |
| macd BTC 1d | 4 | 4 | 28,04% | +13,12% | 2,68 | None |
| macd ETH 1d | 4 | 4 | 22,01% | +11,24% | 2,77 | None |
| macd HGLG11 1d | 4 | 4 | 2,74% | +1,25% | 3,21 | None |
| macd VALE3 1d | 4 | 4 | 21,84% | −0,81% | 0,69 | None |

**O que se ganha ao gravar (n = 2–4):**

- Quase nada como insumo de hipótese: nenhum deles pode ser `media`/`alta`
  com evidência positiva válida após a correção B5 (sem IC, sem R1
  significativo); nenhum chega perto dos 30 trades que uma hipótese exige.
- Como trilha de auditoria, o ganho é **nulo em conteúdo**: tudo o que esses
  registros dizem já existe, com mais detalhe, nas tabelas `evaluations` e
  `trades`, que são preservadas qualquer que seja o piso. Não gravar o
  aprendizado não apaga a avaliação nem os trades.

**O que se perde ao gravar (n = 2–4):**

- **Dominância de um único trade.** Medido nos retornos reais: com n = 2–4,
  o maior trade representa **41–99% do |PnL| total** e **56–100% dos ganhos
  brutos** (MACD PETR4 1d: 98,9% do |PnL|; MACD MXRF11 1d: 75,9%; os três
  MACD 1d com n = 4: 41–44% do |PnL|, 56–100% dos ganhos). O PF e a
  expectância desses registros são, aritmeticamente, a história de **um**
  trade — não de uma estratégia. Para comparação, com n ≥ 12 o maior trade
  é 16–31% do |PnL|; com n ≥ 72, 3–9%. (Atenção: a dominância não some
  acima de 5 — TrendRSI VALE3 1d, n = 12, tem 100% dos ganhos brutos num
  único trade vencedor; o piso não resolve concentração, só o caso extremo
  em que 1–2 trades *são* a amostra.)
- **Bootstrap estruturalmente impossível.** Os 6 casos cobrem 2–4 meses,
  abaixo do `MIN_MONTHS = 12` do bootstrap. Não existe IC — nem positivo,
  nem negativo. O registro nasce sem nenhuma medida de incerteza e nunca
  poderá ser classificado além de "sem evidência" (ver §4.4).
- **O modo de falha demonstrado, não hipotético.** Foi exatamente um
  registro assim — "4 trades, expectância 13,12%, PF 2,68 — com evidência
  de vantagem" (seq 12) — que o veredicto B5 produziu. O registro com
  números grandes e sem IC é a matéria-prima do defeito: ele *parece* uma
  avaliação. A correção B5 tira a frase falsa; o piso tira o registro que
  convida à leitura falsa. São defesas independentes e complementares.

**Balanço:** para n = 2–4, o registro de aprendizado não acrescenta
informação que já não exista em `evaluations`/`trades`, não alimenta
nenhum consumidor downstream, e carrega o modo de falha que o B5
demonstrou. O custo de não gravar é zero em informação (nada é apagado) e
o ganho é eliminar a superfície de misleitura. Esse é o argumento a favor
de existir *algum* piso — não de um valor específico. O valor específico
é tratado na §4.7.

### 4.2.4 O que o piso NÃO faz (para não confundir as funções)

- **Não cria poder estatístico** (ver §4.5: mesmo n = 379 tem poder 0,49
  para o efeito mínimo).
- **Não corrige o B5.** O MACD BTC 1h (n = 72) sobrevive a todos os pisos
  ≤ 30 e continuaria "com evidência" pelo veredicto atual, apesar de IC
  negativo e R1 corrigido = 1,0. Só a correção do veredicto resolve isso.
- **Não afeta o seletor nem o monitor** (§4.2.2): o piso muda só o que
  `learn()` grava e, por consequência, o que motor/evolução podem propor.

## 4.3 Análise de sensibilidade dos pisos (0, 5, 10, 15, 20, 30) — sem o binomial

Regra simulada (a mesma da seção anterior, mantida): `learn()` só grava
aprendizado — global e, por consequência, as células — para combinação com
**n_global ≥ piso**. As células mantêm seu piso próprio de 5 **dentro** das
combinações registradas: sem global registrado, não há célula (um piso de
célula não pode vazar aprendizado de uma combinação abaixo do piso global).
A coluna "piso nos dois" mostra o contrafactual em que o mesmo piso
substituísse também o piso de regime de 5.

### 4.3.1 Sobreviventes por piso — globais e células, por série

**Globais (de 15):**

| Piso | Globais | Por símbolo | Por timeframe | Combinações que somem |
|---|---|---|---|---|
| 0 (hoje) | 15 | BTC 5, ETH 2, PETR4 2, VALE3 2, HGLG11 2, MXRF11 2 | 1h 3, 1d 12 | nenhuma |
| 5 | 9 | BTC 4, ETH 1, PETR4 1, VALE3 1, HGLG11 1, MXRF11 1 | 1h 3, 1d 6 | 6 MACD 1d (n = 2–4) |
| 10 | 9 | idem piso 5 | idem | as mesmas 6 |
| 15 | 5 | BTC 4, ETH 1 | 1h 3, 1d 2 | as 6 + TrendRSI HGLG11 (13), MXRF11 (13), PETR4 (14), VALE3 (12) |
| 20 | 3 | BTC 3 | 1h 3 | as 10 acima + TrendRSI BTC 1d (16), ETH 1d (16) |
| 30 (= A1) | 3 | BTC 3 | 1h 3 | as 12 acima (restam só as 3 de BTC 1h) |

**Células de regime (de 25 existentes; 13 hoje com piso 5):**

| Piso | Células (piso só no global; célula fica em 5) | Por símbolo | Total aprendizados | Células (piso nos dois) |
|---|---|---|---|---|
| 0 | 13 | BTC 7, ETH 2, PETR4 1, VALE3 1, HGLG11 1, MXRF11 1 | 28 | 25 (total 40) |
| 5 | 13 | idem | 22 | 13 (total 22) |
| 10 | 13 | idem | 22 | 10 (total 19) |
| 15 | 9 | BTC 7, ETH 2 | 14 | 6 (total 11) |
| 20 | 6 | BTC 6 | 9 | 5 (total 8) |
| 30 | 6 | BTC 6 | 9 | 5 (total 8) |

Leituras (todas verificadas no banco; conferem com a seção anterior, exceto
a correção do §4.1.2 item 2):

- **Pisos 5 e 10 são idênticos no global histórico** (não há nenhum n global
  entre 5 e 9). A diferença entre eles está só nas células, se o piso valer
  para as duas: piso 10 tira 3 células (ETH 1d tendência n = 5; HGLG11
  consolidação n = 9; MXRF11 consolidação n = 9). Sem o binomial, não há
  razão para preferir 10 a 5 — e nenhuma razão para aplicar o piso global
  às células além da simetria.
- **Piso 15 é o primeiro que corta TrendRSI 1d** — e com ele some o caso de
  evidência negativa mais nítido da base (PETR4, IC todo negativo, §4.4) e
  some toda a representação de B3/FIIs no registro de aprendizados (sobram
  só cripto: BTC 4 + ETH 1).
- **Pisos 20 e 30 são idênticos no histórico** (não há n global entre 17 e
  71). Piso 30 funde existência com afirmação (A1): o registro passaria a
  conter só combinações que já cumprem o piso de afirmação.
- **Nenhum piso corrige o B5** (§4.2.4).

### 4.3.2 Qualidade dos registros em cada piso

Qualidade medida com os critérios da §4.4 (IC existente? `ci_low` positivo
ou negativo? classificável?). "Classificável" = tem IC (portanto cai em
positiva, negativa ou sem poder) — sem IC, só existe "sem evidência".

**Globais sobreviventes:**

| Piso | Globais | Com IC | ci_low < 0 | ci_low > 0 | Sem IC | Classificáveis (com IC) |
|---|---|---|---|---|---|---|
| 0 | 15 | 6 | 6 | **0** | 9 | 6 |
| 5 | 9 | 6 | 6 | 0 | 3 | 6 |
| 10 | 9 | 6 | 6 | 0 | 3 | 6 |
| 15 | 5 | 5 | 5 | 0 | 0 | 5 |
| 20 | 3 | 3 | 3 | 0 | 0 | 3 |
| 30 | 3 | 3 | 3 | 0 | 0 | 3 |

**Classes (§4.4) dos globais sobreviventes:**

| Piso | Positiva | Negativa | Sem poder | Sem evidência |
|---|---|---|---|---|
| 0 | 0 | 3 (TRSI BTC 1h, V2, TRSI PETR4) | 3 (MACD BTC 1h, TRSI BTC 1d, TRSI ETH 1d) | 9 |
| 5 | 0 | 3 | 3 | 3 (TRSI HGLG11, MXRF11, VALE3) |
| 10 | 0 | 3 | 3 | 3 |
| 15 | 0 | 2 (perde PETR4) | 3 | 0 |
| 20 / 30 | 0 | 2 | 1 (só MACD BTC 1h) | 0 |

**Células:** até U04 existir (bootstrap por célula), nenhuma célula pode ser
positiva nem negativa — todas são "sem evidência (sem IC próprio)" (§4.4.3).
Isso vale nos 13/13 células dos pisos 0–10, nas 9 do piso 15 e nas 6 dos
pisos 20/30. O piso não muda a qualidade das células; só a quantidade.

Leituras:

- **Pisos 5/10 preservam todos os casos classificáveis por IC** (3 negativas
  + 3 sem poder) e descartam só os 6 casos sem IC e sem amostra. É o ponto
  de corte que remove ruído sem remover informação classificável.
- **Piso 15 já descarta evidência negativa real** (PETR4, IC [−5,41%;
  −1,31%], todo negativo) — o único caso da base em que o IC descarta até
  o efeito mínimo com folga e com sinal negativo consistente. Descartar um
  registro de evidência negativa porque a amostra é "pequena" é o erro
  simétrico ao B5: lá, afirmou-se vantagem sem evidência; aqui,
  apagar-se-ia evidência contra por régua de tamanho.
- **Pisos 20/30 descartam também os 2 casos "sem poder" de 1d** (BTC/ETH
  1d), deixando o registro quase só com BTC 1h — e transformam o
  aprendizado num espelho do A1, esvaziando a distinção sem evidência /
  sem poder (ela quase nunca seria exercida).
- **Em nenhum piso existe evidência positiva no histórico.** Zero `ci_low >
  0` no banco. O piso não cria nem destrói casos positivos; ele só decide
  quanto ruído sem IC fica registrado.

## 4.4 As 4 classificações do Atlas — definição operacional, sem o binomial

Mantidas as definições da seção anterior (§3.2 da resposta), que já não usavam o
binomial como perna de nenhuma classe — o que muda aqui é a explicitação
do fundamento de cada perna sem ele, e o registro de dois pontos em aberto
(§4.4.4, §4.4.5). O binomial, se exibido, aparece só como métrica complementar
rotulada — nunca como perna, nunca como desempate.

### 4.4.1 Princípios (inalterados)

1. **Partição exaustiva e sem sobreposição, por precedência fixa.** Toda
   combinação registrada cai em exatamente uma classe.
2. **O IC é o divisor primário.** Sem intervalo de confiança não há como
   distinguir "os dados não mostram vantagem" de "os dados não conseguem
   mostrar nada" — por isso "sem evidência" é definida pela **ausência de
   IC**, não por um p-valor alto.
3. **Ponto estimado nunca classifica sozinho.** Expectância e PF pontuais,
   R1 bruto e binomial são descritivos; nenhuma classe positiva ou negativa
   se apoia neles sem IC.
4. **Falha fechada.** Qualquer perna ausente (`None`, ausente, inválida)
   reprova a classe que depende dela; nunca é convertida em 0 (`or 0` —
   I15) nem tratada como "sem perdas = vantagem" (PF-None).
5. **Confiança (`confidence`) deriva da classe, não do n sozinho.**
   `media`/`alta` só existem para evidência positiva; todas as demais
   classes são `baixa`. Isso elimina por construção o caso "media sem
   evidência" (EVO-1).

### 4.4.2 As 4 classes (escopo global)

**Legenda:** IC 90% do bootstrap = [ci_low, ci_high]; efeito mínimo
δ = 0,2%/trade (A4, pendente DH-F4.5); R1c = R1 corrigido Bonferroni
`min(1, p·2m)`, m = 15, N = 10.000 simulações (ver DV-1: se N=100.000 for
aprovado, a perna usa o novo N); PF finito = número real
(não `None`, não `inf`).

| Classe | Critérios verificáveis (TODOS devem valer) | Rótulo no statement |
|---|---|---|
| **Evidência positiva** | (i) n ≥ 30 (A1); (ii) bootstrap existe e **ci_low > 0**; (iii) **R1c < 0,05**; (iv) expectância > 0; (v) **PF finito e > 1**; (vi) segmento de desenvolvimento ou validação (validação só muda a confiança, §4.4.4). | "evidência positiva de vantagem" + números (n, IC, R1c, PF) |
| **Evidência negativa** | (i) bootstrap existe; (ii) **ci_high < δ (0,2%/trade)** — o IC inteiro descarta até o efeito mínimo; (iii) n ≥ piso de existência. Não exige n ≥ 30: descartar um efeito pequeno é mais barato que afirmar um. | "evidência negativa: IC 90% descarta efeito ≥ 0,2%/trade" + números |
| **Sem poder estatístico** | (i) bootstrap existe; (ii) **ci_low ≤ 0** (não é positiva); (iii) **ci_high ≥ δ** (não descarta o efeito mínimo — a vantagem pode existir e os dados não conseguem vê-la); (iv) n ≥ piso de existência. Inclui discordância entre testes: ci_low > 0 mas R1c ≥ 0,05 ou PF ≤ 1 → **sem poder**, nunca positiva (testes em conflito = inconclusivo). | "sem poder estatístico: IC inclui zero e não descarta efeito ≥ 0,2%/trade" + números |
| **Sem evidência** | (i) **bootstrap ausente** (qualquer motivo — ver motivos abaixo); (ii) n ≥ piso de existência. É a classe do "não foi possível calcular incerteza": expectância/PF/R1 exibidos são descritivos e o statement deve dizer isso. | "sem evidência (IC ausente: <motivo>)" + n e motivo |

**Verificação de não-sobreposição (global, com IC existente):** positiva
exige ci_low > 0; negativa exige ci_high < δ; sem poder exige ci_low ≤ 0
**e** ci_high ≥ δ. Os três casos cobrem todo o espaço de IC existente sem
interseção (ci_low > 0 e ci_high < δ é impossível, pois ci_high ≥ ci_low).
Sem IC, só existe "sem evidência". **Nenhuma das 4 classes ficou sem
critério verificável** — cada uma tem teste mecânico sobre campos já
existentes (`bootstrap_json`, `r1_pvalue`, `metrics_json`, n), sem nenhum
campo novo obrigatório — exceto o ponto da §4.4.5.

**Motivos de IC ausente (a registrar no statement/relatório — I13/I14):**
`poucos_meses (n_months = X, mínimo 12)`; `sem_trades`;
`erro_calculo (<causa>)`; `bootstrap_invalido`. O motivo nunca pode ser
omitido: "IC ausente" sem motivo é o defeito I13 repetido.

**Regras de PF (PF-None, PF-inf):** PF `None` (sem perdas) ou `inf`
**não** satisfaz a perna (v) da positiva — PF indefinido não é PF > 1. Uma
combinação sem perdas e com ci_low > 0 e R1c < 0,05 cai em **sem poder**
com motivo "PF indefinido (sem perdas observadas)", até que U04 (IC para
PF) exista. PF ≤ 1 com ci_low > 0: idem, sem poder por discordância.

**Binomial (métrica complementar, rótulo obrigatório):** nunca é perna de
nenhuma classe (BIN-1: hipótese nula de 50% inadequada). Pode ser exibido
como contexto, rotulado "complementar, não-decisório". R1 e binomial **não
são calculados nem armazenados como avaliação** para n < piso de existência
(ou, se armazenados, marcados explicitamente como não-decisórios — a
implementação escolhe um dos dois; o teste fixa um, nunca ambos — cf.
critério do plano §3.1).

### 4.4.3 Escopo de regime (células)

**Até U04 existir (bootstrap por célula), nenhuma célula pode ser positiva
nem negativa.** Células herdam o IC global hoje (SEL-MIX) — e IC herdado
**não conta** para classificar a célula. Regra transitória, explícita:

- Toda célula registrada é **"sem evidência (sem IC próprio)"**, qualquer
  que seja sua expectância/PF — o statement da célula é descritivo (n,
  expectância, PF) e carrega o rótulo.
- Após U04 (bootstrap por célula + IC de PF): aplicam-se as mesmas 4
  classes com números **da célula** (n_célula, IC_célula, PF_célula). A
  perna R1 **não se aplica por célula** (o R1 é um teste global por
  construção — entradas aleatórias sobre a série inteira); a positiva por
  célula exige as demais pernas (n_célula ≥ 30, ci_low_célula > 0,
  expectância > 0, PF finito > 1) e o statement declara "R1: n/a por
  célula". Se Atlas/Kaua quiserem um teste de entradas aleatórias por
  célula, isso é trabalho novo pré-registrado, não parte desta seção.

### 4.4.4 Confiança (`confidence`) — resolve a confusão atual

| Classe | Confiança |
|---|---|
| Evidência positiva, com avaliação em segmento `validacao` e ci_low > 0 | `alta` (regra atual mantida) |
| Evidência positiva, sem validação | `media` |
| Evidência negativa, sem poder estatístico, sem evidência | **`baixa` — sempre** |

Consequência: desaparece o "media sem evidência" (6 casos hoje) e a
evolução (EVO-1) deixa de ter candidatos sem fundamento — ela só vê
`media`/`alta`, que passam a existir só com evidência positiva. Uma
evidência negativa forte (IC todo negativo, n grande) continua `baixa` em
confiança: confiança aqui mede "força para propor investigação de
vantagem", não "certeza da conclusão" — a certeza da negativa vive na
classe e nos números, não no enum. Se Atlas/Kaua quiserem um enum separado
para força da negativa, é decisão nova (§4.8).

### 4.4.5 Ponto de implementação a decidir: onde vive a classe

Verificado em `core/contracts.py:418-424`: `LearningRecord` tem só
`learning_id`, `title`, `statement`, `evidence_refs`, `confidence`,
`created_at` — **não existe campo de classe**. Hoje a única leitura
mecânica de um aprendizado é por substring no statement (como
`_has_positive_evidence` faz em `engine.py`). Se a classe viver só no
texto do statement, ela é frágil exatamente como o veredicto B5 era: um
consumidor futuro que ler o statement sem parsear o rótulo reintroduz o
modo de falha. Duas vias, a escolher na implementação (não aqui):

- **(i)** campo novo `evidence_class` no contrato (mudança de contrato +
  migração — o mesmo tipo de decisão do §10.2 A10/I14);
- **(ii)** classe só no statement, com formato canônico fixo e teste de
  regressão que falha se o formato mudar.

RECOMENDAÇÃO (não decisão): via (i) — a classificação é o dado que o
Atlas exigiu que o sistema distinguisse; dado que decide comportamento de
consumidores merece campo, não substring. Mas a via (i) é mudança de
contrato e precisa de decisão humana antes da fase C (ver §7, item 11).

### 4.4.6 Reclassificação do histórico (veredicto corrigido, piso 0)

| Combinação global | Classe corrigida |
|---|---|
| trend_rsi BTC 1h (379) | evidência negativa (IC [−0,36%; +0,03%], ci_high < 0,2%) |
| trend_rsi_breakout v2 BTC 1h (224) | evidência negativa (IC [−0,48%; +0,03%]) |
| macd BTC 1h (72) | sem poder estatístico (IC inclui 0; ci_high 2,14% ≥ 0,2%) |
| trend_rsi BTC 1d (16) | sem poder estatístico (IC [−1,71%; +14,91%]) |
| trend_rsi ETH 1d (16) | sem poder estatístico (IC [−4,55%; +14,32%]) |
| trend_rsi PETR4 1d (14) | evidência negativa (IC [−5,41%; −1,31%], todo negativo) |
| demais 9 (sem IC) | sem evidência (motivo: poucos_meses) |
| **Positiva** | **0 de 15** |

Os 14 aprendizados "com evidência" do B5 viram: **3 sem poder + 11 sem
evidência, 0 positiva** (os 5 de regime são sem evidência por falta de IC
próprio, §4.4.3). Os 6 "media sem evidência" viram: 2 negativas (globais TRSI
BTC 1h e V2) + 4 sem evidência (células). Nada disso reescreve o banco: a
reclassificação histórica é feita pela **errata B5** (append-only), não por
edição — esta tabela é o conteúdo a erratar, não a errata em si.

## 4.5 U06 e A4 — o poder estatístico real e por que o piso não resolve nada

### 4.5.1 Poder para o efeito mínimo (A4 = 0,2%/trade), sem binomial

Cálculo a partir dos retornos reais dos trades (aproximação normal, teste
unilateral α = 0,05, efeito mínimo δ = 0,2%/trade — o piso A4). O poder é
`1 − Φ(z₀,₉₅ − δ√n/σ)`, com σ = desvio-padrão dos retornos por trade da
combinação. Reproduz exatamente a tabela da seção anterior (§2.2 da resposta),
agora com todas as 15 combinações:

| Combinação | n | σ/trade | Poder p/ δ = 0,2% | n p/ poder 80% | Efeito detectável c/ n = 30 |
|---|---|---|---|---|---|
| trend_rsi BTC 1h | 379 | 2,42% | 0,49 | 903 | 1,10%/trade |
| trend_rsi_breakout BTC 1h | 224 | 2,32% | 0,36 | 833 | 1,05%/trade |
| macd BTC 1h | 72 | 6,37% | 0,08 | 6.267 | 2,89%/trade |
| trend_rsi PETR4 1d | 14 | 4,91% | 0,07 | 3.733 | 2,23%/trade |
| trend_rsi HGLG11 1d | 13 | 3,14% | 0,08 | 1.520 | 1,42%/trade |
| trend_rsi MXRF11 1d | 13 | 2,83% | 0,08 | 1.241 | 1,29%/trade |
| trend_rsi VALE3 1d | 12 | 9,50% | 0,06 | 13.944 | 4,31%/trade |
| trend_rsi BTC 1d | 16 | 20,43% | 0,05 | 64.510 | 9,27%/trade |
| trend_rsi ETH 1d | 16 | 23,03% | 0,05 | 81.988 | 10,46%/trade |
| macd BTC 1d | 4 | 28,04% | 0,05 | 121.514 | 12,73%/trade |
| macd ETH 1d | 4 | 22,01% | 0,05 | 74.902 | 9,99%/trade |
| macd VALE3 1d | 4 | 21,84% | 0,05 | 73.719 | 9,91%/trade |
| macd HGLG11 1d | 4 | 2,74% | 0,07 | 1.164 | 1,25%/trade |
| macd PETR4 1d | 2 | 9,21% | 0,05 | 13.106 | 4,18%/trade |
| macd MXRF11 1d | 2 | 12,74% | 0,05 | 25.087 | 5,78%/trade |

### 4.5.2 O problema é σ, não n — demonstrado em uma linha

Para poder 80% com n = 30 e δ = 0,2%/trade, o σ máximo suportado é:

> σ_máx = δ·√30 / (z₀,₉₅ + z₀,₈₀) = 0,2% × 5,48 / 2,49 ≈ **0,44%/trade**.

O **menor** σ da base é 2,32%/trade (V2 BTC 1h) — **5,3× acima** do máximo.
Nenhuma série histórica, em nenhum timeframe, chega perto do σ que
tornaria n = 30 suficiente para o efeito mínimo. O piso é higiene de
registro, não poder: **nenhum piso na faixa 0–30 move o poder de forma
relevante**, porque o poder é dominado por σ/√n e σ é da ordem de 2–28%.

Tradução em tempo: as séries 1d geram ~1 trade/mês (verificado: 1,00–1,18
trades/mês nas 12 combinações 1d). Chegar a 30 trades leva ~26–30 meses
de operação da estratégia; chegar aos n de poder 80% para δ = 0,2% levaria
dezenas a milhares de anos nas 1d de cripto (64.510 trades a ~1/mês) e ~5
anos na melhor série (903 trades a ~15/mês, BTC 1h TrendRSI). **A classe
"sem poder estatístico" será a classe modal por anos — e isso é honesto.**
Um sistema que promete distinguir vantagem com δ = 0,2% e σ de 2–28% está
prometendo o que a aritmética não entrega.

### 4.5.3 A alavanca é o A4, não o piso

Poder por efeito mínimo δ (mesma fórmula, mesmos σ e n reais):

| Combinação | δ = 0,2% | δ = 0,5% | δ = 1% | δ = 2% | n p/ poder 80% com δ = 1% |
|---|---|---|---|---|---|
| trend_rsi BTC 1h (379) | 0,49 | 0,99 | 1,00 | 1,00 | 36 |
| trend_rsi_breakout BTC 1h (224) | 0,36 | 0,94 | 1,00 | 1,00 | 33 |
| macd BTC 1h (72) | 0,08 | 0,16 | 0,38 | 0,85 | 251 |
| trend_rsi PETR4 1d (14) | 0,07 | 0,10 | 0,19 | 0,45 | 149 |
| trend_rsi HGLG11 1d (13) | 0,08 | 0,14 | 0,31 | 0,74 | 61 |
| trend_rsi MXRF11 1d (13) | 0,08 | 0,16 | 0,36 | 0,82 | 50 |
| trend_rsi BTC 1d (16) | 0,05 | 0,06 | 0,07 | 0,11 | 2.581 |
| trend_rsi ETH 1d (16) | 0,05 | 0,06 | 0,07 | 0,10 | 3.279 |
| macd BTC 1d (4) | 0,05 | 0,05 | 0,06 | 0,07 | 4.861 |

Se Atlas/Kaua acharem a classe "sem poder" modal inaceitável, a alavanca é
o efeito mínimo A4 (0,2%/trade, DH-F4.5 pendente), **não** o piso. Elevar
δ para 1%/trade tornaria as séries 1h TrendRSI classificáveis com a amostra
atual (poder ~1,00) e os FIIs 1d alcançáveis (n de 50–61 para poder 80%) —
mas **não** resolveria as 1d de cripto (σ 20–28%: poder 0,07 com δ = 1%,
n de 2.581–4.861 para poder 80%). E elevar δ tem custo metodológico: δ é
o piso de materialidade econômica (A4: custo de ida-e-volta ~0,3%); subir δ
é declarar que efeitos menores que o novo piso "não contam", mesmo que
existam. É decisão humana (DH-F4.5), não desta seção. **O piso SAMP-1 não
deve ser usado como substituto disfarçado dessa decisão.**

### 4.5.4 Relação SAMP-1 × U06 (sequenciamento, X2)

A decisão 10 do Atlas criou a inversão de dependência registrada na §5.10
da resposta: U06 é fase E (descritivo) e SAMP-1 é fase C, mas SAMP-1
precisa de U06 para distinguir "sem evidência" de "sem poder". Esta refação
resolve o conteúdo dessa dependência sem esperar a fase E: o cálculo de
poder acima **é** o conteúdo de U06 para as 15 combinações históricas
(poder dado n, σ e δ; n necessário para poder 80%), com suposições
declaradas (aproximação normal, teste unilateral α = 0,05, δ = A4). O que
falta para U06 como entrega é a implementação do cálculo como rotina do
sistema (não desta seção) e a decisão sobre A4 — sem A4, o cálculo muda
junto, como o plano já prevê. O sequenciamento restante é só formal:
a fase C pode usar este cálculo como insumo documentado, sem aguardar a
implementação de U06.

## 4.6 Poder U06/A4 — resumo executivo

- Poder para δ = 0,2%/trade: 0,05–0,08 em 13 das 15 combinações; 0,36 e
  0,49 nas duas melhores (BTC 1h). Nenhuma combinação tem poder ≥ 0,80.
- n necessário para poder 80% com δ = 0,2%: 833–121.514 trades — inalcançável
  em qualquer horizonte prático, exceto BTC 1h TrendRSI (~5 anos a ~15
  trades/mês).
- O σ mínimo da base (2,32%) é 5,3× o σ máximo (0,44%) que tornaria n = 30
  suficiente para δ = 0,2%. **O problema é σ, não n.**
- A4 é coerente com A6 (verificação independente da auditoria, §6): custo
  ida-volta cripto 0,30% (0,1% + 5 bps por lado); B3 forward 0,30% (0,05% +
  10 bps por lado). Expectância líquida de 0,2% sobrevive ao estresse A6
  (×1,5 = +0,15 pp de custo) com margem de 0,05 pp. A arbitrariedade
  restante é só a escolha de 0,05 pp de margem, que não está justificada em
  nenhum documento.

## 4.7 RECOMENDAÇÃO — piso 5 (RECOMENDAÇÃO, não decisão)

> **RECOMENDAÇÃO (não decisão): piso mínimo de existência de 5 trades em
> `learn()`, igual ao piso de regime já existente (`_MIN_TRADES_REGIME_LEARNING
> = 5`), valendo para o global; o piso de célula permanece 5. Sem global
> registrado, não há célula.** A decisão final do valor — e de quem decide —
> pertence a Kaua/Atlas (§4.8). Esta seção justifica a recomendação; não a
> congela.

### 4.7.1 Por que 5 — e por que não 10 (a diferença em relação à recomendação anterior)

A recomendação anterior era **piso 10**, fundada exclusivamente na
granularidade do binomial sob correção de família. Essa fundação foi
descartada por proibição expressa de Kauã. Sem ela, o 10 não tem nenhum
outro fundamento: nos dados históricos ele é indistinguível do 5 no global
e só se diferencia nas células por cortar 3 delas — sem razão estatística.
**Manter o 10 seria congelar exatamente o número arbitrário que a decisão
10 do Atlas proíbe congelar.**

O 5 tem um fundamento que o 10 não tem — e não é estatístico, é de
**coerência**: 5 já é um limiar que o sistema endossa, em código, como o
mínimo para que uma célula de regime exista como registro. Alinhar o
global a ele:

- **elimina a inversão** (regime 5 > global 0) com a menor mudança possível
  e **sem inventar nenhum número novo** — o sistema passa a ter um único
  piso de existência (5), em vez de dois pisos incoerentes (0 e 5) ou de
  um terceiro número novo (10);
- **descarta exatamente os 6 casos estruturalmente vazios** (§4.2.3: n = 2–4,
  2–4 meses < 12, PF dominado por um único trade) e **preserva todos os 6
  casos classificáveis por IC** (3 negativas + 3 sem poder) e os 3 casos 1d
  sem IC mas com n ≥ 12;
- deixa o trabalho evidenciário para a **classificação** (§4.4), não para o
  piso: o piso só remove registros que nem sequer podem ser classificados
  além de "sem evidência"; a distinção sem evidência / sem poder /
  negativa / positiva é feita pelo IC, não pelo n.

Em uma frase: **o piso 5 não promete significância nem poder — promete só
coerência com um limiar que o sistema já usa; o significado estatístico
fica com a classificação.**

### 4.7.2 O que o piso 5 preserva e descarta

- **Preserva 9/15 globais e 13/13 células atuais** (22 aprendizados, contra
  28 hoje): todos os casos com IC classificável e os 3 casos 1d sem IC mas
  com n ≥ 12 (TrendRSI HGLG11, MXRF11, VALE3).
- **Descarta 6/15 globais, todos MACD 1d (n = 2–4)**, e nenhuma célula.
  Os 6 descartados são exatamente os casos em que o bootstrap é
  estruturalmente impossível (2–4 meses < 12) e em que PF/expectância são
  a história de 1 trade (§4.2.3).
- **Nada é apagado.** Avaliações, trades e contextos dos 6 descartados
  permanecem no banco; eles apenas não geram aprendizado — e reaparecem
  como aprendizado assim que a combinação acumular 5 trades (o que, a
  ~1 trade/mês nas 1d, leva 1–3 meses de operação da estratégia).
- **Efeito no motor/evolução: nenhum caso muda de destino.** Após a
  correção B5 + confiança derivada da classe, os 6 descartados já seriam
  `baixa` + "sem evidência" e jamais alimentariam motor ou evolução. O
  piso 5 remove registros que já seriam inertes downstream — o que ele
  remove é a superfície de misleitura humana, não insumo de hipótese.

### 4.7.3 Alternativas — e as consequências de cada uma

#### (a) Piso 0 com classificação carregando o significado

- **O que é gravado:** tudo — 15 globais + 13 células = 28 aprendizados,
  cada um com sua classe no statement (e `confidence` derivada da classe).
- **O que é descartado:** nada.
- **O que muda no motor/evolução:** nada estrutural — após B5, os 6 casos
  n = 2–4 seriam `baixa` + "sem evidência" e não gerariam hipótese nem
  proposta. A classificação, sozinha, já neutraliza o dano downstream.
- **Risco:** o modo de falha B5 sobrevive como **risco de leitura humana
  e de consumidor futuro**: o statement "macd MXRF11 1d: 2 trades,
  expectância 4,80%, PF 3,15 — sem evidência (IC ausente: poucos_meses)"
  continua exibindo PF 3,15 com destaque; qualquer consumidor que leia
  números sem parsear o rótulo (ou qualquer leitor humano apressado)
  reintroduz a misleitura que o B5 demonstrou. A defesa passa a depender
  integralmente da disciplina de leitura do rótulo — e a §4.4.5 mostra que
  o rótulo hoje nem tem campo próprio. É a alternativa mais fiel à
  decisão 10 ("não congelar número arbitrário" — aqui, número nenhum),
  mas transfere toda a segurança para a classificação. **Viável se, e
  somente se, a classe ganhar campo próprio (§4.4.5, via (i)) e o teste de
  regressão travar o formato do statement.**
- **Quando preferir:** se Kauã/Atlas decidirem que nenhum registro deve
  ser suprimido por régua de tamanho — que a memória deve registrar tudo
  o que foi avaliado, e o julgamento vive só no rótulo.

#### (b) Piso único — 5 (RECOMENDAÇÃO, §4.7.1)

- **O que é gravado:** 9 globais + 13 células = 22 aprendizados.
- **O que é descartado:** 6 globais MACD 1d (n = 2–4); nenhuma célula.
- **O que muda no motor/evolução:** nada nos destinos (os 6 já seriam
  inertes após B5); muda a contagem de aprendizados (28 → 22) e some a
  superfície de misleitura dos 6 casos.
- **Risco:** baixo. O único risco é o de **falso conforto**: o piso 5 pode
  ser lido como "5 trades bastam para alguma coisa" — não bastam para
  nada estatístico (poder a δ = 0,2% com n = 5 e σ = 2,32% é 0,06; com
  σ = 20% é 0,05). Mitigação: o statement do registro com n = 5–9 deve
  carregar a classe "sem evidência" ou "sem poder" como qualquer outro —
  o piso não confere status. E o 5 herda a arbitrariedade de origem do
  piso de regime (não há derivação estatística para o 5 na documentação
  da Fase 3); o que ele tem é **precedente interno**, não fundamento
  estatístico — e isso deve constar do registro da decisão, sem enfeite.

#### (c) Piso por série/timeframe

- **Forma:** pisos diferentes por timeframe (ex.: 1h: 30, 1d: 5) ou por
  símbolo, sob o argumento de que séries 1d geram menos trades.
- **O que é gravado/descartado:** depende dos valores; qualquer
  combinação que preserve os 6 casos IC-classificáveis e descarte os 6
  vazios reproduz o piso 5 no histórico — com mais números congelados.
- **O que muda no motor/evolução:** nada além do piso único, mas o código
  ganha uma tabela de pisos por série/timeframe a manter.
- **Risco:** alto em complexidade, nulo em benefício. A diferença real
  entre séries é **σ e taxa de geração de trades**, não validade de
  registro: um registro de 5 trades 1d não é mais nem menos válido que
  um de 5 trades 1h — os dois são "sem evidência" ou "sem poder" pela
  mesma régua de IC. A taxa de geração (~1 trade/mês nas 1d vs ~15/mês
  em BTC 1h) já é capturada pelo portão temporal A2 (12 meses) e pelo
  cálculo de poder U06, que são os instrumentos certos para ela. Um piso
  por série seria **seis números arbitrários no lugar de um** — o oposto
  do que a decisão 10 pede. **Não recomendado.**
- **Variante honesta dentro de (c): piso em meses, não em trades.**
  Existência exigindo `n_months ≥ 12` (o portão A2) em vez de n ≥ 5.
  No histórico, descartaria 9 globais (todos os sem IC) em vez de 6 —
  incluindo os 3 TrendRSI 1d com 11 meses, a um mês do IC. Funde
  existência com o portão do bootstrap e elimina a classe "sem evidência
  (poucos_meses)" por construção. É coerente, mas mais destrutivo que o
  piso 5 e responde a outra pergunta ("só registro o que tem IC") — que
  é a pergunta do A2, não a do SAMP-1. Registrado como variante, não
  recomendado.

#### (d) Piso 15 ou 30

- **Piso 15:** 5 globais + 9 células = 14 aprendizados. Descarta, além
  dos 6 MACD 1d, 4 TrendRSI 1d (n = 12–14) — incluindo **PETR4, o único
  caso de evidência negativa nítida fora de BTC 1h** (IC todo negativo),
  e zera B3/FIIs no registro. O motor/evolução não mudam (nenhum dos
  descartados alimentaria proposta), mas o sistema **perde evidência
  contra registrada** por régua de tamanho — o erro simétrico ao B5.
- **Piso 30 (= A1):** 3 globais + 6 células = 9 aprendizados. Funde
  existência com afirmação: o registro passa a conter só o que já cumpre
  o piso de afirmação, a distinção sem evidência / sem poder quase nunca
  é exercida (restam 2 negativas + 1 sem poder), e o aprendizado deixa
  de ser memória do que foi avaliado para ser espelho do A1. O plano
  §3.1 já marcava: A1 = 30 é para afirmação; o piso de existência é
  outro ponto — fundi-los é decidir, sem dizê-lo, que só existe o que
  pode ser afirmado.
- **Risco comum:** ambos os pisos altos transformam ausência de registro
  em ausência de informação — quem consultar os aprendizados não verá
  que PETR4 1d foi avaliado e reprovado pelo IC, nem que as 1d existem.
  A informação sobrevive em `evaluations`/`trades`, mas some da camada
  de memória que motor, evolução e humanos leem.

### 4.7.4 Resumo comparativo

| Alternativa | Globais | Células | Total | Casos IC preservados (de 6) | Evidência negativa preservada (de 3) | Nºs novos congelados |
|---|---|---|---|---|---|---|
| (a) piso 0 + classificação | 15 | 13 | 28 | 6 | 3 | 0 |
| **(b) piso 5 (RECOMENDADO)** | **9** | **13** | **22** | **6** | **3** | **0** (reusa o 5 existente) |
| (c) piso por série/TF | varia | varia | varia | 6 (se calibrado p/ isso) | 3 (se calibrado p/ isso) | 2–6 |
| (d) piso 15 | 5 | 9 | 14 | 5 | 2 (perde PETR4) | 1 |
| (d) piso 30 | 3 | 6 | 9 | 3 | 2 | 0 (reusa A1) |

A diferença entre (a) e (b) é só os 6 registros vazios: (a) confia
integralmente no rótulo; (b) remove a matéria-prima da misleitura. A
diferença entre (b) e (d) é informação classificável descartada: (b)
descarta zero; (d) descarta evidência negativa real.

## 4.8 O que falta decidir, e quem decide

Nenhuma decisão humana é tomada neste rascunho. Falta decidir:

| # | O que falta decidir | Quem decide | Onde / quando |
|---|---|---|---|
| 1 | **Valor final do piso de existência** (recomendação: 5; alternativas: 0, 15, 30, por série) e **escopo** (só global, com células gated pelo global — recomendado — ou também nas células) | Kauã (autoridade final), com parecer do Atlas | DH-C.1 (§4 do plano) / §10.2 A1, antes da fase C |
| 2 | **Efeito mínimo A4** (0,2%/trade proposto) — dele dependem a classe "evidência negativa" (ci_high < δ), a classe "sem poder" (ci_high ≥ δ) e todo o cálculo de poder U06 (§4.5.3) | Kauã, com parecer do Atlas | DH-F4.5 (critérios A1–A12), antes do congelamento |
| 3 | **Onde vive a classe** (§4.4.5): campo novo no contrato `LearningRecord` (mudança de contrato) ou só formato canônico no statement | Kauã/Atlas (mudança de contrato) | Antes da fase C; se for campo novo, seguir o rito de mudança de contrato |
| 4 | **A perna de n da classe negativa** (§4.4.2): manter sem exigir n ≥ 30 (recomendado aqui — descartar efeito pequeno é mais barato que afirmar um) ou alinhar ao R1 do forward (ci_high < 0, n ≥ 30, n_months ≥ 12)? Se alinhar, PETR4 (n = 14) deixa de ser "negativa" e vira "sem poder" — a tabela da §4.4.6 muda | Kauã/Atlas | Antes da fase C, junto com a decisão 1 |
| 5 | **Enum separado para força da negativa** (§4.4.4) ou manter `baixa` para todas as classes não-positivas | Kauã/Atlas — decisão nova, não obrigatória | Quando (e se) quiserem; não bloqueia a fase C |
| 6 | **Teste de entradas aleatórias por célula** (§4.4.3) — se um dia quiserem R1 por célula; hoje a perna R1 é "n/a por célula" | Kauã/Atlas — trabalho novo pré-registrado, não parte desta seção | Fora desta rodada |
| 7 | **Sequenciamento SAMP-1 × U06 (X2):** confirmar que a fase C pode usar o cálculo de poder desta seção como insumo documentado, sem aguardar a implementação de U06 na fase E | Atlas (auditoria) + Kauã | Antes da fase C |

**Dependências que esta seção não resolve:** B5 (correção do veredicto —
o piso não a substitui); U04 (bootstrap por célula — sem ele, nenhuma
célula sai de "sem evidência"); FAM-1/m = 15 e N do R1 (premissas
herdadas; se mudarem, a perna R1c da classe positiva muda junto).

**Apêndice de verificação (SAMP-1):** banco `storage/memory/orion_memory.sqlite`,
aberto `mode=ro`; nenhuma escrita; nenhum commit; holdout não aberto.
Contagens: 15 avaliações, 779 trades, 28 aprendizados (15 globais + 13
de regime), 25 células com ≥ 1 trade (soma dos n = 779). Poder: aproximação
normal, teste unilateral α = 0,05, δ = 0,2%/trade, σ = desvio-padrão amostral
dos `return_net` por combinação. Reproduz a tabela da seção anterior (§2.2
da resposta) em todos os 6 valores comparáveis (n p/ poder 80%: 903, 833,
6.267, 3.733, 64.510, 121.514). Dominância do maior trade: PnL =
`exit_capital − entry_capital` por trade. Taxa de trades: trades/mês a partir
de `entry_time` (mês civil).

---

# 5. Solução recomendada para I14

> **Problema (plano §3.1 I14):** o monitor e os relatórios não explicam os
> `null`s de bootstrap (`bootstrap_json` NULL em 9 das 15 avaliações). O
> plano propõe como solução preferida ler `evaluations` direto; a decisão 11
> do Atlas pede preservar o contrato e investigar uma solução "sem leitura
> direta fora da arquitetura". Este é o **conflito real parcial** registrado
> na resposta à §15 (§5.11, §6 item 11). Status: RASCUNHO — investigação de
> auditoria e preparação. Nenhuma implementação, nenhum commit, nenhuma
> escrita no banco real, nenhum acesso ao holdout. HEAD `104bc33`.

## 5.1 Veredito em uma frase

**Recomendação: acessor mediado em `learning/adapters.py` —
`bootstrap_status(memory, evaluation_id)` —** porque ele entrega ao monitor a
explicação dos nulls sem tocar no contrato congelado, sem migração, sem tabela
nova, e atende à intenção do Atlas (um único ponto de mediação para o esquema de
`evaluations`) ao custo de uma função pura de leitura.

## 5.2 Fatos estabelecidos (verificados no código, HEAD 104bc33)

### 5.2.1 O monitor JÁ lê `evaluations` direto — a dependência que o plano propõe já existe

- `learning/monitor.py:100-101` (`snapshot_performance`): `memory.fetch_all("evaluations")`
  + `_matching(...)` para escolher a avaliação mais recente da combinação.
- `learning/monitor.py:111-115`: o `calmar` do snapshot vem de
  `metrics_json` da avaliação — o monitor já depende do esquema JSON de
  `evaluations` (não só das colunas escalares).
- O que falta ao monitor não é acesso a `evaluations`: é **a seção de bootstrap
  no relatório** (`write_monitoring_report`, `monitor.py:247-303`) e um campo
  onde carregar o dado. O `bootstrap_json` é lido em `snapshot_performance`
  apenas se alguém o pedir — hoje ninguém pede, porque `PerformanceSnapshot`
  (`core/contracts.py:605-619`, C14) não tem onde guardá-lo.

### 5.2.2 O monitor não é o único consumidor direto de `evaluations` — são três

| Consumidor | Leitura de `evaluations` | Lê `bootstrap_json`? |
|---|---|---|
| `learning/engine.py:238,375` (`learn`, `_global_confidence`) | `fetch_all("evaluations")` | Sim (`_bootstrap_ci_low`, `:176-180`) |
| `learning/selector.py:54` (`_latest_evaluations`, `evidence_table`) | `fetch_all("evaluations")` | Sim (`:148-179`, `bootstrap_ci_low/high`) |
| `learning/monitor.py:100-101` (`snapshot_performance`) | `fetch_all("evaluations")` | Não (é o gap do I14) |

Conclusão: "o monitor ler `evaluations`" **não cria uma dependência nova** —
cria, no máximo, a dependência de **uma coluna a mais** (`bootstrap_json`) da
mesma tabela que o monitor já lê, com o mesmo mecanismo (`fetch_all`) usado por
motor e seletor. Qualquer leitura da decisão 11 como "o monitor nunca pode ler
`evaluations`" condenaria também `engine.py`, `selector.py` e o próprio
`snapshot_performance` — ou seja, exigiria um refactor da camada `learning/`
inteira, não uma solução para o I14.

### 5.2.3 O motivo da ausência NÃO está persistido nos NULLs históricos (I13)

- `learning/lab.py:391-397`: quando há trades, o lab chama `bootstrap_eval`;
  `bootstrap_json` fica `NULL` quando `bootstrap_eval` devolve `None`.
- `learning/adapters.py:194-219` (`bootstrap_eval`): engole **qualquer**
  `ValueError` em `None` — 4 causas indistinguíveis (`<12 meses`; listas com
  tamanhos diferentes; `ci` inválido; sem trades). O motivo nunca é registrado.
- Consequência: para os 9 NULLs históricos, o motivo só pode ser **recomposto**
  a partir de `trades.entry_time` (meses distintos por combinação), como fez a
  resposta à §15 §4.11 — todos os 9 são `poucos_meses` (n = 2–11). O vínculo
  trade↔avaliação existe: `lab.py:447` grava os trades com o mesmo
  `experiment_id` da avaliação (`:439-462`), e `evaluations.experiment_id`
  referencia `experiments`. Para NULLs **futuros**, o motivo correto deve vir
  do `BootstrapOutcome` da correção B5 (Fase 4 §4.1.3) — registrado no momento
  do cálculo, nunca recomposto.
- Limite honesto: se um NULL histórico tivesse ≥ 12 meses de trades, a causa
  (bug vs. `ci` inválido) seria **irrecuperável** — o motivo teria de ser
  `motivo_nao_registrado (I13)`. Nos 9 casos reais isso não ocorre.

### 5.2.4 O mecanismo exato pelo qual mudar o contrato quebra a integridade

- `core/memory.py:868-946` (`_append`): o `record_hash` é o SHA-256 do JSON
  canônico de **todos os campos do dict** passado (negócio + envelope `seq`,
  `prev_hash`, `created_at`).
- `core/memory.py:1590-1615` (`_check_chain`): faz `SELECT *`, retira só
  `record_hash` e **re-hasheia todas as colunas restantes**. Qualquer coluna
  nova (`ALTER TABLE ... ADD COLUMN`) aparece como `NULL` nas linhas antigas,
  o hash recomposto difere do armazenado (que foi calculado sem essa chave) e
  **todas as linhas antigas falham** — `verify_integrity` vira `falha` e a
  memória entra em somente-leitura (`memory.py:1694-1760`, §3.6). É o mesmo
  mecanismo do caso `approvals` da Fase 2.
- Trava adicional: `tests/test_core_memory.py:101` fixa `EXPECTED_COLUMNS`
  (`memory.py:465-530`) — qualquer coluna nova exige atualizar o mapa e o
  teste (mudança legítima, mas é mais um ponto de toque).
- `performance` tem hoje 15 snapshots. Campos novos só existiriam nos
  snapshots **futuros**; os 15 existentes continuariam sem bootstrap.

### 5.2.5 O que o relatório precisa, exatamente

Por combinação (estratégia, versão, símbolo, timeframe), a partir da avaliação
mais recente (mesma regra de `_matching` já usada em `snapshot_performance`):

- bootstrap presente → `IC 90%: [ci_low, ci_high], n_months, n_resamples`;
- bootstrap ausente → `IC: ausente (motivo, n_months)` com motivo do vocabulário
  fechado de B5/resposta à §15 §4.11: `poucos_meses` / `sem_trades` /
  `erro_calculo (<causa>)` / `bootstrap_invalido` — mais `motivo_nao_registrado`
  para o caso irrecuperável (§5.2.3).
- O teste de aceitação já está fixado pelo plano (§3.1 I14):
  `test_relatorio_monitoramento_explica_bootstrap_null` — `grep -ci bootstrap`
  no relatório gerado > 0; nenhuma combinação com IC ausente sem a linha de
  motivo. A resposta à §15 §5.11 registra que esse teste **não muda de comportamento
  observável** — muda apenas o caminho de leitura. Qualquer solução abaixo tem
  de passar nele sem alterá-lo.

## 5.3 Opção (a) — Leitura direta de `evaluations` pelo monitor/relatórios (preferida do plano)

**Desenho:** em `write_monitoring_report`, para cada combinação, reutilizar a
avaliação mais recente já localizada por `snapshot_performance` (ou refazer o
`_matching` sobre `fetch_all("evaluations")`) e ler `bootstrap_json`
(+ recompor `n_months` a partir de `trades` quando `NULL`, via
`experiment_id`).

**Dependência criada:** nenhuma dependência *nova de espécie* — o monitor já
depende de `evaluations` (colunas `n_trades`, `total_return`, `profit_factor`,
`expectancy`, `max_drawdown`, `metrics_json`, `created_at`) e do formato JSON
de `metrics_json`. O acréscimo é: coluna `bootstrap_json` + esquema do dict
de `_bootstrap_dict` (`memory.py:1000-1010`: `observed_expectancy`, `ci_low`,
`ci_high`, `ci`, `n_months`, `n_resamples`, `seed`) + colunas de `trades`
(`entry_time`, `experiment_id`) para recompor o motivo. Ou seja: o conhecimento
do esquema de `evaluations`/`trades` passa a viver em **três** consumidores
(motor, seletor, monitor) em vez de dois — dispersão, não criação.

**Por que o Atlas a rejeitou:** a decisão 11 lê a leitura direta como desvio
da arquitetura — a interface desenhada entre análise e monitor é o contrato
`PerformanceSnapshot` (C14); o monitor contorná-lo para ler a tabela-fonte é
"leitura fora da arquitetura", mesmo que a tabela seja lida por outros módulos
da mesma camada.

**A rejeição é tecnicamente procedente? Parcialmente — procedente na intenção,
não na premissa.**

- **Procedente na intenção:** o princípio é correto — o esquema de uma tabela
  não deve ser conhecido em N pontos de leitura espalhados; cada novo
  consumidor direto aumenta o custo de qualquer mudança futura em
  `evaluations` e enfraquece o contrato como interface. A preferência por um
  ponto único de mediação é boa arquitetura.
- **Não procedente na premissa de que a dependência seria nova:** ela já
  existe (§5.2.1–5.2.2), inclusive no próprio monitor, e o monitor já extrai
  `calmar` de `metrics_json`. Rejeitar (a) como se ela *introduzisse* a
  dependência monitor→`evaluations` é factualmente incorreto; o que (a)
  introduz é só mais uma coluna da mesma tabela no mesmo consumidor.
- **Não procedente como veto absoluto:** se "sem leitura direta" significasse
  "nenhum código fora de `core/memory` toca em `evaluations`", o motor e o
  seletor teriam de ser reescritos — escopo muito maior que o I14 e sem
  relação com o problema (explicar nulls no relatório). A leitura razoável da
  decisão é a da resposta à §15 §5.11: *mediar* a leitura, não *proibir* o dado.

**Veredito sobre (a):** tecnicamente viável e a mais barata; fica como
**fallback, só com aprovação explícita** (resposta à §15 §5.11) — não como solução
primeira, porque não atende à intenção do Atlas.

## 5.4 Opção (b) — Novos campos em `PerformanceSnapshot` + migração

**Desenho:** acrescentar ao C14 (ex.: `bootstrap_ci_low`, `bootstrap_ci_high`,
`bootstrap_n_months`, `bootstrap_status: str | None`) e as colunas
correspondentes em `performance` (ou uma coluna `bootstrap_json TEXT` análoga
à de `evaluations`), preenchidas por `snapshot_performance` a partir da
avaliação mais recente.

**Custo real da migração (mapeado):**

1. **Contrato:** mudar um dataclass congelado C1–C15 exige justificativa e
   documentação (regra da Fase 1; plano §6 fase C proíbe explicitamente
   "qualquer mudança no contrato `PerformanceSnapshot`"). Campo com default
   (`None`) não quebra a construção em código existente — mas muda a
   assinatura do contrato e exige decisão humana (DH-C.2 / A10).
2. **DDL:** `ALTER TABLE performance ADD COLUMN ...` — e é aqui que quebra.
   Pelo mecanismo de §5.2.4, as 15 linhas existentes passam a re-hashear com a
   coluna nova (`NULL`) e **todas divergem** → `verify_integrity = falha` →
   memória em somente-leitura. Não é viável com `ALTER TABLE` simples.
3. **Saídas de contorno — todas ruins:**
   - *Excluir a coluna nova do hash em `_check_chain`*: muda o contrato de
     verificação §3.4 ("hash cobre todos os campos persistidos") — enfraquece
     a garantia de integridade para acomodar um campo de relatório; exige
     justificativa própria, testes próprios, e cria precedente (o próximo
     campo também pedirá exceção).
   - *Backfill/reescrita das linhas antigas*: proibido — `UPDATE` em tabela
     append-only; reescrever `record_hash` exigiria recomputar a cadeia
     inteira e invalidaria checkpoints/manifesto/âncora.
   - *Tabela nova `performance_v2`*: cadeia nova, snapshots divididos em duas
     tabelas, monitor lê ambas, `EXPECTED_COLUMNS` + nova função de append +
     testes; complexidade permanente para um dado que já existe em
     `evaluations`.
4. **Não resolve o requisito sozinha:** os 15 snapshots existentes continuam
   sem bootstrap (só snapshots futuros teriam os campos). Para explicar os
   nulls **históricos** — que são o objeto do I14 e do teste de aceitação — o
   relatório continuaria precisando ler `evaluations` (ou do acessor (c)).
   Ou seja: (b) paga o custo máximo e ainda depende de (a)/(c) para o
   histórico.
5. **Segunda fonte da verdade:** o bootstrap passaria a existir em dois
   lugares (`evaluations.bootstrap_json` e `performance.*`). Divergência
   futura exigiria uma checagem de cópia derivada como `_check_derived_copies`
   (`memory.py:1617-1632`, que hoje já policia as cópias em `evaluations`) —
   mais código de guarda para um dado derivado.
6. **Demais toques:** `_snapshot_from_row` e `_snapshot_summary`
   (`monitor.py:47-62, 227-243`), `EXPECTED_COLUMNS` + teste, docs do C14.

**Veredito sobre (b):** a mais cara e a única com risco real de travar a
memória em somente-leitura; e, sozinha, nem resolve o histórico. **Rejeitar.**

## 5.5 Opção (c) — Acessor mediado pela camada de aprendizado [RECOMENDADA]

**Desenho:**

```python
# learning/adapters.py (novo; adapters.py já é a fronteira entre o motor
# e a persistência — é o módulo que a resposta à §15 §5.11 nomeia como candidato)
def bootstrap_status(memory, evaluation_id) -> FrozenDict:
    """Resumo do bootstrap de UMA avaliação, para leitores (monitor/relatórios).

    Devolve FrozenDict com:
      {"evaluation_id", "status": "ok" | "ausente",
       "ci_low", "ci_high", "n_months", "n_resamples", "seed",   # só se ok
       "reason": None | "poucos_meses" | "sem_trades"
                 | "motivo_nao_registrado"}                      # só se ausente
    """
```

- **Onde vive:** `learning/adapters.py`. Não em `core/` — `core/memory.py` é
  armazenamento genérico append-only e não deve conhecer semântica de
  bootstrap, vocabulário de motivos nem o join com `trades` (colocar a
  derivação em `core/` acoplaria `core/` ao domínio de `learning/`, invertendo
  a dependência saudável registrada no diagnóstico §6: "`core/` não importa
  `learning/`"). Não em `monitor.py` — senão a mediação é cosmética (o
  conhecimento do esquema continuaria no consumidor).
- **Quem a chama:** `learning/monitor.py::write_monitoring_report` (uma chamada
  por combinação, com o `evaluation_id` da avaliação mais recente — a mesma
  que `snapshot_performance` já localiza); futuramente MON-2
  (`detect_degradation` com IC, plano §3.1) reutiliza o mesmo acessor.
  `reports/cycle.py` **não muda** — continua sendo um renderizador genérico
  de seções; o bootstrap entra como mais uma seção do dict que o monitor
  monta.
- **O que ela pode devolver:** só o resumo de **uma** avaliação existente —
  valores do `bootstrap_json` quando presente; quando `NULL`, o motivo
  recomposto: `sem_trades` (nenhum trade com aquele `experiment_id`) ou
  `poucos_meses` (meses distintos de `trades.entry_time` < 12, com o `n_months`
  recomposto); `motivo_nao_registrado` se houver ≥ 12 meses e mesmo assim
  `NULL` (causa engolida por I13, irrecuperável). Nunca recalcula o bootstrap
  (sem re-simulação: custo e determinismo — o bootstrap é fato registrado,
  não algo a recomputar em leitura).
- **O que ela NÃO pode devolver:** IC por regime (não existe bootstrap por
  célula — SEL-MIX/U04); distinção entre `erro_calculo` e
  `bootstrap_invalido` para NULLs históricos (I13); nada sobre avaliações
  inexistentes — `evaluation_id` desconhecido levanta `ValueError`
  (fail-closed, como `r1_eval` em `adapters.py`; um `None` silencioso
  repetiria o padrão do I13).
- **Dependência criada:** o conhecimento de `evaluations.bootstrap_json` e do
  join `trades.experiment_id` passa a viver em **um só lugar**
  (`adapters.py`), atrás de uma função com contrato de retorno fixo. O
  monitor depende de `learning/adapters.py` — módulo da mesma camada
  (`learning/` já importa `core/` e `strategies/`; `monitor.py` hoje importa
  `core.contracts`, `core.memory`, `reports.cycle` — importar `adapters` não
  cria ciclo: `adapters.py` não importa `monitor.py`).
- **Por que satisfaz o Atlas:** a leitura "direta fora da arquitetura" deixa
  de existir do ponto de vista do consumidor — o monitor não nomeia tabela nem
  coluna; quem conhece o esquema é a fronteira desenhada para isso. É
  exatamente o caminho que a resposta à §15 §5.11 lista primeiro ("expor o resumo
  de bootstrap via `learning/adapters.py`").

**Veredito sobre (c):** custo baixo, risco baixo, sem migração, sem contrato
novo em `core/`, e resolve o histórico (recomposição via `trades`) e o futuro
(mesmo vocabulário do `BootstrapOutcome` de B5).

## 5.6 Opção (d) — Tabela derivada

### (d1) Visão derivada em memória (padrão `evidence_table` do seletor)

- `learning/selector.py:148-179` (`evidence_table`) já faz isso: monta por
  chamada uma tabela derivada (dicts) a partir de `evaluations` +
  `experiments` + `trades` + `contexts`, sem persistir nada. Uma
  `bootstrap_table(memory)` análoga, ou o próprio acessor (c) chamado em
  loop, é a mesma solução com outra forma. **Viável; funde-se com (c)** —
  não é uma alternativa distinta, é a implementação de (c) em forma tabular.
  Não há motivo para criar a tabela derivada como estrutura separada se o
  acessor por avaliação já atende o relatório (uma linha por combinação).

### (d2) Tabela derivada persistida (ex.: `bootstrap_evidence` append-only)

- Nova tabela com (`evaluation_id`, `status`, `reason`, `ci_low`, `ci_high`,
  `n_months`, ...), escrita pelo lab no momento da avaliação ou pelo monitor.
- Custo: DDL nova + `EXPECTED_COLUMNS` + função de append + cadeia de hash +
  testes; **segunda fonte da verdade** persistida (o dado já existe em
  `evaluations.bootstrap_json`) exigindo checagem de consistência como
  `_check_derived_copies`; e a questão de quem escreve: se o lab, toca em
  `run_experiment` (235 linhas, GOD) e na correção B5; se o monitor, o
  monitor vira escritor de evidência derivada, misturando papéis.
- Não resolve nada que (c) não resolva para uma necessidade **de leitura**
  (relatório). Persistir uma cópia só se justificaria se o dado fosse
  consultado com frequência/latência que exigisse índice — não é o caso
  (relatório por ciclo, 15 avaliações).

**Veredito sobre (d):** (d1) é (c) com outro nome — adotar como forma, não
como alternativa; (d2) **rejeitar** (custo alto, benefício zero sobre (c)).

## 5.7 Opção (e) — Outras opções encontradas

### (e1) Registrar a explicação como `AnalysisReport` (complementar, não substituta)

- `core/contracts.py:519` (`AnalysisReport`: `summary`, `findings_json`,
  `evaluation_ids_json`), tabela `analysis_reports` (0 linhas hoje),
  `append_analysis_report` (`memory.py:1215`) existe e **nunca é usado em
  produção**. O monitor poderia gravar, por ciclo, um `AnalysisReport` com os
  motivos dos nulls e os `evaluation_id` citados — append-only, com hash,
  citável.
- É um **veículo de persistência da explicação**, não um caminho de leitura:
  para compor o `findings_json` o monitor continua precisando do dado — via
  (c). Recomenda-se como **segundo passo opcional** na fase C (registrar a
  explicação como artefato auditável), nunca como a solução em si.

### (e2) `RecommendationRecord.evidence_summary` / `risk_note` (C6)

- Precedente favorável: a Fase 4 §4.8.2 decidiu **não mudar o C6** e fazer a
  decisão forward viajar em `evidence_summary` (FrozenDict) + `risk_note` —
  o mesmo princípio desta recomendação (dado novo em estrutura flexível
  existente, sem tocar no contrato).
- Mas a granularidade é errada: recomendações são decisões por contexto
  (`simular | recomendar | ficar_de_fora`), não monitoramento por combinação;
  o monitor não escreve recomendações. **Rejeitar como veículo**; reter o
  precedente como argumento a favor de (c) (o retorno `FrozenDict` do acessor
  é o análogo, do lado da leitura).

### (e3) Campo derivado no `PerformanceSnapshot` sem persistência

- Acrescentar ao C14 um campo com default que **não** entra no dict de
  `append_performance_snapshot` (o `_append` hasheia o dict passado, não o
  dataclass — tecnicamente o hash não mudaria). Mas o campo não sobrevive ao
  round-trip: `_snapshot_from_row` reconstrói do banco, onde a coluna não
  existe, e o relatório lê snapshots do banco — ou seja, o campo estaria
  `None` exatamente onde é preciso. Um contrato cujo campo só existe em
  memória volátil, em metade dos caminhos, é pior que não ter o campo.
  **Rejeitar.**

### (e4) Ler o status a partir de `learnings` (statements + `evidence_refs_json`)

- Após a errata B5, os statements dirão o status do bootstrap em prosa e
  `evidence_refs_json` cita os `evaluation_id`. Mas `learnings` é resumo
  derivado a jusante, não fonte; extrair `ci_low`/`n_months` de prosa é
  frágil, e os aprendizados de regime herdam o bootstrap global sem
  distinção. **Rejeitar.**

### (e5) Evento de domínio ("bootstrap ausente")

- Não existe barramento de eventos no ORION; os registros de evento
  existentes são transições de estado (C13 `StrategyState`, C15
  `HypothesisState`). Criar um tipo de evento/tabela para "bootstrap
  ausente" seria inventar infraestrutura para algo que é uma leitura, não
  uma mudança de estado — e a ausência de bootstrap já é um fato registrado
  (`bootstrap_json NULL`). O equivalente existente é (e1). **Rejeitar.**

### (e6) Estender `Metrics`/`metrics_json` ou `EvaluationRecord`

- Não há nada a estender: `evaluations` já carrega `bootstrap_json`. O
  problema nunca foi a avaliação não ter o dado — foi o monitor não ter
  onde lê-lo. **Não-opção.**

## 5.8 Tabela comparativa

| # | Solução | Muda o contrato? | Exige migração? | Dependência nova (qual, entre quais módulos)? | Risco de quebra de integridade? | Custo de implementação | Preserva a separação de camadas? | Resolve os nulls históricos? |
|---|---|---|---|---|---|---|---|---|
| (a) | Leitura direta de `evaluations` pelo monitor | Não | Não | Não (de espécie): +1 coluna da mesma tabela no mesmo consumidor — `monitor → evaluations.bootstrap_json` (+ `trades` p/ o motivo) | Nenhum (só leitura) | Baixo (~20 linhas em `monitor.py`) | Parcial: espalha conhecimento do esquema em 3º consumidor | Sim |
| (b) | Campos novos no `PerformanceSnapshot` + migração | **Sim** (C14) + decisão humana DH-C.2 | **Sim** — `ALTER TABLE performance` quebra **todas as 15 linhas** na verificação (`_check_chain` re-hasheia `SELECT *`); contornos: enfraquecer `_check_chain`, backfill proibido, ou tabela `performance_v2` | Nenhuma nova de leitura; cria 2ª fonte da verdade (`performance.*` duplica `evaluations.bootstrap_json`) | **Alto** — `verify_integridade = falha` → somente-leitura se a migração for ingênua | Alto (contrato + DDL + migração + `_snapshot_from_row`/`_snapshot_summary` + `EXPECTED_COLUMNS` + docs) | Sim no desenho, não na prática (duplicação) | **Não sozinha** — snapshots antigos continuam sem bootstrap |
| (c) | **Acessor mediado `bootstrap_status()` em `learning/adapters.py`** | Não (retorno é `FrozenDict` de leitura, em `learning/`, não contrato `core/`) | Não | `monitor → adapters.bootstrap_status` (mesma camada); o conhecimento do esquema fica num só lugar (`adapters`) | Nenhum (só leitura; sem re-simulação) | Baixo (1 função + seção no relatório + testes) | **Sim** — mediação na fronteira desenhada | Sim (recompõe motivo via `trades`) |
| (d1) | Visão derivada em memória (padrão `evidence_table`) | Não | Não | Idem (c) | Nenhum | Baixo | Sim | Sim |
| (d2) | Tabela derivada persistida | Não (contrato novo seria só p/ a tabela, mas é tabela nova) | Sim — DDL nova + cadeia + `EXPECTED_COLUMNS` | Nova: escritor (lab ou monitor) → tabela derivada; 2ª fonte da verdade | Médio (cópia derivada pode divergir; exige checagem como `_check_derived_copies`) | Alto | Não (duplica dado persistido sem necessidade) | Sim |
| (e1) | `AnalysisReport` com os motivos | Não | Não | Nenhuma nova (usa append existente) | Nenhum | Baixo | Sim | Sim, como registro (não como leitura) |
| (e2) | `evidence_summary`/`risk_note` (C6) | Não | Não | Nenhuma | Nenhum | — | — | Não (granularidade errada) |
| (e3) | Campo derivado não-persistido no snapshot | Sim (C14, sem persistência) | Não | Nenhuma | Nenhum | Baixo | Não (campo fantasma no contrato) | Não (não sobrevive ao round-trip) |
| (e4) | Ler de `learnings` (prosa) | Não | Não | `monitor → learnings` (resumo a jusante, não fonte) | Nenhum | Baixo | Não (inversão: consumidor lê resumo derivado) | Parcial e frágil |
| (e5) | Evento de domínio | Sim (novo contrato + tabela) | Sim (tabela nova) | Nova infraestrutura de eventos | Baixo | Alto | Não (infraestrutura p/ uma leitura) | Sim |

## 5.9 Recomendação (para decisão de Kauã/Atlas)

**Adotar (c), com (d1) como forma e (e1) como segundo passo opcional.**

1. **(c) — `bootstrap_status(memory, evaluation_id)` em
   `learning/adapters.py`**, com o contrato de retorno da §5.5 (status
   `ok`/`ausente`; motivo do vocabulário fechado de B5 + `motivo_nao_registrado`
   para o caso I13 irrecuperável; `ValueError` para `evaluation_id`
   desconhecido). O monitor passa a chamar o acessor em
   `write_monitoring_report`, uma vez por combinação, e inclui a seção
   `bootstrap` ao lado de `snapshot` e `degradation` em cada entrada do
   relatório. `reports/cycle.py` não muda.
2. **(d1)** — se preferido, o acessor pode ser consumido em forma tabular
   (uma linha por combinação, padrão `evidence_table`); não é uma decisão
   separada.
3. **(e1) — opcional, na mesma fase C:** gravar um `AnalysisReport` por ciclo
   com os motivos (`findings_json` + `evaluation_ids_json`), tornando a
   explicação um artefato auditável e citável — aproveitando um contrato e um
   append que hoje não têm nenhum uso em produção.
4. **Fallback (a):** só com aprovação explícita de Kauã/Atlas, se (c) for
   rejeitada — nunca por iniciativa da implementação (resposta à §15 §5.11).
5. **Explicitamente fora:** (b) — mudança de contrato + migração com risco de
   travar a memória; (d2), (e2)–(e5) — conforme §5.7.

**Resposta direta à pergunta do Atlas (resposta à §15 §5.11, item e):** só o
contrato é preservado — a solução preferida do plano (leitura direta) **não** é
confirmada como primeira opção. Mas a rejeição é **procedente apenas na
intenção, não na premissa**: a dependência monitor→`evaluations` já existe
(motor, seletor e o próprio monitor a têm), e o que (c) faz é atender à
intenção — um único ponto de mediação — sem pagar o custo de (b) e sem proibir
o dado. (Ver divergência DV-3: a auditoria geral afirmava não haver solução
conhecida; esta investigação a encontrou — a decisão entre (c) e (a) é de
Kauã/Atlas.)

## 5.10 O que fica para a fase C (pré-requisitos e testes)

**Pré-requisitos (antes de qualquer implementação):**

- **P1 — Decisão humana (DH-C.2 / A10):** Kauã/Atlas escolhem (c) — ou
  aprovam explicitamente o fallback (a). Sem ela, o gate de entrada da fase C
  não passa para o I14 (plano §6).
- **P2 — B5 concluído (fase A):** o vocabulário de motivos do acessor tem de
  ser o mesmo do `BootstrapOutcome` de B5 (`poucos_meses`, `sem_trades`,
  `erro_calculo`, `bootstrap_invalido`); o acessor é o *leitor* desse
  vocabulário, não o seu inventor. Sem B5, o motivo "ausente" não tem
  definição estável.
- **P3 — Congelar o contrato do acessor nesta investigação antes de
  implementar:** assinatura, retorno (`FrozenDict` com as chaves da §5.5),
  semântica de cada motivo e o comportamento fail-closed para
  `evaluation_id` desconhecido. O teste de aceitação não muda (resposta à
  §15 §5.11).
- **P4 — Confirmar na implementação o join `trades.experiment_id`:**
  verificar que toda avaliação tem seus trades vinculados pelo mesmo
  `experiment_id` (`lab.py:447`); o teste de `poucos_meses` deve cobrir o
  caso sem trades (`sem_trades`) separadamente.

**Testes (fase C, `tests/test_learning_monitor.py` + novo
`tests/test_learning_adapters.py` se o acessor ganhar arquivo próprio de
testes):**

- `test_relatorio_monitoramento_explica_bootstrap_null` (plano §3.1 I14,
  **sem mudança de comportamento observável**): banco temporário com as 9
  avaliações com bootstrap `NULL` → relatório contém, por combinação, o
  motivo (`poucos_meses` + `n_months`); `grep -ci bootstrap` no relatório
  gerado > 0; nenhuma combinação com IC ausente sem a linha de motivo.
- `test_bootstrap_status_ok`: avaliação com IC → `status="ok"`, `ci_low`,
  `ci_high`, `n_months`, `n_resamples`, `seed` idênticos ao
  `bootstrap_json` gravado.
- `test_bootstrap_status_poucos_meses`: avaliação `NULL` com trades em 4
  meses distintos → `status="ausente"`, `reason="poucos_meses"`,
  `n_months=4`.
- `test_bootstrap_status_sem_trades`: avaliação `NULL` sem trades →
  `reason="sem_trades"`, `n_months=0`.
- `test_bootstrap_status_motivo_nao_registrado`: avaliação `NULL` com trades
  em ≥ 12 meses → `reason="motivo_nao_registrado"` (caso I13; não inventar
  causa).
- `test_bootstrap_status_avaliacao_inexistente`: `evaluation_id` desconhecido
  → `ValueError` (fail-closed).
- `test_monitor_nao_le_bootstrap_json_direto`: `grep -rn "bootstrap_json"
  learning/monitor.py` vazio — o conhecimento do esquema vive só em
  `adapters.py` (guarda da mediação; é o teste que distingue (c) de (a)).
- `test_snapshot_sem_mudanca_de_contrato`: `PerformanceSnapshot` sem campos
  novos; `EXPECTED_COLUMNS["performance"]` inalterado; `verify_integrity()`
  = `ok` após a rodada; suíte completa passa.

**Fora do escopo desta fase:** IC por regime (SEL-MIX/U04); `detect_degradation`
com IC (MON-2 — consome o acessor depois, não nesta entrega); qualquer
re-simulação de bootstrap em leitura; qualquer escrita em `performance` ou
`evaluations` para "completar" os nulls (o `NULL` **é** a informação).

---

# 6. Matriz de conflitos e dependências atualizada

Base: plano §5 (cadeias C1–C20) e §10 (conflitos e ambiguidades), resposta à
§15 §5–§6, mais os 17 erros novos da auditoria (E1–E17), as 7 inconsistências
documentais do rascunho 01 (D1–D7), as 7 fragilidades R1 (F-R1-1 a F-R1-7) e
os defeitos da própria resposta à §15 (D-R3-1, D-R3-2, X-R1-1). "Resolvido"
aqui significa: há recomendação técnica pronta para decisão — nada foi
implementado e nenhuma decisão humana foi tomada.

## 6.1 Conflitos — estado atualizado

| # | Conflito | Lados | Estado após esta revisão | Decisão que falta |
|---|---|---|---|---|
| X1 | I14: plano propõe ler `evaluations` direto; Atlas pede solução sem leitura direta | Plano §3.1 I14 × decisão 11 do Atlas | **RESOLVIDO como recomendação** — acessor mediado (c), §5. A rejeição do Atlas é procedente na intenção, não na premissa (a dependência já existe). | Kauã/Atlas: (c) ou fallback (a) — §7 item 12. |
| X2 | SAMP-1 (fase C) precisa de U06 (fase E) para distinguir "sem evidência" de "sem poder" | Plano §6 × resposta §5.10 | **Conteúdo resolvido; sequenciamento formal pendente** — o cálculo de poder da §4.5 **é** o conteúdo de U06 para as 15 combinações históricas; a fase C pode usá-lo como insumo documentado sem aguardar a implementação de U06. | Atlas + Kauã confirmam o sequenciamento antes da fase C — §7 item 16. |
| X3 | DH-F4.1 pendente — coleta forward não pode começar antes da fase B fechar (BORDA) | Plano §6 × Fase 4 §9.2 risco 2 | Aberto (herdado). Nada no plano trava a coleta se a Fase 4 for autorizada antes da fase B fechar. | Kauã/Atlas (DH-F4.1). |
| X4 | Gate de saída da fase B nomeia `test_piso_r1_permite_a7_m14`, mas as decisões 4+5 fixam m=15 e N=10.000/100.000 | Plano §6 fase B × decisões 4+5 | Aberto (confirmado pela auditoria). O gate, como escrito, testa o parâmetro revogado. | Renomear/recalibrar o teste para m=15 e o N decidido — §8 fase B. |
| X5 | Critério B5 do plano (§3.3) exige `correction_of` preenchido; §10.1 nº 18 e Apêndice B.2 dizem que `learnings` não tem a coluna e proíbem ALTER TABLE | Plano §3.3 × plano §10.1/Apêndice B | **RESOLVIDO como recomendação** — texto substituto em §2.3; vínculo `errata_de:` verificado no código. | Kauã/Atlas aprovam o texto substituto — §7 item 3. |
| X6 | Mapa §6.1/§6.2 da resposta à §15 | Resposta §5 × resposta l. 46 × plano | **RESOLVIDO como correção** — mapa completo em §2.4 (17 ocorrências → §10.1/§10.2). A resposta se contradiz (17 vs 11) e erra o mapa (lista R1–R7). | Kauã/Atlas aprovam a correção documental — §7 item 4. |
| X7 | DH-B.5 (critérios A1–A12/R1–R4) pendente | Plano §8 | Aberto (herdado). | Kauã/Atlas (DH-F4.5). |
| X8 | (registrado na resposta §5.13; sem interação nova nesta revisão) | — | Herdado sem alteração. | — |
| C1 | RELATORIO_FASE3 §3.2: "WF padrão 4320/2160" × `primeira_carga_fase3.py:69-77`: 1d usa 250/125 | Relatório × código | **E2** — contradição real, nova. Recomendação: congelar WF por timeframe (D-23). | Kauã/Atlas — §7 item 19. |
| C2 | RELATORIO_FASE3 §5.3: MACD ETH 1d WF 2/3 × banco: 1/3 | Relatório × banco | **Confirmada** (rascunho 01, D1; auditoria §1.6). Correção documental D-32. Nenhum veredito muda. | Kauã/Atlas aprovam a correção — §7 item 26. |
| C3 | RELATORIO_FASE3 §6: "nenhum teste abre o banco real" × `test_learning_lab.py:444` lê `storage/history_4y/` | Relatório × suíte | Meia-verdade (já conhecida em parte, diagnóstico §6): verdadeira para o arquivo SQLite, falsa para os dados reais dos quais a suíte depende (9 erros sem `storage/`). | Ver E12 / D-24. |
| C4 | Fase 4 §8.1: "todos os critérios são conjuntivos" × A11: "a aprovação, se ocorrer, é rotulada como restrita" | Fase 4 §8.1 × A11 | **E6** — contradição interna, nova. Recomendação D-17. | Kauã/Atlas (DH-F4.5) — §7 item 22. |
| C5 | Fase 4 §4.5.3: família 2m (binomial + R1) × decisão 8: binomial nunca-decisório | Fase 4 × decisão 8 | **E8** — não reconciliado, novo. Recomendação D-19. | Kauã/Atlas — §7 item 23. |
| C6 | Fase 4 §4.5.3: "Holm reportada" × código: nenhum chamador de `holm_adjust` em `learning/` | Fase 4 × código | **E13** — afirmação sem implementação, nova. Recomendação D-27. | Kauã/Atlas — §7 item 27. |
| C7 | Plano §6 fase B, gate: `test_piso_r1_permite_a7_m14` × decisões 4+5: m=15, N=10.000 | Plano × decisões | X4, já conhecido (ver acima). | Ver X4. |
| C8 | Plano §3.1 B5: errata exige `correction_of` × plano §10.1 nº 18: `learnings` não tem a coluna | Plano × plano | X5, já conhecido (ver acima). | Ver X5. |
| C9 | Plano §5.3 SEL-2 depende de DH-F4.5 × plano §6: DH-F4.5 é gate da fase C, não da B | Plano × plano | **E10** — contradição interna, nova. Recomendação D-21. | Kauã/Atlas — §7 item 20. |
| C10 | Plano §6 fase B: ordem SEL-2 → COST-1/U03 × SEL-2 (A6) precisa de COST-1/U03 | Plano × plano | **E10** — inversão, nova. Recomendação D-21. | Kauã/Atlas — §7 item 20. |
| C11 | Resposta §6: "nenhuma série 1d pode passar no WF" × aritmética 250/125: 4 anos dão 4–7 janelas nas 1d | Resposta × aritmética | **E4** — afirmação superlativa, nova. Reformulação proposta em §6.3 (E4). | Kauã/Atlas (reformulação documental). |
| C12 | Fase 4 §4.2.6.2: "12 meses distintos exigem 12 meses de relógio" × `bootstrap.py`: meses esparsos contam | Fase 4 × código | **E9** — promessa maior que o portão, nova. Recomendação D-20. | Kauã/Atlas (DH-F4.5) — §7 item 24. |
| D1 | WF MACD ETH 1d: relatório 2/3 vs banco 1/3 | (mesmo que C2) | Confirmada com prova do banco; outras 14 linhas da §5.3 conferem coluna a coluna. | Ver C2 / D-32. |
| D2 | Resposta §1, E-B5-09: "PF 1,21 é o menor PF entre os 14" × banco: PF 1,12 no seq 5 | Resposta × banco | **Corrigido nesta revisão** (E-B5-09: "segundo menor PF"). Demais superlativos verificados e corretos. | Nenhuma — correção já aplicada no texto final (§2). |
| D3 | Resposta à §15 contradiz a si mesma na contagem §6.1/§6.2: 11 vs 17 | Resposta × resposta | **Corrigido nesta revisão** (17; mapa em §2.4). | Ver X6. |
| D4 | Plano contradiz a si mesmo no critério B5 | (mesmo que X5) | Texto substituto em §2.3. | Ver X5. |
| D5 | Briefing citou o critério B5 como "§3.1" | Briefing × plano | **Corrigido nesta revisão** — é §3.3 (linha 830). | Nenhuma — correção já aplicada. |
| D6 | Resposta §1, E-B5-01: atribuição imprecisa do `or 0` ("`media` sem IC positivo é o default do bug (`or 0`)") × código: `media` é o fallthrough da l. 223; o `or 0` só mascara `None` | Resposta × código | **Corrigido nesta revisão** (E-B5-01). A citação de causa (linhas) não muda; só a explicação. E-B5-02 herda a explicação corrigida. | Nenhuma — correção já aplicada no texto final (§2). |
| D7 | Resposta à §15, X6: mapa da série "nº N" errado (lista R1–R7) | (mesmo que X6) | **Corrigido nesta revisão** (destino correto: §10.1). | Ver X6. |
| D-R3-1 | Resposta à §15, §4.2/§5 da seção 3 cortada no arquivo (linha 1130: `[truncated 6019 chars]`) | Documento × si mesmo | **Registrado como defeito a corrigir no documento.** Conteúdo perdido não recuperável do arquivo; pontos em aberto cobertos na §4.8. | Kauã/Atlas — §7 item 28. |
| D-R3-2 | Resposta à §15, §1.2: distribuição de n das células lista 26 valores para 25 células | Documento × banco | **Corrigido nesta revisão** (25 células; distribuição verificada em §4.1.2). | Nenhuma — correção já aplicada; o documento deve ser corrigido (D-34). |
| X-R1-1 | Resposta à §15 §2.1: `n_rows` dev 17.280 / 502–512 × caminho do laboratório: 17.544 / 731 / 502 | Resposta × código | **Corrigido nesta revisão** (correção (g)). Nenhum p-valor muda. | Kauã/Atlas — correção documental (D-33). |

## 6.2 Os 17 erros novos da auditoria (E1–E17)

| # | Erro | Onde | Gravidade / impacto | Correção proposta | Fase |
|---|---|---|---|---|---|
| E1 | **Identidade determinística do experimento não cobre os parâmetros metodológicos** (`_descriptor`: `hypothesis_id, segment, method, fee_pct, slippage_bps, warm_up, git_commit, data_manifest`; ausentes: `wf_train_size`, `wf_test_size`, `r1_n_sims`, `bootstrap_n_resamples`, `family_m`). Dois experimentos com N, m ou WF diferentes têm o mesmo `experiment_id` — o segundo é recusado por `DuplicateExperimentError`. As decisões 4 e 5 **não podem ser executadas via `run_experiment`** sobre as mesmas hipóteses. A Fase 4 §4.5.2 promete estender o descritor forward com `forward_run_id` + sha256 do CSV — e **também** não inclui WF/N/`family_m`. | `learning/lab.py:152-170,340-344,451-455` | **O mais grave. Bloqueador técnico da Etapa 4** (ver fecho). | Incluir no descritor, antes de qualquer reexecução: `wf_train_size`, `wf_test_size`, `r1_n_sims`, `bootstrap_n_resamples`, `family_m` (e, por simetria, `bootstrap_seed` / `r1_seed_base`). Experimentos antigos mantêm seus ids (fato histórico). | B (pré-requisito) |
| E2 | **WF das séries 1d (250/125) é um override só de script, invisível ao laboratório.** `LabConfig` default é único e fixo (4320/2160); com o default, uma série 1d dá `method = "backtest"`, `wf_windows = 0`. Os valores WF 2–3 das 1d só existem pelo override. RELATORIO_FASE3 §3.2 resume o LabConfig como "WF padrão 4320/2160" e nunca menciona o 250/125. Nenhum documento congela 250/125, nenhuma justificativa explica por que 250/125 (e não 252/126), e o descritor (E1) não o registra. | `scripts/primeira_carga_fase3.py:69-77,292-293`; `scripts/reevaluate_lab.py:87-94`; `learning/lab.py:123-124,200-202` | Alto — a "reprodução exata" das 1d depende de reler um script, não dos registros do laboratório. | Congelar os tamanhos de WF por timeframe como parâmetros nomeados, incluí-los no descritor (E1) e no `result_summary`, corrigir o RELATORIO_FASE3 §3.2. | B (pré-requisito) |
| E3 | **SEL-1 opção B: o arredondamento não foi decidido e a fração efetiva é não-monotônica.** O texto da decisão não especifica regra de arredondamento; a resposta implementa `ceil` como se fosse a decisão. Com `floor`, 7 janelas exigiriam 4 aprovações (57% < 2/3), violando a fração declarada; com `ceil`, a fração é respeitada. Pior: a fração efetiva exigida é não-monotônica — 4 janelas: 100% (tolerância zero); 5 janelas: 80%; 6 janelas: 67%; 14 janelas: 71%. O piso "≥ 4" torna o critério **mais** exigente justamente nos casos pequenos. | Decisão 6 do Atlas; resposta §5.6/§6 | Alto — subespecificação de critério decisório. | (a) Registrar o `ceil` como parte da decisão; (b) decidir se o piso ≥ 4 vale como `wf_windows ≥ 4` (pré-condição) separado da fração, ou se a não-monotonicidade é aceita e documentada. Formulação mais limpa, se a intenção é preservar 2/3 sem endurecer os casos pequenos: `wf_windows ≥ 4` como pré-condição e `wf_pf/wf_windows ≥ 2/3` como fração (w=4 → 3/4 = 75%, não 4/4). | B |
| E4 | **SEL-1B e as séries 1d: a "impossibilidade" vale só para as avaliações registradas, não em princípio.** Com WF 250/125, 4 janelas exigem `n ≥ 1000` linhas: 1d cripto, 4 anos ≈ 1.461 linhas → **7 janelas**; 1d B3, 4 anos ≈ 1.008 pregões → **4 janelas** (no limite). A resposta não distingue os dois, e a passagem depende do override 250/125 (E2), que não está congelado: com o default do lab (4320/2160), nenhuma 1d chega a 4 janelas **nunca** (exigiria 13.210 linhas ≈ 36 anos de cripto 1d, 52 anos de B3). | Resposta §6 | Médio. | Reformular a conclusão da resposta §6 para "nas avaliações registradas (segmento de desenvolvimento, WF 250/125), nenhuma 1d passa; no segmento de 4 anos, as 1d atingiriam 4–7 janelas" — e congelar o 250/125 (E2) antes de qualquer afirmação futura sobre 1d. | B (documental) |
| E5 | **A6 (custos ×1,5) traz números só de cripto; aplicado literalmente a B3, inverte o estresse.** 0,15%/lado + 7,5 bps é 1,5× dos custos de cripto (0,1%/lado + 5 bps). Os custos forward de B3/FIIs são 0,05%/lado + 10 bps; 1,5× disso é **0,075%/lado + 15 bps**. Aplicado literalmente a B3, o A6 triplica a taxa e reduz o slippage em 25%. O erro passa despercebido porque, por coincidência, o custo total por lado é igual nos dois mercados (0,15%). | Fase 4 §8.1 A6; Anexo A | Alto — critério decisório errado para B3/FIIs. | Reescrever A6 como "custos ×1,5 **por mercado**, aplicados separadamente a `fee_pct` e `slippage_bps` da versão de custos vigente" e remover os números literais (ou marcá-los como "exemplo: cripto"). O mesmo vale para a justificativa de A4. | B |
| E6 | **A11 é autocontraditória: critério conjuntivo com válvula de escape para o caso que ele proíbe.** §8 abre com "Todos os critérios de aprovação são conjuntivos" e A11 prevê "a aprovação — se ocorrer — é ROTULADA como restrita àquele regime". Agravante: o rótulo "restrita àquele regime" é uma afirmação de regime sustentada por ≥ 10 trades — abaixo do padrão de 30 trades por célula (Fase 3, critério 8; SEL-MIX). | Fase 4 §8.1 A11; Anexo A | Alto — critério inaplicável como escrito. | Escolher uma das duas redações e apagar a outra: (a) A11 conjuntivo, sem aprovação restrita; ou (b) dois desfechos distintos (aprovação global com ≥ 2 regimes; aprovação restrita com 1 regime e ≥ 30 trades na célula, com IC próprio quando U04 existir). A opção (b) exige definir em qual enum/registro vive a "aprovação restrita" — hoje não existe desfecho com esse nome. | B |
| E7 | **R3 omite `n_months`; R4 não define como contam os blocos "sem avaliação".** R1, R2 e R4 trazem "n ≥ 30 **e n_months ≥ 12**"; **R3 traz só "n ≥ 30"**. Drawdown ≥ 50% com 30 trades em 2 meses reprovaria uma estratégia que, por definição, ainda não é decidível. A8 define blocos com < 5 trades como "sem avaliação" e diz que ≥ 2 blocos sem avaliação tornam o critério inconclusivo; R4 exige "0 de 4 blocos com PF > 1". Com 2 blocos avaliados (0 com PF > 1) e 2 sem avaliação: R4 ou inconclusivo? A tabela não diz. | Fase 4 §8.2 (R1–R4); §8.1 A8 | Alto — reprovação mal definida. | Acrescentar `n_months ≥ 12` à linha R3; definir R4 sobre **blocos avaliados** (ex.: "0 de N blocos avaliados com PF > 1, com N ≥ 3; N ≤ 2 = inconclusivo") e aplicar a mesma regra de denominador a A8. | B |
| E8 | **A família 2m conta p-valores binomiais que a decisão 8 torna nunca-decisórios.** O fator 2 de `2m` são os dois testes por combinação (binomial e R1). A decisão 8 quarentena o binomial — a família **decisória** passa a ser de m valores-p (só R1), mas a correção aplicada ao R1 continua ×2m: 2× mais conservadora do que a família de decisões exige. Impacto no limiar (m=15, N=10.000): p bruto 0,0004 → ×30 = 0,012 (**reprova** aos 12m); ×15 = 0,006 (**aprova**). Hoje o impacto é nulo (menor p bruto histórico 0,1528), mas o congelamento vai fixar uma das duas sem que nenhum documento tenha enfrentado a questão. | `docs/PLANO_EXPERIMENTOS.md:867-869`; decisões 5 e 8 | Alto — muda vereditos perto do limiar. | Decidir explicitamente, antes do congelamento: (a) família decisória é m (R1 apenas), justificando por que um p-valor calculado e registrado não conta como tentativa; ou (b) mantém-se 2m como conservadorismo deliberado, registrando o preço (fator 2 no limiar do R1). | B |
| E9 | **A2 aceita 12 meses esparsos; §4.2.6.2 promete uma cobertura que o portão não garante.** O portão conta **rótulos** de mês, não cobertura: 12 meses com 1 trade cada, espalhados por 4 anos, dão `n_months = 12` e passam A2 — com 11 meses de vazio entre o primeiro e o último trade. No forward, uma estratégia 1d com poucos trades pode acumular 12 meses distintos ao longo de 2–3 anos de operação esparsa e chegar a F3 sem 12 meses de cobertura. | `strategies/bootstrap.py:47-51`; Fase 4 §4.2.6.2; §8.1 A2 | Médio. | Definir A2/F3 com dois portões — (i) 12 meses distintos **e** (ii) cobertura mínima (ex.: meses distintos consecutivos, ou fração de meses com trades no período, ou janela decorrida ≤ 15 meses para os 12 meses). Se a intenção for manter só (i), corrigir §4.2.6.2 para dizer explicitamente que meses esparsos contam. | B |
| E10 | **Dependência invertida: SEL-2 precisa de COST-1/U03, mas o plano ordena COST-1 depois de SEL-2; DH-F4.5 é dependência de SEL-2 mas gate da fase C.** A6 exige PF > 1 com custos ×1,5 — uma segunda avaliação por combinação com custos alterados. Essa sensibilidade **é** COST-1/U03. Sem COST-1, SEL-2 não pode avaliar A6. DH-F4.5 é dependência de SEL-2 na §5.3, mas só aparece como gate de entrada da **fase C** — uma fase depois de SEL-2 (fase B). | Plano §5.3 (SEL-2); plano §6 fase B (R7); plano §6 fase C (gate) | Alto — ordem de implementação errada. | (a) Acrescentar COST-1/U03 (ao menos o cálculo A6) às dependências de SEL-2 e mover A6/COST-1 para antes de SEL-2 na fase B, ou delimitar explicitamente o escopo de SEL-2 na fase B a R1–R4, com A6 como item pendente registrado; (b) mover DH-F4.5 para o gate de entrada da fase B (ou declarar limiares provisórios marcados como tais). | B |
| E11 | **Reexecução parcial mistura Ns na tabela de evidências, sem gate de atomicidade.** A tabela de evidências não sabe qual N do R1 gerou cada avaliação (`_latest_evaluations`: avaliação mais recente por combinação). Se a reexecução com N=10.000 for parcial, o seletor passa a aplicar **uma única** correção de família sobre p-valores de Ns diferentes (pisos 1/1001 vs 1/10001, streams de seeds diferentes). P-valores de N diferentes não são comparáveis nem combináveis numa mesma família — e nada no plano exige que a reexecução seja atômica. | `learning/selector.py:56-76`; plano §6 fase B (gate de saída) | Alto — contaminação de avaliações. | Gate de saída da fase B: a reexecução com novo N (ou novo m) é tudo-ou-nada por conjunto de avaliações, verificada por teste (todas as avaliações mais recentes com o mesmo `r1_n_sims` registrado — o que exige registrar o N na avaliação, hoje ausente; ver E1). Enquanto houver mistura, o seletor deve recusar-se a decidir sobre o conjunto misto (falha fechada). | B |
| E12 | **A decisão 3 (H1, opção A) não decidiu o destino dos testes; o script do freeze ficou fora do inventário.** A opção A decide o passado; o destino dos testes de regressão que leem `history_4y/` — (i) sessão com aprovação, (ii) reescrita com fixtures sintéticas ou (iii) remoção — **não foi decidido**: a resposta delega à implementação. A ambiguidade A4 do plano continua aberta na metade que mais importa para o futuro. O script que gerará `FREEZE_FORWARD_v1.json` na fase A lê os manifestos JSON de `storage/history_4y/` (Fase 4 §4.1.1 item 7 e §4.2.1.2) — é um caminho novo de leitura do holdout, criado pela própria fase A, fora do fechamento que a fase D deveria fazer. | Resposta §3-H1; plano §10.2 A4; plano §6 fase A; Fase 4 §4.1.1/§4.2.1.2 | Alto — futuro do fechamento H1 em aberto. | (a) Decidir o destino dos testes antes da fase D (recomendação da auditoria: fixtures sintéticas + preservação da prova de 1e-9 como artefato arquivado — mas a escolha é de Kaua/Atlas); (b) incluir o script do freeze no inventário H1 e submetê-lo à mesma regra (sessão com aprovação ou leitura só de manifestos, sem séries — decidida explicitamente). | A (script) / D (testes) |
| E13 | **Holm "reportada, não decisória" não existe no laboratório.** `holm_adjust` só é chamada em `scripts/reevaluate_lab.py:297` e `scripts/run_exp2.py` (saídas JSON de scripts, não registros). Nenhum código de `learning/` a chama; nenhuma avaliação registra Holm; não há campo para ela em `EvaluationRecord`/`result_summary`. A afirmação da Fase 4 descreve um comportamento que o sistema não tem. | Fase 4 §4.5.3; `strategies/metrics.py:250-266` | Menor — afirmação falsa sobre o sistema. | Implementar Holm no lab (campo no `result_summary`, calculado junto ao R1) ou remover "reportada" da Fase 4 e registrar Holm como disponível-na-biblioteca, não no processo. | B |
| E14 | **Os testes do seletor codificam a constante bugada (`wf_windows = 6`).** `tests/test_learning_selector.py:181-193` (`_good_cell` com `"wf_windows": 6, "wf_windows_pf_gt_1": 5`); todos os testes de WF variam só `wf_windows_pf_gt_1` ou `None`. Nenhum teste exercita `check_criteria` com `wf_windows` em {7, 14} nem com um valor ≠ 6 que devesse passar. O bug SEL-1 (`== MIN_WF_WINDOWS`) sobreviveu exatamente porque a fixture fixa o valor que o bug exige — o teste passa **por construção** com a constante errada. A suíte 580/580 não contém um único caso que distinga `== 6` de `>= 6`. | `tests/test_learning_selector.py:181-193,245-255` | Alto — teste que mascara o bug (mesma classe que TEST-FRACO). | Teste `test_wf_14_janelas_passa` (e 7 janelas) no pacote SEL-1, mais um teste de propriedade: para qualquer `wf_windows ≥ 4`, o critério 4 depende só da fração, nunca da igualdade com 6. | B |
| E15 | **O teste do coletor não cobre Q2 (troca silenciosa de timeframe).** O DF mockado não tem coluna de timeframe; `collector.collect("PETR4.SA", "stock", ...)` não recebe timeframe; o teste asserta só `source`, `cached` e `len(df)`. O defeito Q2 é **invisível** a este teste por construção. Os mocks de `test_data_brapi.py`/`test_data_coinbase.py` têm o mesmo perfil: testam parsing, não o comportamento real da fonte (429 do Yahoo, expiração do token Brapi, volume zero real — Q1). | `tests/test_data_collector.py:17-23,40-46` | Médio. | Teste que asserta o timeframe do DF retornado (ou a recusa quando ele diverge do pedido) e um teste de integração contra os 10 candles reais de volume zero (Q1). | D |
| E16 | **Não há regressão do WF 1d; a opção A de H1 elimina a cobertura sem substituto para o 250/125.** `tests/test_learning_lab.py:444` (`test_regressao_exp1_exp2` — só BTC 1h, com `assertEqual(out["wf_windows"], 6)`); nenhum teste reexecuta uma série 1d com o override 250/125. Os valores WF 2–3 das 12 combinações 1d no banco não têm oráculo em teste. Uma mudança no override zeraria o WF das 1d sem que nenhum teste falhasse. A resposta §3-H1 reconhece que a reescrita para fixtures perde "a reexecutabilidade da prova de 1e-9" — mas não registra que, para as 1d, perde-se também o **único** registro executável do parâmetro 250/125 (E2). | `tests/test_learning_lab.py:444` | Alto — perda maior do que a resposta declara. | Antes de qualquer reescrita para fixtures, registrar 250/125 como parâmetro congelado (E2) e criar um teste de regressão 1d (sintético ou com fixture) que fixe `wf_windows` para uma série 1d conhecida. | B (antes de D) |
| E17 | **A10 compara retorno líquido com benchmark bruto, sem dizer isso na tabela decisória.** `total_return` é líquido (taxas + slippage + liquidação); o B&H diluído é bruto de custos. Uma estratégia que replica exatamente o B&H nos períodos investidos **reprova** A10 pelo valor dos custos (~0,30% por trade ida-volta). O §4.5.5 da Fase 4 declara o benchmark como "bruto de custos" — mas a tabela §8.1, que é o artefato que vira código e que o Atlas aprova no congelamento, não diz. | `strategies/metrics.py:312-314,190-203`; Fase 4 §8.1 A10 | Médio — conservadorismo implícito. | Acrescentar a A10, na tabela §8.1: "benchmark bruto de custos (Fase 4 §4.5.5); a assimetria é intencional e conservadora". | B |

## 6.3 SEL-1 opção B em detalhe (números de janelas por série/timeframe)

Fórmula do WF no lab (`strategies/walkforward.py`, `walk_forward_lab`):
`n_windows = floor((n − warm_up − train − test)/test) + 1`, com
`warm_up = 250`. Tamanhos usados na carga: 1h (4320, 2160); 1d (250, 125)
— ver E2. Valores gravados conferidos na cópia do banco:

| Série / TF | n (dev, avaliado*) | train/test | janelas gravadas | PF>1 gravado | Passa opção B? |
|---|---|---|---|---|---|
| BTC 1h (3 combinações) | 17.280† | 4320/2160 | 6 | 1, 2, 2 | não (PF>1 < 4) |
| BTC 1d (2) | ~730 | 250/125 | 3 | 2, 2 | não (3 < 4) |
| ETH 1d (2) | ~730 | 250/125 | 3 | 2, 1‡ | não (3 < 4) |
| PETR4 1d (2) | ~500 | 250/125 | 2 | 0, 0 | não |
| VALE3 1d (2) | ~500 | 250/125 | 2 | 1, 1 | não |
| HGLG11 1d (2) | ~500 | 250/125 | 2 | 2, 1 | não |
| MXRF11 1d (2) | ~500 | 250/125 | 2 | 2, 2 | não |

\* n avaliado = linhas após warm-up (resposta §2.1 — ver correção (g): os
valores corretos são 17.544 / 731 / 502; as janelas gravadas não dependem
dessa correção).
† Valor da resposta §2.1; o valor correto é 17.544 (correção (g)).
‡ MACD ETH 1d: banco diz 1/3; RELATORIO_FASE3 §5.3 diz 2/3 (divergência D1/C2;
irrelevante para o veredito).

**Projeções (aritmética, sem ler o holdout):**

| Segmento | BTC 1h (4320/2160) | 1d cripto (250/125) | 1d B3 (250/125) |
|---|---|---|---|
| Desenvolvimento (atual) | 6 | 3 | 2 |
| 4 anos (~35.040 / ~1.461 / ~1.008 linhas) | **14** (≥ 10 aprovações) | **7** (≥ 5) | **4** (≥ 4, no limite) |
| Linhas necessárias p/ 4 janelas | 13.210 | 1.000 | 1.000 |
| Tempo p/ 4 janelas | ~1,5 ano | ~2,7 anos | ~4,0 anos |

**Veredito sobre a opção B:**
- **Coerente no caso 1h/14 janelas:** torna satisfazível o que era
  insatisfazível (`== 6`), preserva ~2/3 (10/14 = 71%) e não muda nenhum
  veredito histórico (as 3 combinações 1h falham por PF>1, não pelo piso).
- **Defeito de desenho (E3):** a fração efetiva é não-monotônica e o piso
  ≥ 4 endurece os casos pequenos (4 janelas exigem 100%). Não é
  conservadorismo intencional documentado — é um artefato da conjunção de
  duas exigências com semânticas diferentes (piso de amostra + fração).
- **Séries 1d (E4):** o piso ≥ 4 é inalcançável **nas avaliações
  registradas**, mas alcançável com mais histórico (4–7 janelas no segmento
  de 4 anos). A resposta arquitetural da Fase 4 (A8, blocos trimestrais) é
  a saída correta para o forward; mas SEL-1B, como critério de
  desenvolvimento, deixa as 1d sem critério WF satisfazível por ~3–4 anos
  de histórico — e isso depende do override não-congelado (E2).

## 6.4 Critérios A1–A12 / R1–R4: implementabilidade como escritos

| Critério | Implementável como escrito? |
|---|---|
| A1 (n ≥ 30) | Sim. |
| A2 (n_months ≥ 12) | Sim, mas ver **E9** (meses esparsos). |
| A3 (expectância > 0 e ci_low > 0) | Sim. |
| A4 (expectância ≥ 0,2%/trade) | Sim; valor coerente com A6 (ver §4.6), margem de 0,05 pp não justificada. |
| A5 (PF > 1,2) | Sim, com PF-`inf` passando (PF-inf, já conhecido) e PF `None` reprovando — o tratamento de `inf`/`None` precisa estar no texto do critério, hoje não está. |
| A6 (PF > 1 com custos ×1,5) | **Não, como escrito — E5** (números só de cripto). Também não existe o cálculo hoje (COST-1/U03). |
| A7 (R1 corrigido < 0,01 / < 0,04) | Sim, com N=10.000 e m ≤ 50/200 (ou N=100.000 e m ≤ 500/2.000); ver **E8** (2m vs m) e **E1** (o N não fica registrado na avaliação). |
| A8 (PF > 1 em ≥ 3/4 blocos, ≥ 5 trades/bloco) | Parcialmente: denominador ambíguo com blocos "sem avaliação" (ver **E7**). |
| A9 (drawdown < 30%) | Sim. Nota: o circuito de 10% do `risk/` (Etapa 5) não é critério do seletor — a convivência dos dois números está declarada, não resolvida. |
| A10 (outperformance_diluted > 0) | Sim, mas ver **E17** (benchmark bruto, não declarado na tabela). |
| A11 (≥ 2 regimes, ≥ 10 trades) | **Não — E6** (autocontraditória; desfecho "restrito" não existe na taxonomia de desfechos). |
| A12 (custos incluídos) | Vago como critério: é uma propriedade do cálculo, não um teste — implementável só como guarda ("avaliação sem `fee_pct` é inválida", como já faz o critério 7 da Fase 3). Aceitável se lido assim; deveria dizer isso. |
| R1 (ci_high < 0) | Sim. |
| R2 (PF < 0,8) | Sim (PF `None` com n ≥ 30 é impossível; PF `inf` não dispara). |
| R3 (drawdown ≥ 50%) | Parcialmente: ver **E7** (falta `n_months ≥ 12` na linha). |
| R4 (0/4 blocos e expectância < 0) | **Não, como escrito — E7** (contagem de blocos sem avaliação indefinida). |
| Inconclusivo (default) | Sim; a regra de desempate ("em dúvida, inconclusivo") é implementável e fail-closed. |

**Circularidade:** nenhuma circularidade lógica encontrada em A1–A12/R1–R4
(os critérios não se referem uns aos outros, salvo R1–R4 espelharem A3/A5/A8/A9).
**Vagueza adicional:** §8.1 diz que os critérios se aplicam "no marco decisório
(12 ou 24 meses), por combinação, sobre a avaliação forward mais recente" —
mas "avaliação mais recente" mistura rodadas mensais descritivas e marcos
decisórios; o texto não diz se a avaliação do marco é uma avaliação distinta
ou a mesma série mensal. É implementável (filtrar por `run_id` do marco), mas
não está especificado.

## 6.5 Dependências entre fases/upgrades: elos faltantes ou invertidos (novos)

Além de **E10** (SEL-2 ↔ COST-1; DH-F4.5 no gate errado), verificado:

1. **Fase B, gate de saída, teste `test_piso_r1_permite_a7_m14`** — nomeia m=14,
   mas as decisões 4+5 fixam m=15 e N=10.000. Já registrado como X4 na
   resposta §5.13 — confirmado, não contado como novo. O gate, como escrito,
   testa o parâmetro revogado.
2. **U17 (livro-razão) precisa do teto de m por marco** (m ≤ 50 aos 12m com
   N=10.000 — resposta §5; m ≤ 500 com N=100.000 — §3.2). O plano §4 U17 não
   menciona o teto como regra a impor; a resposta o propõe como "o livro-razão
   precisa impor". Sem decisão que transforme o teto em regra, o livro-razão
   registra m sem travá-lo — e o marco de 12m pode voltar a ser insatisfazível
   por crescimento silencioso de m. **Elo faltante (menor, ligado a E1):**
   registrar o teto como invariante do U17 antes da fase B (D-30).
3. **H1 (fase D) depende de F4-BASE (fase A) — ordem consistente** (plano
   §10.1 nº 17). Mas a fase A **cria** um novo caminho de leitura do holdout
   (script do freeze — **E12**) que a fase D não cobre. A dependência
   H1→F4-BASE está certa; falta a dependência inversa (F4-BASE→H1: tudo que
   a fase A criar e que leia `history_4y/` entra no inventário H1).
4. **SAMP-1 × U06** — inversão já registrada como X2 (resposta §5.13).
   Confirmada: a classe "sem poder estatístico" (resposta §3.2) exige poder,
   que vive na fase E (U06), enquanto SAMP-1 é fase C. Conteúdo resolvido na
   §4.5; sequenciamento formal pendente (X2).
5. **BORDA (fronteira) depende de SEL-2/motor forward** (plano §5.3) — mas o
   teste de fronteira precisa existir **antes** da primeira avaliação
   forward (Fase 4 §9.2 risco 2: off-by-one indetectável nos números). O
   plano põe a metade de fronteira na fase B e as avaliações forward só
   existem na Fase 4 — ordem suficiente, desde que a fase B feche antes de
   qualquer coleta forward. O plano não declara essa precedência
   explicitamente (coleta é Fase 4, não deste plano) — registrado como
   observação, não erro.
6. **Nenhum upgrade depende de decisão que o Atlas não tomou, além dos já
   listados** (X2, X7/DH-B.5, DH-F4.1). Verificado contra resposta §5.14:
   as pendências restantes são as mesmas — nenhuma nova dependência
   não-decidida foi encontrada.
7. **SEL-2 depende de COST-1/U03** (E10) — novo elo: o plano §5.3 não lista
   COST-1 entre as dependências de SEL-2. Acrescentar.
8. **A identidade do experimento não cobre N/m** (E1) — novo elo: a
   reexecução da fase B (N novo, m novo) depende da extensão do descritor;
   sem ela, a reexecução via `run_experiment` é bloqueada pelo próprio
   mecanismo de proteção contra duplicata.
9. **I14 depende de B5** (§5.10, P2) — novo elo explícito: o vocabulário de
   motivos do acessor é o do `BootstrapOutcome` de B5; sem B5, o motivo
   "ausente" não tem definição estável.
10. **U04 depende de SAMP-1/SEL-MIX e vice-versa** — elo já no plano (§5.3);
    confirmado: sem bootstrap por célula, nenhuma célula sai de "sem
    evidência" (§4.4.3), e sem SAMP-1 a classe da célula não tem piso.
11. **EVO-2 depende de EVO-1, SEL-MIX/U04 e SAMP-1** — elo do plano §6 fase C;
    confirmado na §4.2.2 (o n da célula não é verificado hoje — defeito EVO-2).

## 6.6 Testes que podem mascarar problemas; riscos de alteração histórica, vazamento e contaminação

### 6.6.1 Testes que mascaram (além de M13, já conhecido)

| # | Teste / arquivo | Risco |
|---|---|---|
| T1 | `tests/test_learning_selector.py:181-193` (`_good_cell`, `wf_windows=6`) | **E14** — codifica a constante bugada; nenhum caso distingue `== 6` de `>= 6`. |
| T2 | `tests/test_data_collector.py:40-46` | **E15** — mock sem timeframe; Q2 invisível. |
| T3 | `tests/test_learning_lab.py:444` (`test_regressao_exp1_exp2`) | **E16** — só BTC 1h; WF 1d sem oráculo. Agravante: o teste lê `storage/history_4y/` (dados reais) e só passa com os arquivos presentes — na cópia sem `storage/`, a suíte dá 9 erros (diagnóstico §6). A suíte 580/580 depende de arquivos ignorados pelo git. |
| T4 | `tests/test_exp0_bootstrap.py:28` | M13 (já conhecido): só seed 42/200 resamples, sintético, mesmo processo. Não testa a configuração de produção (seed 7, 10.000 resamples) nem processos separados com `PYTHONHASHSEED` distintos. |
| T5 | `tests/test_learning_simulation.py:53-106` | Série sintética com tendência de alta e ruído ("sempre há sinal"), n=500, warm-up 250 — o ciclo roda em modo `backtest` (n < 6730), logo **o caminho WF nunca é exercitado na simulação**; o teste asserta conclusão do ciclo, não sanidade das métricas. |
| T6 | `tests/test_core_holdout_access.py` | Testa `open_holdout()` com DF sintético e aprovações falsas — **não testa** o caminho real que contornou o guard (scripts lendo `history_4y/` + `split_development` direto). O guard existe na função; o buraco está nos chamadores, sem teste. É exatamente o H1. |
| T7 | `tests/test_exp1_collection.py:19-20` | Importa o script `collect_history_4y.py` para testá-lo — o teste valida o script que **gera** os dados que os demais testes leem; se o script mudar, teste e dados mudam juntos (oráculo auto-referente). |
| T8 | `tests/test_learning_engine.py` (`TestPfConsistency`, citado no RELATORIO_FASE3 §3.3) | Bom teste (PF 2,00 por soma de retornos vs 1,82 em moeda) — registrado aqui como **contra-exemplo**: é o padrão que os testes acima não seguem. |

### 6.6.2 Riscos por fase do plano (A–F) — o que impede (ou não) cada um

| Risco | Onde pode ocorrer | O que impede | O que NÃO impede (gap) |
|---|---|---|---|
| Alteração histórica (UPDATE em linha gravada) | Fase A (script one-shot das 14 erratas); fase B (recorrigição FAM-1) | Append-only + cadeia de hashes + `verify_integrity()`; erratas como novos registros (decisão 2); recorrigição como tabela de reinterpretação, não UPDATE | O critério objetivo de B5 no plano (§3.3) ainda exige "`correction_of` preenchido" — coluna que `learnings` **não tem** (X5, já conhecido): um implementador literal tentaria ALTER TABLE ou falharia o gate. |
| Vazamento de holdout | Fase A (script do freeze — **E12**); fase D (fechamento H1); testes de regressão | Recusa de `segment="holdout"` no lab; `open_holdout` com aprovação/consumo | O inventário H1 não inclui o script do freeze (E12); a decisão 3 deixa o destino dos testes em aberto (E12); `test_regressao_exp1_exp2` continua lendo `history_4y/` até a fase D. |
| Contaminação de avaliações (mistura de metodologias) | Fase B (reexecução com N=10.000/m=15) | Nada — ver **E11** (mistura de Ns) e **E1** (identidade não distingue N/m/WF). O gate de saída da fase B pede "lista de mudanças de veredito", mas não atomicidade nem registro do N por avaliação. | A identidade (E1) impede até a reexecução em si via `run_experiment`. |
| Contaminação por reexecução duplicada | Fase B/C (reexecuções em cópia) | `DuplicateExperimentError` + checagem dentro da transação | O mesmo mecanismo que protege contra duplicata **bloqueia** a reexecução legítima com parâmetros novos (E1) — a proteção e o bloqueio são o mesmo código. |
| Reescrita via revert | Qualquer fase (`git revert` dos commits) | Plano §6: rollback de dados é novo registro append-only + checkpoint, nunca UPDATE/DELETE | Nada impede um `git revert` de apagar o **código** do teste que guarda um parâmetro (ex.: E14) sem apagar o dado — o revert de código e o revert de dados têm granularidades diferentes e o plano não amarra os dois. Menor. |
| Contaminação forward/dev | Fase 4 (não deste plano) | Separação por segmento + teste de regressão (§4.2.5.3) | O teste de separação ainda não existe (F4-BASE, fase A) e a metade de fronteira (BORDA) só fecha na fase B — a coleta forward (Fase 4) não pode começar antes, mas nada no plano deste ciclo trava a coleta se a Fase 4 for autorizada antes da fase B fechar (DH-F4.1 pendente — X3). |

## 6.7 O que foi verificado e está correto (amostra auditável)

Verificações independentes da auditoria que **confirmam** documentos anteriores:

1. **R1/N=10.000 — matemática correta.** Piso `1/(N+1)`; mínimo corrigido com
   m=15: `30/10001 ≈ 0,0030 < 0,01` (12m) e `< 0,04` (24m); N mínimo 3.000
   (`30/3000 = 0,01` exato, não passa no `<` estrito); teto m ≤ 50 aos 12m
   e m ≤ 200 aos 24m. Fórmulas conferidas em `strategies/r1.py:84-90` e
   `learning/selector.py`. Resposta §2.1–1.3 confirmada.
2. **Resolução no limiar (resposta §5).** Com m=15, N=10.000, o A7 de 12m só
   passa com k ≤ 2; erro relativo de Monte Carlo no limiar ~55%; P(k ≤ 2) ≈ 0,35.
   Com N=100.000, k ≤ 32 e erro ~17% — as contas da proposta P1 conferem.
3. **Recomputação R1 — nenhum veredito muda.** Menor p bruto histórico 0,1528
   (trend_rsi BTC 1d); `0,1528 × 30 = 4,58 → 1,0`. Todos os 15 p corrigidos
   (m=14 e m=15) são 1,0. FAM-1/m=15 não muda número nem estado.
4. **Erratas B5 — números conferidos no banco.** Seq 4 (macd BTC 1h global):
   `ci_low = −0,0059`, R1 p=0,2517, statement literal "…com evidência de
   vantagem" — confere. Seq 12 (macd BTC 1d): bootstrap `None`, 4 trades —
   confere. Seq 28 (macd MXRF11 1d): 2 trades — confere. Textos das 2
   hipóteses motoras conferem literalmente com a resposta §1.
5. **Reclassificação SAMP-1 (resposta §3.5) — contagem confere.** Os 14
   aprendizados B5 são 9 globais + 5 células (não "6+8" como resumido em
   outros textos): viram 3 "sem poder" + 11 "sem evidência". As 3 "negativas"
   entre as 15 combinações satisfazem `ci_high < δ = 0,2%`. O IC todo negativo
   de PETR4 TrendRSI (`ci_high = −0,0131`, n=14, 13 meses) é a evidência
   negativa mais forte do banco e está corretamente classificado.
6. **WF 2/3 vs 1/3 (MACD ETH 1d).** Conferido na cópia: `wf_windows=3`,
   `wf_windows_pf_gt_1=1`; o RELATORIO_FASE3 §5.3 diz 2/3. Divergência real,
   já registrada — confirmada, não contada como erro novo.
7. **Emolumentos B3 ~0,03% — verificado com fonte externa.** A tabela oficial
   da B3 (operações regulares, ADTV até R$ 3 mi) totaliza **0,0300%**
   (negociação 0,0050% + CCP 0,02240% + TTA 0,0026%); day trade 0,0230%.
   O "~0,03%" da decisão 9 tem fundamento — mas nenhum documento do ORION
   cita a fonte, e o valor **varia com o ADTV** (0,0225% acima de R$ 3 mi) e
   com o tipo de operação. Ver §6.8, decisão 9.
8. **A4 (0,2%/trade) é coerente com A6.** Custo ida-volta cripto 0,30%
   (0,1% + 5 bps por lado); B3 forward 0,30% (0,05% + 10 bps por lado).
   Expectância líquida de 0,2% sobrevive ao estresse A6 (×1,5 = +0,15 pp de
   custo) com margem de 0,05 pp. A arbitrariedade restante é só a escolha de
   0,05 pp de margem, que não está justificada em nenhum documento.
9. **Bootstrap — índices do IC corretos.** `strategies/bootstrap.py`:
   `low_idx = floor(0,05·10000) = 500`, `high_idx = ceil(0,95·10000)−1 = 9499`
   — percentis 5%/95% aproximados, sem viés material. `MIN_MONTHS = 12`
   e a média ponderada por trades (não por meses) conferem com o código;
   a divergência é só de docstring ("meses completos"), já registrada como
   NMONTHS — ver E9 para a consequência sobre o critério A2.
10. **Contagem 21.922 vs 21.923 — sem contradição.** A soma dos componentes
    listados na resposta §3-H1 dá 21.923; o "21.922" do RELATORIO_FASE3 §5.2
    é a contagem antes da escrita do próprio relatório de verificação (+1).
    Não é erro.
11. **Fórmulas, parâmetros e limiares conferidos no código** (auditoria §4):
    R1 `(1+k)/(1+N)` — confere (falta só a palavra "unilateral" na docstring —
    R1-DOC, já conhecido); Bonferroni `min(1, p·2m)` — confere (ver E8);
    bootstrap (blocos por mês de entrada, seed 7, 10.000 resamples, IC 90%,
    mín. 12 meses) — confere; walk-forward — fórmula confere (mas 1d usa
    250/125 só nos scripts — E2); PF, expectância, B&H diluído, drawdown,
    binomial, custos no backtest, seeds do R1, Calmar — conferem como
    documentados (ver E17 para o B&H bruto vs líquido).

## 6.8 Veredito por decisão do Atlas (1–12)

| # | Decisão | Veredito | Fundamento |
|---|---|---|---|
| 1 | Atlas assume auditoria; Kaua autoridade final | **VERIFICADA** (com ressalva) | Coerente com a saída do Luffy e com o gate morto (§9.1). Ressalva: o Atlas audita agora decisões que ele próprio propôs (2–12); a independência repousa só em Kaua como autoridade final — aceitável, mas deve ficar registrado que não há auditor independente neste ciclo. |
| 2 | B5 condicionada ao texto canônico; 14 erratas individuais | **VERIFICADA** | Números das erratas conferidos no banco (§6.7 item 4); textos das 2 hipóteses motoras conferem; revisão (não revogação) das hipóteses é metodologicamente correta. Pendência herdada: X5 — corrigir o plano antes da fase A. |
| 3 | H1 opção A | **CONTESTADA — parcial** | A opção A (fato histórico + proibição de repetição) é sólida. Mas o destino dos testes não foi decidido (delegado à implementação — **E12**) e o script do freeze ficou fora do inventário H1 (**E12**). A decisão fecha o passado e deixa o futuro em aberto na metade que o plano exigia decidir. |
| 4 | A7/R1: N 1.000 → 10.000; alfa 0,01/0,04 provisório | **VERIFICADA na matemática; CONTESTADA na execução** | Matemática verificada (§6.7 itens 1–2). Mas: (a) a limitação de resolução no limiar (k ≤ 2, erro ~55%) continua sem decisão entre P1 (N=100.000) e P2 (documentar + k explícito) — a resposta a propõe, o Atlas não a decidiu; (b) a mudança de N **não é executável via `run_experiment`** por causa de **E1** (identidade não cobre N). Conta como contestada (parcial). **Atualização desta revisão:** a recomendação agora é N=100.000 (§3.4.4), o que resolve (a) se aprovado; (b) continua bloqueando até E1 ser corrigido. |
| 5 | FAM-1: m=15 (V2 na família global) | **VERIFICADA** | Aritmética conferida (§6.7 item 3): todos os p corrigidos permanecem 1,0; nenhum veredito muda. Ressalva: a interação com o fator 2m (E8) não foi enfrentada — a decisão acerta o m, mas não diz se a família decisória é m ou 2m. |
| 6 | SEL-1 opção B (≥ 4 e ≥ 2/3) | **CONTESTADA** | **E3** (arredondamento não decidido; fração não-monotônica) e **E4** (1d). A opção acerta no caso 1h/14 janelas, mas como decidida é subespecificada (falta a regra de arredondamento) e produz um endurecimento não-intencional nos casos pequenos. |
| 7 | SEL-2 via `evidence_summary`, sem ampliar C6 | **CONTESTADA — insuficiente** | O mapeamento é viável, mas: uma reprovação gravada como `action="ficar_de_fora"` + `evidence_summary.decision="reprovar"` é indistinguível de um inconclusivo para qualquer consumidor que leia só `action` (monitor, painel, `recommend()` futuro) — o plano já flagra o risco (SEL-2 item (b)) e a decisão não o trata. Falta exigir marcador legível por máquina + teste de que consumidores distinguem reprovar de inconclusivo. Sem isso, a reprovação pode "sumir como ficar_de_fora comum". |
| 8 | BIN-1 complementar, sem inventar nulo | **VERIFICADA** (com ressalva) | Quarentena correta; o seletor nunca usa o binomial (verificado no código); `compute_metrics` o armazena rotulado como complementar. Ressalva: **E8** — o binomial continua contando na família 2m, o que contradiz em parte a quarentena. |
| 9 | Custos ~0,03% / 10 bps; proventos ajustados | **CONTESTADA — parcial** | Emolumentos ~0,03% **verificados** com fonte (tabela B3: 0,0300% total, ADTV ≤ R$ 3 mi — §6.7 item 7); o 0,05%/lado inclui margem, defensável. Mas: (a) o **slippage de 10 bps não tem fonte nem medição** — nenhum documento cita spread, profundidade ou leilão medidos; "conservador" é afirmação sem número; (b) o valor varia com ADTV/tipo de operação e a versão congelada não prevê isso; (c) proventos "ajustado como padrão" é correto como default, mas o tratamento histórico é desconhecido (resposta §9 — registrado). O que falta: medir ou justificar 10 bps (ex.: spread médio observado nas séries) antes do congelamento. |
| 10 | SAMP-1 sem congelar número arbitrário; sensibilidade | **VERIFICADA** (como processo) | A sensibilidade foi feita (piso 10 recomendado, não decidido — correto); as 4 classes são particionadas e verificáveis (§6.7 item 5). Pendência herdada: X2 (a classe "sem poder" exige U06, fase E) — a decisão não cria o problema, mas o plano precisa sequenciá-lo antes da fase C. **Atualização desta revisão:** a recomendação mudou para piso 5 (§4.7), porque o fundamento do 10 (binomial) foi descartado — ver DV-2. |
| 11 | I14 preservar contrato; investigar sem leitura direta | **CONTESTADA — insuficiente** | É o conflito X1 (resposta §5.13), confirmado: a única solução trabalhada no plano é ler `evaluations` direto; o Atlas pede que se investigue uma solução sem leitura direta, sem identificar nenhuma alternativa existente. **Atualização desta revisão:** a investigação encontrou a solução (c) — acessor mediado (§5) — que satisfaz a intenção da decisão. A decisão passa a ser decidível: (c) ou fallback (a). Ver DV-3. |
| 12 | U05/U13: quarentena + OpenTimestamps primeira opção; limiares a calibrar | **CONTESTADA — parcial** | Quarentena/divergência e volume zero sinalizado: corretos e coerentes com a preferência registrada do Atlas. Mas: (a) **OpenTimestamps "após validação técnica"** — não existe validação técnica no repositório (sem cliente `ots`, sem ensaio, sem teste, sem critério do que conta como validação, sem responsável e sem prazo); o plano o listava como uma de três opções sem preferência, e a escolha do Atlas é uma preferência, não uma validação; (b) "limiares ainda a calibrar" não nomeia V9 (±30%/±25%) — a resposta §5.12 já registra a ambiguidade; (c) o destino do volume zero (quarentena vs rejeição vs flag) continua aberto (fase D). |

**Contagem: 5 verificadas (1, 2, 5, 8, 10) e 7 contestadas (3, 4, 6, 7, 9, 11, 12).**
Das 7 contestadas, 4 são parciais com o núcleo correto (3, 4, 9, 12) e 3 são
insuficiências de especificação (6, 7, 11). **Atualização desta revisão:** a
decisão 11 deixa de ser "sem solução conhecida" (a solução (c) foi encontrada
— §5); a decisão 4 ganha recomendação de N=100.000 (§3.4.4); a decisão 10
ganha recomendação de piso 5 (§4.7). As três continuam pendentes de decisão
humana (§7).

---

# 7. Lista de decisões que ainda exigem autorização humana

Consolidação de: plano §8 (DH-0.1 a DH-F.1), as 7 decisões contestadas do
Atlas (§6.8), as 7 pendentes do SAMP-1 (§4.8) e as levantadas pela auditoria
(§6.2, §6.8 item 10). Nenhuma delas foi tomada aqui. "Destrava" indica o
trabalho que só anda depois dela.

## 7.1 Trava tudo (entrada da Etapa 4)

| # | Decisão | Decisor | O que destrava |
|---|---|---|---|
| P-01 | **DH-§8.1 / DH-F4.2** — Substituir o gate morto do Luffy: quem autoriza os experimentos da Fase 4 agora (Atlas como auditor + Kaua?) e o que fazer com o veredito NÃO VERIFICADO da Fase 3 | Kauã (autoridade final), com proposta do Atlas | Toda a Fase 4; F4-BASE; experimentos 4.2+. |
| P-02 | **DH-F4.1** — Autorizar o início da Fase 4 (escopo `fase`, `phase_id="Fase 4"`) e cada experimento (escopo `experimento`) | Kauã | Qualquer implementação da Fase 4; a correção B5 (4.1) pode começar antes só com autorização explícita. |

## 7.2 Trava a fase A

| # | Decisão | Decisor | O que destrava |
|---|---|---|---|
| P-03 | **DH-§8.2 / DH-F4.12** — Pré-aprovar o texto canônico das 14 erratas B5 (§2.1) e a revisão das 2 hipóteses motoras (§2.2) — ou a revogação como alternativa | Kauã/Atlas | Execução do script one-shot das erratas (a correção de código do B5 pode andar sem ele; a errata, não). |
| P-04 | Aprovar o **texto substituto do critério B5** do plano (§2.3) e o vínculo `errata_de:` | Kauã/Atlas | Gate de saída da fase A (o critério objetivo, como escrito, é inexequível — X5). |
| P-05 | Aprovar a **correção das 17 referências §6.1/§6.2** do plano (§2.4) | Kauã/Atlas | Leitura correta do plano nas fases A–F. |
| P-06 | **DH-F4.7** — Aprovar os 7 instantes de congelamento por série (§4.2.1.2) | Kauã/Atlas | `docs/FREEZE_FORWARD_v1.json` e F4-BASE. |
| P-07 | **DH-F4.8** — Confirmar a exceção `!storage/forward/` no `.gitignore` e a retenção dos lotes | Kauã/Atlas | F4-BASE; versionamento dos dados forward. |
| P-08 | **DH-F4.13** — Confirmar a emenda aditiva do vocabulário `forward` | Kauã/Atlas | F4-BASE (`segment="forward"` em `lab.py` + `contracts.py`). |
| P-09 | **DH-F4.4** — Holdout no pacote de auditoria: sim ou não | Kauã/Atlas | `montar_pacote.py` (padrão do desenho: não; hashes + relatório de execução). |
| P-10 | **DH-F4.9** — Hospedagem do agendador de coleta | Kauã/Atlas | Coleta forward (Fase 4 §10.4); sem ela, o patamar 0 nunca é atingido. |
| P-11 | **G1 — isenções** — Enumerar chamadores legítimos de `run_experiment`/`learn()` e eventuais isenções ao `require()` | Kauã/Atlas | A imposição de G1 (portão de entrada da fase B). |
| P-12 | **E12** — Incluir o script do freeze no inventário H1 e submetê-lo à mesma regra (sessão com aprovação ou leitura só de manifestos, sem séries) | Kauã/Atlas | Fase A sem criar um caminho novo de leitura do holdout fora do fechamento da fase D. |

## 7.3 Trava a fase B (núcleo estatístico e congelamento de critérios)

| # | Decisão | Decisor | O que destrava |
|---|---|---|---|
| P-13 | **DH-§8.4 / DH-F4.5 (N do R1)** — N das simulações do R1. Recomendação: **N=100.000** (§3.4.4); alternativa documentada: N=10.000 com a limitação k ≤ 2 e potência 0,677 aceitas e registradas | Kauã/Atlas | Congelamento do R1, reexecução da fase B, qualquer experimento novo. |
| P-14 | **DH-§8.4 / DH-F4.5 (alfa)** — Confirmar a repartição de alfa 0,01/0,04 (provisória) ou alterá-la antes do congelamento | Kauã/Atlas | FAM-1, U17, SEL-2, congelamento de critérios (C5). |
| P-15 | **DH-B.2 (família)** — Confirmar a regra única R-FAM (§3.5.4): m=14 nos registros históricos e nas erratas; m=15 para decisões futuras e para a janela histórica como um todo; autorizar a tabela nova do livro-razão (U17) | Kauã/Atlas | FAM-1/U17; qualquer recorrigição. |
| P-16 | **E8** — Família decisória: m (R1 apenas) ou 2m (conservadorismo deliberado, com o preço registrado) | Kauã/Atlas | Congelamento de critérios, U17, SEL-2. |
| P-17 | **DH-§8.5 (SEL-1)** — Reparo do WF `== 6`: (a) `==` → `>=`; (b) `>=` + piso proporcional; (c) janelas fixas; (d) blocos A8 como substituto — **e** a regra de arredondamento de SEL-1B (`ceil`) e o tratamento do piso ≥ 4 (E3: pré-condição `wf_windows ≥ 4` separada da fração, ou não-monotonicidade aceita e documentada) | Kauã/Atlas | SEL-1, SEL-2, qualquer decisão forward que use WF (C6). |
| P-18 | **DH-F4.3 (C6)** — Contrato C6: manter o mapeamento de `reprovar` via `evidence_summary` ou ampliar o enum de `action` — **e** exigir marcador legível por máquina para "reprovar" + teste de que consumidores distinguem reprovar de inconclusivo (decisão 7, contestada) | Kauã/Atlas | Forma do registro da reprovação (SEL-2). |
| P-19 | **DH-F4.5 (critérios)** — Aprovar os limiares A1–A12/R1–R4, o tratamento de PF `inf` (PF-inf), o multiplicador A6 ×1,5 e o efeito mínimo A4 0,2%/trade — **incluindo** as correções: A6 por mercado (E5), A11 conjuntivo vs. aprovação restrita (E6), R3 com `n_months ≥ 12` e R4 sobre blocos avaliados (E7), A2 contra meses esparsos (E9), A10 com benchmark bruto declarado (E17), e a documentação formal da limitação de resolução do A7 (§3.4.5) | Kauã/Atlas | Congelamento de critérios; SEL-2, COST-1/U03, U06. |
| P-20 | **DH-§8.6 / DH-F4.6 (custos)** — Confirmar emolumentos (~0,03%) e slippage 10 bps; proventos: ajustado como default ou eventos separados — **e** medir ou justificar o slippage de 10 bps antes do congelamento (decisão 9, contestada) | Kauã/Atlas | COST-1/U03 (C7), PROV (fase D), `forward_costs_v1`. |
| P-21 | **E1** — Estender o descritor do experimento com `wf_train_size`, `wf_test_size`, `r1_n_sims`, `bootstrap_n_resamples`, `family_m` (e `bootstrap_seed` / `r1_seed_base`) — ou aceitar formalmente que N/m/WF só mudam com hipótese nova | Kauã/Atlas | **Bloqueador técnico**: sem isso, a reexecução com N ou m novos é recusada por `DuplicateExperimentError` (ver fecho). |
| P-22 | **E2** — Congelar os tamanhos de WF por timeframe (`wf_1h = (4320, 2160)`, `wf_1d = (250, 125)`), incluí-los no descritor e no `result_summary`, corrigir o RELATORIO_FASE3 §3.2 | Kauã/Atlas | Reprodução das 1d, SEL-1B, regressão WF 1d. |
| P-23 | **E11 / D-31** — Gate de atomicidade da reexecução: tudo-ou-nada por conjunto de avaliações; enquanto houver mistura de Ns, o seletor recusa-se a decidir (falha fechada) | Kauã/Atlas | Reexecução da fase B com N novo. |
| P-24 | **D-30 (U17)** — Registrar o teto de m por marco como invariante do livro-razão (m ≤ 50/200 com N=10.000; m ≤ 500/2.000 com N=100.000) | Kauã/Atlas | U17 (fase B). |
| P-25 | **D-27 (Holm)** — Implementar Holm no lab (campo no `result_summary`) **ou** remover "reportada" da Fase 4 | Kauã/Atlas | Coerência do desenho §4.5.3. |
| P-26 | **BIN-1 (gap aberto)** — Decidir se uma hipótese nula alternativa deve ser proposta (novo trabalho, pré-registrado) ou se o binomial permanece permanentemente como métrica complementar rotulada | Kauã/Atlas | Só o eventual uso decisório futuro do binomial; a quarentena (fase B) não depende dela. |
| P-27 | **E10 / D-21** — Reordenar SEL-2/COST-1 (A6/COST-1 antes de SEL-2, ou SEL-2 delimitado a R1–R4 com A6 pendente registrado) e reposicionar DH-F4.5 para o gate de entrada da fase B (ou declarar limiares provisórios marcados como tais) | Kauã/Atlas | Ordem interna da fase B. |

## 7.4 Trava a fase C

| # | Decisão | Decisor | O que destrava |
|---|---|---|---|
| P-28 | **DH-C.1 / §10.2 A1 (SAMP-1)** — Valor final do piso de existência em `learn()`. Recomendação: **piso 5** (§4.7); alternativas: 0, 15, 30, por série — e o escopo (só global, com células gated pelo global — recomendado — ou também nas células) | Kauã (autoridade final), com parecer do Atlas | Implementação de SAMP-1 na fase C. |
| P-29 | **DH-F4.5 (A4)** — Efeito mínimo A4 (0,2%/trade proposto) | Kauã, com parecer do Atlas | Classes "evidência negativa" e "sem poder", cálculo de poder U06, SEL-2. |
| P-30 | **Onde vive a classe** (§4.4.5): campo novo `evidence_class` no contrato `LearningRecord` (recomendado, via (i)) ou só formato canônico no statement (via (ii)) | Kauã/Atlas (mudança de contrato) | Implementação de SAMP-1 na fase C. |
| P-31 | **Perna de n da classe negativa** (§4.4.2): manter sem exigir n ≥ 30 (recomendado) ou alinhar ao R1 do forward (ci_high < 0, n ≥ 30, n_months ≥ 12)? Se alinhar, PETR4 (n = 14) deixa de ser "negativa" e vira "sem poder" | Kauã/Atlas | Classes da §4.4; implementação de SAMP-1 na fase C. |
| P-32 | **DH-C.2 / A10 (I14)** — Escolher o acessor mediado (c) (§5.9) ou aprovar explicitamente o fallback (a) | Kauã/Atlas | Seção de bootstrap no relatório do monitor (fase C). |
| P-33 | **DH-C.3 (U04)** — Se o IC (de PF e por célula) vira critério futuro | Kauã/Atlas | Uso decisório do IC de PF/por célula; a implementação descritiva não depende dela. |
| P-34 | **DH-C.4 (B5b)** — Se o Atlas quiser que hipótese motora exija IC positivo para existir (nesse caso, a revogação das 2 hipóteses é a escolha correta — §2.2) | Kauã/Atlas | Geração de hipóteses motoras. |
| P-35 | **Enum separado para força da negativa** (§4.4.4) ou manter `baixa` para todas as classes não-positivas | Kauã/Atlas — decisão nova, não obrigatória | Não bloqueia a fase C. |
| P-36 | **Teste de entradas aleatórias por célula** (§4.4.3) — se um dia quiserem R1 por célula; hoje a perna R1 é "n/a por célula" | Kauã/Atlas — trabalho novo pré-registrado | Fora desta rodada. |
| P-37 | **Sequenciamento SAMP-1 × U06 (X2)** — Confirmar que a fase C pode usar o cálculo de poder da §4.5 como insumo documentado, sem aguardar a implementação de U06 na fase E | Atlas (auditoria) + Kauã | Fase C (SAMP-1). |

## 7.5 Trava a fase D

| # | Decisão | Decisor | O que destrava |
|---|---|---|---|
| P-38 | **DH-§8.3 (H1)** — Cargas passadas validadas retroativamente como fato consumado (opção A) ou `open_holdout` exigido em todo script que leia 4 anos, sem validação retroativa (opção B) — **e** o destino dos testes de regressão que leem `history_4y/` (E12): (i) sessão com aprovação, (ii) fixtures sintéticas, ou (iii) remoção | Kauã/Atlas | Scripts de carga e testes de regressão (C4); fechamento H1. |
| P-39 | **DH-D.2 (Q1/U05)** — Destino do volume zero: quarentena vs. rejeição vs. flag com bloqueio de SELL (a sinalização mínima no manifesto entra sem ela) | Kauã/Atlas | Q1 (bloqueio total) e U05. |
| P-40 | **DH-D.3 (PROV)** — Tratamento de proventos (mesma decisão que DH-B.6; aqui como trava de implementação) | Kauã/Atlas | PROV; comparabilidade B3/FIIs. |

## 7.6 Trava a fase E (upgrades)

| # | Decisão | Decisor | O que destrava |
|---|---|---|---|
| P-41 | **DH-E.1 (U05)** — Limiar de divergência entre fontes que dispara alerta/quarentena e destino das revisões | Kauã/Atlas | U05 (relaciona-se com DH-F4.11, limiar V9). |
| P-42 | **DH-F4.11 (V9)** — Limiar de alerta de salto de preço V9: ±30% (1h cripto) / ±25% (1d) propostos, ou outros valores | Kauã/Atlas | Validação forward V9; U05. |
| P-43 | **DH-E.3 (U13)** — Mecanismo de âncora externa: OpenTimestamps, gist ou outro carimbo externo — **e** o que conta como "validação técnica" do OpenTimestamps (critério, responsável, prazo) (decisão 12, contestada) | Kauã/Atlas | U13 (até lá, o nome correto é "espelho local" — M10). |
| P-44 | **DH-E.4 (U10)** — Pré-registro do estudo de regime (vol/volume) e, separadamente, qualquer mudança para ctx-v2 | Kauã/Atlas | U10 (só roda com pré-registro aprovado; só vira ctx-v2 com poder preditivo fora da amostra). |
| P-45 | **DH-E.5 (U11)** — Limiares do monitor v1 (§4.6.2) | Kauã/Atlas | U11 como aprovado (sem ela, os valores entram como provisórios e o relatório marca-os como tal). |
| P-46 | **DH-E.6 (U15)** — Cada ativo novo | Kauã/Atlas | Expansão do universo (o protocolo em si não precisa de decisão). |
| P-47 | **DH-E.7 (U16)** — Pré-registro do estudo de sazonalidade/horário e eventos B3 | Kauã/Atlas | U16 (só roda com hipótese, baldes e correção pré-registrados). |
| P-48 | **DH-E.8 (DH-F4.10)** — Publicação descritiva antes do patamar 2: boletins mensais de paper trades (descritivos, rotulados sem validade estatística) ou silêncio total até ~dez/2027 | Kauã/Atlas | Boletins; não trava código. |
| P-49 | **DH-E.9 (DH-F4.14)** — Envio ao auditor: anexação + confirmação ("já") do Kaua, com log de envio assinado | Kauã | Entrega do pacote de auditoria. |

## 7.7 Trava só o próprio item ou uso futuro

| # | Decisão | Decisor | O que destrava |
|---|---|---|---|
| P-50 | **DH-F.1 (DUP)** — Fundir `trend_rsi.py` e `trend_rsi_breakout.py` | Kauã/Atlas | Só a fusão das duas estratégias registradas (exige nova versão na biblioteca); o resto de DUP anda sem ela. |
| P-51 | **Correções documentais** — (a) RELATORIO_FASE3 §5.3 WF MACD ETH 1d para 1/3 (D-32); (b) `n_rows` da resposta à §15 §2.1 para 17.544/731/502 (D-33); (c) defeitos (f1)/(f2) da resposta à §15: §4.2/§5 cortada e distribuição de n das células (D-34); (d) reformulação da conclusão da resposta §6 sobre as 1d (E4) | Kauã/Atlas | Documentos (fase F / erratas documentais). |
| P-52 | **`symbol`/`timeframe` do `AnalysisReport` consolidado** — proposta: `symbol="CONSOLIDADO"`, `timeframe="—"`, com o `summary` declarando o escopo (§2, ponto aberto) | Kauã/Atlas (detalhe de desenho do script) | Script one-shot das erratas (não muda nenhum texto de errata). |

---

# 8. Plano de execução da Etapa 4, fases A–F (atualizado)

Base: plano §6, **atualizado** com tudo que esta revisão encontrou. Novos
pré-requisitos e novos testes estão marcados como **[NOVO]**. Nada aqui
autoriza execução: cada fase só começa com o gate de entrada passado
(§7) e só termina com o gate de saída passado.

## 8.1 Fase A — Fundações / integridade

**O que entra:** N1, N2 (mesmo commit, testes separados), VERIF-OK
(reproduzir primeiro; se não reproduzir, fechar como "não reproduzido" com o
teste como prova — plano §10.1 nº 6), CLEAR-RO, SET-FREEZE, B5 completo
(erros tipados, `bootstrap_eval_detailed`, `_verdict`, `_global_confidence`,
I13, I15, PF-None, B5b, teste de determinismo M13 como teste (b) do pacote
B5), as 14 erratas append-only + `AnalysisReport` consolidado (textos em §2.1,
vínculo `errata_de:`, texto substituto do critério B5 em §2.3), G-LUFFY
(substituição documental do gate; Atlas como auditor), F4-BASE (diretórios,
`docs/CONVENCOES_CONTAGEM.md`, `docs/FREEZE_FORWARD_v1.json` gerado por
script, `scripts/montar_pacote.py`, `scripts/verificar_pacote.py`,
`scripts/verificar_preparacao_fase4.py`, exceção `!storage/forward/` no
`.gitignore`), D2/I7 (atestação regenerada), D6, M4, M10, M6/D8, NMONTHS
(docstring), GITIGNORE (`*.sqlite`, `*.log`; `evidencias/` **não** ignorado),
inventário G1 (enumeração dos chamadores legítimos de `run_experiment`/
`learn()`), BORDA — metade de truncamento (teste com `montar_pacote.py` já
existente).

**O que fica de fora:** qualquer mudança de critério estatístico (FAM-1,
SEL-1, SEL-2, A7-1, COST-1); qualquer toque em scripts de carga ou testes de
regressão com holdout (H1 — fase D); qualquer experimento novo ou reexecução
que grave no banco real.

**[NOVO] Pré-requisitos adicionados por esta revisão:**
- P-03, P-04, P-05 decididas (textos das erratas, texto substituto do
  critério B5, correção das 17 referências §6.1/§6.2) antes da execução do
  script one-shot.
- P-12: o script do freeze entra no inventário H1 antes de ser escrito
  (E12) — a fase A não cria caminho de leitura do holdout fora do
  inventário.
- O script one-shot valida cada marcador `errata_de:<learning_id>` contra os
  14 ids antes de gravar (ressalva de desenho, §2).

**Gate de entrada:** DH-§8.1 (substituir o gate do Luffy) decidida e
registrada; DH-F4.1 (autorização da Fase 4/4.1) decidida; DH-§8.2/DH-F4.12
(texto canônico das 14 erratas) pré-aprovado antes da execução do script
one-shot (a correção de código do B5 pode andar sem ele; a errata, não);
DH-F4.7, DH-F4.8, DH-F4.13 decididas (congelamentos, git, vocabulário
`forward`); `git status` limpo; HEAD `4471584` (atualizar para o HEAD vigente
na execução — o plano foi escrito sobre `4471584`; a revisão integrada é
sobre `104bc33`).

**Gate de saída (testes + critérios objetivos):** suíte completa passa (o
piso passa a ser o número vigente após as correções, registrado no relatório
— nunca afirmado de memória; os 2 testes que leem o holdout **não** são
executados); os 9 testes de regressão da Fase 4 §4.1.3 passam;
`test_append_minus_zero_preserves_chain` e
`test_canonical_value_timedelta64` passam (e falham sem a correção — teste
vermelho antes, verde depois); `verify_integrity()` = `ok` em cópia do banco
antes e depois, mesma contagem (21.923 linhas / 15 tabelas); as 14 erratas
existem (`SELECT COUNT(*) FROM learnings WHERE statement LIKE '%errata B5%'`
= 14, com o marcador `errata_de:` — **texto substituto do critério, §2.3**)
e os 14 aprendizados originais estão intactos; `python
scripts/verificar_ancora.py` com exit 0 e hashes conferindo com os 4
checkpoints; `grep -c "veredito do Luffy"` = 0 nas seções com função de gate;
`python scripts/verificar_preparacao_fase4.py` (G4.1) com exit 0; pacote
truncado em 30% mantém resumo legível (BORDA).

**Rollback:** `git revert` dos commits da fase em ordem reversa + suíte
completa + `verify_integrity()` em cópia. As 14 erratas, se já executadas no
banco real, **não** são revertidas por `git revert`: o rollback de dados é um
novo registro append-only por errata (revogação da errata, citando-a) + novo
checkpoint, nunca UPDATE/DELETE. A normalização N1/N2 é reversível sem
quebrar a cadeia: registros escritos com o valor normalizado (`0.0`)
continuam verificáveis pelo código antigo, porque o código antigo canoniza
`0.0` como `0.0`.

## 8.2 Fase B — Núcleo estatístico

**O que entra (nesta ordem, atualizada):**

1. **[NOVO] E1 — extensão do descritor do experimento** (`wf_train_size`,
   `wf_test_size`, `r1_n_sims`, `bootstrap_n_resamples`, `family_m`,
   `bootstrap_seed` / `r1_seed_base`) — **primeiro item da fase**, antes de
   qualquer reexecução. Sem ele, a reexecução com N/m novos é bloqueada por
   `DuplicateExperimentError`.
2. **[NOVO] E2 — congelamento dos tamanhos de WF por timeframe**
   (`wf_1h = (4320, 2160)`, `wf_1d = (250, 125)`), incluídos no descritor e
   no `result_summary`; correção do RELATORIO_FASE3 §3.2.
3. Implementação do piso A7-1 (N do R1 conforme DH-§8.4 — **N=100.000 se
   aprovado**, §3.4.4; regra de seed documentada junto com o N no
   `LabConfig` e no §8.1 — F-R1-5).
4. FAM-1 + U17 (livro-razão, tabela nova append-only com o rigor da Fase 2;
   **teto de m por marco como invariante do U17** — D-30; regra única R-FAM,
   §3.5.4; mesmo fator 2m para R1 e binomial — F-R1-2; decisão E8 sobre
   família decisória m vs 2m).
5. WF-1 (aritmética por mercado + perda metodológica dos blocos declarada em
   doc).
6. SEL-1 (reparo escolhido em DH-§8.5 **+ regra de arredondamento `ceil` e
   tratamento do piso ≥ 4** — E3; **teste que distingue `== 6` de `>= 6`** —
   E14).
7. PF-3 + PF-inf (semântica única de PF).
8. **[NOVO] COST-1 + U03 antes de SEL-2** (E10/D-21) — ou SEL-2 delimitado
   explicitamente a R1–R4, com A6 como item pendente registrado. A6
   reescrito **por mercado** (E5). Correção de F-R1-1 (`run_exp2.py` usa R1
   bruto como critério) e F-R1-2 (binomial corrigido por ×m, não ×2m).
9. SEL-2 (novo `check_criteria_forward`, R1–R4; **R3 com `n_months ≥ 12`,
   R4 sobre blocos avaliados** — E7; **A11 resolvida** — E6; **A10 com
   benchmark bruto declarado** — E17; **A2 contra meses esparsos** — E9;
   **marcador legível por máquina para "reprovar"** — decisão 7;
   **documentação formal da limitação de resolução do A7** — §3.4.5).
10. BIN-1 (quarentena: rótulo "métrica complementar — nunca critério de
    aprovação" + guarda de leitura; o gap do nulo permanece aberto).
11. M13 já fechado na fase A (verificação apenas); BORDA — metade de
    fronteira (testes com dados sintéticos).
12. **[NOVO] Holm** — implementado no lab (campo no `result_summary`) ou
    removido da Fase 4 como "reportada" (E13/D-27).

**O que fica de fora:** qualquer afirmação por regime (fase C); qualquer
reexecução que grave experimento sem aprovação vinculada (a imposição G1 é
gate de entrada desta fase); qualquer uso decisório do binomial; qualquer
mudança de limiar fora do que DH-§8.4/DH-§8.5/DH-F4.5 autorizaram.

**Gate de entrada:** DH-§8.4 decidida (opção (a), (b), (c) ou (a)+(b) —
antes de observar resultados); DH-§8.5 decidida (reparo (a)–(d); se (b), a
fração mínima); DH-F4.3 decidida (C6: mapeamento via `evidence_summary` ou
ampliação do enum); DH-§8.6/DH-F4.6 decidida (`forward_costs_v1` + proventos
— sem ela, COST-1/U03 não têm o que sensibilizar); imposição G1 ativa (C17);
fase A com gate de saída passado. **[NOVO]** DH-F4.5 reposicionada para o
gate de entrada da fase B (E10/D-21) — ou limiares provisórios declarados
como tais; P-21 (E1) e P-22 (E2) decididas.

**Gate de saída:** `tests/test_learning_family.py` (3 testes novos:
`family_m` único por janela, recorrigição com revogação append-only, p bruto
nunca decisório) passam; **`test_piso_r1_permite_a7_m15`** (renomeado de
`test_piso_r1_permite_a7_m14` — X4) passa (menor p corrigido alcançável para
m=15 < 0,01 no marco 12m e < 0,04 no marco 24m, conforme o N decidido);
SEL-1: `test_wf_criterio_satisfazivel_segmento_4y` (14/14 passa) e falha
fechada sem janelas passam; **[NOVO]** `test_wf_14_janelas_passa` e
`test_wf_7_janelas_passa` passam, mais teste de propriedade (para qualquer
`wf_windows ≥ 4`, o critério 4 depende só da fração, nunca da igualdade com
6) — E14; **[NOVO]** `test_regressao_wf_1d` passa (fixa `wf_windows` para uma
série 1d conhecida com o override 250/125) — E16; SEL-2: os 4 testes de
reprovação por critério + inconclusivo em dúvida + mapeamento sem mudar C6
passam; **[NOVO]** teste de que consumidores distinguem "reprovar" de
inconclusivo (decisão 7); PF-3: `test_pf_sem_perdas_unico` e
`test_pf_sem_trades_none_em_todas` passam; COST-1:
`test_sensibilidade_custos_a6` passa e o experimento base mantém o mesmo
`experiment_id`; BIN-1: `test_binomial_nunca_decisorio` e
`test_binomial_rotulado_complementar` passam; **[NOVO]** `test_r1_bruto_nunca_decide`
(F-R1-1) passa; **[NOVO]** teste de identidade do descritor: dois experimentos
com mesmo `hypothesis_id` e N/m/WF diferentes têm `experiment_id` diferentes
(E1); **[NOVO]** gate de atomicidade: reexecução com novo N é tudo-ou-nada por
conjunto de avaliações, verificada por teste; enquanto houver mistura, o
seletor recusa-se a decidir (E11); reaplicação às 15 avaliações em cópia do
banco lista as mudanças de veredito por critério (lista registrada; nenhuma
linha gravada é editada); suíte completa passa; `verify_integrity()` = `ok`
em cópia.

**Critérios de aprovação por item (atualizados):** cada item da fase B só é
considerado concluído quando seus testes passam **e** a decisão humana
correspondente (§7.3) está registrada. A reexecução com N novo só conta como
concluída se for atômica (E11) e se os novos registros citarem o N e o m
usados (E1).

**Rollback:** `git revert` dos commits da fase em ordem reversa. Atenção: a
tabela nova do livro-razão (U17), se já tiver linhas, não é apagada — o
revert do código deixa a tabela órfã e íntegra (tabela nova não quebra hashes
de linhas existentes); a reversão completa exige um registro append-only
declarando o abandono da tabela e um novo checkpoint. Significâncias
revogadas pela recorrigição **não** voltam por revert: a volta é uma nova
revogação-reversa append-only, registrada como tal.

## 8.3 Fase C — Consistência do ciclo de aprendizado

**O que entra (nesta ordem):** EVO-1 (filtro por evidência positiva, mesmo
predicado do motor); U04 (IC de PF + bootstrap por célula de regime — puxado
da fase E, R4); SEL-MIX (IC próprio por célula; campo marcado "sem IC
próprio" onde a célula não tem ≥ 12 meses); SEL-PF (unificação com a
definição canônica de PF-3); M11 (motivos distintos do critério 1); M12
(guarda explícita antes do sort em `recommend`); SAMP-1 (mínimo global em
`learn()` — para afirmação, A1 = 30; **o piso de existência segue a decisão
pendente: recomendação piso 5, §4.7**; classes da §4.4 implementadas; **onde
vive a classe decidido** — §4.4.5); I14 (**acessor mediado
`bootstrap_status()` em `learning/adapters.py`, §5.9** — não mais "ler
`evaluations` direto" como primeira opção; fallback (a) só com aprovação
explícita; **teste-guarda `test_monitor_nao_le_bootstrap_json_direto`**);
MON-1; MON-2 (verificação de I13, I15, PF-None: os testes passam após B5, sem
reimplementação); EVO-2 por último (depende de EVO-1, SEL-MIX/U04 e SAMP-1).

**O que fica de fora:** qualquer mudança de ctx-v1; qualquer ativação
automática de estratégia; qualquer rodada de evolução no banco real antes de
EVO-1/EVO-2 passarem; qualquer mudança no contrato `PerformanceSnapshot`
(I14 usa a solução sem contrato).

**[NOVO] Pré-requisitos adicionados por esta revisão:**
- P-28 a P-37 decididas (piso SAMP-1, A4, onde vive a classe, perna de n da
  classe negativa, I14 (c) ou (a), U04 como critério, B5b, sequenciamento
  SAMP-1 × U06).
- P2 do I14: B5 concluído (fase A) — o vocabulário de motivos do acessor é o
  do `BootstrapOutcome` de B5.
- P3 do I14: contrato do acessor congelado nesta investigação antes de
  implementar (assinatura, retorno `FrozenDict`, semântica de cada motivo,
  fail-closed para `evaluation_id` desconhecido).

**Gate de entrada:** fase B com gate de saída passado; DH-F4.5 (critérios do
seletor forward, incluindo A11) decidida — sem ela, U11/MON-2 entram com
limiares provisórios e o relatório do monitor marca-os como tal.
**[NOVO]** DH-F4.5 já é gate de entrada da fase B (E10/D-21) — se a fase B
fechou com limiares provisórios, a fase C os herda marcados como tais e o
gate de entrada da fase C exige a decisão ou o registro explícito da
provisoriedade.

**Gate de saída:** `test_evolucao_recusa_sem_evidencia` passa; rodada de
`propose_from_learnings` em cópia temporária do banco gera 0 propostas a
partir dos 6 aprendizados `media` "sem evidência" e 0 propostas no total
sobre os 28 aprendizados após B5+EVO-1+EVO-2; `test_pf_regime_seletor_igual_motor`
passa (consolidação 1,12, tendência 2,07 — o PF do seletor deixa de passar o
corte 1,2 onde o do motor não passa); `test_linha_regime_tem_ic_proprio`
passa; critério 1 com motivos distintos passa;
`test_recommend_ordena_com_ci_low_none` passa; `test_learn_sem_minimo_global`
passa; `test_relatorio_monitoramento_explica_bootstrap_null` passa
(`grep -ci bootstrap` > 0 no relatório gerado); **[NOVO]**
`test_bootstrap_status_ok`, `test_bootstrap_status_poucos_meses`,
`test_bootstrap_status_sem_trades`,
`test_bootstrap_status_motivo_nao_registrado`,
`test_bootstrap_status_avaliacao_inexistente`,
`test_monitor_nao_le_bootstrap_json_direto` e
`test_snapshot_sem_mudanca_de_contrato` passam (§5.10);
`test_snapshot_sem_avaliacao_drawdown_none` e `test_degradacao_com_ic`
passam; suíte completa passa; `verify_integrity()` = `ok`.

**Rollback:** `git revert` dos commits da fase em ordem reversa. EVO-1/EVO-2
e SEL-MIX/SEL-PF são filtros e cálculos: o revert restaura o comportamento
anterior sem tocar em registros (nenhuma proposta gerada nesta fase vai ao
banco real antes do gate de saída; propostas geradas em cópia temporária são
descartadas com a cópia).

## 8.4 Fase D — Dados, governança e base de execução

**O que entra (nesta ordem):** D0 — base de execução: PERF (correção do
gargalo medido em `record_contexts`) + U12 (cache por hash + reexecução
incremental, implementados juntos — C14) e os 8 testes mínimos do ciclo de
TEST-FRACO (C15); H1 (implementação conforme DH-§8.3 — opções A/B + **destino
dos testes de regressão decidido** — E12/P-38); T1 (persistência de
`data_manifest_ref`); Q1 (sinalização de volume zero no manifesto; o bloqueio
total depende da decisão de destino — §10.2 A7); Q2 (registro de troca de
timeframe); GAPS (lista completa de gaps + cobertura declarada pelo lab);
PROV (marcação de proventos no manifesto + recusa de comparação entre
tratamentos); TOKEN-QS (header ou sanitização de logs, conforme o que a Brapi
aceitar); G1 — imposição já ativa desde a fase B (aqui: verificação de que
nenhum caminho de gravação ficou sem `require()`/`guard_*`).

**O que fica de fora:** qualquer leitura de `history_4y/` fora do caminho
guardado antes de DH-§8.3; qualquer mudança de fonte de dados (Yahoo primária
→ Brapi fallback mantida); qualquer reexecução de EXP-1/EXP-2 no banco real
sem aprovação vinculada de escopo `experimento`.

**[NOVO] Pré-requisitos adicionados por esta revisão:**
- P-38 (H1 + destino dos testes) decidida antes da implementação de H1.
- **[NOVO]** Teste do coletor que asserta o timeframe do DF retornado (ou a
  recusa quando ele diverge do pedido) e teste de integração contra os 10
  candles reais de volume zero (E15) — antes do fechamento de Q1/Q2.
- **[NOVO]** Antes de qualquer reescrita de testes para fixtures sintéticas,
  o parâmetro 250/125 já está congelado (E2, fase B) e o teste de regressão
  1d existe (E16, fase B) — a reescrita não pode eliminar o único registro
  executável do 250/125 sem substituto.

**Gate de entrada:** DH-§8.3 decidida (H1); DH-§8.6/DH-F4.6 decidida
(proventos — sem ela, PROV marca "tratamento desconhecido", nunca assume
ajustado); fase C com gate de saída passado.

**Gate de saída:** medição PERF repetida 3× no cenário do diagnóstico (cópia
`/tmp`, 19.750 contextos sintéticos BTC 1h): reexecução com 0 novos ≤ 2,0 s e
dedup ≤ 0,5 s, com conjunto dedupado idêntico ao de antes (0 duplicatas, 0
perdas); `grep -c "def test" tests/test_learning_simulation.py` ≥ 8 e os 8
testes do ciclo passam; `test_load_4y_sem_sessao_recusado` passa e
`grep -rn "period=\"4y\"\|history_4y" scripts/ tests/ strategies/` lista zero
ocorrências fora do caminho guardado; `test_experiment_persiste_data_manifest_ref`
passa; `test_volume_zero_sinalizado_no_manifesto` passa (10 candles listados);
`test_fallback_registra_troca_de_timeframe` passa; `test_gaps_completos_no_manifesto`
passa; `test_proventos_marcado_no_manifesto` passa;
`test_token_nunca_em_log_ou_url_registrada` passa; `grep -rn "require(\|guard_"
learning/lab.py learning/engine.py` ≥ 1 chamada em cada caminho de gravação;
suíte completa passa; `verify_integrity()` = `ok`.

**Rollback:** `git revert` dos commits da fase em ordem reversa. PERF/U12: o
revert restaura o caminho sem cache — o custo volta a ser o medido (8,3 s),
sem perda de dados, porque a chave de cache é derivada por hash e nenhum
resultado persistido depende do cache. H1: o revert reabre o caminho de carga
— por isso o revert de H1 só é feito junto com um registro append-only
declarando a reabertura temporária e o motivo; nunca silenciosamente.

## 8.5 Fase E — Upgrades U01–U20 na ordem de dependência

**Ordem interna (não alfabética — é a ordem das dependências):**

1. **U02** (sem dependências; alimenta U08 e U18) + **U06** (só precisa de A4
   decidido; se A4 mudar, o cálculo muda junto — **o conteúdo de U06 para as
   15 combinações históricas já está calculado na §4.5; a entrega é a
   implementação do cálculo como rotina do sistema**) + **U14** + **U19**
   (descritivos, só leitura — podem andar em paralelo entre si, fila F5).
2. **U03 já feito na fase B** (verificação apenas: contagem de avaliações cujo
   veredito depende do cenário de custos).
3. **U09** (depende de D2/I7, D6, M4, M6/D8, T1, F4-BASE — todos fechados) e
   **U13** (depende de D2/I7, M4, M10, F4-BASE, VERIF-OK + DH do mecanismo de
   âncora — **o que conta como "validação técnica" do OpenTimestamps
   definido** — P-43).
4. **U05** (depende de Q1, Q2, GAPS, PROV, T1, F4-BASE + DH de limiar/destino
   das revisões, relacionada a DH-F4.11).
5. **U18** (depende de SEL-PF, SEL-MIX, U02) e **U07** (depende de B5 e
   DOCS-parcial: o placar usa os dados corrigidos; a substituição da prosa à
   mão completa-se na fase F — ver plano §10.1 nº 16).
6. **U15** (protocolo; depende de FAM-1/U17 — o protocolo sem o livro-razão é
   só texto, e isso é declarado no próprio documento) e **U10** (só o desenho
   estatístico; depende de SEL-MIX/U04 + DH de pré-registro; a implementação
   do script e a coleta ficam fora desta rodada).
7. **U01** (por último entre os de alto impacto: depende de B5, EVO-1/EVO-2,
   PERF, TEST-FRACO e U12 — todos fechados) e **U11** (depende de I14, MON-1,
   MON-2, PERF, U07; limiares provisórios se DH-F4.5 não saiu).
8. **U08** (por último: depende de B5, SEL-MIX, SAMP-1, U02, U04, U19; os
   testes que dependem de U04-IC-de-PF ficam registrados como adiados, não
   inventados).
9. **U16** (estudo descritivo; depende do método de U10 + DH de pré-registro).

**O que fica de fora:** U20 (fase F, após DOCS — R6); qualquer mudança para
ctx-v2 (só com decisão humana e poder preditivo fora da amostra — U10);
qualquer uso decisório de U02/U06/U14/U19 (são descritivos/contexto, nunca
critério); qualquer expansão de universo (U15 é só o protocolo; cada ativo
novo precisa da sua decisão).

**Gate de entrada:** fases B, C e D com gates de saída passados; DH de
limiar/destino de U05 decidida; DH do mecanismo de âncora (U13) decidida;
pré-registros de U10 e U16 aprovados antes de rodar os estudos (nunca depois
de observar resultados).

**Gate de saída (por upgrade, benefício mensurável):** U01: 3 rodadas seguidas
sobre os mesmos dados em banco temporário → 2ª e 3ª com 0 experimentos novos,
com log do que foi pulado; U02: nº de avaliações com top-3 ≥ 30% do P&L
medido nas 15; U05: contagem de revisões/divergências/volume-zero por coleta
publicada (piso conhecido: 10 candles de volume zero no BTC 1h); U06: nº de
combinações reclassificadas para "sem poder" + n necessário para poder 80%;
U07: "quantas hipóteses vivas e por quê" respondida em < 1 s e erros
conhecidos com correção vinculada; U08: nº de favoritas com ≥ 1 teste de
refutação falhando, registrado como `AnalysisReport` (nunca muda estado);
U09: citações órfãs por relatório = 0 (gerador falha se uma citação não
resolver); U11: degradação injetada detectada na 1ª janela com o motivo
correto; U13: 100% dos checkpoints publicados com atestação válida;
U14/U19/U18: tabelas geradas e declaradas como contexto, não critério; U15:
documento com a regra de aumento de `m`; U10/U16: estudos pré-registrados
rodados só no desenvolvimento, com IC; suíte completa passa.

**Rollback:** por upgrade, `git revert` dos seus commits. Upgrades
descritivos (U02, U06, U14, U19, U18) revertem sem efeito em registros.
U01/U11/U13 revertem para o comportamento manual anterior; logs e manifestos
gerados permanecem como artefatos versionados (não são apagados — são
história de execução).

## 8.6 Fase F — Documentação, testes fracos, desempenho e higiene

**O que entra:** DOCS (`docs/RELATORIO_FASE3.md`, `docs/RESUMO_TECNICO.md` —
cada número conferido contra banco/código no momento da escrita, ou marcado
"sem critério objetivo", nunca dado como resolvido; **[NOVO]** correção do WF
MACD ETH 1d para 1/3 — D-32; correção do §3.2 sobre WF 250/125 — E2);
DEP (pin + lock, instalação limpa testada na VM); IDX (medido com U12 — se o
índice não for o gargalo, registra-se o tempo medido e arquiva-se, não se
corrige por palpite); U20 (memória de erros recorrentes, com o B5 como
primeiro modo catalogado); MORTO (remoção de código morto — `trend_rsi.py`
vs `trend_rsi_breakout.py` **não** se fundem, plano §10.1 nº 4); DUP
(unificação das duplicações restantes, com testes de equivalência por call
site); GOD (refatoração por função, com equivalência até a 4ª casa decimal);
UNUSED-IMPORTS (linter F401 = 0); NO-FROZENDICT (após B5); SLEEPS
(sincronização por evento; se um race real aparecer, ele é registrado como
problema novo, não escondido com sleep); FLOCK, ABS-PATH, ONE-SHOT
(arquivamento com guarda + `README.md`, sem prejulgar H1).

**O que fica de fora:** qualquer mudança de regra, parâmetro ou critério (esta
fase é a única que não pode mudar comportamento decisório — GOD e DUP provam
equivalência antes/depois); qualquer reescrita de aprendizado, avaliação ou
relatório gravado.

**[NOVO] O que entra também:** as correções documentais desta revisão
(D-33, D-34 — `n_rows` da resposta à §15 e defeitos (f1)/(f2) do documento de
resposta) e a reformulação da conclusão da resposta §6 sobre as 1d (E4).

**Gate de entrada:** fases A–E com gates de saída passados.

**Gate de saída:** checklist de DOCS por script + leitura passa (nenhum "Fase
3 não iniciada", nenhuma "aguardando auditoria final (Debi)" sem a ressalva
do §6 do plano); instalação limpa (`pip install -r requirements.txt`)
instala exatamente as versões pinadas e a suíte passa nesse ambiente;
`verify_integrity()` em banco sintético de 200 mil linhas completa em menos
de 7 s (ou o benchmark declara o tempo medido); `grep -rn
"stooq\|fetch_price\|empty_df\|list_stored"` = 0 (exceto teste removido —
ver plano §6 fase F para o restante do gate).

**Rollback:** por item, `git revert` dos seus commits. DOCS revertem sem
efeito em registros (documentos são história, não dados).

---

# 9. Checklist único para Kauã revisar e aprovar o conjunto

Itens marcáveis, cada um com a referência exata do documento. Marcar um item
significa: li a seção indicada e aprovo a recomendação (ou registro a decisão
alternativa ao lado). Nada é aprovado por omissão — item sem marca continua
pendente.

## 9.1 Erratas B5 e hipóteses motoras (§2)

- [ ] §2.1 — Aprovo os 14 textos canônicos finais das erratas B5 (E-B5-01 a
  E-B5-14), incluindo as 2 revisões (E-B5-01: explicação do `or 0`; E-B5-09:
  PF 1,21 é o segundo menor, não o menor).
- [ ] §2.1 — Aprovo o vínculo `errata_de:<learning_id>` em
  `evidence_refs_json` (sem ALTER TABLE) e a ficha de gravação (title,
  confidence `baixa`, `evidence_refs` com o marcador + `evaluation_id`).
- [ ] §2.2 — Aprovo a **revisão** das 2 hipóteses motoras (seq 16–17) com os
  textos propostos — OU decido pela **revogação** (e registro a decisão nova:
  hipótese motora exige IC positivo no desenvolvimento para existir).
- [ ] §2.3 — Aprovo o texto substituto do critério B5 do plano (§3.3, item 2).
- [ ] §2.4 — Aprovo a correção das 17 referências §6.1/§6.2 do plano
  ("§6.1 nº N" → "§10.1 nº N"; "§6.2 A?" → "§10.2 A?").
- [ ] §2 (ponto aberto) — Aprovo `symbol="CONSOLIDADO"`, `timeframe="—"` para
  o `AnalysisReport` consolidado (ou outra convenção — registrar aqui).

## 9.2 R1/A7 e família (§3)

- [ ] §3.4.4 — Decido o N do R1: **N=100.000 (recomendado)** OU N=10.000 (com
  a limitação k ≤ 2 e potência 0,677 aceitas e registradas).
- [ ] §3.5.4 — Aprovo a regra única R-FAM (m=14 nas erratas e nos registros
  históricos; m=15 para decisões futuras e para a janela histórica como um
  todo; mesmo fator 2m para R1 e binomial).
- [ ] §3.4.5 — Aprovo a documentação formal da limitação de resolução do A7
  (regra de k no limiar, k explícito em cada veredito, banda de fragilidade).
- [ ] §3.6 — Confirmo que o alfa repartido 0,01/0,04 continua provisório até
  o congelamento (ou registro a alteração).
- [ ] §3.7 — Registro que F-R1-1 e F-R1-2 entram na fase B (não nesta
  preparação) e que os scripts históricos ficam como fato.

## 9.3 SAMP-1 (§4)

- [ ] §4.7 — Decido o piso de existência em `learn()`: **piso 5
  (recomendado)** OU 0, 15, 30 ou por série — e o escopo (só global, com
  células gated pelo global — recomendado — ou também nas células).
- [ ] §4.4.2 — Aprovo as 4 classes (positiva / negativa / sem poder / sem
  evidência) com as definições operacionais dadas.
- [ ] §4.4.5 — Decido onde vive a classe: **campo novo `evidence_class`
  (recomendado, via (i))** OU só formato canônico no statement (via (ii)).
- [ ] §4.4.2 — Decido a perna de n da classe negativa: **sem exigir n ≥ 30
  (recomendado)** OU alinhar ao R1 do forward (PETR4 deixa de ser "negativa"
  e vira "sem poder").
- [ ] §4.5.3 — Decido o efeito mínimo A4 (0,2%/trade proposto) — ou registro
  a alteração antes do congelamento.
- [ ] §4.8 — Confirmo o sequenciamento SAMP-1 × U06: a fase C pode usar o
  cálculo de poder da §4.5 como insumo documentado, sem aguardar a
  implementação de U06 na fase E.
- [ ] §4.8 — Registro as decisões não-obrigatórias: enum separado para força
  da negativa (item 5) e R1 por célula (item 6) — decidir quando (e se)
  quiser, sem bloquear a fase C.

## 9.4 I14 (§5)

- [ ] §5.9 — Decido a solução I14: **acessor mediado (c) (recomendado)**
  OU fallback (a) com aprovação explícita — (b), (d2), (e2)–(e5) rejeitados.
- [ ] §5.9 — Decido se (e1) (`AnalysisReport` por ciclo com os motivos) entra
  como segundo passo opcional na fase C.

## 9.5 Conflitos, dependências e auditoria (§6)

- [ ] §6.2 — Li os 17 erros novos (E1–E17) e concordo com as correções
  propostas — OU registro divergência por erro (listar aqui).
- [ ] §6.2 E1 — Decido a extensão do descritor do experimento (ou aceito
  formalmente que N/m/WF só mudam com hipótese nova). **Atenção: sem isso,
  a Etapa 4 não pode reexecutar com N/m novos (bloqueador técnico, ver
  fecho).**
- [ ] §6.2 E2 — Aprovo o congelamento de WF 250/125 por timeframe.
- [ ] §6.2 E3 — Decido o arredondamento de SEL-1B (`ceil`) e o tratamento do
  piso ≥ 4 (pré-condição separada ou não-monotonicidade aceita e documentada).
- [ ] §6.2 E5 — Aprovo a reescrita de A6 por mercado.
- [ ] §6.2 E6 — Decido A11: conjuntivo sem aprovação restrita OU dois
  desfechos distintos.
- [ ] §6.2 E7 — Aprovo R3 com `n_months ≥ 12` e R4 sobre blocos avaliados.
- [ ] §6.2 E8 — Decido a família decisória: m OU 2m (com o preço registrado).
- [ ] §6.2 E9 — Decido A2: dois portões (12 meses distintos + cobertura
  mínima) OU manter só (i) e corrigir §4.2.6.2.
- [ ] §6.2 E10 — Aprovo o reordenamento SEL-2/COST-1 e o reposicionamento de
  DH-F4.5 para o gate de entrada da fase B.
- [ ] §6.2 E11 — Aprovo o gate de atomicidade da reexecução (tudo-ou-nada;
  falha fechada em caso de mistura).
- [ ] §6.2 E12 — Decido o destino dos testes H1 e a inclusão do script do
  freeze no inventário H1.
- [ ] §6.2 E13 — Decido Holm: implementar no lab OU remover "reportada" da
  Fase 4.
- [ ] §6.2 E17 — Aprovo a declaração do benchmark bruto em A10.
- [ ] §6.8 — Li o veredito por decisão do Atlas (5 verificadas, 7
  contestadas) e concordo — OU registro divergência por decisão (listar aqui).
- [ ] §6.8 decisão 9 — Decido como medir/justificar o slippage de 10 bps
  antes do congelamento.
- [ ] §6.8 decisão 12 — Defino o que conta como "validação técnica" do
  OpenTimestamps (critério, responsável, prazo) e nomeio V9 na calibração.
- [ ] §6.8 decisão 7 — Aprovo a exigência de marcador legível por máquina
  para "reprovar" via `evidence_summary`.
- [ ] §6.1 X2 — Confirmo o sequenciamento SAMP-1 × U06 (ver §9.3).

## 9.6 Decisões pendentes e plano de execução (§7, §8)

- [ ] §7 — Li a lista completa de decisões pendentes (P-01 a P-52) e
  confirmo que nenhuma delas foi tomada por este documento.
- [ ] §8 — Aprovo o plano de execução atualizado das fases A–F, incluindo os
  novos pré-requisitos e novos testes marcados como [NOVO].
- [ ] §8.2 — Confirmo que a fase B começa por E1 (extensão do descritor)
  antes de qualquer reexecução.
- [ ] Fecho — Li a resposta direta sobre o bloqueador técnico da Etapa 4 e
  concordo com o próximo passo indicado.

## 9.7 Correções documentais

- [ ] Correção (a) — Mapa §6.1/§6.2 → §10.1/§10.2 (17 ocorrências).
- [ ] Correção (b) — Critério B5 é plano §3.3 (linha 830), não §3.1.
- [ ] Correção (c) — SAMP-1: piso 10 → piso 5 (fundamento binomial
  descartado por proibição de Kauã).
- [ ] Correção (d) — N: recomendação N=10.000 (P2) ou N=100.000 (P1) →
  recomendação N=100.000.
- [ ] Correção (e) — Regra R-FAM (m=14 nas erratas/histórico; m=15 para o
  futuro).
- [ ] Correção (f) — Defeitos da resposta à §15: §4.2/§5 cortada (linha
  1130, `[truncated 6019 chars]`) e distribuição de n das células (26 valores
  para 25 células).
- [ ] Correção (g) — `n_rows` da resposta à §15 §2.1: 17.544 / 731 / 502.
- [ ] D-32 — RELATORIO_FASE3 §5.3: WF MACD ETH 1d para 1/3.
- [ ] DV-1 a DV-4 — Li as 4 divergências entre os rascunhos registradas no
  cabeçalho e concordo que nenhuma foi resolvida em silêncio.

---

# Fecho (exigido por Kauã)

## O que foi resolvido (com evidência em uma frase cada)

1. **As 14 erratas B5 estão em versão final revisada** — 12 conferem campo a
   campo com o banco sem nenhuma alteração e 2 tiveram o texto corrigido
   (E-B5-01 e E-B5-09), prontas para aprovação (§2.1).
2. **O vínculo errata→original está especificado e verificado no código** —
   o marcador `errata_de:<learning_id>` em `evidence_refs_json` funciona com
   o código atual (8 pontos de verificação, nenhum impedimento técnico) e
   `correction_of` é impossível sem ALTER TABLE (§2).
3. **A revisão das 2 hipóteses motoras está proposta** — revisão (não
   revogação), com textos canônicos prontos e a alternativa de revogação
   registrada para decisão (§2.2).
4. **O critério B5 do plano tem texto substituto** — o texto atual exige uma
   coluna inexistente e proibida de criar; o substituto usa o marcador
   `errata_de:` com provas por id (§2.3).
5. **O mapa das 17 referências §6.1/§6.2 do plano está corrigido** — destino
   correto é §10.1/§10.2, provado item a item, com a correção da resposta à
   §15 que apontava para a lista R1–R7 (§2.4).
6. **O R1 foi recomputado independentemente (15/15 exato com N=1.000) e os
   p-valores com N=10.000 e N=100.000 foram calculados** — nenhum veredito
   histórico muda em nenhum N, nenhum m, nenhum limiar (§3.3).
7. **O N do R1 tem recomendação quantificada** — N=100.000, com potência
   0,677 → 0,995 no marco de 12m e custo medido de 220 s/rodada (§3.4.4).
8. **A divergência m=14 vs m=15 tem regra única (R-FAM)** — os dois números
   coexistem sem contradição porque corrigem defeitos distintos, e a prova
   numérica mostra que nenhum veredito histórico muda entre eles (§3.5).
9. **O SAMP-1 foi refeito sem o binomial** — piso recomendado mudou de 10
   para 5, as 4 classes têm definições operacionais verificáveis, o poder
   U06/A4 foi calculado para as 15 combinações e a alavanca é o A4, não o
   piso (§4).
10. **O I14 tem solução recomendada** — o acessor mediado (c) atende à
    intenção do Atlas sem tocar no contrato, sem migração e sem tabela nova,
    com tabela comparativa de todas as opções e testes da fase C (§5).
11. **Os 17 erros novos da auditoria (E1–E17) estão mapeados com correção
    proposta cada um** — incluindo os 4 testes que mascaram problemas (E14–
    E16) e os 3 critérios inaplicáveis como escritos (A6, A11, R4) (§6.2).
12. **As 12 decisões do Atlas têm veredito auditado** — 5 verificadas e 7
    contestadas, com o fundamento de cada uma, e 3 delas ganharam atualização
    nesta revisão (4: N=100.000; 10: piso 5; 11: solução (c) encontrada)
    (§6.8).
13. **O plano de execução das fases A–F está atualizado** — com os novos
    pré-requisitos e novos testes (E1 antes de qualquer reexecução, teste que
    distingue `== 6` de `>= 6`, regressão do WF 1d, teste-guarda do acessor
    I14, gate de atomicidade) e critérios de aprovação e rollback por fase
    (§8).
14. **As 4 divergências entre os rascunhos foram registradas** — nenhuma
    resolvida em silêncio, com os dois lados e o que falta para decidir
    (DV-1 a DV-4, cabeçalho).

## O que continua pendente (com o motivo)

1. **Todas as decisões humanas (§7, P-01 a P-52)** — motivo: nenhuma decisão
   é tomada neste documento; cada uma precisa de Kauã (autoridade final)
   e/ou do Atlas, conforme indicado.
2. **A execução do script one-shot das 14 erratas** — motivo: depende da
   aprovação dos textos (P-03) e do texto substituto do critério B5 (P-04).
3. **O N do R1 (P-13) e a repartição de alfa (P-14)** — motivo: a recomendação
   é N=100.000, mas a decisão é de Kauã/Atlas, antes do congelamento e antes
   de qualquer experimento novo.
4. **O piso SAMP-1 (P-28) e onde vive a classe (P-30)** — motivo: a
   recomendação é piso 5 e campo novo `evidence_class`, mas ambas precisam de
   decisão humana antes da fase C.
5. **O I14 (P-32)** — motivo: a solução (c) é recomendada, mas a escolha
   entre (c) e o fallback (a) é de Kauã/Atlas.
6. **Os 7 critérios/condições contestados do Atlas (decisões 3, 4, 6, 7, 9,
   11, 12)** — motivo: cada um tem uma insuficiência demonstrada (E3, E8,
   E12, E1, marcador de reprovação, slippage sem fonte, validação do
   OpenTimestamps inexistente) que só se fecha com decisão humana.
7. **O destino dos testes H1 (P-38) e a validação técnica do OpenTimestamps
   (P-43)** — motivo: a decisão 3 deixou o destino dos testes em aberto e
   não existe validação técnica do OpenTimestamps no repositório.
8. **O efeito mínimo A4 (P-29) e a perna de n da classe negativa (P-31)** —
   motivo: dele dependem as classes "negativa" e "sem poder" e todo o cálculo
   de poder U06.
9. **O sequenciamento SAMP-1 × U06 (P-37)** — motivo: o conteúdo está
   resolvido (§4.5), mas a confirmação formal de que a fase C pode usar o
   cálculo como insumo documentado ainda falta.
10. **As correções documentais (P-51)** — motivo: dependem de aprovação para
    serem aplicadas aos documentos (RELATORIO_FASE3 §5.3, resposta à §15,
    reformulação da §6).

## Quais documentos foram criados ou corrigidos (e quais erros de documentos anteriores esta revisão corrigiu)

**Criado por esta revisão:**

- `docs/REVISAO_INTEGRADA_ETAPA3.md` — este documento (rascunho, não
  commitado).

**Nenhum documento anterior foi alterado por esta revisão.** As correções
abaixo são propostas neste documento, pendentes de aprovação — os arquivos
originais continuam intactos no HEAD `104bc33`.

**Erros de documentos anteriores corrigidos por esta revisão (propostas):**

| Erro | Documento | Correção proposta (neste documento) |
|---|---|---|
| Mapa §6.1/§6.2 errado (série "nº N" → lista R1–R7) e contagem contraditória (11 vs 17) | Resposta à §15 (X6; l. 46, 1899, 2218) | §2.4: 17 ocorrências; "§6.1 nº N" → "§10.1 nº N"; "§6.2 A?" → "§10.2 A?" |
| Critério B5 do plano citado como §3.1 | Briefings anteriores | §2.3: é §3.3 (linha 830) |
| Recomendação SAMP-1 piso 10 fundada no binomial | Resposta à §15 §3 (§2.3) | §4.7: fundamento descartado; recomendação piso 5 |
| Recomendação de N: N=10.000 (P2) ou N=100.000 (P1) | Resposta à §15 §2–§3 | §3.4.4: recomendação N=100.000 |
| m=14 e m=15 sem regra de reconciliação | Resposta à §15 §§1–2; plano; diagnóstico | §3.5.4: regra única R-FAM |
| §4.2/§5 da seção 3 cortada no arquivo (linha 1130: `[truncated 6019 chars]`) | Resposta à §15 | Registrado como defeito D-R3-1 (§6.1); conteúdo não reconstruído |
| Distribuição de n das células com 26 valores para 25 células | Resposta à §15 §1.2 | §4.1.2: distribuição verificada com 25 valores (soma 779) |
| `n_rows` dev 17.280 / 502–512 | Resposta à §15 §2.1 | Correção (g): 17.544 / 731 / 502 |
| E-B5-01: `media` atribuída ao `or 0` | Resposta à §15 §1 | §2, E-B5-01: explicação corrigida |
| E-B5-09: "PF 1,21 é o menor PF entre os 14" | Resposta à §15 §1 | §2, E-B5-09: "segundo menor PF" |
| Critério B5 do plano exige `correction_of` inexistente | Plano §3.3, item 2 | §2.3: texto substituto com marcador `errata_de:` |
| RELATORIO_FASE3 §3.2: "WF padrão 4320/2160" (omite o 250/125 das 1d) | `docs/RELATORIO_FASE3.md` §3.2 | E2 (§6.2): congelar WF por timeframe e corrigir o relatório |
| RELATORIO_FASE3 §5.3: MACD ETH 1d WF 2/3 | `docs/RELATORIO_FASE3.md` §5.3 | D-32: corrigir para 1/3 |
| Resposta §6: "nenhuma série 1d pode passar no WF" | Resposta à §15 §6 | E4 (§6.2): reformular para as avaliações registradas |

## O que permanece intacto no ORION

- **Banco real** (`storage/memory/orion_memory.sqlite`): não alterado — lido
  somente via cópias em `mode=ro` (`/tmp/revisao_integrada/orion_ro.sqlite`
  e `/tmp/orion_ro.sqlite`). Contagem inalterada: 21.923 linhas, 15
  avaliações, 28 aprendizados, 17 hipóteses, 7 recomendações, 779 trades.
- **Código de produção**: não alterado — nenhum arquivo de `core/`,
  `learning/`, `strategies/` ou `scripts/` foi modificado.
- **Holdout** (`storage/history_4y/`): não aberto nem consultado — os números
  de janelas do segmento de 4 anos são projeções aritméticas a partir dos
  tamanhos de segmento de desenvolvimento documentados, não leituras do
  holdout; os closes do desenvolvimento foram reconstruídos por truncamento
  com prova de equivalência (§3).
- **Commits**: nenhum commit feito — HEAD continua `104bc33`; este documento
  é um rascunho não commitado em `docs/REVISAO_INTEGRADA_ETAPA3.md`.
- **Registros históricos**: nenhuma avaliação, aprendizado, hipótese ou
  recomendação foi reescrita, atualizada ou apagada — as erratas B5 e a
  recorrigição FAM-1 são propostas como novos registros append-only, nunca
  UPDATE.
- **Decisões do Atlas**: nenhuma decisão foi tomada, alterada ou tratada como
  autorização de execução — as 12 decisões (PROPOSTA, 09/12/2026) foram
  auditadas (5 verificadas, 7 contestadas) e suas pendências listadas em §7.

## Existe algum bloqueador técnico para iniciar a Etapa 4?

**Sim — um bloqueador técnico direto, e um pré-requisito de decisão que o
acompanha.**

**Bloqueador técnico (E1 — erro 1 da auditoria): a identidade determinística
do experimento não cobre os parâmetros metodológicos N/m/WF.**

`learning/lab.py:152-170` (`_descriptor`) inclui `hypothesis_id, segment,
method, fee_pct, slippage_bps, warm_up, git_commit, data_manifest` — mas
**não** inclui `wf_train_size`, `wf_test_size`, `r1_n_sims`,
`bootstrap_n_resamples` nem `family_m`. Como `run_experiment` recusa
duplicata por `experiment_id` (`lab.py:340-344,451-455`), dois experimentos
com a mesma hipótese, mesmo manifesto e mesmo commit, mas com N do R1
diferente (1.000 vs 10.000 vs 100.000), `family_m` diferente (14 vs 15) ou
tamanhos de WF diferentes, têm o **mesmo** `experiment_id` — o segundo é
recusado com `DuplicateExperimentError`. Consequência: as decisões 4 (N
1.000 → 10.000/100.000) e 5 (m 14 → 15) do Atlas **não podem ser executadas
via `run_experiment`** sobre as mesmas hipóteses, e a "reaplicação às 15
avaliações em cópia do banco" exigida pelo gate de saída da fase B é
inexequível como escrita, salvo (a) registrar hipóteses novas — que quebram o
vínculo de linhagem com a hipótese original — ou (b) falsificar `git_commit`
no `LabConfig`, o que destrói a garantia de identidade. A correção proposta
(incluir os 5 parâmetros no descritor, antes de qualquer reexecução) é o
primeiro item da fase B atualizada (§8.2) e a decisão P-21 (§7.3). **Sem a
correção de E1, a Etapa 4 não pode reexecutar nada com N ou m novos — e
portanto não pode começar a fase B.**

**Pré-requisito de decisão que acompanha o bloqueador:** mesmo com E1
corrigido, a fase B não começa sem as decisões P-13 (N do R1), P-14 (alfa),
P-15 (R-FAM/U17), P-17 (SEL-1) e P-21 (E1) — todas pendentes de Kauã/Atlas.
A fase A (fundações/B5/erratas) não depende de E1 e pode começar assim que
P-01 a P-12 forem decididas; mas a fase A sozinha não é "a Etapa 4" — é a
preparação dela. O caminho é: decidir P-01–P-12 → executar a fase A →
decidir P-13–P-27 (incluindo E1) → executar a fase B.

**Outros impedimentos parciais (não bloqueiam a fase A, bloqueiam itens
específicos):** E2 (WF 250/125 não congelado — bloqueia a reprodução das 1d e
a regressão E16); E11 (sem gate de atomicidade, a reexecução parcial mistura
Ns — bloqueia a reexecução da fase B até o gate existir); E10 (SEL-2 antes
de COST-1 — bloqueia o `check_criteria_forward` completo até o reordenamento).
Nenhum deles impede o início da fase A.

---

*Fim da revisão integrada da Etapa 3. Preparação apenas: consolidação dos 5
rascunhos de especialistas, sem implementação, sem escrita no banco, sem
commit, sem abertura do holdout. Aguarda revisão e aprovação de Kauã
(checklist §9).*
