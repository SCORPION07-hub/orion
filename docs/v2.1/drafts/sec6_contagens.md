# Adendo V2.1 — Seção 6: Auditoria das contagens

**Especialista 6 — AUDITORIA DAS CONTAGENS.**
Rascunho para integração pelo montador. Trabalho exclusivamente documental e de
conferência; nenhuma implementação, nenhum acesso ao holdout. Método: cada
identificador foi extraído da fonte original por script (não copiado à mão do
mapeamento da V2) e confrontado com o mapeamento G1–G12 da V2 §6.2; as somas
foram recalculadas por script. Fontes: (a) V1 §2.1, tabela C-01–C-80
("80 únicos: 63 da Etapa 1 + 17 E1–E17"); (b) Revisão Integrada §6.2, tabela
E1–E17; (c) V1 §2.2, entradas N-01–N-45 (com N-04 e N-17 desdobrados em a/b);
(d) `DIAGNOSTICO_ATUALIZACAO_ORION.md` §§2–4 (63 linhas de problemas);
(e) V2 §6.2.1–§6.2.3 (grupos G1–G12).

## 6.1 Resultado da conferência item por item

**A divisão 111 em escopo / 16 fora de escopo CONFERE item por item.** Os 127
identificadores aparecem exatamente uma vez cada no mapeamento da V2 §6.2:
nenhum duplicado, nenhum faltante, nenhum identificador divergente entre a V2 e
a fonte original (C-01–C-80 e N-01–N-45, com os desdobramentos N-04a/N-04b e
N-17a/N-17b, conferem caractere a caractere). As somas por grupo conferem com
as declaradas (G1 16, G2 18, G3 9, G4 11, G5 9, G6 21, G7 9, G8 13, G9 2,
G10 3, G11 6, G12 10) e os subtotais conferem (65 C + 46 N = 111 em escopo;
15 C + 1 N = 16 fora; total 80 C + 47 N = 127). A classificação por gravidade
da V1 §2.4 (22 bloqueadores, 76 importantes, 29 menores) também confere
(C: 11+49+20; N: 11+27+9).

**A classificação em escopo/fora de escopo foi verificada contra a fonte
original de cada item (título e defeito), não só contra o rótulo do grupo — e
não foi encontrada nenhuma classificação errada.** Os casos-limite examinados
com atenção: C-33/E14, C-35/E16 e C-36/E17 em G11 (fora) vs. C-34/E15 em G6
(em escopo) — a divisão é coerente (E15 é o teste do coletor, mecanismo
reutilizado para M1; E14/E16 são fixtures do seletor spot e regressão do WF 1d,
sem análogo binário); C-11 (F4-BASE) em G4 (em escopo) — é um gap da base spot,
mantido em escopo como lição de construção da base binária (B0), não como
reparo do spot; C-09 (H1) em G4 — a guarda `open_holdout` nasce no caminho
binário; N-44/N-45 em G4 — escolha de avaliação e unicidade de experimento,
pertencem à identidade/governança binária.

## 6.2 A única divergência encontrada: a proveniência do "63 da Etapa 1"

A V2 §6.2.3 (e a V1 §2.1) afirmam que os 80 conhecidos são "63 da Etapa 1 +
17 E1–E17". Essa afirmação **só é verdadeira com dobras (folding) que nenhum
dos dois documentos declara**. A contagem de linhas do documento da Etapa 1
(`DIAGNOSTICO_ATUALIZACAO_ORION.md` §§2–4) é 63 linhas — mas essas 63 linhas
**não** correspondem a 63 itens C:

| Item da Etapa 1 (doc) | Destino na lista C | Efeito na conta |
|---|---|---|
| M4 ("manifesto duplicado") | Dobra em **C-72** (VERIF-OK) | A V1 §2.3 REF-E refuta M4 como escrito (não há `manifest.json` duplicado); a divergência real manifesto/espelho é o caso de C-72. Não é um item C próprio |
| M6/D8 ("manifesto delta sem `coverage`") | Dobra em **C-40** (T1) | O defeito é o mesmo de T1 (manifesto "sem cobertura de gaps"); uma só entrada C |
| G-LUFFY ("gates do Luffy sem efeito") | **Sem correspondente C** | A V1 §2.4 registra G-LUFFY como "herdado sem re-verificação", fora dos 80. É fato de governança (resolvido pela auditoria passar ao Atlas e pela Fase 4 suspensa, V2 §6.5), não problema contado |
| (ausentes no doc da Etapa 1) | **C-62** (F-R1-5), **C-69** (ADX fora de `compute_all`), **C-70** (warm-up 35/200/250) | Entram na lista C pela re-verificação dos auditores F1/F2 da V1 (nota da V1 §2.1: Auditor 1 acrescenta ADX e warm-up; Auditor 2 acrescenta F-R1-5), não como linhas do doc consolidado da Etapa 1 |

A conta que fecha: 63 linhas do doc − M4 (dobra) − M6/D8 (dobra) − G-LUFFY
(sem correspondente) = **60 itens C distintos** + 3 acréscimos dos auditores
(C-62, C-69, C-70) = **63 itens C "da Etapa 1"** + 17 itens E = **80**.
**Correção proposta:** a V2 deve declarar essa dobra numa nota de proveniência
(ver §6.5). O total 127 e a divisão 111/16 **não mudam** — muda só a
rastreabilidade da afirmação "63 da Etapa 1". Nenhum problema real se perde:
M4/M6-D8 estão cobertos por C-72/C-40 e G-LUFFY está resolvido como governança
(§6.5 da V2).

## 6.3 Correspondência E1–E17 → C-01–C-80 (para rastreabilidade)

Os 17 erros novos da Revisão Integrada não têm IDs próprios na lista C: foram
renumerados na união da V1 §2.1. A correspondência, verificada pelos títulos:

| E | C | E | C | E | C |
|---|---|---|---|---|---|
| E1 | C-08 | E7 | C-27 | E13 | C-64 |
| E2 | C-22 | E8 | C-28 | E14 | C-33 |
| E3 | C-23 | E9 | C-29 | E15 | C-34 |
| E4 | C-24 | E10 | C-30 | E16 | C-35 |
| E5 | C-25 | E11 | C-31 | E17 | C-36 |
| E6 | C-26 | E12 | C-32 | | |

Nota: os IDs C codificam **gravidade** (C-01–C-11 bloqueadores, C-12–C-62
importantes, C-63–C-80 menores), não a ordem da auditoria — por isso E13
(menor) é C-64 e E14 (alto) é C-33. A tabela acima é a ponte entre as duas
numerações.

## 6.4 Tabela completa (127 itens)

Regra de classificação (V2 §6.2, Atlas b): EM ESCOPO = afeta componente
realmente reaproveitado/adaptado ou a nova arquitetura binária; FORA DE ESCOPO
= só afeta o sistema spot não reutilizado. A coluna "Justificativa" dá o título
da fonte original + o motivo do grupo; o detalhe de cada grupo está na V2 §6.2.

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

## 6.5 Os 16 fora de escopo, por grupo

**G11 — Spot-only: critérios, B3/FIIs e testes do seletor spot (6 itens).**
C-33 (E14: testes do seletor codificam `wf_windows = 6`), C-35 (E16: sem
regressão do WF 1d), C-36 (E17: A10 compara líquido com benchmark bruto),
C-41 (WF-1: aritmética do walk-forward errada para B3/FIIs, ~45%), C-43 (PROV:
proventos mistos sem marcação), C-67 (TOKEN-QS: token Brapi na query string).
Motivo agregado: o seletor binário é novo (C-33/C-35 não se aplicam), A10 não
tem análogo binário (C-36) e B3/FIIs estão fora do universo binário
(C-41/C-43/C-67). O que fica devendo ao spot, se a Fase 4 for retomada: fixtures
que passam verde sobre o critério bugado, WF 1d sem regressão, comparação
líquido/bruto não declarada, aritmética de WF errada para B3/FIIs, proventos
comparáveis sem marcação e token em query string. As **lições** (não codificar
valor bugado em fixture; declarar assimetrias; marcar proventos) estão
incorporadas a G1/G3/G10.

**G12 — Higiene, documentação e dívida do spot suspenso (10 itens).**
C-52 (DOCS: documentos desatualizados que contradizem o código — inclui o erro
MACD ETH 1d WF 2/3 vs. 1/3 no banco, sem mudança de veredito), C-53 (D2/I7:
atestação da âncora desatualizada), C-54 (D6: convenção de contagem nunca
declarada — 21.923 vs. 21.925 vs. 21.927), C-60 (MORTO: código morto e
placeholders), C-73 (FLOCK: lock sem fcntl devolve `True` sem prova de
exclusividade fora do Linux), C-75 (UNUSED-IMPORTS), C-76 (ABS-PATH: caminhos
absolutos), C-79 (ONE-SHOT: scripts one-shot/demo no caminho de execução, incl.
`primeira_carga_fase3.py`, que escreve no banco real), C-80 (SLEEPS: testes
concorrentes dependem de `sleep`), N-43 (docstring de `core/__init__.py`
desatualizada). Motivo agregado: nenhum deles bloqueia binárias; a única guarda
binária é **não importar nem executar** esses scripts no caminho binário
(gate B0-6). A documentação binária nasce nova e não herda esses documentos.

## 6.6 Somatório final

| | C (conhecidos) | N (novos) | Total |
|---|---|---|---|
| EM ESCOPO (G1–G10) | 65 | 46 | **111** |
| FORA DE ESCOPO (G11–G12) | 15 | 1 | **16** |
| **Total** | **80** | **47** | **127** |

Verificação por grupo: G1 16 + G2 18 + G3 9 + G4 11 + G5 9 + G6 21 + G7 9 +
G8 13 + G9 2 + G10 3 = 111; G11 6 + G12 10 = 16; 111 + 16 = 127. Gravidade
(V1 §2.4, conferida): 22 bloqueadores, 76 importantes, 29 menores.

## 6.7 Decisão recomendada e alterações na V2

**Decisão recomendada em uma frase:** Manter a divisão 111 em escopo / 16 fora
de escopo da V2 §6.2, que confere item por item, acrescentando apenas a nota de
proveniência do §6.2 sobre a dobra M4/M6-D8 e a exclusão de G-LUFFY da conta
dos 80 conhecidos.

**Alterações necessárias na especificação V2:**

1. **V2 §6.2.3:** acrescentar a nota de proveniência: "Os 63 itens 'da Etapa 1'
   são 60 linhas do documento da Etapa 1 com correspondente C + 3 acréscimos
   da re-verificação (C-62, C-69, C-70); M4 dobra em C-72 e M6/D8 dobra em
   C-40 (mesmo defeito, uma só entrada); G-LUFFY não é item contado — é fato
   de governança resolvido em §6.5."
2. **V2 §6.2:** incluir a tabela de correspondência E→C do §6.3 (ou referência
   a ela) para rastreabilidade entre a Revisão Integrada e a lista C.
3. **Nenhuma mudança** nos grupos, nos totais (111/16/127) ou na lista de
   itens — a conferência item por item não encontrou duplicata, falta ou
   classificação errada.

**Contagens finais (verificadas por script):** por fonte — Etapa 1: 63 itens C
(60 do doc + 3 dos auditores); E1–E17: 17 itens C; novos binários: 47 itens N;
total **127**. Em escopo: **111** (65 C + 46 N). Fora de escopo: **16**
(15 C + 1 N).
