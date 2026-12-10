# ORION — Proposta do centro inteligente de opções binárias

**Status: RASCUNHO — PROPOSTA, NÃO APROVADA.**
**Data:** 09/12/2026. **Pedido de:** Kauã. **HEAD auditada:** `104bc33` (confirmado por `git rev-parse` em 09/12/2026).
**Autor da consolidação:** Debi (montagem a partir dos 5 rascunhos de especialistas; nenhuma decisão tomada aqui).

## Capa — o que este documento é (e o que não é)

- **O que é:** consolidação da missão em 3 etapas pedida por Kauã em 09/12/2026 — (1) auditoria do ORION atual, (2) classificação reaproveitar/adaptar/reescrever/descartar, (3) desenho do novo ORION como centro inteligente de análise e operação de opções binárias. Vai para revisão do Atlas (via Kauã).
- **O que NÃO foi feito:** nada foi implementado; nenhum código, teste, dado ou documento existente foi alterado (exceto a criação deste arquivo); nenhum commit; o holdout (`storage/history_4y/`) não foi aberto nem lido; o banco real foi lido somente em `mode=ro` pelos auditores.
- **Nenhuma decisão é tomada neste documento.** Recomendações são RECOMENDAÇÕES. Hipóteses estão marcadas como hipóteses. Valores numéricos propostos (margem, stake, limites, N do R1) são pontos de partida para decisão de Kauã/Atlas, não constantes.

## Fontes

| # | Fonte | Conteúdo |
|---|---|---|
| F1 | `/tmp/proposta_binarias/01_auditoria_arquitetura_dados.md` (Auditor 1, áreas 1–3) | 41 problemas — 24 re-verificados (23 confirmados, 1 parcial), 17 novos |
| F2 | `/tmp/proposta_binarias/02_auditoria_estrategias_estatistica.md` (Auditor 2, áreas 4–6) | 58 itens — 31 confirmados, 3 refutados, 24 novos |
| F3 | `/tmp/proposta_binarias/03_auditoria_aprendizado_risco_banco.md` (Auditor 3, áreas 7–10) | 94 tratados — 72 confirmados, 2 refutados, 20 novos, 4 não re-verificados |
| F4 | `/tmp/proposta_binarias/04_reuso.md` (Classificador, Etapa 2) | 75 itens — REAPROVEITAR 19, ADAPTAR 36, REESCREVER 5, DESCARTAR 15 |
| F5 | `/tmp/proposta_binarias/05_desenho.md` (Designer, Etapa 3) | 13 componentes, 10 regras fundamentais, plano B0–B6, Fase 4 spot SUSPENSA |
| B1 | `docs/DIAGNOSTICO_ATUALIZACAO_ORION.md` (Etapa 1) | 63 problemas do sistema spot |
| B2 | `docs/REVISAO_INTEGRADA_ETAPA3.md` (não commitada; HEAD continua `104bc33`) | 17 erros E1–E17, 14 erratas B5, R1/A7 com N=10.000/100.000, SAMP-1, regra R-FAM |
| B3 | `docs/PLANO_ATUALIZACAO_ORION.md` | Plano spot em 6 fases (A–F), suspenso em parte |

## Contagens finais (verificadas por contagem direta — ver Apêndice A)

| Categoria | Nº |
|---|---|
| Problemas conhecidos re-verificados e confirmados (Etapa 1: 63 + E1–E17: 17) | **80** |
| Problemas NOVOS para o objetivo binárias (únicos, deduplicados) | **47** (11 bloqueadores, 27 importantes, 9 menores) |
| **Total de problemas ÚNICOS na lista final (§2)** | **127** |
| Itens refutados (registrados como refutados, não como problemas — §2.3) | **5** |
| Itens classificados no reuso (§3) | **75** (19 / 36 / 5 / 15) |
| Divergências registradas (§13) | **DV-1 a DV-17** |

**Leitura das contagens brutas vs. deduplicadas:** os três auditores relataram, somados, 61 problemas novos (17 + 24 + 20). Após deduplicação (o mesmo problema encontrado por 2 ou 3 auditores vira UMA entrada citando todas as fontes), restam 47 únicos. Os 80 conhecidos são a união dos itens re-verificados: 72 (Auditor 3) + 5 só no Auditor 1 (T1, ADX fora de `compute_all`, warm-up divergente, PROV, DEP) + 3 só no Auditor 2 (WF-1, F-R1-5, NMONTHS) = 80 — exatamente 63 + 17.

---

# 0. Método e convenções desta consolidação

- **Deduplicação:** quando dois ou três auditores encontraram o mesmo problema, há UMA entrada com todas as fontes citadas (ex.: o `ValueError` em M1 aparece em F1-NB-01, F3-NB-03 e F2-N-BIN-08 → entrada única N-01). Quando um item de um auditor cobria dois problemas distintos (ex.: F1-NB-04 cobre esquema E motor), ele foi dividido em duas entradas, com a divisão declarada.
- **Gravidade:** bloqueador (impede confiar no resultado, trava a próxima fase ou inviabiliza o objetivo sem redesenho), importante (defeito real ou gap que compromete a qualidade), menor (higiene, risco latente baixo). Em entradas fundidas, vale a maior gravidade entre as fontes.
- **Versões corrigidas:** onde a Revisão Integrada (B2) já corrigiu um documento anterior (mapa §6.1/§6.2, critério B5, explicação de E-B5-01), esta consolidação usa a versão corrigida e registra a correção em §13 (DV-2).
- **Hipótese vs. fato:** tudo que é recomendação de desenho, valor proposto ou projeção está marcado como tal. Números medidos trazem a fonte; projeções trazem "projeção" ou "a medir".
- **Nomes de arquivos e linhas:** copiados dos rascunhos, que os verificaram em HEAD `104bc33`. Não re-verifiquei cada linha — a verificação é a dos auditores, citada por fonte.

---

# 1. Diagnóstico do sistema atual (síntese da auditoria, HEAD 104bc33)

## 1.1 O que o ORION é hoje

Um sistema spot coerente para 1h/1d, com metodologia forte e motor de aprendizado que falha fechado: **cadeia de hashes íntegra** (21.923 linhas append-only; 28 aprendizados, 15 avaliações, 779 trades, 21.014 contextos, 7 recomendações — todas `ficar_de_fora`), pré-registro, governança com consumo único, `risk/` isolado (nenhum import em `core/` ou `learning/`), acoplamento saudável (`core/` não importa `learning/`/`risk/`/`strategies/`), nenhum segredo commitado, determinismo do bootstrap verificado. A suíte é declarada 580/580 na Fase 3 (não re-executada nesta missão; o Diagnóstico mediu 571/580 numa cópia sem `storage/` — ver DV-10).

## 1.2 O que o ORION não é — e o veredito central

**O ORION atual não é um sistema de opções binárias, em nenhum ponto.** Não existe um único arquivo `*1m*`, nenhuma menção funcional a `1m` no código, nenhum conceito de expiração, payout, preço de corretora, latência, CALL/PUT ou stake. Grep por `expir|payout|CALL|PUT|binar` em `strategies/`, `learning/`, `indicators/`, `config/` retorna zero ocorrências funcionais (F2); grep por `CALL`/`PUT` em `learning/`, `core/`, `risk/`, `reports/`, `strategies/` retorna zero (F3). O laboratório **trava com `ValueError`** se receber timeframe `1m` (reproduzido por F1 e F3). O backtest é spot long-only com capital integral por trade: uma única aposta binária perdida zeraria o capital. O payoff, a expiração e o preço de liquidação seriam todos modelados errado ao mesmo tempo se o motor spot fosse reutilizado com outro nome.

## 1.3 Os três problemas mais graves (consenso dos três auditores)

1. **Não existe modelo binário** (N-04a/N-04b): sem expiração, payout, preço de corretora, stake ou decisão CALL/PUT/AGUARDAR em nenhum contrato, tabela ou motor. É o erro de modelagem mais grave: um backtest spot com outro nome.
2. **M1 não executa** (N-01): `periods_per_year_for` rejeita `1m` (e `5m`/`15m`) com `ValueError`; `run_experiment` falha antes de qualquer cálculo na granularidade inicial do novo objetivo.
3. **B5 segue sem errata** (C-01): 14 aprendizados afirmam "com evidência de vantagem" sem intervalo de confiança (todos com R1 p bruto > 0,05; 9/15 avaliações com `bootstrap_json` NULL); `learnings` nem sequer tem a coluna `correction_of` que o plano exige. As 2 hipóteses motoras derivam daqui.

## 1.4 Estado por área

| Área | Estado |
|---|---|
| Arquitetura e dados (F1) | Sistema spot coerente; M1 via Coinbase é tecnicamente possível (granularidade 60 nativa), mas custa 3.504 requisições para 2 anos, sem resume; B3/FIIs não têm fonte M1 |
| Estratégias e estatística (F2) | Nenhuma das 3 estratégias v1 tem evidência de vantagem (seletor 7/7 `ficar_de_fora`); critérios A1–A12/R1–R4 não traduzem para payoff 0/1; nulo binomial p0=0,5 é o nulo errado para binárias |
| Aprendizado, risco, banco (F3) | Núcleo íntegro no que o diagnóstico atestava; todos os bloqueadores anteriores confirmados; nenhum estimador de probabilidade calibrada; `risk/` spot inaplicável |
| Reuso (F4) | 25% reaproveita direto (infraestrutura), 48% precisa de adaptação (ciclo de aprendizado e motor estatístico), 7% reescrita (motor de execução e `risk/`), 20% descarte |
| Desenho (F5) | 13 componentes; universo inicial recomendado BTC/ETH (Coinbase M1) + EUR/USD (Dukascopy); B3/FIIs fora do universo inicial; Fase 4 spot SUSPENSA |

## 1.5 O que foi verificado e está correto (não são problemas)

- Cadeia de hashes íntegra no banco real; seletor falha fechado corretamente (7/7 `ficar_de_fora`); R1 correto no caminho decisório (lab grava p bruto, seletor aplica Bonferroni); `risk/` isolado de fato; acoplamento saudável; nenhum segredo commitado; Coinbase aceita M1 nativamente (granularidade 60 na allow-list `{60, 300, 900, 3600, 21600, 86400}`, máx. 300 candles/requisição); validação de warm-up existe e é séria (tolerância 1e-6, referência `2 × warm_up`) — só não cobre OBV/VWAP nem M1; warm-up do backtest não tem off-by-one (F2 R-03, refutado como hipótese); cauda do R1 é unilateral e coerente; backup/restore desenhados corretamente no código — **mas nunca houve backup nem restore real** (`storage/memory/backups/` e `docs/memory_restores.md` não existem — gap de operação, não de código).

---

# 2. Lista de problemas e bloqueadores

## 2.1 Problemas já conhecidos — re-verificados e confirmados (80 únicos: 63 da Etapa 1 + 17 E1–E17)

Cada linha traz: gravidade, módulo/arquivo, evidência concreta, consequência técnica, solução recomendada e fontes. "Confirmado" = o defeito existe no código/banco em HEAD `104bc33`, com a evidência citada pelo auditor.

### 2.1.1 Bloqueadores conhecidos (11)

| ID | Grav. | Módulo / arquivo | Evidência concreta | Consequência | Solução recomendada | Fontes |
|---|---|---|---|---|---|---|
| C-01 B5 — veredicto sem IC | Bloq. | `learning/engine.py:153-162` (`_verdict`), `:220` | `_verdict` só usa expectância e PF; 14/28 aprendizados "com evidência de vantagem"; 9/15 avaliações com `bootstrap_json` NULL; todos os 14 com R1 p bruto > 0,05 (0,15–0,78); 6 sem bootstrap, 8 com IC negativo | Qualquer citação desses aprendizados como evidência é inválida; as 2 hipóteses motoras derivam daqui | `_verdict` deve receber o status do bootstrap (e, no binário, o IC da taxa de acerto) e nunca afirmar vantagem sem IC; errata append-only dos 14 (E-B5-01–E-B5-14, texto final em B2 §2) | F1, F2, F3 |
| C-02 B5b — hipóteses motoras com IC negativo | Bloq. | `learning/engine.py:340-380` (`propose_hypotheses`) | 2 hipóteses motoras (MACD BTC 1h) nascem de `ci_low` −0,0059; o texto não menciona o IC; `APPROVAL_CRITERIA` exigem IC > 0 | Premissa falsa embutida numa hipótese pré-registrada | Hipótese motora deve citar IC/R1 explicitamente; sem IC positivo, o statement diz "sem evidência" (revisão proposta em B2 §2.2) | F2, F3 |
| C-03 EVO-1 — evolução propõe a partir de "sem evidência" | Bloq. | `learning/evolution.py:144-148` | Filtra só por confiança `media`/`alta`, sem checar evidência; 6 aprendizados `media` "sem evidência" no banco gerariam 6 propostas sem fundamento (ex.: TrendRSI BTC 1h, 379 trades, PF 0,79) | Propostas sem fundamento; transforma aprendizado falso (B5) em experimento novo | Filtrar por `_has_positive_evidence` (mesmo predicado do motor) antes de propor; registrar o motivo da exclusão | F2, F3 |
| C-04 FAM-1 — família não única na prática | Bloq. | `learning/selector.py:237`, `learning/lab.py:123-124`, scripts de carga | 14 avaliações `family_m=14`, V2 com `family_m=1` (R1 p=0,7433); V2 recebe correção 15× mais leniente; sem livro-razão nem recorrigição quando m cresce; `run_exp2.py` usa R1 bruto como critério | MACD BTC 1h (R1 bruto 0,2517 → corrigido 1,0) gerou as 2 hipóteses motoras; em binárias cada expiração/payout multiplica m silenciosamente | Livro-razão append-only da família + alfa repartido (U17); `family_m` no descritor (E1); recorrigição quando m cresce; proibir R1 bruto como critério; regra R-FAM: m=14 nas erratas/histórico, m=15 para decisões futuras | F2, F3 |
| C-05 SEL-1 — WF exige exatamente 6 janelas | Bloq. | `learning/selector.py:230-233` | `wf_windows == MIN_WF_WINDOWS` (== 6); com 4 anos BTC 1h são 14 janelas → falha sempre; opção B do Atlas (≥4 e ≥2/3) não implementada | Critério insatisfazível no segmento de 4 anos e em qualquer série com n diferente de 17.530–19.690 linhas | Implementar a opção B decidida (com regra de arredondamento registrada — ver DV-13) ou `>=` com fração; teste de regressão com 7 e 14 janelas | F2, F3 |
| C-06 SEL-2 — reprovação R1–R4 não existe | Bloq. | `learning/selector.py:189-287` | `check_criteria` só devolve `aprovada`/`sem_evidencia`; zero ocorrências de "reprov" no arquivo; nenhum `check_criteria_forward` | Evidência negativa forte nunca vira reprovação; o seletor só sabe aprovar ou ficar de fora | Implementar `check_criteria_forward` com R1–R4 da Fase 4 §8.2, após resolver E7 (R3 sem `n_months`; R4 sem denominador) e E10 (ordem vs COST-1) | F2, F3 |
| C-07 A7-1 — piso do R1 torna A7 insatisfazível (m ≥ 6) | Bloq. | `strategies/r1.py:84-90`, `learning/lab.py:121` | p = (1 + #{sim ≥ obs})/(1 + N); N=1.000 → piso 1/1001; mínimo corrigido `2m/1001` = 0,0280 para m=14 > 0,01 | A Fase 4 promete um veredito que o código atual não pode dar | N=10.000 (mínimo) ou 100.000 (recomendado, B2 §3.4), antes do congelamento — e E1 corrigido primeiro, senão a reexecução com N novo é recusada (ver DV-5) | F2, F3 |
| C-08 E1 — identidade sem parâmetros metodológicos | Bloq. | `learning/lab.py:152-170` (`_descriptor`), `:340-344`, `:451-455` | Descritor só tem `hypothesis_id, segment, method, fee_pct, slippage_bps, warm_up, git_commit, data_manifest`; ausentes `wf_train_size`, `wf_test_size`, `r1_n_sims`, `bootstrap_n_resamples`, `family_m`, seeds; `LabConfig` já tem os campos mas eles não entram no descritor; `run_experiment` recusa duplicata por `experiment_id` | Reexecutar com N ou m novos é recusado por `DuplicateExperimentError`; decisões 4 e 5 do Atlas não executáveis via `run_experiment`; qualquer parametrização M1 cairia no mesmo bloqueio | Incluir os 5 campos (+ seeds) no descritor antes de qualquer reexecução; experimentos antigos mantêm seus ids; gate de atomicidade da reexecução (E11) | F1, F2, F3 |
| C-09 H1 — holdout lido sem `open_holdout` | Bloq. | `scripts/primeira_carga_fase3.py:240-244`, `scripts/reevaluate_lab.py:148`, testes | Carga que gerou as 21.923 linhas usa `load_history(..., period="4y")` + `split_development` direto, sem aprovação/consumo; `open_holdout` não é chamado por nenhum script; 2 testes leem `history_4y/` | O holdout spot não é mais íntegro ("nunca visto" comprometido); qualquer afirmação "validada no holdout" seria inválida | Todo caminho de leitura do holdout passa por `open_holdout` (ou é eliminado); testes passam a usar fixtures sintéticas (decisão E12 pendente); script de freeze entra no inventário | F3 (F1: F4-BASE) |
| C-10 N1 — `-0.0` quebra a cadeia de hashes | Bloq. | `core/contracts.py:114-150` (`_canonical_value`), `core/memory.py:792-846` | Reproduzido (F1 e F3, em banco temporário): `canonical_json({'x': -0.0})` = `{"x":-0.0}` vs `{"x":0.0}`; SQLite colapsa `-0.0` para `0.0` em REAL; append com `-0.0` → `verify_integrity` falha (`record_hash divergente em seq=1`); sem normalização em `_canonical_value` nem `_normalize`; não ocorreu no banco real (cadeia íntegra), mas o caminho continua desguardado | Cadeia de hashes quebrável por um valor que o SQLite não distingue; em M1 o risco cresce (mais valores, mais chances de `-0.0`) | Normalizar `-0.0 → 0.0` na serialização canônica, antes do hash, nunca depois | F1, F3 |
| C-11 F4-BASE — Fase 4 sem base no repositório | Bloq. | `storage/`, `.gitignore:8`, `learning/lab.py` | Não existem `storage/forward/`, `evidencias/`, `docs/CONVENCOES_CONTAGEM.md`, `scripts/montar_pacote.py`, `scripts/verificar_pacote.py`; nenhum `segment="forward"` no código (só comentários); `.gitignore` ignora `storage/` sem exceção para forward | O plano da Fase 4 não tem onde pousar; para binárias o buraco é maior (também não existe base de expiração/payout/cotação de corretora) | Criar a base (diretórios, scripts, segmento) como parte da fase B0 — ou declarar a Fase 4 suspensa e construir a base binária (§9–§10 deste documento) | F1, F3 |

### 2.1.2 Importantes conhecidos (48)

| ID | Grav. | Módulo / arquivo | Evidência concreta | Consequência | Solução recomendada | Fontes |
|---|---|---|---|---|---|---|
| C-12 EVO-2 — evolução sem checagem de amostra por regime nem IC | Imp. | `learning/evolution.py:70-100` | `_extract_scope` por substring no título ("consolida"/"tendência"); `_build_statement` copia o statement; nenhum `aggregate_by_regime`, nenhum n de célula, nenhum IC no arquivo; critério de 30 trades/célula está no texto mas o n nunca é verificado | Propostas herdam afirmações sem fundamento e sem amostra verificada, com escopo errado | Verificar n da célula via `aggregate_by_regime` antes de propor; não copiar statement sem IC; escopo por campos estruturados, não substring | F2, F3 |
| C-13 I13 — `bootstrap_eval` engole `ValueError` em `None` | Imp. | `learning/adapters.py:194-219` | `except ValueError: return None`, sem motivo e sem `n_months`; contraste: `r1_eval` (l. 141-180) propaga os erros; 4 causas distintas devolvem o mesmo `None` indistinguível | Impossível distinguir "sem dados" de "erro"; é um dos pais do B5 | Devolver motivo estruturado (status + `n_months` + causa) em vez de `None` silencioso | F3 |
| C-14 I15 — `_global_confidence` com `or 0` | Imp. | `learning/engine.py:220-223` | `(_bootstrap_ci_low(ev) or 0) > 0`; `media` é o retorno padrão para n ≥ 30 sem validação; o `or 0` só mascara o `None` — a explicação original de E-B5-01 estava errada (ver §2.3 REF-D) | Confiança `media` sem validação de IC | Corrigir conforme B2 §2 (E-B5-01 revisada): `media` só com IC válido; remover o mascaramento | F3 |
| C-15 PF-None — PF `None` = "com evidência de vantagem" | Imp. | `learning/engine.py:158-160` | `profit_factor is None or profit_factor > 1`; reproduzido: `_verdict(0.05, None)` = `"com evidência de vantagem"`; `None` = "sem perdas", não vantagem; sem caso no banco real; caminho sem teste | Afirmação de vantagem sem nenhuma perda observada — e sem IC | `None` (sem perdas) = "sem evidência" até haver IC; distinguir "sem perdas" de "vantagem" no statement | F2, F3 |
| C-16 PF-3 — 3 semânticas de PF | Imp. | `strategies/metrics.py:89-100`, `learning/engine.py:63-88`, `learning/selector.py:105-115` | `metrics.py` retorna `inf` sem perdas; `engine.py:_cell` retorna `None` (docstring diz "mesma definição" — falso); `selector.py` retorna `inf` | "PF" significa 3 coisas conforme o módulo; correção num lugar não se propaga (caso SEL-PF) | Uma única função de PF com semântica documentada (inf vs None) usada pelos três módulos; corrigir a docstring de `_cell` | F2, F3 |
| C-17 SEL-PF — PF de regime do seletor ≠ PF do motor | Imp. | `learning/selector.py:100-113`, `learning/engine.py:104-115` | Seletor soma `return_net`; motor usa PnL em moeda; re-medido no banco (MACD BTC 1h): consolidação 1,278 (seletor) vs 1,124 (motor); tendência 2,225 vs 2,074; na consolidação o PF do seletor passa o corte 1,2 e o do motor não | Critério de regime avaliado com número diferente do número do motor | Unificar a definição de PF por célula (U04 + PF-3); teste de igualdade seletor×motor por regime | F2, F3 |
| C-18 SEL-MIX — linha de regime herda IC/R1/WF globais | Imp. | `learning/selector.py:148-179` | Célula casa expectância do regime com IC global; docstring admite: "R1, bootstrap e walk-forward são globais, não por regime"; não existe bootstrap por regime | Afirmação por regime nunca tem IC próprio | U04 — bootstrap por célula de regime (com `MIN_MONTHS=12` por célula); até lá, células de regime não podem ser aprovadas (só globais) | F2, F3 |
| C-19 SAMP-1 — `learn()` sem mínimo global | Imp. | `learning/engine.py:232-280` | Aprendizado global criado para qualquer combinação com ≥ 1 avaliação; só a célula de regime tem piso (5 trades); banco: globais com 2 trades (MACD MXRF11 1d, seq 28); 12/15 combinações com <30 trades | Números de n=2 entram no banco como se fossem avaliação | Piso global recomendado 5 (B2 §4.7, sem binomial); R1 com piso de n; classificação em 4 classes (positiva/negativa/sem poder/sem evidência) | F2, F3 |
| C-20 BIN-1 — nulo binomial 50% inadequado | Imp. | `strategies/metrics.py:222,297`, `learning/adapters.py:64` | `binomial_pvalue(wins, n_trades, p0=0.5)`; `compute_metrics` sempre chama com `p0=0,5`; reprodução: 60 vitórias de +1% e 40 derrotas de −3% → expectância −0,6%/trade, mas p=0,0284 | Métrica complementar enganosa disponível para citação como evidência; em binárias vira bloqueador (N-22) | Manter como complementar com nulo explícito por payoff; no binário, parametrizar p0 pelo payout; decisão do Atlas #8: manter como complementar | F2, F3 |
| C-21 COST-1 — sensibilidade a custos só no desenho | Imp. | `learning/lab.py:105-124`, `learning/selector.py:259-262` | Nenhuma função de sensibilidade a custos; `LabConfig` tem custo único fixo; critério 7 só checa `fee_pct > 0`; `total_return_gross` existe mas nenhum caminho decisório o usa | Aprovação pode depender da hipótese exata de custos sem que ninguém saiba; A6 não é executável hoje | U03 — segunda avaliação por combinação com custos ×1,5 (A6) antes de SEL-2 (E10: ordem invertida no plano); registrar o resultado no `result_summary` | F2, F3 |
| C-22 E2 — WF 1d (250/125) é override só de script | Imp. | `scripts/primeira_carga_fase3.py:69-77,292-293`, `scripts/reevaluate_lab.py:87-94`, `learning/lab.py:123-124` | `LabConfig` default único 4320/2160; com o default, 1d dá `method="backtest"`, `wf_windows=0`; o 250/125 só existe nos scripts; nenhum documento congela 250/125; o descritor (E1) não o registra | A "reprodução exata" das 1d depende de reler um script | Congelar WF por timeframe como parâmetros nomeados, incluí-los no descritor e no `result_summary`, corrigir `RELATORIO_FASE3.md` §3.2 | F1, F2, F3 |
| C-23 E3 — SEL-1B: arredondamento não decidido | Imp. | Decisão 6 do Atlas (texto) | Nenhum código implementa a opção B; o código vigente é o `== 6`; a discussão ceil vs floor é sobre o texto da decisão, não sobre comportamento do sistema (ver §2.3 REF-A) | Decisão não implementada; fração efetiva não-monotônica (4 janelas: 100%; 5: 80%; 6: 67%; 14: 71%) | Resolver E3 junto com a implementação da opção B (ver DV-13) | F3 (F2: refutado como defeito de código) |
| C-24 E4 — SEL-1B e as 1d: "impossibilidade" vale só para avaliações registradas | Imp. | `strategies/walkforward.py:67` | Com 250/125, 4 janelas exigem n ≥ 1000 linhas; 1d cripto 4 anos ≈ 1.461 linhas → 7 janelas; B3 ≈ 1.008 → 4 janelas (no limite); depende do override não-congelado (E2) | Leitura errada da impossibilidade pode bloquear avaliações viáveis | Decidir com base no override congelado (E2), não no default | F3 |
| C-25 E5 — A6 traz números só de cripto | Imp. | Fase 4 §8.1 A6; `learning/lab.py:105-124` | 0,15%/lado + 7,5 bps é 1,5× dos custos de cripto (0,1%/lado + 5 bps); custos forward B3 são 0,05%/lado + 10 bps; aplicado literalmente a B3, o A6 triplica a taxa e reduz o slippage em 25%; não existe custo por mercado no código | Sensibilidade de custos errada para B3/FIIs por construção | Reescrever A6 como "custos ×1,5 por mercado, aplicados separadamente a `fee_pct` e `slippage_bps`"; remover os números literais (ou marcá-los "exemplo: cripto") | F2, F3 |
| C-26 E6 — A11 autocontraditória | Imp. | Fase 4 §8.1 | "Todos os critérios de aprovação são conjuntivos" × A11 ("aprovação rotulada como restrita àquele regime"); rótulo de regime sustentado por ≥10 trades, abaixo do padrão de 30/célula; zero ocorrências de "restrit" em `learning/` e `core/` — não existe desfecho "aprovação restrita" em código | Dois desfechos incompatíveis no mesmo documento; aprovação restrita não existe como estado | Escolher uma redação e apagar a outra: (a) A11 conjuntivo, sem aprovação restrita; ou (b) dois desfechos distintos (global com ≥2 regimes; restrita com 1 regime e ≥30 trades na célula, com IC próprio quando U04 existir) | F2, F3 |
| C-27 E7 — R3 omite `n_months`; R4 sem denominador | Imp. | Fase 4 §8.2 | R1, R2 e R4 trazem "n ≥ 30 e n_months ≥ 12"; R3 traz só "n ≥ 30"; A8 define blocos com <5 trades como "sem avaliação" e diz que ≥2 blocos sem avaliação tornam o critério inconclusivo; R4 exige "0 de 4 blocos com PF > 1" — com 2 avaliados e 2 sem avaliação, R4 ou inconclusivo? A tabela não diz | Critério de reprovação indefinido em casos comuns | Acrescentar `n_months ≥ 12` a R3; definir R4 (e A8) sobre blocos avaliados (ex.: "0 de N blocos avaliados com PF > 1, com N ≥ 3; N ≤ 2 = inconclusivo") | F2, F3 |
| C-28 E8 — família 2m conta binomiais nunca-decisórios | Imp. | `learning/selector.py:224-238`, `scripts/reevaluate_lab.py:230` | Fator 2 de `2m` são os dois testes por combinação (binomial e R1); decisão 8 quarentena o binomial — a família decisória passa a ser m, mas a correção continua ×2m (2× mais conservadora); impacto (m=15, N=10.000): p bruto 0,0004 → ×30 = 0,012 (reprova aos 12m); ×15 = 0,006 (aprova); hoje impacto nulo (menor p bruto histórico 0,1528) | Correção mais conservadora do que a família de decisões exige; pode reprovar o que deveria aprovar | Decidir antes do congelamento: (a) família decisória é m (R1 apenas), justificando por que um p-valor calculado e registrado não conta como tentativa; ou (b) manter 2m como conservadorismo deliberado, registrando o preço (ver DV-8) | F2, F3 |
| C-29 E9 — A2 aceita 12 meses esparsos | Imp. | `strategies/bootstrap.py:47-51` | `n_months` = nº de rótulos "AAAA-MM" distintos; reprodução: 12 trades, 1 por mês, em 12 meses distintos → IC colapsa no valor observado (`ci_low` = `ci_high` = 0,01, `n_months` = 12); 12 meses com 1 trade cada, espalhados por 4 anos, passam A2; docstring diz "12 meses completos" — falso como escrito | Portão de 12 meses não garante cobertura temporal; IC colapsado passa como evidência | A2/F3 com dois portões — (i) 12 meses distintos e (ii) cobertura mínima (meses consecutivos, fração de meses com trades, ou janela decorrida ≤15 meses); ou corrigir §4.2.6.2 para dizer explicitamente que meses esparsos contam | F2, F3 |
| C-30 E10 — dependência invertida: SEL-2 precisa de COST-1, plano ordena o inverso | Imp. | Plano §5.3 × §6 fase B × fase C | A6 exige PF > 1 com custos ×1,5 — uma segunda avaliação por combinação; essa sensibilidade é COST-1/U03; sem COST-1, SEL-2 não pode avaliar A6; DH-F4.5 é dependência de SEL-2 na §5.3, mas só aparece como gate da fase C | SEL-2 não pode ser implementado na ordem planejada | Acrescentar COST-1/U03 às dependências de SEL-2 e mover A6/COST-1 para antes de SEL-2 na fase B, ou delimitar SEL-2 na fase B a R1–R4 com A6 como item pendente; mover DH-F4.5 para o gate da fase B | F2, F3 |
| C-31 E11 — reexecução parcial mistura Ns sem gate | Imp. | `learning/selector.py:56-76`, `:148-179` | `_latest_evaluations` e `evidence_table` não expõem `r1_n_sims` — embora `EvaluationRecord.r1_n_sims` exista no contrato e no banco (todos 1000); o seletor aplica uma única correção de família sobre p-valores de Ns diferentes (pisos 1/1001 vs 1/10001, streams de seeds diferentes); nenhum gate de atomicidade existe | P-valores de N diferentes não são comparáveis nem combináveis numa mesma família; a formulação original ("o N não fica registrado") é imprecisa — ver §2.3 REF-B e §13 DV-1 | Gate de saída da fase B — reexecução tudo-ou-nada por conjunto de avaliações, verificada por teste; enquanto houver mistura, o seletor recusa-se a decidir (falha fechada); expor `r1_n_sims` na tabela de evidências | F1 (parcial), F2 (com ressalva), F3 |
| C-32 E12 — destino dos testes H1 não decidido; script do freeze fora do inventário | Imp. | `tests/test_learning_lab.py:459-460`, `tests/test_exp2_breakout.py:96` | Testes leem `history_4y/` (`load_history("coinbase","BTC","1h",period="4y")` + `split_development` direto); o script do freeze não existe no repo (F4-BASE) — a metade "script" é prospectiva | Testes de regressão dependem de holdout exposto; sem decisão, o fechamento do holdout não pode ser completado | Decisão de Kauã/Atlas sobre o destino dos testes (fixtures sintéticas como caminho provável) e entrada do script de freeze no inventário H1 | F3 |
| C-33 E14 — testes do seletor codificam `wf_windows = 6` | Imp. | `tests/test_learning_selector.py:181-193` | `_good_cell` com `"wf_windows": 6`; valores usados no arquivo são só `6` ou `None`; nenhum caso com 7 ou 14 janelas | A suíte passa verde sobre o critério bugado (SEL-1); a correção do seletor sem corrigir o teste recria o bug | Reescrever as fixtures com 7 e 14 janelas; teste que distingue `== 6` de `>= 6` | F3 |
| C-34 E15 — teste do coletor não cobre Q2 | Imp. | `tests/test_data_collector.py:17-23` | DF mockado sem coluna de timeframe; `collect()` não recebe timeframe; asserts só em `source`, `cached`, `len(df)`; Q2 é invisível a este teste por construção | Troca silenciosa de timeframe passa nos testes | Teste com DF com timeframe e assert de recusa (não troca) quando a fonte não entrega o timeframe pedido | F1, F3 |
| C-35 E16 — sem regressão do WF 1d | Imp. | `tests/test_learning_lab.py:444,497` | `test_regressao_exp1_exp2` só BTC 1h, com `assertEqual(out["wf_windows"], 6)` — codifica o valor bugado de SEL-1; nenhum teste reexecuta 1d com override 250/125; os WF 2–3 das 12 combinações 1d no banco não têm oráculo em teste | Regressão do WF 1d não existe; erro no WF 1d passa silencioso | Teste de regressão do WF 1d com override 250/125 e oráculo independente | F1, F3 |
| C-36 E17 — A10 compara líquido com benchmark bruto | Imp. | `strategies/metrics.py:190-203,312-314` | `diluted_buy_and_hold` é bruto de custos; `outperformance_diluted = total_return` (líquido) − `buy_hold_diluted` (bruto); §4.5.5 declara o benchmark "bruto de custos", mas a tabela §8.1 — o artefato que vira código — não diz; uma estratégia que replica exatamente o B&H reprova A10 pelo valor dos custos (~0,30% por trade ida-volta) | Critério de aprovação com assimetria oculta | Acrescentar a A10, na tabela §8.1: "benchmark bruto de custos (§4.5.5); a assimetria é intencional e conservadora" | F2, F3 |
| C-37 N2 — `np.timedelta64` quebra o hash | Imp. | `core/contracts.py:125-148` (`_canonical_value`) | Reproduzido (F1 e F3): `canonical_json({'x': np.timedelta64(5,'D')})` → `TypeError: Object of type timedelta is not JSON serializable`; `np.datetime64` é interceptado, `np.timedelta64` cai no `.item()` genérico sem ramo; falha ruidosa no append | Qualquer registro de duração como timedelta quebra o append; em binárias, durações de trade/expiração são naturalmente `timedelta64` | Adicionar ramo para `timedelta64` na serialização canônica (ou rejeitar o tipo na fronteira com erro explícito) | F1, F3 |
| C-38 Q1 — volume zero real nos dados | Imp. | `data/history.py:156-157,201-202`, `storage/history/coinbase/BTC_1h.csv` | 17.519 linhas, 10 com volume 0 — 2025-10-25 16:00–20:00 UTC (OHLC 111600,61 repetido, 5 candles) e 2026-05-08 02:00–06:00 UTC (5 candles); só volume `< 0` é descartado; o manifesto não tem campo de volume zero; `indicators/validation.py:62-69` sinaliza como warning em `df.attrs` e nada lê esses warnings | Volume zero entra no backtest sem registro; em M1 o fenômeno é ordens maior | Descartar ou sinalizar volume zero com campo no manifesto e portão no lab; regra explícita para minutos sem volume (N-29) | F1, F3 |
| C-39 Q2 — fallback troca timeframe silenciosamente | Imp. | `data/collector.py:33-40` | Yahoo falha → `brapi.fetch_ohlcv` (diário 1d); `collect()` nem recebe timeframe e o DF não carrega timeframe; o docstring de `data/history.py` afirma "Timeframe: nunca substituído silenciosamente" — vale para `history.py`, não para `collector.py`; agravante: a chave de cache também não carrega timeframe (N-05) | Série 1h rotulada como 1d (ou 1h como M1) gera avaliações sobre a granularidade errada sem nenhum sinal | Coletor recebe e carrega o timeframe; recusar (não trocar) quando a fonte não entrega o timeframe pedido; chave de cache com timeframe+range | F1, F3 |
| C-40 T1 — `data_manifest` não persistido | Imp. | `learning/lab.py:333-340`, `:179-188`, `core/contracts.py:501-511` | O manifesto só alimenta o uuid5 da identidade; `ExperimentRecord` e `EvaluationRecord` não têm campo de manifesto; `_manifest_from_df` fabrica o manifesto a partir do próprio DF (sem fonte, sem hash do arquivo, sem cobertura de gaps, sem versão de coleta); `SeriesManifest`/`MarketBar.manifest_ref` sem uso fora de `contracts.py`/testes | A identidade que existe é construída sobre dados derivados, não sobre o artefato coletado; reprodutibilidade depende de reler scripts | Persistir o manifesto (fonte, hash do arquivo, cobertura, versão de coleta) na avaliação; usar `SeriesManifest` no caminho de carga | F1 |
| C-41 WF-1 — aritmética do walk-forward errada para B3/FIIs | Imp. | `strategies/walkforward.py:106-117`, `learning/lab.py:191-202`, `strategies/walkforward.py:150-156` | 6 janelas exigem 17.530 linhas; 1d B3 (252 pregões/ano) exigiria 69,6 anos — o doc diz "≈48 anos para 1d", que só vale a 365 dias/ano (erro ~45% para B3/FIIs); blocos A8 repartem trades de um único backtest global (testam consistência do resultado, não do processo); tratamento de vazio difere (janela WF sem trades tem PF `None` e falha; bloco A8 com <5 trades é "sem avaliação") | Justificativa de A8 errada para B3/FIIs; equivalência bloco≈WF superestimada | Corrigir a aritmética por mercado no doc; definir A8 sobre blocos avaliados (E7); documentar que blocos ≠ WF | F1, F2 |
| C-42 GAPS — gaps truncados em 10, qualidade ignorada pelo lab | Imp. | `data/history.py`, `learning/lab.py:run_experiment` | `quality["gaps"] = gaps[:10]` — só os 10 primeiros gaps são registrados; `missing_periods` soma todos, sem localização; `run_experiment` não lê `quality` nem manifesto de qualidade: gaps não bloqueiam nem entram no `result_summary`; em M1, 1 minuto faltante já é gap | Backtest sobre dados com buracos mede sinais sobre candles que não existiam | Relatório de qualidade sem truncamento (ou com contagem por faixa); gaps entram no `result_summary` e bloqueiam (ou colocam em quarentena) acima de limiar | F1, F3 |
| C-43 PROV — proventos mistos sem marcação comparável | Imp. | `data/history.py` | Brapi = `price_only`, Yahoo `adjusted=True` = `adjusted`; o manifesto registra `proventos`, mas nada no lab/métricas impede comparar séries `price_only` com `adjusted` (ex.: MXRF11 via Yahoo ajustado vs PETR4 via Brapi bruto) como se fossem comparáveis | Comparações entre séries com tratamento de proventos diferente passam como comparáveis | Marcar a série com o tratamento de proventos no manifesto e impedir (ou rotular) comparações mistas no lab | F1 (F3: não re-verificado, herdado) |
| C-44 PERF — `fetch_all` em toda chamada + gargalo em `record_contexts` | Imp. | `learning/context.py:177-181`, `learning/engine.py`, `selector.py`, `monitor.py`, `evolution.py` | Dedup constrói `set(existing)` iterando `memory.fetch_all("contexts")` e chamando `_as_utc_datetime` (`pd.to_datetime()` por escalar) por linha; `fetch_all` em toda chamada, sem paginação nem consulta por chave; `build_contexts` usa `iterrows()`; medido: 6,6 s para 19.750 contextos | Em M1 o ciclo passa de segundos para minutos–horas por rodada; `verify_integrity` e `fetch_all` degradam linearmente | Paginação/consulta por chave em vez de `fetch_all`; índices; cache de contextos por hash (U12); decidir a granularidade de contexto em M1 (nem todo minuto precisa virar contexto) | F1, F3 |
| C-45 IDX — `verify_integrity` O(n), sem índices além de PK/`seq` | Imp. | `core/memory.py:188-461`, `:1694-1795` | Zero ocorrências de `CREATE INDEX` no DDL; só `seq UNIQUE` + PK; `_append` usa `MAX(seq)` + último hash; consultas por `(symbol, timeframe)`, `experiment_id`, `as_of` são scans; aceitável com 21.923 linhas | Com ~1M de contextos M1, verificação e consultas degradam linearmente | Índices nas colunas de consulta (sem quebrar a cadeia — índices não entram no hash) | F1, F3 |
| C-46 G1 — escopo `experimento` sem verificação em produção | Imp. | `core/governance.py`, `learning/lab.py`, `learning/engine.py` | Zero chamadas a `require()`/`guard_*` fora de `core/governance.py`; `core/library.py` impõe aprovações pelo seu próprio `_check_approval`, não por `require()`; `run_experiment` valida pré-registro e versão, mas não exige aprovação de escopo `experimento`; `learn` grava sem nenhuma checagem de aprovação | Governança declarada, não imposta — governança decorativa; o H1 prova isso (o bypass aconteceu com a governança existindo) | Ligar o `require()` no lab adaptado (e, no binário, a checagem de aprovação obrigatória no caminho de decisão — §4, componente 7) | F3 |
| C-47 I14 — monitor/relatórios não explicam os `null`s de bootstrap | Imp. | `core/contracts.py:605-619`, `learning/monitor.py:247-303`, `reports/cycle.py` | `PerformanceSnapshot` não tem campo de bootstrap; monitor sem seção de bootstrap; `reports/cycle.py`: zero menções a "bootstrap"; o monitor estruturalmente não consegue reportá-lo sem mudar o contrato ou ler `evaluations` direto | Degradação real sem alarme; ausência de evidência invisível nos relatórios | Acessor mediado `bootstrap_status(memory, evaluation_id)` em `learning/adapters.py` (B2); ou campo de bootstrap no snapshot com mudança de contrato versionada | F3 |
| C-48 MON-2 — degradação sem IC | Imp. | `learning/monitor.py:133-211` | `detect_degradation`: limiares pontuais (expectância < 0, DD +10 pp, PF < 1,0, expectância −50%), nenhuma significância, nenhum IC, nenhum n mínimo | Alerta sobre ruído; degradação real sem significância passa ou dispara por artefato | Degradação com IC (ou n mínimo + teste); limiares com significância declarada | F3 |
| C-49 M13 — sem regressão de determinismo do bootstrap | Imp. | `tests/test_exp0_bootstrap.py:28-34` | Só seed 42 / 200 resamples / sintético; nada com a configuração de produção (seed 7, 10.000 resamples, `lab.py:121-122`) nem com `PYTHONHASHSEED` distintos | Determinismo do bootstrap em produção não tem regressão; mudança silenciosa de resultado possível | Teste de determinismo com a configuração de produção e `PYTHONHASHSEED` distintos | F3 |
| C-50 TEST-FRACO — testes fracos ou ausentes por módulo | Imp. | `tests/test_learning_simulation.py`, `reports/cycle.py`, `config/` | `test_learning_simulation.py`: 3 testes para `simulation.py` (214 linhas, orquestra o ciclo inteiro); `reports/cycle.py` sem arquivo próprio de teste; `config/` sem testes; scripts sem testes (exceto parse/trim) | O módulo que orquestra tudo é o menos testado; mudança no ciclo quebra silenciosamente a rodada inteira | Plano de testes por módulo antes da adaptação; cobertura mínima por camada no plano B0–B6 (§11) | F3 |
| C-51 BORDA — sem teste de borda de congelamento/corte nem truncamento | Imp. | `tests/` | Grep: 0 ocorrências de "congelamento" em `tests/`; sem teste de truncamento de pacote | Bordas de congelamento e de truncamento sem regressão | Testes de borda de congelamento/corte e de truncamento de pacote | F3 |
| C-52 DOCS — documentos desatualizados que contradizem o código | Imp. | `docs/RELATORIO_FASE3.md:3`, `docs/RESUMO_TECNICO.md`, `docs/PROVA_ANCORA_EXTERNA.md` | `RELATORIO_FASE3.md` cabeçalho "aguardando auditoria final (Debi)" vs §6 com auditoria final; `RESUMO_TECNICO.md` para na Fase 2 ("Fase 3 não iniciada"); `PROVA_ANCORA_EXTERNA.md` desatualizada (C-58); `RELATORIO_FASE3.md` §5.3 diz MACD ETH 1d WF 2/3, o banco diz 1/3 (sem mudança de veredito) | Quem segue a documentação erra; prosa à mão diverge do artefato | Atualizar os documentos ou marcá-los como históricos; relatórios gerados a partir dos valores com citações que resolvem para artefatos (U09) | F3 |
| C-53 D2/I7 — atestação da âncora desatualizada | Imp. | `docs/PROVA_ANCORA_EXTERNA.md:28-30`, `docs/memory_checkpoints.json` | Doc lista sha256 `b66c5aee…` / `94c7032f…` e 3 checkpoints; estado atual: `docs/memory_checkpoints.json` sha256 `91b2d120…`, espelho `~/.orion-anchors/memory_checkpoints.json` sha256 `1686131d…`, 27 entradas no manifesto | Quem seguir o doc falha na comparação | Atualizar checkpoints e hashes no documento antes que um terceiro siga o procedimento | F3 |
| C-54 D6 — convenção de contagem nunca declarada | Imp. | Banco real (ro) | 16 tabelas (excl. `sqlite_sequence`), 21.925 linhas = 21.923 append-only + 2 `schema_meta`; com `sqlite_sequence` (2 linhas): 17 tabelas / 21.927 linhas; `docs/CONVENCOES_CONTAGEM.md` não existe | Contagens divergem entre documentos conforme o que se conta; reconciliação manual a cada auditoria | Escrever `docs/CONVENCOES_CONTAGEM.md` com a regra única de contagem | F3 |
| C-55 M11 — motivo do critério 1 não distingue "bootstrap ausente" de "IC ≤ 0" | Menor* | `learning/selector.py:208-215` | Um único motivo "expectancia <= 0 ou limite inferior do bootstrap <= 0" para três causas distintas | Impossível auditar por que uma combinação ficou de fora; o seletor falha fechado corretamente, só o diagnóstico é cego | Dois motivos distintos; a Fase 4 §4.8 já exige isso para o seletor forward | F2, F3 |
| C-56 M12 — ordenação em `recommend` só segura por invariante implícita | Menor* | `learning/selector.py:348-350` | Sort por `(bootstrap_ci_low, profit_factor)` sem guarda contra `None`; reproduzido: sort com `bootstrap_ci_low: None` levanta `TypeError`; hoje só chegam aprovadas (critério 1 exige `ci_low > 0`), sem guarda explícita | Latente: qualquer caminho futuro que entregue `None` ao sort quebra `recommend` | Guarda explícita (`ci_low is not None`) ou sort com chave que trate `None` como −inf | F2, F3 |

\* C-55/C-56: F2 os classifica como menores; F3 como importantes. Mantida a gravidade menor (F2) com a divergência de classificação registrada — o defeito é o mesmo; a divergência é só de rótulo. Ver §13 DV-16 (nota).

| C-57 GOD — funções longas / god class | Imp. | `core/memory.py` (2.257 linhas), `learning/lab.py:240`, `learning/selector.py:289`, `strategies/backtest.py:138` | `restore` (~157 linhas), `checkpoint` (~126 linhas), `_append` (~77 linhas); `run_experiment` 235 linhas; `recommend` 122 linhas; `check_criteria` 98 linhas; `_run` 119 linhas | Mudança localizada exige ler centenas de linhas; erro metodológico esconde-se em função longa | Refatoração incremental por extração de funções nas adaptações (não como fase própria) | F1, F3 |
| C-58 DUP — duplicação de lógica | Imp. | Vários módulos e scripts | `_fmt` em 6 scripts; `verdict` em 3 scripts; `_now()` em 4 módulos de `learning/` + `_now_iso` em 3 arquivos; validação de dados em 3 lugares; `compute_all` e `compute_context_frame` calculam ADX e `volume_ratio` por caminhos separados — duas fontes de verdade para os mesmos números | Consequência já observada: SEL-PF (PF de regime diverge entre motor e seletor) | Unificar as funções duplicadas (uma única função de PF, uma única validação, um único caminho de indicadores) | F1, F3 |
| C-59 DEP — dependências sem pin nem lock | Imp. | `requirements.txt` | Só `pandas>=2.0`, `numpy>=1.26`, `requests>=2.31`; sem `pyproject`/`setup.py`, sem lock, sem pytest (unittest stdlib); ambiente atual: numpy 2.5.5, pandas 3.1.2 — majors acima do piso, sem teto | Reprodução futura pode instalar majors diferentes e mudar resultados numéricos | Pin exato + lock (ou `requirements.txt` com teto); registrar as versões instaladas no manifesto de cada rodada | F1 (F3: não re-verificado, herdado) |
| C-60 MORTO — código morto e placeholders | Imp. | `data/stooq.py`, `data/coinbase.py:60`, `data/schemas.py:33`, `data/storage.py:44`, `dashboard/`, `reports/`, `config/__init__.py` | `data/stooq.py` (35 linhas): só o próprio teste o importa; `fetch_price`, `empty_df`, `list_stored`: nenhuma chamada produtiva; `dashboard/__init__.py`: 1 linha, placeholder; `reports/`: só `cycle.py`; `config/__init__.py`: 1 linha; docstring do coletor ainda diz que o fallback é Stooq (desatualizado — o fallback real é Brapi) | Código morto confunde quem lê a arquitetura; docstring desatualizada induz a erro sobre o caminho de fallback | Remover ou marcar o código morto quando se tocar nos arquivos; atualizar o docstring do coletor | F1, F3 |
| C-61 NMONTHS — `n_months`: docstring vs código | Imp. | `strategies/bootstrap.py`, `learning/lab.py:391` | Docstring: "12 meses completos" vs código: qualquer mês com ≥1 trade conta; meses sem trades não existem como blocos; a média reamostrada é ponderada por trades, não por meses; trade 31/jan→fev conta só jan | Mesma raiz de E9; em binárias, um mês M1 com 1 aposta conta igual a um mês com 10.000 apostas | Corrigir a docstring; no binário, ponderar por exposição e exigir densidade mínima por mês | F2 |
| C-62 F-R1-5 — derivação de seed acopla N entre reexecuções | Imp. | `learning/adapters.py:194-205` (`r1_eval`) | Semente da simulação i = `seed_base + seed_offset * n_sims + i`; para `seed_offset=0` (TrendRSI) a semente é `42 + i`, independente de N; para `offset=1` (MACD, V2) é `42 + N + i` — mudar N desloca todas as sementes; em nenhum caso as streams são prefixos uma da outra | P-valores de N diferentes não são comparáveis nem combináveis (reforça E11) | Derivar seeds de forma independente de N (ex.: seed por índice global fixo), ou registrar N e tratar cada N como família distinta | F2 |

### 2.1.3 Menores conhecidos (20)

| ID | Grav. | Módulo / arquivo | Evidência concreta | Consequência | Solução recomendada | Fontes |
|---|---|---|---|---|---|---|
| C-63 PF-inf — PF `inf` passa no critério 2 | Menor | `learning/selector.py:218-222` | `inf > 1,2` é `True`, sem distinção; reproduzido: célula com `profit_factor=inf` e demais critérios passando → `criterios["profit_factor"]=True` | Estratégia sem nenhuma perda observada (amostra pequena) passa no corte de PF | Exigir n mínimo e IC de PF (U04) antes de aceitar `inf`; ou tratar `inf` como "não avaliável" no critério 2 | F2, F3 |
| C-64 E13 — Holm "reportada" não existe no laboratório | Menor | `strategies/metrics.py:250-266` | `holm_adjust` existe; chamadores: só `scripts/reevaluate_lab.py:297` e `scripts/run_exp2.py` (saídas JSON de scripts) e testes; zero chamadores em `learning/`; nenhum campo em `EvaluationRecord`/`result_summary` | "Reportada" sem existir no processo; Holm indisponível para decisão | Implementar Holm no lab (campo no `result_summary`, calculado junto ao R1) ou remover "reportada" da Fase 4 e registrar Holm como disponível-na-biblioteca | F2, F3 |
| C-65 R1-DOC — docstring do R1 não diz "unilateral" | Menor | `strategies/r1.py:84-90` | Docstring "Valor-p do R1: (1 + simulações >= observado) / (1 + total)" — sem a palavra "unilateral", embora o cálculo seja de cauda superior | Leitura errada do p-valor por quem implementa ou audita | Acrescentar "unilateral (cauda superior)" à docstring | F3 |
| C-66 MON-1 — snapshot sem avaliação inventa `max_drawdown=0.0` | Menor | `learning/monitor.py:100-108`, `tests/test_learning_monitor.py:147` | Demais campos `None`, só o drawdown vira `0.0` e alimenta `detect_degradation`; o teste `test_sem_avaliacao_snapshot_zerado` consagra o 0.0 (`assertEqual(snap.max_drawdown, 0.0)`); baseline vazia (DD 0,0) + snapshot real seguinte com DD > 0,10 → `detect_degradation` dispara `critica` por artefato | Alarme falso de degradação crítica por artefato de baseline | Snapshot sem avaliação deve ter `max_drawdown=None` (ou "sem avaliação"); corrigir o teste que consagra o 0.0 | F3 |
| C-67 TOKEN-QS — token Brapi via env em query string | Menor | `data/brapi.py:50-53` | `params["token"] = token` — o token vai na query string (fica em logs de proxy/servidor) | Vazamento de credencial em logs | Enviar o token em header (`Authorization`), não em query string | F1, F3 |
| C-68 SET-FREEZE — `set` não congelado em `_freeze_value` | Menor | `core/contracts.py:173-189` | Ramos só para `Mapping`, `list`, `tuple`, dataclass — `set`/`frozenset` passam mutáveis dentro de contrato "profundamente imutável" | Mutabilidade silenciosa dentro de contrato congelado | Adicionar ramo para `set`/`frozenset` em `_freeze_value` | F1, F3 |
| C-69 ADX fora de `compute_all` | Menor | `indicators/trend.py`, `indicators/compute.py`, `learning/context.py:122-123` | `indicators/trend.py` define `adx()` (78 linhas), mas `compute_all` não o chama: devolve EMA9/21, RSI14, MACD, volume_sma20, volume_ratio, OBV, VWAP — sem ADX; o ADX (base do regime ctx-v1) só é calculado em `learning/context.py`, fora do orquestrador | Dois caminhos de cálculo de indicadores (ver DUP); `compute_all` não é "todos os indicadores" | Incluir o ADX em `compute_all` (ou documentar a exclusão e unificar o caminho) | F1 |
| C-70 Warm-up 35/200/250 — pisos divergentes | Menor | `indicators/validation.py`, `strategies/backtest.py`, `learning/lab.py:116`, `indicators/warmup.py` | Três pisos: `MIN_ROWS_DEFAULT = 35` ("MACD precisa de 26+9"), `LAB_MIN_WARM_UP = 200`, `LabConfig.warm_up = 250`; `compute_all` aceita 35 linhas; o lab rejeita < 200; `warmup_error` exige referência com `2 × warm_up`; a comprovação de tolerância 1e-6 só cobre EMA/RSI/MACD, não OBV/VWAP (N-07) | Um DF que passa em `compute_all` pode falhar no lab — e vice-versa; warm-up "comprovado" não vale para OBV/VWAP nem M1 | Piso único de warm-up expresso em tempo + candles, reconciliado entre os três lugares; incluir OBV/VWAP na comprovação ou documentar a exclusão | F1 |
| C-71 CLEAR-RO — `clear_read_only` sem registro | Menor | `core/memory.py:752-763` | A própria docstring admite: "Não há registro automático desta ação dentro do banco" | Ação sobre o banco sem trilha de auditoria | Registrar a ação (append de evento administrativo) | F3 |
| C-72 VERIF-OK — `verify_integrity` dá `ok` com mismatches recuperáveis | Menor | `core/memory.py:1700-1712` | `recoverable_only` (espelho adiante do manifesto / entrada divergente) → `verdict = "ok"` mesmo com `mismatches` não vazios | Veredito "ok" esconde divergências que merecem atenção | Veredito distinto (ex.: "ok_com_ressalvas") quando há mismatches recuperáveis | F3 |
| C-73 FLOCK — `_try_exclusive_lock` devolve `True` sem fcntl | Menor | `core/memory.py:697-708` | `if not _HAS_FCNTL or self._lock_fd is None: return True` — sem guarda (ex.: Windows) e sem prova de ausência de escritor | Lock exclusivo que não prova exclusividade em ambiente sem fcntl | Documentar a limitação por plataforma ou implementar guarda alternativa | F3 |
| C-74 M10 — "âncora externa" é espelho local | Menor | `core/memory.py:610` | `Path.home() / ".orion-anchors" / "memory_checkpoints.json"` — mesma VM, sem carimbo de tempo externo | A "âncora" não ancora nada fora da VM; prova de existência temporal fraca | OpenTimestamps como primeira opção de âncora (decisão do Atlas §12, U13), após validação técnica | F3 |
| C-75 UNUSED-IMPORTS — imports não usados | Menor | `core/contracts.py:23`, `core/memory.py:71` | `contracts.py:23` importa `field`, zero usos de `field(` no arquivo; `memory.py:71` importa `Costs`, zero usos (grep só retorna a linha do import); demais (data/*, indicators/*, scripts) herdados, não re-verificados | Higiene; imports mortos confundem leitura | Remover os imports confirmados; re-verificar os herdados quando se tocar nos arquivos | F3 (parcial) |
| C-76 ABS-PATH — caminhos absolutos no código | Menor | `core/memory.py:610`, scripts, testes | Confirmado: `Path.home()/".orion-anchors"`; demais (scripts, testes `~/.orion-test-tmp`) herdados, não re-verificados | Portabilidade e reprodutibilidade em outra máquina | Centralizar caminhos em `config/settings.py` | F3 (parcial) |
| C-77 GITIGNORE — não cobre `evidencias/`, `*.sqlite` fora de `storage/`, `*.log` | Menor | `.gitignore` | Cobre `.venv/`, `.env`, `__pycache__/`, `storage/`, `*.csv`, `*.parquet`, `.vscode/`, `.DS_Store` — sem `evidencias/`, sem `*.sqlite`, sem `*.log` | Arquivos que deveriam ser ignorados podem ser commitados | Acrescentar as três entradas ao `.gitignore` | F3 |
| C-78 NO-FROZENDICT — `learning/engine.py` não usa `FrozenDict` | Menor | `learning/engine.py`, `evolution.py`, `monitor.py`, `simulation.py` | Zero ocorrências de `FrozenDict` nesses arquivos; só `lab.py` e `selector.py` usam | Registros mutáveis onde o padrão do projeto é imutabilidade profunda | Adotar `FrozenDict` nos registros do motor/evolução/monitor/simulação | F3 |
| C-79 ONE-SHOT — scripts one-shot/demo commitados | Menor | `scripts/primeira_carga_fase3.py`, `scripts/seed_library.py`, `scripts/risk_demo.py` | Existem e são importáveis; `primeira_carga_fase3.py` escreve no banco real (C-09) | Risco de execução acidental de script que escreve no banco real | Arquivar os one-shots fora do caminho de execução (ou marcar com guarda explícita de confirmação) | F3 |
| C-80 SLEEPS — testes concorrentes dependem de `time.sleep` | Menor | `tests/test_core_backup_concurrent.py:68,77,112,118`, `tests/test_core_restore_concurrent.py:57,145,168` | Sleeps de 0,001–0,1 s e 0,05–0,3 s; risco flaky não provado; passaram nas execuções anteriores | Testes temporalmente frágeis; falsos negativos/positivos intermitentes | Substituir sleeps por sincronização explícita (eventos/barreiras) | F3 |

**Contagem §2.1:** 80 únicos — 11 bloqueadores (C-01–C-11), 49 importantes (C-12–C-62), 20 menores (C-63–C-80). Verificação da união: Auditor 3 confirmou 72; Auditor 1 acrescenta 5 que o Auditor 3 não cobriu (T1, ADX, warm-up divergente, PROV, DEP); Auditor 2 acrescenta 3 (WF-1, F-R1-5, NMONTHS). 72 + 5 + 3 = 80.

## 2.2 Problemas NOVOS para o objetivo binárias (47 únicos, deduplicados)

### 2.2.1 Bloqueadores novos (11)

#### N-01 — O laboratório trava em M1: `periods_per_year_for` não conhece `1m`
- **Gravidade:** bloqueador. **Fontes:** F1-NB-01, F3-NB-03, F2-N-BIN-08 (três auditores, mesmo problema).
- **Arquivo/função:** `learning/adapters.py:30-45` (`periods_per_year_for`), chamado por `learning/lab.py:348-349` (`run_experiment`, antes de qualquer cálculo); `data/history.py:46` (`_TIMEFRAME_NAMES = {3600: "1h", 86400: "1d"}`).
- **Evidência:** reproduzido (F1 e F3): `periods_per_year_for("BTC", "1m")` → `ValueError: sem períodos por ano definidos para BTC 1m` (idem `ETH 1m`, `"5m"`, `"15m"`); `("BTC","1h")` → 8760. A função é uma tabela hardcoded: só `1h`→BTC e `1d`→BTC/ETH/B3/FIIs.
- **Consequência:** nenhuma avaliação M1 pode rodar via `run_experiment` sem alterar código — o novo objetivo é inexequível no lab atual, mesmo com dados M1 em mãos. É o primeiro bloqueio de implementação do projeto binário.
- **Solução recomendada:** tabela de períodos por ano por (símbolo, timeframe) incluindo M1 (cripto 24/7: 525.600; M1 B3 seria pregões×minutos, a definir) ou, preferencialmente, derivar `periods_per_year` da granularidade e do calendário do mercado, com teste para cada (símbolo, timeframe) suportado; suporte a M1 em `data/history.py`.

#### N-02 — M1 via Coinbase é possível, mas a coleta de 2 anos custa 3.504 requisições sem resume
- **Gravidade:** bloqueador (operacional). **Fonte:** F1-NB-02.
- **Arquivo/função:** `data/coinbase.py:23-58`, `data/history.py:52-73` (`fetch_coinbase_history`), `scripts/collect_history.py`.
- **Evidência:** granularidade 60 é nativa da Coinbase (allow-list `{60, 300, 900, 3600, 21600, 86400}`, máx. 300 candles/requisição). 2 anos de M1 = 730×1440 = 1.051.200 linhas → 3.504 requisições (chunk de 300 candles = 5h). `fetch_coinbase_history` pagina com `sleep_s=0.2` → piso de ~12 min só de sleeps; **não há resume/checkpoint**: se falhar no chunk 3.000, tudo é perdido; não há asserção de que cada chunk devolveu 300 linhas; `http.get` tem retry (429/5xx, backoff 1s/2s/4s), mas um chunk que falha após os retries aborta a coleta inteira; o endpoint rejeita janela > 300 candles (400) — o chunk tem exatamente 300 candles de span, no limite, sem margem.
- **Consequência:** a primeira carga M1 é uma operação frágil de ~15–30 min, sem recuperação parcial; qualquer 429 persistente no meio invalida o trabalho. Sem coleta confiável não há backtest M1.
- **Solução recomendada:** coleta com checkpoint por chunk (gravar progresso + último timestamp), resume, validação de contagem por chunk, backoff com jitter e limite de taxa explícito, e manifesto por chunk ou por arquivo final com hash.

#### N-03 — B3/FIIs em M1 são impossíveis nas fontes atuais
- **Gravidade:** bloqueador. **Fonte:** F1-NB-03 (F5 §6 concorda: "não existe fonte gratuita confiável de M1 profundo para B3/FIIs").
- **Arquivo/função:** `data/yahoo.py:23-79`, `data/brapi.py:44-63`, `data/history.py:75-93` (`fetch_b3_history`), `config/assets.py`.
- **Evidência:** Yahoo `interval=1m` tem lookback máximo de ~7 dias (F5, verificado em 3 fontes; F4 diz ~30 dias — ver DV-12); Brapi: `interval` aceita só `1d/1wk/1mo` (`data/brapi.py:44`) — não há intraday; Stooq descartado (JS challenge). O universo B3/FII do ORION (PETR4, VALE3, HGLG11, MXRF11) não tem fonte M1 — nem para 7 dias de treino decente, quanto mais 2 anos.
- **Consequência:** se o centro binário pretende operar B3/FIIs em M1, precisa de fonte nova (ex.: B3/Cedro/Profit via API, ou fonte paga) ou aceitar que binárias B3 não existem no desenho. Se o escopo binário for só cripto, isso deve ser decidido e registrado explicitamente — hoje o universo mistura os dois sem distinção de granularidade.
- **Solução recomendada:** decisão humana (escopo: só cripto em M1, ou nova fonte B3) + pré-registro da fonte antes de qualquer coleta; teste direto Brapi M1 na fase B0 (F5); sem isso, não desenhar estratégias B3-M1.

#### N-04a — O esquema não modela operação binária em nenhum ponto
- **Gravidade:** bloqueador. **Fontes:** F3-NB-01, F1-NB-04 (parte).
- **Arquivo/função:** `core/contracts.py` (contratos C1–C15), `core/memory.py` (DDL l. 188-461), `learning/*`.
- **Evidência:** grep por `CALL`/`PUT` em `learning/`, `core/`, `risk/`, `reports/`, `strategies/`: zero ocorrências (só `CalledProcessError` em `memory.py:563`). `TradeRecord` (`contracts.py:359-383`) tem `entry_price/exit_price/return_net/return_gross/fees/entry_capital/exit_capital` — sem direção (CALL/PUT), sem expiração, sem payout (oferecido e realizado), sem preço da corretora vs. preço de referência, sem stake, sem latência, sem motivo de AGUARDAR. `Metrics` (`contracts.py:340-357`) não tem probabilidade, payout nem taxa de acerto vs. breakeven. `RecommendationRecord` (`contracts.py:402-415`) não tem probabilidade, expiração, payout nem stake. Nenhuma tabela registra decisões ou cotações da corretora.
- **Consequência:** o novo objetivo não pode ser registrado, auditado ou aprendido com o esquema atual — qualquer implementação binária teria de inventar campos fora do contrato ou sobrecarregar campos spot com outro significado (o que quebraria a cadeia de hashes semântica e todos os consumidores).
- **Solução recomendada:** desenhar (sem implementar nesta missão) os contratos binários antes de qualquer código: `BinaryTradeRecord` (direção, expiração, payout oferecido/realizado, preço referência, preço corretora, stake, latência, motivo de AGUARDAR, resultado 0/1) e `BinaryDecisionRecord` (p̂ calibrada, limiar, expiração, payout, decisão CALL/PUT/AGUARDAR + motivo), com aprovação de Atlas/Kauã e migração append-only (tabela nova, nunca ALTER nas existentes). F5 §7.4 detalha 8 tabelas `binary_*` — ver §3 e §13 DV-3.

#### N-04b — Backtest e R1 simulam retorno spot; o payoff binário é uma função degrau, sem expiração fixa
- **Gravidade:** bloqueador. **Fontes:** F3-NB-02, F1-NB-04 (parte), F2-N-BIN-02, F2-N-BIN-03.
- **Arquivo/função:** `strategies/backtest.py:138-230` (`_run`), `learning/adapters.py:137-152` (`_simulated_trade_return`), `learning/lab.py:353-380`, `strategies/r1.py`, `core/contracts.py` (contratos `TradeRecord`/`Signal`).
- **Evidência:** `_simulated_trade_return` compra a `closes[entry]·(1+slip)`, vende a `closes[exit]·(1−slip)` e devolve retorno proporcional ao movimento — o nulo R1 é "entradas aleatórias no mercado spot". O payoff binário é `+payout` se `preço(expiração) > preço(entrada)` (CALL) e `−stake` caso contrário, independentemente da magnitude do movimento. O modelo de trade atual: sinal da linha `i-1` executa no close da linha `i`; posição aberta até sinal contrário ou liquidação forçada no último close (`backtest.py:207-230`); retorno = variação de preço líquida de fee+slippage. Não existe: (a) instante de expiração (15 min = 15 candles M1 após a entrada); (b) alinhamento entrada→expiração; (c) payout; (d) preço de referência vs preço efetivo da corretora — o schema só tem `source`, e `fetch_price` (único preço "ao vivo") não tem nenhuma chamada produtiva; (e) liquidação por regra da corretora. Grep por `expir|payout|broker|corretora|latenc|spread` em `core/ data/ indicators/ strategies/ learning/ config/ reports/ dashboard/` retorna zero ocorrências relevantes.
- **Consequência:** reutilizar `run_backtest` para binárias produziria números que não correspondem a nenhuma opção real — o payoff, a expiração e o preço de liquidação seriam todos modelados errado ao mesmo tempo. É o erro de modelagem mais grave do novo objetivo: um backtest spot com outro nome.
- **Solução recomendada:** novo modelo de trade binário (contrato próprio: `entry_time`, `expiry_time`, `entry_price_ref`, `entry_price_broker`, `payout`, `resultado ∈ {win, loss}`), com expiração alinhada a boundaries de 15 min e liquidação no preço do instante de expiração; novo motor de liquidação binária e novo nulo R1 (entradas aleatórias com mesma expiração e mesmo payout, payoff binário simulado); manter o backtest spot intacto e separado; pré-registrar antes de qualquer experimento.

#### N-05 — Backtest investe 100% do capital por trade, sem stake (all-in)
- **Gravidade:** bloqueador. **Fonte:** F2-N-BIN-01.
- **Arquivo/função:** `strategies/backtest.py:138-175` (`_run`: `shares = (cash − entry_fee) / exec_price`, `cash = 0.0`).
- **Evidência:** não existe parâmetro de stake, fração de capital ou tamanho de aposta em nenhuma função do backtest, do lab ou do risk. Cada entrada aplica todo o caixa.
- **Consequência:** num payoff 0/1, uma única aposta perdida zera o capital (retorno −100%, `cash = 0`, ruína no primeiro erro). No spot isso é benigno porque a perda é só a variação do preço; no binário é ruína determinística. Qualquer número de "retorno total", "drawdown" ou "expectância" calculado por esse motor para binárias é sem sentido.
- **Solução recomendada:** novo motor binário com stake explícito (fração fixa do capital ou valor fixo, pré-registrado), capital sobrevivendo a perdas; nunca reutilizar `_run` para payoff 0/1.

#### N-06 — Máquina de estados de posição única descarta sinais sobrepostos
- **Gravidade:** bloqueador. **Fonte:** F2-N-BIN-04.
- **Arquivo/função:** `strategies/backtest.py:165-168` (`BUY só se shares == 0`; `SELL só se shares > 0`).
- **Evidência:** reprodução: BUY nas linhas 1, 2 e 3 (com SELL na 10) → 1 trade; os sinais das linhas 2 e 3 são silenciosamente descartados. Sinal BUY só na última linha → 0 trades.
- **Consequência:** com expiração de 15 min em M1, apostas legítimas se sobrepõem por construção (uma por minuto, 15 simultâneas). O motor atual executaria no máximo 1 a cada 15 min — e descartaria as demais sem registro. A taxa de sinais do sistema seria ~1/15 da real, e a amostra de apostas seria selecionada pelo estado da posição, não pela estratégia.
- **Solução recomendada:** carteira de apostas simultâneas (uma aposta por sinal, com expiração própria); limite de exposição simultânea como parâmetro de risco explícito (não como efeito colateral do estado).

#### N-07 — R1 não representa apostas binárias e quebra com exceção
- **Gravidade:** bloqueador. **Fonte:** F2-N-BIN-05.
- **Arquivo/função:** `strategies/r1.py:20-60` (`generate_random_entries`: entradas sem sobreposição, `ValueError` se a soma das pegadas exceder `n_rows`); `learning/adapters.py:150-210` (`r1_eval`, `_simulated_trade_return`); `learning/lab.py:376-389` (`r1_eval` chamado sem try — a exceção aborta `run_experiment` sem registrar nada).
- **Evidência:** reprodução: 100 apostas de 15 linhas em 1.000 linhas → `ValueError: soma das durações excede o número de linhas`. Apostas binárias reais se sobrepõem (15 simultâneas por minuto); o R1 não consegue representar o conjunto observado — e, quando tenta, o lab quebra em vez de registrar "R1 não aplicável".
- **Consequência:** sem R1, some o principal benchmark contra aleatoriedade; com R1 adaptado ingenuamente (forçar não-sobreposição), o benchmark testaria outra coisa (apostas espaçadas, não a estratégia).
- **Solução recomendada:** R1 binário novo: entradas aleatórias com sobreposição permitida (mesma taxa de apostas por unidade de tempo), payoff 0/1 com o mesmo payout, comparação da taxa de acerto (não da expectância de preço); `run_experiment` deve registrar "R1 não aplicável + motivo" em vez de quebrar.

#### N-08 — Critérios do seletor (A1–A12/R1–R4) não traduzem para payoff binário
- **Gravidade:** bloqueador. **Fonte:** F2-N-BIN-06.
- **Arquivo/função:** `learning/selector.py:189-287` (8 critérios Fase 3); Fase 4 §8.1–§8.2 (A1–A12/R1–R4).
- **Evidência (mapeamento critério a critério, F2):** A1 n≥30 — 30 apostas cabem em 30 min de M1, sem poder (quebra); A2 n_months≥12 — 12 meses de M1 = dezenas de milhares de apostas correlacionadas (quebra); A3 expectância>0 e ci_low>0 — expectância de preço não existe; análogo é taxa de acerto vs breakeven (reescrever); A4 expectância ≥0,2%/trade — 0,2% de quê? (quebra); A5 PF>1,2 — PF binário = p·payout/(1−p): PF>1,2 a payout 80% ⟺ p>60% — mais exigente que o breakeven (55,6%) sem justificativa (reescrever); A6 custos ×1,5 — sem análogo definido (quebra); A7 R1 corrigido — R1 spot não representa apostas (quebra); A8 PF>1 em ≥3/4 blocos — traduz, mas blocos trimestrais em M1 têm milhares de apostas (reescrever); A9 drawdown<30% — drawdown de equity all-in sem sentido (quebra); A10 outperformance_diluted>0 — B&H diluído não existe para binárias (quebra); A11 expectância>0 em ≥2 regimes — traduz para taxa de acerto por regime, mas exige IC por regime (inexistente) (reescrever); A12 custos incluídos — payout precisa estar incluído por aposta (reescrever); R1 ci_high<0 — análogo: IC da taxa de acerto todo abaixo do breakeven (reescrever); R2 PF<0,8 — PF<0,8 a payout 80% ⟺ p<50%, coerente em espírito, arbitrário em número (reescrever); R3 drawdown≥50% — sem sentido (quebra); R4 0/4 blocos PF>1 — traduz, com o mesmo problema de A8 (reescrever).
- **Consequência:** não adaptar os limiares — reescrever o conjunto de critérios; usar os critérios spot para binárias aprovaria ou reprovaria pelo motivo errado.
- **Solução recomendada:** análogo correto proposto (hipótese, não decisão): aprovação ⟺ IC inferior (Wilson, 90% ou 95%) da taxa de acerto > 1/(1+payout) com margem econômica, R1 binário significativo, estabilidade entre blocos e entre expirações (5/10/15 min), n em apostas independentes (não brutas); congelar a nova versão (`criterios-binario-v1`) antes de qualquer experimento; os critérios spot A1–A12/R1–R4 ficam restritos ao caminho spot.

#### N-09 — Nulo binomial p0=0,5 é o nulo errado para binárias
- **Gravidade:** bloqueador. **Fontes:** F2-N-BIN-07, F3-NB-06 (mesmo problema, dois auditores).
- **Arquivo/função:** `strategies/metrics.py:222` (`binomial_pvalue`, p0=0,5), `:297` (`compute_metrics` sempre chama com o default); `learning/adapters.py:64-65`.
- **Evidência:** payout 80% → breakeven 55,56%. Estratégia com 53% de acerto em 1.000 apostas (EV = 1,8·0,53 − 1 = −4,6% por aposta, perdedora) → `binomial_pvalue(530, 1000, p0=0,5) = 0,031` — "significativa" contra o nulo errado. Contra o nulo correto: `binomial_pvalue(530, 1000, p0=0,5556) = 0,95`. Com 106/200: p=0,218 vs 0,5; p=0,788 vs 0,5556. É a mesma falha estrutural de BIN-1 (C-20), agravada: em binárias o nulo errado não é só metodologicamente inadequado, é aritmeticamente o número errado. O erro cresce com n: em M1, n grande torna qualquer p>50% "significativo".
- **Consequência:** o teste que no spot era só "complementar enganoso" vira, no binário, o teste natural da taxa de acerto — e, com p0=0,5, aprovaria estratégias perdedoras com amostras grandes.
- **Solução recomendada:** `binomial_pvalue` com `p0` parametrizado pelo payout da aposta (`p0 = 1/(1+payout)`); quando o payout varia por aposta, usar teste de EV (IC da taxa de acerto vs breakeven ponderado) ou binomial com p0 = breakeven médio ponderado, documentando a aproximação; nunca p0=0,5 no caminho binário.

#### N-10 — Identidade sem dimensão de expiração/payout: variantes binárias colapsam
- **Gravidade:** bloqueador. **Fonte:** F3-NB-04.
- **Arquivo/função:** `learning/engine.py:232-296` (`learn`, dedup por `(title, statement)`), `learning/selector.py:56-76` (`_latest_evaluations`), `learning/lab.py:152-170` (descritor).
- **Evidência:** o título do aprendizado (`engine.py:267-280`) é `"{nome} {versão} {símbolo} {timeframe} ({escopo})"` — sem expiração, sem payout. Duas variantes binárias (15 min vs. 5 min, payout 80% vs. 70%) da mesma estratégia geram o mesmo título e o mesmo statement quando os números coincidem, e `learn()` pula a segunda como duplicata (l. 288-290). No seletor, `_latest_evaluations` usa a chave `(strategy_name, strategy_version, symbol, timeframe)` — avaliações de expirações diferentes da mesma combinação sobrescrevem-se como "mais recente". O descritor do experimento também não tem expiração/payout.
- **Consequência:** o sistema não consegue distinguir — e portanto não consegue aprender — qual expiração/payout funciona; a "avaliação mais recente" pode ser de outra expiração, e o seletor decidiria sobre a variante errada sem nenhum sinal de erro.
- **Solução recomendada:** incluir `expiry_minutes` e `payout` (oferecido) na identidade do experimento, na chave da tabela de evidências, no título do aprendizado e no contrato de decisão — como parte do desenho de N-04a, antes de qualquer experimento binário.

### 2.2.2 Importantes novos (27)

#### N-11 — Latência e cache: TTL de 15 min e chave sem timeframe tornam o dado "ao vivo" defasado ou trocado
- **Gravidade:** importante. **Fonte:** F1-NB-05.
- **Arquivo/função:** `data/cache.py:17-58`, `data/collector.py:23-24`, `data/http.py:17-42`, `config/settings.py:16`.
- **Evidência:** `CACHE_TTL_SECONDS = 900` (15 min) — em M1, um cache "fresco" pode ter 15 candles de defasagem; `cache_key(source, symbol, params="")` não inclui timeframe/granularidade/range, e o coletor nunca passa `params` — a mesma chave `coinbase|BTC|crypto` serviria para 1h e 1m (colisão). `http.get`: timeout 15 s + até 3 tentativas com backoff 1s/2s/4s — uma decisão de entrada no minuto exato pode consumir 15 s + retries antes de falhar; não há nenhuma medição de latência no código (nenhum timestamp de requisição/resposta, nenhum campo de latência).
- **Consequência:** em binárias, 1 minuto de atraso é 6,7% da vida de uma opção de 15 min; dado defasado de 15 min é uma decisão sobre o passado. O cache atual foi desenhado para análise spot assíncrona, não para decisão por minuto.
- **Solução recomendada:** TTL por timeframe (M1: ≤ 60 s, ou sem cache para decisão), chave com timeframe+range, medição e registro de latência por requisição, timeout por operação com deadline explícito.

#### N-12 — Walk-forward em M1 explode: 484 janelas com o default atual
- **Gravidade:** importante. **Fontes:** F1-NB-06, F3-NB-14, F2-N-BIN-09 (três auditores).
- **Arquivo/função:** `learning/lab.py:100-128` (`LabConfig`), `strategies/walkforward.py:27-67,106-117`, `learning/selector.py:230-233` (SEL-1).
- **Evidência:** com o default 4320/2160, 2 anos de M1 (n=1.051.200, warm-up 250) dão `floor((1051200-250-4320-2160)/2160)+1 = 484 janelas` (verificado por cálculo nesta consolidação; F3 registra "~483" — ver DV-14). O critério SEL-1 (`wf_windows == 6`) já falha sempre em 1h no segmento de 4 anos (14 janelas); em M1 falha por duas ordens de magnitude. `walk_forward_lab` recalcula os indicadores em cada janela — 484 recálculos de `compute_all`. O `train_size` de 4320 min = 3 dias e o `test_size` de 2160 min = 1,5 dia: os conceitos de "treino/teste" do desenho spot não significam nada em M1 sem redefinição. Em tempo: 4320+2160 linhas = 9 meses em 1h, mas 4,5 dias em M1.
- **Consequência:** nenhum critério WF atual é aplicável a M1; rodar o WF default em M1 é computacionalmente pesado e metodologicamente vazio; o WF em M1 testa consistência entre dias, não entre regimes.
- **Solução recomendada:** congelar tamanhos de WF por timeframe (E2 estendido a M1: ex. treino/teste em dias/semanas, não em candles — ex.: treino 30 dias / teste 15 dias) antes de qualquer experimento M1; redefinir SEL-1 em função de janelas por tempo, não por contagem; incluir WF/N/`family_m` no descritor (E1) e no `result_summary`.

#### N-13 — VWAP e OBV sem âncora: em M1 viram "VWAP de 2 anos"
- **Gravidade:** importante. **Fonte:** F1-NB-07.
- **Arquivo/função:** `indicators/volume.py:24-41`, `indicators/warmup.py:17-21`.
- **Evidência:** `vwap(df)` = `cumsum(typical*volume)/cumsum(volume)` sobre o DataFrame inteiro — sem reset diário, por sessão ou por janela. `obv` = soma acumulada desde a primeira linha. Em 1h/1d isso já é questionável; em M1 com 1M de linhas, o "VWAP" é uma média acumulada de 2 anos, sem significado intraday. `indicators/warmup.py:17-21` declara explicitamente que OBV/VWAP não entram na comprovação de warm-up ("são indicadores de nível, não de sinal") — ou seja, não há nenhuma garantia de convergência para eles em nenhuma granularidade.
- **Consequência:** qualquer estratégia binária que use VWAP/OBV em M1 usaria um nível arbitrário dependente da data de início da série — não reproduzível entre janelas e sem sentido operacional.
- **Solução recomendada:** VWAP ancorado (reset diário/por sessão, a definir para cripto 24/7) e OBV com janela ou reset; incluir ambos na comprovação de warm-up ou documentar a exclusão como limitação.

#### N-14 — Escala M1: ~1 milhão de contextos, dedup O(n) e verificação O(n) sem índices
- **Gravidade:** importante. **Fontes:** F1-NB-08, F3-NB-17 (mesmo problema).
- **Arquivo/função:** `learning/context.py:148-193`, `core/memory.py:1694-1795` (`verify_integrity`), `core/memory.py:188-461` (DDL).
- **Evidência:** `build_contexts` cria 1 contexto por linha após o warm-up; 2 anos de M1 = ~1.051.000 contextos (50× os 21.014 atuais; F4 estima ~1,2 milhão — ver DV-4). `build_contexts` itera com `iterrows()`; `record_contexts` faz `fetch_all("contexts")` + `pd.to_datetime()` por linha para dedup (PERF, já medido: 6,6 s para 19.750 contextos — linear, ~350 s para 1M por essa conta, antes de qualquer gravação). `verify_integrity` é O(n) sem índices; `fetch_all` é scan completo em toda chamada. Em M1, um ano de contextos ≈ 500 mil linhas e os trades binários acumulam-se em milhares por mês.
- **Consequência:** o ciclo de aprendizado, hoje em segundos, passa a minutos–horas por rodada M1; a memória append-only, desenhada para 21 mil linhas, não foi dimensionada para 1M.
- **Solução recomendada:** decidir a granularidade de contexto em M1 (nem todo minuto precisa virar contexto — amostragem? agregação? só pontos de decisão?), paginação/consulta por chave em vez de `fetch_all`, índices nas colunas de consulta, e benchmark de `record_contexts` + `verify_integrity` com 1M de linhas antes de aprovar M1.

#### N-15 — Qualidade em alta frequência: 1 minuto faltante já é gap; revisões de candle não existem; gaps invisíveis ao backtest
- **Gravidade:** importante. **Fontes:** F1-NB-09, F2-N-BIN-22 (duas facetas do mesmo problema).
- **Arquivo/função:** `data/history.py:100-174` (`validate_history`, `clean_history`, `detect_incomplete_candles`), `strategies/backtest.py:107-128` (`_validate`), `data/schemas.py:20-35` (`standardize`).
- **Evidência:** limiar de gap cripto = `1.5 × granularidade` = 90 s em M1 — qualquer minuto ausente é gap; `gaps` truncados a 10 no relatório (C-42). `clean_history` descarta volume `< 0`, mas não volume `== 0` (C-38). `detect_incomplete_candles` descarta só o último candle se ainda não fechou; a Coinbase inclui o candle em formação assim que há um trade — esse candle é revisado a cada minuto até fechar, e não há nenhuma detecção de revisão. `standardize` não verifica espaçamento regular: série com timestamps irregulares passa (só monotonicidade é checada). Reprodução (F2): remover as linhas 5–10 de uma série horária (buraco de 6 h, ordem preservada) → backtest aceita e roda 1 trade normalmente.
- **Consequência:** backtest M1 sobre dados com minutos faltantes/revisados mede sinais sobre candles que mudaram depois da decisão — vazamento silencioso de qualidade; uma expiração sem candle de referência não tem preço de liquidação — o sistema atual liquidaria no próximo candle existente, com instante errado, sem registrar nada.
- **Solução recomendada:** relatório de qualidade sem truncamento (ou com contagem por faixa), detecção de revisão por hash do candle, flag de completude por candle persistida, bloqueio (ou quarentena) de séries com gaps acima de limiar, validação da grade temporal (passo esperado por granularidade, tolerância declarada); candle ausente na expiração = aposta sem liquidação válida (categoria própria, excluída das métricas com registro).

#### N-16 — Não existe caminho de coleta M1 ponta a ponta
- **Gravidade:** importante. **Fonte:** F1-NB-10.
- **Arquivo/função:** `data/history.py:44-47` (`timeframe_name`), `scripts/collect_history.py:77-88`, `scripts/collect_history_4y.py`, `config/assets.py`.
- **Evidência:** `timeframe_name(60)` → `"60s"` (reproduzido) — não existe nome `"1m"` no código; grep por `1m`/`_1m`/`"M1"` em todo o código (exceto `.venv`) retorna zero ocorrências. `scripts/collect_history.py:main()` só coleta BTC 3600/86400 e ETH 86400; `fetch_coinbase_history` aceita `granularity` genérica, mas nenhum script, config ou teste a exercita com 60. `config/assets.py` lista ativos sem granularidade. Nenhum arquivo `*1m*` existe em `storage/history/`.
- **Consequência:** M1 hoje é "possível em teoria" (a função aceita o parâmetro) e inexistente na prática (nenhum caminho a usa, nenhum teste a cobre, nenhum nome a representa).
- **Solução recomendada:** nomear `1m` explicitamente (`timeframe_name`, `LabConfig`, `assets`), criar o caminho de coleta M1 com manifesto próprio, e teste de regressão da coleta M1 sintética.

#### N-17a — Warm-up e lookbacks em linhas mudam de unidade com o timeframe
- **Gravidade:** importante. **Fontes:** F1-NB-11 (parte), F2-N-BIN-12.
- **Arquivo/função:** `learning/lab.py:105-124` (`LabConfig.warm_up=250`, `min_warm_up=200`, em linhas); `indicators/warmup.py:39-56` (`required_warm_up`, `STRATEGY_MAX_LOOKBACK` em linhas); `strategies/walkforward.py` (warm-up de 250 linhas por janela).
- **Evidência:** 250 linhas = 250 dias (1d), 250 horas (1h, ~10 dias) ou 250 minutos (M1, ~4 h). EMA21 passa a ter 21 min de memória em M1 contra 21 h em 1h — a "mesma" estratégia muda de significado. `warmup_error` exige referência com `2 × warm_up` antes das avaliadas, e a comprovação de tolerância 1e-6 foi feita para 1h/1d, não para M1. Os três pisos (35 / 200 / 250, C-70) divergem e nenhum é definido em minutos.
- **Consequência:** warm-up, lookbacks e janelas não são comparáveis entre granularidades; reutilizar 250 em M1 sub-aquece indicadores de prazo maior e superestima a estabilidade do warm-up.
- **Solução recomendada:** especificar warm-up e lookbacks em tempo (ex.: "EMA21 = 21 min em M1") ou congelar warm-up por granularidade com comprovação própria (`warmup_error` por timeframe); nunca herdar 250/200 de 1h/1d para M1.

#### N-17b — Indicadores e regime (ctx-v1) nunca validados para M1
- **Gravidade:** importante. **Fontes:** F2-N-BIN-13, F3-NB-13, F1-NB-11 (parte).
- **Arquivo/função:** `indicators/compute.py` (EMA9/21, RSI14, MACD 12/26/9, `volume_ratio` SMA20 — todos em linhas); `learning/context.py:47-68` (`classify_regime`: ADX14 > 25 = tendência); `indicators/trend.py`; `core/contracts.py:331-346` (`MarketContext`).
- **Evidência:** ADX(14) em M1 usa 14 minutos de dados; o limiar 25 foi herdado do ctx-v1 (1h/1d) sem nenhuma validação para ruído de minuto. `volume_ratio` usa SMA20 = 20 minutos. Não existe estudo de persistência de regime em M1 no repo (o diagnóstico de regime existente é 1h/1d). ctx-v1 é só ADX(14): em M1, ADX(14) cobre 14 minutos — ruído intradia, não regime. `MarketContext` tem `adx14, realized_vol_20, volume_ratio, warm_up_rows, features_version` — sem tempo até a expiração, sem payout ofertado, sem hora do dia/sessão, sem spread corretora vs. referência, sem latência. O regime "tendencia/consolidacao" é por candle de entrada; a decisão binária precisa do contexto no instante da decisão, para o horizonte da expiração.
- **Consequência:** regime em M1 pode trocar a cada minuto (ruído), e as células de regime herdariam essa instabilidade; volume por minuto é esparso e ruidoso (Q1: 10 candles com volume zero já em 1h — em M1 o fenômeno é ordens maior); agregar aprendizados binários por ctx-v1 mistura horizontes e sessões; o seletor não consegue dizer "esta expiração funciona nesta sessão".
- **Solução recomendada:** estudo pré-registrado de persistência de regime e de sinal-ruído em M1 (só desenvolvimento); só então decidir se ctx-v1 sobrevive, se vira ctx-v2/ctx-bin-v1 (ex.: ADX de prazo maior, volatilidade realizada) ou se regime intraday usa outra granularidade; volume zero em M1 precisa de regra explícita (N-29); desenhar `ctx-bin-v1` como versão separada, sem tocar no ctx-v1 congelado.

#### N-18 — Fuso horário e alinhamento de expiração não existem
- **Gravidade:** importante. **Fonte:** F1-NB-12.
- **Arquivo/função:** `config/settings.py:19-20`, `strategies/backtest.py:138-230`, `core/contracts.py`.
- **Evidência:** `TIMEZONE = America/Rio_Branco` e `MARKET_TIMEZONE = America/Sao_Paulo` existem em `config/settings.py` e não são usados em nenhum código produtivo (só em `tests/test_structure.py:37-39`). Todos os timestamps são UTC. Não existe alinhamento a boundaries (ex.: expirações às :00/:15/:30/:45), nem relógio de referência, nem conversão para o fuso da corretora. A janela de operação 11h–17h (`WINDOW_START_HOUR`/`WINDOW_END_HOUR`) também não é usada produtivamente — só em teste.
- **Consequência:** uma expiração de 15 min "às 15:00" em UTC, no fuso do Acre e no fuso da corretora são três instantes diferentes; sem alinhamento, entrada e expiração caem em boundaries arbitrários e os resultados não são comparáveis entre execuções.
- **Solução recomendada:** definir relógio de referência (UTC), boundaries de expiração e fuso da corretora como parâmetros congelados antes de qualquer backtest binário.

#### N-19 — Execução no close seguinte custa 1 minuto: 6,7% da vida da opção
- **Gravidade:** importante. **Fonte:** F1-NB-13.
- **Arquivo/função:** `strategies/backtest.py:164-171` (`_run`).
- **Evidência:** o sinal da linha `i-1` executa no close da linha `i` (execução no candle seguinte, sem lookahead — correto para spot). Em M1, isso é 1 minuto de atraso embutido entre decisão e entrada; numa opção de 15 min, 1/15 = 6,7% da vida da opção se passa antes da entrada. O `TradeRecord` registra `entry_time` como o candle de execução, não o de decisão — não há como auditar a latência decisão→entrada.
- **Consequência:** o preço de entrada modelado não é o preço da decisão; em binárias, 1 minuto de movimento do BTC pode inverter o resultado da expiração.
- **Solução recomendada:** no modelo binário, registrar `decision_time` e `entry_time` separados e modelar a entrada no preço do instante de decisão (ou no open do candle seguinte, explicitamente), com a latência como parâmetro; cenário de sensibilidade com entrada em `t+1` obrigatório (F5 §2.6).

#### N-20 — PF e expectância são a mesma condição sob stake/payout fixos
- **Gravidade:** importante. **Fonte:** F3-NB-05.
- **Arquivo/função:** `learning/engine.py:153-162`, `learning/selector.py:189-287`.
- **Evidência (aritmética):** com stake fixo S e payout fixo r: ganhos = W·S·r, perdas = L·S → PF = (W/L)·r; expectância por trade (em stakes) = p·r − (1−p). Logo PF > 1 ⟺ expectância > 0 ⟺ p > 1/(1+r) — uma única condição, não duas. `_verdict` exige as duas como se fossem evidências independentes; os critérios 1 (expectância > 0 + IC > 0) e 2 (PF > 1,2) do seletor também colapsam: PF > 1,2 ⟺ p > 1,2/(1,2+r) — com r = 0,8, p > 60%.
- **Consequência:** o sistema conta duas vezes a mesma evidência e esconde o parâmetro que realmente decide (o payout): mudar o payout muda todos os cortes sem que nenhum critério mencione payout.
- **Solução recomendada:** para binárias, o critério primário deve ser a taxa de acerto vs. breakeven 1/(1+payout) com IC (Wilson/Clopper-Pearson) sobre p̂ — PF passa a métrica derivada descritiva, nunca critério independente; congelar a fórmula com o payout como parâmetro declarado.

#### N-21 — Não existe estimador de probabilidade calibrada em lugar nenhum
- **Gravidade:** importante. **Fonte:** F3-NB-07.
- **Arquivo/função:** `learning/*`, `core/contracts.py`, `reports/cycle.py`.
- **Evidência:** nenhum campo p̂ (probabilidade estimada) em nenhum contrato; nenhum cálculo de Brier score, log-loss, curva de calibração ou reliability em `learning/` ou `strategies/`; `Metrics.win_rate_ci` (Wilson) existe no contrato (`contracts.py:344`) e é mapeado em `adapters.py:64`, mas nenhum consumidor em `learning/`, `monitor.py` ou `reports/` o lê (grep: só `adapters.py` e `memory.py:983`). O novo objetivo exige "estimar probabilidades CALIBRADAS (default AGUARDAR)" — não existe limiar, parâmetro de limiar, nem teste de calibração.
- **Consequência:** o sistema não pode decidir CALL/PUT/AGUARDAR por probabilidade — só por expectância/PF pontuais, que são o que o B5 já provou serem afirmáveis sem evidência. Sem calibração medida, "p̂ = 0,62" é um número sem significado.
- **Solução recomendada:** desenhar o estimador de probabilidades com validação de calibração (Brier, reliability por decis, IC de p̂) como módulo novo (F5 componente 6), com o limiar de AGUARDAR como parâmetro congelado e aprovado — antes de qualquer decisão binária.

#### N-22 — `risk/` spot é inaplicável a binárias
- **Gravidade:** importante. **Fontes:** F3-NB-08, F2-N-BIN-24 (mesmo problema).
- **Arquivo/função:** `risk/limits.py`, `risk/sizing.py:14-35,31-48`, `risk/guards.py:24-80`, `risk/manager.py:34-47,134-145`.
- **Evidência:** `stop_loss_pct` (2%) e `take_profit_pct` (4%) pressupõem saída por preço — binária não tem saída, só liquidação na expiração; `position_size` divide o risco por `(entry_price − stop_price)` — sem stop, o denominador não existe (toda aposta seria tamanho zero por essa regra); `check_stop_take`/`should_exit` não têm significado; `max_daily_loss` 2% com stake de 1% do capital fecha o dia com 2 perdas; `max_open_positions = 3` ignora expirações sobrepostas (3 CALLs de 15 min abertas no mesmo minuto ≠ 3 posições spot); não existe Kelly, sizing por payout, limite por nº de stakes/dia, nem limite de exposição por expiração simultânea. Atenuante: `risk/` está isolado hoje (nenhum `import risk` em `core/` ou `learning/`) — o risco é de reuso ingênuo na migração, não de contaminação atual.
- **Consequência:** ativar `risk/` como está para binárias daria proteção ilusória (stops que nunca disparam, sizing sem denominador, dia fechado após 2 perdas) — e o módulo continua não aprovado e isolado, então nem a ativação existe como caminho.
- **Solução recomendada:** desenhar `risk` binário do zero (stake fixo por operação, perda máxima por dia em nº de stakes, exposição por expirações simultâneas, Kelly com payout como referência — não como regra automática —, circuito por drawdown em stakes), com ativação por escopo próprio (N-37); não adaptar `stop_loss_pct`/`take_profit_pct`; manter `risk/` spot isolado e rotulado como tal.

#### N-23 — `RiskManager` não persiste estado: restart esquece o circuito do dia
- **Gravidade:** importante. **Fonte:** F3-NB-09.
- **Arquivo/função:** `risk/manager.py:34-47`.
- **Evidência:** `RiskManager.__init__` guarda `daily_pnl`, `open_positions`, `exposure_value`, `_blocked_daily`, `_blocked_drawdown` só em atributos de instância; não existe `save`/`load`, nenhum parâmetro `memory`, nenhum append. `close_position`/`open_position` não registram nada em lugar nenhum — não há trilha de auditoria das decisões de risco. `reset_day(capital=nova_base)` aceita a perda e reinicia o pico — sem registro da decisão.
- **Consequência:** com operações binárias rápidas (M1/15 min), um restart do processo reabre um dia bloqueado por perda diária/drawdown sem deixar rastro; o circuito existe só enquanto o processo vive.
- **Solução recomendada:** persistir o estado do circuito (append-only, com hash) e registrar cada bloqueio/desbloqueio como evento auditável; `reset_day` com nova base deve exigir aprovação registrada (mesmo padrão de `library._check_approval`).

#### N-24 — Seletor "ficar_de_fora" não vira AGUARDAR sem mudar o contrato
- **Gravidade:** importante. **Fonte:** F3-NB-10.
- **Arquivo/função:** `learning/selector.py:289-410`, `core/contracts.py:402-415`.
- **Evidência:** `RecommendationRecord.action` é `"simular" | "recomendar" | "ficar_de_fora"` — não existe CALL/PUT/AGUARDAR. `recommend()` ordena aprovadas por `bootstrap_ci_low` (IC de expectância) e devolve no máximo uma estratégia por (símbolo, timeframe); `evidence_summary` é um `FrozenDict` livre (sem esquema: pode carregar qualquer coisa, sem validação); `risk_note` fala só de drawdown. Não há stake, expiração, payout, p̂ ou limiar no registro.
- **Consequência:** a decisão binária (CALL/PUT/AGUARDAR por expiração) não cabe no registro de recomendação — nem como ação, nem como evidência, nem como risco. Reutilizar `ficar_de_fora` como AGUARDAR sem mudar o contrato apagaria a distinção entre "sem evidência" e "probabilidade abaixo do limiar", que é exatamente a informação que o aprendizado precisa guardar.
- **Solução recomendada:** novo contrato de decisão binária (N-04a) com ação CALL/PUT/AGUARDAR, p̂, limiar, expiração, payout e motivo de AGUARDAR como campos obrigatórios; o seletor spot permanece intacto e separado.

#### N-25 — Monitor não detecta degradação de calibração
- **Gravidade:** importante. **Fonte:** F3-NB-11.
- **Arquivo/função:** `learning/monitor.py:133-211`, `core/contracts.py:605-619`.
- **Evidência:** `detect_degradation` usa só expectância, PF e drawdown pontuais. Para binárias, o sinal de degradação é a calibração (p̂ prevista vs. taxa de acerto realizada) e a deriva da win rate — nenhum dos dois é medido. Agravante: o limiar "PF < 1,0 → atenção" é payout-dependente (PF < 1 ⟺ p < 1/(1+r); com r = 0,8, p < 55,6%) sem que o payout apareça em nenhum lugar do monitor. `PerformanceSnapshot` não tem campos de probabilidade, win rate realizada por janela, nem Brier.
- **Consequência:** uma estratégia binária pode descalibrar (p̂ 0,65 com acerto real 0,50 — prejuízo certo) sem nenhum alerta, enquanto o monitor reporta "nenhuma degradação" porque PF e expectância ainda não cruzaram limiares pontuais.
- **Solução recomendada:** snapshot binário com p̂ média, taxa de acerto realizada, Brier e contagem por janela; alerta de degradação por descalibração (ex.: |p̂ − acerto| com IC) — desenho junto com N-21.

#### N-26 — Bootstrap mensal inadequado para M1/15 min; IC é sobre expectância, não sobre p̂
- **Gravidade:** importante. **Fontes:** F3-NB-12, F2-N-BIN-10 (mesmo problema, facetas complementares).
- **Arquivo/função:** `strategies/bootstrap.py:28-60`, `learning/adapters.py:194-219`, `learning/lab.py:383-390`.
- **Evidência:** `block_bootstrap_expectancy` reamostra meses de entrada (`MIN_MONTHS = 12`); em M1, um mês contém dezenas de milhares de trades intradia correlacionados — o bloco mensal preserva correlação intradia mas o IC resultante é sobre a média dos retornos, não sobre a taxa de acerto; não existe IC de p̂ (Wilson/Clopper-Pearson) em nenhum caminho, embora `win_rate_ci` exista no contrato e nunca seja lido (N-21). O portão `n_months` conta rótulos, não cobertura (C-29). Duas apostas CALL de 15 min iniciadas com 1 minuto de diferença compartilham 14/15 do caminho de preço — são quase a mesma aposta; o bootstrap por mês divide apostas na fronteira do mês (a aposta de 31/jan 23:58 e a de 01/fev 00:02 são dependentes e caem em blocos diferentes); o número efetivo de observações independentes é ~n/15 (duração da aposta em minutos), não n.
- **Consequência:** ICs estreitos demais (falsa precisão); o critério "ci_low > 0" passaria com muito menos evidência real do que aparenta. É o mecanismo pelo qual M1 fabricaria "vantagem".
- **Solução recomendada:** para binárias, IC de p̂ (Wilson) por janela de expiração + bootstrap por blocos na escala de dependência (sessão/dia ou blocos de 15 min, não mês de entrada), com justificativa pré-registrada; ou bootstrap por apostas não-sobrepostas (subamostra espaçada de 15 min) como análise de sensibilidade; reportar n efetivo (n/15) ao lado de n bruto; validar a cobertura do IC por simulação antes de usá-lo como critério. Ver divergência DV-6 (F5 recomenda manter blocos mensais).

#### N-27 — Pisos de amostra (30 trades, 12 meses) perdem o sentido em M1
- **Gravidade:** importante. **Fonte:** F2-N-BIN-11.
- **Arquivo/função:** `learning/selector.py:29-33` (`MIN_TRADES_GLOBAL=30`, `MIN_TRADES_REGIME=30`); `learning/engine.py:232-236` (piso de regime 5, global 0); `strategies/bootstrap.py:22` (`MIN_MONTHS=12`).
- **Evidência:** 30 apostas de 15 min cabem em 30 minutos de operação; 12 meses de M1 podem conter dezenas de milhares de apostas — mas com dependência de sobreposição (N-26), o poder real é muito menor que n sugere. O piso SAMP-1 recomendado (5) e o do seletor (30) foram calibrados para séries 1h/1d com n=2–379 em 2 anos; em M1, n=30 é ruído de uma manhã. Análise de poder (F2): detectar 58% vs 55,6% com poder 80% exige ~2.700 apostas independentes, não 30.
- **Consequência:** A1/A2 seriam satisfeitos trivialmente no primeiro dia, e a aprovação herdaria aparência de amostra adequada sem poder estatístico real. O problema SAMP-1 se inverte: não é falta de n, é excesso de n correlacionado.
- **Solução recomendada:** pisos binários em apostas independentes (ex.: nº de janelas de 15 min não-sobrepostas ou nº de dias distintos com apostas) e em cobertura temporal efetiva (E9: densidade por mês, não só rótulos); análise de poder U06 refeita para Bernoulli; ver DV-9 (piso SAMP-1).

#### N-28 — Sinais de fronteira perdidos; janelas liquidam apostas antes da expiração
- **Gravidade:** importante. **Fonte:** F2-N-BIN-14.
- **Arquivo/função:** `strategies/backtest.py:158-160,207-230,262-300` (`evaluate_strategy`: in/out-sample com `warm_up=0`, cada parte zerada); `strategies/walkforward.py:60-75`.
- **Evidência:** sinal da linha i executa em i+1 — sinal da última linha do slice nunca executa; reprodução: BUY só na última linha → 0 trades; `evaluate_strategy` com SELL na última linha do in-sample (linha 20, corte 21): in-sample registra 1 trade por liquidação forçada, out-sample 0 — o SELL foi perdido e substituído por liquidação no preço errado. Gap por linhas removidas (buraco de 6 h, ordem preservada) é aceito sem nenhum aviso.
- **Consequência:** (a) toda aposta cuja expiração cai além do fim da janela é liquidada no último close — preço e instante errados, payoff fabricado; (b) apostas na fronteira entre janelas WF são truncadas sistematicamente; (c) em M1, com janelas curtas, a fração de apostas truncadas é muito maior que em 1h/1d.
- **Solução recomendada:** janelas binárias devem excluir apostas cuja expiração ultrapasse o fim da janela (ou estender a janela só para liquidação, sem gerar novos sinais); registrar apostas truncadas como categoria própria, nunca como liquidadas; validar regularidade da grade temporal.

#### N-29 — Custos modelados como fee+slippage sobre preço não existem em binárias
- **Gravidade:** importante. **Fonte:** F2-N-BIN-15.
- **Arquivo/função:** `strategies/backtest.py:60-70` (`_validate_costs`: `fee_pct` por lado, `slippage_bps` por execução sobre o preço); `learning/lab.py:105-124` (`LabConfig` com custo único); `risk/sizing.py`, `risk/guards.py`.
- **Evidência:** não existe campo de payout, spread referência/corretora, rejeição ou latência em nenhum contrato. O custo de uma aposta binária é o payout (e a divergência de cotação), não uma taxa sobre o preço de execução — o modelo fee+slippage mede a coisa errada.
- **Consequência:** A6 (custos ×1,5) e A12 (números líquidos) não têm análogo: "×1,5 de custo" em binárias seria payout reduzido (ex.: 80% → 53%?) ou spread maior — sem definição, qualquer sensibilidade é arbitrária; COST-1 continua sem solução no novo objetivo.
- **Solução recomendada:** custo binário = payout efetivo por aposta (registrado por aposta, não assumido global); sensibilidade = reavaliar com payout −10/−20 p.p. (ou com o pior payout observado); latência e divergência como parâmetros de estresse separados.

#### N-30 — IC de Wilson da taxa de acerto existe, mas nunca chega ao seletor
- **Gravidade:** importante. **Fonte:** F2-N-BIN-16.
- **Arquivo/função:** `strategies/metrics.py:128-143` (`win_rate_ci` — Wilson), `:297` (`compute_metrics` o calcula); `learning/adapters.py:64` (mapeia para `Metrics`); `learning/selector.py:139-179` (`evidence_table` — não inclui `win_rate_ci` nem `win_rate_pvalue`).
- **Evidência:** o campo existe no contrato `Metrics` e é calculado em toda avaliação, mas a tabela de evidências só carrega `win_rate` pontual — o seletor nunca o lê. O análogo correto do critério de aprovação binário (IC da taxa de acerto vs breakeven) exigiria exatamente esse campo.
- **Consequência:** o único IC diretamente relevante para binárias é calculado e descartado no caminho decisório; quem for implementar o critério binário terá que reabrir a tabela de evidências (e o contrato, com I14).
- **Solução recomendada:** expor `win_rate_ci` (e o breakeven por payout) na tabela de evidências; no caminho binário, o critério central passa a ser `win_rate_ci_low > 1/(1+payout)`; manter o Wilson (não o Wald) pela cobertura em amostras pequenas.

#### N-31 — Escalabilidade: bootstrap e R1 explodem com n de M1
- **Gravidade:** importante. **Fonte:** F2-N-BIN-17.
- **Arquivo/função:** `strategies/bootstrap.py:55-75` (loop Python puro: `n_resamples × n_trades`, com `statistics.mean` por reamostragem); `strategies/r1.py` + `learning/adapters.py:194-205`.
- **Evidência (medição sintética, `/tmp/proposta_binarias/bench_boot.py`):** bootstrap com 5.000 trades × 100 resamples = 0,34 s → 10.000 resamples ≈ 34 s por avaliação; extrapolação linear: 50.000 trades (plausível em meses de M1) ≈ 340 s por avaliação, antes de R1 e WF. O R1 com N=100.000 (recomendado) multiplica o custo por 100 sobre o N=1.000 atual, com `n_trades` também dezenas de vezes maior.
- **Consequência:** uma rodada com 15 combinações em M1 levaria horas só de bootstrap/R1, e o custo cresce com o banco (PERF já diagnosticado para contextos). Sem vetorização ou amostragem, a validação binária é impraticável no ritmo mensal da Fase 4.
- **Solução recomendada:** bootstrap vetorizado (numpy) ou por contagens mensais (a média de Bernoulli por mês basta para o IC da taxa de acerto — não é preciso reamostrar trade a trade); R1 binário por simulação de taxa de acerto (binomial) em vez de re-simulação de preços; medir antes de congelar N.

#### N-32 — SELL ignora volume; MACD ignora volume por completo
- **Gravidade:** importante. **Fonte:** F2-N-BIN-18.
- **Arquivo/função:** `strategies/trend_rsi.py:24-31`, `strategies/macd.py:17-29`, `strategies/trend_rsi_breakout.py`, `indicators/validation.py:62-69`.
- **Evidência:** TrendRSI: BUY exige `volume_ratio >= 0,5`; SELL é só `ema9 < ema21`, sem volume. MACD: nenhuma condição de volume. Q1 (C-38): 10 candles reais com volume 0 entram no backtest; SELL opera sobre eles. `indicators/validation.py` emite warning em `df.attrs` que nada lê.
- **Consequência:** em M1, minutos sem negociação são frequentes; um SELL (ou um sinal CALL/PUT derivado dele) sobre candle sem volume é um sinal sobre preço sem mercado — e a expiração pode cair num minuto sem cotação válida.
- **Solução recomendada:** regra explícita de volume para saída e liquidação (não só entrada); volume zero = candle inválido para sinal e para liquidação, com registro de qualidade; decidir se minutos sem volume contam como "sem aposta" ou como aposta perdida (pré-registro, não improviso).

#### N-33 — Motor e evolução citam R1/IC que nunca avaliam; no binário herdarão a taxa de acerto errada
- **Gravidade:** importante. **Fonte:** F2-N-BIN-20.
- **Arquivo/função:** `learning/engine.py:30-36` (`APPROVAL_CRITERIA`), `:153-162` (`_verdict`); `learning/evolution.py:35-48` (`_CRITERIA_R1`, `_CRITERIA_EXPECTANCY` — texto, sem avaliação).
- **Evidência:** nenhum dos dois módulos lê R1, bootstrap ou taxa de acerto para decidir (B5/FAM-1). No binário, `_verdict` continuaria a afirmar vantagem por "expectância > 0 e PF > 1" — números de preço que nem existirão — enquanto a taxa de acerto real (o que importa) não seria consultada.
- **Consequência:** o motor binário herdaria o mecanismo do B5 com outro nome, afirmando vantagem sem olhar a quantidade que decide.
- **Solução recomendada:** `_verdict` binário deve receber (taxa de acerto, IC de Wilson, breakeven, R1 binário) e nada afirmar sem eles; critérios citados em texto devem ser verificados em código ou removidos do texto.

#### N-34 — Evolução por substring de título não sobrevive a binárias
- **Gravidade:** importante. **Fonte:** F3-NB-15.
- **Arquivo/função:** `learning/evolution.py:74-104`.
- **Evidência:** `_extract_scope` (l. 74-90) procura "consolida"/"tendência" no título; `_build_statement` (l. 93-104) copia o statement do aprendizado para dentro da proposta. Para binárias, o escopo relevante é (regime × expiração × payout) — nenhum existe no título (N-10). A evolução nunca verifica n da célula (EVO-2, C-12) — em binárias, a célula que importa é (regime × expiração), e o n por célula nunca é checado.
- **Consequência:** propostas binárias herdariam afirmações sem fundamento e sem amostra verificada, com escopo errado — repetindo o mecanismo do B5 numa camada nova.
- **Solução recomendada:** a evolução binária deve ler campos estruturados (não substring de título), exigir n mínimo por célula (regime × expiração) e IC de p̂ próprio da célula (U04 generalizado) antes de propor.

#### N-35 — Governança sem escopo para binárias/corretora
- **Gravidade:** importante. **Fonte:** F3-NB-16.
- **Arquivo/função:** `core/governance.py:36-51` (`SCOPES`).
- **Evidência:** os 8 escopos são `fase, mudanca_estado_estrategia, nova_versao, mudanca_estado_hipotese, experimento, abertura_holdout, ativacao_risco, operacao_real`. Não existe escopo para: mudar payout/limiar de decisão, integrar corretora, alterar regra de liquidação, ou autorizar decisão binária. `operacao_real` é genérico e não implementado ("fora do núcleo; não implementado", l. 51). A camada futura de integração com corretoras (exigida pelo novo objetivo como isolada) não tem ponto de governança.
- **Consequência:** quando a integração com corretoras chegar, não haverá escopo que a autorize ou limite — ou tudo passará por `operacao_real` genérico (amplo demais), ou por nenhum escopo (sem controle).
- **Solução recomendada:** desenhar a taxonomia de escopos binários (ex.: `integracao_corretora`, `mudanca_limiar_binario`, `mudanca_payout_referencia`) com Kauã/Atlas, antes da camada de integração; manter `operacao_real` proibido por default.

#### N-36 — Simulação e testes não cobrem o mundo binário
- **Gravidade:** importante. **Fonte:** F3-NB-18.
- **Arquivo/função:** `learning/simulation.py:39-214`, `tests/test_learning_simulation.py:53-70`, `tests/test_exp0_bootstrap.py`, `tests/test_learning_selector.py`.
- **Evidência:** `run_cycle` recebe jobs com `df + signal_fn` spot (BUY/SELL), sem expiração/payout/stake no esquema do job; `_resultado_existente` (l. 189-214) exige exatamente 1 experimento por hipótese — variantes por expiração quebram a invariante. Os testes: série sintética com drift positivo e ruído ("sempre há sinal"), n=500, modo `backtest` (WF nunca exercitado); nenhum teste de calibração de probabilidades, de M1 real, de payout variável, de divergência corretora vs. referência, ou de liquidação por expiração.
- **Consequência:** a suíte 580/580 (não re-verificada nesta missão) pode passar integralmente com um sistema binário que erra a calibração, a liquidação e a expiração — os testes não veem o mundo binário.
- **Solução recomendada:** plano de testes binários antes da implementação: fixtures M1 realistas (sem drift forçado), oráculo de liquidação por expiração, teste de calibração (Brier), teste de payout variável, teste de divergência de cotações; e teste de regressão WF por timeframe (E16).

### 2.2.3 Menores novos (9)

#### N-37 — Métricas de equity (Sharpe/Calmar/CAGR/time-in-market/B&H) não têm sentido binário
- **Gravidade:** menor. **Fonte:** F2-N-BIN-19.
- **Arquivo/função:** `strategies/metrics.py` (`sharpe_ratio`, `sortino_ratio`, `calmar_ratio`, `cagr`, `time_in_market`, `diluted_buy_and_hold`, `period_returns`); `strategies/backtest.py` (equity marcada a mercado + liquidação final).
- **Evidência:** `time_in_market` = linhas com posição aberta / linhas avaliadas; `diluted_buy_and_hold` = ∏(1 + return_gross) nos períodos investidos. Numa aposta binária não há "posição aberta" entre entrada e expiração no sentido spot, nem buy-and-hold de referência (segurar o ativo ≠ apostar). O drawdown máximo da equity all-in (N-05) é artefato do tamanho da aposta, não do edge.
- **Consequência:** `compute_metrics` calcula e registra essas métricas para qualquer resultado — um relatório binário herdaria números sem sentido ao lado dos números certos.
- **Solução recomendada:** métricas binárias próprias (taxa de acerto + IC de Wilson, EV por aposta, PF binário, drawdown em stakes, nº de apostas simultâneas); manter as métricas spot fora do caminho binário.

#### N-38 — Enum de sinais não tem CALL/PUT/AGUARDAR
- **Gravidade:** menor. **Fonte:** F2-N-BIN-21.
- **Arquivo/função:** `strategies/base.py:9-13` — `Signal = BUY/SELL/WAIT` apenas.
- **Evidência:** `WAIT` é ambíguo entre "sem sinal", "aguardar próxima expiração" e "ficar de fora por risco" — três decisões diferentes com o mesmo código. Não há como distinguir "não apostar neste minuto" de "não apostar nesta expiração".
- **Consequência:** confusão semântica no motor binário; um `Signal.BUY` num contexto sem compra é um bug esperando acontecer.
- **Solução recomendada:** no módulo binário, enum próprio (`CALL/PUT/AGUARDAR`, com motivo de abstenção registrado); não reutilizar BUY/SELL.

#### N-39 — Séries 1d no novo objetivo: para que servem?
- **Gravidade:** menor (resposta, não defeito de código). **Fonte:** F2-N-BIN-23.
- **Arquivo/função:** `learning/context.py` (contexto por `(symbol, timeframe)` — nunca cruza timeframes); `learning/adapters.py:30-47`; `storage/history/` (só 1h/1d).
- **Evidência:** não existe caminho de código em que o contexto 1d alimente uma decisão M1/1h. O regime é calculado na mesma granularidade da aposta. 1d não serve para validar expiração de 15 min (não gera sinais, não liquida, não entra no R1/bootstrap da aposta).
- **Consequência:** sem um uso desenhado, manter 1d no pipeline binário é custo sem benefício — e cada série 1d mantida aumenta m (FAM-1) sem contribuir para a decisão.
- **Solução recomendada:** decidir explicitamente o papel de 1d no desenho do novo ORION: (a) filtro de regime de prazo maior — só se houver caminho explícito de contexto multi-timeframe (hoje inexistente, a criar com pré-registro); (b) calibração de volatilidade diária para dimensionar stake; (c) universo de comparação de longo prazo. Sem um desses usos, 1d fica fora do universo binário.

#### N-40 — `standardize` não valida espaçamento regular nem completude
- **Gravidade:** menor. **Fonte:** F1-NB-14.
- **Arquivo/função:** `data/schemas.py:20-35`, `indicators/validation.py:22-77`.
- **Evidência:** `standardize` ordena e deduplica por timestamp, mas não verifica se os timestamps são espaçados regularmente pela granularidade; `validate` checa monotonicidade e duplicatas, mas OHLC inconsistente e volume NaN são só warnings (não erros) — e warnings vão para `df.attrs`, que ninguém lê. Em M1, uma série com minutos faltantes passa na validação como se fosse contínua.
- **Consequência:** série M1 com buracos passa na validação como contínua; ver N-15 para o impacto no backtest.
- **Solução recomendada:** validação de espaçamento por granularidade (com tolerância declarada) e promoção de inconsistência OHLC/volume NaN a erro ou a flag persistida.

#### N-41 — Chunk Coinbase sem asserção de contagem nem margem no limite de 300
- **Gravidade:** menor. **Fonte:** F1-NB-15.
- **Arquivo/função:** `data/history.py:52-73`, `data/coinbase.py:49-57`.
- **Evidência:** `fetch_coinbase_history` usa chunk de exatamente `300 × granularidade`; `fetch_ohlcv` faz `.tail(limit)` sem verificar quantas linhas vieram. Se a API devolver menos (janela rejeitada, buraco), o `concat` silenciosamente produz série incompleta — que `validate_history` detectaria como gap, mas sem apontar a causa.
- **Consequência:** série incompleta sem diagnóstico de causa; a coleta M1 longa (3.504 chunks) multiplica a chance do evento.
- **Solução recomendada:** asserção de contagem por chunk + log da causa quando menor que o esperado.

#### N-42 — Config sem validação; janela 11h–17h sem uso
- **Gravidade:** menor. **Fonte:** F1-NB-16.
- **Arquivo/função:** `config/settings.py:16-24`.
- **Evidência:** `CACHE_TTL_SECONDS = int(os.getenv(...))` — valor inválido quebra a importação; sem validação de faixa. `WINDOW_START_HOUR=11`/`WINDOW_END_HOUR=17` (janela do Analisador BTC) não são usados em nenhum código produtivo. Não existe nenhuma chave de config para expiração, payout, granularidade M1 ou corretora.
- **Consequência:** config inválida quebra a importação sem mensagem útil; janela 11h–17h é referência do Analisador BTC spot, não regra binária (o mercado cripto é 24/7).
- **Solução recomendada:** validação de config na importação (ou no startup) e chaves binárias explícitas quando o desenho existir — não antes; sessões relevantes para M1 a definir por ativo.

#### N-43 — Docstring do `core/__init__.py` desatualizada
- **Gravidade:** menor. **Fonte:** F1-NB-17.
- **Arquivo/função:** `core/__init__.py:1-13`.
- **Evidência:** afirma que os módulos do desenho "são Fases 3+ e não existem ainda" e que "`risk` NÃO é integrado (D6)" — mas `learning/` (Fase 3) existe há semanas e `risk/` existe (isolado, não aprovado).
- **Consequência:** doc drift que confunde quem lê a arquitetura.
- **Solução recomendada:** atualizar o docstring na próxima revisão documental.

#### N-44 — `_choose_evaluation` favorece a variante de menor expiração
- **Gravidade:** menor. **Fonte:** F3-NB-19.
- **Arquivo/função:** `learning/engine.py:165-173`.
- **Evidência:** a avaliação de referência é a de maior `n_trades`. Em binárias, a variante de menor expiração acumula mais trades por construção — o aprendizado "global" seria sistematicamente o da expiração mais curta, sem que ninguém tenha decidido isso.
- **Consequência:** viés silencioso na escolha da avaliação de referência; números globais passam a descrever a variante mais frequente, não a mais representativa.
- **Solução recomendada:** a escolha da avaliação de referência deve ser por (expiração, payout) explícitos, nunca por maior n.

#### N-45 — `_resultado_existente` assume 1 experimento por hipótese
- **Gravidade:** menor. **Fonte:** F3-NB-20.
- **Arquivo/função:** `learning/simulation.py:189-214`.
- **Evidência:** levanta `RuntimeError` se `len(exps) != 1` para a hipótese. Com variantes por expiração (N-10), uma hipótese pode ter legitimamente vários experimentos — a invariante quebra na primeira variante.
- **Consequência:** `run_cycle` falha na reexecução de rodadas binárias com variantes.
- **Solução recomendada:** reescrever a invariante para (hipótese × expiração × payout) quando o desenho binário existir.

**Contagem §2.2:** 47 únicos — 11 bloqueadores (N-01–N-10; N-04 desdobrado em N-04a/N-04b), 27 importantes (N-11–N-36), 9 menores (N-37–N-45). Bruto: 61 itens relatados (17 + 24 + 20); deduplicação economizou 14 (9 fusões: N-01, N-04, N-12, N-14, N-15, N-17, N-09, N-26, N-22 — ver Apêndice A).

**Ordem sugerida de destrave (F1, só para orientar o desenho, não é implementação):** decidir o escopo (só cripto M1? — N-03) → desenhar o modelo binário (N-04a/N-04b, N-18, N-19) → destravar o lab para M1 (N-01, N-12, N-16) → viabilizar a coleta M1 com resume (N-02) → só então falar de indicadores em M1 (N-13, N-17b) e escala (N-14, N-15).

## 2.3 Itens refutados (registrados como refutados, não como problemas)

| ID | Afirmação anterior | Refutação (evidência) | Consequência | Fontes |
|---|---|---|---|---|
| REF-A (F2 R-01) | E3 (arredondamento da SEL-1 opção B) como defeito de código | A opção B não existe em código — `learning/selector.py:230-233` ainda é `wf_windows == 6`. Não há `ceil`, `floor` nem fração em `check_criteria`. O problema real é anterior: a decisão 6 não foi implementada | Reclassificado como decisão não implementada (bloqueador de implementação, não de arredondamento). Resolver E3 junto com a implementação da opção B. E3 permanece em §2.1 (C-23) nesta forma corrigida | F2 |
| REF-B (F1/F2 R-02/F3 item 31) | E11: "o N do R1 não fica registrado na avaliação" / "a tabela de evidências não sabe qual N gerou cada avaliação" | `evaluations` tem a coluna `r1_n_sims INTEGER NOT NULL` (`core/memory.py:364`) e `EvaluationRecord` carrega `r1_n_sims` e `r1_seed` (`learning/lab.py:429-430`); as 15 avaliações trazem `r1_n_sims=1000`. O que falta é expor `r1_n_sims` na tabela de evidências e verificá-lo no seletor | O núcleo de E11 (mistura de Ns sem gate) permanece confirmado; só a formulação estava errada — o correto é "registrado, mas invisível ao seletor". E11 permanece em §2.1 (C-31) nesta forma corrigida. Ver §13 DV-1 | F1, F2, F3 |
| REF-C (F2 R-03) | Hipótese própria levantada durante a verificação: off-by-one de warm-up no backtest (sinal da linha `warm_up` perdido) | Reprodução: `warm_up=5`, BUY na linha 5 → trade com `entry_idx=6` (sinal executado no fechamento da linha 6). Não há perda: a condição `i > warm_up` refere-se à linha de execução. O sinal da linha `warm_up − 1` é que é descartado — correto, pois pertence ao aquecimento | Sem defeito. (A perda real de sinal de fronteira está em outro lugar: N-28) | F2 |
| REF-D (F3 REF-1) | Explicação original de E-B5-01: a confiança `media` do seq 4 viria do `or 0` em `engine.py:220` | `learning/engine.py:208-223` `_global_confidence`: para n ≥ 30 sem segmento de validação, o retorno é `media` por default (l. 223); o `or 0` só mascara o `None` do bootstrap ausente — e com `ci_low` negativo (−0,0059, truthy) é inócuo. A correção já constava em B2 §2, E-B5-01, e é confirmada aqui no código | Nenhuma mudança de veredicto; a errata E-B5-01 deve manter o texto revisado, não o original | F3 |
| REF-E (F3 REF-2) | M4: "`manifest.json` == `docs/memory_checkpoints.json` (10.918 b)" — manifesto duplicado | Nenhum `manifest.json` foi encontrado no repositório; os dois arquivos existentes — `docs/memory_checkpoints.json` (sha256 `91b2d120…`) e o espelho `~/.orion-anchors/memory_checkpoints.json` (sha256 `1686131d…`) — têm hashes diferentes e 27 entradas no manifesto. Não são duplicados idênticos; o espelho está adiante do manifesto (o caso "recuperável" que VERIF-OK trata como `ok` — C-72) | O item M4 como escrito deve ser reescrito (divergência manifesto/espelho, não duplicação); a ausência de `publication_commit` em ambos continua valendo | F3 |

## 2.4 Contagem final da §2

| Categoria | Nº |
|---|---|
| Conhecidos confirmados (§2.1) | 80 (11 bloqueadores, 49 importantes, 20 menores) |
| Novos para binárias (§2.2) | 47 (11 bloqueadores, 27 importantes, 9 menores) |
| **Total de problemas únicos** | **127** (22 bloqueadores, 76 importantes, 29 menores) |
| Refutados (§2.3, não contam como problemas) | 5 |
| Não re-verificados nesta missão (F3 §5: PROV, DEP, M6/D8, G-LUFFY — herdados do diagnóstico, sem evidência nova) | 4 (PROV e DEP já estão em §2.1 como C-43 e C-59, confirmados por F1; M6/D8 e G-LUFFY permanecem herdados sem re-verificação) |

---

# 3. Componentes reaproveitáveis (classificação completa da Etapa 2)

Fonte: F4. Método do classificador: leitura direta do código, não da documentação; não preservar por inércia; não descartar o útil só porque o mercado-alvo mudou; não inventar capacidades.

## 3.1 Tabela completa — REAPROVEITAR 19 / ADAPTAR 36 / REESCREVER 5 / DESCARTAR 15 (total 75)

### (a) Sistema de aprendizado — `learning/`

| # | Item | Decisão | Custo | Dependências | Risco principal |
|---|---|---|---|---|---|
| A1 | `learning/context.py` (ctx-v1, regime ADX) | ADAPTAR | médio | Depende de `indicators/` e `core/memory.py`; dele dependem `engine.py`, `selector.py`, `simulation.py` | Regime M1 mal calibrado vira variável inútil ou que parece prever e não prevê; escala: ~60× o volume atual, dedup já custa 6,6 s/rodada (N-14) |
| A2 | `learning/lab.py` (laboratório, `run_experiment`) | ADAPTAR | grande | Depende de `core/`, `strategies/`, `indicators/`; dele dependem `simulation.py`, `engine.py`, `selector.py` | Erro metodológico aqui contamina tudo (avaliações → aprendizados → hipóteses → recomendações); mudança sem testes de regressão pode quebrar a reprodutibilidade do histórico spot |
| A3 | `learning/engine.py` (motor, `learn`, `_verdict`) | ADAPTAR | grande | Depende de `core/memory.py` e `learning/adapters.py`; dele dependem `evolution.py`, `simulation.py`, seletor | Reaproveitar sem corrigir o B5 é importar uma fábrica de falsas evidências que passaria a decidir CALL/PUT; risco de falsa evidência silenciosa |
| A4 | `learning/selector.py` (seletor) | ADAPTAR | grande | Depende de `core/memory.py`, `core/library.py`, `learning/adapters.py`; dele depende a decisão final | Critério mal reescrito transforma evidência fraca em recomendação; bugs de critério sobrevivem mais tempo aqui (SEL-1 passou em 580 testes porque a fixture fixava o valor bugado) |
| A5 | `learning/monitor.py` (snapshots, degradação) | ADAPTAR | médio | Depende de `core/memory.py` e `reports/cycle.py`; consumido por `simulation.py` | Monitor cego a evidência (I14) = degradação real sem alarme; em M1 a degradação pode custar muitas operações antes de ser notada |
| A6 | `learning/evolution.py` (propostas Nível 2) | ADAPTAR | médio | Depende de `core/memory.py` e `learning/engine.py`; alimenta `lab.py` | Evolução sem portão de evidência é a segunda metade do defeito B5; defeito latente (nunca rodou na carga real) |
| A7 | `learning/simulation.py` (`run_cycle`) | ADAPTAR | médio | Depende de quase todo o `learning/` + `reports/`; ponto de entrada operacional | Sem gatilho incremental, o ciclo M1 é inviável por custo; sem testes, uma mudança quebra silenciosamente a rodada inteira |
| A8 | `learning/adapters.py` (ponte lab↔estatística) | ADAPTAR | médio | Depende de `strategies/` e `core/contracts.py`; usado por `lab.py` e `engine.py` | Adaptador é onde a semântica spot vaza para o lab — um `_simulated_trade_return` não convertido invalida o R1 binário inteiro sem nenhum erro visível |

### (b) Banco de dados e memória — `core/`

| # | Item | Decisão | Custo | Dependências | Risco principal |
|---|---|---|---|---|---|
| B1 | `core/contracts.py` — mecanismo (JSON canônico, `FrozenDict`, congelamento) | REAPROVEITAR | trivial | Usado por `core/memory.py` e todo o `learning/` | Dois defeitos conhecidos no mecanismo — N1 (`-0.0`) e N2 (`timedelta64`); correções pequenas, não motivo para reescrever |
| B2 | `core/contracts.py` — contratos C1–C10 (dataclasses) | ADAPTAR | médio | Depende do mecanismo B1; dele dependem `core/memory.py` e todo o `learning/` | Criar o contrato binário errado (campo faltando, ex. preço da corretora) significa re-migrar depois — e migração em banco append-only é sempre aditiva e custosa; decidir o que registrar antes da primeira carga M1 |
| B3 | `core/memory.py` (esquema, cadeia de hashes, checkpoints, backup/restore) | REAPROVEITAR | pequeno | Base de tudo | Risco de escala (volume M1 degrada `fetch_all` + `verify_integrity`); mitigar com índices e paginação, não com reescrita |
| B4 | `core/governance.py` (escopos, aprovações, `open_holdout`, guards) | REAPROVEITAR | trivial | Depende de `core/memory.py`; usada por `core/library.py` e (futuramente) pelo lab | Governança não aplicada é governança decorativa; o risco está em adaptar o lab sem ligar os guards |
| B5 | `core/library.py` (versões e estados de estratégia) | REAPROVEITAR | trivial | Depende de `core/memory.py` + `governance.py`; usada por `lab.py` e `selector.py` | Nenhum relevante — módulo pequeno e testado |
| B6 | Conteúdo histórico do banco (21.923 linhas spot) | REAPROVEITAR | trivial | Dado, não código; depende apenas de `core/memory.py` para continuar legível | Risco de uso indevido — tratar o histórico spot como evidência binária, ou "corrigir" os registros em vez de registrar erratas append-only |

### (c) Motor estatístico — `strategies/` (núcleo)

| # | Item | Decisão | Custo | Dependências | Risco principal |
|---|---|---|---|---|---|
| C1 | `strategies/r1.py` (entradas aleatórias, p-valor) | ADAPTAR | médio | Puro; usado por `adapters.py` e `lab.py` | R1 com payoff errado é pior que sem R1 — dá um p-valor com aparência de rigor sobre um benchmark que não é o benchmark certo |
| C2 | `strategies/bootstrap.py` (bootstrap em blocos) | ADAPTAR | médio | Puro; usado por `adapters.py` e `lab.py` | Aplicar o portão de 12 meses literalmente a M1 atrasa qualquer avaliação binária em 11 meses sem necessidade; relaxá-lo sem critério reintroduz o colapso do IC |
| C3 | `strategies/metrics.py` (métricas) | ADAPTAR | médio | Puro; usado por `lab.py`, `walkforward.py`, `adapters.py`, `engine.py` | Métrica com nulo errado (binomial 50%) é a forma mais silenciosa de afirmar vantagem inexistente em binárias |
| C4 | `strategies/walkforward.py` (walk-forward) | ADAPTAR | pequeno | Depende de `backtest.py` (precisa do motor binário) e `metrics.py`; usado por `lab.py` | WF com tamanhos errados para M1 produz janelas sem sentido; o critério do seletor precisa acompanhar (SEL-1/E3) |
| C5 | `strategies/backtest.py` (motor spot long-only) | REESCREVER | grande | Depende de `strategies/base.py` e `indicators/`; dele dependem `lab.py`, `walkforward.py`, `metrics.py` | Um vazamento, um erro de alinhamento expiração/candle, ou a confusão preço de referência vs preço da corretora invalidam todos os resultados binários sem deixar rastro visível |
| C6 | `strategies/holdout.py` (segmentos com warm-up) | REAPROVEITAR | trivial | Puro (pandas); usado por scripts e (futuramente) pelo lab | Nenhum no módulo; o risco é o bypass nos chamadores (H1), tratado em E4 |

### (d) Processamento de dados e indicadores — `data/` + `indicators/`

| # | Item | Decisão | Custo | Dependências | Risco principal |
|---|---|---|---|---|---|
| D1 | `data/collector.py` | ADAPTAR | médio | Depende de `data/yahoo.py`, `data/brapi.py`, `data/cache.py` | Troca silenciosa de timeframe em M1 é catastrófica — uma série 1h rotulada como M1 gera "expirações" de 15 horas; o teste atual não cobre Q2 |
| D2 | `data/coinbase.py` | ADAPTAR | pequeno | Depende de `data/http.py` e `data/schemas.py` | Rate limit / timeout em coleta longa; gaps em M1 precisam ser detectados, não interpolados silenciosamente |
| D3 | `data/yahoo.py` | DESCARTAR | trivial | Era usado por `collector.py` e `history.py` | Risco seria usá-lo para M1 e validar uma estratégia sobre 30 dias (ou 7 — ver DV-12) achando que são 2 anos |
| D4 | `data/brapi.py` | DESCARTAR | trivial | B3-only | Nenhum no descarte; manter arquivado, fora do caminho binário |
| D5 | `data/stooq.py` | DESCARTAR | trivial | Só o próprio teste o importa | Nenhum; manter ou remover é higiene |
| D6 | `data/history.py` (coleta, validação, gaps, manifestos) | ADAPTAR | médio | Depende de `data/coinbase.py`, `data/brapi.py`, `data/yahoo.py` | Dado M1 ruim (gaps, volume zero, candle em formação) vira "edge" falso — em 15 min de expiração, um candle errado decide o trade |
| D7 | `data/schemas.py` (padronização OHLCV) | REAPROVEITAR | trivial | Usado por todas as fontes | Nenhum (`empty_df` é código morto — remover quando se tocar no arquivo) |
| D8 | `data/storage.py` (CSV raw) | ADAPTAR | pequeno | Depende de `config/settings.py` | Colisão silenciosa entre timeframes — o mesmo padrão de defeito de Q2, em disco (`BTC_latest.csv` serviria para 1h e 1m) |
| D9 | `data/cache.py` | REAPROVEITAR | trivial | — | Chave sem timeframe = cache de 1h servido como M1; risco de uso, não do módulo |
| D10 | `data/http.py` (GET com retry) | REAPROVEITAR | trivial | — | Em coleta M1 longa, avaliar se o retry precisa de jitter — detalhe |
| D11 | `data/errors.py` | REAPROVEITAR | trivial | — | Em M1, `RateLimited` passa a ser erro esperado (não excepcional) na coleta longa |
| D12 | `indicators/trend.py` (EMA, MACD, ADX) | REAPROVEITAR | trivial | — | A parametrização para M1 é decisão de estratégia, não de código; ADX em M1 é ruidoso (problema do descritor, A1) |
| D13 | `indicators/momentum.py` (RSI) | REAPROVEITAR | trivial | — | Mesma ressalva de parametrização que D12 |
| D14 | `indicators/volume.py` (volume, OBV, VWAP) | ADAPTAR | pequeno | Usado por `indicators/compute.py` e `learning/context.py` | VWAP acumulado em M1 vira uma constante lenta que parece um nível de preço significativo e não é (N-13) |
| D15 | `indicators/validation.py` | ADAPTAR | pequeno | Usado por `indicators/compute.py` e `strategies/` | Validação decorativa em M1 = dado ruim entrando no motor binário sem registro (nada lê os warnings) |
| D16 | `indicators/warmup.py` | REAPROVEITAR | trivial | — | Em M1, o warm-up em linhas cresce (centenas de linhas, não 250 — verificar na parametrização do lab) |
| D17 | `indicators/compute.py` (`compute_all`) | ADAPTAR | pequeno | Depende de todos os `indicators/`; usado por `lab.py` | Recalcular `compute_all` por experimento fica 60× mais caro em M1 — cache por hash da série (U12) vira pré-requisito |

### (e) Estrutura experimental

| # | Item | Decisão | Custo | Dependências | Risco principal |
|---|---|---|---|---|---|
| E1 | Pré-registro (`register_hypothesis`, `HypothesisRecord`, estados) | REAPROVEITAR | trivial | `core/memory.py`, `core/contracts.py` | Operacional (pular o pré-registro "só dessa vez") |
| E2 | Identidade de experimento (`_descriptor`, `experiment_identity`) | ADAPTAR | médio | Dentro de `lab.py`; afeta `simulation.py` e `selector.py` | Estender o descritor sem registrar o N por avaliação (E11) troca um bloqueio visível por uma contaminação silenciosa |
| E3 | Segmentos desenvolvimento/validação/holdout (taxonomia) | REAPROVEITAR | trivial | — | Nenhum; muda o conteúdo (séries M1), não a taxonomia |
| E4 | Governança de acesso ao holdout (`open_holdout` + caminhos de carga) | ADAPTAR | médio | `core/governance.py`, `strategies/holdout.py`, scripts, testes | Holdout com bypass não é holdout; em M1, o volume de dados torna o bypass ainda mais fácil de cometer sem perceber |

### (f) Estratégias existentes

| # | Item | Decisão | Custo | Dependências | Risco principal |
|---|---|---|---|---|---|
| F1 | `strategies/trend_rsi.py` (TrendRSI v1) | ADAPTAR | médio | Depende de `indicators/` e `base.py`; avaliada por `lab.py` | Tratar "a estratégia existe" como "a estratégia funciona" — não funciona (no spot, sem evidência); em M1 é hipótese nova |
| F2 | `strategies/macd.py` (MACD v1) | ADAPTAR | médio | Idênticas a F1 | Idênticos a F1; as 2 hipóteses motoras nascem dela — e nascem de um IC negativo (B5b) |
| F3 | `strategies/trend_rsi_breakout.py` (V2 Breakout) | DESCARTAR | trivial | — | Nenhum — a única perda seria apagar o registro, o que não se propõe (o arquivo permanece como histórico) |
| F4 | `strategies/base.py` (`Signal`, `require_indicators`) | ADAPTAR | pequeno | Usado por todas as estratégias e pelo motor binário | Manter o enum spot no motor binário é convite a confusão semântica (BUY num contexto sem compra) |

### (g) `risk/`

| # | Item | Decisão | Custo | Dependências | Risco principal |
|---|---|---|---|---|---|
| G1 | `risk/limits.py` (`RiskLimits`) | REESCREVER | médio | Hoje isolado; o risk binário dependerá dos contratos binários (B2) e do motor binário (C5) | Traduzir stop-loss para binárias "por analogia" é inventar um produto que não existe na corretora |
| G2 | `risk/sizing.py` (tamanho de posição em ações) | REESCREVER | médio | Idem | Kelly sem edge calibrado é roleta com fórmula — o dimensionamento precisa esperar a calibração existir |
| G3 | `risk/guards.py` (stop/take por preço, exposição, drawdown) | REESCREVER | médio | Idem | Idem |
| G4 | `risk/manager.py` (`RiskManager`) | REESCREVER | médio | Idem | Estado não persistido (N-23) — o risk reescrito já nasce com persistência |

### (h) `dashboard/` e `reports/`

| # | Item | Decisão | Custo | Dependências | Risco principal |
|---|---|---|---|---|---|
| H1 | `dashboard/` | DESCARTAR | trivial | — | Nenhum — só `__init__.py` com uma linha; o novo painel será construído do zero quando houver o que mostrar |
| H2 | `reports/cycle.py` | ADAPTAR | pequeno | Usado por `monitor.py` e `simulation.py` | Relatório que não mostra calibração esconde o número mais importante do sistema binário |

### (i) `scripts/` e testes

| # | Item | Decisão | Custo | Dependências | Risco principal |
|---|---|---|---|---|---|
| I1 | `scripts/collect_history.py` | ADAPTAR | pequeno | — | Parâmetros (símbolos, granularidade, período) mudam; estrutura reaproveita |
| I2 | `scripts/collect_history_4y.py` | ADAPTAR | médio | Governança (E4) | Reutilizar sem corrigir o acesso perpetua o bypass no novo sistema |
| I3 | `scripts/primeira_carga_fase3.py` | DESCARTAR | trivial | — | Perigoso: escreve no banco real; preservar arquivado, nunca executar no novo sistema |
| I4 | `scripts/reevaluate.py` | DESCARTAR | trivial | — | Lógica de veredicto duplicada (DUP); a reavaliação binária será feita pelo lab novo |
| I5 | `scripts/reevaluate_lab.py` | DESCARTAR | trivial | — | Guarda o override WF 250/125 e o binomial ×14; os parâmetros precisam ser congelados no lab, não preservados no script |
| I6 | `scripts/run_exp2.py` | DESCARTAR | trivial | — | EXP-2 encerrada; usa R1 bruto como critério |
| I7 | `scripts/diagnose_macd_1h.py` | DESCARTAR | trivial | — | Diagnóstico spot concluído |
| I8 | `scripts/diagnose_regime.py` | DESCARTAR | trivial | — | Diagnóstico de regime spot concluído; o estudo U10 para binárias será script novo, pré-registrado |
| I9 | `scripts/legacy_check.py` | DESCARTAR | trivial | — | O novo sistema não tem modo legacy binário; a ideia de um check de reprodutibilidade deve ser recriada para o motor binário |
| I10 | `scripts/seed_library.py` | ADAPTAR | pequeno | — | Padrão reaproveita para registrar as estratégias binárias (quando existirem) |
| I11 | `scripts/risk_demo.py` | DESCARTAR | trivial | — | Será substituído por um demo do risk binário quando o risk binário existir |
| I12 | `scripts/verificar_ancora.py` | REAPROVEITAR | trivial | — | O documento que o descreve está desatualizado (D2 — ver J8) |
| I13 | `scripts/walkforward_report.py` | ADAPTAR | pequeno | — | As métricas exibidas precisam ser as binárias |
| I14 | `tests/` (suíte, 56 arquivos, 580 testes declarados) | ADAPTAR | grande | Cobre todo o resto | Adaptar os testes "por cima" dos bugs (como E14 mostra que já aconteceu) produz uma suíte verde sobre um sistema errado; cada correção precisa chegar acompanhada do teste que a distingue |

### (j) Documentação

| # | Item | Decisão | Custo | Dependências | Risco principal |
|---|---|---|---|---|---|
| J1 | `docs/DIAGNOSTICO_ATUALIZACAO_ORION.md` | REAPROVEITAR | trivial | — | Registro histórico — não se edita diagnóstico |
| J2 | `docs/REVISAO_INTEGRADA_ETAPA3.md` | REAPROVEITAR | trivial | — | Os números (N, m, alfa) foram calibrados para o universo spot; para binárias, o método reaproveita e os números precisam ser recalibrados |
| J3 | `docs/PLANO_ATUALIZACAO_ORION.md` | ADAPTAR | médio | — | A fase A e parte da fase B continuam necessárias e na mesma ordem; as fases C–F precisam ser reescritas para o novo objetivo |
| J4 | `docs/ARQUITETURA_NUCLEO_INTELIGENCIA.md` | ADAPTAR | médio | — | Os mercados, os critérios de estratégia boa e as fases mudam; a integração por adaptadores e os 3 níveis de autonomia continuam |
| J5 | `docs/FASE3_PROPOSTA_TECNICA.md` | ADAPTAR | médio | — | Não é reescrito — é complementado por uma proposta técnica binária que o referencia |
| J6 | `docs/FASE4_ARQUITETURA_TECNICA.md` | DESCARTAR | trivial | — | Gate morto do Luffy, base inexistente, critérios com erros conhecidos; preservar como registro histórico, fora do caminho do novo projeto |
| J7 | `docs/RESUMO_TECNICO.md` | DESCARTAR | trivial | — | Já estava obsoleto no spot; arquivar |
| J8 | `docs/PROVA_ANCORA_EXTERNA.md` | ADAPTAR | pequeno | — | Atualizar os checkpoints e hashes antes que um terceiro siga o procedimento e falhe na comparação |
| J9 | Relatórios históricos (Fase 3, EXP-0/EXP-2, auditorias Loide/Luffy, reavaliações) | REAPROVEITAR | trivial | — | Servem para entender por que cada decisão foi tomada; não servem como especificação do novo sistema |

### (k) Configuração

| # | Item | Decisão | Custo | Dependências | Risco principal |
|---|---|---|---|---|---|
| K1 | `config/settings.py` + `config/assets.py` | ADAPTAR | pequeno | Usado por `data/` e scripts | Universo sem protocolo é a porta de entrada do cherry-picking; `CACHE_TTL_SECONDS` de 15 min (igual à expiração principal — coincidência a revisar) |

**Contagem §3.1:** 19 REAPROVEITAR + 36 ADAPTAR + 5 REESCREVER + 15 DESCARTAR = 75. REESCREVER: C5 (backtest) + G1–G4 (`risk/`). "Grande": A2, A3, A4, C5, I14 (5 itens).

## 3.2 Os 10 componentes novos (fora da contagem — não existem hoje)

1. **Motor binário** (`strategies/binary_engine.py` ou equivalente) — execução com expiração fixa, payoff `+payout/−1`, preço de referência na expiração, sem lookahead (C5).
2. **Módulo de payout/breakeven** — `p* = 1/(1+payout)` por ativo/horário, sensibilidade do veredicto ao payout (análogo binário de COST-1/A6), registro do payout vigente em cada decisão.
3. **Módulo de calibração** — probabilidade prevista vs frequência realizada (Brier score, diagrama de confiabilidade, calibração por regime); sem ele, "probabilidade 65%" é um número sem significado.
4. **Contratos e tabelas binários** (B2) — `BinaryTradeRecord` (expiração, direção, stake, payout, preço de referência vs preço da corretora, probabilidade), `BinaryMetrics`, decisão CALL/PUT/AGUARDAR.
5. **Camada de corretoras — isolada e futura** — nenhuma linha agora; quando existir, atrás de interface própria, sem tocar no núcleo.
6. **Livro-razão da família** (FAM-1/U17) — registro de crescimento de `m` e recorrigição de p-valores; hoje `family_m` é campo solto por chamada.
7. **Coleta M1** — pipeline Coinbase granularidade 60 (D2) + portões de qualidade (D6) + manifestos com timeframe (D8).
8. **Contexto ctx-v2 / ctx-bin-v1** — descritor de regime e características para M1 (A1), pré-registrado antes de qualquer uso.
9. **Critérios binários do seletor** — reescrita de `check_criteria` (A4) e do `APPROVAL_CRITERIA` do motor (A3), com reprovação disjuntiva (SEL-2) e bootstrap por regime (U04/SEL-MIX).
10. **Decisor CALL/PUT/AGUARDAR** — camada que transforma evidência + probabilidade calibrada + payout em decisão, com AGUARDAR como default; hoje o seletor só emite `simular/recomendar/ficar_de_fora` sem direção nem probabilidade.

## 3.3 As 7 armadilhas (não fazer)

1. **Não rodar o ciclo de aprendizado binário sobre o motor spot** — seria medir "vantagem" de um produto que não existe.
2. **Não tratar o histórico spot como evidência binária** — 779 trades 1h/1d não dizem nada sobre M1; os 14 aprendizados "com evidência" são falsos (B5).
3. **Não adaptar o B5 "depois"** — o motor, o seletor e a evolução só podem ser ligados em binárias após a correção do veredicto; a ordem é correção → adaptação binária, nunca o inverso.
4. **Não registrar contexto por candle em M1** sem a correção de desempenho (PERF/U12) e sem decidir o que é ponto de decisão — o volume é 60× e o dedup atual já custa 6,6 s por rodada.
5. **Não usar Yahoo/Brapi para M1** — 30 dias (ou 7 — ver DV-12) de 1m e B3 não são base de validação; a fonte M1 é a Coinbase (D2).
6. **Não estender a identidade do experimento sem registrar o N por avaliação** (E1+E11) — trocar o bloqueio visível pela contaminação silenciosa.
7. **Não abrir o holdout pelo caminho de carga** (H1/E4) — o fechamento precisa ser real antes da primeira coleta M1 longa.

## 3.4 Itens "a confirmar com a auditoria" (F4 §6) — resolução nesta missão

| # | Item a confirmar | Resolução |
|---|---|---|
| R-1 | Estado da suíte de testes (números herdados do diagnóstico: 571/580 numa cópia sem `storage/`) | **Parcialmente respondido.** F2 cita 571/580 do diagnóstico, sem re-executar; F3 não re-executou a suíte (regra: 2 testes leem o holdout). Contagem declarada: 580 testes; medição conhecida: 571/580 numa cópia sem `storage/`, 9 erros por dados reais ausentes. A classificação I14 (ADAPTAR, grande) mantém-se; o dimensionamento exato do trabalho de testes depende de uma execução controlada — pendente (ver DV-10). |
| R-2 | Coleta M1 real na Coinbase: volume prático, rate limits, tempo de ~1 milhão de candles | **Respondido no desenho; teste prático pendente.** F1-NB-02 quantificou: 3.504 requisições para 2 anos, chunk de 300, piso de ~12 min só de sleeps, sem resume — o gargalo é operacional, não de disponibilidade. Rate limit real por IP e tempo total de coleta seguem a medir na fase B0 (F5 estima ~10 req/s público, a verificar no uso real). |
| R-3 | Novos defeitos de integridade em `core/memory.py` / `core/contracts.py` além de N1/N2 | **Respondido: nenhum encontrado.** F1 §3 e F3 §6 verificaram o mecanismo e a cadeia (íntegra); N1 e N2 foram reproduzidos pelos dois auditores e são os únicos defeitos de hash/serialização confirmados. B1/B3 (REAPROVEITAR) mantêm-se. |
| R-4 | Os 14 aprendizados B5 e a recomputação dos 15 R1 (N=10.000/100.000, todos corrigidos = 1,0, nenhum veredito muda) | **Respondido: inventário confirmado.** F2 e F3 confirmam 14/14 aprendizados "com evidência", todos com R1 p bruto > 0,05, 9/15 avaliações com `bootstrap_json` NULL, 6 com IC (todos `ci_low` negativo). A classificação A3/A4/A6 (ADAPTAR com correção obrigatória do B5) mantém-se. |
| R-5 | Destino dos testes que leem o holdout e do script de freeze (E12) | **Permanece pendente.** Nenhum auditor decidiu; a decisão é de Kauã/Atlas (decisão H1, opção A, já tomada pelo Atlas — mas o destino dos testes não foi decidido). Caminho provável: fixtures sintéticas. E4 mantém-se ADAPTAR, médio. |
| R-6 | Payout real da corretora (variável por ativo/horário) e divergência referência/corretora | **Permanece pendente (por construção).** Não há dado de corretora no repositório e a camada é futura; as classificações C5, A4 e os itens 2–3 de §3.2 assumem que o payout será observável e registrável quando a camada existir. Se o payout não for observável, o motor binário precisa de um modelo de payout explícito (hipótese, não dado). |
| R-7 | Custo real do ciclo em volume M1 (PERF) | **Parcialmente respondido (estimativa sintética, não medição M1 real).** F2-N-BIN-17 mediu bootstrap sintético: 5.000 trades × 100 resamples = 0,34 s → 10.000 resamples ≈ 34 s por avaliação; 50.000 trades ≈ 340 s por avaliação (extrapolação linear). O custo com ~1 milhão de contextos M1 não foi medido. A classificação A1/A7 (ADAPTAR, médio) assume que U12 + contexto só em ponto de decisão resolvem; se não resolverem, o custo sobe para grande — a medir na fase B0. |

---

# 4. Arquitetura proposta do novo ORION (13 componentes)

Fonte: F5 §3. Convenção: **Reaproveitar** = módulo existente usado por adaptador, sem mudar seu interior; **Adaptar** = módulo existente com extensão aditiva; **Novo** = módulo a criar no pacote `binary/`. Nenhum componente novo importa `risk/` spot nem `strategies/backtest.py`. O novo ORION é um centro de **opções binárias High/Low** (CALL = preço de liquidação acima do strike; PUT = abaixo; empate = regra pré-registrada, recomendação: reembolso).

| # | Componente | Tipo | Entradas | Saídas | Reuso / adaptação / novo |
|---|---|---|---|---|---|
| 1 | **Coletor de dados de múltiplos ativos** (`binary/collector.py`) | Novo | Lista de ativos + granularidades por fonte (config `binary/assets.py`, pré-registrada) | Lotes M1 imutáveis (Parquet mensal + manifesto JSON com `batch_id`, `sha256`, fonte, intervalo, contagens), em `storage/binary/<fonte>/<ATIVO>_M1/` | Novo; reaproveita `data/http.py`, `data/schemas.py`, padrão de `data/collector.py` |
| 2 | **Motor de candles e normalização** (`binary/candles.py`) | Novo | Lotes brutos por fonte | Série canônica M1 por ativo: `timestamp (UTC tz-aware)`, `open/high/low/close`, `volume`, `fonte`, `batch_id` (+ M5/M15/1h agregadas a partir de M1) | Novo; reaproveita `data/schemas.py:standardize`; normaliza `-0.0 → 0.0` (N1) e rejeita `timedelta64` (N2) antes do hash |
| 3 | **Análise de tendências, volatilidade e regimes** (`binary/regime.py`) | Adaptar | Série M1 canônica + M5/M15/1h agregadas | Contexto por minuto: regime, volatilidade, tendência (ctx-bin-v1) | Adapta o padrão de `learning/context.py`; **não copia** ctx-v1 (ADX 14 em 1h/1d com limiar 25); ctx-bin-v1 é especificação própria, congelada separadamente, com estudo pré-registrado de poder preditivo antes de virar critério |
| 4 | **Extração de características e reconhecimento de padrões** (`binary/features.py`) | Novo | Candles canônicos + contexto | Vetor de features por minuto, com `feature_version` congelada (`feat-bin-v1`) | Novo; features só com dados ≤ t (teste de lookahead obrigatório); cache por hash da série + versão (U12) |
| 5 | **Motor de estratégias e hipóteses** (`binary/strategies.py`) | Novo | Features + contexto | Hipótese de direção por minuto: `CALL` / `PUT` / `SEM_SINAL`, com `strategy_name`, `version`, `rule_text`, `parameters` congelados e `signal_fn` por hash | Novo; reaproveita o padrão de `strategies/base.py:Signal`, não as estratégias spot; TrendRSI/MACD spot não são reusadas como estratégias binárias — qualquer adaptação é nova estratégia, nova versão, novo pré-registro, nova família |
| 6 | **Estimador de probabilidades calibradas** (`binary/calibration.py`) | Novo | Features + rótulos (desfecho binário 0/1 por trade histórico, com payout e empate registrados) | `p_calibrada ∈ (0,1)` por decisão + diagnóstico de calibração (Brier, reliability, slope/intercept) | Novo; regressão logística com Platt scaling ou isotonic regression, validação cruzada temporal; se o Brier fora da amostra não supera a climatologia, o estimador não alimenta decisão |
| 7 | **Motor de decisão CALL/PUT/AGUARDAR** (`binary/decision.py`) | Novo | Sinal da estratégia (5) + `p_calibrada` e seu IC (6) + payout observado + divergência + latência + estado de risco (8) + contexto | Uma decisão: `CALL` \| `PUT` \| `AGUARDAR(motivo)` — registrada em `binary_decisions` com todos os insumos | Novo; regra: `IC_inf(p) > p*(payout_observado) + margem` e demais condições (§4.1); checagem de aprovação obrigatória no caminho de decisão |
| 8 | **Motor de risco** (`binary/risk.py`) | Novo | Capital (banca de simulação), histórico de decisões/trades, limites congelados | Autorização (sim/não + motivo) e stake por operação | Novo; `risk/` spot não é reusado (§7.5 do desenho); stake fixo fracionário (recomendação inicial: 1% da banca) ou Kelly fracionário com teto; martingale proibido por desenho |
| 9 | **Simulador específico para opções binárias** (`binary/simulator.py`) | Novo | Série M1 canônica, sinais com timestamp, expiração, payout (observado ou cenário), tie rule, regra de liquidação, latência (cenário) | Trades binários (entrada, strike, expiração, `P_liq`, desfecho, retorno em stakes, payout aplicado, divergência aplicada, motivo de AGUARDAR) + curva de banca em stakes | Novo; `strategies/backtest.py` não é reusado; entrada no fechamento de `t`, liquidação em `t+expiração`, sem saída antecipada, sem stop/take |
| 10 | **Sistema de validação estatística** (`binary/validation.py`) | Adaptar | Trades binários + metadados do experimento | Veredito com IC, R1 corrigido, walk-forward, Brier/calibração, sensibilidade (custos/latência/divergência/payout) | Adapta `strategies/r1.py`, `strategies/bootstrap.py`, `strategies/metrics.py` (`win_rate_ci`/`binomial_pvalue`/`bonferroni_adjust`/`holm_adjust`) por adaptador; bootstrap por célula com IC próprio (SEL-MIX proibido aqui); livro-razão binário separado do spot |
| 11 | **Memória de operações, erros e aprendizados** (tabelas `binary_*` no mesmo banco) | Adaptar | Decisões, trades, avaliações, erros, aprendizados, hipóteses | Trilha append-only com cadeia de hashes, consultável e auditável | Reaproveita `core/memory.py`; tabelas novas com prefixo `binary_`; correção = novo registro com marcador `errata_de:<id>` em `evidence_refs_json` (o esquema `learnings` não tem coluna `correction_of`); nenhuma tabela existente sofre ALTER TABLE |
| 12 | **Monitoramento e relatórios** (`binary/monitor.py`) | Adaptar | Decisões, trades, qualidade de dados, divergência, latência, saúde do coletor | Boletins (dados, descritivo, estatístico), alertas com limiares declarados, painel mínimo (JSON/texto primeiro) | Adapta o padrão de `learning/monitor.py` e `reports/cycle.py`; detectar degradação com IC (MON-2: alerta sobre expectância pontual sem significância é proibido); monitorar taxa de AGUARDAR por motivo, divergência p50/p95, latência p50/p95, cobertura M1 |
| 13 | **Camada futura de integração com corretoras** (`binary/broker/`) | Isolada (desenho apenas) | — (só desenho: contrato da interface, tipos de dados, registro de divergência, gate de ativação) | Nada executável nesta etapa | Isolada; uma única interface (`BrokerAdapter`) com 4 operações: `observar_payout`, `observar_preco`, `enviar_ordem` (stub que recusa), `observar_resultado` (stub que recusa); nenhum outro módulo importa nada de `broker/`; `enviar_ordem` não existe como código executável — nem como stub "desligado"; o stub é recusa explícita (`NotImplementedError`, "integração com corretora não autorizada") |

## 4.1 Regra de decisão (componente 7, detalhada — F5 §2.4)

Operar (CALL/PUT) exige **todas** as condições: (1) `p_calibrada` estimada pelo estimador (6); (2) limite inferior do IC de `p` (bootstrap por mês de entrada, IC 90%) **estritamente maior** que `p*` do payout observado **mais uma margem de segurança** `margem` (valor inicial recomendado: 2 pontos percentuais — ex.: payout 80% → operar só se `IC_inf(p) > 57,6%`; a margem é parâmetro congelado, não ajustado por trade); (3) payout observado registrado no momento da decisão (se o payout cair entre a decisão e a entrada, a decisão é reavaliada ou vira AGUARDAR). Usar a estimativa pontual em vez do limite inferior é **proibido** (é o erro B5 com outro nome).

**Vocabulário fechado de motivos de AGUARDAR:** `sem_sinal`, `ic_insuficiente`, `payout_fora_da_faixa`, `payout_nao_observado`, `divergencia_acima_do_limiar`, `latencia_acima_da_janela`, `risco_bloqueado` (submotivos: `perda_diaria_maxima`, `perdas_consecutivas`, `stake_maximo`), `estimador_nao_calibrado`, `fora_do_horario`, `regime_sem_evidencia`, `dados_insuficientes`, `serie_em_quarentena`.

## 4.2 As 10 regras fundamentais (F5 §2 — resumo; o texto normativo é o do desenho)

1. **Errata B5 antes de qualquer reuso do motor** — os 14 aprendizados falsos precisam da errata append-only antes de qualquer reuso do motor, do seletor ou da evolução, inclusive no projeto binário; o motor binário nasce com a correção incorporada (vocabulário fechado de 3 veredictos, sem `or 0`, sem PF `None` = vantagem); as 2 hipóteses motoras ficam marcadas como "premissa retirada".
2. **M1 como uma das granularidades iniciais** — M1 é granularidade de decisão e de construção de features; M5/M15/1h são granularidades de contexto, não de decisão; indicadores herdados precisam de reparametrização pré-registrada para M1.
3. **Expiração de 15 min como hipótese inicial PRINCIPAL (não verdade)** — 5 e 10 min são comparações pré-registradas, não variações livres; cada expiração é uma hipótese separada que consome família; liquidação por relógio (entrada no fechamento de `t`, liquidação no fechamento de `t+15`).
4. **Payout variável** — observado por operação, nunca assumido como constante; decisão usa o payout observado no momento da decisão; fórmula e tabela em §9.1 (verificação em Apêndice B).
5. **Dois preços, sempre** — preço de referência (mercado) ≠ preço da corretora (feed próprio/OTC, sem histórico público verificável); divergência registrada, nunca fundida num "preço" único; simulador com dois modos (referência e divergência).
6. **Latência, divergência, regras de liquidação e qualidade dos dados** — janela de entrada pré-registrada (recomendação inicial: confirmação em até 5 s; decisão expirada vira AGUARDAR `entrada_perdida_latencia`); divergência persistente > limiar (recomendação inicial: 20 bps) congela a série em quarentena; liquidação por função pré-registrada com tie rule (recomendado: reembolso, a verificar por corretora); portão de qualidade V1–V9 adaptado a M1.
7. **Evitar vazamento, overfitting e validações contaminadas** — sem lookahead (teste G0 refeito para o simulador binário); sem otimização sobre o resultado; separação desenvolvimento/validação/holdout; sem contaminação por seleção; calibração fora da amostra.
8. **Nenhuma alteração de estratégia de produção sem validação** — alterar parâmetro, regra, limiar, expiração, tie rule ou versão do estimador cria nova versão (`vX.Y.Z`), com pré-registro, validação completa e aprovação humana vinculada (uso único).
9. **Saber quando NÃO operar — default AGUARDAR** — em todos os níveis, com motivo registrado; o monitor mede a taxa de AGUARDAR por motivo; AGUARDAR não é fracasso — é o comportamento correto sob incerteza.
10. **Nenhuma vantagem estatística presumida** — hipótese nula sempre "sem vantagem" (`EV ≤ 0`); estimador comparado contra climatologia, R1 e `p = p*`; binomial com `p0 = 0,5` proibido como critério em binárias; relatórios nunca usam "vantagem", "lucrativo" ou "validado" sem citar IC, R1 corrigido, N e período.

---

# 5. Diagrama do fluxo completo de funcionamento (texto/ASCII)

Fonte: F5 §4. O ciclo de aprendizado (herdado do núcleo, adaptado): observar (M1) → analisar (regime/features) → simular (decisão + simulador, nunca operação real) → avaliar (validação) → guardar (memória) → aprender (hipóteses Nível 2) → validar (laboratório) → evoluir (nova versão com aprovação). O ciclo é mensal para validação estatística (meses de entrada são a unidade do bootstrap) e contínuo para coleta/decisão simulada.

```
  FONTES DE MERCADO (referência)                     CORRETORA (futuro, isolada)
  ┌──────────────┐  ┌──────────────┐                ┌────────────────────┐
  │ Coinbase M1  │  │ Dukascopy M1 │                │ feed / payout      │
  │ BTC, ETH     │  │ EUR/USD etc. │                │ (só via camada 13)│
  └──────┬───────┘  └──────┬───────┘                └─────────┬──────────┘
         │ polling / carga │                                  │ observa
         ▼                 ▼                                  ▼
  ┌─────────────────────────────────┐                ┌────────────────────┐
  │ (1) COLETOR  binary/collector   │                │ (13) BROKER ADAPTER│
  │ lotes imutáveis + manifesto     │                │ payout_obs, P_broker│
  └──────────────┬──────────────────┘                └─────────┬──────────┘
                 │ V1–V9 (rejeita/quarentena/aceita)           │ registro
                 ▼                                              ▼
  ┌─────────────────────────────────┐                ┌────────────────────┐
  │ (2) CANDLES binary/candles      │◄───────────────│ DIVERGÊNCIA d =    │
  │ série canônica M1 + M5/M15/1h   │   compara      │ P_broker − P_ref   │
  └──────────────┬──────────────────┘                └────────────────────┘
                 │
                 ▼
  ┌─────────────────────────────────┐
  │ (3) REGIME + (4) FEATURES       │
  │ ctx-bin-v1, feat-bin-v1         │
  └──────────────┬──────────────────┘
                 │
                 ▼
  ┌─────────────────────────────────┐      ┌──────────────────────┐
  │ (5) ESTRATÉGIAS  binary/        │─────►│ (6) ESTIMADOR        │
  │ CALL / PUT / SEM_SINAL          │ sinal│ p_calibrada + IC     │
  └──────────────┬──────────────────┘      └──────────┬───────────┘
                 │                                      │
                 ▼                                      ▼
  ┌──────────────────────────────────────────────────────────────┐
  │ (7) DECISÃO  binary/decision                                  │
  │ IC_inf(p) > 1/(1+payout_obs) + margem ?                       │
  │ + divergência/latência/risco/horário ok ?                     │
  │ ──► CALL / PUT / AGUARDAR(motivo)                             │
  └──────────────┬───────────────────────────────┬───────────────┘
                 │ decisão registrada            │ AGUARDAR
                 ▼                               ▼
  ┌──────────────────────────┐      ┌──────────────────────────┐
  │ (8) RISCO binary/risk    │      │ (11) MEMÓRIA             │
  │ stake + limites diários  │      │ binary_decisions (todas) │
  └──────────────┬───────────┘      └──────────────────────────┘
                 │ autoriza + stake
                 ▼
  ┌─────────────────────────────────┐
  │ (9) SIMULADOR binary/simulator  │
  │ liquidação t+exp, tie rule,     │
  │ payout obs, modo-divergência    │
  └──────────────┬──────────────────┘
                 │ trades binários (0/1, +q/−1)
                 ▼
  ┌─────────────────────────────────┐
  │ (10) VALIDAÇÃO binary/validation│
  │ bootstrap/R1/WF/Brier/calibração│
  │ + livro-razão da família        │
  └──────────────┬──────────────────┘
                 │
        ┌────────┴────────┐
        ▼                 ▼
  ┌──────────────┐  ┌──────────────┐
  │ (11) MEMÓRIA │  │ (12) MONITOR │
  │ append-only  │  │ boletins +   │
  │ + aprendizados│  │ alertas c/ IC│
  └──────┬───────┘  └──────────────┘
         │ aprendizados com IC
         ▼
  ┌─────────────────────────────────┐
  │ MOTOR DE APRENDIZADO (Nível 2)  │
  │ propõe hipóteses (nunca decide) │
  └─────────────────────────────────┘
         │ proposta ──► aprovação humana ──► (5) nova versão

  CAMINHO PROIBIDO (não existe seta): decisão ──► corretora.
  A única seta para a corretora sai da camada (13), que hoje recusa.
```

---

# 6. Estrutura de pastas sugerida

Fonte: F5 §8. `binary/` é o pacote novo; `core/`, `learning/`, `strategies/`, `risk/` ficam intocados (reuso por adaptador).

```
orion/
├── binary/                      # NOVO pacote — todo o sistema binário; não importa risk/ nem backtest spot
│   ├── __init__.py
│   ├── collector.py             # (1) coleta M1 multi-ativo, lotes + manifestos
│   ├── candles.py               # (2) normalização, dedup, agregação M5/M15/1h a partir de M1
│   ├── regime.py                # (3) ctx-bin-v1
│   ├── features.py              # (4) feat-bin-v1
│   ├── strategies.py            # (5) hipóteses direcionais + registro na biblioteca
│   ├── calibration.py           # (6) estimador de p calibrada + diagnósticos
│   ├── decision.py              # (7) CALL/PUT/AGUARDAR + motivos (checagem de aprovação obrigatória)
│   ├── risk.py                  # (8) stake, limites diários, circuito (sem martingale)
│   ├── simulator.py             # (9) simulador binário (contrato High/Low)
│   ├── validation.py            # (10) bootstrap/R1/WF/Brier + livro-razão binário
│   ├── monitor.py               # (12) boletins, alertas com IC, taxa de AGUARDAR por motivo
│   ├── broker/                  # (13) ISOLADA — só interface; sem código de ordem nesta etapa
│   │   ├── __init__.py
│   │   ├── adapter.py           # BrokerAdapter: observar_payout / observar_preco (stubs que recusam ordem)
│   │   └── README.md            # fronteira de isolamento + gate de ativação (§4, comp. 13)
│   ├── config.py                # versões congeladas: risk-bin-v1, criterios-bin-v1, ctx-bin-v1, feat-bin-v1, cal-bin-v1
│   └── preregistro.py           # hipótese binária: escrita, hash, verificação campo a campo (padrão Fase 4 §4.3)
├── data/
│   ├── coinbase.py              # ADAPTAR: granularity=60 + paginação (300/requisição)
│   ├── dukascopy.py             # NOVO adaptador (feed público; com teste de estabilidade)
│   ├── yahoo.py                 # INTOCADO (1d spot); M1 via Yahoo não é usado para histórico
│   └── brapi.py                 # INTOCADO até o teste B0 provar M1 (ou não)
├── core/                        # INTOCADO (memory, governance, library, contracts) — reuso por adaptador
├── learning/                    # INTOCADO — motor/seletor/evolução spot não são reusados p/ binárias
├── strategies/                  # INTOCADO — backtest/R1/bootstrap/metrics reusados por adaptador (não copiados)
├── risk/                        # INTOCADO E INATIVO — risco spot não é reusado (ver §4, comp. 8)
├── config/
│   └── binary_assets.py         # NOVO: universo binário inicial (BTC, ETH, EUR/USD) + protocolo de expansão
├── storage/
│   ├── binary/                  # NOVO: séries M1 (Parquet mensal + manifestos); nunca misturar com history/
│   │   ├── coinbase/BTC_M1/2026-12.parquet ...
│   │   ├── dukascopy/EURUSD_M1/...
│   │   └── lotes/               # lotes imutáveis por batch_id
│   ├── history/                 # INTOCADO (spot 2y)
│   └── history_4y/              # INTOCADO, FECHADO (holdout spot — não é holdout binário, §9.5)
├── docs/
│   └── BINARIAS_*.md           # desenho, pré-registros, congelamentos, boletins (versionados)
├── scripts/
│   ├── coletar_m1.py            # NOVO: coleta agendada por série (cron)
│   ├── verificar_preparacao_binarias.py  # NOVO: gate GB0 (integridade + E1 + B5 + M1 mínimo)
│   └── reproduzir_binarias.py   # NOVO: reexecuta avaliação a partir de Parquet congelado + manifestos
└── tests/
    └── test_binary_*.py         # NOVO: 5 camadas (unidade, contrato, lookahead, determinismo, integração s/ rede)
```

---

# 7. Responsabilidade de cada módulo

Fonte: F5 §3 e §8. Regra geral: **nenhum módulo prova o que é de outro.**

| Módulo | Responsabilidade (o que ele prova) |
|---|---|
| (1) Coletor | Prova **proveniência**: lotes imutáveis com manifesto, hash, fonte, intervalo e contagens; polling agendado (cripto M1 a cada 5 min, só candles fechados; Dukascopy carga diária); retry exponencial + `Retry-After`; backfill só de intervalos com `timestamp > congelamento`; nunca inventa, interpola ou repete candle; lacuna registrada em `binary_gaps` |
| (2) Candles | Prova **canonicidade**: um candle, uma fonte, um `batch_id`; série sem manifesto é dado sem proveniência e não entra em avaliação; padroniza ordem de colunas por fonte; normaliza `-0.0` e rejeita tipos não serializáveis antes do hash; deduplica por timestamp (idêntico = deduplicar; conflitante = quarentena); constrói M5/M15/1h por agregação de M1 (nunca buscar 1h separada e misturar fontes); revisão de candle pela fonte vira novo registro versionado, nunca edição |
| (3) Regime | Prova **contexto**: classifica regime por minuto (tendência/lateral/volátil); volatilidade realizada em janelas de minutos (a pré-registrar); detecta mudança de regime e persistência; ctx-bin-v1 é especificação própria, nunca critério por construção |
| (4) Features | Prova **ausência de lookahead**: features só com dados ≤ t; cache por hash da série + versão; padrões são features, não decisões — nenhum padrão vira sinal sem passar pelo motor de estratégias (5) e pelo estimador (6); feature sem definição matemática escrita e sem teste de determinismo não entra em `feat-bin-v1` |
| (5) Estratégias | Prova **hipótese falsificável**: estratégias binárias são hipóteses direcionais com horizonte fixo; estratégia sem hipótese falsificável escrita ("se X, então a taxa de acerto em 15 min supera p* com IC...") não entra no laboratório; biblioteca registra estados com transições só por aprovação humana |
| (6) Estimador | Prova **calibração**: estima P(acerto \| features, contexto, expiração) com calibração explícita; validação cruzada temporal; Brier score, reliability (10 decis), slope/intercept fora da amostra; se não supera a climatologia, não alimenta decisão; a incerteza de `p` (IC por bootstrap de meses) é saída obrigatória |
| (7) Decisão | Prova **motivo**: decisão determinística dados os insumos e a versão congelada (mesmos insumos + mesma versão = mesma decisão, sempre); nenhuma decisão sem `decision_id` e sem registro prévio dos insumos; AGUARDAR sempre com motivo do vocabulário fechado |
| (8) Risco | Prova **limite**: stake por operação, perda máxima por dia (em stakes), perda máxima por sequência, exposição simultânea máxima, circuito de parada com reativação só por regra pré-registrada de tempo; registro de cada bloqueio; martingale proibido (não há parâmetro para isso) |
| (9) Simulador | Prova **contrato**: reproduz o contrato binário exatamente (entrada no fechamento de `t`, strike travado, liquidação em `t+expiração`, sem saída antecipada, sem stop/take, empate pela tie rule); trade só existe se a decisão foi CALL/PUT; trade iniciado sem expiração dentro da janela é descartado da avaliação (registrado como `sem_liquidacao_na_janela`), nunca liquidado hipoteticamente |
| (10) Validação | Prova **significância**: aplica os critérios pré-registrados e nunca afirma vantagem sem IC; registra o motivo de cada ausência (bootstrap `None` com `n_months` e motivo); controla a família binária; tabela de evidência por célula (ativo × expiração × regime) com IC próprio por célula |
| (11) Memória | Prova **história**: registra tudo — decisões AGUARDAR com motivo, trades, divergências, latências, erros (com vínculo erro → correção), aprendizados (só com IC válido), hipóteses (todas, inclusive as reprovadas); correção = novo registro, nunca UPDATE |
| (12) Monitor | Prova **degradação**: boletins por patamar, alertas com IC, taxa de AGUARDAR por motivo, divergência/latência p50/p95, cobertura M1, quarentenas pendentes, concentração de resultado (top-N trades); alerta nunca muda estado de estratégia nem reativa risco sozinho — ação é humana, registrada |
| (13) Broker | Prova **isolamento**: a única fronteira entre decisão e corretora; hoje recusa; o gate de ativação exige (i) validação estatística binária com veredito positivo em forward, (ii) decisão explícita de Kauã + Atlas, (iii) corretora e regras de liquidação verificadas por escrito |

---

# 8. Tecnologias e bibliotecas recomendadas (com justificativa e rejeições)

Fonte: F5 §9. Regra do projeto mantida: sem Binance API e sem CCXT; ferramentas gratuitas/open source; VS Code.

| Tecnologia | Veredito | Justificativa | Alternativa considerada e motivo da rejeição |
|---|---|---|---|
| **Python (mesmo do repo)** | Manter | Continuidade, suíte existente, time | — |
| **pandas + numpy (pinados)** | Manter, com pin e teto | Já usados; M1 exige vetorização (loop Python puro no bootstrap/simulação é o gargalo PERF ×500). O diagnóstico DEP registra `pandas>=2.0, numpy>=1.26` sem teto, com numpy 2.5.5/pandas 3.1.2 instalados acima do piso — o desenho binário exige `requirements.txt` com pin exato + lock (reprodutibilidade numérica) | Polars (mais rápido): rejeitado nesta fase — troca de stack no meio do projeto, sem benefício provado para o volume (3 ativos M1); reavaliar se o tempo de rodada provar gargalo |
| **SQLite (mesmo banco, tabelas novas)** | Manter | Append-only + cadeia de hashes já implementadas e auditadas; volume de decisões/trades (não de candles) cabe; candles vivem em Parquet, não no banco (padrão Fase 4 §4.2.4) | PostgreSQL/DuckDB: rejeitados — migração de governança sem necessidade; DuckDB reavaliar só se análise OLAP sobre M1 provar necessidade |
| **Parquet via pyarrow (NOVO, só para M1)** | Adotar | M1: 525 mil linhas/ativo/ano; CSV é lento para ler/escrever e não tem tipos; Parquet particionado por mês + `sha256` por arquivo mantém a prova de integridade (hash do arquivo no manifesto, como o lote CSV da Fase 4) | CSV (padrão spot): rejeitado para M1 — tamanho (~3× Parquet) e leitura integral lenta inviabilizam reexecução; manter CSV só para lotes de auditoria pequenos, se necessário |
| **scikit-learn (NOVO, só em `binary/calibration.py`, pinado)** | Adotar, isolado | Regressão logística + isotonic/Platt + validação cruzada temporal são o padrão auditável para calibração; reimplementar calibração à mão é reinventar estatística com risco de erro silencioso | Implementação própria de Platt/isotonic: rejeitada — código próprio de calibração sem teste contra referência é o tipo de erro que o projeto existe para evitar. Isolamento: só `calibration.py` importa sklearn; nenhum outro módulo binário depende dele (se sklearn falhar, o sistema decide AGUARDAR, não quebra) |
| **unittest (stdlib, como hoje)** | Manter | Consistência com a suíte de 580 testes; sem nova dependência | pytest: rejeitado — `requirements.txt` já o lista como "não instalar agora"; trocar o runner no meio do projeto sem benefício provado |
| **Streamlit (painel)** | Adiar | Painel visual é útil (monitoramento), mas não é pré-requisito de nenhuma fase; o desenho prevê boletins JSON/texto primeiro e painel só após a primeira validação estatística | Adotar agora: rejeitado — `test_structure.py` proíbe streamlit no requirements hoje; e painel antes de evidência é vitrine antes de motor |
| **scipy** | Não adotar | IC de taxa de acerto (Wilson) e Clopper-Pearson são implementáveis em ~30 linhas stdlib + testes contra valores tabelados; não justifica dependência pesada | Adotar scipy p/ `binomtest`: rejeitado — mesmo resultado com menos superfície de dependência |
| **CCXT / Binance / yfinance / ta** | Proibidos (mantidos) | Restrições expressas do projeto (Fase 1; `test_structure.py`); yfinance/ta seguem comentados no requirements | — |
| **Dukascopy libs de terceiros** (`dukascopy-python` etc.) | Adotar com quarentena | Única via gratuita verificada p/ forex M1; mas é biblioteca não oficial sobre feed não documentado: o adaptador isola a dependência (se o feed mudar, só `data/dukascopy.py` muda) e o teste de estabilidade (B0) decide se ela entra | Implementar cliente HTTP próprio sobre o feed Dukascopy: considerado — recomendado só se a lib de terceiros provar instável; começar pela lib (menos código próprio) com o adaptador como fronteira |
| **OpenTimestamps (âncora externa)** | Manter como opção (decisão Atlas §12, U13) | Âncora externa real p/ checkpoints; primeira opção indicada pelo Atlas | Espelho local (`~/.orion-anchors`): já diagnosticado como "âncora que é espelho local" (M10) — não é âncora externa |

---

# 9. Estratégia de dados e validação

## 9.1 Payout — fórmula, tabela e critério (verificação em Apêndice B)

**Fórmula (expectância por unidade de stake, sem empate; empate tratado abaixo):** se `p` = probabilidade (calibrada) de acerto e `q` = payout (ex.: 0,80 = 80%), o retorno esperado por trade é `EV = p·q − (1−p)·1 = p·(1+q) − 1`. Expectância positiva ⟺ `EV > 0` ⟺ **`p > 1/(1+q)`** (taxa mínima de acerto).

**Tabela — taxa mínima de acerto por payout (recalculada nesta consolidação — todos os valores conferem):**

| Payout q | Taxa mínima p\* = 1/(1+q) | Leitura |
|---|---|---|
| 60% | 62,5% | payout baixo exige quase 2 em cada 3 acertos |
| 70% | 58,8% | |
| 75% | 57,1% | |
| 80% | 55,6% | valor de referência mais comum |
| 85% | 54,1% | |
| 90% | 52,6% | |
| 95% | 51,3% | mesmo com payout alto, é preciso > 50% |

**Com empate (tie = reembolso):** se `p_empate = e`, a fórmula vira `p > (1 − e)/(1 + q)` para a probabilidade condicional de acerto dado não-empate; o simulador registra `e` por ativo/expiração e o critério usa a versão com empate quando `e` é material (> 1% — a verificar nos dados M1 reais; em M1 de cripto, empates exatos de close são raros, mas não zero).

## 9.2 Fontes M1 (verificadas por F5 em 09/12/2026)

**Estado atual: o sistema NÃO tem nenhum dado M1.** Séries existentes: BTC 1h/1d, ETH 1d (Coinbase), PETR4/VALE3 1d (Brapi), HGLG11/MXRF11 1d (Yahoo). Todo M1 é coleta nova; não há backfill de M1 a partir das séries 1h/1d existentes (agregar para cima é possível; desagregar é impossível).

| Fonte | Custo | Cobertura M1 verificada | Gaps / limites verificados | Veredito |
|---|---|---|---|---|
| **Coinbase Exchange API** (`GET /products/{id}/candles?granularity=60`) | Grátis, sem chave | BTC-USD, ETH-USD; granularidade 60 s confirmada; máx. 300 candles/requisição (janela maior é recusada com 400, não truncada) | 1 dia M1 = 1.440 candles = 5 requisições; 1 ano = ~1.752 requisições/símbolo (só no backfill inicial; depois incremental). Minutos sem trade não geram candle (lacuna, não volume zero). Rate limit por IP (~10 req/s público, a verificar no uso real); 429 com backoff | **RECOMENDADA — fonte primária de cripto M1.** Já é a fonte spot do projeto (mesmo endpoint, outra granularidade); reaproveita `data/coinbase.py` com `granularity=60` + paginação |
| **Dukascopy** (feed público, via `dukascopy-python` / `dukascopy-node` / `dukascopy-downloader`, bibliotecas de terceiros) | Grátis (feed público do banco) | ~1.500 instrumentos: forex (EUR/USD etc.), metais, índices, cripto (BTCUSD); ticks, M1, H1, D1; lados BID/ASK | Biblioteca não oficial (feed pode mudar sem aviso; sem SLA); volume é volume de ticks, não volume de exchange — não comparável ao volume Coinbase; cobertura de B3 não encontrada — a verificar (provável ausência); download M1 longo = 1 requisição/dia/símbolo (~1.800 req p/ 5 anos) | **RECOMENDADA — fonte primária de forex M1 (EUR/USD) e secundária de cripto** (para divergência entre fontes). Exige adaptador próprio + teste de estabilidade do feed antes de qualquer coleta de desenvolvimento |
| **Yahoo Finance chart API** (`interval=1m`) | Grátis, sem chave (não oficial) | 1m existe, mas lookback máx. ~7 dias (F5, 3 fontes) — F4 diz ~30 dias (ver DV-12); 2m–90m: ~60 dias; 1h: ~730 dias | Inútil para histórico profundo: M1 de 8 dias atrás já não existe; só serve para captura contínua (coletar todo dia, sem falhar, para sempre). Instável (429 já observado no projeto, 05/12/2026); B3 M1 só existiria por aqui | **REJEITADA como fonte de histórico; ACEITA só como captura contínua complementar** — e, na prática, não recomendada: depender de coleta diária sem falha por anos para ter histórico é frágil; B3 M1 profundo não existe por fonte gratuita verificada |
| **Brapi** (`interval="1m"` listado na descrição do MCP) | Grátis c/ token (plano gratuito c/ limites — a verificar) | Parâmetro `1m` existe na interface; cobertura real, lookback máximo e limites por plano NÃO verificados (a busca não retornou documentação primária conclusiva) | Provavelmente repassa Yahoo (mesmo limite de ~7 dias) — a verificar por teste direto antes de qualquer decisão | **A VERIFICAR — não é base de desenho.** Teste direto obrigatório (fase B0): pedir 1m de PETR4 com `range` crescente e registrar o que volta; se o limite for 7 dias, Brapi M1 está descartada como histórico |
| **Binance API pública** (klines M1, profundo, grátis) | Grátis | M1 profundo existe tecnicamente | — | **REJEITADA por regra do projeto, não por mérito técnico:** "sem Binance API e sem CCXT" é restrição expressa desde a Fase 1 e confirmada em `test_structure.py`. Registrado aqui para não ser "redescoberta" depois |
| **Feeds de corretoras de binárias** (IQ Option, Quotex, Pocket Option etc.) | A verificar | Nenhuma API pública gratuita de histórico M1 encontrada na verificação; preço OTC próprio, sem série histórica pública | Preço da corretora ≠ preço de referência por construção (§4.2 regra 5); usar feed de corretora como única fonte contaminaria desenvolvimento com o preço que se quer testar | **NÃO é fonte de dados de desenvolvimento.** Só entra como captura ao vivo na camada 13 (fase paper), para medir divergência — nunca como série de backtest |
| **Fontes pagas** (Polygon, Databento, Tick Data etc.) | Pago | M1 profundo p/ B3 e cripto existe (oferta comercial) | Custo recorrente; viola a preferência do projeto por gratuito/open source sem decisão explícita | **REJEITADAS nesta fase; fallback documentado:** se a Fase B0 provar que não há M1 gratuito para um ativo que Kaua/Atlas exija, a decisão volta para humano com custo na mesa — o desenho não inventa fonte gratuita que não existe |

**Conclusão consequente (recomendação #1 de F5): não existe fonte gratuita confiável de M1 profundo para B3/FIIs.** O universo inicial binário é, por consequência dos dados e não por preferência, **BTC, ETH (Coinbase) e EUR/USD (Dukascopy)**. PETR4/VALE3/HGLG11/MXRF11 ficam fora do universo binário até que (a) o teste Brapi prove M1 profundo, ou (b) haja decisão humana por fonte paga, ou (c) haja coleta contínua por tempo suficiente para acumular M1 próprio (meses de espera — o que empurra qualquer veredito B3 para além de 2027). Afirmar o contrário seria inventar capacidade.

**Volume e retenção (estimativa, não medição):** 1 ano de M1 cripto ≈ 525.600 linhas/ativo; em Parquet ≈ 15–25 MB/ativo/ano (OHLCV numérico comprimido); em CSV ≈ 50–70 MB. Três ativos × 2 anos ≈ < 150 MB em Parquet — trivial em disco, pesado em CSV com `fetch_all` (defeito PERF: nunca carregar a série inteira em memória por trade; o simulador trabalha em janelas + cache por hash, U12).

## 9.3 Congelamento

Documento `FREEZE_BINARY_v1.json` gerado por script a partir dos manifestos (nunca digitado): instantes de congelamento por série M1, versões congeladas (`ctx-bin-v1`, `feat-bin-v1`, `cal-bin-v1`, `risk-bin-v1`, `criterios-bin-v1`), custos/divergência/latência assumidos, `git_commit`, hashes. Regra da Fase 4: mudar valor congelado = nova versão + aprovação, nunca edição. O congelamento passa a incluir expiração, payout de referência, tie rule, versão do estimador de probabilidade e versão do modelo de divergência.

## 9.4 Pré-registro

Toda hipótese binária é `HypothesisRecord` completo **antes** de qualquer teste (estratégia por hash, ativo, expiração, regimes, período, método, payout de referência, tie rule, métricas, critérios de aprovação/reprovação, `m` que consome). O laboratório relê o registro por `hypothesis_id` e recusa divergência campo a campo, com registro da tentativa negada. Hipótese binária pré-registra: ativo, granularidade, expiração, regra de entrada, regra de liquidação, payout assumido (faixa), tie rule, custos/latência assumidos, critérios de aprovação/reprovação.

## 9.5 Validação forward e status do holdout atual e da Fase 4 spot

**Validação forward (mesmo desenho da Fase 4 §4.4):** forward é reavaliação em lote sobre snapshots congelados, não motor ao vivo; forward por timestamp (`timestamp > congelamento`); rodadas mensais; estágios F0 (operacional) → F1 (descritivo, ≥ 30 trades) → F2/F3 (estatístico, ≥ 12 meses distintos de entrada + ≥ 30 trades global/célula + `ci_low > 0`). **O calendário não acelera:** 12 meses de entrada exigem 12 meses de relógio, mesmo com M1 gerando centenas de trades por mês — o que M1 acelera é o poder por mês, não o número de meses.

**Separação desenvolvimento / holdout (binário):**
- **Desenvolvimento binário:** M1 coletado antes do congelamento (backfill Coinbase/Dukascopy).
- **Validação binária (forward):** M1 após o congelamento.
- **Holdout binário:** período M1 nunca usado em desenvolvimento nem em calibração, separado no congelamento e aberto só por aprovação com consumo registrado (mesma governança `open_holdout`, com o defeito H1 corrigido: nenhum caminho de carga lê o holdout sem passar por `open_holdout` — o caminho de carga binário é novo e nasce com a guarda).

**Status do holdout spot atual (parcialmente exposto):** o holdout spot (`storage/history_4y/`, dez/2025–dez/2026) foi lido pelo próprio caminho de carga da Fase 3 sem `open_holdout` (H1), distribuído no zip da Fase 3 (I6) e lido por testes de regressão — **ele não é mais um holdout íntegro**. Consequências: (i) ele **não** pode ser reusado como holdout binário (além de ser 1h/1d, não M1, sua integridade de "nunca visto" está comprometida); (ii) nenhum veredito binário pode citar o holdout spot como validação; (iii) o holdout binário é **novo, M1, e nasce fechado** — a primeira abertura só ocorre quando existir candidato que cumpra os critérios em desenvolvimento + forward.

**Status da Fase 4 spot: SUSPENSA, não cancelada, não descartada.** O plano da Fase 4 (validação forward spot, primeiro veredito estatístico ~dez/2027) fica em suspenso sob o novo objetivo. Nada da Fase 4 é implementado enquanto durar a suspensão; nada dela é apagado. Se o objetivo binário for abandonado, a Fase 4 pode ser retomada do ponto em que parou (pendente: revisão do Atlas da Etapa 3, 52 decisões P-01–P-52, correção do bloqueador E1).

**O que é aproveitado da metodologia da Fase 4 (e passa a valer também para binárias):**

| Elemento Fase 4 | Status no novo ORION | Adaptação binária |
|---|---|---|
| Pré-registro antes de observar (§4.3) | Mantido, obrigatório | Hipótese binária pré-registra: ativo, granularidade, expiração, regra de entrada, regra de liquidação, payout assumido (faixa), tie rule, custos/latência assumidos, critérios de aprovação/reprovação |
| Congelamento (estratégia, critérios, custos, dados) | Mantido | Congelamento passa a incluir expiração, payout de referência, tie rule, versão do estimador de probabilidade e versão do modelo de divergência |
| Validação forward por timestamp, não por momento de coleta | Mantido | Forward binário = candles M1 com timestamp > congelamento; mesma regra de rejeição `timestamp <= congelamento` |
| Bootstrap em blocos por mês de entrada (seed 7, 10.000 resamples, IC 90%, MIN_MONTHS=12) | Mantido, com adaptação | Blocos continuam por mês de entrada (M1 não acelera o bootstrap: 12 meses distintos exigem 12 meses de relógio); o que muda é a variável reamostrada: retorno binário discreto (`+payout`/`−1`/empate) em vez de retorno spot contínuo — ver DV-6 (F2/F3 contestam os blocos mensais para M1) |
| R1 (entradas aleatórias, seed base 42, N=1.000 → recomendado 100.000 em B2 §3) | Mantido, com adaptação | Entradas aleatórias com durações fixas iguais às da estratégia (15 min etc.); estatística observada = expectância binária ou taxa de acerto, não retorno spot; N em disputa — ver DV-5 |
| Walk-forward | Mantido, com adaptação | Janelas em tempo corrido sobre M1; critério SEL-1 (`== 6` janelas) já diagnosticado como defeito — no desenho binário o critério é `>=` janelas mínimas, nunca igualdade exata |
| Governança append-only, cadeia de hashes, errata por novo registro (nunca UPDATE) | Mantido, sem exceção | Novas tabelas binárias seguem o mesmo padrão; correção B5 continua pré-requisito |
| Livro-razão da família / correção de múltiplas tentativas (FAM-1, m=15 na regra R-FAM) | Mantido | Família binária é separada da família spot: testes binários não entram no `m` spot e vice-versa; um novo livro-razão `familia_binaria` é criado; fator 2m vs m em disputa — ver DV-8 |
| Seletor com default `ficar_de_fora` | Mantido e reforçado | Default binário é AGUARDAR em cada decisão individual, não só por estratégia |
| Separação desenvolvimento / validação / holdout; forward em diretório e segmento próprios | Mantido | Séries M1 vivem em `storage/binary/` (nunca em `storage/history/`); segmento `binary_dev` / `binary_forward` |
| Custos congelados em versão (`forward_costs_v1`) | Mantido, com outro conteúdo | Em binárias não há fee/slippage por execução spot; o "custo" é: payout observado (variável), divergência de preço, latência e empate — todos versionados |

**O que NÃO é aproveitado (incompatível com payoff binário):** o backtest long-only (`strategies/backtest.py`), as métricas spot que dependem de retorno contínuo (Sharpe/Sortino/CAGR/drawdown de equity como critério principal — drawdown continua como métrica descritiva de banca, não de posição), o motor de risco spot (stop/take), e qualquer aprendizado/avaliação spot como evidência para binárias (população e payoff diferentes).

## 9.6 R1 / bootstrap / walk-forward adaptados a desfechos de Bernoulli (F5 §7.3)

- **R1 adaptado:** `generate_random_entries(n_rows, durations, seed)` reaproveitado com `durations` = expirações fixas (15 min etc.); estatística observada = expectância binária em stakes `EV = p̂·(1+q) − 1` (ou, equivalentemente, a taxa de acerto contra `p*`); entradas aleatórias geram a distribuição nula de `EV` sob "sem vantagem"; `r1_pvalue` continua unilateral superior, com o "+1" e o piso documentados; **nulo correto:** aleatoriedade de entrada com o mesmo payout e a mesma expiração.
- **Bootstrap adaptado:** `block_bootstrap_expectancy(trade_returns, entry_months, ...)` reaproveitado com `trade_returns` = retornos binários discretos (`+q`/`−1`/`0`); blocos por mês de entrada (MIN_MONTHS=12 mantido — M1 não acelera o calendário); IC 90% da expectância binária; **novidade obrigatória:** bootstrap por célula (ativo × expiração × regime) com IC próprio — herdar IC global na célula é o defeito SEL-MIX e é proibido aqui; célula com < 12 meses ou < 30 trades é "sem poder". Sensibilidade adicional recomendada: reamostragem por semana como checagem de robustez.
- **Walk-forward adaptado:** janelas em tempo corrido sobre M1 (ex.: treino 3 meses / teste 1 mês, passo 1 mês — valores a pré-registrar, não a otimizar); critério de aprovação usa proporção de janelas aprovadas (≥ 2/3 das janelas, com ≥ 4 janelas mínimas — opção B da decisão SEL-1 do Atlas, adaptada) e nunca igualdade exata de número de janelas; cada janela precisa de IC próprio (janela sem IC não conta como aprovação nem como reprovação — conta como "sem avaliação" e reduz o denominador declarado).
- **Binomial:** `binomial_pvalue(wins, n, p0)` reaproveitado somente com `p0 = p*` (taxa mínima do payout da célula); `p0 = 0,5` é proibido como critério. Correção: Bonferroni `×2m` ou Holm sobre os `2m` testes; o livro-razão registra `m` binário separado do spot (ver DV-8).
- **Calibração como validação adicional:** Brier score fora da amostra + reliability + slope/intercept entram como critério de aprovação do estimador (não da estratégia): estimador reprovado ⇒ decisão bloqueada, mesmo que a estratégia "acerte" no backtest.

## 9.7 Risco binário — fórmulas (F5 §7.5)

- **Stake fixo fracionário (recomendação inicial):** `stake = banca × f`, com `f = 1%` (parâmetro congelado `risk-bin-v1`; mudar `f` = nova versão de critério). Simples, auditável, sem estimativa de `p` — é o default até haver estimador calibrado com IC válido.
- **Kelly binário (só após calibração válida, com teto e fração):** para payout `q` e probabilidade calibrada `p`, a fração ótima de Kelly é `f* = (p·(1+q) − 1) / q`. Ex.: `p=0,60, q=0,80 → f* = (0,60×1,80 − 1)/0,80 = 10,0%` — agressiva demais para `p` estimada; por isso: (i) usar o limite inferior do IC de `p`, não a pontual; (ii) Kelly fracionário 1/4 (`f = f*/4`); (iii) teto duro de 2% da banca por trade; (iv) se `f* ≤ 0`, não operar. Kelly com `p` pontual, sem fração e sem teto é proibido por desenho.
- **Perda máxima por dia (em stakes, não em % de preço):** `max_perda_diaria = 3 stakes` (recomendação inicial — ex.: 3% da banca com `f=1%`); atingida ⇒ AGUARDAR `risco_bloqueado/perda_diaria_maxima` até o próximo dia (reset por data, nunca por "recuperação").
- **Perdas consecutivas:** circuito após `N=4` perdas consecutivas (recomendação inicial): pausa de 60 min ou até o fim da sessão, com reativação só por regra pré-registrada de tempo (nunca por decisão discricionária do sistema).
- **Exposição simultânea:** máx. 3 trades simultâneos (expirações sobrepostas) e máx. 2 por ativo.
- **Banca de simulação:** banca inicial fictícia declarada (ex.: 1.000 stakes); drawdown de banca em stakes é métrica descritiva com IC, nunca critério único.

---

# 10. Plano de desenvolvimento dividido em fases (B0–B6)

Fonte: F5 §11. Nenhuma fase autoriza operação real, dinheiro real ou integração com corretora. Cada fase só começa após a anterior ser **aprovada por Kaua + Atlas** (critérios objetivos em §11). Estimativas de tempo são de **calendário mínimo** (o bootstrap exige meses de relógio), não de esforço.

| Fase | Objetivo | Pré-requisitos | Entregas |
|---|---|---|---|
| **B0 — Fundação e dados** | Corrigir pré-requisitos; provar M1; coletar desenvolvimento | Aprovação desta proposta por Kauã/Atlas (decisões da §13 e do fecho); nada mais | E1 corrigido; B5 erratada; N1/N2 corrigidos; teste Brapi M1 executado e registrado; backfill M1 BTC/ETH/EURUSD coletado com manifestos + hashes + portão V1–V9, cobertura declarada (aceitos/esperados); gate `verificar_preparacao_binarias.py` verde |
| **B1 — Simulador e decisão (sem estatística)** | Contrato binário executável e auditável | B0 aprovada | Simulador binário + decisor CALL/PUT/AGUARDAR com motivos; testes de contrato, lookahead (G0 refeito) e determinismo; nenhum caminho decisão→corretora (grep + teste de importação) |
| **B2 — Estimador calibrado** | Probabilidade que merece confiança | B1 aprovada | Estimador baseline (logística + isotonic) com Brier fora da amostra melhor que climatologia; reliability com 10 decis + slope/intercept; IC de `p` por bootstrap; bloqueio de decisão quando sem calibração válida |
| **B3 — Desenvolvimento (primeiras hipóteses)** | Primeiras avaliações binárias em desenvolvimento | B2 aprovada | ≥ 3 hipóteses pré-registradas avaliadas (15 min principal + 5/10 min como comparação); todas com bootstrap por célula, R1 corrigido, sensibilidade (latência t+1, payout −10 pp, divergência cenários); nenhuma afirmação sem IC; livro-razão binário com `m` correto |
| **B4 — Forward (validação)** | Evidência fora da amostra | B3 aprovada | Coleta forward ativa ≥ 1 mês sem lacuna não registrada; rodadas mensais congeladas com manifestos; estágios F0→F1 atingidos (≥ 30 trades descritivos, rotulados sem validade estatística); nenhum veredito antes de F3 |
| **B5 — Veredito (12 meses)** | Primeiro veredito estatístico binário | B4 aprovada; ≥ 12 meses de forward | ≥ 12 meses distintos de entrada; critérios §9.6 cumpridos ou candidato reprovado com motivo (reprovação é resultado válido); pacote de auditoria completo (reproduzível por terceiro a partir de Parquet + manifestos); veredito do Atlas |
| **B6 — Paper com feed real (só se B5 aprovar candidato)** | Medir divergência e latência reais | B5 com candidato aprovado | Camada 13 implementada só p/ observação (payout + preço, sem ordem); ≥ 1 mês de divergência/latência medidas; reavaliação do candidato em modo-divergência; decisão humana explícita sobre o próximo passo (nunca automática) |

**O que fica explicitamente fora de todas as fases:** operação real, dinheiro real, ordem automática, martingale, alteração de critério sem versão, abertura do holdout spot.

**Dependências entre fases (cadeia crítica):** E1 corrigido → descritor binário → simulador → estimador → hipóteses → forward → veredito → paper. A cadeia crítica passa por: decisão de escopo (N-03) → modelo binário (N-04) → lab M1 (N-01) → coleta M1 (N-02) → critérios binários (N-08) → calibração (N-21) → família (C-04) → veredito. O plano spot em 6 fases (A–F) fica em suspenso parcial: a fase A (fundações/integridade — B5, N1/N2, H1, E1) e parte da fase B (núcleo estatístico) continuam necessárias e na mesma ordem (agora como B0); as fases C–F precisam ser reescritas para o novo objetivo.

---

# 11. Critérios objetivos para aprovar cada fase

Fonte: F5 §11 (todos obrigatórios em cada fase; nenhum veredito antes de F3; reprovação é resultado válido).

| Fase | Critério objetivo de aprovação (todos obrigatórios) |
|---|---|
| **B0** | (1) E1 corrigido (descritor inclui parâmetros metodológicos; teste de regressão: reexecução com N/m novos gera novo `experiment_id`, não recusa); (2) B5 erratada (14 erratas registradas, texto aprovado); (3) N1/N2 corrigidos; (4) teste Brapi M1 executado e registrado (prova ou descarta); (5) backfill M1 BTC/ETH/EURUSD coletado com manifestos + hashes + portão V1–V9, cobertura declarada (aceitos/esperados); (6) gate `verificar_preparacao_binarias.py` verde |
| **B1** | (1) simulador reproduz o contrato em casos tabelados (win/loss/tie, payout, expiração, latência) com testes; (2) teste de lookahead G0 refeito p/ binário verde; (3) determinismo: mesma entrada + mesma versão = mesma saída, em 2 processos; (4) decisão registra motivo em 100% dos AGUARDAR (amostra auditada); (5) nenhum caminho decisão→corretora existe (grep + teste de importação) |
| **B2** | (1) estimador baseline (logística + isotonic) com Brier fora da amostra melhor que climatologia em desenvolvimento; (2) reliability com 10 decis + slope/intercept reportados; (3) IC de `p` por bootstrap implementado; (4) estimador sem calibração válida bloqueia decisão (teste: forçar miscalibração ⇒ 100% AGUARDAR) |
| **B3** | (1) ≥ 3 hipóteses pré-registradas avaliadas (15 min principal + 5/10 min como comparação); (2) todas com bootstrap por célula, R1 corrigido, sensibilidade (latência t+1, payout −10 pp, divergência cenários); (3) nenhuma afirmação sem IC (auditoria textual dos statements); (4) livro-razão binário com `m` correto |
| **B4** | (1) coleta forward ativa ≥ 1 mês sem lacuna não registrada; (2) rodadas mensais congeladas com manifestos; (3) estágios F0→F1 atingidos (≥ 30 trades descritivos, rotulados sem validade estatística); (4) nenhum veredito antes de F3 |
| **B5** | (1) ≥ 12 meses distintos de entrada; (2) critérios §9.6 cumpridos ou candidato reprovado com motivo (reprovação é resultado válido); (3) pacote de auditoria completo (reproduzível por terceiro a partir de Parquet + manifestos); (4) veredito do Atlas |
| **B6** | (1) camada 13 implementada só p/ observação (payout + preço, sem ordem); (2) ≥ 1 mês de divergência/latência medidas; (3) reavaliação do candidato em modo-divergência; (4) decisão humana explícita sobre o próximo passo (nunca automática) |

---

# 12. Riscos técnicos e pontos ainda desconhecidos (ordenados pelo peso no plano)

Fonte: F5 §12. Ordem decrescente de peso.

## 12.1 Riscos

1. **Divergência referência × corretora vira o resultado (peso: fatal se ignorada).** Em 15 min, o desfecho depende do sinal de `P_liq − strike`; divergências de poucos bps decidem trades perto do strike. Sem medir a divergência real, todo backtest é ficção com aparência de número. Mitigação: dois preços, modo-divergência, B6 só após veredito.
2. **Não existe M1 profundo gratuito para B3 — e o universo inicial depende disso (peso: muda o escopo).** Se Kaua/Atlas exigirem B3 binário, o plano precisa de fonte paga ou de meses de coleta contínua. Mitigação: universo inicial sem B3, decisão explícita.
3. **Calibração de `p` é o ponto único de falha da decisão (peso: alto).** `p` superestimada em 3 pp (ex.: 58% estimada vs 55% real, payout 80%) transforma prejuízo em "oportunidade" e o sistema opera no prejuízo com confiança. Mitigação: critério por limite inferior + margem, Brier fora da amostra como gate (B2), Kelly só com IC inferior.
4. **Overfitting por multiplicação silenciosa de hipóteses (peso: alto).** Estratégias × expirações × regimes × ativos × reparametrizações M1 = centenas de tentativas; sem livro-razão, um "acerto" é esperado por acaso. Mitigação: família binária separada, pré-registro, E1 corrigido.
5. **Latência mata estratégias de 5 min (peso: alto para expiração curta).** Entrada 1 candle atrasada em M1 é 20% do horizonte de 5 min. Mitigação: janela de entrada + sensibilidade `t+1` obrigatória; comparação 5 vs 10 vs 15 min inclui robustez à latência.
6. **Volume de dados M1 × gargalos conhecidos do spot (peso: médio).** PERF (dedup 6,6 s/rodada em 19 mil linhas) e `verify_integrity` O(n) escalam mal para 500 mil linhas/ativo/ano. Mitigação: Parquet + cache por hash (U12), índices, nunca `fetch_all` sobre candles.
7. **Regras de liquidação da corretora desconhecidas até a camada 13 (peso: médio).** Tie rule, preço de liquidação (último tick? média?) e payout por horário só se conhecem com a corretora definida. Mitigação: parametrizar tudo no simulador; nenhum veredito depende de regra não verificada.
8. **Feed Dukascopy instável / não oficial (peso: médio).** Mitigação: adaptador isolado + teste B0 + Coinbase como referência cruzada p/ BTC.
9. **Reuso acidental de defeitos spot (B5, EVO-1, SEL-MIX, FAM-1) no código novo (peso: médio).** Mitigação: B0 corrige antes de reusar; motor binário nasce com as correções incorporadas.
10. **Calendário: primeiro veredito só ~12 meses após o congelamento forward (peso: cronograma, não técnico).** Mitigação: declarar desde já; patamares F0/F1 publicam valor (saúde + descritivo) durante a espera.

## 12.2 Pontos desconhecidos que mais pesam (top 3)

1. **A divergência real entre preço de referência e preço da corretora** (magnitude, distribuição, fração de trades virados) — desconhecida até a fase paper; pode invalidar qualquer candidato aprovado em modo-referência.
2. **As regras reais de liquidação e payout da corretora que vier a ser usada** (tie rule, preço de liquidação, payout por ativo/horário, variação intradiária) — sem elas, `p*` e o simulador usam hipóteses.
3. **Se existe M1 profundo gratuito para B3/FIIs** (Brapi 1m a verificar) — decide se o universo binário algum dia inclui os ativos B3 do spot.

## 12.3 Outros desconhecidos (registrados, não escondidos)

- Payout real por ativo/horário em corretora de binárias (faixa 70–92% encontrada na verificação é de material educativo, não de uma corretora específica — a verificar por corretora).
- Frequência real de empates em M1 por ativo/expiração (afeta a fórmula com `e` — a medir nos dados B0).
- Limiares de salto de preço e de divergência adequados para M1 (recomendações iniciais neste desenho são chutes calibráveis, não constantes — a calibrar em B0).
- Custo computacional do bootstrap/R1 com N=100.000 sobre trades M1 (a medir; o spot mediu 220 s/rodada, o binário deve ser mais barato por simulação — a medir).
- Piso SAMP-1 para binárias (o piso 5 de B2 §4 vale para o spot; em binárias n cresce rápido mas meses não — a reavaliar em B3 com dados reais).
- Horários de operação por ativo (sessões de maior liquidez, ex.: EUR/USD fora do horário europeu/americano — a definir por ativo em B3 com dados).
- Se o estimador baseline (logística + isotonic) calibra o suficiente, ou se será preciso modelo mais complexo como nova versão (só se saberá em B2).

---

# 13. Tabela de divergências (DV)

Reconciliação entre os 5 rascunhos e os documentos-base. Nenhuma divergência foi resolvida em silêncio: cada linha registra os dois lados e o que falta para decidir. "Resolvida nesta consolidação" significa apenas que o fato foi estabelecido com evidência — a decisão, quando houver, continua sendo de Kauã/Atlas.

| ID | Tema | Lado A | Lado B | Estado / o que falta para decidir |
|---|---|---|---|---|
| DV-1 | E11 — o N do R1 existe em `evaluations.r1_n_sims`? | Revisão Integrada (texto original) e Resposta à §15: "a tabela de evidências não sabe qual N gerou cada avaliação" | Código + os três auditores: `evaluations` **tem** `r1_n_sims INTEGER NOT NULL` (`core/memory.py:364`); `EvaluationRecord` carrega `r1_n_sims` e `r1_seed`; as 15 avaliações trazem 1000 | **Fato resolvido:** o N existe no banco; o que falta é expô-lo na tabela de evidências e verificá-lo no seletor, e o gate de atomicidade da reexecução. Os três auditores concordam no risco (mistura de Ns sem gate) e divergem só da formulação original. Falta: decisão sobre o gate (fase B) e implementação da exposição. |
| DV-2 | Mapa §6.1/§6.2 e critério B5 | Resposta à §15 (commit 104bc33): dizia que "§6.1 nº N" apontava para a lista R1–R7 do plano; contagem de referências 11; critério B5 exigia `correction_of` preenchido | Revisão Integrada (B2): a lista tem 7 itens e as referências citam nº 8–16 — o destino certo é §10.1 (série "nº N") e §10.2 (série A); contagem corrigida para 17 ocorrências; `learnings` não tem coluna `correction_of` — o vínculo da errata passa a ser marcador `errata_de:<learning_id>` em `evidence_refs_json`; texto substituto do critério B5 | **Resolvida nesta consolidação:** usa-se a versão corrigida de B2 em todo o documento (C-01, C-31, §4 comp. 11). Falta: aprovação de Kauã/Atlas sobre os textos das 14 erratas e sobre o texto substituto do critério B5. |
| DV-3 | Esquema binário: 8 tabelas `binary_*` novas (F5) vs posição do classificador (F4) | F5 §7.4: 8 tabelas novas (`binary_batches`, `binary_gaps`, `binary_decisions`, `binary_trades`, `binary_payouts`, `binary_divergence`, `binary_family`, `binary_runs`); recomendação: tabelas próprias, não reuso de `experiments`/`trades` com segmento | F4 B2/§4 item 4: novos contratos e tabelas binários aditivos (`BinaryTradeRecord`, `BinaryMetrics`); contratos spot não editados | **Sem divergência substantiva:** ambos concordam com tabelas/contratos novos aditivos. F5 detalha as 8 tabelas; F4 não dá contagem. Falta: confirmação de Kauã/Atlas da recomendação "tabelas próprias" (F5 §13 item 5) e o desenho detalhado dos campos antes da primeira carga M1. |
| DV-4 | Escala de contextos M1 (2 anos) | F1-NB-08: ~1.051.000 contextos (1 contexto por linha após warm-up; 2 anos de M1 = 1.051.200 linhas) | F4 A1: ~1,2 milhão em 2 anos de M1 (60× os 21.014 atuais); F3-NB-17: ~500 mil por ano | **Mesma ordem de grandeza, bases diferentes.** 1,05M conta linhas M1 de um símbolo; 1,2M aplica 60× sobre 21.014 contextos (que cobrem vários símbolos/timeframes, não um). Falta: medição real (benchmark de `record_contexts` com 1M de linhas, fase B0) antes de aprovar M1; a decisão de granularidade de contexto (N-14) resolve a divergência na prática. |
| DV-5 | N do R1: 10.000 vs 100.000 vs reformulação | B2 §3.4: N=100.000 recomendado (potência A7 12m 0,677 → 0,995, custo 220 s/rodada no spot); Atlas decisão #4: N=10.000 provisório, alfa 0,01/0,04 provisório | F2: N=10.000 mínimo, 100.000 recomendado; F5 §7.3: N=100.000 recomendado, custo "a medir" em M1; F2-N-BIN-17: R1 com N=100.000 impraticável em M1 sem reformulação (custo ×100 sobre N=1.000, com n dezenas de vezes maior) | **Não resolvida.** Falta: decisão de Kauã/Atlas sobre o N (10.000 vs 100.000) e sobre a reformulação do R1 binário (simulação de taxa de acerto em vez de re-simulação de preços); medir o custo real em M1 antes de congelar. Enquanto isso, nenhum experimento binário pode congelar o N. |
| DV-6 | Bootstrap: manter blocos mensais vs trocar a escala de blocos | F5 §1/§7.3: blocos continuam por mês de entrada (MIN_MONTHS=12 mantido — "M1 não acelera o bootstrap"); variável reamostrada muda para retorno binário discreto | F3-NB-12 e F2-N-BIN-10: bootstrap mensal inadequado para M1/15 min — IC sobre expectância, não sobre p̂; apostas sobrepostas (14/15 do caminho compartilhado) divididas na fronteira do mês; n efetivo ~n/15 | **Não resolvida.** Falta: decisão metodológica (Atlas) entre (a) manter blocos mensais com IC de p̂ por janela, (b) blocos por escala de dependência (sessão/dia/15 min), ou (c) ambos com análise de sensibilidade; validar a cobertura do IC por simulação antes de usá-lo como critério. |
| DV-7 | Universo inicial: forex via Dukascopy vs só cripto | F5 §6: universo inicial = BTC, ETH (Coinbase) + EUR/USD (Dukascopy, fonte primária de forex M1) | F4 D2/D3 e F1-NB-03: só a Coinbase M1 é tratada como fonte viável; Dukascopy não é mencionada pelo classificador nem pelos auditores; F1 pede decisão de escopo (só cripto M1 vs nova fonte) | **Não resolvida.** Falta: decisão de Kauã/Atlas — confirmar EUR/USD via Dukascopy (com teste de estabilidade do feed na B0) ou restringir o universo inicial a BTC/ETH. A divergência não afeta o desenho dos componentes, só o universo e a coleta. |
| DV-8 | Família decisória: m vs 2m | F5 §7.3: correção Bonferroni `×2m` ou Holm sobre os `2m` testes (F-R1-2); família binária separada do spot | F2 E8: a decisão 8 quarentena o binomial — a família decisória passa a ser m (só R1), mas a correção aplicada continua ×2m (2× mais conservadora); impacto real (m=15, N=10.000): p bruto 0,0004 → ×30 = 0,012 (reprova) vs ×15 = 0,006 (aprova) | **Não resolvida.** Falta: decisão explícita antes do congelamento — (a) família decisória é m (R1 apenas), justificando por que um p-valor calculado e registrado não conta como tentativa; ou (b) manter 2m como conservadorismo deliberado, registrando o preço. |
| DV-9 | Piso SAMP-1 para binárias | B2 §4: piso recomendado 5 (spot, refeito sem binomial); F5 §7.3: "a reavaliar para binárias, onde n cresce rápido mas meses não" | F2-N-BIN-11: pisos em trades insuficientes — detectar 58% vs 55,6% com poder 80% exige ~2.700 apostas independentes, não 30; pisos devem ser em apostas independentes e cobertura temporal efetiva | **Não resolvida.** Falta: análise de poder refeita para Bernoulli (U06) e decisão sobre pisos binários (apostas independentes + dias distintos + densidade por mês) antes da fase B3. |
| DV-10 | Suíte de testes: 580/580 vs 571/580 | Relatório da Fase 3: 580/580 | Diagnóstico (B1 §6): 571/580 numa cópia sem `storage/` — 9 erros por dados reais ausentes, 2 deles lendo o holdout; F2 cita 571/580 sem re-executar; F3 não re-executou a suíte | **Não resolvida.** Falta: execução controlada da suíte com o ambiente declarado, separando os 2 testes que leem o holdout, para estabelecer o número de referência. Até lá, "580/580" é o número declarado da Fase 3 e "571/580" é a medição conhecida numa cópia sem `storage/` — não são o mesmo número nem se contradizem diretamente (ambientes diferentes). |
| DV-11 | Brapi 1m: existe ou não? | Código (`data/brapi.py:44`): `interval` aceita só `1d/1wk/1mo` — não há intraday (F1-NB-03) | Descrição do MCP Brapi: parâmetro `interval="1m"` listado (F5 §6); cobertura e limites a verificar | **Não resolvida.** Falta: teste direto na fase B0 — pedir 1m de PETR4 com `range` crescente e registrar o que volta. Se o limite for 7 dias, Brapi M1 está descartada como histórico. O desenho não depende do resultado (universo inicial não inclui B3). |
| DV-12 | Yahoo 1m: lookback de 7 dias ou ~30 dias? | F5 §6 (verificado em 3 fontes): 1m ≈ 7 dias | F4 D3: Yahoo "só entrega 1m por ~30 dias" | **Divergência de número, acordo de conclusão.** Ambos concordam que o Yahoo M1 é insuficiente para histórico profundo e não serve como base de validação. Falta: verificação direta (ou aceitar o valor mais conservador, 7 dias) na fase B0; o número exato não muda nenhuma decisão (Yahoo M1 segue rejeitado como fonte de histórico). |
| DV-13 | E3: "confirmado" (F3) vs "refutado como defeito de código" (F2) | F3: E3 CONFIRMADO (importante, nível de decisão) — arredondamento não decidido, fração não-monotônica | F2 R-01: E3 REFUTADO como problema de código — a opção B não existe em código; o problema real é anterior (decisão não implementada) | **Substância acordada, rótulo divergente.** Ambos concordam: a decisão 6 não foi implementada e o arredondamento não está especificado. Falta: implementar a opção B com a regra de arredondamento registrada (ceil vs floor) — ver C-23 e REF-A. |
| DV-14 | Walk-forward M1: 484 vs ~483 janelas | F1-NB-06: 484 janelas (cálculo `floor((1051200-250-4320-2160)/2160)+1`) | F3-NB-14: "~483 janelas" | **Resolvida por cálculo nesta consolidação:** `floor(1044470/2160) = 483`, `+1 = 484`. F3 contou o piso sem o `+1` (ou arredondou). O valor correto é 484 com a fórmula do lab; a diferença de 1 janela não muda nenhuma conclusão (ordem de grandeza: centenas). |
| DV-15 | Rascunho 01: 22 vs 24 itens re-verificados | F1 resumo executivo: "22 itens re-verificados, 21 confirmados integralmente e 1 confirmado no risco" | F1 §1 e §4: 24 re-verificados (23 confirmados + 1 parcial — E11); a tabela §1 lista 24 itens (4 + 16 + 4) e a contagem §4 (8 + 25 + 8 = 41) confere com 24 + 17 novos | **Inconsistência interna do rascunho 01; adotado 24.** O número 22 do resumo não confere com a tabela do próprio documento. Adotado nesta consolidação: 24 re-verificados (23 confirmados + 1 parcial). |
| DV-16 | M11/M12: gravidade menor (F2) vs importante (F3) | F2: M11 e M12 classificados como menores (latentes; o seletor falha fechado corretamente) | F3: M11 e M12 listados entre os importantes (itens 12–13 da tabela 2.1) | **Divergência só de rótulo; defeito idêntico.** Adotada a gravidade menor (F2) em §2.1 (C-55/C-56), com o registro desta divergência. Não muda nenhuma solução. |
| DV-17 | Rascunho 02: 31 vs 32 itens confirmados | F2 resumo e tabela de contagem: "31 confirmados" | F2 §A.1: lista 31 itens nomeados (B5…NMONTHS) e acrescenta F-R1-5 "com nuance" — 32 itens nomeados ao todo | **Ambiguidade de contagem; adotado 32 itens nomeados.** F-R1-5 (derivação de seed acopla N) é um item confirmado com nuance e entra na união de §2.1 como C-62. A contagem total de conhecidos (80) não depende desta escolha, porque F-R1-5 é contado uma vez em qualquer caso. |

**Conflitos que NÃO consegui reconciliar nem registrar como divergência:** nenhum. Todos os conflitos encontrados entre os 5 rascunhos foram registrados acima (DV-1 a DV-17) ou resolvidos com evidência citada (DV-1, DV-2, DV-14, DV-15). Restam como pendentes (não como conflitos irreconciliáveis) as decisões listadas no fecho.

---

# Fecho

## O que foi resolvido nesta missão

- **Auditoria (Etapa 1) concluída e consolidada:** 80 problemas conhecidos re-verificados e confirmados (63 da Etapa 1 + 17 E1–E17), 47 problemas novos únicos para o objetivo binárias (deduplicados a partir de 61 relatados), 5 itens refutados com evidência — total: 127 problemas únicos na lista final (§2), com gravidade, arquivo, evidência, consequência e solução recomendada em cada um.
- **Classificação de reuso (Etapa 2) consolidada:** 75 itens (19/36/5/15), com dependências, riscos e custos; 10 componentes novos; 7 armadilhas; os 7 itens "a confirmar com a auditoria" resolvidos (4 respondidos — 2 integralmente, 2 parcialmente — e 3 permanecem pendentes: R-5, R-6, R-7 parcial).
- **Desenho (Etapa 3) consolidado:** 13 componentes com entradas/saídas e tipo de reuso; 10 regras fundamentais; fluxo completo em ASCII; estrutura de pastas; responsabilidades por módulo; tecnologias justificadas com rejeições registradas; estratégia de dados e validação (fontes M1 verificadas, congelamento, pré-registro, forward, holdout, Fase 4 spot SUSPENSA); plano B0–B6 com pré-requisitos; critérios objetivos por fase; riscos e desconhecidos ordenados.
- **Matemática do payout verificada por recálculo:** p\* = 1/(1+payout) — 70% → 58,8%; 80% → 55,6%; 85% → 54,1%; 90% → 52,6%; 95% → 51,3% (todos conferem; ver Apêndice B).
- **Fase 4 spot:** status declarado — SUSPENSA, não cancelada, com o que é aproveitado e o que é incompatível (§9.5).

## O que continua pendente (decisões para Atlas/Kauã)

1. **Aprovação desta proposta** (ou revisão) — sem ela, nada da fase B0 começa.
2. **Escopo do universo binário inicial** (N-03, DV-7): só cripto M1 (BTC/ETH) ou incluir EUR/USD via Dukascopy; B3/FIIs fora até prova em contrário.
3. **Textos das 14 erratas B5 e texto substituto do critério B5** (DV-2) — aguardam aprovação; sem elas, a fase B0 não fecha.
4. **N do R1** (DV-5): 10.000 vs 100.000, e se o R1 binário será reformulado.
5. **Bootstrap binário** (DV-6): manter blocos mensais vs blocos por escala de dependência.
6. **Família decisória** (DV-8): m vs 2m.
7. **Piso SAMP-1 binário** (DV-9) e limiares M1 (salto, divergência, latência) — valores propostos como ponto de partida calibrável, não como constantes finais.
8. **Valores propostos do desenho** (F5 §13): tie rule padrão (`reembolso`), margem de segurança (2 pp), stake inicial (`f = 1%`), perda diária máxima (3 stakes), circuito (4 perdas consecutivas), simultaneidade (3 trades / 2 por ativo), expirações a comparar (5/10/15 min, 15 min como principal), tabelas próprias `binary_*`, Parquet + pyarrow, scikit-learn isolado, teste Brapi M1, gate de ativação da camada 13.
9. **52 decisões P-01–P-52 da Etapa 3** (spot) — pendentes em paralelo; o plano da Fase 4 spot fica em suspenso sob o novo objetivo.
10. **Destino dos testes que leem o holdout e do script de freeze** (E12, R-5).
11. **Decisões humanas pendentes da classificação** (F4 §7): portões do bootstrap em M1, N do R1, regra de arredondamento do WF proporcional (E3), família decisória m vs 2m (E8), limiares do monitor (U11), mecanismo de âncora externa (U13), destino dos testes do holdout (E12), critérios binários do seletor.

## O que permanece intacto no ORION

- **Nenhum código, teste, dado ou documento existente foi alterado** (exceto a criação deste arquivo). Nenhum commit. O holdout não foi aberto. O banco real só foi lido em `mode=ro`.
- **O sistema spot permanece como está em HEAD `104bc33`:** 21.923 linhas append-only íntegras, cadeia de hashes íntegra, seletor 7/7 `ficar_de_fora`, `risk/` isolado, governança, biblioteca e contratos intactos. O histórico spot é preservado como arquivo auditável — não migrado, não reetiquetado, não usado como treino ou evidência para binárias.
- **A Fase 4 spot não foi apagada:** suspensa, retomável do ponto em que parou se o objetivo binário for abandonado.

## Existe bloqueador técnico para começar o desenvolvimento do novo ORION?

**Sim — mas nenhum deles impede começar a fase B0; todos são pré-requisitos dela, não impedimentos do projeto.** Os bloqueadores técnicos para o desenvolvimento binário, em ordem de destrave (F1):

1. **Decisão de escopo** (N-03) — sem ela, não se sabe o que coletar.
2. **Modelo binário** (N-04a/N-04b) — sem contratos e sem motor de payoff/expiração, não há o que implementar.
3. **Lab travado em M1** (N-01) + **identidade sem parâmetros** (C-08/E1) — nenhuma avaliação M1 roda sem corrigir os dois.
4. **Coleta M1 sem resume** (N-02) — sem ela, não há dados para validar.
5. **B5 sem errata** (C-01) — o motor não pode ser reusado antes da correção.

**Nenhum desses bloqueadores é estrutural** (nenhum exige reescrever a memória, os contratos-mecanismo, a governança ou a biblioteca — as partes mais sólidas do sistema, que reaproveitam diretas). O primeiro veredito estatístico binário, porém, só existe ~12 meses após o congelamento forward — o calendário é o bloqueador que nenhuma engenharia remove.

---

# Apêndice A — Contagem auditável (grep/contagem direta)

**Novos por auditor (bruto):** F1: 17 (NB-01–NB-17); F2: 24 (N-BIN-01–N-BIN-24); F3: 20 (NB-01–NB-20). Total bruto: 61.

**Fusões aplicadas (9 fusões, 14 itens absorvidos):**
| Entrada final | Fontes fundidas |
|---|---|
| N-01 | F1-NB-01 + F3-NB-03 + F2-N-BIN-08 |
| N-04a / N-04b | F1-NB-04 (dividido em 2) + F3-NB-01 + F3-NB-02 + F2-N-BIN-02 + F2-N-BIN-03 |
| N-12 | F1-NB-06 + F3-NB-14 + F2-N-BIN-09 |
| N-14 | F1-NB-08 + F3-NB-17 |
| N-15 | F1-NB-09 + F2-N-BIN-22 |
| N-17a / N-17b | F1-NB-11 (dividido em 2) + F2-N-BIN-12 + F2-N-BIN-13 + F3-NB-13 |
| N-09 | F2-N-BIN-07 + F3-NB-06 |
| N-26 | F2-N-BIN-10 + F3-NB-12 |
| N-22 | F2-N-BIN-24 + F3-NB-08 |

61 brutos − 14 absorvidos = **47 únicos** (11 bloqueadores, 27 importantes, 9 menores).

**Conhecidos (união):** F3 confirmou 72; F1 acrescenta 5 fora da área de F3 (T1, ADX, warm-up divergente, PROV, DEP); F2 acrescenta 3 fora da área de F3 (WF-1, F-R1-5, NMONTHS). 72 + 5 + 3 = **80** = 63 (Etapa 1) + 17 (E1–E17).

**Verificação por contagem direta neste documento:** as entradas N-01–N-45 (com N-04 e N-17 desdobrados em a/b) somam 47; as entradas C-01–C-80 somam 80; as entradas REF-A–REF-E somam 5; as entradas DV-1–DV-17 somam 17.

# Apêndice B — Verificação da matemática do payout (recálculo)

Fórmula: `p* = 1 / (1 + payout)`. Recalculado nesta consolidação (Python, precisão dupla):

| Payout | Cálculo | Resultado | Valor no desenho | Confere? |
|---|---|---|---|---|
| 60% | 1/1,60 | 62,5000% | 62,5% | Sim |
| 70% | 1/1,70 | 58,8235% | 58,8% | Sim |
| 75% | 1/1,75 | 57,1429% | 57,1% | Sim |
| 80% | 1/1,80 | 55,5556% | 55,6% | Sim |
| 85% | 1/1,85 | 54,0541% | 54,1% | Sim |
| 90% | 1/1,90 | 52,6316% | 52,6% | Sim |
| 95% | 1/1,95 | 51,2821% | 51,3% | Sim |

Verificações adicionais recalculadas: PF > 1,2 a payout 80% ⟺ p > 1,2/(1,2+0,8) = 60,0% (confere com F2-N-BIN-06); Kelly `f* = (0,60×1,80 − 1)/0,80 = 10,0%` (confere com F5 §7.5); WF M1 com default 4320/2160 em 2 anos: `floor((1051200−250−4320−2160)/2160)+1 = 484` janelas (confere com F1; F3 registra "~483" — ver DV-14); coleta M1 2 anos: 1.051.200/300 = 3.504 requisições (confere com F1); 1 ano de M1 cripto = 525.600 candles (confere).

# Apêndice C — Glossário mínimo

- **p\***: taxa mínima de acerto para expectativa positiva, `1/(1+payout)`.
- **AGUARDAR**: decisão default do motor binário — não operar, com motivo registrado do vocabulário fechado.
- **B5**: defeito do motor de aprendizado — afirmar "com evidência de vantagem" sem intervalo de confiança.
- **ctx-v1 / ctx-bin-v1**: versão congelada do descritor de contexto (spot / binário).
- **E1–E17**: 17 erros encontrados pela Revisão Integrada da Etapa 3.
- **FAM-1 / R-FAM**: família de múltiplas tentativas não única na prática; regra única: m=14 nas erratas/histórico, m=15 para decisões futuras.
- **Holdout**: trecho final reservado, nunca usado em desenvolvimento nem calibração, aberto só por aprovação com consumo registrado. O holdout spot atual está parcialmente exposto (H1) e não pode ser reusado como holdout binário.
- **M1**: granularidade de 1 minuto; granularidade inicial de decisão do novo ORION.
- **Tie rule**: regra de desempate (empate = reembolso, recomendado — a verificar por corretora).
- **U01–U20, T1–T5, F-R1-1–F-R1-7**: identificadores de achados dos documentos-base (Diagnóstico, Plano, Revisão Integrada), citados onde os rascunhos os referenciam.

*Fim do documento. RASCUNHO — PROPOSTA, NÃO APROVADA. Nada foi implementado, nada foi commitado, o holdout não foi aberto.*
