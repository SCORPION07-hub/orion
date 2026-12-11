# Etapa 2 — Plano de atualização do ORION

> **RASCUNHO — plano, sem implementação.** Documento da Etapa 2 da missão de
> atualização, correção e evolução (08/12/2026). Nada aqui foi implementado:
> nenhum código, teste ou dado foi alterado para escrevê-lo, nenhum commit foi
> feito, o banco real não foi escrito e o holdout não foi aberto. Este arquivo é
> o rascunho para revisão — a implementação só começa após a revisão do Atlas
> (Etapa 3) e as decisões humanas listadas na §8.
>
> **Base:** `docs/DIAGNOSTICO_ATUALIZACAO_ORION.md` (HEAD `4471584`, 63 problemas:
> 11 bloqueadores, 31 importantes, 21 menores; 20 upgrades U01–U20; §5 os 14
> aprendizados do B5; §8 as 6 decisões humanas imediatas),
> `docs/FASE4_ARQUITETURA_TECNICA.md` (critérios A1–A12/R1–R4, §9.5 as 14 decisões
> da Fase 4) e `docs/DIAGNOSTICO_FASE3.md`.
>
> **Regras da missão (valem para o plano e para a implementação):** nada de
> enfraquecer critérios estatísticos para facilitar aprovações; holdout
> permanentemente fechado; sem dinheiro real, sem corretoras, sem ativação
> automática de estratégias; contratos só mudam com justificativa e documentação;
> toda alteração rastreável e reversível; nenhuma aprovação automática.

## 0. Como ler este plano

**O que este plano é.** A consolidação de quatro rascunhos de especialistas
(somente leitura), todos escritos em 08/12/2026:

- `01_cadeia_estatistica.md` — cadeia estatística: 14 problemas, 7 upgrades.
- `02_integridade_memoria_dados.md` — integridade, memória e dados: 25 problemas,
  4 upgrades.
- `03_ciclo_aprendizado.md` — ciclo de aprendizado e arquitetura: 24 problemas,
  9 upgrades.
- `04_sequenciamento.md` — mapa de dependências, ordem segura por fases, decisões
  humanas, o que fica fora e conflitos resolvidos.

Os rascunhos-fonte estão em `/tmp/plano_atualizacao/` (não versionados). As §3 e §4
deste documento reproduzem o conteúdo dos três primeiros rascunhos; as §5 a §10 e o
Apêndice A reproduzem o quarto. **Referências internas do tipo "01 §1.x", "02 §2" ou
"03 §1" apontam para esses arquivos-fonte**, não para as seções deste documento.

**Contagens (conferidas por grep nos rascunhos e neste documento).**

| | P0 | P1 | P2 | Total |
|---|---|---|---|---|
| Problemas (63) | 14 | 33 | 16 | 63 |
| Upgrades (20) | 1 (U17) | 13 | 6 | 20 |

Severidades do diagnóstico, para referência: 11 bloqueadores, 31 importantes,
21 menores. Prioridade não é severidade: **P0** = trava a próxima fase;
**P1** = deve entrar nesta rodada; **P2** = pode ir depois. Quatro itens têm
prioridade acima da severidade, com justificativa registrada na §7.3: G1
(importante, P0), I15 (importante, P0), PF-None (importante, P0) e PF-inf
(menor, P1).

**Caminho crítico (uma frase):** a decisão humana DH-§8.4 (alfa e N do R1)
destrava FAM-1/U17, que destrava SEL-1 (via WF-1) e SEL-2, que destravam
U04/SEL-MIX, que destravam EVO-2, que destrava U08 — oito elos em série, nenhum
paralelizável. Ver §5.4.

**Cobertura de critérios objetivos: 62/63.** Cada problema tem, na §3, uma condição
verificável de resolução (teste a criar/passar, consulta ou comportamento
observável). A única exceção é **BIN-1 (parcial)**: a quarentena do binomial é
verificável (rótulo + guarda de leitura + testes), mas nenhuma hipótese nula
alternativa foi proposta em nenhum documento lido — o gap está registrado como
aberto na §3.1 (BIN-1) e na §10.2 (A6), sem inventar um nulo. Nada mais ficou sem
critério objetivo.

**Nenhuma decisão humana foi tomada neste plano.** Onde falta decisão, o item fica
bloqueado e a decisão está listada na §8, ordenada por "trava o quê". As 7
reordenações em relação à sugestão de fases da tarefa estão justificadas no início
da §6 (R1–R7).

**Convenção de decisão:** `DH-§8.n` = diagnóstico §8; `DH-F4.n` = Fase 4 §9.5 nº n.

## 1. Os 63 problemas — tabela-mestre

Impacto, risco, dependências e arquivos são resumos do texto integral de cada
problema na §3 (que prevalece em caso de divergência). Fases: A = fundações /
integridade; B = núcleo estatístico; C = consistência do ciclo de aprendizado;
D = dados e governança; E = upgrades; F = documentação, testes, desempenho e
higiene. G1 e BORDA são divididos entre duas fases (ver §6).

| ID | Severidade | Pri | Fase | Impacto | Risco da correção | Depende de | Arquivos |
|---|---|---|---|---|---|---|---|
| FAM-1 | bloqueador | P0 | B | significâncias passadas podem estar erradas (V2 corrigida com m=1 contra m=14 das demais, 15× mais leniente) e novas afirmações herdam o erro. | alto. O que pode quebrar: (a) significâncias já registradas mudam de estado após recorrigição (ex.: MACD BTC 1h, R1 bruto 0,2517 → corrigido 1,0, já gerou as 2 hipóteses motoras); (b) nova tabela app… | decisão humana **DH-§8.4 / DH-F4.5** (alfa 0,01/0,04 e tabela nova — é a mesma decisão que autoriza o U17); depende do reparo de **A7-1** para que o piso do R1 não torne a família corrigida insatisfa… | `learning/lab.py`, `learning/selector.py`, `learning/engine.py`, `learning/evolution.py`, `strategies/metrics.py`, `scripts/reevaluate_lab.py`, `scripts/run_exp2.py` (citado no diagnóstico como `run_… |
| A7-1 | bloqueador | P0 | B | a Fase 4 promete um veredito que o código não pode dar (piso 1/1001 → p corrigido mínimo 2m/1001 = 0,0280 para m=14, acima do A7 de 0,01). | médio. O que pode quebrar: (a) aumentar N muda a derivação de seed (`lab.py:377`: `r1_seed = seed_base + offset * r1_n_sims`) — todos os p-valores R1 passados mudam e precisam ser reexecutados e regi… | decisão humana **DH-§8.4** (Atlas decide entre as 3 opções antes do congelamento) e **DH-F4.5** (pisos A4/A6 e repartição de alfa). Depende de **FAM-1** (o m real entra no piso) e de **U17** (o m dec… | `strategies/r1.py` (nº de simulações), `learning/adapters.py`, `learning/lab.py` (`LabConfig.r1_n_sims`, hoje default 1000 em `lab.py:119`), docs Fase 4 (A7, §4.5.3, §8.1). |
| SEL-1 | bloqueador | P0 | B | qualquer decisão que use o critério 4 do seletor está errada no segmento de 4 anos. | médio. O que pode quebrar: (a) `==` → `>=` afrouxa a proporção mínima (4/6 = 67% vira 4/14 = 29%) — é afrouxamento de critério e precisa ser reconhecido como tal; (b) janelas fixas mudam `walkforward… | decisão humana **DH-§8.5** (reparo a escolher antes que qualquer decisão forward use o critério). Depende de **WF-1** (a aritmética correta por timeframe/ano-calendário precisa estar documentada ante… | `learning/selector.py` (`MIN_WF_WINDOWS = 6`, `selector.py:33`, `:242` `wf_windows == MIN_WF_WINDOWS`), docs Fase 4 (§8.1 A8, §8.5). |
| COST-1 | importante | P1 | B | todos os números decisórios dependem da hipótese exata (0,1%/5 bps); A6 não é executável hoje. | médio. O que pode quebrar: (a) segunda rodada por avaliação triplica o custo computacional do lab (mitigar com U12, cache); (b) `LabConfig` tem custo único fixo (`lab.py:114-115`) — estender o config… | decisão humana **DH-§8.6 / DH-F4.6** (custos B3/FIIs: emolumentos ~0,03%, slippage 10 bps; tratamento de proventos) — sem `forward_costs_v1` congelado não há o que sensibilizar; **DH-F4.5** (A6: cust… | `learning/lab.py`, `learning/selector.py`, `core/contracts.py`, docs Fase 4 (§3.4, §8.1 A6). |
| SEL-2 | bloqueador | P0 | B | a Fase 4 prevê reprovação como resultado possível, mas não há caminho de código que a produza. | médio. O que pode quebrar: (a) novo `check_criteria_forward` pode divergir de `check_criteria` (duas implementações do seletor) — mitigar reutilizando os predicados por critério; (b) mapear `reprovar… | **SEL-1** (critério de estabilidade), **A7-1** (limiares R1 dependem do reparo do piso), **FAM-1** (R1 corrigido depende da família), **PF-3/PF-inf** (R2 usa PF; PF precisa de semântica única), decis… | `learning/selector.py` (novo `check_criteria_forward`), docs Fase 4 (§8.2, §4.8). |
| BIN-1 | importante | P1 | B | métrica complementar enganosa (60 vitórias de +1% e 40 derrotas de −3% dão expectância −0,6%/trade com `binomial_pvalue(60,100)=0,0284`); win rate e expectância se desacoplam com payoff assimétrico e… | baixo. O que pode quebrar: quase nada — a quarentena é documentação + guarda de leitura; o risco está em *não* fazer: alguém citar o binomial como evidência. Remover o cálculo quebraria compatibilida… | nenhuma técnica. Depende de proposta futura de hipótese nula adequada (gap aberto — ver §3.1); essa proposta, quando existir, precisa de pré-registro e decisão humana antes de qualquer uso decisório.… | `strategies/metrics.py` (`binomial_pvalue`, `:222`, `compute_metrics:297`), `learning/adapters.py` (`:65`, mapeamento), `core/contracts.py`, docs Fase 4 (§4.5.3, que admite a limitação sem resolvê-la… |
| WF-1 | importante | P1 | B | o doc diz "≈48 anos para 1d" mas 1d B3 exige 69,6 anos (só vale a 365 dias/ano); e os blocos repartem trades de um único backtest global — testam consistência do resultado, não do processo de geração… | baixo. O que pode quebrar: é correção de documentação + desenho de critério; o risco é *conceitual*: se A8 for mantido como "substituto" do WF sem registrar a perda metodológica, decisões futuras her… | **SEL-1** (a decisão do reparo do `== 6` precisa da aritmética correta); **SEL-2** (A8/R4 usam blocos — a semântica "sem avaliação" vs. "falha" precisa estar definida); decisão humana **DH-F4.5** (ap… | docs Fase 4 (A8, §4.5/§8 — a aritmética por mercado: BTC 1h 2,00 anos; 1d cripto 48,0 anos; 1d B3 69,6 anos); futuro `check_criteria_forward` em `learning/selector.py` (SEL-2); `strategies/walkforwar… |
| NMONTHS | menor | P2 | A | a docstring diz "12 meses completos" mas o código aceita qualquer mês com ≥1 trade (12 meses esparsos em 4 anos passam o portão); a média reamostrada é ponderada por trades, não por meses; trade de 3… | baixo. O que pode quebrar: mudar a *definição* (em vez da docstring) mudaria `n_months` de avaliações existentes e o portão do bootstrap — por isso o reparo é só documentação + teste de definição, sa… | nenhuma de outros problemas; decisão humana só se for proposta mudança de definição (não proposta aqui — sinalizar como decisão em aberto, não tomar). | `strategies/bootstrap.py` (docstring de `block_bootstrap_expectancy`, `:28-70`), `learning/lab.py:391` (mês = `entry_time.strftime("%Y-%m")`), docs Fase 4 (A2). |
| M13 | importante | P1 | A | propriedade verificada manualmente (duas execuções → dicts idênticos, sha256 `91607e09293753bd`) pode regredir silenciosamente numa mudança futura. | baixo. O que pode quebrar: teste com a configuração de produção (seed 7, 10.000 resamples) é mais lento que o sintético atual (seed 42/200 resamples) — medir o tempo e, se necessário, isolar o teste… | nenhuma de outros problemas; pré-requisito da correção **B5** (Fase 4 §4.1.3 teste (b) já exige este teste — coordenar para não duplicar). | `tests/test_exp0_bootstrap.py` (`:28` só fixa seed 42/ 200 resamples em sintético). |
| BORDA | importante | P1 | A/B | a fronteira não tem teste; sem teste de truncamento, o pacote pode perder o resumo sem ninguém notar. | baixo. O que pode quebrar: o teste de borda precisa de dados sintéticos com timestamps ao redor do congelamento — se usar dados reais, esbarra no holdout (proibido); o teste de truncamento depende de… | **F4-BASE** (fora deste escopo — `montar_pacote.py`/`verificar_pacote.py` ainda não existem) para a metade de truncamento; **SEL-2**/motor forward para a fronteira de avaliação. A metade de congelame… | `tests/` (novos arquivos; zero ocorrências de "congelamento" em `tests/` hoje); futuro `scripts/montar_pacote.py`. |
| R1-DOC | menor | P2 | F | quem lê a docstring não sabe que o p-valor é de cauda superior unilateral. | baixíssimo. O que pode quebrar: nada — mudança só de texto. | nenhuma. | `strategies/r1.py:84-90` (`r1_pvalue`, docstring "Valor-p do R1: (1 + simulações >= observado) / (1 + total)"). |
| PF-3 | importante | P1 | B | `strategies/metrics.py:89-100` retorna `inf` sem perdas; `learning/engine.py:63-88` `_cell` retorna `None` (a docstring diz "mesma definição" — falso); `learning/selector.py:105-115` retorna `inf`; o… | médio. O que pode quebrar: (a) unificar muda valores de PF em células já gravadas (as que tinham `None` por ausência de perdas passam a `inf` ou vice-versa) — os registros gravados não são reescritos… | correção **B5** (outro escopo — `_verdict` e `_global_confidence` leem PF); **PF-inf** (a semântica de `inf` no critério 2 é decidida junto); **SEL-PF** (fora deste escopo — o PF de regime do seletor… | `strategies/metrics.py`, `learning/engine.py`, `learning/selector.py`. |
| PF-inf | menor | P1 | B | uma combinação sem nenhuma perda observada passa o critério de PF como se tivesse PF alto. | baixo-médio. O que pode quebrar: endurecer o critério 2 para `inf` (ex.: exigir n mínimo maior, ou tratar `inf` como "sem informação sobre perdas") pode reprovar células que hoje passam — nenhuma apr… | **PF-3** (a semântica de `inf` é decidida lá); correção **B5** (outro escopo — `_verdict` também trata `PF is None or > 1`); decisão humana **DH-F4.5** (aprovar os critérios do seletor, incluindo o t… | `learning/selector.py:218-222` (critério 2: `profit_factor is not None and profit_factor > MIN_PROFIT_FACTOR` — `inf > 1,2` é `True`). |
| I13 | importante | P1 | A | 4 causas distintas devolvem o mesmo `None` indistinguível (<12 meses; listas com tamanhos diferentes; `ci` inválido; sem trades); o motivo da ausência nunca é registrado. | baixo-médio. O que pode quebrar: (a) `bootstrap_eval` é usada em `lab.py:393` — mudar seu contrato de erro muda o comportamento do lab para entradas inválidas (por desenho: erro de programação deve f… | correção **B5** (outro escopo — Fase 4 §4.1.3 já desenha `bootstrap_eval_detailed` com `BootstrapOutcome`; este item é a execução desse desenho no `adapters.py`); **NMONTHS** (o `n_months` devolvido… | `learning/adapters.py:194-219`. |
| N1 | bloqueador | P0 | A | o SQLite grava `-0.0` como `0.0` em REAL, mas o JSON canônico distingue os dois, então a verificação de integridade falha por divergência de `record_hash`. | baixo. Normalização canônica é puramente aditiva no caminho de escrita/verificação; o que pode quebrar são testes que afirmem o valor literal `-0.0` em algum campo persistido (devem ser enumerados, n… | nenhuma correção antes; nenhuma decisão humana. | `core/memory.py` (`_normalize`, linhas 792–846 — o ramo `isinstance(value, float)` hoje devolve o valor sem normalizar o sinal de zero) e `core/contracts.py` (`_canonical_value`, linhas 114–152 — sem… |
| H1 | bloqueador | P0 | D | o script que gerou as 21.923 linhas lê o período de 4 anos e divide o desenvolvimento sem aprovação nem consumo, contornando a governança de acesso ao holdout. | médio. Fechar o caminho pode quebrar os scripts de diagnóstico e o teste de regressão que dependem de `history_4y/`; o que pode quebrar é a reprodutibilidade dos resultados EXP-1/EXP-2 se o acesso pa… | decisão humana **D-§8-3** (obrigatória antes de qualquer correção); G-LUFFY (o gate que autoriza o trabalho); F4-BASE (o desenho do caminho forward substitui o caminho de carga). | `scripts/primeira_carga_fase3.py:240-244` (`period="4y"` + `split_development` direto), `scripts/reevaluate_lab.py:154`, `scripts/diagnose_regime.py:68,127`, `scripts/diagnose_macd_1h.py:172`, `tests… |
| G-LUFFY | bloqueador | P0 | A | 9 menções em `docs/FASE4_ARQUITETURA_TECNICA.md:59, 557, 627, 644, 661, 695, 707` e `docs/RELATORIO_FASE3.md:299` condicionam experimentos forward, revisão final e entrega ao veredito favorável do Lu… | baixo. É alteração documental; o que pode quebrar é deixar uma menção residual ao Luffy como gate (auditoria futura leria o doc errado) — mitigar com busca exaustiva por "Luffy" após a edição. | decisão humana **D-§8-1** (substituir o gate morto) e **F4-§9.5-2** (veredito do Luffy sobre a Fase 3 e o que fazer se reprovar por mérito); nenhuma correção de código antes. | `docs/FASE4_ARQUITETURA_TECNICA.md` (§1.4, §9.1, §9.3 item 5, §9.5 nº 2 e demais menções), `docs/RELATORIO_FASE3.md:299`. Nenhum arquivo de código: verificado que não há gate do Luffy em `learning/`,… |
| F4-BASE | bloqueador | P0 | A | não existem `storage/forward/`, `evidencias/`, `docs/CONVENCOES_CONTAGEM.md`, `scripts/montar_pacote.py`, `scripts/verificar_pacote.py`, nem `segment="forward"` no código; o `.gitignore` ignora `stor… | baixo. É criação de base (diretórios, docs, scripts novos), sem tocar em código existente; o que pode quebrar é versionar dado errado por engano se a exceção do `.gitignore` for ampla demais (mitigar… | G-LUFFY (a base só é criada após o gate ser substituído); decisões humanas **F4-§9.5-7** (instantes de congelamento), **F4-§9.5-8** (versionamento de `storage/forward/`), **F4-§9.5-9** (hospedagem do… | criar `storage/forward/` (com `lotes/`), `evidencias/`, `docs/CONVENCOES_CONTAGEM.md`, `scripts/montar_pacote.py`, `scripts/verificar_pacote.py`, `scripts/verificar_preparacao_fase4.py` (gate G4.1, F… |
| D2/I7 | importante | P1 | A | `docs/PROVA_ANCORA_EXTERNA.md` lista 3 checkpoints e hashes `b66c5aee…`/`94c7032f…`, mas o estado atual tem 4 checkpoints e hashes `91b2d120…`/`1686131d…`. | baixo. É regeneração documental por script; o que pode quebrar é a atestação ficar desatualizada de novo na próxima publicação (mitigar com a regeneração automática no gate G4.1 — ver F4-BASE). | M4 (o manifesto/espelho precisam estar consistentes antes de atestar); M10 (o nome correto "espelho local" entra na atestação); nenhuma decisão humana (a regeneração automática já é desenho da Fase 4… | `docs/PROVA_ANCORA_EXTERNA.md` (linhas 3, 27–30 conferidas: data 07/12/2026, hashes antigos), `scripts/verificar_ancora.py` (já existe; deve passar a regenerar/falhar se desatualizado), processo de p… |
| D6 | importante | P1 | A | o banco real tem 17 tabelas e 21.927 linhas totais, mas 15 tabelas append-only somam 21.923; sem convenção declarada, as duas contagens parecem contradizer-se. | baixo. Só documentação + script de verificação; nada no banco muda. | M6/D8 (o manifesto precisa declarar `coverage`/`tables_covered` para a contagem dupla fazer sentido); F4-BASE (o doc é criado como parte da base). | criar `docs/CONVENCOES_CONTAGEM.md` (não existe hoje); alterar o script de verificação (o que imprime a contagem — a criar ou o existente em `scripts/`, a identificar na implementação) para imprimir… |
| G1 | importante | P0 | A/B | nenhum código de produção chama `require()`/`guard_*` fora de `core/`; `learning/lab.py:run_experiment` e `learning/engine.py` gravam sem checar aprovação. | médio. Impor o guard pode quebrar fluxos legítimos que hoje gravam sem aprovação (carga inicial, reexecuções, testes); o que pode quebrar são os scripts existentes que chamam `run_experiment`/`learn(… | nenhuma correção antes; decisão humana: confirmar que o escopo `experimento` passa a ser exigido em produção (é aplicação de regra já desenhada, não criação de regra nova — mas a enumeração dos chama… | `learning/lab.py` (`run_experiment`, linha 240), `learning/engine.py` (`learn()`), `core/governance.py` (`require`, linha 108; `guard_*`, linhas 147–181). |
| T1 | importante | P1 | D | `learning/lab.py:333-340` usa o manifesto só na identidade uuid5 do experimento; 0 ocorrências de "manifest" em `experiments`/`evaluations` no banco; `MarketBar.manifest_ref`/`SeriesManifest` (C1) nu… | médio. Persistir o manifesto exige decidir onde (campo novo em tabela nova vs. `result_summary` — ver abaixo); o que pode quebrar é a identidade determinística do experimento se o descritor mudar (a… | Q1, Q2, GAPS, PROV (o manifesto só vale se carregar qualidade/proveniência); D6 (a convenção de contagem do manifesto); nenhuma decisão humana (a Fase 4 §3.1 já desenha `data_manifest_ref` obrigatóri… | `learning/lab.py` (linhas 333–340, `_manifest_from_df` linha 179, `_descriptor` linha 154–169), `core/contracts.py` (`SeriesManifest`, `MarketBar.manifest_ref`, `EvaluationRecord` — emenda aditiva `d… |
| N2 | importante | P1 | A | `TypeError: Object of type timedelta is not JSON serializable` em `core/contracts.py:_canonical_value` (o `.item()` não tem ramo para timedelta). | baixo. Adicionar um ramo de conversão (timedelta → ISO 8601 / total de segundos, a definir) é local; o que pode quebrar é a escolha do formato divergir entre `_canonical_value` e `_normalize` (os doi… | N1 (a mesma função `_canonical_value` é alterada; fazer as duas correções no mesmo commit de correção, com testes separados). | `core/contracts.py` (`_canonical_value`, linhas 114–152; o ramo numpy `.item()` está nas linhas 133 e seguintes). |
| Q1 | importante | P1 | D | `storage/history/coinbase/BTC_1h.csv` tem 10 candles com volume 0 (2025-10-25 16:00–20:00 UTC e 2026-05-08 02:00–06:00 UTC); o bloco de out/2025 está na janela dev; `data/history.py:156-157,201-202`… | médio. Sinalizar/bloquear volume zero muda resultados de backtest existentes (o TrendRSI já bloqueia BUY com ratio 0, mas SELL não depende de volume); o que pode quebrar são avaliações históricas que… | U05 (a detecção sistemática é o upgrade; a correção mínima aqui é a sinalização); GAPS (a qualidade do lote passa a ser um campo só); decisão humana: a preferência do Atlas (06/12/2026) já registrada… | `data/history.py` (linhas 156–157, 201–202; manifesto sem campo de volume zero), `indicators/validation.py:62-69` (warning em `df.attrs` que nada lê), `strategies/trend_rsi.py` (bloqueio de BUY com r… |
| Q2 | importante | P1 | D | `data/collector.py:33-40` (conferido: linhas 33–40, Yahoo 1h falha → Brapi diário 1d); o DF não carrega timeframe; `collect()` nem recebe timeframe. | baixo. Carregar o timeframe no DF/manifesto e registrar a troca é aditivo; o que pode quebrar são consumidores que assumem o timeframe pedido sem checar (devem passar a validar e recusar divergência). | T1 (o manifesto persistido é onde a troca fica registrada); U05 (a detecção de divergência entre fontes é o upgrade correspondente). | `data/collector.py` (linhas 3–40, `collect()` sem parâmetro de timeframe, fallback Yahoo → Brapi). |
| IDX | importante | P2 | F | nenhum `CREATE INDEX` no DDL (`core/memory.py:188-461`); `_append` faz `MAX(seq)` + último hash por linha, apoiado no índice UNIQUE — ok. | baixo. Criar índices é aditivo e não muda hashes (índices não entram na cadeia); o que pode quebrar é um índice criado sobre coluna errada mascarar um gargalo real (medir antes e depois). | nenhuma; medir junto com U12 (o cache incremental muda o perfil de leitura). | `core/memory.py` (DDL, linhas 188–461). |
| M6/D8 | menor | P2 | A | sem `coverage` explícito, um auditor não sabe se o manifesto cobre o delta ou o total. | baixo. Adicionar campo a manifesto novo; o que pode quebrar é um manifesto antigo sem o campo ser lido como completo por engano (o leitor deve tratar ausência como "desconhecido", nunca como "complet… | M4 (manifesto/espelho); D6 (a convenção de contagem usa `tables_covered`). | manifesto de checkpoints (`docs/memory_checkpoints.json`), espelho (`~/.orion-anchors/memory_checkpoints.json`), `core/memory.py` (geração do manifesto — localizar a função de checkpoint na implement… |
| M4 | menor | P2 | A | duplicação sem diferença documentada confunde o auditor sobre qual é a fonte de verdade. | baixo. Documentar a diferença ou unificar; o que pode quebrar é um consumidor ler o arquivo errado após a unificação (enumerar os leitores antes). | D2/I7 (a atestação cita os dois); M6/D8. | manifesto (`docs/memory_checkpoints.json`), espelho, `scripts/verificar_ancora.py`. |
| M10 | menor | P2 | A | o auditor pode acreditar que há carimbo de tempo externo quando não há. | baixo. Renomear no texto; o que pode quebrar é nada no código — é só o nome. | D2/I7 (o doc da atestação é o mesmo); U13 (o carimbo externo de verdade é o upgrade). | `docs/PROVA_ANCORA_EXTERNA.md`, `scripts/verificar_ancora.py` (mensagens), docs da Fase 4 §4.9.2 item 9. |
| CLEAR-RO | menor | P1 | A | `core/memory.py:752-763` (conferido) libera o modo sem registro automático; a decisão vive fora do banco. | baixo. Registrar a liberação como registro append-only (ou em `docs/memory_restores.md` com referência na cadeia); o que pode quebrar é o registro da liberação exigir escrita num banco em somente-lei… | nenhuma; decisão humana: confirmar que a liberação continua sendo só por decisão humana (Kaua/Atlas) — já é a regra documentada na docstring. | `core/memory.py` (`clear_read_only`, linhas 752–763). |
| VERIF-OK | menor | P1 | A | um veredito `ok` que esconde divergências recuperáveis engana quem lê o relatório. | baixo. Tornar o veredito fail-closed (qualquer mismatch → `falha`); o que pode quebrar são consumidores que tratam `ok` como "tudo certo" e passam a receber `falha` em bancos com mismatches recuperáv… | N1 (a causa mais provável de mismatch é a normalização); nenhuma decisão humana. | `core/memory.py` (`verify_integrity`, linhas 1694–1712). |
| FLOCK | menor | P2 | F | em plataforma sem `fcntl`, o restore pode acreditar que não há escritor concorrente quando há. | baixo. Devolver `False` (ou levantar) sem fcntl é fail-closed; o que pode quebrar são ambientes sem fcntl que hoje funcionam por acidente (o restore passaria a recusar — comportamento desejado, mas a… | nenhuma. | `core/memory.py` (`_try_exclusive_lock`, linhas 697–708). |
| GITIGNORE | menor | P1 | A | `.gitignore` atual (conferido) cobre `.venv/`, `.env`, `__pycache__/`, `storage/`, `*.csv`, `*.parquet`, `.vscode/`, `.DS_Store` — mas não `evidencias/`, `*.sqlite` fora de `storage/` nem `*.log`. | baixo. Adicionar linhas ao `.gitignore`; o que pode quebrar é a exceção de `storage/forward/` (F4-BASE) conflitar com a nova regra — a ordem das regras deve ser testada. | F4-BASE (a exceção `!storage/forward/` e a cobertura de `evidencias/` são decididas juntas; `evidencias/` é versionado por desenho, então ele **não** deve ser ignorado — a correção aqui é cobrir `*.s… | `.gitignore`. |
| ABS-PATH | menor | P2 | F | o código só funciona no ambiente atual; outro operador/VM quebra. | baixo. Parametrizar por variável de ambiente/argumento com default igual ao atual; o que pode quebrar é um caminho que hoje é absoluto passar a resolver diferente (mitigar com teste que afirme o defa… | M10 (o `~/.orion-anchors` é o mesmo caminho); nenhuma decisão humana. | `core/memory.py:610`, `scripts/collect_history_4y.py:39`, testes que usam `~/workspace/.orion-test-tmp` (localizar por `grep -rn "orion-test-tmp\,Path.home" tests/ core/ scripts/`). |
| ONE-SHOT | menor | P2 | F | script que escreve no banco real continua executável como se fosse ferramenta corrente; risco de reexecução acidental. | baixo. Mover para `scripts/arquivo/` (ou marcar com guarda que recusa sem flag explícita + aprovação); o que pode quebrar é a reprodutibilidade documentada da carga — o script deve continuar existind… | H1 (a carga que o script fez é o objeto da decisão D-§8-3); G1 (o script escreve sem `require()`). | `scripts/primeira_carga_fase3.py`, `scripts/seed_library.py`, `scripts/risk_demo.py` (os três existem). |
| GAPS | menor | P1 | D | `data/history.py:163-178` (conferido: `gaps[:10]`, `n_gaps`, `missing_periods`) trunca a lista em 10; o lab não lê o campo de qualidade. | baixo. Persistir a lista completa (ou o resumo completo + contagem) e fazer o lab declarar a cobertura; o que pode quebrar é o formato do manifesto mudar (versionar o manifesto ou manter `gaps[:10]`… | T1 (o manifesto persistido carrega os gaps); Q1 (qualidade é um campo só). | `data/history.py` (linhas 134–178), `learning/lab.py` (ler e declarar a qualidade na avaliação). |
| PROV | menor | P1 | D | misturar ajustado e não-ajustado na mesma série subestima sistematicamente o retorno total de FIIs (rendimento mensal) sem que ninguém saiba. | baixo. Marcar a série com o tratamento de proventos no manifesto e recusar comparação entre tratamentos diferentes; o que pode quebrar são avaliações históricas sem a marcação (devem ser marcadas com… | decisão humana **F4-§9.5-6** (confirmar o tratamento de proventos: ajustado como default, ou eventos separados) e **D-§8-6** (a mesma decisão no diagnóstico); T1 (a marcação vive no manifesto persist… | `data/history.py` (linhas 16–20, 43–44: `PROVENTOS_ADJUSTED`/`PROVENTOS_PRICE_ONLY`; linha 90: Yahoo `adjusted=True`), `data/collector.py`, `data/brapi.py`, docs da Fase 4 §3.4. |
| TOKEN-QS | menor | P1 | D | o token viaja na URL (query string), que pode ser registrada em logs, histórico e relatórios. | baixo. Mover o token para header `Authorization` (se a API aceitar) ou manter em query string com garantia de nunca logar a URL; o que pode quebrar é a API da Brapi não aceitar header (verificar na d… | nenhuma; nenhuma decisão humana (salvo se a mudança de transporte exigir troca de credencial — não é o caso). | `data/brapi.py` (linhas 50–53). |
| SET-FREEZE | menor | P2 | A | um `set` dentro de um contrato congelado continua mutável, quebrando a garantia de `FrozenDict`. | baixo. Converter `set`/`frozenset` para `tuple` ordenada (ou `frozenset`) em `_freeze_value`; o que pode quebrar é a ordem de um `set` não ser determinística (ordenar antes de congelar — e documentar… | N1 (a mesma área de contratos; fazer junto); nenhuma decisão humana. | `core/contracts.py` (`_freeze_value`, linhas 173–185: cobre `FrozenDict`, `Mapping`, `list`, `tuple`, dataclass — sem ramo para `set`). |
| B5 | bloqueador | P0 | A | 14 aprendizados falsos na memória (§5 do diagnóstico) e 2 hipóteses motoras derivadas de IC negativo. | médio. — muda `_verdict`, `_global_confidence` e o vocabulário de veredictos; pode quebrar testes existentes que afirmam `media` sem bootstrap positivo (por desenho, devem ser enumerados, não ajustad… | decisão humana pendente D-§8 nº 2 / F4-§9.5 nº 12 (pré-aprovar o texto canônico das 14 erratas) e F4-§9.5 nº 1 (autorização para a Fase 4 / 4.1); pré-requisito de B5b, EVO-1, EVO-2, I15, PF-None, SEL… | `learning/engine.py` (`_verdict` l. 153–162, `_global_confidence` l. 208–225, `learn()`), `learning/adapters.py` (`bootstrap_eval` l. 194–219; nova `bootstrap_eval_detailed`), `strategies/bootstrap.p… |
| B5b | bloqueador | P0 | A | as 2 hipóteses motoras (MACD BTC 1h, `hypotheses` seq 16–17) propõem validação a partir de `ci_low` −0,0059 sem citá-lo, contradizendo os `APPROVAL_CRITERIA` que exigem IC > 0. | baixo. — `propose_hypotheses`/`_hypothesis_text` passam a ler o bootstrap e a registrar o IC (ou a ausência dele) no texto; pode quebrar testes que fixam o texto exato das hipóteses (ajuste esperado,… | B5 (o `_verdict` corrigido e o `BootstrapOutcome` são o insumo; sem eles não há IC confiável para citar). Decisão humana: nenhuma nova — a exigência de citar o IC decorre da correção B5 já autorizada… | `learning/engine.py` (`propose_hypotheses` / `_hypothesis_text`, l. 317–380). |
| EVO-1 | bloqueador | P0 | C | 6 aprendizados `media` "sem evidência" no banco gerariam 6 propostas sem fundamento se a evolução rodar. | baixo-médio. — o filtro passa a exigir evidência positiva (`_has_positive_evidence`, mesmo predicado do motor); pode quebrar testes que esperam proposta a partir de aprendizado `media` sem evidência… | B5 (o predicado de evidência positiva e o vocabulário de veredictos são definidos lá; sem B5 não há o que checar). Nenhuma decisão humana nova. | `learning/evolution.py` (`propose_from_learnings`, l. 111–188; filtro de candidatos l. 144–148). |
| EVO-2 | importante | P1 | C | propostas herdam afirmações sem fundamento e sem amostra verificada (o critério de 30 trades/célula está no texto, mas o n da célula nunca é verificado; `_build_statement` copia o statement do aprend… | médio. — exige ler o n da célula e o IC antes de propor (depende de SEL-MIX/U04 para IC por célula); pode quebrar o formato atual dos statements; risco de escopo por substring no título (`_extract_sc… | B5 (veredicto/IC), EVO-1 (mesmo filtro de candidatos), SEL-MIX (IC por célula — sem ele, a checagem de IC por regime não tem fonte; ver U04, fora do meu escopo), SAMP-1 (mínimo global de amostra). De… | `learning/evolution.py` (`_extract_scope` l. 70–86, `_build_statement` l. 87–102, `propose_from_learnings` l. 111–188). |
| I15 | importante | P0 | A | confiança `media` é o default para n ≥ 30 com IC ausente ou negativo. | baixo-médio. — checagem explícita de `None` e proibição de `or 0`; `media` passa a exigir bootstrap `ok` com `ci_low > 0`; testes existentes que afirmam `media` sem bootstrap positivo mudarão por des… | B5 (mesma função, mesma subfase 4.1; implementar junto, não separado). | `learning/engine.py` (`_global_confidence`, l. 208–225; `or 0` na l. 220). |
| PF-None | importante | P0 | A | afirmação de vantagem sem nenhuma perda observada — e sem IC (sem caso no banco real; caminho sem teste). | baixo. — o ramo `profit_factor is None` passa a exigir `bootstrap_status == "ok"` e `ci_low > 0` (PF indefinido por ausência de perdas continua podendo contar como PF > 1, só com IC positivo); nenhum… | B5 (mesma função `_verdict`, mesma assinatura nova). | `learning/engine.py` (`_verdict`, l. 153–162). |
| SEL-PF | importante | P1 | C | MACD BTC 1h consolidação: PF 1,28 (seletor) vs 1,12 (motor); o PF do seletor passa o corte 1,2 e o do motor não. | médio. — unificar a definição de PF (ver PF-3, fora do meu escopo, mas a definição canônica precisa ser a mesma; coordenar) em `selector.py::_regime_stats`; pode mudar `evidence_table` e reprovar cél… | B5 (não para o cálculo, mas a correção só tem valor com veredictos corretos); PF-3 (definição canônica de PF — fora do meu escopo; a unificação aqui deve usar a definição que PF-3 fixar, sem criar um… | `learning/selector.py` (`_regime_stats`, l. 100–113); `learning/engine.py` (`_cell`, l. 63–88) só como leitura/referência da definição canônica. |
| SEL-MIX | importante | P1 | C | não existe bootstrap por regime em lugar nenhum — afirmação por regime nunca tem IC próprio. | alto. — exige bootstrap por célula de regime (novo cálculo em `strategies/bootstrap.py` + `learning/adapters.py`, com `MIN_MONTHS=12` por célula, o que torna a maioria das células "sem IC" por constr… | B5 (status/motivo do bootstrap), U04 (IC para PF + bootstrap por célula — fora do meu escopo; SEL-MIX é a parte seletor/lab dessa entrega, U04 é a parte estatística; implementar em conjunto ou SEL-MI… | `learning/selector.py` (`evidence_table` / `check_criteria`, l. 148–179), `learning/lab.py`, `strategies/bootstrap.py`. |
| M12 | importante | P1 | C | `TypeError` reproduzido com `ci_low=None` vs float. | baixo. — guarda explícita antes do sort (só linhas com `ci_low` não-`None` chegam à ordenação; demais são filtradas com motivo registrado); sem mudança de comportamento nos casos atuais. | nenhuma de correção (só de contexto: o critério 1 do seletor, que B5/SEL-MIX tocam — a guarda deve ser escrita contra o contrato, não contra o comportamento atual do critério 1). Decisão humana: nenh… | `learning/selector.py` (`recommend`, l. 348–350). |
| M11 | importante | P1 | C | impossível auditar por que uma combinação ficou de fora. | baixo. — só o texto do motivo muda (dois motivos distintos); pode quebrar testes que fixam a string do motivo (ajuste por desenho). | B5 (o motivo "ausente" precisa do `bootstrap_status`/`reason` que B5 cria — sem ele, a distinção é por `None` vs valor, que é o que já existe e não basta). | `learning/selector.py` (`check_criteria`, l. 208–215). |
| I14 | importante | P1 | C | `PerformanceSnapshot` não tem campo de bootstrap — o monitor estruturalmente não consegue reportá-lo sem mudar o contrato ou ler `evaluations` direto. | médio. — a saída estrutural (ler `evaluations` direto, sem mudar o contrato congelado C-`PerformanceSnapshot`) é a recomendada; se o Atlas preferir campo novo no contrato, isso é mudança de contrato… | B5 (status/motivo a reportar); decisão humana pendente F4-§9.5 nº 3 (contrato C6 — não é este contrato, mas o mesmo princípio vale: se a solução escolhida tocar contrato congelado, precisa de decisão… | `learning/monitor.py` (`write_monitoring_report`, l. 247–303), `reports/cycle.py` (zero menções a bootstrap hoje), `core/contracts.py` (`PerformanceSnapshot`, l. 605–619) — só leitura, salvo decisão… |
| SAMP-1 | importante | P1 | C | o piso do regime (5 trades) é maior que o do global (0) — inversão sem sentido. | médio. — introduzir mínimo global em `learn()` muda o que é gravado (combinações com n < mínimo não geram aprendizado, ou geram marcado "amostra insuficiente"); pode mudar contagens de aprendizados e… | B5 (o veredicto corrigido já impede afirmação com n pequeno sem IC, mas não impede a existência do aprendizado); U06 (poder estatístico por série — fora do meu escopo; distingue "sem evidência" de "s… | `learning/engine.py` (`learn()`), `learning/lab.py`, docs (Fase 4 §4.4.5/§8 — A1/A2). |
| MON-1 | menor | P1 | C | demais campos ficam `None`, só o drawdown vira 0,0% e alimenta a detecção de degradação. | baixo. — `max_drawdown=None` no ramo sem avaliação; pode mudar snapshots existentes em testes que fixam 0.0 (ajuste por desenho). | nenhuma (independente de B5). U11 consome o monitor corrigido. | `learning/monitor.py` (`snapshot_performance`, l. 100–108). |
| MON-2 | menor | P1 | C | alertas sobre expectância/PF pontuais, sem significância. | baixo-médio. — `detect_degradation` passa a receber/ler o IC da baseline e da janela corrente e a qualificar o alerta ("expectância fora do IC 90% da referência" vs. "dentro do IC — sem alerta"); jan… | B5 (IC confiável), I14 (seção de bootstrap no relatório), U11 (limiares Fase 4 §4.6.2) e decisão humana F4-§9.5 nº 5 (aprovar os limiares novos do monitor, inclusive a regra de divergência fora do IC… | `learning/monitor.py` (`detect_degradation` l. 133–211, `check_degradation` l. 207–225). |
| MORTO | importante | P2 | F | Stooq descartado continua no repo como se fosse fonte; `dashboard/` e `reports/` são esqueletos. | baixo. — remoção pura; pode quebrar import indireto não detectado por grep — mitigar com busca de referências antes de remover e suíte completa depois. | nenhuma de correção; decisão humana: nenhuma (remoção de código morto não muda comportamento; se o Atlas quiser manter `data/stooq.py` como referência histórica, registrar — não assumir). | `data/stooq.py` (35 linhas; só o próprio teste o importa; `data/collector.py:11` não o importa), `data/coinbase.py:60` (`fetch_price`), `data/schemas.py:33` (`empty_df`), `data/storage.py:44` (`list_… |
| DUP | importante | P2 | F | divergência silenciosa entre cópias da mesma lógica. | médio. — extrair para módulo compartilhado (`core/` ou `learning/_shared.py`) e reescrever 6+ call sites; risco de mudar sutilmente o comportamento de um script (ex.: `_fmt` com locale) — mitigar com… | B5 e SEL-PF primeiro (a unificação do PF é o caso urgente; a limpeza geral vem depois); nenhuma decisão humana. | `_fmt` em 6 scripts; `verdict` em 3 scripts (`scripts/reevaluate.py:58`, `scripts/reevaluate_lab.py:97`, `scripts/run_exp2.py:73`); `_jsonable`/`_print_strategy`/`_simulated_trade_return` em 3 (`lear… |
| GOD | importante | P2 | F | `run_experiment` (235 linhas) concentra transação, validação e gravação; `core/memory.py` tem 2.257 linhas. | alto. — refatorar `run_experiment`, `recommend`, `check_criteria`, `_run` e `core/memory.py` (`restore`, `checkpoint`, `_append`) sem mudar comportamento é o tipo de mudança que mais introduz regress… | B5, SEL-PF, SEL-MIX primeiro (não refatorar código que ainda vai mudar de regra); nenhuma decisão humana. | `core/memory.py` (2.257 linhas; `restore:2101` 157 linhas, `checkpoint:1849` 126, `_append:868` 77), `learning/lab.py:240` (`run_experiment`, 235 linhas), `learning/selector.py:289` (`recommend`, 122… |
| DEP | importante | P1 | F | `requirements.txt` só tem pisos (`pandas>=2.0`, `numpy>=1.26`, `requests>=2.31`); sem `pyproject`/`setup.py`, sem lock, sem pytest. | baixo. — pinar versões exatas (ou `==` com faixa testada) e gerar lock; risco de o pin quebrar em outra plataforma — mitigar testando a instalação limpa no mesmo ambiente (VM) antes de commitar. | nenhuma de correção; decisão humana: nenhuma (pin é fato do ambiente testado, não escolha de versão nova — não trocar major sem teste). | `requirements.txt` (+ novo lock, ex.: `requirements.lock` ou `uv.lock` — formato a decidir na implementação, sem trocar de gerenciador sem registro). |
| TEST-FRACO | importante | P1 | D | o ciclo orquestrado é o menos testado do sistema. | baixo. — só adiciona testes; risco de os novos testes fixarem comportamento errado atual — mitigar revisando cada asserção contra o desenho (Fase 4 §4.4/§4.7), não contra o código. | B5 e EVO-1/EVO-2 (os testes do ciclo precisam do comportamento corrigido como oráculo; escrever os testes do ciclo antes da correção B5 fixaria o bug como esperado). Nenhuma decisão humana. | `tests/test_learning_simulation.py` (3 testes hoje), `tests/test_data_*.py`, `tests/` (novo `tests/test_learning_cycle.py` se preferir separar orquestração de `run_cycle`); `reports/cycle.py` (sem ar… |
| PERF | importante | P1 | D | reexecução com 0 novos contextos leva 8,3 s; dedup (`set(existing)`) custa 6,6 s por rodada e cresce linearmente com o banco. | médio. — a causa é `_as_utc_datetime` (`learning/context.py:86-98`) chamando `pd.to_datetime()` por escalar; vetorizar ou normalizar na escrita muda o caminho de dedup — risco de falso positivo/negat… | U12 (cache de indicadores/contextos por hash + reexecução incremental — fora do meu escopo; o PERF aqui é a correção do gargalo medido, U12 é a solução estrutural; coordenar para não haver duas imple… | `learning/context.py` (`_as_utc_datetime`, `record_contexts`), `learning/engine.py` (`fetch_all` l. 101, 107, 238, 245, 358, 361, 375), `learning/selector.py`, `learning/monitor.py`, `learning/evolut… |
| DOCS | importante | P1 | F | `RELATORIO_FASE3.md` contradiz a si mesmo; `PROVA_ANCORA_EXTERNA.md` desatualizada; `RESUMO_TECNICO.md` para na Fase 2. | baixo. — só texto; risco de introduzir nova divergência — mitigar gerando os números a partir dos artefatos (U09) ou conferindo cada número citado contra o banco/código no momento da escrita. | B5 (o estado correto dos 14 aprendizados só existe após a errata); D2/I7 (atestação da âncora — fora do meu escopo, mas o doc `PROVA_ANCORA_EXTERNA.md` é o mesmo arquivo; coordenar); decisão humana:… | `docs/RELATORIO_FASE3.md` (cabeçalho l. 3 vs §6), `docs/PROVA_ANCORA_EXTERNA.md` (3 checkpoints e hashes `b66c5aee…`/`94c7032f…` vs 4 checkpoints, `91b2d120…`/`1686131d…`), `docs/RESUMO_TECNICO.md` (… |
| UNUSED-IMPORTS | menor | P2 | F | ruído de leitura; nenhum efeito em resultado. | baixo. — remoção mecânica; risco de remover import com efeito colateral (ex.: import que registra algo) — mitigar conferindo cada um antes de remover. | nenhuma. Decisão humana: nenhuma. | `core/contracts.py:23` (`field`), `core/memory.py:71` (`Costs`), `data/cache.py:9`, `data/history.py:33`, `data/storage.py:8` (`Path`), `indicators/momentum.py:7` (`np`), scripts diversos. |
| NO-FROZENDICT | menor | P2 | F | dicionários mutáveis no motor onde o resto do sistema congela. | baixo-médio. — trocar `dict` por `FrozenDict` nos summaries/statements do motor pode quebrar código que muta o dict depois de criado — mitigar com busca de mutações (`grep` por atribuição nas chaves)… | B5 (não mexer nos mesmos summaries que B5 reescreve antes de B5 estar pronto — fazer depois ou junto, nunca antes). Decisão humana: nenhuma. | `learning/engine.py` (único de `learning/` sem `FrozenDict`; cf. `learning/lab.py:45,396`, `learning/selector.py:15,341,405`). |
| SLEEPS | menor | P2 | F | `sleep` de 0,001–0,3 s como sincronização em testes de backup/restore concorrente. | baixo-médio. — trocar `sleep` por sincronização por evento (`threading.Event`, barreira, ou espera com timeout e condição) pode expor race real hoje mascarado pelo sleep — se expor, o race é o defeit… | nenhuma de correção; A3/A4 (backup/restore — fora do meu escopo) se o race exposto for no código de produção, não no teste. | `tests/test_core_backup_concurrent.py` (sleeps l. 68, 77, 112, 118), `tests/test_core_restore_concurrent.py` (l. 57, 145, 168). |

## 2. Os 20 upgrades (U01–U20) — tabela-mestre

Benefício mensurável, risco e dependências são resumos do texto integral de cada
upgrade na §4 (que prevalece em caso de divergência). **10 upgrades dependem de
decisão humana** — U03, U04, U05, U06, U10, U11, U13, U15, U16, U17 — marcados
com SIM na última coluna e detalhados na §8.

| ID | Pri | Fase | Depende de | Benefício mensurável | Risco | Decisão humana? |
|---|---|---|---|---|---|---|
| U01 | P1 | E | de correções: B5, EVO-1, EVO-2 (o ciclo contínuo rodando sobre veredictos falsos multiplica o erro); PERF (rodada barata — sem ele, o gatilho por dado novo dispara rodadas de 8+ s); TEST-FRACO (os 8… | experimentos `ja_existia` por rodada → 0 (rodada sobre dados sem mudança não regrava nada); tempo de rodada antes/depois (mesma medição do PERF). Medição: log de `run_cycle` em banco temporário, 3 ro… | baixo-médio. — gatilho errado pula reavaliação que deveria acontecer — mitigar com log do que foi pulado (toda decisão de pular registra série, intervalo e motivo) e com reavaliação completa periódic… | não |
| U02 | P1 | E | de correções: nenhuma (só descritivo; não muda veredicto). De upgrades: alimenta U08 (o advogado do diabo usa a concentração como teste de refutação) e U18 (drawdown por regime — a concentração por r… | reaplicar a decomposição às 15 avaliações e contar quantas mudam de leitura (ex.: "lucro depende de ≤ 3 trades" vs. "distribuído"); métrica: nº de avaliações com top-3 ≥ 30% do P&L, antes 0 conhecida… | baixo. — só descritivo; nenhum critério muda. | não |
| U03 | P1 | B | de correções: **COST-1** (função de sensibilidade); decisão humana **DH-§8.6 / DH-F4.6** (custos B3/FIIs e proventos) e **DH-F4.5** (multiplicador A6, ×1,5 proposto). De outros upgrades: **U12** (cac… | nº de avaliações cujo veredito depende do cenário de custos (0 / congelado / ×1,5). Medido por: reaplicar a sensibilidade às 15 avaliações existentes (cópia do banco) e contar quantas mudam de leitur… | baixo-médio. Custo computacional ×3 por avaliação; risco de a linha de sensibilidade ser lida como experimento independente (mitigar: identidade distinta ou linha adicional claramente marcada, nunca… | SIM |
| U04 | P1 | C | de correções: **B5** (outro escopo — o vocabulário de veredictos precisa existir antes); **SEL-MIX** (fora deste escopo — o seletor casa expectância de regime com IC global; o IC por célula é o repar… | largura do IC de PF por avaliação; nº de células que perdem a aparência de força quando avaliadas com IC próprio. Medido por: reaplicar às 15 avaliações (cópia do banco) e contar células com PF > 1,2… | médio. PF é razão — instável com poucos meses; mitigar exigindo `MIN_MONTHS=12` por célula (células com menos meses ficam "sem IC próprio", nunca com IC fabricado). Risco de o IC de PF virar critério… | SIM |
| U05 | P1 | E | correções Q1, Q2, GAPS, PROV (a detecção precisa dos campos que essas correções criam); T1 (o manifesto persistido é onde a detecção é registrada); F4-BASE (a quarentena vive no mundo forward, `forwa… | nº de revisões/divergências/volume-zero detectados por coleta — hoje 0 por construção (a detecção não existe). Medição: após a implementação, rodar a detecção sobre as séries históricas existentes e… | baixo-médio. Falso positivo por ajuste legítimo de proventos — mitigar tratando ajuste de proventos como categoria própria (não como divergência), cf. diagnóstico. | SIM |
| U06 | P1 | E | de correções: nenhuma direta (descritivo); usa **A4** (efeito mínimo 0,2%/trade) como parâmetro. De outros upgrades: nenhuma. | nº de combinações reclassificadas para "sem poder". Medido por: para cada combinação, poder do teste de expectância > 0 dado n, volatilidade e efeito mínimo 0,2%/trade, + n necessário para poder 80%;… | baixo. Descritivo; o risco é interpretar "sem poder" como "evidência negativa" — mitigar com rótulo fechado distinto de `reprovar`/`sem evidência`. - **Depende de decisão humana: SIM — o efeito mínim… | SIM |
| U07 | P1 | E | de correções: B5 (o placar sobre aprendizados falsos mostra o estado falso — só tem valor após a errata), DOCS (o placar é a fonte gerada que substitui prosa à mão). De upgrades: U20 (memória de erro… | tempo para responder "quantas hipóteses vivas e por quê" — medir antes (leitura manual do banco, cronometrada) vs. depois (uma consulta ao placar, < 1 s); erros com correção vinculada vs. sem: `SELEC… | baixo. — só leitura e relatório; nunca muda estado. | não |
| U08 | P1 | E | de correções: B5 (os testes de refutação partem do IC correto), SEL-MIX (refutação por regime precisa de IC por célula), SAMP-1 (amostra mínima). De upgrades: U02 (concentração top-N é um dos testes)… | nº de favoritas com ≥ 1 teste de refutação falhando (hoje 0, porque o teste não existe). Testes: IC inclui zero? top-3 carregam o lucro? blocos falham? R1 corrigido? custos ×1,5 matam o edge? Medição… | baixo-médio. — teste de refutação mal calibrado pode "refutar" tudo (ex.: IC largo por amostra pequena ≠ evidência contra) — mitigar distinguindo "refutado" (IC todo negativo, R1 corrigido, blocos 0/… | não |
| U09 | P1 | E | correções D2/I7, D6, M4, M6/D8 (as convenções que o gerador aplica precisam existir antes); T1 (o gerador cita manifestos persistidos, não valores digitados); F4-BASE (`scripts/montar_pacote.py` é o… | citações órfãs por relatório → 0. Medição: após a implementação, rodar o gerador sobre os relatórios existentes e contar citações que não resolvem para artefato existente (hoje: desconhecido, porque… | baixo. | não |
| U10 | P2 | E | de correções: **SEL-MIX** (fora deste escopo — sem IC por célula, a comparação entre células não tem incerteza); **U04** (IC por célula é o instrumento da comparação). De outros upgrades: nenhuma. Es… | diferença de expectância entre células (vol/volume) com IC. Medido por: estudo pré-registrado, só desenvolvimento — diferença de expectância entre células com IC 90%; critério de sucesso do estudo: I… | médio. Overfitting por múltiplas divisões — mitigar com pré-registro + correção de múltiplas comparações (a família do estudo entra no livro-razão, U17). - **Depende de decisão humana: SIM — pré-regi… | SIM |
| U11 | P1 | E | de correções: I14 (seção de bootstrap no relatório), MON-1 (drawdown inventado), MON-2 (degradação com IC), PERF (o painel lê `fetch_all` — sem paginação, o painel herda o gargalo). De upgrades: U07… | tempo até detectar degradação (cenário de teste com degradação injetada: antes, o monitor não detecta por falta de IC/qualidade; depois, detecta na 1ª janela com o motivo correto); alertas de qualida… | baixo-médio. — limiar errado gera alerta em excesso ou silêncio — mitigar com os limiares da Fase 4 §4.6.2 como valores iniciais e revisão após as primeiras janelas reais. | SIM |
| U12 | P1 | D | correções IDX (o perfil de leitura muda com o cache; medir junto) e PERF (o gargalo que ele resolve — fora do escopo desta cadeia, mas a medição é conjunta); N1/N2 (o hash da chave de cache deve usar… | tempo de `run_cycle` antes/depois. Medição: benchmark reproduzindo o do diagnóstico (cópia `/tmp`, ~19.750 contextos sintéticos BTC 1h): 1ª carga 2,5–2,9 s; reexecução com 0 novos 8,3 s (dos quais 6,… | médio. Cache errado = resultado errado — mitigar com chave por hash + teste de igualdade bit a bit e bootstrap vetorizado com numpy. | não |
| U13 | P1 | E | correções D2/I7, M4, M10 (a atestação e o nome precisam estar certos antes de automatizar); F4-BASE (o script de verificação periódica e o gate G4.1 são a base que o recebe); VERIF-OK (o veredito da… | intervalo máximo sem verificação; checkpoints com âncora válida. Medição: após a implementação, registrar `última_verificação` e exigir que nenhum checkpoint fique mais de N dias sem verificação (N a… | baixo. | SIM |
| U14 | P2 | E | de correções: nenhuma (não muda nenhum critério); usa as avaliações existentes. De outros upgrades: alimenta **U08** (advogado do diabo, fora deste escopo) como contexto, sem dependência de implement… | correlação média por série; fração do P&L vinda de meses em comum. Medido por: novo `learning/correlation.py` aplicado às 15 avaliações — correlação dos retornos mensais por série e fração do P&L con… | baixo. Descritivo; não muda estado, critério ou veredito. - **Depende de decisão humana: NÃO.** | não |
| U15 | P2 | E | de correções: nenhuma direta (o protocolo impede que a expansão futura repita o erro de família — ver FAM-1, fora do meu escopo; o protocolo deve citar a regra de família e o aumento de `m`). De upgr… | ativos com pré-registro vs. sem — após a adoção, 100% dos ativos novos entram com pré-registro (contagem no documento de expansão); sem o protocolo, o contador nem existe. | baixo-médio. — protocolo rígido demais desincentiva expansão legítima; flexível demais não impede cherry-picking — mitigar com o pré-registro obrigatório e a regra explícita de aumento de `m`. | SIM |
| U16 | P2 | E | de correções: nenhuma (só desenvolvimento, sem mudar ctx-v1). De upgrades: U10 (regime com vol/volume — fora do meu escopo; os dois estudos partilham o desenho de pré-registro e correção por múltipla… | retornos por hora/dia/mês com IC e correção por múltiplas comparações; marcador de evento B3 (±3 pregões) como característica registrada, nunca filtro. Se nada for significativo, o resultado "sem efe… | médio. — falso positivo por múltiplos baldes — mitigar com pré-registro + correção (Bonferroni/Holm sobre os baldes) e declarando o nº de baldes testados. | SIM |
| U17 | P0 | B | de correções: **FAM-1** (definição da família única) e **A7-1** (o piso do R1 limita o m suportado por marco — o livro-razão deve registrar o m máximo suportado). Decisão humana **DH-§8.4 / DH-F4.5**… | p-valores recorrigidos e significâncias revogadas passam a ser contáveis (hoje impossível saber). Medido por: após a implementação, crescer m de 14 para 15 numa janela de teste e contar as significân… | médio. Tabela nova exige o rigor da Fase 2 (qualquer erro de DDL/hash trava a memória); crescimento de m revoga significâncias — efeito correto, mas sensível (comunicar como revogação registrada, nun… | SIM |
| U18 | P1 | E | de correções: SEL-PF (o PF por regime precisa estar unificado antes de fatiar o drawdown por regime), SEL-MIX (o fatiamento por regime usa a mesma célula). De upgrades: U02 (a decomposição de P&L por… | combinações cujo drawdown global esconde concentração por regime — contar, nas 15 avaliações, quantas têm drawdown de regime ≥ 1,5× o global (antes: 0 conhecidas, só o caso TrendRSI manual → valor me… | baixo. — só descritivo; nenhum critério muda (A11 usa expectância por regime, não drawdown por regime — o drawdown por regime é contexto, não portão). | não |
| U19 | P2 | E | de correções: nenhuma; usa avaliações existentes. De outros upgrades: alimenta **U08** (fora deste escopo) como contexto. | expectância/PF/IC por série e nº de séries concordantes. Medido por: novo `learning/cross_series.py` — tabela por estratégia com expectância, PF e IC por série + contagem de séries concordantes (mesm… | baixo. Descritivo; o risco é usá-lo como critério implícito — mitigar declarando no relatório que não é critério de aprovação/reprovação. - **Depende de decisão humana: NÃO.** | não |
| U20 | P2 | F | de correções: DOCS (o registro de erros precisa de fonte verdadeira) e B5 (o primeiro modo de falha a registrar é o próprio B5 — "afirmar vantagem sem IC" — como caso de referência). De upgrades: U07… | modos recorrentes detectados (antes: 0, detecção só por lembrança humana); tempo entre 1ª e 2ª ocorrência do mesmo modo (antes: não medido → medido após a implementação, com o B5 como primeiro modo c… | baixo. — vocabulário fechado + consulta; nunca muda estado nem bloqueia nada sozinho. | não |

## 3. Problemas em detalhe — os 63, com critério objetivo

Cada seção traz: problema, impacto, risco da correção, dependências, arquivos a
alterar e **critério objetivo** (teste a criar/passar, consulta ou comportamento
observável que prova a resolução). Referências internas ("01 §1.x" etc.) apontam
para os rascunhos-fonte em `/tmp/plano_atualizacao/`.

### 3.1 Cadeia estatística

#### FAM-1 — Família de múltiplas tentativas não é única na prática

- **Severidade:** bloqueador.
- **Prioridade: P0** — sem família única, nenhuma correção de múltiplas tentativas vale o que declara.
- **Impacto:** significâncias passadas podem estar erradas (V2 corrigida com m=1 contra m=14
  das demais, 15× mais leniente) e novas afirmações herdam o erro.
- **Risco da correção:** alto. O que pode quebrar: (a) significâncias já registradas mudam de
  estado após recorrigição (ex.: MACD BTC 1h, R1 bruto 0,2517 → corrigido 1,0, já gerou as
  2 hipóteses motoras); (b) nova tabela append-only exige o rigor da Fase 2 (hash, integridade,
  backup/restore); (c) `run_exp2.py` e `scripts/reevaluate_lab.py` usam R1 bruto ou binomial
  ×14/×1 — corrigir esses scripts muda números históricos reproduzidos por eles.
- **Dependências:** decisão humana **DH-§8.4 / DH-F4.5** (alfa 0,01/0,04 e tabela nova —
  é a mesma decisão que autoriza o U17); depende do reparo de **A7-1** para que o piso do R1
  não torne a família corrigida insatisfazível; depende da correção **B5** (outro escopo) para
  que motor/evolução leiam R1 e `family_m` em vez de só citá-los. Decisão adicional a sinalizar:
  a V2 pertence à mesma família global (m=15) ou a uma família separada (m=1)? O diagnóstico
  registra m=15 como família global real; confirmar isso é decisão metodológica humana.
- **Arquivos a alterar (conferidos):** `learning/lab.py`, `learning/selector.py`,
  `learning/engine.py`, `learning/evolution.py`, `strategies/metrics.py`, `scripts/reevaluate_lab.py`,
  `scripts/run_exp2.py` (citado no diagnóstico como `run_exp2.py`), `core/contracts.py`,
  `core/memory.py` (tabela nova do livro-razão, via U17), docs Fase 4 (§4.5.3, §8.1 A7).
- **Critério objetivo de resolução:**
  - Teste novo `tests/test_learning_family.py::test_family_m_unico_por_janela` — declarar duas
    combinações na mesma janela e afirmar que ambas recebem o mesmo `family_m` (o da janela),
    e que um experimento com `family_m` divergente é recusado antes de gravar.
  - Teste novo `tests/test_learning_family.py::test_recorrecao_revoga_significancia` — com p bruto
    fixo, crescer m de 14 para 15 e afirmar que `p_corrigido = min(1, p·2m)` é recalculado e que a significância
    anterior, se perdida, gera registro append-only de revogação (nunca UPDATE).
  - Teste novo `tests/test_learning_family.py::test_r1_bruto_nunca_decide` — afirmar que nenhum
    caminho decisório (`selector.check_criteria`, `check_criteria_forward`) lê p bruto;
    `run_exp2.py` e `reevaluate_lab.py` passam a usar p corrigido com a família da janela.
  - Consulta em cópia do banco (`/tmp`, `mode=ro` no original): listar avaliações por
    `family_m` — após o reparo, todas as avaliações de uma mesma janela exibem o mesmo m;
    a V2 exibe m=15 (ou o m da família separada, conforme a decisão registrada).
  - Comportamento observável: `selector` rejeita avaliação sem `family_m` (já falha fechado
    hoje) **e** rejeita `family_m` inconsistente com o livro-razão da janela.

#### A7-1 — Piso do R1 torna A7 do marco de 12 meses insatisfazível para m ≥ 6

- **Severidade:** bloqueador.
- **Prioridade: P0** — com a família atual (m=14), o marco decisório de 12 meses é inalcançável por construção.
- **Impacto:** a Fase 4 promete um veredito que o código não pode dar (piso 1/1001 → p corrigido
  mínimo 2m/1001 = 0,0280 para m=14, acima do A7 de 0,01).
- **Risco da correção:** médio. O que pode quebrar: (a) aumentar N muda a derivação de seed
  (`lab.py:377`: `r1_seed = seed_base + offset * r1_n_sims`) — todos os p-valores R1 passados
  mudam e precisam ser reexecutados e registrados como novos, nunca reinterpretados;
  (b) mudar a repartição de alfa altera o orçamento de erro dos dois marcos e os limiares A7;
  (c) mudar o A7 é mudança de critério de aceitação — exige justificativa e revalidação do §8.
- **Dependências:** decisão humana **DH-§8.4** (Atlas decide entre as 3 opções antes do
  congelamento) e **DH-F4.5** (pisos A4/A6 e repartição de alfa). Depende de **FAM-1** (o m
  real entra no piso) e de **U17** (o m declarado passa a ser o do livro-razão). Ver §3.1 para
  as 3 opções com consequências — **nenhuma foi escolhida neste plano**.
- **Arquivos a alterar (conferidos):** `strategies/r1.py` (nº de simulações), `learning/adapters.py`,
  `learning/lab.py` (`LabConfig.r1_n_sims`, hoje default 1000 em `lab.py:119`), docs Fase 4
  (A7, §4.5.3, §8.1).
- **Critério objetivo de resolução:**
  - Teste novo `tests/test_exp0_r1.py::test_piso_r1_permite_a7_m14` — com a opção decidida
    implementada, afirmar numericamente que o menor p corrigido alcançável para m=14 é
    < 0,01 (marco 12m) e, para o marco de 24 meses, < 0,04; e afirmar o m máximo suportado
    por cada marco (ex.: com N=10.000, m ≤ 50 no marco 12m).
  - Teste novo `tests/test_exp0_r1.py::test_a7_documentado_no_codigo` — o valor de N, a
    repartição de alfa e os limiares A7 existem como constantes nomeadas num só lugar e o
    doc da Fase 4 §8.1 confere com elas (checagem por script de consistência doc↔código).
  - Comando: `python -m unittest tests.test_exp0_r1 -v` + reprodução numérica do piso
    (`(1+0)/(1+N) × 2m`) em script avulso; comportamento observável: um experimento sintético
    com p bruto no piso passa A7 no marco correspondente quando m=14.

#### SEL-1 — Critério de walk-forward exige exatamente 6 janelas

- **Severidade:** bloqueador.
- **Prioridade: P0** — o critério de aprovação da Fase 3 é insatisfazível no segmento real (14 janelas em 4 anos BTC 1h).
- **Impacto:** qualquer decisão que use o critério 4 do seletor está errada no segmento de 4 anos.
- **Risco da correção:** médio. O que pode quebrar: (a) `==` → `>=` afrouxa a proporção mínima
  (4/6 = 67% vira 4/14 = 29%) — é afrouxamento de critério e precisa ser reconhecido como tal;
  (b) janelas fixas mudam `walkforward.py` e invalidam os `wf_windows` já gravados nas 15
  avaliações; (c) substituir por blocos A8 muda o que o critério testa (ver WF-1).
- **Dependências:** decisão humana **DH-§8.5** (reparo a escolher antes que qualquer decisão
  forward use o critério). Depende de **WF-1** (a aritmética correta por timeframe/ano-calendário
  precisa estar documentada antes de fixar qualquer regra de janelas) e de **FAM-1** (o
  critério 4 não pode ser reavaliado sobre significâncias com família errada). Ver §3.3 para
  as opções com efeitos sobre decisões passadas e futuras — **nenhuma foi escolhida**.
- **Arquivos a alterar (conferidos):** `learning/selector.py` (`MIN_WF_WINDOWS = 6`,
  `selector.py:33`, `:242` `wf_windows == MIN_WF_WINDOWS`), docs Fase 4 (§8.1 A8, §8.5).
- **Critério objetivo de resolução:**
  - Teste novo `tests/test_learning_selector.py::test_wf_criterio_satisfazivel_segmento_4y` —
    construir célula sintética com `wf_windows=14`, `wf_windows_pf_gt_1=14` (o caso real BTC 1h)
    e afirmar que o critério 4 passa (qualquer que seja o reparo escolhido, o caso 14/14 passa).
  - Teste novo `tests/test_learning_selector.py::test_wf_criterio_falha_fechada_sem_janelas` —
    célula sem `wf_windows` continua reprovando (fail-closed preservado).
  - Comando: `python -m unittest tests.test_learning_selector -v`; comportamento observável:
    reexecutar `check_criteria` sobre as 15 avaliações em cópia do banco e listar quais mudam
    de veredito no critério 4 — a lista de mudanças é registrada (nenhuma aprovação passada
    pode surgir só deste reparo, pois a aprovação é conjuntiva e o seletor estava 7/7
    `ficar_de_fora`).

#### SEL-2 — Reprovação disjuntiva R1–R4 não existe em código

- **Severidade:** bloqueador.
- **Prioridade: P0** — o seletor só sabe aprovar ou ficar de fora; evidência negativa forte nunca vira reprovação.
- **Impacto:** a Fase 4 prevê reprovação como resultado possível, mas não há caminho de código que a produza.
- **Risco da correção:** médio. O que pode quebrar: (a) novo `check_criteria_forward` pode
    divergir de `check_criteria` (duas implementações do seletor) — mitigar reutilizando os
    predicados por critério; (b) mapear `reprovar` em C6 sem mudar o contrato (Fase 4 §4.8.2:
    `action="ficar_de_fora"` + `evidence_summary.decision="reprovar"`) — se o mapeamento for
    feito errado, uma reprovação some como `ficar_de_fora` comum; (c) R4 (falha consistente)
    depende de blocos A8 — depende de WF-1 estar resolvido.
- **Dependências:** **SEL-1** (critério de estabilidade), **A7-1** (limiares R1 dependem do
  reparo do piso), **FAM-1** (R1 corrigido depende da família), **PF-3/PF-inf** (R2 usa PF;
  PF precisa de semântica única), decisão humana **DH-F4.3** (C6: manter mapeamento via
  `evidence_summary` ou ampliar o enum — mudança de contrato) e **DH-F4.5** (aprovar os
  limiares R1–R4 antes do congelamento).
- **Arquivos a alterar (conferidos):** `learning/selector.py` (novo `check_criteria_forward`),
  docs Fase 4 (§8.2, §4.8).
- **Critério objetivo de resolução:**
  - Testes novos `tests/test_learning_selector.py::test_forward_reprova_r1_ic_negativo`,
    `::test_forward_reprova_r2_pf_baixo`, `::test_forward_reprova_r3_drawdown`,
    `::test_forward_reprova_r4_falha_blocos` — uma célula sintética em estágio F3 por
    critério, cada uma devolvendo `reprovar` com o motivo exato; e
    `::test_forward_inconclusivo_em_duvida` — célula em F2 ou com IC cruzando zero devolve
    `ficar_de_fora`, nunca `reprovar`.
  - Teste novo `tests/test_learning_selector.py::test_reprovar_mapeado_sem_mudar_c6` —
    afirmar que o `RecommendationRecord` gravado tem `action="ficar_de_fora"` e
    `evidence_summary.decision="reprovar"` (ou o enum novo, conforme DH-F4.3).
  - Comando: `python -m unittest tests.test_learning_selector -v`; comportamento observável:
    `recommend()` sobre evidência forward sintética emite os três resultados
    (`aprovar_para_validacao_adicional`, `reprovar`, `ficar_de_fora`).

#### BIN-1 — Hipótese nula do binomial (50%) continua metodologicamente inadequada

- **Severidade:** importante.
- **Prioridade: P1** — o binomial não é lido no caminho decisório atual, mas continua disponível para ser citado como evidência.
- **Impacto:** métrica complementar enganosa (60 vitórias de +1% e 40 derrotas de −3% dão
  expectância −0,6%/trade com `binomial_pvalue(60,100)=0,0284`); win rate e expectância se
  desacoplam com payoff assimétrico e drift de alta infla win rate de longs aleatórios.
- **Risco da correção:** baixo. O que pode quebrar: quase nada — a quarentena é documentação +
  guarda de leitura; o risco está em *não* fazer: alguém citar o binomial como evidência.
  Remover o cálculo quebraria compatibilidade com avaliações gravadas — por isso não se remove.
- **Dependências:** nenhuma técnica. Depende de proposta futura de hipótese nula adequada
  (gap aberto — ver §3.1); essa proposta, quando existir, precisa de pré-registro e decisão
  humana antes de qualquer uso decisório. Não depende de outros problemas deste escopo.
- **Arquivos a alterar (conferidos):** `strategies/metrics.py` (`binomial_pvalue`, `:222`,
  `compute_metrics:297`), `learning/adapters.py` (`:65`, mapeamento), `core/contracts.py`,
  docs Fase 4 (§4.5.3, que admite a limitação sem resolvê-la).
- **Critério objetivo de resolução: PARCIAL — ver aviso abaixo.**
  - Verificável (quarentena): teste novo
    `tests/test_strategies_metrics.py::test_binomial_nunca_decisorio` — afirmar por inspeção
    de código/grafo de chamadas que nenhum caminho decisório (`check_criteria`,
    `check_criteria_forward`, `recommend`) lê `binomial_pvalue`; e teste
    `tests/test_strategies_metrics.py::test_binomial_rotulado_complementar` — afirmar que
    o campo que carrega o binomial no `result_summary`/relatório traz o rótulo
    "métrica complementar — nunca critério de aprovação" e a limitação do nulo 50%.
  - **Sem critério objetivo possível para o gap central: nenhuma hipótese nula alternativa
    foi proposta em nenhum documento lido.** Não existe, portanto, teste que prove "o nulo
    está adequado". O que falta para torná-lo verificável: (1) uma proposta escrita de nulo
    alternativo (ex.: p0 derivado de entradas aleatórias R1, ou de drift da série — apenas
    exemplos de direção, não propostas); (2) pré-registro dessa proposta; (3) decisão humana
    aprovando-a como métrica complementar ou critério; (4) só então, teste de que o novo
    cálculo distingue o caso "60×+1% / 40×−3%" (expectância negativa) do caso de vantagem real.
    **Nada disso foi inventado neste plano.**

#### COST-1 — Sensibilidade a custos (A6) só existe no desenho

- **Severidade:** importante.
- **Prioridade: P1** — sem sensibilidade, uma aprovação pode depender da hipótese exata de custos sem que ninguém saiba.
- **Impacto:** todos os números decisórios dependem da hipótese exata (0,1%/5 bps); A6 não é executável hoje.
- **Risco da correção:** médio. O que pode quebrar: (a) segunda rodada por avaliação triplica
  o custo computacional do lab (mitigar com U12, cache); (b) `LabConfig` tem custo único fixo
  (`lab.py:114-115`) — estender o config muda a identidade determinística do experimento se
  os custos entrarem no descritor sem cuidado (a identidade UUID5 inclui `fee_pct`/`slippage_bps`,
  `lab.py:157-166` — a rodada de sensibilidade deve ser experimento distinto ou linha
  adicional, nunca mutação do experimento original); (c) `total_return_gross` existe mas nenhum
  caminho decisório o usa — ligá-lo ao seletor sem o desenho de A6 cria critério implícito.
- **Dependências:** decisão humana **DH-§8.6 / DH-F4.6** (custos B3/FIIs: emolumentos ~0,03%,
  slippage 10 bps; tratamento de proventos) — sem `forward_costs_v1` congelado não há o que
  sensibilizar; **DH-F4.5** (A6: custos ×1,5 — confirmar o multiplicador); depende de **U03**
  (a automação é o upgrade; este problema é o desenho da função de sensibilidade em si).
- **Arquivos a alterar (conferidos):** `learning/lab.py`, `learning/selector.py`,
  `core/contracts.py`, docs Fase 4 (§3.4, §8.1 A6).
- **Critério objetivo de resolução:**
  - Teste novo `tests/test_learning_lab.py::test_sensibilidade_custos_a6` — avaliação sintética
    com custos base e ×1,5; afirmar que o `result_summary` traz as duas linhas (base e
    estresse) e que o veredito A6 é `True` só se PF > 1 com custos ×1,5; e que o experimento
    base mantém o mesmo `experiment_id` de antes da mudança (identidade preservada).
  - Teste novo `tests/test_learning_selector.py::test_a6_sem_custos_estresse_falha_fechado` —
    avaliação sem linha de sensibilidade reprova A6 (fail-closed), nunca assume robustez.
  - Comando: `python -m unittest tests.test_learning_lab tests.test_learning_selector -v`;
    comportamento observável: reaplicar às 15 avaliações em cópia do banco e contar quantas
    mudam de leitura quando os custos sobem ×1,5 (o número é o benefício mensurável do U03).

#### WF-1 — Aritmética do walk-forward errada para B3/FIIs + perda metodológica dos blocos

- **Severidade:** importante.
- **Prioridade: P1** — a justificativa de A8 está errada para B3/FIIs e superestima a equivalência com o WF.
- **Impacto:** o doc diz "≈48 anos para 1d" mas 1d B3 exige 69,6 anos (só vale a 365 dias/ano);
  e os blocos repartem trades de um único backtest global — testam consistência do resultado,
  não do processo de geração de sinal.
- **Risco da correção:** baixo. O que pode quebrar: é correção de documentação + desenho de
  critério; o risco é *conceitual*: se A8 for mantido como "substituto" do WF sem registrar a
  perda metodológica, decisões futuras herdam a superestimação. Nenhum número passado muda
  (nenhuma avaliação foi aprovada por WF).
- **Dependências:** **SEL-1** (a decisão do reparo do `== 6` precisa da aritmética correta);
  **SEL-2** (A8/R4 usam blocos — a semântica "sem avaliação" vs. "falha" precisa estar definida);
  decisão humana **DH-F4.5** (aprovar os critérios do seletor forward, incluindo A8, antes do
  congelamento). Não depende de código de walk-forward em si.
- **Arquivos a alterar (conferidos):** docs Fase 4 (A8, §4.5/§8 — a aritmética por mercado:
  BTC 1h 2,00 anos; 1d cripto 48,0 anos; 1d B3 69,6 anos); futuro `check_criteria_forward`
  em `learning/selector.py` (SEL-2); `strategies/walkforward.py:150-156` (recalcular indicadores
  por janela — documentar, não mudar sem decisão).
- **Critério objetivo de resolução:**
  - Teste novo de documentação executável `tests/test_docs_consistencia.py::test_aritmetica_wf_por_mercado`
    (ou script `scripts/verificar_aritmetica_wf.py`) — afirmar os três números
    (17.530 linhas; 2,00 anos BTC 1h; 48,0 anos 1d cripto a 365 dias/ano; 69,6 anos 1d B3
    a 252 pregões/ano) a partir das constantes do código, e falhar se o doc divergir.
  - Teste novo `tests/test_learning_selector.py::test_bloco_sem_trades_nao_conta_nem_contra`
    — bloco A8 com < 5 trades é "sem avaliação"; com ≥ 2 blocos sem avaliação, A8 é
    inconclusivo, não aprovado (Fase 4 §8.1 A8); e janela WF sem trades tem PF `None` e falha
    — a diferença de tratamento é afirmada em teste, não só em doc.
  - Comportamento observável: o §8.1 A8 da Fase 4 passa a declarar explicitamente que blocos
    testam consistência do resultado (não do processo de geração de sinal) e a aritmética por
    mercado; `grep -c "48 anos" docs/FASE4_ARQUITETURA_TECNICA.md` deixa de sustentar o valor
    errado para B3/FIIs.

#### NMONTHS — `n_months`: docstring vs. código

- **Severidade:** menor.
- **Prioridade: P2** — divergência de documentação; nenhum veredito depende dela hoje (o portão MIN_MONTHS=12 funciona).
- **Impacto:** a docstring diz "12 meses completos" mas o código aceita qualquer mês com ≥1 trade
  (12 meses esparsos em 4 anos passam o portão); a média reamostrada é ponderada por trades,
  não por meses; trade de 31/jan→fev conta só em jan.
- **Risco da correção:** baixo. O que pode quebrar: mudar a *definição* (em vez da docstring)
  mudaria `n_months` de avaliações existentes e o portão do bootstrap — por isso o reparo é
  só documentação + teste de definição, salvo decisão humana em contrário.
- **Dependências:** nenhuma de outros problemas; decisão humana só se for proposta mudança de
  definição (não proposta aqui — sinalizar como decisão em aberto, não tomar).
- **Arquivos a alterar (conferidos):** `strategies/bootstrap.py` (docstring de
  `block_bootstrap_expectancy`, `:28-70`), `learning/lab.py:391` (mês =
  `entry_time.strftime("%Y-%m")`), docs Fase 4 (A2).
- **Critério objetivo de resolução:**
  - Teste novo `tests/test_exp0_bootstrap.py::test_n_months_definicao` — trades em 12 meses
    esparsos (1 trade em jan/2023, 1 em dez/2026, etc.) resultam em `n_months=12` e o bootstrap
    roda; e afirmar que a docstring contém a definição real ("mês com ≥1 trade de entrada;
    média ponderada por trades").
  - Comando: `grep -n "meses completos" strategies/bootstrap.py` deve retornar só a definição
    corrigida; `python -m unittest tests.test_exp0_bootstrap -v`.

#### M13 — Sem regressão de determinismo do bootstrap

- **Severidade:** importante.
- **Prioridade: P1** — a Fase 4 depende do determinismo do bootstrap e nada o guarda por teste.
- **Impacto:** propriedade verificada manualmente (duas execuções → dicts idênticos, sha256
  `91607e09293753bd`) pode regredir silenciosamente numa mudança futura.
- **Risco da correção:** baixo. O que pode quebrar: teste com a configuração de produção
  (seed 7, 10.000 resamples) é mais lento que o sintético atual (seed 42/200 resamples) —
  medir o tempo e, se necessário, isolar o teste na camada lenta; o teste fixa a saída, então
  qualquer mudança legítima de algoritmo exige atualização deliberada do valor esperado.
- **Dependências:** nenhuma de outros problemas; pré-requisito da correção **B5** (Fase 4 §4.1.3
  teste (b) já exige este teste — coordenar para não duplicar).
- **Arquivos a alterar (conferidos):** `tests/test_exp0_bootstrap.py` (`:28` só fixa seed 42/
  200 resamples em sintético).
- **Critério objetivo de resolução:**
  - Teste novo `tests/test_exp0_bootstrap.py::test_determinismo_config_producao` — seed 7,
    10.000 resamples, dados sintéticos fixos: duas execuções no mesmo processo e em processos
    separados (`PYTHONHASHSEED=0` e `12345`) produzem dicts idênticos e o mesmo sha256;
    o valor esperado é fixado no teste.
  - Comando: `python -m unittest tests.test_exp0_bootstrap -v` e
    `PYTHONHASHSEED=0 python -m unittest tests.test_exp0_bootstrap.TestDeterminismoProducao`
    vs. `PYTHONHASHSEED=12345 ...` — saídas idênticas.

#### BORDA — Sem teste de borda de congelamento/corte nem de truncamento de pacote

- **Severidade:** importante.
- **Prioridade: P1** — a fronteira warm-up/corte é o risco técnico nº 2 da Fase 4 (off-by-one = lookahead silencioso).
- **Impacto:** a fronteira não tem teste; sem teste de truncamento, o pacote pode perder o resumo sem ninguém notar.
- **Risco da correção:** baixo. O que pode quebrar: o teste de borda precisa de dados sintéticos
  com timestamps ao redor do congelamento — se usar dados reais, esbarra no holdout (proibido);
  o teste de truncamento depende de `montar_pacote.py`, que ainda não existe (Fase 4 §4.9.2).
- **Dependências:** **F4-BASE** (fora deste escopo — `montar_pacote.py`/`verificar_pacote.py`
  ainda não existem) para a metade de truncamento; **SEL-2**/motor forward para a fronteira
  de avaliação. A metade de congelamento/corte é implementável agora, com dados sintéticos.
- **Arquivos a alterar (conferidos):** `tests/` (novos arquivos; zero ocorrências de
  "congelamento" em `tests/` hoje); futuro `scripts/montar_pacote.py`.
- **Critério objetivo de resolução:**
  - Teste novo `tests/test_forward_fronteira.py::test_nenhum_candle_congelado_na_janela` —
    série sintética com congelamento T: afirmar que nenhum candle com `timestamp <= T` entra
    na janela avaliada e que o primeiro avaliado é o primeiro com `timestamp > T`;
    e `::test_warmup_nao_pontuado` — trades do warm-up (250 candles) não entram na avaliação.
  - Teste novo (quando `montar_pacote.py` existir)
    `tests/test_pacote.py::test_pacote_truncado_30_porcento_mantem_resumo` — truncar o pacote
    em 30% e afirmar que resumo + provas continuam legíveis (Fase 4 §4.9.2 item 3).
  - Comando: `python -m unittest tests.test_forward_fronteira -v`; comportamento observável:
    introduzir off-by-one proposital no código de fronteira faz o teste falhar (teste de
    mutação manual, registrado no relatório da implementação).

#### R1-DOC — Docstring do R1 não diz "unilateral"

- **Severidade:** menor.
- **Prioridade: P2** — falta só a palavra na docstring; a cauda já foi verificada como unilateral e coerente.
- **Impacto:** quem lê a docstring não sabe que o p-valor é de cauda superior unilateral.
- **Risco da correção:** baixíssimo. O que pode quebrar: nada — mudança só de texto.
- **Dependências:** nenhuma.
- **Arquivos a alterar (conferidos):** `strategies/r1.py:84-90` (`r1_pvalue`, docstring
  "Valor-p do R1: (1 + simulações >= observado) / (1 + total)").
- **Critério objetivo de resolução:**
  - `grep -n "unilateral" strategies/r1.py` retorna a docstring com "cauda superior unilateral"
    e a coerência com a hipótese direcional; teste
    `tests/test_exp0_r1.py::test_r1_docstring_diz_unilateral` (ou checagem em
    `test_docs_consistencia.py`) afirma a presença da palavra. Comando:
    `python -m unittest tests.test_exp0_r1 -v`.

#### PF-3 — PF com 3 semânticas divergentes

- **Severidade:** importante.
- **Prioridade: P1** — "PF" significa 3 coisas diferentes conforme o módulo; um corte pode passar numa e falhar na outra.
- **Impacto:** `strategies/metrics.py:89-100` retorna `inf` sem perdas; `learning/engine.py:63-88`
  `_cell` retorna `None` (a docstring diz "mesma definição" — falso); `learning/selector.py:105-115`
  retorna `inf`; o caso medido (SEL-PF, fora deste escopo) já mostrou divergência 1,28 vs 1,12.
- **Risco da correção:** médio. O que pode quebrar: (a) unificar muda valores de PF em células
  já gravadas (as que tinham `None` por ausência de perdas passam a `inf` ou vice-versa) —
  os registros gravados não são reescritos; a mudança vale para avaliações futuras e a
  divergência histórica é registrada; (b) `_verdict` (B5, outro escopo) trata `None` e `inf`
  de forma distinta — coordenar com a correção B5; (c) testes existentes que afirmam o
  comportamento divergente precisam ser enumerados e atualizados por desenho, não em silêncio.
- **Dependências:** correção **B5** (outro escopo — `_verdict` e `_global_confidence` leem PF);
  **PF-inf** (a semântica de `inf` no critério 2 é decidida junto); **SEL-PF** (fora deste
  escopo — o PF de regime do seletor usa soma de `return_net` vs. PnL em moeda do motor; a
  unificação da semântica sem-perdas não resolve a divergência de base de cálculo).
- **Arquivos a alterar (conferidos):** `strategies/metrics.py`, `learning/engine.py`,
  `learning/selector.py`.
- **Critério objetivo de resolução:**
  - Teste novo `tests/test_pf_semantica.py::test_pf_sem_perdas_unico` — mesmo conjunto de
    trades sem perdas passado às três funções (`metrics.profit_factor`, `engine._cell`,
    `selector._regime_stats`) devolve o mesmo valor (`inf`, conforme a semântica decidida e
    documentada); e `::test_pf_sem_trades_none_em_todas` — sem trades, as três devolvem `None`.
  - Teste novo `tests/test_pf_semantica.py::test_docstring_cell_nao_mente` — a docstring de
    `_cell` deixa de afirmar "mesma definição" salvo se for verdade após a unificação.
  - Comando: `python -m unittest tests.test_pf_semantica -v`; comportamento observável:
    reaplicar às 15 avaliações em cópia do banco e listar as células cujo PF muda com a
    unificação (lista registrada; nenhuma linha gravada é editada).

#### PF-inf — PF `inf` passa no critério 2

- **Severidade:** menor.
- **Prioridade: P1** — severidade menor, mas afeta diretamente uma aprovação: `inf` (sem perdas) passa o corte 1,2 sem distinção.
- **Impacto:** uma combinação sem nenhuma perda observada passa o critério de PF como se tivesse PF alto.
- **Risco da correção:** baixo-médio. O que pode quebrar: endurecer o critério 2 para `inf`
  (ex.: exigir n mínimo maior, ou tratar `inf` como "sem informação sobre perdas") pode
  reprovar células que hoje passam — nenhuma aprovação passada dependia disso (seletor 7/7
  `ficar_de_fora`), mas o comportamento muda e precisa ser registrado; afrouxar seria
  proibido (enfraquecer critério).
- **Dependências:** **PF-3** (a semântica de `inf` é decidida lá); correção **B5** (outro escopo
  — `_verdict` também trata `PF is None or > 1`); decisão humana **DH-F4.5** (aprovar os
  critérios do seletor, incluindo o tratamento de `inf`, antes do congelamento).
- **Arquivos a alterar (conferidos):** `learning/selector.py:218-222` (critério 2:
  `profit_factor is not None and profit_factor > MIN_PROFIT_FACTOR` — `inf > 1,2` é `True`).
- **Critério objetivo de resolução:**
  - Teste novo `tests/test_learning_selector.py::test_pf_inf_nao_passa_sozinho` — célula com
    `profit_factor=inf` e n pequeno (ou sem perdas observadas) não passa o critério 2 sozinha
    (conforme a regra decidida: ex.: `inf` exige n ≥ 30 **e** registro explícito de
    "sem perdas observadas"); e `::test_pf_inf_com_amostra_passsa` — o caso legítimo
    (se houver) continua passando.
  - Comando: `python -m unittest tests.test_learning_selector -v`; comportamento observável:
    `check_criteria` sobre célula sintética `inf`/n=4 devolve motivo explícito distinguindo
    "PF infinito por ausência de perdas" de "PF > 1,2 medido".

#### I13 — `bootstrap_eval` engole qualquer `ValueError` em `None` silencioso, descarta `n_months`

- **Severidade:** importante.
- **Prioridade: P1** — é o mecanismo que transformou bug de programação em "falta de evidência" (parte do B5).
- **Impacto:** 4 causas distintas devolvem o mesmo `None` indistinguível (<12 meses; listas com
  tamanhos diferentes; `ci` inválido; sem trades); o motivo da ausência nunca é registrado.
- **Risco da correção:** baixo-médio. O que pode quebrar: (a) `bootstrap_eval` é usada em
  `lab.py:393` — mudar seu contrato de erro muda o comportamento do lab para entradas inválidas
  (por desenho: erro de programação deve falhar o experimento com rollback, não virar `None`);
  (b) testes existentes que dependem do `None` silencioso precisam ser enumerados; (c) o wrapper
  legado deve continuar compatível (Fase 4 §4.1.3 item 2).
- **Dependências:** correção **B5** (outro escopo — Fase 4 §4.1.3 já desenha
  `bootstrap_eval_detailed` com `BootstrapOutcome`; este item é a execução desse desenho no
  `adapters.py`); **NMONTHS** (o `n_months` devolvido precisa da definição correta).
- **Arquivos a alterar (conferidos):** `learning/adapters.py:194-219`.
- **Critério objetivo de resolução:**
  - Testes da Fase 4 §4.1.3 (itens c, e, i): `tests/test_learning_adapters.py::test_entrada_invalida_levanta`
    (listas de tamanhos diferentes e `ci` fora de (0,1) levantam `BootstrapEntradaInvalida`,
    nunca viram `None`); `::test_detailed_distingue_sem_trades_de_poucos_meses` (status
    `sem_trades` vs. `poucos_meses` com `n_months` correto, ex.: 4); `::test_wrapper_legado_compativel`
    (`bootstrap_eval` continua devolvendo `None`/`BootstrapResult` como antes nos casos legítimos).
  - Comando: `python -m unittest tests.test_learning_adapters -v`; comportamento observável:
    reproduzir as 4 causas do diagnóstico e afirmar que cada uma produz saída distinta
    (status/motivo diferente), nunca o mesmo `None` silencioso.

---

### 3.2 Integridade, memória e dados

#### N1 — `-0.0` quebra a cadeia de hashes

- **Severidade:** bloqueador. **Prioridade: P0** — um único append com `-0.0` trava a memória em somente-leitura.
- **Impacto:** o SQLite grava `-0.0` como `0.0` em REAL, mas o JSON canônico distingue os dois, então a verificação de integridade falha por divergência de `record_hash`.
- **Risco da correção:** baixo. Normalização canônica é puramente aditiva no caminho de escrita/verificação; o que pode quebrar são testes que afirmem o valor literal `-0.0` em algum campo persistido (devem ser enumerados, não ajustados silenciosamente).
- **Dependências:** nenhuma correção antes; nenhuma decisão humana.
- **Arquivos a alterar (conferidos):** `core/memory.py` (`_normalize`, linhas 792–846 — o ramo `isinstance(value, float)` hoje devolve o valor sem normalizar o sinal de zero) e `core/contracts.py` (`_canonical_value`, linhas 114–152 — sem ramo para `float`; é o ponto onde `np.timedelta64` também falha, ver N2).
- **Correção (plano):** normalização canônica `-0.0 → 0.0` nos dois pontos, no mesmo lugar onde já se tratam `bool → int`, `NaN → ValueError` e escalares numpy: em `_normalize`, `if value == 0.0: return 0.0` (cobre `-0.0` e `0.0`); em `_canonical_value`, o mesmo ramo para `float` (incluindo o valor vindo de `.item()` de escalar numpy). A normalização deve acontecer **antes** do cálculo do hash e **antes** da gravação, nos dois caminhos, para que escrita e verificação usem o mesmo valor. Não tocar em nenhuma linha existente do banco.
- **Como provar que nenhuma linha existente quebra (a cadeia atual é íntegra):** (1) antes da correção, em cópia do banco por API online de backup em `/tmp` (nunca no real), rodar `verify_integrity()` e registrar `ok`, 21.923 linhas nas 15 tabelas append-only, 0 divergências — é o estado já atestado pelo diagnóstico (§6); (2) depois da correção, repetir `verify_integrity()` na mesma cópia (sem nenhum append novo) e exigir o mesmo veredito `ok` e a mesma contagem — a correção só muda o caminho de escrita, não re-hash nenhuma linha existente; (3) como a normalização só altera o valor `-0.0` (que não existe no banco real — nenhuma linha o contém, pois a cadeia está íntegra), nenhuma linha existente muda de hash. Comando: `python -c "from core.memory import Memory; m=Memory('copia.sqlite', read_only=True); print(m.verify_integrity())"` antes e depois, comparando `verdict`, `rows_checked` e `mismatches`.
- **Critério objetivo de resolução — teste de regressão (a criar):** `tests/test_core_memory.py::test_append_minus_zero_preserves_chain` (nome provável; ou novo `tests/test_core_normalization.py`): em banco temporário, fazer append de um `PerformanceSnapshot` (ou registro mínimo equivalente) com `total_return=-0.0`, depois `verify_integrity()` e exigir `verdict == "ok"` e 0 divergências. **Reprodução da falha antes da correção (obrigatória):** o mesmo teste, sem a correção, deve falhar exatamente como o diagnóstico reproduziu — append com `-0.0`, SQLite armazena `0.0`, `verify_integrity()` = falha com `record_hash` divergente em `seq=16` (no cenário reproduzido). O teste deve ser rodado antes da correção para demonstrar a falha (teste vermelho) e depois para demonstrar a correção (teste verde). Comportamento observável: após a correção, o valor lido de volta é `0.0` e a cadeia permanece `ok`; antes, a memória entraria em somente-leitura.

#### H1 — Holdout lido sem `open_holdout`

- **Severidade:** bloqueador. **Prioridade: P0** — o "holdout fechado" não se sustenta no próprio caminho de carga.
- **Impacto:** o script que gerou as 21.923 linhas lê o período de 4 anos e divide o desenvolvimento sem aprovação nem consumo, contornando a governança de acesso ao holdout.
- **Risco da correção:** médio. Fechar o caminho pode quebrar os scripts de diagnóstico e o teste de regressão que dependem de `history_4y/`; o que pode quebrar é a reprodutibilidade dos resultados EXP-1/EXP-2 se o acesso passar a exigir aprovação/consumo sem um caminho de leitura legítimo para reexecução.
- **Dependências:** decisão humana **D-§8-3** (obrigatória antes de qualquer correção); G-LUFFY (o gate que autoriza o trabalho); F4-BASE (o desenho do caminho forward substitui o caminho de carga).
- **Arquivos a alterar (conferidos):** `scripts/primeira_carga_fase3.py:240-244` (`period="4y"` + `split_development` direto), `scripts/reevaluate_lab.py:154`, `scripts/diagnose_regime.py:68,127`, `scripts/diagnose_macd_1h.py:172`, `tests/test_learning_lab.py:459-460` (lê `history_4y` no teste de regressão), `strategies/holdout.py` (público/importável), `core/governance.py` (`guard_abertura_holdout` / `open_holdout`).
- **Opções de decisão — NÃO ESCOLHIDO, apresentar ao Kaua/Atlas (D-§8-3):**
  - **Opção A — Validar retroativamente as cargas passadas como fato consumado.** As 21.923 linhas (e os resultados EXP-1/EXP-2 derivados delas) são registradas como fato consumado, com um registro append-only declarando que a carga ocorreu sem `open_holdout`, por quê, e que não será repetida; daqui em diante, todo script que leia o período de 4 anos exige `open_holdout` com aprovação/consumo. Consequência: preserva a reprodutibilidade e o histórico sem reescrevê-lo; custo: aceita-se formalmente que a governança foi contornada uma vez, e o registro dessa exceção fica permanente na cadeia. Os testes de regressão que leem `history_4y/` passam a ser executados somente sob sessão de holdout aberta com aprovação (ou são reescritos para usar dados sintéticos/fixtures — ver abaixo).
  - **Opção B — Exigir `open_holdout` com aprovação/consumo em todo script que leia o período de 4 anos, sem validação retroativa.** Nenhuma leitura de `history_4y/` sem sessão aberta e consumo único; as cargas passadas ficam marcadas como "sem sessão registrada" até decisão posterior. Consequência: governança íntegra daqui em diante, mas os resultados já gravados ficam com proveniência contestada até que se decida o destino deles (manter com ressalva, ou invalidar e reexecutar sob sessão — o que exigiria reabrir o holdout, proibido sem aprovação específica). Custo maior e destino dos dados existentes indefinido.
  - **Destino dos testes de regressão que leem `history_4y/` (vale para A e B, a decidir junto):** (i) mantê-los, mas executá-los somente sob sessão `open_holdout` com aprovação registrada (o teste passa a declarar a sessão no nome/log); (ii) reescrevê-los com fixtures sintéticas que reproduzam a forma dos dados sem tocar no holdout (perde-se a regressão sobre dados reais); ou (iii) removê-los e substituí-los por hashes + relatório de execução arquivado (o padrão já previsto na Fase 4 §4.9.2 item 8 para o pacote). Nenhuma das três foi escolhida aqui.
- **Critério objetivo de resolução:** teste a criar `tests/test_core_holdout_access.py::test_load_4y_sem_sessao_recusado` (o arquivo `test_core_holdout_access.py` já existe e trata do acesso — verificar o que ele já cobre antes de duplicar): em banco temporário, chamar o caminho de carga (`load_history(..., period="4y")` + `split_development`) sem sessão de holdout aberta e exigir recusa explícita (`PermissionError` ou equivalente) **e** registro da tentativa negada como `ApprovalRecord` rejeitado; com sessão aberta e consumo, exigir sucesso e exatamente 1 consumo registrado em `approval_consumptions`. Comando de prova adicional (somente leitura, sem abrir o holdout): `grep -rn "period=\"4y\"\|history_4y" scripts/ tests/ strategies/ --include="*.py"` deve listar zero ocorrências fora do caminho guardado após a correção. Comportamento observável: nenhum script de diagnóstico roda sobre 4 anos sem sessão; o zip/pacote não contém entradas `storage/history_4y/` (verificação: `unzip -l pacote.zip | grep history_4y` vazio).

#### G-LUFFY — Gates do Luffy sem efeito; Fase 4 formalmente bloqueada por gate morto

- **Severidade:** bloqueador. **Prioridade: P0** — sem decisão explícita substituindo o gate, os experimentos 4.2+ e a entrega final seguem bloqueados.
- **Impacto:** 9 menções em `docs/FASE4_ARQUITETURA_TECNICA.md:59, 557, 627, 644, 661, 695, 707` e `docs/RELATORIO_FASE3.md:299` condicionam experimentos forward, revisão final e entrega ao veredito favorável do Luffy, que saiu da operação em 08/12/2026.
- **Risco da correção:** baixo. É alteração documental; o que pode quebrar é deixar uma menção residual ao Luffy como gate (auditoria futura leria o doc errado) — mitigar com busca exaustiva por "Luffy" após a edição.
- **Dependências:** decisão humana **D-§8-1** (substituir o gate morto) e **F4-§9.5-2** (veredito do Luffy sobre a Fase 3 e o que fazer se reprovar por mérito); nenhuma correção de código antes.
- **Arquivos a alterar (conferidos):** `docs/FASE4_ARQUITETURA_TECNICA.md` (§1.4, §9.1, §9.3 item 5, §9.5 nº 2 e demais menções), `docs/RELATORIO_FASE3.md:299`. Nenhum arquivo de código: verificado que não há gate do Luffy em `learning/`, `core/` ou `strategies/`.
- **O que precisa ser atualizado nos docs para a auditoria do Atlas (detalhe):** (1) substituir em cada menção "veredito do Luffy" por "veredito do Atlas (auditor a partir de 08/12/2026)" e registrar a decisão humana que faz a substituição (quem decide, quando, com qual escopo de governança); (2) manter o estado do veredito NÃO VERIFICADO da Fase 3 — ele não desaparece com a saída do Luffy; o doc deve dizer explicitamente que a Fase 3 não será "declarada concluída" sem nova revisão do Atlas; (3) o processo de auditoria §4.9.2 **continua válido com outro auditor**: manifesto gerado por script, recibo hash por hash, ordem resistente a corte, teste de truncamento, partes numeradas, checklist de envio com log — nada disso depende do DeepSeek; o que muda é apenas o destinatário/canal (Atlas já está no canal do ChatGPT usado pela equipe) e o nome do auditor no recibo; o §4.9.2 item 5 e §9.2 item 3 devem ser reescritos para dizer "auditor" em vez de "Luffy/DeepSeek" e para registrar que o limite de leitura do canal anterior (8–31%) é um risco de entrega genérico, não específico do DeepSeek; (4) o §9.1 deve ganhar uma linha de estado: gate substituído por decisão (data + referência), e o §9.5 nº 2 deve ser marcado como resolvido ou reescrito; (5) `docs/RELATORIO_FASE3.md:299` deve ser corrigido no mesmo commit documental.
- **Critério objetivo de resolução:** `grep -rn "Luffy" docs/FASE4_ARQUITETURA_TECNICA.md docs/RELATORIO_FASE3.md` deve retornar zero ocorrências com função de gate (ocorrências históricas em contexto narrativo são permitidas somente se marcadas como históricas); e `grep -rn "Atlas" docs/FASE4_ARQUITETURA_TECNICA.md` deve mostrar o Atlas como auditor nas seções §1.4, §9.1 e §9.5 nº 2. Prova adicional: um `grep -c "veredito do Luffy"` = 0. Comportamento observável: um leitor que só leia §9.1 entende quem audita agora e qual decisão destravou a fase, sem precisar saber quem era o Luffy.

#### F4-BASE — Fase 4 sem base no repositório

- **Severidade:** bloqueador. **Prioridade: P0** — bloqueia o início da Fase 4 (não a operação atual; não é defeito do sistema atual).
- **Impacto:** não existem `storage/forward/`, `evidencias/`, `docs/CONVENCOES_CONTAGEM.md`, `scripts/montar_pacote.py`, `scripts/verificar_pacote.py`, nem `segment="forward"` no código; o `.gitignore` ignora `storage/*` sem exceção.
- **Risco da correção:** baixo. É criação de base (diretórios, docs, scripts novos), sem tocar em código existente; o que pode quebrar é versionar dado errado por engano se a exceção do `.gitignore` for ampla demais (mitigar com exceção estreita, só `storage/forward/`).
- **Dependências:** G-LUFFY (a base só é criada após o gate ser substituído); decisões humanas **F4-§9.5-7** (instantes de congelamento), **F4-§9.5-8** (versionamento de `storage/forward/`), **F4-§9.5-9** (hospedagem do agendador), **F4-§9.5-13** (emenda de vocabulário `forward`); D2/I7 e D6 (a convenção de contagem e a atestação entram na base).
- **Arquivos a criar/alterar (conferidos — nenhum existe hoje; verificado por `ls`):** criar `storage/forward/` (com `lotes/`), `evidencias/`, `docs/CONVENCOES_CONTAGEM.md`, `scripts/montar_pacote.py`, `scripts/verificar_pacote.py`, `scripts/verificar_preparacao_fase4.py` (gate G4.1, Fase 4 §4.1.1), `docs/FREEZE_FORWARD_v1.json` (gerado por script a partir dos manifestos de `storage/history_4y/`, nunca digitado à mão); alterar `.gitignore` (exceção `!storage/forward/`); alterar `learning/lab.py` (aceitar `segment="forward"` no vocabulário de segmentos) e `core/contracts.py` (emenda aditiva do vocabulário — sem ALTER TABLE, sem mudar contratos C1–C15).
- **O que falta criar da base da Fase 4 (detalhe):** (1) `storage/forward/<fonte>/<SIMBOLO>_<tf>_forward.csv` + lotes imutáveis + manifesto JSON por lote (§4.2.5.1); (2) `evidencias/` versionado com logs de suíte e JSONs de carga (§4.9.1); (3) `docs/CONVENCOES_CONTAGEM.md` declarando num só lugar que "linhas" = soma das 15 tabelas append-only, com `schema_meta` e `sqlite_sequence` excluídos, e que o script de verificação imprime as duas contagens (resolve D6); (4) `scripts/montar_pacote.py` (manifesto gerado, falha se arquivo citado faltar) e `scripts/verificar_pacote.py` (responde COMPLETO/INCOMPLETO antes de qualquer análise de mérito); (5) exceção no `.gitignore`: `storage/*` ignorado, `!storage/forward/` incluído, com os manifestos JSON sempre commitados junto; (6) `segment="forward"` no vocabulário de segmentos (`learning/lab.py` + `core/contracts.py`, aditivo), com o teste de regressão de separação (§4.2.5.3) afirmando que nenhuma função de backtest/walk-forward/R1/bootstrap aceita DataFrame de origem forward.
- **Critério objetivo de resolução:** script de verificação `ls -d storage/forward evidencias && test -f docs/CONVENCOES_CONTAGEM.md scripts/montar_pacote.py scripts/verificar_pacote.py` com exit 0; `python scripts/verificar_preparacao_fase4.py` (gate G4.1) com exit 0 após a base existir; `grep -rn '"forward"' learning/lab.py core/contracts.py` com ≥1 ocorrência; e `git check-ignore -v storage/forward/teste.csv` mostrando que o caminho **não** é ignorado, enquanto `git check-ignore -v storage/history/BTC_1h.csv` mostra que o histórico continua ignorado. Comportamento observável: um clone limpo do repo contém a base da Fase 4 e o gate G4.1 passa.

---

#### D2/I7 — Atestação da âncora desatualizada

- **Severidade:** importante. **Prioridade: P1** — um terceiro que siga o procedimento do doc falha na comparação, mesmo com manifesto e espelho íntegros.
- **Impacto:** `docs/PROVA_ANCORA_EXTERNA.md` lista 3 checkpoints e hashes `b66c5aee…`/`94c7032f…`, mas o estado atual tem 4 checkpoints e hashes `91b2d120…`/`1686131d…`.
- **Risco da correção:** baixo. É regeneração documental por script; o que pode quebrar é a atestação ficar desatualizada de novo na próxima publicação (mitigar com a regeneração automática no gate G4.1 — ver F4-BASE).
- **Dependências:** M4 (o manifesto/espelho precisam estar consistentes antes de atestar); M10 (o nome correto "espelho local" entra na atestação); nenhuma decisão humana (a regeneração automática já é desenho da Fase 4 §4.9.2 item 5).
- **Arquivos a alterar (conferidos):** `docs/PROVA_ANCORA_EXTERNA.md` (linhas 3, 27–30 conferidas: data 07/12/2026, hashes antigos), `scripts/verificar_ancora.py` (já existe; deve passar a regenerar/falhar se desatualizado), processo de publicação (publicação de checkpoint regenera a atestação e falha se ela não for commitada junto).
- **Critério objetivo de resolução:** `python scripts/verificar_ancora.py` com exit 0 **e** `sha256sum docs/memory_checkpoints.json ~/.orion-anchors/memory_checkpoints.json` conferindo com os hashes escritos no doc (comparação feita por script, não à vista: um script `scripts/verificar_atestacao.py` ou o próprio gate G4.1 compara os 4 checkpoints e os 2 hashes e falha se divergir). Comportamento observável: após a correção, qualquer pessoa que rode o procedimento do doc obtém os mesmos hashes.

#### D6 — Convenção de contagem de linhas nunca declarada

- **Severidade:** importante. **Prioridade: P1** — auditor que conte todas as tabelas encontra uma divergência inexistente.
- **Impacto:** o banco real tem 17 tabelas e 21.927 linhas totais, mas 15 tabelas append-only somam 21.923; sem convenção declarada, as duas contagens parecem contradizer-se.
- **Risco da correção:** baixo. Só documentação + script de verificação; nada no banco muda.
- **Dependências:** M6/D8 (o manifesto precisa declarar `coverage`/`tables_covered` para a contagem dupla fazer sentido); F4-BASE (o doc é criado como parte da base).
- **Arquivos a alterar (conferidos):** criar `docs/CONVENCOES_CONTAGEM.md` (não existe hoje); alterar o script de verificação (o que imprime a contagem — a criar ou o existente em `scripts/`, a identificar na implementação) para imprimir as duas contagens.
- **Critério objetivo de resolução:** `test -f docs/CONVENCOES_CONTAGEM.md` e, em cópia do banco em `/tmp` (somente leitura no real), a consulta `SELECT (SELECT COUNT(*) FROM sqlite_master WHERE type='table' AND name NOT IN ('schema_meta','sqlite_sequence')) AS tabelas_append_only;` combinada com a contagem por tabela deve produzir 15 tabelas / 21.923 linhas e 17 tabelas / 21.927 linhas — os dois números impressos pelo script de verificação, iguais aos declarados no doc. Comportamento observável: o script imprime as duas contagens e o doc explica a diferença (`schema_meta: 2`, `sqlite_sequence: 2`, e a origem do 7º `integrity_reports` — M3, já explicado no diagnóstico §6).

#### G1 — Escopo `experimento` sem verificação em produção

- **Severidade:** importante. **Prioridade: P0** — a governança de experimentos é declarada, não imposta; qualquer código pode gravar experimento sem aprovação.
- **Impacto:** nenhum código de produção chama `require()`/`guard_*` fora de `core/`; `learning/lab.py:run_experiment` e `learning/engine.py` gravam sem checar aprovação.
- **Risco da correção:** médio. Impor o guard pode quebrar fluxos legítimos que hoje gravam sem aprovação (carga inicial, reexecuções, testes); o que pode quebrar são os scripts existentes que chamam `run_experiment`/`learn()` sem passar por `require()` — cada chamador precisa ser enumerado antes.
- **Dependências:** nenhuma correção antes; decisão humana: confirmar que o escopo `experimento` passa a ser exigido em produção (é aplicação de regra já desenhada, não criação de regra nova — mas a enumeração dos chamadores legítimos e o destino deles é decisão de desenho a registrar; se o Atlas quiser isentar algum caminho, isso é decisão humana a registrar).
- **Arquivos a alterar (conferidos):** `learning/lab.py` (`run_experiment`, linha 240), `learning/engine.py` (`learn()`), `core/governance.py` (`require`, linha 108; `guard_*`, linhas 147–181).
- **Critério objetivo de resolução:** teste a criar `tests/test_learning_lab.py::test_run_experiment_sem_aprovacao_recusado` (ou novo `tests/test_governance_production.py`): em banco temporário, chamar `run_experiment` sem `ApprovalRecord` de escopo `experimento` e exigir `PermissionError` **e** registro da negação; com aprovação vinculada e consumo único, exigir sucesso e 1 consumo. Comando de prova: `grep -rn "require(\|guard_" learning/lab.py learning/engine.py` deve mostrar ≥1 chamada em cada caminho de gravação após a correção. Comportamento observável: tentativa sem aprovação é recusada e registrada; nenhuma gravação de experimento acontece sem aprovação.

#### T1 — `data_manifest` não persistido

- **Severidade:** importante. **Prioridade: P1** — impossível reconstruir exatamente quais dados geraram uma avaliação.
- **Impacto:** `learning/lab.py:333-340` usa o manifesto só na identidade uuid5 do experimento; 0 ocorrências de "manifest" em `experiments`/`evaluations` no banco; `MarketBar.manifest_ref`/`SeriesManifest` (C1) nunca construídos fora de testes.
- **Risco da correção:** médio. Persistir o manifesto exige decidir onde (campo novo em tabela nova vs. `result_summary` — ver abaixo); o que pode quebrar é a identidade determinística do experimento se o descritor mudar (a identidade uuid5 inclui o manifesto — qualquer mudança no formato muda `experiment_id` de experimentos futuros, não dos já gravados).
- **Dependências:** Q1, Q2, GAPS, PROV (o manifesto só vale se carregar qualidade/proveniência); D6 (a convenção de contagem do manifesto); nenhuma decisão humana (a Fase 4 §3.1 já desenha `data_manifest_ref` obrigatório — confirmar na implementação que é emenda aditiva, não mudança de contrato).
- **Arquivos a alterar (conferidos):** `learning/lab.py` (linhas 333–340, `_manifest_from_df` linha 179, `_descriptor` linha 154–169), `core/contracts.py` (`SeriesManifest`, `MarketBar.manifest_ref`, `EvaluationRecord` — emenda aditiva `data_manifest_ref`).
- **Critério objetivo de resolução:** teste a criar `tests/test_learning_lab.py::test_experiment_persiste_data_manifest_ref`: rodar `run_experiment` em banco temporário com manifesto conhecido (hash de arquivo + fonte + `period_end`) e exigir que a avaliação gravada cite `data_manifest_ref` igual ao manifesto de entrada; consulta de prova em cópia do banco: `SELECT COUNT(*) FROM evaluations WHERE data_manifest_ref IS NULL OR data_manifest_ref = ''` deve ser 0 para avaliações criadas após a correção. Comportamento observável: dada uma `evaluation_id`, um auditor recupera o manifesto e, a partir dele, o arquivo de dados exato (hash confere com `sha256sum` do arquivo).

#### N2 — `np.timedelta64` quebra o hash

- **Severidade:** importante. **Prioridade: P1** — append com timedelta trava em vez de serializar.
- **Impacto:** `TypeError: Object of type timedelta is not JSON serializable` em `core/contracts.py:_canonical_value` (o `.item()` não tem ramo para timedelta).
- **Risco da correção:** baixo. Adicionar um ramo de conversão (timedelta → ISO 8601 / total de segundos, a definir) é local; o que pode quebrar é a escolha do formato divergir entre `_canonical_value` e `_normalize` (os dois devem usar a mesma conversão — ver N1).
- **Dependências:** N1 (a mesma função `_canonical_value` é alterada; fazer as duas correções no mesmo commit de correção, com testes separados).
- **Arquivos a alterar (conferidos):** `core/contracts.py` (`_canonical_value`, linhas 114–152; o ramo numpy `.item()` está nas linhas 133 e seguintes).
- **Critério objetivo de resolução:** teste a criar `tests/test_core_contracts.py::test_canonical_value_timedelta64`: `canonical_json({"d": np.timedelta64(5, "D")})` deve retornar string válida e determinística (mesmo resultado em duas execuções), sem `TypeError`; e o append de um registro contendo o valor deve passar em `verify_integrity()` com `ok`. Antes da correção, o mesmo teste deve levantar `TypeError` (teste vermelho). Comportamento observável: nenhum append trava por timedelta; o valor serializado é legível e reproduzível.

#### Q1 — Volume zero real nos dados

- **Severidade:** importante. **Prioridade: P1** — dados inválidos entram no backtest sem registro; SELL opera sobre candles sem volume.
- **Impacto:** `storage/history/coinbase/BTC_1h.csv` tem 10 candles com volume 0 (2025-10-25 16:00–20:00 UTC e 2026-05-08 02:00–06:00 UTC); o bloco de out/2025 está na janela dev; `data/history.py:156-157,201-202` só descarta volume < 0.
- **Risco da correção:** médio. Sinalizar/bloquear volume zero muda resultados de backtest existentes (o TrendRSI já bloqueia BUY com ratio 0, mas SELL não depende de volume); o que pode quebrar são avaliações históricas que passam a excluir candles — os números mudam por desenho e devem ser re-executados e declarados, não ajustados silenciosamente.
- **Dependências:** U05 (a detecção sistemática é o upgrade; a correção mínima aqui é a sinalização); GAPS (a qualidade do lote passa a ser um campo só); decisão humana: a preferência do Atlas (06/12/2026) já registrada — volume zero nunca é dado válido sem sinalizar — mas o destino (quarentena vs. rejeição vs. flag com bloqueio de SELL) é decisão a confirmar (ver U05).
- **Arquivos a alterar (conferidos):** `data/history.py` (linhas 156–157, 201–202; manifesto sem campo de volume zero), `indicators/validation.py:62-69` (warning em `df.attrs` que nada lê), `strategies/trend_rsi.py` (bloqueio de BUY com ratio 0; SELL sem dependência de volume), manifestos de `storage/history/`.
- **Critério objetivo de resolução:** teste a criar `tests/test_data_history.py::test_volume_zero_sinalizado_no_manifesto`: carregar série sintética com 2 candles de volume 0 e exigir que o manifesto devolvido contenha `n_volume_zero == 2` com os timestamps, e que o warning de `indicators/validation.py` seja lido (não só emitido) por ao menos um consumidor — ou, se a decisão for bloqueio, que o backtest recuse/ignore esses candles e o relatório declare a exclusão. Comando de prova sobre os dados reais (somente leitura): `awk -F, '$6==0' storage/history/coinbase/BTC_1h.csv | wc -l` deve ser 10 antes da correção (o fato) e o manifesto regenerado deve listar os 10 timestamps. Comportamento observável: nenhum candle de volume 0 entra numa avaliação sem estar listado no manifesto/relatório.

#### Q2 — Fallback troca timeframe silenciosamente

- **Severidade:** importante. **Prioridade: P1** — série 1h pode ser silenciosamente substituída por série diária sem que nada registre a troca.
- **Impacto:** `data/collector.py:33-40` (conferido: linhas 33–40, Yahoo 1h falha → Brapi diário 1d); o DF não carrega timeframe; `collect()` nem recebe timeframe.
- **Risco da correção:** baixo. Carregar o timeframe no DF/manifesto e registrar a troca é aditivo; o que pode quebrar são consumidores que assumem o timeframe pedido sem checar (devem passar a validar e recusar divergência).
- **Dependências:** T1 (o manifesto persistido é onde a troca fica registrada); U05 (a detecção de divergência entre fontes é o upgrade correspondente).
- **Arquivos a alterar (conferidos):** `data/collector.py` (linhas 3–40, `collect()` sem parâmetro de timeframe, fallback Yahoo → Brapi).
- **Critério objetivo de resolução:** teste a criar `tests/test_data_collector.py::test_fallback_registra_troca_de_timeframe`: mockar Yahoo falhando (429) e Brapi devolvendo 1d para um pedido 1h, e exigir que o retorno/manifesto contenha `timeframe_solicitado="1h"`, `timeframe_recebido="1d"`, `fonte="brapi"` e `fallback=True`; e que um consumidor que exija 1h recuse o DF (ou o marque explicitamente). Comportamento observável: nenhuma troca de timeframe acontece sem registro; um `grep` no log/manifesto mostra a troca.

#### IDX — `verify_integrity` O(n), sem índices além de PK/`seq`

- **Severidade:** importante. **Prioridade: P2** — aceitável hoje (19.750 linhas em 0,68 s → ~7 s a 200 mil linhas); verificação e consultas degradam com o crescimento do banco.
- **Impacto:** nenhum `CREATE INDEX` no DDL (`core/memory.py:188-461`); `_append` faz `MAX(seq)` + último hash por linha, apoiado no índice UNIQUE — ok.
- **Risco da correção:** baixo. Criar índices é aditivo e não muda hashes (índices não entram na cadeia); o que pode quebrar é um índice criado sobre coluna errada mascarar um gargalo real (medir antes e depois).
- **Dependências:** nenhuma; medir junto com U12 (o cache incremental muda o perfil de leitura).
- **Arquivos a alterar (conferidos):** `core/memory.py` (DDL, linhas 188–461).
- **Critério objetivo de resolução:** teste/benchmark a criar `tests/test_core_memory_perf.py::test_verify_integrity_tempo_limitado` (ou script de benchmark em `scripts/`, a decidir): com banco sintético de 200 mil linhas, `verify_integrity()` deve completar em menos de 7 s (o valor medido sem índices) — ou, se o índice não for o gargalo, o benchmark deve declarar o tempo medido e o plano registra que IDX foi medido e arquivado, não corrigido por palpite. Comando de prova: `python -c` com `time.perf_counter()` ao redor de `verify_integrity()` antes e depois, em banco sintético idêntico. Comportamento observável: tempo de verificação publicado antes/depois; consultas por chave (ex.: `get_row` por `experiment_id`) usam o índice (`EXPLAIN QUERY PLAN` mostra `USING INDEX`).

---

#### M6/D8 — Manifesto delta sem `coverage`

- **Severidade:** menor. **Prioridade: P2** — o checkpoint de conclusão tem 1 entrada; "15 tabelas" só vale cumulativamente.
- **Impacto:** sem `coverage` explícito, um auditor não sabe se o manifesto cobre o delta ou o total.
- **Risco da correção:** baixo. Adicionar campo a manifesto novo; o que pode quebrar é um manifesto antigo sem o campo ser lido como completo por engano (o leitor deve tratar ausência como "desconhecido", nunca como "completo").
- **Dependências:** M4 (manifesto/espelho); D6 (a convenção de contagem usa `tables_covered`).
- **Arquivos a alterar:** manifesto de checkpoints (`docs/memory_checkpoints.json`), espelho (`~/.orion-anchors/memory_checkpoints.json`), `core/memory.py` (geração do manifesto — localizar a função de checkpoint na implementação; o diagnóstico não dá a linha).
- **Critério objetivo de resolução:** `python -c "import json; m=json.load(open('docs/memory_checkpoints.json')); assert all('coverage' in c and 'tables_covered' in c for c in m['checkpoints'])"` com exit 0 após a correção; e o gate G4.1 (§4.1.1 item 4) deve falhar se um checkpoint não trouxer `coverage`. Comportamento observável: cada checkpoint declara `coverage` (`delta` ou `completo`) e `tables_covered`.

#### M4 — Manifesto duplicado, sem `publication_commit`

- **Severidade:** menor. **Prioridade: P2** — `manifest.json` == `docs/memory_checkpoints.json` (10.918 b); nenhum traz `publication_commit`; só o espelho traz.
- **Impacto:** duplicação sem diferença documentada confunde o auditor sobre qual é a fonte de verdade.
- **Risco da correção:** baixo. Documentar a diferença ou unificar; o que pode quebrar é um consumidor ler o arquivo errado após a unificação (enumerar os leitores antes).
- **Dependências:** D2/I7 (a atestação cita os dois); M6/D8.
- **Arquivos a alterar:** manifesto (`docs/memory_checkpoints.json`), espelho, `scripts/verificar_ancora.py`.
- **Critério objetivo de resolução:** `cmp docs/memory_checkpoints.json <espelho>` ou `sha256sum` dos dois, com o doc declarando explicitamente a relação (duplicados intencionais com `publication_commit` só no espelho, ou unificados num só arquivo com o campo nos dois); e `python -c` assertando que todo checkpoint tem `publication_commit` presente no `git log` (`git cat-file -t <commit>` exit 0). Comportamento observável: não há dois arquivos idênticos sem explicação escrita.

#### M10 — "Âncora externa" é espelho local

- **Severidade:** menor. **Prioridade: P2** — `~/.orion-anchors/`, mesma VM, sem carimbo de tempo externo; o nome vende mais do que o mecanismo entrega.
- **Impacto:** o auditor pode acreditar que há carimbo de tempo externo quando não há.
- **Risco da correção:** baixo. Renomear no texto; o que pode quebrar é nada no código — é só o nome.
- **Dependências:** D2/I7 (o doc da atestação é o mesmo); U13 (o carimbo externo de verdade é o upgrade).
- **Arquivos a alterar:** `docs/PROVA_ANCORA_EXTERNA.md`, `scripts/verificar_ancora.py` (mensagens), docs da Fase 4 §4.9.2 item 9.
- **Critério objetivo de resolução:** `grep -rni "âncora externa" docs/ scripts/ | grep -v "espelho local"` deve ser 0 após a correção (toda ocorrência restante deve dizer "espelho local" e declarar a ausência de carimbo externo); o pacote de auditoria deve conter a declaração explícita. Comportamento observável: nenhum doc promete carimbo externo que não existe.

#### CLEAR-RO — `clear_read_only` sem registro no banco

- **Severidade:** menor. **Prioridade: P1** — liberar o modo somente-leitura sem registro apaga a trilha de quem decidiu e por quê.
- **Impacto:** `core/memory.py:752-763` (conferido) libera o modo sem registro automático; a decisão vive fora do banco.
- **Risco da correção:** baixo. Registrar a liberação como registro append-only (ou em `docs/memory_restores.md` com referência na cadeia); o que pode quebrar é o registro da liberação exigir escrita num banco em somente-leitura — o desenho já prevê que o relatório de verificação é a única escrita permitida nesse modo (§3.6), então a liberação deve seguir o mesmo padrão ou ser registrada fora e referenciada.
- **Dependências:** nenhuma; decisão humana: confirmar que a liberação continua sendo só por decisão humana (Kaua/Atlas) — já é a regra documentada na docstring.
- **Arquivos a alterar (conferidos):** `core/memory.py` (`clear_read_only`, linhas 752–763).
- **Critério objetivo de resolução:** teste a criar `tests/test_core_memory.py::test_clear_read_only_registrado`: em banco temporário, entrar em somente-leitura, chamar `clear_read_only`, e exigir que exista um registro auditável da liberação (linha append-only ou entrada em `docs/memory_restores.md` referenciada) com quem/quando/motivo; sem o registro, o teste falha. Comportamento observável: toda saída do modo somente-leitura deixa trilha.

#### VERIF-OK — `verify_integrity` dá `ok` com mismatches recuperáveis

- **Severidade:** menor. **Prioridade: P1** — `core/memory.py:1700-1712` (conferido: o veredito é `"ok"` se `chain_ok and checkpoint_ok and not mismatches` — verificar na implementação se há um caminho de "mismatch recuperável" que ainda devolve `ok`, como o diagnóstico afirma; se o código atual já falha fechado, o item é fechado como "não reproduzido" com a prova).
- **Impacto:** um veredito `ok` que esconde divergências recuperáveis engana quem lê o relatório.
- **Risco da correção:** baixo. Tornar o veredito fail-closed (qualquer mismatch → `falha`); o que pode quebrar são consumidores que tratam `ok` como "tudo certo" e passam a receber `falha` em bancos com mismatches recuperáveis — é o comportamento desejado, mas deve ser declarado.
- **Dependências:** N1 (a causa mais provável de mismatch é a normalização); nenhuma decisão humana.
- **Arquivos a alterar (conferidos):** `core/memory.py` (`verify_integrity`, linhas 1694–1712).
- **Critério objetivo de resolução:** teste a criar `tests/test_core_memory.py::test_verify_integrity_falha_com_mismatch_recuperavel`: em banco temporário, introduzir um mismatch recuperável (ex.: corromper um campo não-hash de uma linha de teste, conforme o cenário do diagnóstico) e exigir `verdict == "falha"` (nunca `"ok"`). Se a reprodução mostrar que o código atual já devolve `falha`, o teste documenta isso e o item é fechado como verificado-não-problema, com o teste como prova. Comportamento observável: `verify_integrity()` nunca diz `ok` havendo qualquer mismatch listado.

#### FLOCK — `_try_exclusive_lock` devolve `True` sem fcntl

- **Severidade:** menor. **Prioridade: P2** — `core/memory.py:697-708` (conferido: "Sem fcntl, devolve True (sem guarda)"), ex.: Windows, sem prova de ausência de escritor.
- **Impacto:** em plataforma sem `fcntl`, o restore pode acreditar que não há escritor concorrente quando há.
- **Risco da correção:** baixo. Devolver `False` (ou levantar) sem fcntl é fail-closed; o que pode quebrar são ambientes sem fcntl que hoje funcionam por acidente (o restore passaria a recusar — comportamento desejado, mas a recusa deve ser explícita e registrada).
- **Dependências:** nenhuma.
- **Arquivos a alterar (conferidos):** `core/memory.py` (`_try_exclusive_lock`, linhas 697–708).
- **Critério objetivo de resolução:** teste a criar `tests/test_core_restore_concurrent.py::test_lock_sem_fcntl_falha_fechado`: mockar `_HAS_FCNTL = False` e exigir que `_try_exclusive_lock()` devolva `False` (ou levante) em vez de `True`, e que o restore recuse antes de tocar em arquivo. Comportamento observável: sem mecanismo de lock, nenhuma operação exclusiva afirma que está sozinha.

#### GITIGNORE — `.gitignore` não cobre `evidencias/`, `*.sqlite` fora de `storage/`, `*.log`

- **Severidade:** menor. **Prioridade: P1** — risco de commitar dado/banco/log por engano.
- **Impacto:** `.gitignore` atual (conferido) cobre `.venv/`, `.env`, `__pycache__/`, `storage/`, `*.csv`, `*.parquet`, `.vscode/`, `.DS_Store` — mas não `evidencias/`, `*.sqlite` fora de `storage/` nem `*.log`.
- **Risco da correção:** baixo. Adicionar linhas ao `.gitignore`; o que pode quebrar é a exceção de `storage/forward/` (F4-BASE) conflitar com a nova regra — a ordem das regras deve ser testada.
- **Dependências:** F4-BASE (a exceção `!storage/forward/` e a cobertura de `evidencias/` são decididas juntas; `evidencias/` é versionado por desenho, então ele **não** deve ser ignorado — a correção aqui é cobrir `*.sqlite` e `*.log` e **não** ignorar `evidencias/`, com o motivo documentado).
- **Arquivos a alterar (conferidos):** `.gitignore`.
- **Critério objetivo de resolução:** `git check-ignore -v teste.sqlite teste.log` deve mostrar ambos ignorados; `git check-ignore -v evidencias/x.json` deve mostrar **não** ignorado (versionado por desenho); `git status --porcelain` após criar os três arquivos de teste em `/tmp` (copiados para o repo só para o teste e removidos depois) deve listar só o de `evidencias/`. Comportamento observável: nenhum `.sqlite` ou `.log` entra em commit por engano.

#### ABS-PATH — Caminhos absolutos no código

- **Severidade:** menor. **Prioridade: P2** — `core/memory.py:610` (`Path.home()/".orion-anchors"`), `scripts/collect_history_4y.py:39`, testes com `~/workspace/.orion-test-tmp`.
- **Impacto:** o código só funciona no ambiente atual; outro operador/VM quebra.
- **Risco da correção:** baixo. Parametrizar por variável de ambiente/argumento com default igual ao atual; o que pode quebrar é um caminho que hoje é absoluto passar a resolver diferente (mitigar com teste que afirme o default atual).
- **Dependências:** M10 (o `~/.orion-anchors` é o mesmo caminho); nenhuma decisão humana.
- **Arquivos a alterar (conferidos):** `core/memory.py:610`, `scripts/collect_history_4y.py:39`, testes que usam `~/workspace/.orion-test-tmp` (localizar por `grep -rn "orion-test-tmp\|Path.home" tests/ core/ scripts/`).
- **Critério objetivo de resolução:** `grep -rn "Path.home()\|\.orion-test-tmp\|/home/" core/ scripts/ tests/ --include="*.py" | grep -v "test.*home\|HOME"` deve ser 0 após a correção (ou listar somente ocorrências declaradas com motivo); teste a criar: rodar a suíte com `HOME` apontando para diretório temporário e exigir que os testes passem (o comportamento atual quebraria). Comportamento observável: o código roda com `HOME` diferente sem mudar resultado.

#### ONE-SHOT — Scripts one-shot/demo commitados

- **Severidade:** menor. **Prioridade: P2** — `scripts/primeira_carga_fase3.py` (escreve no banco real), `scripts/seed_library.py`, `scripts/risk_demo.py` (lê histórico real BTC 1h, só em memória).
- **Impacto:** script que escreve no banco real continua executável como se fosse ferramenta corrente; risco de reexecução acidental.
- **Risco da correção:** baixo. Mover para `scripts/arquivo/` (ou marcar com guarda que recusa sem flag explícita + aprovação); o que pode quebrar é a reprodutibilidade documentada da carga — o script deve continuar existindo e legível, só não executável por acidente.
- **Dependências:** H1 (a carga que o script fez é o objeto da decisão D-§8-3); G1 (o script escreve sem `require()`).
- **Arquivos a alterar (conferidos):** `scripts/primeira_carga_fase3.py`, `scripts/seed_library.py`, `scripts/risk_demo.py` (os três existem).
- **Critério objetivo de resolução:** `python scripts/primeira_carga_fase3.py --help` (ou execução sem flag) deve recusar com mensagem explícita ("script histórico, não executar; ver docs/...") e exit != 0; `ls scripts/arquivo/` (ou equivalente) deve conter os três scripts com um `README.md` declarando o destino de cada um; `grep -rn "primeira_carga" scripts/ tests/ --include="*.py"` deve mostrar zero importadores ativos. Comportamento observável: nenhum dos três roda por engano; a história da carga permanece documentada.

#### GAPS — Gaps truncados em 10 e qualidade ignorada pelo lab

- **Severidade:** menor. **Prioridade: P1** — gaps detectados mas não bloqueiam; o lab ignora a qualidade.
- **Impacto:** `data/history.py:163-178` (conferido: `gaps[:10]`, `n_gaps`, `missing_periods`) trunca a lista em 10; o lab não lê o campo de qualidade.
- **Risco da correção:** baixo. Persistir a lista completa (ou o resumo completo + contagem) e fazer o lab declarar a cobertura; o que pode quebrar é o formato do manifesto mudar (versionar o manifesto ou manter `gaps[:10]` como amostra declarada + `n_gaps` total — a decidir na implementação, sem mudar a identidade do experimento sem declarar).
- **Dependências:** T1 (o manifesto persistido carrega os gaps); Q1 (qualidade é um campo só).
- **Arquivos a alterar (conferidos):** `data/history.py` (linhas 134–178), `learning/lab.py` (ler e declarar a qualidade na avaliação).
- **Critério objetivo de resolução:** teste a criar `tests/test_data_history.py::test_gaps_completos_no_manifesto`: série sintética com 15 gaps e exigir `n_gaps == 15` e lista completa (ou `gaps` com 15 entradas, ou campo `gaps_truncados=True` + contagem total declarada); e teste no lab exigindo que a avaliação declare `cobertura` (candles aceitos / esperados). Comportamento observável: nenhum gap some do manifesto por truncamento silencioso.

#### PROV — Proventos mistos sem marcação comparável

- **Severidade:** menor. **Prioridade: P1** — `price_only` (Brapi) vs. `adjusted` (Yahoo); séries não comparáveis sem registro.
- **Impacto:** misturar ajustado e não-ajustado na mesma série subestima sistematicamente o retorno total de FIIs (rendimento mensal) sem que ninguém saiba.
- **Risco da correção:** baixo. Marcar a série com o tratamento de proventos no manifesto e recusar comparação entre tratamentos diferentes; o que pode quebrar são avaliações históricas sem a marcação (devem ser marcadas como "tratamento desconhecido", nunca assumidas como ajustadas).
- **Dependências:** decisão humana **F4-§9.5-6** (confirmar o tratamento de proventos: ajustado como default, ou eventos separados) e **D-§8-6** (a mesma decisão no diagnóstico); T1 (a marcação vive no manifesto persistido).
- **Arquivos a alterar (conferidos):** `data/history.py` (linhas 16–20, 43–44: `PROVENTOS_ADJUSTED`/`PROVENTOS_PRICE_ONLY`; linha 90: Yahoo `adjusted=True`), `data/collector.py`, `data/brapi.py`, docs da Fase 4 §3.4.
- **Critério objetivo de resolução:** teste a criar `tests/test_data_history.py::test_proventos_marcado_no_manifesto`: manifesto de série Brapi deve conter `proventos="price_only"` e o de Yahoo `proventos="adjusted"`; e teste no lab exigindo recusa (ou marcação explícita de não-comparável) ao comparar avaliações com tratamentos diferentes. Comportamento observável: nenhuma avaliação B3/FII é comparada com outra sem que o tratamento de proventos seja igual e declarado.

#### TOKEN-QS — Token Brapi via env em query string

- **Severidade:** menor. **Prioridade: P1** — `data/brapi.py:50-53` (conferido: `token = os.getenv("BRAPI_TOKEN", "")`, `params["token"] = token`, `http.get(url, params=params)`).
- **Impacto:** o token viaja na URL (query string), que pode ser registrada em logs, histórico e relatórios.
- **Risco da correção:** baixo. Mover o token para header `Authorization` (se a API aceitar) ou manter em query string com garantia de nunca logar a URL; o que pode quebrar é a API da Brapi não aceitar header (verificar na documentação da Brapi antes de mudar — se não aceitar, a correção é sanitizar logs + documentar, não mudar o transporte).
- **Dependências:** nenhuma; nenhuma decisão humana (salvo se a mudança de transporte exigir troca de credencial — não é o caso).
- **Arquivos a alterar (conferidos):** `data/brapi.py` (linhas 50–53).
- **Critério objetivo de resolução:** teste a criar `tests/test_data_brapi.py::test_token_nunca_em_log_ou_url_registrada`: mockar o `http.get`, capturar a URL/headers enviados e os logs emitidos, e exigir que o token não apareça em nenhum log nem em nenhuma URL registrada (manifesto, relatório, `print`); se o transporte mudar para header, exigir `Authorization: Bearer <token>` e ausência de `token=` na URL. Comportamento observável: `grep -rn "BRAPI_TOKEN\|token=" storage/ evidencias/ docs/ --include="*.json" --include="*.md" --include="*.log"` não encontra o valor do token (o teste usa token falso e verifica a ausência dele).

#### SET-FREEZE — `set` não congelado em `_freeze_value`

- **Severidade:** menor. **Prioridade: P2** — imutabilidade profunda incompleta para `set` em contratos.
- **Impacto:** um `set` dentro de um contrato congelado continua mutável, quebrando a garantia de `FrozenDict`.
- **Risco da correção:** baixo. Converter `set`/`frozenset` para `tuple` ordenada (ou `frozenset`) em `_freeze_value`; o que pode quebrar é a ordem de um `set` não ser determinística (ordenar antes de congelar — e documentar que a ordem é canônica, não de inserção).
- **Dependências:** N1 (a mesma área de contratos; fazer junto); nenhuma decisão humana.
- **Arquivos a alterar (conferidos):** `core/contracts.py` (`_freeze_value`, linhas 173–185: cobre `FrozenDict`, `Mapping`, `list`, `tuple`, dataclass — sem ramo para `set`).
- **Critério objetivo de resolução:** teste a criar `tests/test_core_contracts.py::test_freeze_value_congela_set`: `_freeze_value({"a", "b"})` deve devolver valor imutável e determinístico (mesmo resultado em duas execuções, inclusive com `PYTHONHASHSEED` diferente); tentar mutar o resultado deve levantar. Comportamento observável: nenhum `set` sobrevive ao congelamento como mutável.

---

### 3.3 Ciclo de aprendizado

#### B5 — O motor afirma "com evidência de vantagem" sem intervalo de confiança

- **Severidade:** bloqueador. **Prioridade: P0** — toda afirmação de vantagem do ciclo nasce daqui; sem a correção, nenhum aprendizado, hipótese ou proposta é confiável.
- **Impacto:** 14 aprendizados falsos na memória (§5 do diagnóstico) e 2 hipóteses motoras derivadas de IC negativo.
- **Risco da correção:** médio. — muda `_verdict`, `_global_confidence` e o vocabulário de veredictos; pode quebrar testes existentes que afirmam `media` sem bootstrap positivo (por desenho, devem ser enumerados, não ajustados silenciosamente) e qualquer código que leia o statement antigo.
- **Dependências:** decisão humana pendente D-§8 nº 2 / F4-§9.5 nº 12 (pré-aprovar o texto canônico das 14 erratas) e F4-§9.5 nº 1 (autorização para a Fase 4 / 4.1); pré-requisito de B5b, EVO-1, EVO-2, I15, PF-None, SEL-MIX, U08 e de quase todos os upgrades do §7 do diagnóstico. Interface com I13 (fora do meu escopo): ambos mexem em `learning/adapters.py` (`bootstrap_eval` / `bootstrap_eval_detailed`) — coordenar para não haver duas reescritas divergentes do mesmo arquivo.
- **Arquivos a alterar (conferidos):** `learning/engine.py` (`_verdict` l. 153–162, `_global_confidence` l. 208–225, `learn()`), `learning/adapters.py` (`bootstrap_eval` l. 194–219; nova `bootstrap_eval_detailed`), `strategies/bootstrap.py` (erros tipados `BootstrapMesesInsuficientes` / `BootstrapEntradaInvalida`, Fase 4 §4.1.3 item 1), `learning/lab.py` (persistir `bootstrap_status` / `bootstrap_n_months` / `bootstrap_reason` no `result_summary`), novo script one-shot de erratas (não versionado como rotina; execução única, com log versionado).
- **Critério objetivo de resolução:**
  1. Os 9 testes de regressão da Fase 4 §4.1.3 passam: (a) aprendizado com bootstrap `None` não contém "com evidência de vantagem"; (b) determinismo do bootstrap — seed 7, 10.000 resamples, saída fixada em duas execuções, inclusive em processos separados; (c) `ValueError` de entrada inválida não vira `None`; (d) matriz de `_verdict` nos 3 valores do vocabulário fechado (`"com evidência de vantagem"`, `"sem intervalo de confiança"`, `"sem evidência de vantagem"`); (e) `bootstrap_eval_detailed` distingue `sem_trades` de `poucos_meses` com `n_months` correto; (f) integridade da cadeia antes/depois da correção; (g) célula de regime sem IC próprio declara "IC global, sem IC próprio"; (h) `media` exige IC positivo; (i) wrapper `bootstrap_eval` continua compatível. Nomes prováveis: `tests/test_b5_regressao.py` (`TestB5Regressao`, 9 métodos) ou acréscimo a `tests/test_learning_engine.py` + `tests/test_exp0_bootstrap.py`.
  2. As 14 erratas append-only existem: um novo `LearningRecord` de correção por aprendizado afetado + um `AnalysisReport` consolidado citando os 14 `learning_id`s abaixo; consulta de prova (banco real, somente leitura): `SELECT COUNT(*) FROM learnings WHERE statement LIKE '%errata B5%'` = 14 e `SELECT COUNT(*) FROM analysis_reports` ≥ 1 com os 14 ids citados; `correction_of` preenchido nos 14 registros de correção. Os 14 `learning_id`s (§5 do diagnóstico): `213ce6d1-66b3-4178-9093-bb01fe4197e8`, `a05653f3-4cae-489c-909d-388f3bc36ae9`, `589a37db-4927-4ce2-8c3c-cad982ea89c9`, `14801a34-9480-4a97-9f57-6b2025b6dbea`, `418798c7-6b4d-4db3-9dea-e3a82d591e79`, `e4d6161e-84b8-4d5c-a6e8-ef9df3ebde42`, `042a8a87-304f-433d-a98c-75c6a1fb9562`, `42d2ddd7-0aff-41b5-b17a-deeb09c30d1a`, `0e5c301e-f135-4c51-b72e-c35b6954bdea`, `06ba0c52-bfa8-4666-b88f-63ecafb7b455`, `1dd09e31-c3b5-4513-9fd5-2bf828f5c9f8`, `92259481-1d5c-41ec-8d26-bccd8fba4206`, `ac2fe96b-453a-403e-9bec-3b8ba6bcc9bb`, `cbc86d03-1d4a-4cb0-9528-c12cdce3c078`.
  3. Propriedade invariante, verificável por teste de varredura: `_verdict` nunca devolve `"com evidência de vantagem"` sem `bootstrap_status == "ok"` e `ci_low > 0` — teste de matriz exaustiva sobre `(expectancy ∈ {None, ≤0, >0}) × (PF ∈ {None, ≤1, >1}) × (status ∈ {ok, sem_trades, poucos_meses, entrada_invalida}) × (ci_low ∈ {None, ≤0, >0})` com asserção única. Comando: `python -m unittest tests.test_b5_regressao -v` + `python -m unittest discover -s tests` (suíte completa sem regressão, exceto os testes enumerados como mudados por desenho).
  4. **Decisão pendente (não escrever o texto):** o texto canônico das erratas precisa de pré-aprovação humana (D-§8 nº 2 / F4-§9.5 nº 12) antes da execução do script one-shot; sem ele, os itens 1 e 3 podem ser feitos, o item 2 não.

#### B5b — Hipóteses motoras com IC negativo, sem citá-lo

- **Severidade:** bloqueador. **Prioridade: P0** — hipótese motora é a semente de experimento futuro; premissa falsa contamina o pré-registro.
- **Impacto:** as 2 hipóteses motoras (MACD BTC 1h, `hypotheses` seq 16–17) propõem validação a partir de `ci_low` −0,0059 sem citá-lo, contradizendo os `APPROVAL_CRITERIA` que exigem IC > 0.
- **Risco da correção:** baixo. — `propose_hypotheses`/`_hypothesis_text` passam a ler o bootstrap e a registrar o IC (ou a ausência dele) no texto; pode quebrar testes que fixam o texto exato das hipóteses (ajuste esperado, por desenho).
- **Dependências:** B5 (o `_verdict` corrigido e o `BootstrapOutcome` são o insumo; sem eles não há IC confiável para citar). Decisão humana: nenhuma nova — a exigência de citar o IC decorre da correção B5 já autorizada em F4 §4.1.3; se o Atlas quiser que hipótese motora exija IC positivo para existir, isso é decisão nova a registrar.
- **Arquivos a alterar (conferidos):** `learning/engine.py` (`propose_hypotheses` / `_hypothesis_text`, l. 317–380).
- **Critério objetivo de resolução:** teste `test_propose_hypotheses_cita_ic` (em `tests/test_learning_engine.py`): com avaliação MACD BTC 1h realista (`ci_low=-0,0059`), a hipótese gerada contém o valor do IC e a frase "IC 90% inclui zero/negativo" (ou equivalente do vocabulário fechado) e **não** contém afirmação de vantagem; com `ci_low > 0` e status `ok`, a hipótese cita o IC positivo; com bootstrap `None`, cita o motivo (`poucos_meses: n_months=k` / `sem_trades`). Comportamento observável: `grep -c "ci_low" <texto das hipóteses geradas>` > 0 em todos os casos; suíte completa passa.

#### EVO-1 — Evolução propõe a partir de "sem evidência"

- **Severidade:** bloqueador. **Prioridade: P0** — a evolução é o único caminho motor → hipótese nova; se rodar antes da correção, gera propostas sem fundamento que viram pré-registros.
- **Impacto:** 6 aprendizados `media` "sem evidência" no banco gerariam 6 propostas sem fundamento se a evolução rodar.
- **Risco da correção:** baixo-médio. — o filtro passa a exigir evidência positiva (`_has_positive_evidence`, mesmo predicado do motor); pode quebrar testes que esperam proposta a partir de aprendizado `media` sem evidência (ajuste por desenho); risco de a evolução ficar silenciosa demais se o predicado for mais restritivo que o do motor — mitigar compartilhando o mesmo predicado, sem duplicá-lo.
- **Dependências:** B5 (o predicado de evidência positiva e o vocabulário de veredictos são definidos lá; sem B5 não há o que checar). Nenhuma decisão humana nova.
- **Arquivos a alterar (conferidos):** `learning/evolution.py` (`propose_from_learnings`, l. 111–188; filtro de candidatos l. 144–148).
- **Critério objetivo de resolução (cobre o comportamento quando ela rodar, não só o código parado):**
  1. Teste unitário `test_evolucao_recusa_sem_evidencia`: aprendizado sintético `media` com statement "sem evidência de vantagem" (caso reproduzido do diagnóstico: TrendRSI BTC 1h, 379 trades, PF 0,79) → `propose_from_learnings` devolve lista vazia.
  2. Teste de comportamento em banco realista `test_evolucao_sobre_carga_real`: cópia temporária do banco (API de backup, `/tmp`, nunca o real) com os 6 aprendizados `media` "sem evidência" → rodada de `propose_from_learnings` gera **0** propostas a partir deles; e, após a correção B5, nenhum aprendizado "com evidência" falso resta para gerar proposta. Consulta de prova na cópia: `SELECT COUNT(*) FROM hypotheses WHERE origin='motor'` antes/depois da rodada = 0 novas a partir dos 6.
  3. Teste positivo de controle: aprendizado `media`/`alta` com evidência positiva real (bootstrap `ok`, `ci_low > 0`) → exatamente 1 proposta, com `origin='motor'` e título `Investigar: …`. Comando: `python -m unittest tests.test_learning_evolution -v`.

#### EVO-2 — Evolução sem checagem de amostra por regime nem IC

- **Severidade:** importante. **Prioridade: P1** — só morde quando a evolução roda, e a evolução nunca rodou na carga real; mas é pré-condição de qualquer rodada de evolução na Fase 4.
- **Impacto:** propostas herdam afirmações sem fundamento e sem amostra verificada (o critério de 30 trades/célula está no texto, mas o n da célula nunca é verificado; `_build_statement` copia o statement do aprendizado).
- **Risco da correção:** médio. — exige ler o n da célula e o IC antes de propor (depende de SEL-MIX/U04 para IC por célula); pode quebrar o formato atual dos statements; risco de escopo por substring no título (`_extract_scope`) classificar errado — mitigar com extração a partir de campos estruturados do aprendizado, não do título.
- **Dependências:** B5 (veredicto/IC), EVO-1 (mesmo filtro de candidatos), SEL-MIX (IC por célula — sem ele, a checagem de IC por regime não tem fonte; ver U04, fora do meu escopo), SAMP-1 (mínimo global de amostra). Decisão humana: nenhuma nova; se o Atlas quiser baixar o piso de 30 trades/célula, isso é decisão nova (não propor aqui — seria enfraquecer critério).
- **Arquivos a alterar (conferidos):** `learning/evolution.py` (`_extract_scope` l. 70–86, `_build_statement` l. 87–102, `propose_from_learnings` l. 111–188).
- **Critério objetivo de resolução (comportamento quando rodar):**
  1. Teste `test_evolucao_exige_amostra_da_celula`: aprendizado de regime com n da célula < 30 → nenhuma proposta; com n ≥ 30 e IC próprio ausente → proposta carrega a marca "IC global, sem IC próprio" (ou é recusada, conforme a decisão de desenho registrada na implementação — o teste fixa o comportamento escolhido, não os dois).
  2. Teste `test_evolucao_statement_nao_herda_afirmacao`: aprendizado com statement "com evidência" mas IC negativo → nenhuma proposta; statement gerado nunca contém "com evidência de vantagem" quando o IC não é positivo.
  3. Teste de rodada em cópia temporária do banco: `propose_from_learnings` sobre os 28 aprendizados atuais → 0 propostas (nenhum aprendizado sobrevive aos filtros após B5+EVO-1+EVO-2). Comando: `python -m unittest tests.test_learning_evolution -v`.

#### I15 — `_global_confidence` converte `None` em 0 com `or 0`

- **Severidade:** importante. **Prioridade: P0** — faz parte do pacote de correção B5 (Fase 4 §4.1.3 item 5); `media` sem evidência é o que alimenta EVO-1.
- **Impacto:** confiança `media` é o default para n ≥ 30 com IC ausente ou negativo.
- **Risco da correção:** baixo-médio. — checagem explícita de `None` e proibição de `or 0`; `media` passa a exigir bootstrap `ok` com `ci_low > 0`; testes existentes que afirmam `media` sem bootstrap positivo mudarão por desenho (enumerar).
- **Dependências:** B5 (mesma função, mesma subfase 4.1; implementar junto, não separado).
- **Arquivos a alterar (conferidos):** `learning/engine.py` (`_global_confidence`, l. 208–225; `or 0` na l. 220).
- **Critério objetivo de resolução:** testes (a) bootstrap `None` + n=72 → confiança `baixa` (não `media`); (b) `ci_low=-0,0059` + n=72 → `baixa`; (c) bootstrap `ok`, `ci_low>0`, n≥30, sem validação → `media`; (d) idem com validação → `alta`; (e) `grep -rn "or 0" learning/engine.py` = 0 ocorrências em caminho de evidência. Comando: `python -m unittest tests.test_learning_engine -v`.

#### PF-None — PF `None` = "com evidência de vantagem"

- **Severidade:** importante. **Prioridade: P0** — é um ramo do `_verdict` corrigido em B5; sem corrigir, vantagem pode ser afirmada sem nenhuma perda observada e sem IC.
- **Impacto:** afirmação de vantagem sem nenhuma perda observada — e sem IC (sem caso no banco real; caminho sem teste).
- **Risco da correção:** baixo. — o ramo `profit_factor is None` passa a exigir `bootstrap_status == "ok"` e `ci_low > 0` (PF indefinido por ausência de perdas continua podendo contar como PF > 1, só com IC positivo); nenhum caso real muda hoje.
- **Dependências:** B5 (mesma função `_verdict`, mesma assinatura nova).
- **Arquivos a alterar (conferidos):** `learning/engine.py` (`_verdict`, l. 153–162).
- **Critério objetivo de resolução:** teste de matriz em `_verdict`: `(expectancy>0, PF=None, status=poucos_meses, ci_low=None)` → `"sem intervalo de confiança"`; `(expectancy>0, PF=None, status=ok, ci_low>0)` → `"com evidência de vantagem"`; `(expectancy>0, PF=None, status=ok, ci_low≤0)` → `"sem evidência de vantagem"`. Comando: `python -m unittest tests.test_b5_regressao.TestVerdictPFNone -v`.

#### SEL-PF — PF de regime do seletor ≠ PF do regime do motor

- **Severidade:** importante. **Prioridade: P1** — o seletor falha fechado hoje (`recommend()` só aprova linhas globais), mas `check_criteria` aceita qualquer linha; duas camadas discordando sobre o mesmo número é erro latente de decisão.
- **Impacto:** MACD BTC 1h consolidação: PF 1,28 (seletor) vs 1,12 (motor); o PF do seletor passa o corte 1,2 e o do motor não.
- **Risco da correção:** médio. — unificar a definição de PF (ver PF-3, fora do meu escopo, mas a definição canônica precisa ser a mesma; coordenar) em `selector.py::_regime_stats`; pode mudar `evidence_table` e reprovar células que hoje passam — mudança por desenho, a documentar.
- **Dependências:** B5 (não para o cálculo, mas a correção só tem valor com veredictos corretos); PF-3 (definição canônica de PF — fora do meu escopo; a unificação aqui deve usar a definição que PF-3 fixar, sem criar uma quarta semântica). Decisão humana: nenhuma.
- **Arquivos a alterar (conferidos):** `learning/selector.py` (`_regime_stats`, l. 100–113); `learning/engine.py` (`_cell`, l. 63–88) só como leitura/referência da definição canônica.
- **Critério objetivo de resolução:** teste `test_pf_regime_seletor_igual_motor`: sobre os trades reais (cópia temporária do banco ou fixture com os trades MACD BTC 1h), `_regime_stats` e o cálculo do motor devolvem o mesmo PF por regime (consolidação 1,12, tendência 2,07, com tolerância de 4ª casa decimal); teste de regressão com o caso medido (consolidação não passa o corte 1,2 em nenhuma das duas camadas). Comando: `python -m unittest tests.test_learning_selector -v`.

#### SEL-MIX — Linha de regime herda IC/R1/WF globais

- **Severidade:** importante. **Prioridade: P1** — critério de regime avaliado com evidência de outra população; trava qualquer afirmação por regime na Fase 4 (A11 exige estabilidade entre regimes).
- **Impacto:** não existe bootstrap por regime em lugar nenhum — afirmação por regime nunca tem IC próprio.
- **Risco da correção:** alto. — exige bootstrap por célula de regime (novo cálculo em `strategies/bootstrap.py` + `learning/adapters.py`, com `MIN_MONTHS=12` por célula, o que torna a maioria das células "sem IC" por construção); muda `evidence_table` e `check_criteria`; pode reprovar todas as linhas de regime atuais — por desenho, mas com impacto visível no relatório.
- **Dependências:** B5 (status/motivo do bootstrap), U04 (IC para PF + bootstrap por célula — fora do meu escopo; SEL-MIX é a parte seletor/lab dessa entrega, U04 é a parte estatística; implementar em conjunto ou SEL-MIX fica com o campo mas sem o cálculo), SAMP-1 (mínimo por célula). Decisão humana: F4-§9.5 nº 5 (limiares/critérios do seletor forward, inclui A11) se o IC por regime vier a virar critério; a implementação do cálculo em si não precisa de decisão.
- **Arquivos a alterar (conferidos):** `learning/selector.py` (`evidence_table` / `check_criteria`, l. 148–179), `learning/lab.py`, `strategies/bootstrap.py`.
- **Critério objetivo de resolução:** teste `test_linha_regime_tem_ic_proprio`: célula de regime com ≥ 12 meses próprios e ≥ 30 trades devolve `ci_low` calculado sobre os trades da célula (diferente do global — provar com fixture onde global e célula divergem); célula com < 12 meses próprios devolve `bootstrap_status=poucos_meses` com `n_months` da célula e o motivo no `evidence_table`; nenhuma linha de regime no `evidence_table` carrega `ci_low` igual ao global sem o campo `ic_origem="celula"` (ou equivalente). Comando: `python -m unittest tests.test_learning_selector tests.test_learning_lab -v`.

#### M12 — Ordenação em `recommend` só segura por invariante implícita

- **Severidade:** importante. **Prioridade: P1** — quebra (`TypeError`) se o critério 1 mudar ou se uma linha sem IC chegar ao sort; hoje só não quebra porque só chegam aprovadas.
- **Impacto:** `TypeError` reproduzido com `ci_low=None` vs float.
- **Risco da correção:** baixo. — guarda explícita antes do sort (só linhas com `ci_low` não-`None` chegam à ordenação; demais são filtradas com motivo registrado); sem mudança de comportamento nos casos atuais.
- **Dependências:** nenhuma de correção (só de contexto: o critério 1 do seletor, que B5/SEL-MIX tocam — a guarda deve ser escrita contra o contrato, não contra o comportamento atual do critério 1). Decisão humana: nenhuma.
- **Arquivos a alterar (conferidos):** `learning/selector.py` (`recommend`, l. 348–350).
- **Critério objetivo de resolução:** teste `test_recommend_ordena_com_ci_low_none`: lista de candidatas incluindo `ci_low=None` → `recommend` não levanta `TypeError` e a linha sem IC nunca aparece ordenada/aprovada (fica de fora com motivo); teste de ordenação preservada entre aprovadas (maior `ci_low` primeiro, desempate maior PF). Comando: `python -m unittest tests.test_learning_selector.TestRecommendOrdenacao -v`.

#### M11 — Motivo do critério 1 não distingue "bootstrap ausente" de "limite inferior ≤ 0"

- **Severidade:** importante. **Prioridade: P1** — o seletor falha fechado corretamente; só o diagnóstico é cego, e auditoria cega não sustenta a Fase 4.
- **Impacto:** impossível auditar por que uma combinação ficou de fora.
- **Risco da correção:** baixo. — só o texto do motivo muda (dois motivos distintos); pode quebrar testes que fixam a string do motivo (ajuste por desenho).
- **Dependências:** B5 (o motivo "ausente" precisa do `bootstrap_status`/`reason` que B5 cria — sem ele, a distinção é por `None` vs valor, que é o que já existe e não basta).
- **Arquivos a alterar (conferidos):** `learning/selector.py` (`check_criteria`, l. 208–215).
- **Critério objetivo de resolução:** teste `test_criterio1_motivo_distingue_ausencia_de_negativo`: célula com bootstrap `None` → motivo contém `bootstrap_ausente` (ou equivalente) e o `reason` (`poucos_meses: n_months=k` / `sem_trades`); célula com `ci_low ≤ 0` → motivo distinto, contendo o valor de `ci_low`; os dois motivos são diferentes como strings. Comando: `python -m unittest tests.test_learning_selector -v`.

#### I14 — Monitor e relatórios não explicam os `null`s de bootstrap

- **Severidade:** importante. **Prioridade: P1** — a ausência de evidência é invisível no monitoramento e nos relatórios; a Fase 4 §4.6.1 exige a seção de bootstrap no relatório de monitoramento.
- **Impacto:** `PerformanceSnapshot` não tem campo de bootstrap — o monitor estruturalmente não consegue reportá-lo sem mudar o contrato ou ler `evaluations` direto.
- **Risco da correção:** médio. — a saída estrutural (ler `evaluations` direto, sem mudar o contrato congelado C-`PerformanceSnapshot`) é a recomendada; se o Atlas preferir campo novo no contrato, isso é mudança de contrato (C1–C15 congelados) + migração documentada — não fazer sem decisão. Risco de o relatório ficar verboso: mitigar com uma linha por combinação (`IC: ausente (poucos_meses, n=4)`).
- **Dependências:** B5 (status/motivo a reportar); decisão humana pendente F4-§9.5 nº 3 (contrato C6 — não é este contrato, mas o mesmo princípio vale: se a solução escolhida tocar contrato congelado, precisa de decisão explícita; a solução preferida aqui evita isso). U11 (painel de monitoramento) consome esta seção.
- **Arquivos a alterar (conferidos):** `learning/monitor.py` (`write_monitoring_report`, l. 247–303), `reports/cycle.py` (zero menções a bootstrap hoje), `core/contracts.py` (`PerformanceSnapshot`, l. 605–619) — só leitura, salvo decisão de mudar o contrato.
- **Critério objetivo de resolução:** teste `test_relatorio_monitoramento_explica_bootstrap_null`: em banco temporário com as 9 avaliações com bootstrap NULL, `write_monitoring_report` gera relatório contendo, por combinação, o motivo da ausência (`sem_trades` / `poucos_meses` + `n_months`); `grep -ci bootstrap <relatório gerado>` > 0; nenhuma combinação com IC ausente aparece no relatório sem a linha de motivo. Comando: `python -m unittest tests.test_learning_monitor -v` + inspeção do TXT gerado.

#### SAMP-1 — Aprendizados globais com 2 trades; `learn()` sem mínimo global

- **Severidade:** importante. **Prioridade: P1** — aprendizado "global" existe com amostra que não sustenta nenhuma afirmação; números de n=2 entram no banco como se fossem avaliação (MACD MXRF11/PETR4 globais existem com 2 trades; 12/15 combinações com < 30 trades).
- **Impacto:** o piso do regime (5 trades) é maior que o do global (0) — inversão sem sentido.
- **Risco da correção:** médio. — introduzir mínimo global em `learn()` muda o que é gravado (combinações com n < mínimo não geram aprendizado, ou geram marcado "amostra insuficiente"); pode mudar contagens de aprendizados e quebrar testes de carga que esperam 28 aprendizados; o valor do mínimo é decisão de desenho a registrar (proposta: alinhar com o piso de regime e com A1 ≥ 30 para afirmação, com um piso menor — a definir — só para existência do registro; **não** propor número aqui sem pré-registro — ver conflitos).
- **Dependências:** B5 (o veredicto corrigido já impede afirmação com n pequeno sem IC, mas não impede a existência do aprendizado); U06 (poder estatístico por série — fora do meu escopo; distingue "sem evidência" de "sem poder"). Decisão humana: o valor do mínimo global, se diferente de 30 — marcar como pendente se a implementação propuser outro valor que não 30 para afirmação (A1 já fixa 30 para afirmação; o piso de existência do registro é o ponto em aberto).
- **Arquivos a alterar (conferidos):** `learning/engine.py` (`learn()`), `learning/lab.py`, docs (Fase 4 §4.4.5/§8 — A1/A2).
- **Critério objetivo de resolução:** teste `test_learn_sem_minimo_global`: avaliação sintética com n=2 → `learn()` não grava aprendizado de afirmação (ou grava com `confidence=baixa` e statement "amostra insuficiente", conforme o desenho escolhido — o teste fixa um dos dois, nunca ambos); avaliação com n≥30 segue gerando aprendizado; R1 e binomial não são calculados/armazenados como avaliação para n < mínimo (ou são armazenados marcados como não-decisórios — idem). Consulta de prova em cópia temporária: `SELECT COUNT(*) FROM learnings WHERE n_trades < <mínimo>` = 0 após reexecução. Comando: `python -m unittest tests.test_learning_engine -v`.

#### MON-1 — Snapshot sem avaliação inventa `max_drawdown=0.0`

- **Severidade:** menor. **Prioridade: P1** — correção trivial (uma linha) no mesmo arquivo do U11; o valor inventado alimenta `detect_degradation`.
- **Impacto:** demais campos ficam `None`, só o drawdown vira 0,0% e alimenta a detecção de degradação.
- **Risco da correção:** baixo. — `max_drawdown=None` no ramo sem avaliação; pode mudar snapshots existentes em testes que fixam 0.0 (ajuste por desenho).
- **Dependências:** nenhuma (independente de B5). U11 consome o monitor corrigido.
- **Arquivos a alterar (conferidos):** `learning/monitor.py` (`snapshot_performance`, l. 100–108).
- **Critério objetivo de resolução:** teste `test_snapshot_sem_avaliacao_drawdown_none`: sem avaliação, snapshot tem `max_drawdown is None` e demais campos `None`, `n_trades=0`; `detect_degradation` com esse snapshot não gera alerta de drawdown. Comando: `python -m unittest tests.test_learning_monitor -v`.

#### MON-2 — Degradação sem IC

- **Severidade:** menor. **Prioridade: P1** — parte do U11 (degradação com IC, Fase 4 §4.6.2); sem IC, alerta sobre expectância/PF pontual pode ser ruído.
- **Impacto:** alertas sobre expectância/PF pontuais, sem significância.
- **Risco da correção:** baixo-médio. — `detect_degradation` passa a receber/ler o IC da baseline e da janela corrente e a qualificar o alerta ("expectância fora do IC 90% da referência" vs. "dentro do IC — sem alerta"); janelas sem IC não geram veredicto de degradação por expectância/PF (só por drawdown/regime, conforme limiares). Risco de silenciar alertas reais se o IC for largo — mitigar mantendo o alerta de drawdown independente de IC.
- **Dependências:** B5 (IC confiável), I14 (seção de bootstrap no relatório), U11 (limiares Fase 4 §4.6.2) e decisão humana F4-§9.5 nº 5 (aprovar os limiares novos do monitor, inclusive a regra de divergência fora do IC 90%).
- **Arquivos a alterar (conferidos):** `learning/monitor.py` (`detect_degradation` l. 133–211, `check_degradation` l. 207–225).
- **Critério objetivo de resolução:** teste `test_degradacao_com_ic`: baseline com IC 90% conhecido + janela corrente com expectância dentro do IC → sem alerta de expectância; fora do IC → alerta com motivo citando o IC; janela sem IC → "amostra insuficiente/sem IC", sem alerta de expectância/PF. Comando: `python -m unittest tests.test_learning_monitor -v`.

#### MORTO — Código morto e placeholders

- **Severidade:** importante. **Prioridade: P2** — confusão sobre o que é usado, sem efeito em resultado; pode ir depois da rodada decisória.
- **Impacto:** Stooq descartado continua no repo como se fosse fonte; `dashboard/` e `reports/` são esqueletos.
- **Risco da correção:** baixo. — remoção pura; pode quebrar import indireto não detectado por grep — mitigar com busca de referências antes de remover e suíte completa depois.
- **Dependências:** nenhuma de correção; decisão humana: nenhuma (remoção de código morto não muda comportamento; se o Atlas quiser manter `data/stooq.py` como referência histórica, registrar — não assumir).
- **Arquivos a alterar (conferidos):** `data/stooq.py` (35 linhas; só o próprio teste o importa; `data/collector.py:11` não o importa), `data/coinbase.py:60` (`fetch_price`), `data/schemas.py:33` (`empty_df`), `data/storage.py:44` (`list_stored`), `dashboard/` (só `__init__.py`, 1 linha), `reports/` (só `cycle.py` — decidir: manter como pacote de relatórios ou remover o diretório vazio de dashboard).
- **Critério objetivo de resolução:** após a remoção, `grep -rn "stooq\|fetch_price\|empty_df\|list_stored" --include="*.py" . | grep -v tests/test_data_stooq` = 0 ocorrências (exceto o teste removido junto); suíte completa passa (`python -m unittest discover -s tests`); nenhum arquivo removido é importado por outro módulo (prova por `grep -rn "import stooq\|from data.stooq"` = 0 antes de remover).

#### DUP — Duplicação de lógica

- **Severidade:** importante. **Prioridade: P2** — correção num lugar não se propaga (caso SEL-PF); trabalho grande, sem efeito imediato em resultado; pode ir depois, exceto os pontos que SEL-PF/B5 já unificam.
- **Impacto:** divergência silenciosa entre cópias da mesma lógica.
- **Risco da correção:** médio. — extrair para módulo compartilhado (`core/` ou `learning/_shared.py`) e reescrever 6+ call sites; risco de mudar sutilmente o comportamento de um script (ex.: `_fmt` com locale) — mitigar com testes de equivalência antes/depois por call site.
- **Dependências:** B5 e SEL-PF primeiro (a unificação do PF é o caso urgente; a limpeza geral vem depois); nenhuma decisão humana.
- **Arquivos a alterar (conferidos):** `_fmt` em 6 scripts; `verdict` em 3 scripts (`scripts/reevaluate.py:58`, `scripts/reevaluate_lab.py:97`, `scripts/run_exp2.py:73`); `_jsonable`/`_print_strategy`/`_simulated_trade_return` em 3 (`learning/adapters.py:137` + `reevaluate_lab.py` + `run_exp2.py`); `_now()` em 4 módulos de `learning/` + `_now_iso` em 3 arquivos; `strategies/trend_rsi.py` vs `strategies/trend_rsi_breakout.py` (regra BUY/SELL duplicada, só o filtro Donchian difere — **não** fundir as estratégias sem decisão: são versões registradas na biblioteca); validação de dados em 3 lugares (`indicators/validation.py:22`, `data/history.py:125`, `strategies/backtest.py:71,107` + `indicators/warmup.py`).
- **Critério objetivo de resolução:** contagem por `grep -c`: `_fmt` definido em 1 lugar (de 6); `verdict` definido em 1 lugar (de 3); `_now()` definido em 1 lugar (de 4+3); cada definição única importada nos demais call sites; suíte completa passa; teste de equivalência: saída de cada script/call site antes/depois idêntica (diff dos artefatos gerados em banco temporário). **Exceção explícita:** `trend_rsi.py` vs `trend_rsi_breakout.py` não entram neste critério — fundir estratégias registradas exige decisão humana e nova versão na biblioteca.

#### GOD — Funções longas / god class

- **Severidade:** importante. **Prioridade: P2** — revisão e teste ficam difíceis; não muda resultado; pode ir depois.
- **Impacto:** `run_experiment` (235 linhas) concentra transação, validação e gravação; `core/memory.py` tem 2.257 linhas.
- **Risco da correção:** alto. — refatorar `run_experiment`, `recommend`, `check_criteria`, `_run` e `core/memory.py` (`restore`, `checkpoint`, `_append`) sem mudar comportamento é o tipo de mudança que mais introduz regressão silenciosa — mitigar com testes de equivalência (mesmo `experiment_id` + métricas até a 4ª casa antes/depois) e fazer por função, não por módulo inteiro.
- **Dependências:** B5, SEL-PF, SEL-MIX primeiro (não refatorar código que ainda vai mudar de regra); nenhuma decisão humana.
- **Arquivos a alterar (conferidos):** `core/memory.py` (2.257 linhas; `restore:2101` 157 linhas, `checkpoint:1849` 126, `_append:868` 77), `learning/lab.py:240` (`run_experiment`, 235 linhas), `learning/selector.py:289` (`recommend`, 122), `:189` (`check_criteria`, 98), `strategies/backtest.py:138` (`_run`, 119).
- **Critério objetivo de resolução:** métrica estática por função, medida antes/depois com o mesmo contador (ex.: `radon cc` ou contagem de linhas por função): nenhuma função-alvo acima de 80 linhas após a refatoração (limiar a fixar na implementação; o critério é o número, não a impressão); equivalência comportamental: reexecução de EXP-1/EXP-2 em banco temporário devolve os mesmos `experiment_id`s e as mesmas métricas até a 4ª casa decimal; suíte completa passa.

#### DEP — Dependências sem pin nem lock

- **Severidade:** importante. **Prioridade: P1** — reprodução pode instalar majors diferentes e mudar resultados numéricos (ambiente atual: numpy 2.5.5, pandas 3.1.2, acima do piso sem teto); barato de corrigir e pré-requisito de qualquer afirmação de reprodutibilidade da Fase 4.
- **Impacto:** `requirements.txt` só tem pisos (`pandas>=2.0`, `numpy>=1.26`, `requests>=2.31`); sem `pyproject`/`setup.py`, sem lock, sem pytest.
- **Risco da correção:** baixo. — pinar versões exatas (ou `==` com faixa testada) e gerar lock; risco de o pin quebrar em outra plataforma — mitigar testando a instalação limpa no mesmo ambiente (VM) antes de commitar.
- **Dependências:** nenhuma de correção; decisão humana: nenhuma (pin é fato do ambiente testado, não escolha de versão nova — não trocar major sem teste).
- **Arquivos a alterar (conferidos):** `requirements.txt` (+ novo lock, ex.: `requirements.lock` ou `uv.lock` — formato a decidir na implementação, sem trocar de gerenciador sem registro).
- **Critério objetivo de resolução:** em ambiente limpo (venv novo), `pip install -r requirements.txt` instala exatamente as versões pinadas (`pip freeze` confere com o lock, diff vazio); suíte completa passa nesse ambiente; `python -c "import numpy, pandas; print(numpy.__version__, pandas.__version__)"` devolve as versões pinadas.

#### TEST-FRACO — Testes fracos ou ausentes por módulo

- **Severidade:** importante. **Prioridade: P1** — o módulo que orquestra o ciclo inteiro (`learning/simulation.py`, 214 linhas) tem só 3 testes; fontes de dados quase sem teste real.
- **Impacto:** o ciclo orquestrado é o menos testado do sistema.
- **Risco da correção:** baixo. — só adiciona testes; risco de os novos testes fixarem comportamento errado atual — mitigar revisando cada asserção contra o desenho (Fase 4 §4.4/§4.7), não contra o código.
- **Dependências:** B5 e EVO-1/EVO-2 (os testes do ciclo precisam do comportamento corrigido como oráculo; escrever os testes do ciclo antes da correção B5 fixaria o bug como esperado). Nenhuma decisão humana.
- **Arquivos a alterar (conferidos):** `tests/test_learning_simulation.py` (3 testes hoje), `tests/test_data_*.py`, `tests/` (novo `tests/test_learning_cycle.py` se preferir separar orquestração de `run_cycle`); `reports/cycle.py` (sem arquivo próprio de teste); `config/` (sem testes).
- **Critério objetivo de resolução — testes mínimos que o ciclo orquestrado precisa** (todos em banco temporário, sem holdout, sem banco real):
  1. `test_run_cycle_caminho_feliz`: 1 job válido (desenvolvimento) → experimento + avaliação + aprendizado + recomendação + relatório versionado; resumo devolve os ids e `ja_existia=False`.
  2. `test_run_cycle_duplicata_ja_existia`: mesmo job 2× → 2ª rodada marca `ja_existia=True`, não duplica experimento/trades/aprendizados.
  3. `test_run_cycle_recusa_holdout`: job com `segment="holdout"` → `ValueError` antes de qualquer gravação (banco inalterado).
  4. `test_run_cycle_falha_no_meio_nao_grava_parcial`: job que falha após o experimento (ex.: falha simulada no motor) → nenhum experimento/trade/avaliação parcial persiste (atomicidade da transação).
  5. `test_run_cycle_relatorio_nao_sobrescreve` (D5): duas rodadas → dois arquivos de relatório distintos (`_2`, `_3`…), o primeiro intacto (hash conferido).
  6. `test_run_cycle_sem_trades_e_valido`: job sem trades → experimento registrado, sem aprendizado de vantagem, recomendação `ficar_de_fora`.
  7. `test_run_cycle_cadeia_motor_evolucao_seletor`: rodada completa com aprendizado de evidência positiva → evolução propõe, seletor decide, cada elo cita o anterior por id (`evidence_refs` → hipótese → experimento → avaliação → recomendação).
  8. `test_run_cycle_jobs_vazio`: lista vazia → resumo vazio, sem gravação, sem erro.
  Contagem: `grep -c "def test" tests/test_learning_simulation.py` ≥ 8 (hoje 3) + suíte completa passa. Para `data/*`: cada fonte com ao menos 1 teste não-mockado de leitura de fixture local (não de API viva); `reports/cycle.py` com arquivo próprio (`tests/test_reports_cycle.py`, ≥ 3 testes: versionamento, manifesto de entrada, campos obrigatórios).

#### PERF — `fetch_all` em toda chamada + gargalo medido em `record_contexts`

- **Severidade:** importante. **Prioridade: P1** — cada rodada forward fica mais lenta linearmente; a coleta contínua pagará esse custo todo mês (U01 depende de rodadas baratas).
- **Impacto:** reexecução com 0 novos contextos leva 8,3 s; dedup (`set(existing)`) custa 6,6 s por rodada e cresce linearmente com o banco.
- **Risco da correção:** médio. — a causa é `_as_utc_datetime` (`learning/context.py:86-98`) chamando `pd.to_datetime()` por escalar; vetorizar ou normalizar na escrita muda o caminho de dedup — risco de falso positivo/negativo de duplicata (contexto duplicado ou perdido) — mitigar com teste de igualdade do conjunto dedupado antes/depois sobre os 21.014 contextos reais (cópia temporária).
- **Dependências:** U12 (cache de indicadores/contextos por hash + reexecução incremental — fora do meu escopo; o PERF aqui é a correção do gargalo medido, U12 é a solução estrutural; coordenar para não haver duas implementações do mesmo cache); nenhuma decisão humana.
- **Arquivos a alterar (conferidos):** `learning/context.py` (`_as_utc_datetime`, `record_contexts`), `learning/engine.py` (`fetch_all` l. 101, 107, 238, 245, 358, 361, 375), `learning/selector.py`, `learning/monitor.py`, `learning/evolution.py` (uso de `fetch_all` — paginação/consulta por chave onde o acesso é por chave).
- **Critério objetivo de resolução — medição antes/depois, não "ficou mais rápido":** reproduzir a medição do diagnóstico no mesmo cenário (cópia `/tmp`, 19.750 contextos sintéticos BTC 1h, reexecução com 0 novos): baseline registrado — 1ª carga 2,5–2,9 s; reexecução 8,3 s (8,27/8,32/9,22 s); dedup 6,6 s. Após a correção, mesma medição, mesmo hardware/ambiente: reexecução com 0 novos ≤ 2,0 s **e** dedup ≤ 0,5 s (alvos a confirmar na implementação; o critério é a medição repetida 3× com média e desvio, não uma única execução); teste de correção do dedup: conjunto de contextos após reexecução idêntico ao de antes (0 duplicatas, 0 perdas — `SELECT COUNT(*)`, `COUNT(DISTINCT context_id)` conferidos na cópia); `run_cycle` completo antes/depois com tempo registrado no relatório da correção.

#### DOCS — Documentos desatualizados que contradizem o código

- **Severidade:** importante. **Prioridade: P1** — quem lê o doc entende o estado errado do projeto; o pacote de auditoria depende de docs verdadeiros (Fase 4 §4.9.2).
- **Impacto:** `RELATORIO_FASE3.md` contradiz a si mesmo; `PROVA_ANCORA_EXTERNA.md` desatualizada; `RESUMO_TECNICO.md` para na Fase 2.
- **Risco da correção:** baixo. — só texto; risco de introduzir nova divergência — mitigar gerando os números a partir dos artefatos (U09) ou conferindo cada número citado contra o banco/código no momento da escrita.
- **Dependências:** B5 (o estado correto dos 14 aprendizados só existe após a errata); D2/I7 (atestação da âncora — fora do meu escopo, mas o doc `PROVA_ANCORA_EXTERNA.md` é o mesmo arquivo; coordenar); decisão humana: nenhuma para corrigir fatos; se a correção mudar afirmação de estado da Fase 3 (ex.: "aguardando auditoria"), registrar como correção de doc, não como novo veredito.
- **Arquivos a alterar (conferidos):** `docs/RELATORIO_FASE3.md` (cabeçalho l. 3 vs §6), `docs/PROVA_ANCORA_EXTERNA.md` (3 checkpoints e hashes `b66c5aee…`/`94c7032f…` vs 4 checkpoints, `91b2d120…`/`1686131d…`), `docs/RESUMO_TECNICO.md` (para na Fase 2, ~l. 769).
- **Critério objetivo de resolução:** checklist verificável por script + leitura: cada afirmação de número/data/hash nos 3 docs confere com a fonte (`sha256sum` dos checkpoints, `SELECT COUNT(*)` por tabela, `git log`); `grep -n "Fase 3 não iniciada" docs/RESUMO_TECNICO.md` = 0; `grep -n "aguardando auditoria final (Debi)" docs/RELATORIO_FASE3.md` = 0 sem a ressalva do §6; atestação regenerada confere com o checkpoint corrente (gate G4.1 item 4 passa). Se algum número não for verificável por comando/consulta, o item é marcado "sem critério objetivo" no relatório da correção — não dado como resolvido.

#### UNUSED-IMPORTS — Imports não usados

- **Severidade:** menor. **Prioridade: P2** — higiene; pode ir depois.
- **Impacto:** ruído de leitura; nenhum efeito em resultado.
- **Risco da correção:** baixo. — remoção mecânica; risco de remover import com efeito colateral (ex.: import que registra algo) — mitigar conferindo cada um antes de remover.
- **Dependências:** nenhuma. Decisão humana: nenhuma.
- **Arquivos a alterar (conferidos):** `core/contracts.py:23` (`field`), `core/memory.py:71` (`Costs`), `data/cache.py:9`, `data/history.py:33`, `data/storage.py:8` (`Path`), `indicators/momentum.py:7` (`np`), scripts diversos.
- **Critério objetivo de resolução:** `ruff check --select F401 .` (ou `flake8 --select=F401`, conforme a ferramenta adotada — a mesma nos dois lados da medição) = 0 ocorrências nos arquivos listados; suíte completa passa. **Sem critério objetivo possível além do linter:** não há comportamento observável — o critério é o linter, declarado aqui como tal.

#### NO-FROZENDICT — `learning/engine.py` não usa `FrozenDict`

- **Severidade:** menor. **Prioridade: P2** — consistência de imutabilidade; `lab.py` e `selector.py` já usam.
- **Impacto:** dicionários mutáveis no motor onde o resto do sistema congela.
- **Risco da correção:** baixo-médio. — trocar `dict` por `FrozenDict` nos summaries/statements do motor pode quebrar código que muta o dict depois de criado — mitigar com busca de mutações (`grep` por atribuição nas chaves) antes de trocar.
- **Dependências:** B5 (não mexer nos mesmos summaries que B5 reescreve antes de B5 estar pronto — fazer depois ou junto, nunca antes). Decisão humana: nenhuma.
- **Arquivos a alterar (conferidos):** `learning/engine.py` (único de `learning/` sem `FrozenDict`; cf. `learning/lab.py:45,396`, `learning/selector.py:15,341,405`).
- **Critério objetivo de resolução:** `grep -n "FrozenDict" learning/engine.py` > 0 e `grep -rn "from core.contracts import" learning/engine.py` inclui `FrozenDict`; teste: `learn()` devolve summaries que levantam `TypeError` (ou equivalente de imutabilidade) ao tentar mutação; suíte completa passa.

#### SLEEPS — Testes concorrentes dependem de `time.sleep`

- **Severidade:** menor. **Prioridade: P2** — risco flaky não provado; passaram na cópia; pode ir depois.
- **Impacto:** `sleep` de 0,001–0,3 s como sincronização em testes de backup/restore concorrente.
- **Risco da correção:** baixo-médio. — trocar `sleep` por sincronização por evento (`threading.Event`, barreira, ou espera com timeout e condição) pode expor race real hoje mascarado pelo sleep — se expor, o race é o defeito a corrigir, não o teste a reverter.
- **Dependências:** nenhuma de correção; A3/A4 (backup/restore — fora do meu escopo) se o race exposto for no código de produção, não no teste.
- **Arquivos a alterar (conferidos):** `tests/test_core_backup_concurrent.py` (sleeps l. 68, 77, 112, 118), `tests/test_core_restore_concurrent.py` (l. 57, 145, 168).
- **Critério objetivo de resolução:** `grep -rn "time.sleep" tests/test_core_backup_concurrent.py tests/test_core_restore_concurrent.py` = 0; os dois arquivos passam em 20 execuções seguidas (`for i in $(seq 20); do python -m unittest tests.test_core_backup_concurrent tests.test_core_restore_concurrent || exit 1; done`) sem flaky; se algum race real aparecer, ele é registrado como problema novo, não escondido com sleep.

---

## 4. Upgrades em detalhe — os 20, com benefício mensurável

Cada seção traz: prioridade, dependências (de correções e entre upgrades),
benefício mensurável (como será medido), risco e se depende de decisão humana.
Referências internas ("01 §2.x" etc.) apontam para os rascunhos-fonte em
`/tmp/plano_atualizacao/`.

### 4.1 Cadeia estatística

#### U03 — Sensibilidade a custos automatizada em toda avaliação

- **Prioridade: P1** — sem ela, A6 continua não executável e aprovações continuam dependentes da hipótese exata de custos.
- **Dependências:** de correções: **COST-1** (função de sensibilidade); decisão humana
  **DH-§8.6 / DH-F4.6** (custos B3/FIIs e proventos) e **DH-F4.5** (multiplicador A6, ×1,5
  proposto). De outros upgrades: **U12** (cache — mitigação do custo ×3 de rodadas; U12 não é
  pré-requisito, é mitigação recomendada).
- **Benefício mensurável:** nº de avaliações cujo veredito depende do cenário de custos
  (0 / congelado / ×1,5). Medido por: reaplicar a sensibilidade às 15 avaliações existentes
  (cópia do banco) e contar quantas mudam de leitura entre cenários; depois, em cada rodada
  decisória, o relatório traz a contagem por cenário.
- **Risco:** baixo-médio. Custo computacional ×3 por avaliação; risco de a linha de sensibilidade
  ser lida como experimento independente (mitigar: identidade distinta ou linha adicional
  claramente marcada, nunca mutação do experimento base).
- **Depende de decisão humana: SIM — DH-§8.6/DH-F4.6 (valores de custos B3/FIIs e proventos)
  e DH-F4.5 (multiplicador ×1,5 do A6).**

#### U04 — IC para Profit Factor + bootstrap por célula de regime

- **Prioridade: P1** — PF não tem IC e células herdam o IC global sem IC próprio (SEL-MIX);
  sem isso, nenhuma afirmação por regime tem evidência própria.
- **Dependências:** de correções: **B5** (outro escopo — o vocabulário de veredictos precisa
  existir antes); **SEL-MIX** (fora deste escopo — o seletor casa expectância de regime com IC
  global; o IC por célula é o reparo desse problema); **NMONTHS** (a definição de mês entra no
  bootstrap por célula). De outros upgrades: nenhuma.
- **Benefício mensurável:** largura do IC de PF por avaliação; nº de células que perdem a
  aparência de força quando avaliadas com IC próprio. Medido por: reaplicar às 15 avaliações
  (cópia do banco) e contar células com PF > 1,2 pontual mas IC de PF incluindo 1 (ou
  bootstrap por célula indisponível por < 12 meses).
- **Risco:** médio. PF é razão — instável com poucos meses; mitigar exigindo `MIN_MONTHS=12`
  por célula (células com menos meses ficam "sem IC próprio", nunca com IC fabricado).
  Risco de o IC de PF virar critério implícito antes de decisão — mitigar: U04 entrega o IC
  como medida descritiva; só vira critério com decisão humana.
- **Depende de decisão humana: SIM — decidir se o IC (de PF e por célula) vira critério
  futuro (DH-F4.5, aprovação dos critérios do seletor antes do congelamento). Sem essa
  decisão, o IC é descritivo e não decide nada.**

#### U06 — Poder estatístico por série

- **Prioridade: P1** — séries diárias têm 2–16 trades e "sem evidência" hoje pode ser só falta de amostra.
- **Dependências:** de correções: nenhuma direta (descritivo); usa **A4** (efeito mínimo
  0,2%/trade) como parâmetro. De outros upgrades: nenhuma.
- **Benefício mensurável:** nº de combinações reclassificadas para "sem poder". Medido por:
  para cada combinação, poder do teste de expectância > 0 dado n, volatilidade e efeito mínimo
  0,2%/trade, + n necessário para poder 80%; contar quantas das 15 combinações caem em
  "sem poder" vs. "sem evidência com poder adequado". Suposições declaradas no relatório.
- **Risco:** baixo. Descritivo; o risco é interpretar "sem poder" como "evidência negativa" —
  mitigar com rótulo fechado distinto de `reprovar`/`sem evidência`.
- **Depende de decisão humana: SIM — o efeito mínimo (0,2%/trade, que é o piso A4, DH-F4.5).
  Se o Atlas mudar A4, o cálculo de poder muda junto.**

#### U17 — Livro-razão da família + alfa repartido implementados

- **Prioridade: P0** — é a implementação do reparo de FAM-1; sem o livro-razão, a família continua sendo campo solto por chamada.
- **Dependências:** de correções: **FAM-1** (definição da família única) e **A7-1** (o piso do
  R1 limita o m suportado por marco — o livro-razão deve registrar o m máximo suportado).
  Decisão humana **DH-§8.4 / DH-F4.5** (alfa 0,01/0,04 + tabela nova). De outros upgrades:
  nenhuma. Pré-requisito técnico: padrão de tabela append-only da Fase 2 (hash, integridade).
- **Benefício mensurável:** p-valores recorrigidos e significâncias revogadas passam a ser
  contáveis (hoje impossível saber). Medido por: após a implementação, crescer m de 14 para 15
  numa janela de teste e contar as significâncias revogadas pelo registro append-only; no
  banco real, listar quantas das significâncias históricas mudam com m=15.
- **Risco:** médio. Tabela nova exige o rigor da Fase 2 (qualquer erro de DDL/hash trava a
  memória); crescimento de m revoga significâncias — efeito correto, mas sensível (comunicar
  como revogação registrada, nunca como "correção silenciosa").
- **Depende de decisão humana: SIM — DH-§8.4/DH-F4.5 (alfa 0,01/0,04 e autorização da tabela
  nova).** Ver §3.2 para o conteúdo do livro-razão e o tratamento das significâncias passadas.

#### U10 — Regime: validar vol/volume como descritores + persistência/transição (só o desenho estatístico)

- **Prioridade: P2** — estudo descritivo pré-registrado; não muda ctx-v1 nem decide nada nesta rodada.
- **Dependências:** de correções: **SEL-MIX** (fora deste escopo — sem IC por célula, a
  comparação entre células não tem incerteza); **U04** (IC por célula é o instrumento da
  comparação). De outros upgrades: nenhuma. Este item cobre **só o desenho estatístico**;
  implementação do script (`scripts/diagnose_regime_vol.py`) e coleta ficam fora deste plano.
- **Benefício mensurável:** diferença de expectância entre células (vol/volume) com IC.
  Medido por: estudo pré-registrado, só desenvolvimento — diferença de expectância entre
  células com IC 90%; critério de sucesso do estudo: IC que exclui zero fora da amostra,
  não no desenvolvimento. Se nada for significativo, o resultado "sem efeito detectado" fecha
  a questão. **Só vira ctx-v2 com decisão humana e poder preditivo fora da amostra.**
- **Risco:** médio. Overfitting por múltiplas divisões — mitigar com pré-registro + correção
  de múltiplas comparações (a família do estudo entra no livro-razão, U17).
- **Depende de decisão humana: SIM — pré-registro do estudo e, separadamente, qualquer
  mudança para ctx-v2 (só com poder preditivo fora da amostra). Decisão a registrar antes de
  rodar o estudo, nunca depois de observar resultados.**

#### U14 — Correlação entre estratégias / dependência de evento comum

- **Prioridade: P2** — descritivo; R1 e família m tratam combinações como independentes, mas
  MACD e TrendRSI lucraram no mesmo evento (nov/2024).
- **Dependências:** de correções: nenhuma (não muda nenhum critério); usa as avaliações
  existentes. De outros upgrades: alimenta **U08** (advogado do diabo, fora deste escopo) como
  contexto, sem dependência de implementação.
- **Benefício mensurável:** correlação média por série; fração do P&L vinda de meses em comum.
  Medido por: novo `learning/correlation.py` aplicado às 15 avaliações — correlação dos
  retornos mensais por série e fração do P&L concentrada em meses comuns; relatório com os
  dois números por série.
- **Risco:** baixo. Descritivo; não muda estado, critério ou veredito.
- **Depende de decisão humana: NÃO.**

#### U19 — Validação cruzada entre séries

- **Prioridade: P2** — descritivo; cada combinação é avaliada isolada, sem medida de "funciona em mais de uma série?".
- **Dependências:** de correções: nenhuma; usa avaliações existentes. De outros upgrades:
  alimenta **U08** (fora deste escopo) como contexto.
- **Benefício mensurável:** expectância/PF/IC por série e nº de séries concordantes.
  Medido por: novo `learning/cross_series.py` — tabela por estratégia com expectância, PF e
  IC por série + contagem de séries concordantes (mesmo sinal de expectância com IC positivo);
  contexto para seletor e U08, **não critério** (uma estratégia pode ser válida numa série só).
- **Risco:** baixo. Descritivo; o risco é usá-lo como critério implícito — mitigar declarando
  no relatório que não é critério de aprovação/reprovação.
- **Depende de decisão humana: NÃO.**

---

### 4.2 Integridade, memória e dados

#### U05 — Detecção de revisão de candle, divergência entre fontes e volume zero

- **Prioridade: P1** (alto impacto; resolve Q1 e Q2, que são P1). **Depende de decisão humana: SIM — qual decisão: (a) o limiar de divergência entre fontes que dispara o alerta/quarentena e (b) o destino das revisões (quarentena com decisão humana, rejeição, ou aceitação como novo registro versionado) — cf. diagnóstico §7, "limiar e destino das revisões"; relaciona-se com F4-§9.5-11 (limiar V9 de salto de preço) e com a regra de correção de candle já aceito da Fase 4 §4.2.5.4.**
- **Dependências:** correções Q1, Q2, GAPS, PROV (a detecção precisa dos campos que essas correções criam); T1 (o manifesto persistido é onde a detecção é registrada); F4-BASE (a quarentena vive no mundo forward, `forward_gaps`/`forward_decisions`).
- **Benefício mensurável e como será medido:** nº de revisões/divergências/volume-zero detectados por coleta — hoje 0 por construção (a detecção não existe). Medição: após a implementação, rodar a detecção sobre as séries históricas existentes e contar quantos eventos ela encontra (o piso conhecido é 10 candles de volume zero no BTC 1h + as divergências Yahoo/Brapi que a re-verificação trimestral por amostragem encontrar); depois, por coleta forward, registrar a contagem no manifesto de execução. Meta de medição: a contagem por coleta é publicada, não zerada por construção.
- **Risco:** baixo-médio. Falso positivo por ajuste legítimo de proventos — mitigar tratando ajuste de proventos como categoria própria (não como divergência), cf. diagnóstico.
- **Arquivos:** `data/history.py`, `data/collector.py`, novo log de qualidade.

#### U12 — Cache de indicadores/contextos por hash + reexecução incremental

- **Prioridade: P1** (médio impacto; resolve o gargalo PERF medido: dedup de 6,6 s por rodada em `record_contexts`, crescendo linearmente com o banco). **Depende de decisão humana: NÃO.**
- **Dependências:** correções IDX (o perfil de leitura muda com o cache; medir junto) e PERF (o gargalo que ele resolve — fora do escopo desta cadeia, mas a medição é conjunta); N1/N2 (o hash da chave de cache deve usar a mesma normalização canônica, senão o cache diverge da cadeia).
- **Benefício mensurável e como será medido:** tempo de `run_cycle` antes/depois. Medição: benchmark reproduzindo o do diagnóstico (cópia `/tmp`, ~19.750 contextos sintéticos BTC 1h): 1ª carga 2,5–2,9 s; reexecução com 0 novos 8,3 s (dos quais 6,6 s no `set(existing)`). Após o cache, a reexecução com 0 novos deve cair para ordem de grandeza da 1ª carga ou menos, e o tempo deve deixar de crescer linearmente com o banco (medir com 2 tamanhos de banco e exigir crescimento sublinear). Mitigação do risco: chave por hash + teste de igualdade bit a bit (cache errado = resultado errado).
- **Risco:** médio. Cache errado = resultado errado — mitigar com chave por hash + teste de igualdade bit a bit e bootstrap vetorizado com numpy.
- **Arquivos:** novo `learning/cache.py`, `learning/context.py`, `learning/engine.py`, `strategies/bootstrap.py`.

#### U13 — Verificação periódica automatizada + carimbo externo OpenTimestamps

- **Prioridade: P1** (médio impacto; resolve a atestação que já ficou desatualizada — D2/I7). **Depende de decisão humana: SIM — qual decisão: o mecanismo de âncora (OpenTimestamps, gist, ou outro carimbo externo) — cf. diagnóstico §7, "mecanismo de âncora"; relaciona-se com M10 (o nome correto até lá é "espelho local").**
- **Dependências:** correções D2/I7, M4, M10 (a atestação e o nome precisam estar certos antes de automatizar); F4-BASE (o script de verificação periódica e o gate G4.1 são a base que o recebe); VERIF-OK (o veredito da verificação periódica deve ser fail-closed).
- **Benefício mensurável e como será medido:** intervalo máximo sem verificação; checkpoints com âncora válida. Medição: após a implementação, registrar `última_verificação` e exigir que nenhum checkpoint fique mais de N dias sem verificação (N a definir na decisão humana — propor 7 dias); e que 100% dos checkpoints publicados tenham atestação válida (`scripts/verificar_ancora.py` exit 0). Hoje: a atestação ficou desatualizada por uma publicação inteira sem detecção.
- **Risco:** baixo.
- **Arquivos:** novo `scripts/verificar_integridade_periodica.py`, `scripts/verificar_ancora.py`.

#### U09 — Relatórios gerados a partir dos valores + diff por script

- **Prioridade: P1** (alto impacto; resolve a divergência prosa × artefato — D1/D9/D10/D11/M8). **Depende de decisão humana: NÃO.**
- **Dependências:** correções D2/I7, D6, M4, M6/D8 (as convenções que o gerador aplica precisam existir antes); T1 (o gerador cita manifestos persistidos, não valores digitados); F4-BASE (`scripts/montar_pacote.py` é o consumidor do gerador).
- **Benefício mensurável e como será medido:** citações órfãs por relatório → 0. Medição: após a implementação, rodar o gerador sobre os relatórios existentes e contar citações que não resolvem para artefato existente (hoje: desconhecido, porque nunca foi medido — a primeira medição é a linha de base); depois, o gerador falha (exit != 0) se uma citação não resolver. Meta: 0 citações órfãs em todo relatório gerado após a correção.
- **Risco:** baixo.
- **Arquivos:** novo `scripts/gerar_relatorio.py`, `scripts/diff_fase.py`.

---

### 4.3 Ciclo de aprendizado

#### U01 — Ciclo contínuo: gatilho por dado novo + delta entre rodadas

- **Prioridade (diagnóstico):** alto. Nesta rodada: P1. — o ciclo contínuo é a razão de existir do `simulation.py`; sem ele, cada rodada é manual e a reexecução idêntica dá 0 aprendizados (D5).
- **Dependências:** de correções: B5, EVO-1, EVO-2 (o ciclo contínuo rodando sobre veredictos falsos multiplica o erro); PERF (rodada barata — sem ele, o gatilho por dado novo dispara rodadas de 8+ s); TEST-FRACO (os 8 testes mínimos do ciclo são o oráculo do gatilho). De upgrades: U12 (cache/reexecução incremental — fora do meu escopo; o delta de U01 usa o cache de U12 ou um delta próprio mínimo — decidir na implementação e registrar, sem duplicar).
- **Benefício mensurável e como será medido:** experimentos `ja_existia` por rodada → 0 (rodada sobre dados sem mudança não regrava nada); tempo de rodada antes/depois (mesma medição do PERF). Medição: log de `run_cycle` em banco temporário, 3 rodadas seguidas sobre os mesmos dados → 2ª e 3ª com 0 experimentos novos e tempo registrado.
- **Risco:** baixo-médio. — gatilho errado pula reavaliação que deveria acontecer — mitigar com log do que foi pulado (toda decisão de pular registra série, intervalo e motivo) e com reavaliação completa periódica (a definir: mensal) como rede de segurança.
- **Decisão humana:** não. Arquivos: `learning/simulation.py`, novo `scripts/rodada_incremental.py`.

#### U02 — Decomposição de P&L e concentração top-N no lab

- **Prioridade (diagnóstico):** alto. Nesta rodada: P1. — a fragilidade do MACD (top-3 = 38% do lucro; sem eles P&L +4.827 vira −2.913) só apareceu em script avulso; o lab devolve só agregados.
- **Dependências:** de correções: nenhuma (só descritivo; não muda veredicto). De upgrades: alimenta U08 (o advogado do diabo usa a concentração como teste de refutação) e U18 (drawdown por regime — a concentração por regime é o mesmo cálculo fatiado).
- **Benefício mensurável e como será medido:** reaplicar a decomposição às 15 avaliações e contar quantas mudam de leitura (ex.: "lucro depende de ≤ 3 trades" vs. "distribuído"); métrica: nº de avaliações com top-3 ≥ 30% do P&L, antes 0 conhecidas (só o MACD, manual) → valor medido após a implementação, registrado no relatório.
- **Risco:** baixo. — só descritivo; nenhum critério muda.
- **Decisão humana:** não. Arquivos: `strategies/metrics.py`, `learning/lab.py`.

#### U07 — Placar de hipóteses + registro de erros e do que mudou

- **Prioridade (diagnóstico):** alto. Nesta rodada: P1. — não existe visão "aprovadas/reprovadas/em investigação com evidência", nem vínculo erro → correção; o placar é o que permite responder o estado do sistema sem ler o banco à mão.
- **Dependências:** de correções: B5 (o placar sobre aprendizados falsos mostra o estado falso — só tem valor após a errata), DOCS (o placar é a fonte gerada que substitui prosa à mão). De upgrades: U20 (memória de erros recorrentes — o placar exibe os modos de falha que U20 detecta) e U08 (o placar exibe as favoritas que o advogado do diabo testou).
- **Benefício mensurável e como será medido:** tempo para responder "quantas hipóteses vivas e por quê" — medir antes (leitura manual do banco, cronometrada) vs. depois (uma consulta ao placar, < 1 s); erros com correção vinculada vs. sem: `SELECT COUNT(*) FROM <registro de erros> WHERE correcao IS NULL` → 0 para erros conhecidos (B5, D1, D5).
- **Risco:** baixo. — só leitura e relatório; nunca muda estado.
- **Decisão humana:** não. Arquivos: novo `learning/scoreboard.py`, `reports/cycle.py`.

#### U08 — "Advogado do diabo" automático

- **Prioridade (diagnóstico):** alto. Nesta rodada: P1. — motor e evolução só buscam confirmação; nada tenta refutar a hipótese favorita; é o mecanismo central do núcleo competitivo.
- **Dependências:** de correções: B5 (os testes de refutação partem do IC correto), SEL-MIX (refutação por regime precisa de IC por célula), SAMP-1 (amostra mínima). De upgrades: U02 (concentração top-N é um dos testes), U04 (IC de PF — fora do meu escopo; sem ele, o teste "IC de PF inclui zero?" fica pendente — registrar como teste adiado, não inventar), U19 (validação cruzada entre séries — fora do meu escopo; o teste "funciona em mais de uma série?" depende dele).
- **Benefício mensurável e como será medido:** nº de favoritas com ≥ 1 teste de refutação falhando (hoje 0, porque o teste não existe). Testes: IC inclui zero? top-3 carregam o lucro? blocos falham? R1 corrigido? custos ×1,5 matam o edge? Medição: rodar sobre as 15 avaliações e contar quantas favoritas têm ≥ 1 falha; registrado como `AnalysisReport`, nunca muda estado.
- **Risco:** baixo-médio. — teste de refutação mal calibrado pode "refutar" tudo (ex.: IC largo por amostra pequena ≠ evidência contra) — mitigar distinguindo "refutado" (IC todo negativo, R1 corrigido, blocos 0/4) de "sem poder para refutar nem confirmar".
- **Decisão humana:** não. Arquivos: novo `learning/devil_advocate.py`.

#### U11 — Monitor: limiares Fase 4 §4.6.2 + painel mínimo JSON/texto + degradação com IC

- **Prioridade (diagnóstico):** médio. Nesta rodada: P1. — o monitor v1 é cego a qualidade de dados e bootstrap (I14, MON-2); a Fase 4 §4.6 exige os limiares novos antes das rodadas forward.
- **Dependências:** de correções: I14 (seção de bootstrap no relatório), MON-1 (drawdown inventado), MON-2 (degradação com IC), PERF (o painel lê `fetch_all` — sem paginação, o painel herda o gargalo). De upgrades: U07 (o placar exibe os alertas do monitor) e U13 (verificação periódica — fora do meu escopo; o painel pode exibir o intervalo desde a última verificação, mas não a implementa).
- **Benefício mensurável e como será medido:** tempo até detectar degradação (cenário de teste com degradação injetada: antes, o monitor não detecta por falta de IC/qualidade; depois, detecta na 1ª janela com o motivo correto); alertas de qualidade/mês (contagem de alertas de gap/volume zero por janela, antes 0 por construção → valor medido).
- **Risco:** baixo-médio. — limiar errado gera alerta em excesso ou silêncio — mitigar com os limiares da Fase 4 §4.6.2 como valores iniciais e revisão após as primeiras janelas reais.
- **Decisão humana:** SIM — F4-§9.5 nº 5 (limiares novos do monitor v1 e critérios do seletor forward — aprovar os valores ou alterá-los antes do congelamento; inclui os pisos A4, A6 e a repartição de alfa). Sem essa decisão, implementar com os valores propostos em §4.6.2 e marcá-los como provisórios, nunca como aprovados.
- **Arquivos:** `learning/monitor.py`, `reports/cycle.py`, novo `scripts/painel_monitoramento.py`.

#### U15 — Protocolo de expansão do universo com pré-registro

- **Prioridade (diagnóstico):** médio. Nesta rodada: P2. — documento de protocolo, sem efeito até que um ativo novo seja proposto; pode ir depois da rodada decisória, mas antes de qualquer expansão.
- **Dependências:** de correções: nenhuma direta (o protocolo impede que a expansão futura repita o erro de família — ver FAM-1, fora do meu escopo; o protocolo deve citar a regra de família e o aumento de `m`). De upgrades: U17 (livro-razão da família — fora do meu escopo; o protocolo sem o livro-razão é só texto — registrar essa limitação no próprio documento).
- **Benefício mensurável e como será medido:** ativos com pré-registro vs. sem — após a adoção, 100% dos ativos novos entram com pré-registro (contagem no documento de expansão); sem o protocolo, o contador nem existe.
- **Risco:** baixo-médio. — protocolo rígido demais desincentiva expansão legítima; flexível demais não impede cherry-picking — mitigar com o pré-registro obrigatório e a regra explícita de aumento de `m`.
- **Decisão humana:** SIM — cada ativo novo (diagnóstico §7, U15) e F4-§9.5 nº 1 (autorização por experimento). O protocolo em si não precisa de decisão; cada ativo que ele admitir precisa.
- **Arquivos:** novo `docs/EXPANSAO_UNIVERSO.md` (universo fixo hoje em `config/assets.py`).

#### U16 — Sazonalidade/horário e eventos corporativos B3 como contexto descritivo

- **Prioridade (diagnóstico):** baixo-médio. Nesta rodada: P2. — estudo descritivo; fecha a questão do horário (inclusive a janela 11h–17h do Analisador BTC), mas não trava nenhuma decisão.
- **Dependências:** de correções: nenhuma (só desenvolvimento, sem mudar ctx-v1). De upgrades: U10 (regime com vol/volume — fora do meu escopo; os dois estudos partilham o desenho de pré-registro e correção por múltiplas divisões — coordenar o método, não os resultados).
- **Benefício mensurável e como será medido:** retornos por hora/dia/mês com IC e correção por múltiplas comparações; marcador de evento B3 (±3 pregões) como característica registrada, nunca filtro. Se nada for significativo, o resultado "sem efeito detectado" fecha a questão do horário. Medição: nº de baldes significativos após correção (antes: 1 teste manual sem correção → valor de referência, não comparável).
- **Risco:** médio. — falso positivo por múltiplos baldes — mitigar com pré-registro + correção (Bonferroni/Holm sobre os baldes) e declarando o nº de baldes testados.
- **Decisão humana:** SIM — pré-registro (diagnóstico §7, U16). O estudo só roda com hipótese, baldes e correção pré-registrados antes de observar os resultados; sem pré-registro aprovado, não roda.
- **Arquivos:** novo `scripts/diagnose_sazonalidade_eventos.py`.

#### U18 — Drawdown por regime + B&H diluído por regime

- **Prioridade (diagnóstico):** médio. Nesta rodada: P1. — o drawdown global esconde concentração por regime (a perda do TrendRSI se concentra em consolidação); é insumo direto de A11/R3 no forward.
- **Dependências:** de correções: SEL-PF (o PF por regime precisa estar unificado antes de fatiar o drawdown por regime), SEL-MIX (o fatiamento por regime usa a mesma célula). De upgrades: U02 (a decomposição de P&L por regime é o mesmo cálculo fatiado de outra forma — implementar junto para não duplicar o fatiamento).
- **Benefício mensurável e como será medido:** combinações cujo drawdown global esconde concentração por regime — contar, nas 15 avaliações, quantas têm drawdown de regime ≥ 1,5× o global (antes: 0 conhecidas, só o caso TrendRSI manual → valor medido após a implementação).
- **Risco:** baixo. — só descritivo; nenhum critério muda (A11 usa expectância por regime, não drawdown por regime — o drawdown por regime é contexto, não portão).
- **Decisão humana:** não. Arquivos: `strategies/metrics.py`, `learning/selector.py`, `learning/engine.py`.

#### U20 — Memória de erros recorrentes / modos de falha

- **Prioridade (diagnóstico):** médio. Nesta rodada: P2. — detecção de recorrência como função do sistema; valor cresce com o tempo; pode ir depois da rodada decisória.
- **Dependências:** de correções: DOCS (o registro de erros precisa de fonte verdadeira) e B5 (o primeiro modo de falha a registrar é o próprio B5 — "afirmar vantagem sem IC" — como caso de referência). De upgrades: U07 (o placar exibe os modos recorrentes) e U08 (o advogado do diabo consulta os modos de falha antes de propor — um modo recorrente vira teste de refutação).
- **Benefício mensurável e como será medido:** modos recorrentes detectados (antes: 0, detecção só por lembrança humana); tempo entre 1ª e 2ª ocorrência do mesmo modo (antes: não medido → medido após a implementação, com o B5 como primeiro modo catalogado e a busca por reincidência dele em outros módulos).
- **Risco:** baixo. — vocabulário fechado + consulta; nunca muda estado nem bloqueia nada sozinho.
- **Decisão humana:** não. Arquivos: vocabulário fechado de modos de falha + consulta no monitoramento (sem tabela nova nesta rodada — usar `AnalysisReport` com o modo no campo estruturado; tabela nova só se o volume justificar, com rigor Fase 2).

---

## 5. Mapa de dependências consolidado

### 5.1 Cadeias obrigatórias (as que a tarefa exige, com a origem)

| # | Cadeia obrigatória | Origem |
|---|---|---|
| C1 | **B5 → B5b, EVO-1, EVO-2, U08** (e, na prática, I15, PF-None, I13, SEL-MIX, M11, I14, MON-2, SAMP-1 e quase todos os upgrades). Nenhuma afirmação de aprendizado/hipótese/proposta pode ser lida ou gerada antes de B5. | 03 §1 (B5, EVO-1, EVO-2); 01 §1.12–1.14 (PF-3/I13 dependem de B5); diagnóstico §7 |
| C2 | **N1 + N2 antes de qualquer novo append que possa atingi-los.** Um único append com `-0.0` trava a memória em somente-leitura; um append com `np.timedelta64` trava com `TypeError`. N2 vai no mesmo commit que N1 (mesma função `_canonical_value`), com testes separados. | 02 §1 (N1, N2); diagnóstico §2 |
| C3 | **FAM-1/U17 antes de qualquer recorrigição ou nova afirmação de significância.** Sem família única e sem livro-razão, nenhuma correção de múltiplas tentativas vale o que declara; crescer `m` depois exige recorrigição com revogação append-only. | 01 §1.1, §2.4, §3.2 |
| C4 | **Decisão H1 (DH-§8.3) antes de tocar em scripts de carga e testes de regressão.** Nenhum script que lê `period="4y"`/`history_4y/` é alterado, e nenhum dos 2 testes de regressão que leem o holdout é executado, antes de decididas as opções A/B e o destino desses testes. | 02 §1 (H1); diagnóstico §8.3 |
| C5 | **Decisão A7-1 (DH-§8.4) antes de congelar critérios.** O `m` máximo suportado por marco (e, portanto, os limiares A7) é desconhecido até se decidir entre aumentar N do R1, repartir alfa ou mudar o A7 — e a decisão tem de sair antes de observar resultados. | 01 §1.2, §3.1 |
| C6 | **SEL-1 antes de qualquer decisão forward usar walk-forward.** O critério `== 6` falha sempre no segmento de 4 anos (14 janelas); nenhuma decisão pode usar o critério 4 antes do reparo escolhido (DH-§8.5), e o reparo precisa da aritmética correta de WF-1. | 01 §1.3, §1.7; diagnóstico §8.5 |
| C7 | **COST-1/U03 antes de aprovações dependerem de custos.** Sem a função de sensibilidade (COST-1) e sua automação (U03), nenhuma aprovação pode depender da hipótese exata de custos — e ambas dependem de `forward_costs_v1` congelado (DH-§8.6/DH-F4.6) e do multiplicador A6 ×1,5 (DH-F4.5). | 01 §1.6, §2.1 |
| C8 | **D2/I7 (âncora) antes de nova publicação de checkpoint.** A atestação está desatualizada (3 checkpoints e hashes antigos contra 4 checkpoints atuais); publicar outro checkpoint sem regenerá-la repete o defeito, e a regeneração automática passa a ser exigida pelo gate G4.1. | 02 §2 (D2/I7); Fase 4 §4.1.1 item 4 |

### 5.2 Cadeias obrigatórias adicionais (derivadas dos três rascunhos)

| # | Cadeia | Origem |
|---|---|---|
| C9 | **G-LUFFY (DH-§8.1) → F4-BASE.** A base da Fase 4 só é criada após o gate morto ser substituído; sem decisão explícita, os experimentos 4.2+ seguem formalmente bloqueados. | 02 §1 (G-LUFFY, F4-BASE); diagnóstico §1, §8.1 |
| C10 | **F4-BASE → BORDA (truncamento), U09, U13.** O teste de truncamento de pacote só existe quando `montar_pacote.py` existir; U09 e U13 consomem a base. | 01 §1.10; 02 §4 (U09, U13) |
| C11 | **PF-3 → SEL-PF.** A definição canônica única de PF tem de existir antes de unificar o PF de regime do seletor com o do motor; caso contrário cria-se uma quarta semântica. | 01 §1.12; 03 §1 (SEL-PF) |
| C12 | **U04 → SEL-MIX → EVO-2, U08, U10.** O bootstrap por célula é o instrumento do IC por regime; SEL-MIX sem U04 fica com o campo mas sem o cálculo. | 01 §2.2; 03 §1 (SEL-MIX, EVO-2), §2 (U08) |
| C13 | **T1 → Q1, Q2, GAPS, PROV → U05.** O manifesto persistido é onde qualidade, timeframe, gaps e proventos ficam registrados; a detecção (U05) precisa dos campos que essas correções criam. | 02 §2–§3, §4 (U05) |
| C14 | **PERF + U12 → U01 (e mitigam U03).** Rodada barata é pré-requisito do ciclo contínuo; o cache mitiga o custo ×3 da sensibilidade de custos. Implementar os dois juntos para não haver duas implementações do mesmo cache. | 03 §1 (PERF), §2 (U01); 02 §4 (U12); 01 §2.1 |
| C15 | **TEST-FRACO (8 testes do ciclo) → U01.** Os testes do ciclo são o oráculo do gatilho por dado novo; escrevê-los antes da correção B5 fixaria o bug como esperado — por isso vão depois de B5 e antes de U01. | 03 §1 (TEST-FRACO), §2 (U01) |
| C16 | **B5 → I14 → U11; MON-1 → U11; MON-2 (com DH-F4.5) → U11.** O monitor só tem valor com IC confiável, seção de bootstrap e drawdown correto. | 03 §1 (I14, MON-1, MON-2), §2 (U11) |
| C17 | **G1 (inventário + imposição) → qualquer reexecução/registro novo de experimento.** A governança de experimentos é declarada, não imposta; reexecutar EXP-1/EXP-2 ou gravar experimento sem `require()` repete o defeito que G1 corrige. Ver §10.1 nº 12: G1 é dividido — inventário na fase A, imposição no portão de entrada da fase B. | 02 §2 (G1) |
| C18 | **M4 + M10 + M6/D8 → D2/I7 + D6.** A atestação e a convenção de contagem só fecham limpas se o manifesto declarar `coverage`/`tables_covered`/`publication_commit` e o nome correto for "espelho local". Ver §10.1 nº 10: os três itens P2 são puxados para a fase A (só documentação, risco zero). | 02 §2–§3 |
| C19 | **NMONTHS → I13, U04, SEL-MIX.** A definição real de mês ("mês com ≥1 trade de entrada") tem de estar fixada antes de `bootstrap_eval_detailed` devolver `n_months` e do bootstrap por célula usá-lo. Ver §10.1 nº 11: a correção de docstring (só texto) é puxada para a fase A. | 01 §1.8, §1.14; 01 §2.2 |
| C20 | **M13 = teste (b) do B5.** O teste de determinismo do bootstrap com a configuração de produção (seed 7, 10.000 resamples) é o item (b) dos 9 testes de regressão da Fase 4 §4.1.3 — um só teste, sem duplicata. Ver §10.1 nº 8. | 01 §1.9; Fase 4 §4.1.3 item 6 |

### 5.3 Tabela consolidada — todos os 63 problemas e 20 upgrades

`Depende de` inclui decisões humanas (`DH-…`) quando a decisão é pré-requisito.
`Pré-requisito de` é o que fica bloqueado se o item não for feito.

#### Problemas — cadeia estatística (rascunho 01)

| ID | Pri | Depende de | Pré-requisito de |
|---|---|---|---|
| FAM-1 | P0 | A7-1 (m real entra no piso), B5, U17 (implementação), DH-§8.4/DH-F4.5 (alfa 0,01/0,04 + tabela nova + V2 em m=15 ou família separada) | SEL-2, U17, qualquer recorrigição ou nova significância (C3) |
| A7-1 | P0 | FAM-1 (m real), U17, DH-§8.4/DH-F4.5 (escolher entre aumentar N, repartir alfa, mudar A7, ou combinar) | FAM-1 (circular — ver §10.1 nº 7), SEL-2, congelamento de critérios (C5) |
| SEL-1 | P0 | WF-1 (aritmética correta), FAM-1, DH-§8.5 (reparo (a)–(d)) | SEL-2, qualquer decisão forward que use WF (C6) |
| SEL-2 | P0 | SEL-1, A7-1, FAM-1, PF-3/PF-inf, DH-F4.3 (C6), DH-F4.5 (limiares R1–R4) | Decisões forward com reprovação |
| BIN-1 | P1 | Nenhuma técnica; gap aberto (nulo alternativo a propor + pré-registrar + DH) | Nada (quarentena verificável; o binomial nunca decide) |
| COST-1 | P1 | DH-§8.6/DH-F4.6 (`forward_costs_v1`), DH-F4.5 (A6 ×1,5), U03 (automação) | U03; aprovações que dependam de custos (C7) |
| WF-1 | P1 | DH-F4.5 (aprovar A8); SEL-1/SEL-2 como consumidores | SEL-1 (reparo), SEL-2 (semântica de blocos A8/R4) |
| NMONTHS | P2 | Nenhuma (só se mudar a definição — não proposto) | I13, U04, SEL-MIX (C19) |
| M13 | P1 | Nenhuma; coordenar com B5 teste (b) — C20 | Guarda do determinismo do bootstrap (Fase 4) |
| BORDA | P1 | F4-BASE (`montar_pacote.py`, metade de truncamento); SEL-2/motor forward (fronteira) | Confiança na fronteira warm-up/corte |
| R1-DOC | P2 | Nenhuma | Nada |
| PF-3 | P1 | B5, PF-inf (semântica de `inf` decidida junto), SEL-PF (coordenar) | SEL-PF (C11) |
| PF-inf | P1 | PF-3, B5, DH-F4.5 (tratamento de `inf` no critério 2) | SEL-2 (critério 2) |
| I13 | P1 | B5 (mesma reescrita de `adapters.py`), NMONTHS | Completude da correção B5 (Fase 4 §4.1.3) |

#### Problemas — integridade, memória e dados (rascunho 02)

| ID | Pri | Depende de | Pré-requisito de |
|---|---|---|---|
| N1 | P0 | Nenhuma; nenhuma DH | Qualquer novo append (C2) |
| H1 | P0 | DH-§8.3 (opções A/B + destino dos testes), G-LUFFY, F4-BASE | Scripts de carga, testes de regressão com 4y (C4) |
| G-LUFFY | P0 | DH-§8.1 / DH-F4.2 (substituir o gate) | F4-BASE, experimentos 4.2+ (C9) |
| F4-BASE | P0 | G-LUFFY, DH-F4.7 (congelamentos), DH-F4.8 (git), DH-F4.9 (cron), DH-F4.13 (vocabulário `forward`); D2/I7, D6 | BORDA (truncamento), U09, U13, coleta forward (C10) |
| D2/I7 | P1 | M4, M10 (C18); regeneração automática no gate G4.1 | Nova publicação de checkpoint (C8), U13, U09 |
| D6 | P1 | M6/D8 (C18), F4-BASE (doc criado na base) | Gate G4.1, U09 |
| G1 | P0 | Nenhuma correção antes; DH: confirmar imposição + enumerar chamadores legítimos/isentos | Registro confiável de experimentos (C17) |
| T1 | P1 | Q1, Q2, GAPS, PROV (conteúdo do manifesto); D6; emenda aditiva, sem mudar contrato | Reprodutibilidade de avaliações; U05, U09 (C13) |
| N2 | P1 | N1 (mesmo commit, testes separados) | Appends com timedelta (C2) |
| Q1 | P1 | U05 (detecção sistemática); DH: destino do volume zero (quarentena/rejeição/flag) — Atlas já registrou que volume zero nunca é dado válido sem sinalizar | U05; confiança nos dados |
| Q2 | P1 | T1 (registro no manifesto), U05 | Confiança no timeframe das séries |
| IDX | P2 | Nenhuma; medir junto com U12 | Nada imediato (aceitável hoje: 0,68 s / 19.750 linhas) |
| M6/D8 | P2 | M4 | D6 (C18) |
| M4 | P2 | D2/I7 | D2/I7, M6/D8 (C18) |
| M10 | P2 | D2/I7; U13 (carimbo externo de verdade) | D2/I7, honestidade do nome (C18) |
| CLEAR-RO | P1 | Nenhuma; DH: confirmar que a liberação segue só por decisão humana | Trilha de auditoria da saída de somente-leitura |
| VERIF-OK | P1 | N1 (causa mais provável de mismatch); ver §10.1 nº 6 (ambiguidade de reprodução) | Confiança no veredito de `verify_integrity()` |
| FLOCK | P2 | Nenhuma | Nada (só plataformas sem fcntl) |
| GITIGNORE | P1 | F4-BASE (exceção `!storage/forward/` decidida junto; `evidencias/` NÃO é ignorado — versionado por desenho) | Commits seguros |
| ABS-PATH | P2 | M10 (mesmo caminho `~/.orion-anchors`) | Portabilidade |
| ONE-SHOT | P2 | H1 (a carga é o objeto de DH-§8.3), G1 | Não reexecutar a carga por engano |
| GAPS | P1 | T1, Q1 | Declaração de cobertura pelo lab |
| PROV | P1 | DH-F4.6 / DH-§8.6 (tratamento de proventos), T1 | Comparabilidade B3/FIIs |
| TOKEN-QS | P1 | Nenhuma (verificar antes se a Brapi aceita header; se não, sanitizar logs + documentar) | Segurança do token |
| SET-FREEZE | P2 | N1 (mesma área de contratos; fazer junto) | Imutabilidade profunda dos contratos |

#### Problemas — ciclo de aprendizado (rascunho 03)

| ID | Pri | Depende de | Pré-requisito de |
|---|---|---|---|
| B5 | P0 | DH-§8.2/DH-F4.12 (texto canônico das 14 erratas, pré-aprovado), DH-F4.1 (autorização da Fase 4/4.1) | B5b, EVO-1, EVO-2, I15, PF-None, I13, SEL-MIX, M11, I14, MON-2, SAMP-1, U08 e quase todos os upgrades (C1) |
| B5b | P0 | B5 | Confiança nas hipóteses motoras |
| EVO-1 | P0 | B5 (predicado de evidência positiva + vocabulário) | Qualquer rodada de evolução |
| EVO-2 | P1 | B5, EVO-1, SEL-MIX/U04, SAMP-1 | Evolução por regime |
| I15 | P0 | B5 (mesma função `_global_confidence`, mesma subfase 4.1) | Completude da correção B5 |
| PF-None | P0 | B5 (mesmo `_verdict`) | Completude da correção B5 |
| SEL-PF | P1 | B5, PF-3 (C11) | PF de regime confiável; U18 |
| SEL-MIX | P1 | B5, U04 (C12), SAMP-1; DH-F4.5 se o IC por regime virar critério | A11, EVO-2, U08, U10 |
| M12 | P1 | Nenhuma de correção (guarda contra o contrato, não contra o comportamento atual do critério 1) | Robustez de `recommend()` |
| M11 | P1 | B5 (`bootstrap_status`/`reason`) | Auditoria do critério 1 |
| I14 | P1 | B5; DH só se tocar o contrato `PerformanceSnapshot` (solução preferida evita: ler `evaluations` direto) | U11; visibilidade da ausência de IC |
| SAMP-1 | P1 | B5, U06; DH: valor do mínimo global de existência (ver §10.2 A1) | Confiança em `learn()` |
| MON-1 | P1 | Nenhuma | U11; `detect_degradation` correto |
| MON-2 | P1 | B5, I14, U11, DH-F4.5 (limiares do monitor) | Degradação com IC |
| MORTO | P2 | Nenhuma; DH só se o Atlas quiser manter `data/stooq.py` como referência histórica | Nada |
| DUP | P2 | B5, SEL-PF primeiro (unificação do PF é o caso urgente) | Manutenibilidade; ver §10.1 nº 4 (fusão trend_rsi/breakout excluída) |
| GOD | P2 | B5, SEL-PF, SEL-MIX primeiro (não refatorar código que ainda vai mudar de regra) | Nada |
| DEP | P1 | Nenhuma (pin = fato do ambiente testado, não troca de major) | Reprodutibilidade |
| TEST-FRACO | P1 | B5, EVO-1/EVO-2 (o comportamento corrigido é o oráculo) | U01 (C15) |
| PERF | P1 | U12 (coordenar — C14) | U01; custo das rodadas forward |
| DOCS | P1 | B5 (estado correto dos 14 aprendizados só existe após a errata), D2/I7 (mesmo arquivo `PROVA_ANCORA_EXTERNA.md` — ver §10.1 nº 9) | Verdade documental do pacote de auditoria |
| UNUSED-IMPORTS | P2 | Nenhuma | Nada |
| NO-FROZENDICT | P2 | B5 (não mexer nos summaries que B5 reescreve antes de B5 estar pronto) | Nada |
| SLEEPS | P2 | Nenhuma; A3/A4 se o race exposto for no código de produção | Nada (risco flaky não provado) |

#### Upgrades (U01–U20)

| ID | Pri | Depende de | Pré-requisito de / alimenta |
|---|---|---|---|
| U01 | P1 | B5, EVO-1, EVO-2, PERF, TEST-FRACO (C15), U12 (C14); nenhuma DH | Ciclo contínuo |
| U02 | P1 | Nenhuma correção; nenhuma DH | U08, U18 |
| U03 | P1 | COST-1, DH-§8.6/DH-F4.6, DH-F4.5 (A6 ×1,5); U12 como mitigação do custo ×3 | A6 executável (C7) |
| U04 | P1 | B5, SEL-MIX, NMONTHS; DH-F4.5 se o IC virar critério futuro | SEL-MIX (C12), EVO-2, U08, U10 |
| U05 | P1 | Q1, Q2, GAPS, PROV, T1, F4-BASE; DH: limiar e destino das revisões (relaciona-se com DH-F4.11, V9) | Detecção de qualidade |
| U06 | P1 | A4 (efeito mínimo 0,2%/trade, DH-F4.5); nenhuma outra correção | SAMP-1 (distinguir "sem evidência" de "sem poder") |
| U07 | P1 | B5, DOCS; nenhuma DH | Visão de estado do sistema; exibe U20 e U08 |
| U08 | P1 | B5, SEL-MIX, SAMP-1, U02, U04, U19; nenhuma DH | Núcleo competitivo (refutação) |
| U09 | P1 | D2/I7, D6, M4, M6/D8, T1, F4-BASE; nenhuma DH | Relatórios gerados a partir dos valores |
| U10 | P2 | SEL-MIX, U04 (desenho estatístico só); DH: pré-registro do estudo + qualquer mudança para ctx-v2 | Nada nesta rodada |
| U11 | P1 | I14, MON-1, MON-2, PERF, U07; DH-F4.5 (limiares do monitor — sem ela, valores de §4.6.2 entram como provisórios) | Monitoramento forward |
| U12 | P1 | IDX (medir junto), PERF, N1/N2 (hash da chave de cache = mesma normalização canônica); nenhuma DH | U01, U03 (C14) |
| U13 | P1 | D2/I7, M4, M10, F4-BASE, VERIF-OK; DH: mecanismo de âncora (OpenTimestamps, gist ou outro) | Verificação periódica |
| U14 | P2 | Nenhuma; nenhuma DH | U08 (contexto) |
| U15 | P2 | FAM-1 (regra de família), U17; DH: cada ativo novo (+ DH-F4.1 por experimento) | Expansão futura do universo |
| U16 | P2 | U10 (método de pré-registro/correção compartilhado); DH: pré-registro | Fecha a questão do horário (incl. janela 11h–17h) |
| U17 | P0 | FAM-1, A7-1, DH-§8.4/DH-F4.5 (alfa 0,01/0,04 + tabela nova) | FAM-1 (C3); U15 |
| U18 | P1 | SEL-PF, SEL-MIX, U02; nenhuma DH | A11/R3 (contexto de drawdown por regime) |
| U19 | P2 | Nenhuma; nenhuma DH | U08 (contexto) |
| U20 | P2 | DOCS, B5 (primeiro modo catalogado); nenhuma DH | Detecção de recorrência de erros |

### 5.4 Caminho crítico

**Em uma frase:** a decisão humana DH-§8.4 (alfa e N do R1) destrava FAM-1/U17, que destrava SEL-1 (via WF-1) e SEL-2, que destravam U04/SEL-MIX, que destravam EVO-2, que destrava U08 — oito elos em série, nenhum paralelizável, e é essa cadeia que determina a duração mínima da rodada.

```
DH-§8.4 (alfa 0,01/0,04 + N do R1)
   │
   ▼
FAM-1 ──► U17 (livro-razão) ──► SEL-1 (via WF-1, DH-§8.5) ──► SEL-2 (DH-F4.3, DH-F4.5)
   │                                                              │
   │                                                              ▼
   │                                                           U04 (IC por célula)
   │                                                              │
   │                                                              ▼
   │                                                         SEL-MIX ──► EVO-2
   │                                                              │        │
   └──────────────────────────── B5 (fase A) ────────────────────┘        ▼
                                                                        U08
```

**Por que esta é a mais longa (e não a do B5):** a cadeia do B5 (B5 → EVO-1 → EVO-2 → U08)
tem 4 elos; a cadeia de dados (H1 → T1 → Q1/Q2 → U05) tem 4 elos; a cadeia estatística
acima tem 8 elos porque FAM-1 e A7-1 dependem um do outro (o círculo só se rompe pela
decisão humana DH-§8.4 — ver §10.1 nº 7) e porque SEL-MIX só se completa com U04, que por
sua vez só se completa com SEL-2/B5. Qualquer atraso em DH-§8.4 atrasa toda a cadeia;
nenhum elo pode ser antecipado sem violar a dependência (em especial, não se pode
"adiantar" SEL-2 com a família errada nem SEL-MIX sem o IC por célula).

**Paralelismo seguro (cadeias independentes que podem andar juntas):**

| Fila | Itens | Por que é seguro |
|---|---|---|
| F1 — integridade core | N1, N2, VERIF-OK, CLEAR-RO, SET-FREEZE | Só tocam `core/memory.py` e `core/contracts.py`; não leem aprendizados nem significâncias |
| F2 — pacote B5 | B5, I15, PF-None, I13, B5b, M13 (teste b) | Só tocam `learning/engine.py`, `learning/adapters.py`, `strategies/bootstrap.py`; a errata é escrita append-only e não depende de N1/N2 (statements são texto, sem `-0.0`) |
| F3 — documentação | M4, M10, M6/D8, D6, NMONTHS, R1-DOC, G-LUFFY (doc), GITIGNORE | Só texto/manifesto; sem código. F3 pode andar em paralelo com F1 e F2 desde o dia 1 |
| F4 — base Fase 4 | F4-BASE (diretórios, scripts, `.gitignore`, `segment="forward"`) | Criação de base, sem tocar em código existente — mas só após DH-§8.1 (C9) |
| F5 — descritivos | U02, U14, U19, U06 | Só leitura das avaliações existentes; nenhum critério muda. Podem andar após B5 (U06 precisa só de A4 decidido para o parâmetro; se A4 mudar, o cálculo muda junto, sem reescrita) |

**Regra de paralelismo:** filas diferentes podem andar juntas; dentro de uma fila, a ordem
é a da cadeia. Duas filas nunca editam o mesmo arquivo no mesmo commit (o ponto de
fusão é a revisão da Debi antes de integrar, por responsabilidade da coordenação).

---

## 6. Ordem segura de implementação em fases

**Princípio geral (vale para todas as fases):** cada fase é um commit ou uma série de
commits pequenos e verificáveis; nenhuma fase começa sem o gate de entrada passar;
nenhuma fase é declarada concluída com teste falhando. **Rollback concreto por fase:**
`git revert` dos commits da fase, em ordem reversa, seguido de suíte completa e
`verify_integrity()` em cópia do banco — nunca `git reset --hard` sobre trabalho
publicado e nunca edição de registros append-only. Registros que uma fase já escreveu
no banco real (ex.: as 14 erratas) **não são apagados pelo revert de código**: o
rollback de dados é sempre um novo registro append-only de correção/revogação citando
o registro anterior, mais um novo checkpoint. Se uma fase falhar no gate de saída,
ela não é "remendada por cima": reverte-se, corrige-se, repetem-se os testes afetados
e executa-se novamente a suíte completa. Nada de "big bang": nenhuma fase mistura
correção de integridade com mudança de critério estatístico no mesmo commit.

**Reordenações em relação à sugestão da tarefa (justificadas — detalhe na §6):**
- **(R1)** I13, I15 e PF-None saem da fase C para a fase A: são a mesma reescrita de
  `learning/adapters.py` / `learning/engine.py` que B5 (rascunhos 01 §1.12–1.14 e 03 §1).
  Na fase C fica apenas a verificação de que os testes deles passam após B5.
- **(R2)** M4, M10, M6/D8 e NMONTHS (P2, só documentação) são puxados para a fase A:
  são pré-requisitos de D2/I7, D6 e I13 (C18, C19) e têm risco zero.
- **(R3)** G1 é dividido: o inventário de chamadores legítimos entra na fase A e a
  imposição do `require()` passa para o portão de entrada da fase B — caso contrário
  as reexecuções da fase B gravariam experimentos sem aprovação, repetindo o defeito
  que G1 corrige (C17).
- **(R4)** U04 é puxado da fase E para a fase C, antes de SEL-MIX (C12): SEL-MIX sem
  U04 fica com o campo mas sem o cálculo.
- **(R5)** PERF + U12 e os 8 testes do ciclo (TEST-FRACO) entram como primeiro item
  da fase D ("base de execução"): U01 (fase E) depende deles, e U03 (fase B) roda sem
  cache com o custo registrado — aceitável, porque o custo é medido, não escondido.
- **(R6)** U20 sai da fase E para a fase F, após DOCS, do qual depende.
- **(R7)** A fase B é ordenada internamente como: decisão DH-§8.4 → FAM-1/U17 →
  WF-1 → SEL-1 → PF-3/PF-inf → COST-1/U03 → SEL-2 → BIN-1. A7-1 não é "um item no
  meio": a decisão sai antes da fase e a implementação do piso (N) é o primeiro
  commit da fase, porque FAM-1 precisa do `m` máximo suportado por marco.
  (Ordem P-27/D-X21, Wave 3/4: COST-1/A6 antes de SEL-2 — nenhuma
  aprovação pode depender de custos antes de a sensibilidade existir.)

### Fase A — Fundações / integridade

**O que entra:** N1, N2 (mesmo commit, testes separados), VERIF-OK (reproduzir primeiro;
se não reproduzir, fechar como "não reproduzido" com o teste como prova — §10.1 nº 6),
CLEAR-RO, SET-FREEZE, B5 completo (erros tipados, `bootstrap_eval_detailed`, `_verdict`,
`_global_confidence`, I13, I15, PF-None, B5b, teste de determinismo M13 como teste (b)
do pacote B5), as 14 erratas append-only + `AnalysisReport` consolidado, G-LUFFY
(substituição documental do gate; Atlas como auditor), F4-BASE (diretórios, `docs/
CONVENCOES_CONTAGEM.md`, `docs/FREEZE_FORWARD_v1.json` gerado por script,
`scripts/montar_pacote.py`, `scripts/verificar_pacote.py`,
`scripts/verificar_preparacao_fase4.py`, exceção `!storage/forward/` no `.gitignore`),
D2/I7 (atestação regenerada), D6, M4, M10, M6/D8, NMONTHS (docstring), GITIGNORE
(`*.sqlite`, `*.log`; `evidencias/` **não** ignorado), inventário G1 (enumeração dos
chamadores legítimos de `run_experiment`/`learn()`), BORDA — metade de truncamento
(teste com `montar_pacote.py` já existente).

**O que fica de fora:** qualquer mudança de critério estatístico (FAM-1, SEL-1, SEL-2,
A7-1, COST-1); qualquer toque em scripts de carga ou testes de regressão com holdout
(H1 — fase D); qualquer experimento novo ou reexecução que grave no banco real.

**Gate de entrada:** DH-§8.1 (substituir o gate do Luffy) decidida e registrada;
DH-F4.1 (autorização da Fase 4/4.1) decidida; DH-§8.2/DH-F4.12 (texto canônico das
14 erratas) pré-aprovado antes da execução do script one-shot (a correção de código
do B5 pode andar sem ele; a errata, não); DH-F4.7, DH-F4.8, DH-F4.13 decididas
(congelamentos, git, vocabulário `forward`); `git status` limpo; HEAD `4471584`.

**Gate de saída (testes + critérios objetivos):** suíte completa passa (o piso passa a
ser o número vigente após as correções, registrado no relatório — nunca afirmado de
memória; os 2 testes que leem o holdout **não** são executados); os 9 testes de
regressão da Fase 4 §4.1.3 passam; `test_append_minus_zero_preserves_chain` e
`test_canonical_value_timedelta64` passam (e falham sem a correção — teste vermelho
antes, verde depois); `verify_integrity()` = `ok` em cópia do banco antes e depois,
mesma contagem (21.923 linhas / 15 tabelas); as 14 erratas existem
(`SELECT COUNT(*) FROM learnings WHERE statement LIKE '%errata B5%'` = 14, com o
marcador canônico que for definido) e os 14 aprendizados originais estão intactos;
`python scripts/verificar_ancora.py` com exit 0 e hashes conferindo com os 4
checkpoints; `grep -c "veredito do Luffy"` = 0 nas seções com função de gate;
`python scripts/verificar_preparacao_fase4.py` (G4.1) com exit 0; pacote truncado em
30% mantém resumo legível (BORDA).

**Rollback:** `git revert` dos commits da fase em ordem reversa + suíte completa +
`verify_integrity()` em cópia. As 14 erratas, se já executadas no banco real, **não**
são revertidas por `git revert`: o rollback de dados é um novo registro append-only
por errata (revogação da errata, citando-a) + novo checkpoint, nunca UPDATE/DELETE.
A normalização N1/N2 é reversível sem quebrar a cadeia: registros escritos com o
valor normalizado (`0.0`) continuam verificáveis pelo código antigo, porque o código
antigo canoniza `0.0` como `0.0`.

### Fase B — Núcleo estatístico

**O que entra (nesta ordem):** implementação do piso A7-1 (N do R1 conforme DH-§8.4);
FAM-1 + U17 (livro-razão, tabela nova append-only com o rigor da Fase 2);
WF-1 (aritmética por mercado + perda metodológica dos blocos declarada em doc);
SEL-1 (reparo escolhido em DH-§8.5); PF-3 + PF-inf (semântica única de PF);
COST-1 + U03 (sensibilidade a custos); SEL-2 (novo `check_criteria_forward`, R1–R4);
BIN-1 (quarentena: rótulo "métrica complementar — nunca critério de aprovação" +
guarda de leitura; o gap do nulo permanece aberto); M13 já fechado na fase A
(verificação apenas); BORDA — metade de fronteira (testes com dados sintéticos).
(Ordem P-27/D-X21, Wave 3/4: COST-1/A6 antes de SEL-2.)

**O que fica de fora:** qualquer afirmação por regime (fase C); qualquer reexecução
que grave experimento sem aprovação vinculada (a imposição G1 é gate de entrada
desta fase); qualquer uso decisório do binomial; qualquer mudança de limiar fora do
que DH-§8.4/DH-§8.5/DH-F4.5 autorizaram.

**Gate de entrada:** DH-§8.4 decidida (opção (a), (b), (c) ou (a)+(b) — antes de
observar resultados); DH-§8.5 decidida (reparo (a)–(d); se (b), a fração mínima);
DH-F4.3 decidida (C6: mapeamento via `evidence_summary` ou ampliação do enum);
DH-F4.5 decidida (critérios do seletor forward, incluindo o multiplicador A6
×1,5 — P-27/D-X21, Wave 3/4: sem ela, SEL-2 não tem os limiares que aplica);
DH-§8.6/DH-F4.6 decidida (`forward_costs_v1` + proventos — sem ela, COST-1/U03 não
têm o que sensibilizar); imposição G1 ativa (C17); fase A com gate de saída passado.

**Gate de saída:** `tests/test_learning_family.py` (3 testes novos: `family_m` único
por janela, recorrigição com revogação append-only, p bruto nunca decisório) passam;
`test_piso_r1_permite_a7_m14` passa (menor p corrigido alcançável para m=14 < 0,01
no marco 12m e < 0,04 no marco 24m, conforme a opção decidida); SEL-1:
`test_wf_criterio_satisfazivel_segmento_4y` (14/14 passa) e falha fechada sem janelas
passam; SEL-2: os 4 testes de reprovação por critério + inconclusivo em dúvida +
mapeamento sem mudar C6 passam; PF-3: `test_pf_sem_perdas_unico` e
`test_pf_sem_trades_none_em_todas` passam; COST-1: `test_sensibilidade_custos_a6`
passa e o experimento base mantém o mesmo `experiment_id`; BIN-1:
`test_binomial_nunca_decisorio` e `test_binomial_rotulado_complementar` passam;
reaplicação às 15 avaliações em cópia do banco lista as mudanças de veredito por
critério (lista registrada; nenhuma linha gravada é editada); suíte completa passa;
`verify_integrity()` = `ok` em cópia.

**Rollback:** `git revert` dos commits da fase em ordem reversa. Atenção: a tabela
nova do livro-razão (U17), se já tiver linhas, não é apagada — o revert do código
deixa a tabela órfã e íntegra (tabela nova não quebra hashes de linhas existentes);
a reversão completa exige um registro append-only declarando o abandono da tabela
e um novo checkpoint. Significâncias revogadas pela recorrigição **não** voltam por
revert: a volta é uma nova revogação-reversa append-only, registrada como tal.

### Fase C — Consistência do ciclo de aprendizado

**O que entra (nesta ordem):** EVO-1 (filtro por evidência positiva, mesmo predicado
do motor); U04 (IC de PF + bootstrap por célula de regime — puxado da fase E, R4);
SEL-MIX (IC próprio por célula; campo marcado "sem IC próprio" onde a célula não
tem ≥ 12 meses); SEL-PF (unificação com a definição canônica de PF-3); M11 (motivos
distintos do critério 1); M12 (guarda explícita antes do sort em `recommend`);
SAMP-1 (mínimo global em `learn()` — para afirmação, A1 = 30; o piso de existência
do registro segue a decisão pendente da §10.2 A1); I14 (seção de bootstrap no
relatório, lendo `evaluations` direto, sem mudar o contrato); MON-1; MON-2
(verificação de I13, I15, PF-None: os testes passam após B5, sem reimplementação);
EVO-2 por último (depende de EVO-1, SEL-MIX/U04 e SAMP-1).

**O que fica de fora:** qualquer mudança de ctx-v1; qualquer ativação automática de
estratégia; qualquer rodada de evolução no banco real antes de EVO-1/EVO-2 passarem;
qualquer mudança no contrato `PerformanceSnapshot` (I14 usa a solução sem contrato).

**Gate de entrada:** fase B com gate de saída passado; DH-F4.5 (critérios do seletor
forward, incluindo A11) decidida — sem ela, U11/MON-2 entram com limiares
provisórios e o relatório do monitor marca-os como tal.

**Gate de saída:** `test_evolucao_recusa_sem_evidencia` passa; rodada de
`propose_from_learnings` em cópia temporária do banco gera 0 propostas a partir dos
6 aprendizados `media` "sem evidência" e 0 propostas no total sobre os 28
aprendizados após B5+EVO-1+EVO-2; `test_pf_regime_seletor_igual_motor` passa
(consolidação 1,12, tendência 2,07 — o PF do seletor deixa de passar o corte 1,2
onde o do motor não passa); `test_linha_regime_tem_ic_proprio` passa; critério 1
com motivos distintos passa; `test_recommend_ordena_com_ci_low_none` passa;
`test_learn_sem_minimo_global` passa; `test_relatorio_monitoramento_explica_bootstrap_null`
passa (`grep -ci bootstrap` > 0 no relatório gerado); `test_snapshot_sem_avaliacao_drawdown_none`
e `test_degradacao_com_ic` passam; suíte completa passa; `verify_integrity()` = `ok`.

**Rollback:** `git revert` dos commits da fase em ordem reversa. EVO-1/EVO-2 e
SEL-MIX/SEL-PF são filtros e cálculos: o revert restaura o comportamento anterior
sem tocar em registros (nenhuma proposta gerada nesta fase vai ao banco real antes
do gate de saída; propostas geradas em cópia temporária são descartadas com a cópia).

### Fase D — Dados, governança e base de execução

**O que entra (nesta ordem):** D0 — base de execução: PERF (correção do gargalo
medido em `record_contexts`) + U12 (cache por hash + reexecução incremental,
implementados juntos — C14) e os 8 testes mínimos do ciclo de TEST-FRACO (C15);
H1 (implementação conforme DH-§8.3 — opções A/B + destino dos testes de regressão);
T1 (persistência de `data_manifest_ref`); Q1 (sinalização de volume zero no
manifesto; o bloqueio total depende da decisão de destino — §10.2 A7);
Q2 (registro de troca de timeframe); GAPS (lista completa de gaps + cobertura
declarada pelo lab); PROV (marcação de proventos no manifesto + recusa de
comparação entre tratamentos); TOKEN-QS (header ou sanitização de logs, conforme
o que a Brapi aceitar); G1 — imposição já ativa desde a fase B (aqui: verificação
de que nenhum caminho de gravação ficou sem `require()`/`guard_*`).

**O que fica de fora:** qualquer leitura de `history_4y/` fora do caminho guardado
antes de DH-§8.3; qualquer mudança de fonte de dados (Yahoo primária → Brapi
fallback mantida); qualquer reexecução de EXP-1/EXP-2 no banco real sem aprovação
vinculada de escopo `experimento`.

**Gate de entrada:** DH-§8.3 decidida (H1); DH-§8.6/DH-F4.6 decidida (proventos —
sem ela, PROV marca "tratamento desconhecido", nunca assume ajustado); fase C com
gate de saída passado.

**Gate de saída:** medição PERF repetida 3× no cenário do diagnóstico (cópia
`/tmp`, 19.750 contextos sintéticos BTC 1h): reexecução com 0 novos ≤ 2,0 s e dedup
≤ 0,5 s, com conjunto dedupado idêntico ao de antes (0 duplicatas, 0 perdas);
`grep -c "def test" tests/test_learning_simulation.py` ≥ 8 e os 8 testes do ciclo
passam; `test_load_4y_sem_sessao_recusado` passa e
`grep -rn "period=\"4y\"\|history_4y" scripts/ tests/ strategies/` lista zero
ocorrências fora do caminho guardado; `test_experiment_persiste_data_manifest_ref`
passa; `test_volume_zero_sinalizado_no_manifesto` passa (10 candles listados);
`test_fallback_registra_troca_de_timeframe` passa; `test_gaps_completos_no_manifesto`
passa; `test_proventos_marcado_no_manifesto` passa; `test_token_nunca_em_log_ou_url_registrada`
passa; `grep -rn "require(\|guard_" learning/lab.py learning/engine.py` ≥ 1 chamada
em cada caminho de gravação; suíte completa passa; `verify_integrity()` = `ok`.

**Rollback:** `git revert` dos commits da fase em ordem reversa. PERF/U12: o revert
restaura o caminho sem cache — o custo volta a ser o medido (8,3 s), sem perda de
dados, porque a chave de cache é derivada por hash e nenhum resultado persistido
depende do cache. H1: o revert reabre o caminho de carga — por isso o revert de H1
só é feito junto com um registro append-only declarando a reabertura temporária e
o motivo; nunca silenciosamente.

### Fase E — Upgrades U01–U20 na ordem de dependência

**Ordem interna (não alfabética — é a ordem das dependências):**
1. **U02** (sem dependências; alimenta U08 e U18) + **U06** (só precisa de A4 decidido;
   se A4 mudar, o cálculo muda junto) + **U14** + **U19** (descritivos, só leitura —
   podem andar em paralelo entre si, fila F5).
2. **U03 já feito na fase B** (verificação apenas: contagem de avaliações cujo
   veredito depende do cenário de custos).
3. **U09** (depende de D2/I7, D6, M4, M6/D8, T1, F4-BASE — todos fechados) e **U13**
   (depende de D2/I7, M4, M10, F4-BASE, VERIF-OK + DH do mecanismo de âncora).
4. **U05** (depende de Q1, Q2, GAPS, PROV, T1, F4-BASE + DH de limiar/destino das
   revisões, relacionada a DH-F4.11).
5. **U18** (depende de SEL-PF, SEL-MIX, U02) e **U07** (depende de B5 e DOCS-parcial:
   o placar usa os dados corrigidos; a substituição da prosa à mão completa-se na
   fase F — ver §10.1 nº 16).
6. **U15** (protocolo; depende de FAM-1/U17 — o protocolo sem o livro-razão é só
   texto, e isso é declarado no próprio documento) e **U10** (só o desenho
   estatístico; depende de SEL-MIX/U04 + DH de pré-registro; a implementação do
   script e a coleta ficam fora desta rodada).
7. **U01** (por último entre os de alto impacto: depende de B5, EVO-1/EVO-2, PERF,
   TEST-FRACO e U12 — todos fechados) e **U11** (depende de I14, MON-1, MON-2, PERF,
   U07; limiares provisórios se DH-F4.5 não saiu).
8. **U08** (por último: depende de B5, SEL-MIX, SAMP-1, U02, U04, U19; os testes
   que dependem de U04-IC-de-PF ficam registrados como adiados, não inventados).
9. **U16** (estudo descritivo; depende do método de U10 + DH de pré-registro).

**O que fica de fora:** U20 (fase F, após DOCS — R6); qualquer mudança para ctx-v2
(só com decisão humana e poder preditivo fora da amostra — U10); qualquer uso
decisório de U02/U06/U14/U19 (são descritivos/contexto, nunca critério); qualquer
expansão de universo (U15 é só o protocolo; cada ativo novo precisa da sua decisão).

**Gate de entrada:** fases B, C e D com gates de saída passados; DH de limiar/destino
de U05 decidida; DH do mecanismo de âncora (U13) decidida; pré-registros de U10 e
U16 aprovados antes de rodar os estudos (nunca depois de observar resultados).

**Gate de saída (por upgrade, benefício mensurável):** U01: 3 rodadas seguidas sobre
os mesmos dados em banco temporário → 2ª e 3ª com 0 experimentos novos, com log do
que foi pulado; U02: nº de avaliações com top-3 ≥ 30% do P&L medido nas 15;
U05: contagem de revisões/divergências/volume-zero por coleta publicada (piso
conhecido: 10 candles de volume zero no BTC 1h); U06: nº de combinações
reclassificadas para "sem poder" + n necessário para poder 80%; U07: "quantas
hipóteses vivas e por quê" respondida em < 1 s e erros conhecidos com correção
vinculada; U08: nº de favoritas com ≥ 1 teste de refutação falhando, registrado
como `AnalysisReport` (nunca muda estado); U09: citações órfãs por relatório = 0
(gerador falha se uma citação não resolver); U11: degradação injetada detectada na
1ª janela com o motivo correto; U13: 100% dos checkpoints publicados com atestação
válida; U14/U19/U18: tabelas geradas e declaradas como contexto, não critério;
U15: documento com a regra de aumento de `m`; U10/U16: estudos pré-registrados
rodados só no desenvolvimento, com IC; suíte completa passa.

**Rollback:** por upgrade, `git revert` dos seus commits. Upgrades descritivos
(U02, U06, U14, U19, U18) revertem sem efeito em registros. U01/U11/U13 revertem
para o comportamento manual anterior; logs e manifestos gerados permanecem como
artefatos versionados (não são apagados — são história de execução).

### Fase F — Documentação, testes fracos, desempenho e higiene

**O que entra:** DOCS (`docs/RELATORIO_FASE3.md`, `docs/RESUMO_TECNICO.md` —
cada número conferido contra banco/código no momento da escrita, ou marcado "sem
critério objetivo", nunca dado como resolvido); DEP (pin + lock, instalação limpa
testada na VM); IDX (medido com U12 — se o índice não for o gargalo, registra-se
o tempo medido e arquiva-se, não se corrige por palpite); U20 (memória de erros
recorrentes, com o B5 como primeiro modo catalogado); MORTO (remoção de código
morto — `trend_rsi.py` vs `trend_rsi_breakout.py` **não** se fundem, §10.1 nº 4);
DUP (unificação das duplicações restantes, com testes de equivalência por call
site); GOD (refatoração por função, com equivalência até a 4ª casa decimal);
UNUSED-IMPORTS (linter F401 = 0); NO-FROZENDICT (após B5); SLEEPS (sincronização
por evento; se um race real aparecer, ele é registrado como problema novo, não
escondido com sleep); FLOCK, ABS-PATH, ONE-SHOT (arquivamento com guarda +
`README.md`, sem prejulgar H1).

**O que fica de fora:** qualquer mudança de regra, parâmetro ou critério (esta fase
é a única que não pode mudar comportamento decisório — GOD e DUP provam equivalência
antes/depois); qualquer reescrita de aprendizado, avaliação ou relatório gravado.

**Gate de entrada:** fases A–E com gates de saída passados.

**Gate de saída:** checklist de DOCS por script + leitura passa (nenhum "Fase 3 não
iniciada", nenhuma "aguardando auditoria final (Debi)" sem a ressalva do §6);
instalação limpa (`pip install -r requirements.txt`) instala exatamente as versões
pinadas e a suíte passa nesse ambiente; `verify_integrity()` em banco sintético de
200 mil linhas completa em menos de 7 s (ou o benchmark declara o tempo medido);
`grep -rn "stooq\|fetch_price\|empty_df\|list_stored"` = 0 (exceto teste removido
junto); `_fmt`/`verdict`/`_now()` definidos em 1 lugar cada; nenhuma função-alvo
acima de 80 linhas (GOD) com reexecução de EXP-1/EXP-2 devolvendo os mesmos
`experiment_id`s e métricas até a 4ª casa; `ruff check --select F401` = 0;
`grep -rn "time.sleep"` = 0 nos dois arquivos de teste concorrente + 20 execuções
seguidas sem flaky; scripts one-shot recusam execução sem flag explícita;
suíte completa passa; `verify_integrity()` = `ok`.

**Rollback:** `git revert` por item. DOCS e higiene revertem limpamente. DEP: o
revert do pin restaura os pisos — e exige nova instalação limpa + suíte completa
como prova de que nada quebrou. GOD/DUP: qualquer divergência de equivalência
detectada após o merge reverte o item inteiro, não se "ajusta" o teste.

---

## 7. Contagem consolidada de prioridades

### 7.1 Totais — problemas (63)

| Prioridade | Rascunho 01 (estatística) | Rascunho 02 (integridade) | Rascunho 03 (ciclo) | **Total** |
|---|---|---|---|---|
| **P0** | 4 (FAM-1, A7-1, SEL-1, SEL-2) | 5 (N1, H1, G-LUFFY, F4-BASE, G1) | 5 (B5, B5b, EVO-1, I15, PF-None) | **14** |
| **P1** | 8 (BIN-1, COST-1, WF-1, M13, BORDA, PF-3, PF-inf, I13) | 12 (D2/I7, D6, T1, N2, Q1, Q2, CLEAR-RO, VERIF-OK, GITIGNORE, GAPS, PROV, TOKEN-QS) | 13 (EVO-2, SEL-PF, SEL-MIX, M12, M11, I14, SAMP-1, MON-1, MON-2, DEP, TEST-FRACO, PERF, DOCS) | **33** |
| **P2** | 2 (NMONTHS, R1-DOC) | 8 (IDX, M6/D8, M4, M10, FLOCK, ABS-PATH, ONE-SHOT, SET-FREEZE) | 6 (MORTO, DUP, GOD, UNUSED-IMPORTS, NO-FROZENDICT, SLEEPS) | **16** |
| **Total** | 14 | 25 | 24 | **63** |

Conferência: 14 + 33 + 16 = 63. Severidades do diagnóstico (para referência, não
soma de prioridades): 11 bloqueadores, 31 importantes, 21 menores.

### 7.2 Totais — upgrades (20)

| Prioridade | Upgrades | **Total** |
|---|---|---|
| **P0** | U17 | **1** |
| **P1** | U01, U02, U03, U04, U05, U06, U07, U08, U09, U11, U12, U13, U18 | **13** |
| **P2** | U10, U14, U15, U16, U19, U20 | **6** |
| **Total** | | **20** |

### 7.3 Conflitos de prioridade entre os três rascunhos — resultado

**Não há nenhum conflito direto de prioridade entre os rascunhos:** nenhum problema
recebeu P0/P1/P2 diferente em dois rascunhos. Os itens que aparecem em mais de um
rascunho (I13, NMONTHS, U04, SEL-MIX, B5, D2/I7) recebem prioridade num só deles;
nos demais aparecem apenas como dependência ou interface, sem prioridade atribuída.
Três casos de **prioridade acima da severidade** foram verificados e **mantidos**,
porque são justificados nos próprios rascunhos (não são conflitos — registro aqui
para que não sejam "corrigidos" por engano):

| Item | Severidade | Prioridade | Justificativa da prioridade (do rascunho) |
|---|---|---|---|
| G1 | importante | P0 | A governança de experimentos é declarada, não imposta; sem ela, nenhum registro novo de experimento é confiável (02 §2) |
| I15 | importante | P0 | Faz parte do pacote de correção B5 (Fase 4 §4.1.3 item 5); `media` sem evidência é o que alimenta EVO-1 (03 §1) |
| PF-None | importante | P0 | É um ramo do `_verdict` corrigido em B5; sem corrigir, vantagem pode ser afirmada sem nenhuma perda observada e sem IC (03 §1) |
| PF-inf | menor | P1 | Severidade menor, mas afeta diretamente uma aprovação: `inf` (sem perdas) passa o corte 1,2 sem distinção (01 §1.13) |

**Ambiguidades de prioridade resolvidas neste plano (não deixadas para decisão humana):**
- **M13 (P1) vs. teste (b) do B5:** não são dois trabalhos — é um só teste, de
  propriedade do pacote B5 (fase A). M13 fecha quando o teste (b) passa (C20).
- **FAM-1/A7-1 (ambos P0, dependência circular):** a prioridade é a mesma; o que se
  ordena é a decisão humana antes da implementação (§10.1 nº 7).
- **G1 (P0) na fase D da sugestão vs. reexecuções das fases B/C:** resolvido pela
  divisão do item (R3) — a prioridade P0 é respeitada pela imposição no portão de
  entrada da fase B, não pelo adiamento para a fase D.

---

## 8. Decisões humanas consolidadas, ordenadas por "trava o quê"

Ordem: (0) trava tudo → (1) trava a fase A → (2) trava a fase B → (3) trava a fase C
→ (4) trava a fase D → (5) trava a fase E → (6) trava só o próprio item ou uso futuro.
`Fase` = a fase do plano em que a decisão precisa estar tomada. Nenhuma decisão foi
tomada neste plano.

### 8.0 — Trava tudo

| # | Decisão | O que trava | Opções (quando houver) | Fase |
|---|---|---|---|---|
| DH-0.1 | **DH-§8.1 / DH-F4.2** — Substituir o gate morto do Luffy: quem autoriza os experimentos da Fase 4 agora (Atlas como auditor + Kaua?) e o que fazer com o veredito NÃO VERIFICADO da Fase 3 | Toda a Fase 4; F4-BASE; experimentos 4.2+ | Atlas como auditor (proposta do diagnóstico §1, com nova revisão do Atlas antes de declarar a Fase 3 concluída) ou outra forma a definir | A (entrada) |
| DH-0.2 | **DH-F4.1** — Autorizar o início da Fase 4 (escopo `fase`, `phase_id="Fase 4"`) e cada experimento (escopo `experimento`) | Qualquer implementação da Fase 4; a correção B5 (4.1) pode começar antes só com autorização explícita | Autorizar / não autorizar | A (entrada) |

### 8.1 — Trava a fase A

| # | Decisão | O que trava | Opções | Fase |
|---|---|---|---|---|
| DH-A.1 | **DH-§8.2 / DH-F4.12** — Pré-aprovar o texto canônico das 14 erratas B5 | A execução do script one-shot das erratas (a correção de código do B5 pode andar sem ele) | Texto a escrever e aprovar; sem ele, a errata não executa | A |
| DH-A.2 | **DH-F4.7** — Aprovar os 7 instantes de congelamento por série (§4.2.1.2) | `docs/FREEZE_FORWARD_v1.json` e F4-BASE | Os 7 instantes dos manifestos de `storage/history_4y/` (campo `period_end`) | A |
| DH-A.3 | **DH-F4.8** — Confirmar a exceção `!storage/forward/` no `.gitignore` e a retenção dos lotes | F4-BASE; versionamento dos dados forward | Confirmar / outra retenção | A |
| DH-A.4 | **DH-F4.13** — Confirmar a emenda aditiva do vocabulário `forward` | F4-BASE (`segment="forward"` em `lab.py` + `contracts.py`) | Confirmar a abordagem aditiva | A |
| DH-A.5 | **DH-F4.4** — Holdout no pacote de auditoria: sim ou não | `montar_pacote.py` (padrão do desenho: não; hashes + relatório de execução) | Não (padrão) / sim | A |
| DH-A.6 | **DH-F4.9** — Hospedagem do agendador de coleta | Coleta forward (Fase 4 §10.4); sem ela, o patamar 0 nunca é atingido | Cron nesta VM (precisa permanecer ligada) ou outro host; quem é alertado quando a coleta falha | A (decidir; implementação na Fase 4) |
| DH-A.7 | **G1 — isenções** — Enumerar chamadores legítimos de `run_experiment`/`learn()` e eventuais isenções ao `require()` | A imposição de G1 (portão de entrada da fase B) | Isentar algum caminho (registrado) ou impor sem exceção | A (inventário) |

### 8.2 — Trava a fase B (núcleo estatístico e congelamento de critérios)

| # | Decisão | O que trava | Opções | Fase |
|---|---|---|---|---|
| DH-B.1 | **DH-§8.4 / DH-F4.5 (alfa)** — A7 × piso do R1 | FAM-1, U17, SEL-2 e o congelamento de critérios (C5) | (a) aumentar N do R1 (ex.: 1.000 → 10.000); (b) mudar a repartição de alfa (ex.: 0,01/0,04 → 0,03/0,02); (c) mudar o A7; (a)+(b) combinadas. **Atenção:** (c) por relaxamento para "caber" no piso é enfraquecer critério para facilitar aprovação — proibido salvo critério igualmente rigoroso ou endurecimento compensatório, com decisão explícita | B (entrada) |
| DH-B.2 | **DH-§8.4 / DH-F4.5 (família)** — Confirmar alfa 0,01/0,04, autorizar a tabela nova do livro-razão e decidir se a V2 pertence à família global (m=15) ou a família separada (m=1) | FAM-1/U17; qualquer recorrigição | m=15 (família global real, per diagnóstico) ou m=1 (família separada) | B (entrada) |
| DH-B.3 | **DH-§8.5** — Reparo do WF `== 6` | SEL-1, SEL-2 e qualquer decisão forward que use WF (C6) | (a) `==` → `>=` (afrouxamento declarado: proporção mínima 67% → 29%); (b) `>=` + piso proporcional (fixar a fração); (c) janelas fixas (sempre 6); (d) blocos A8 como substituto (aceitar a perda metodológica de WF-1) | B (entrada) |
| DH-B.4 | **DH-F4.3** — Contrato C6: manter o mapeamento de `reprovar` via `evidence_summary` ou ampliar o enum de `action` | Forma do registro da reprovação (SEL-2) | Manter mapeamento (recomendado, sem mudar contrato) ou ampliar o enum (mudança de contrato + migração) | B (entrada) |
| DH-B.5 | **DH-F4.5 (critérios)** — Aprovar os limiares A1–A12/R1–R4, o tratamento de PF `inf` (PF-inf), o multiplicador A6 ×1,5 e o efeito mínimo A4 0,2%/trade | Congelamento de critérios; SEL-2, COST-1/U03, U06 | Aprovar os valores propostos ou alterá-los — antes do congelamento, nunca depois de observar resultados | B (antes do congelamento) |
| DH-B.6 | **DH-§8.6 / DH-F4.6** — Custos B3/FIIs e proventos | COST-1/U03 (C7), PROV (fase D) e `forward_costs_v1` | Confirmar emolumentos (~0,03%) e slippage 10 bps; proventos: ajustado como default ou eventos separados | B (entrada, para COST-1/U03) |
| DH-B.7 | **BIN-1 (gap aberto)** — Decidir se uma hipótese nula alternativa deve ser proposta (novo trabalho, pré-registrado) ou se o binomial permanece permanentemente como métrica complementar rotulada | Só o eventual uso decisório futuro do binomial; a quarentena (fase B) não depende dela | Propor nulo novo (exige pré-registro + validação no caso 60×+1%/40×−3%) ou manter complementar | B (a quarentena entra; a decisão do nulo pode ficar para depois) |

### 8.3 — Trava a fase C

| # | Decisão | O que trava | Opções | Fase |
|---|---|---|---|---|
| DH-C.1 | **SAMP-1** — Valor do mínimo global de existência do registro em `learn()` (abaixo do qual nem se grava aprendizado) | SAMP-1. A1 = 30 para afirmação já está fixado; o piso de existência é o ponto em aberto | A definir e registrar antes de implementar; não propor número sem pré-registro (ver §10.2 A1) | C |
| DH-C.2 | **I14** — Se o Atlas preferir campo novo no contrato `PerformanceSnapshot` em vez de ler `evaluations` direto | I14 (só se preferir mudar o contrato; a solução preferida evita) | Ler `evaluations` direto (recomendado, sem mudar contrato) ou campo novo (mudança de contrato + migração + aprovação explícita) | C |
| DH-C.3 | **U04** — Se o IC (de PF e por célula) vira critério futuro | Uso decisório do IC de PF/por célula; a implementação descritiva não depende dela | Descritivo (nesta rodada) ou critério (só com DH-F4.5) | C (para uso futuro) |
| DH-C.4 | **B5b** — Se o Atlas quiser que hipótese motora exija IC positivo para existir | Geração de hipóteses motoras (hoje: citar o IC, sem afirmar vantagem) | Exigir IC positivo ou só citar o IC | C |

### 8.4 — Trava a fase D

| # | Decisão | O que trava | Opções | Fase |
|---|---|---|---|---|
| DH-D.1 | **DH-§8.3** — H1: cargas passadas validadas retroativamente como fato consumado (opção A) ou `open_holdout` exigido em todo script que leia 4 anos, sem validação retroativa (opção B) — e o destino dos testes de regressão que leem `history_4y/` | Scripts de carga e testes de regressão (C4) | (A) fato consumado com registro append-only da exceção; (B) exigência sem validação retroativa (proveniência contestada até decisão posterior). Testes: (i) manter sob sessão com aprovação, (ii) reescrever com fixtures sintéticas, ou (iii) remover e substituir por hashes + relatório | D (entrada) |
| DH-D.2 | **Q1/U05** — Destino do volume zero | Q1 (bloqueio total) e U05 | Quarentena vs. rejeição vs. flag com bloqueio de SELL (a sinalização mínima no manifesto entra sem ela) | D |
| DH-D.3 | **PROV** — Tratamento de proventos (mesma decisão que DH-B.6; aqui como trava de implementação) | PROV; comparabilidade B3/FIIs | Ajustado como default ou eventos separados | D (entrada) |

### 8.5 — Trava a fase E (upgrades)

| # | Decisão | O que trava | Opções | Fase |
|---|---|---|---|---|
| DH-E.1 | **U05** — Limiar de divergência entre fontes que dispara alerta/quarentena e destino das revisões | U05 (relaciona-se com DH-F4.11, limiar V9) | Quarentena com decisão humana / rejeição / novo registro versionado | E |
| DH-E.2 | **DH-F4.11** — Limiar de alerta de salto de preço V9 | Validação forward V9; U05 (divergência) | ±30% (1h cripto) / ±25% (1d) propostos, ou outros valores | E |
| DH-E.3 | **U13** — Mecanismo de âncora externa | U13 (até lá, o nome correto é "espelho local" — M10) | OpenTimestamps, gist ou outro carimbo externo | E |
| DH-E.4 | **U10** — Pré-registro do estudo de regime (vol/volume) e, separadamente, qualquer mudança para ctx-v2 | U10 (só roda com pré-registro aprovado; só vira ctx-v2 com poder preditivo fora da amostra) | Pré-registro a aprovar antes de rodar | E |
| DH-E.5 | **U11** — Limiares do monitor v1 (§4.6.2) | U11 como aprovado (sem ela, os valores entram como provisórios e o relatório marca-os como tal) | Aprovar os valores de §4.6.2 ou alterá-los antes do congelamento (DH-F4.5) | E |
| DH-E.6 | **U15** — Cada ativo novo | Expansão do universo (o protocolo em si não precisa de decisão) | Ativo a ativo, com pré-registro | E (e depois) |
| DH-E.7 | **U16** — Pré-registro do estudo de sazonalidade/horário e eventos B3 | U16 (só roda com hipótese, baldes e correção pré-registrados) | Pré-registro a aprovar antes de rodar | E |
| DH-E.8 | **DH-F4.10** — Publicação descritiva antes do patamar 2 | Boletins mensais de paper trades (descritivos, rotulados sem validade estatística) ou silêncio total até ~dez/2027 | Publicar descritivo mensal ou silêncio | E (boletins; não trava código) |
| DH-E.9 | **DH-F4.14** — Envio ao auditor: anexação + confirmação ("já") do Kaua, com log de envio assinado | Entrega do pacote de auditoria | Anexação manual pelo Kaua + confirmação | E/F (entrega) |

### 8.6 — Trava só o próprio item ou uso futuro

| # | Decisão | O que trava | Fase |
|---|---|---|---|
| DH-F.1 | **DUP** — Fundir `trend_rsi.py` e `trend_rsi_breakout.py` | Só a fusão das duas estratégias registradas (exige nova versão na biblioteca); o resto de DUP anda sem ela | F |
| DH-F.2 | **U06** — Efeito mínimo (0,2%/trade, piso A4) | Só o parâmetro do cálculo de poder (é DH-F4.5/DH-B.5; se o Atlas mudar A4, o cálculo muda junto) | E |
| DH-F.3 | **MORTO** — Manter `data/stooq.py` como referência histórica | Só a remoção desse arquivo | F |
| DH-F.4 | **CLEAR-RO** — Confirmar que a liberação do somente-leitura segue só por decisão humana (Kaua/Atlas) | Só o desenho do registro da liberação | A |

---

## 9. O que fica FORA desta rodada

| Item rejeitado | Por que fica fora | Referência que o rejeitou |
|---|---|---|
| **Filtro ADX na entrada** | O diagnóstico de regime rejeitou por falta de poder preditivo; ADX na entrada não previu resultado. Só volta via U10 (estudo pré-registrado de vol/volume como descritores) e só vira ctx-v2 com decisão humana e poder preditivo fora da amostra | Diagnóstico §7 ("Rejeitado neste diagnóstico"); rascunho 01 §2.5 (U10) |
| **Reduzir `MIN_MONTHS` de 12** | Fabrica significância: com menos de 12 meses distintos de entrada não há IC, e sem IC não há aprovação (B5). Abaixo de 12 meses, qualquer "vantagem" é descritiva, não evidência | Diagnóstico §7; Fase 4 §8.1 A2 e §4.2.6 (patamares) |
| **Motor de sinais em streaming** | Complexidade e custo operacional sem benefício para granularidades 1h/1d; polling agendado basta e é auditável. A Fase 4 é reavaliação em lote sobre snapshots congelados, não motor ao vivo | Diagnóstico §7; Fase 4 §4.2.2.2 (alternativa rejeitada) e §2.1 (`forward/engine.py` = reavaliação em lote) |
| **Nível 3 (auto-modificação de estratégias / ativação automática)** | A evolução continua Nível 2 (só propõe); nenhuma mudança de regra, parâmetro ou ativação automática sem autorização humana vinculada de uso único. Auto-modificação violaria o pré-registro e o default `ficar_de_fora` | Diagnóstico §7; Fase 4 §1.3 princípios 9–10 e §4.7 (evolução Nível 2); arquitetura do núcleo (autonomia em 3 níveis, Nível 3 nunca autorizado nesta rodada) |
| **Dashboard web** | Fora do escopo da missão de atualização; o monitoramento da Fase 4 é painel mínimo JSON/texto (U11), não aplicação web. Nada nesta rodada cria versão, muda parâmetro ou ativa estratégia por interface | Diagnóstico §7 |
| **Trocar Bonferroni por O'Brien-Fleming / Pocock** | A correção de múltiplas tentativas fica em Bonferroni `p·2m` como decisiva (Holm secundário e reportado). Trocar o método de correção no meio da validação mudaria o que "significativo" significa sem justificativa e sem pré-registro | Diagnóstico §7; Fase 4 §4.5.3 (Bonferroni decisivo, Holm secundário); rascunho 01 §3.2 |

**Também fora desta rodada (não rejeitados, mas fora do escopo da atualização):**
novas estratégias; qualquer experimento forward 4.2+ (bloqueado até DH-0.1/DH-0.2);
abertura do holdout; dinheiro real, corretoras e `risk/` (não aprovado, não integrado,
não ativado — Fase 4 §1.4/§9.4); coleta forward contínua (Fase 4 §10.4, depende de
DH-A.6); qualquer afirmação de vantagem antes de ~dez/2027 (Fase 4 §1.2/§4.2.6).

---

## 10. Conflitos e ambiguidades entre os três rascunhos

### 10.1 Resolvidos neste plano

| # | Conflito / ambiguidade | Resolução |
|---|---|---|
| 1 | **I13 vs B5 — mesmo arquivo** (`learning/adapters.py`): I13 (`bootstrap_eval` engole `ValueError`) está no rascunho 01; B5 reescreve a mesma função no rascunho 03 | **Uma única reescrita na fase A**, com os testes de ambos (os 9 testes de regressão da Fase 4 §4.1.3 + os testes de I13). Na fase C, I13 é só verificado, não reimplementado (R1) |
| 2 | **I15 e PF-None vs B5 — mesma função** (`learning/engine.py`: `_global_confidence` e `_verdict`): o rascunho 03 os trata como parte do pacote B5; a sugestão de fases os colocava na fase C | **Implementados na fase A**, junto com B5 (R1). A fase C verifica os testes deles |
| 3 | **SEL-MIX vs U04 — IC por célula:** SEL-MIX (rascunho 03, fase C) precisa do cálculo de U04 (rascunho 01, fase E) | **U04 puxado para a fase C**, antes de SEL-MIX (R4, C12). SEL-MIX sem U04 ficaria com o campo mas sem o cálculo — o que os dois rascunhos apontam como risco |
| 4 | **DUP — fusão `trend_rsi.py` vs `trend_rsi_breakout.py`:** o rascunho 03 exclui a fusão do critério de DUP; fundir estratégias registradas exige decisão humana e nova versão na biblioteca | **Fusão excluída desta rodada** e registrada como decisão humana DH-F.1 (§4). O resto de DUP (unificação de `_fmt`, `verdict`, `_now`, etc.) anda sem ela |
| 5 | **BORDA / truncamento depende de `montar_pacote.py`:** o rascunho 01 aponta que o teste de truncamento só existe quando `montar_pacote.py` existir (F4-BASE) | **Resolvido pela fase A:** F4-BASE cria `montar_pacote.py`, então o teste de truncamento entra na fase A; a metade de fronteira (dados sintéticos, sem holdout) entra na fase B |
| 6 | **VERIF-OK — ambiguidade de reprodução:** o diagnóstico afirma que `verify_integrity` dá `ok` com mismatches recuperáveis, mas o código conferido pelo rascunho 02 (`core/memory.py:1700-1712`) mostra veredito `"ok"` somente se `chain_ok and checkpoint_ok and not mismatches` | **Resolvido por procedimento:** na fase A, reproduzir primeiro o cenário do diagnóstico; se o código atual já falha fechado, fechar o item como **"não reproduzido"** com o teste como prova, em vez de "corrigir" o que já está certo |
| 7 | **FAM-1 ↔ A7-1 — dependência circular:** FAM-1 depende do reparo de A7-1 (o piso limita o `m` suportado); A7-1 depende de FAM-1 (o `m` real entra no piso) | **O círculo rompe-se pela decisão humana:** DH-§8.4 (N do R1 + repartição de alfa) sai **antes** da fase B; com N e alfa fixados, implementa-se FAM-1/U17 com o `m` do livro-razão e testa-se o piso de A7-1. Nenhum dos dois é implementado antes da decisão |
| 8 | **M13 vs B5 teste (b) — duplicata:** o rascunho 01 cria o teste de determinismo do bootstrap com a configuração de produção; a Fase 4 §4.1.3 item 6 (b) exige o mesmo teste dentro do pacote B5 | **Um só teste**, de propriedade do pacote B5 (fase A). M13 fecha quando o teste (b) passa; não se escreve o mesmo teste duas vezes (C20) |
| 9 | **DOCS vs D2/I7 — mesmo arquivo** (`docs/PROVA_ANCORA_EXTERNA.md`): o rascunho 02 regenera a atestação (D2/I7); o rascunho 03 corrige o mesmo arquivo em DOCS | **D2/I7 é dono do arquivo na fase A** (regeneração por script + gate G4.1). DOCS, na fase F, só toca `RELATORIO_FASE3.md` e `RESUMO_TECNICO.md` e verifica os números — não reedita a atestação |
| 10 | **M4 / M10 / M6/D8 (P2) vs D2/I7 / D6 (P1):** a atestação e a convenção de contagem dependem de campos que vivem em itens P2 | **Os três itens P2 são puxados para a fase A** (R2, C18): são só documentação/manifesto, risco zero, e sem eles D2/I7 e D6 fechariam incompletos |
| 11 | **NMONTHS (P2) vs I13 / U04 (P1):** a definição de mês é pré-requisito do `n_months` que I13 e U04 devolvem | **A correção de docstring é puxada para a fase A** (R2, C19): só texto, risco zero. A mudança de *definição* (não proposta) continuaria exigindo decisão humana |
| 12 | **G1 (P0) na fase D da sugestão vs reexecuções das fases B/C:** impor `require()` só na fase D deixaria as reexecuções de B/C gravando sem aprovação | **G1 dividido (R3):** inventário de chamadores na fase A; imposição como portão de entrada da fase B (C17) |
| 13 | **PERF + U12 vs U03 (fase B) e U01 (fase E):** U03 triplica o custo sem cache e U01 precisa de rodadas baratas, mas PERF/U12 estavam na fase F | **PERF + U12 entram como primeiro item da fase D (R5, C14)**, implementados juntos para não haver dois caches. U03 roda na fase B sem cache, com o custo medido e registrado — não escondido |
| 14 | **TEST-FRACO vs U01:** os 8 testes do ciclo são o oráculo do gatilho de U01, mas TEST-FRACO estava na fase F | **Os 8 testes do ciclo entram na fase D (R5, C15)**, depois de B5 e antes de U01. O resto do fortalecimento de testes fica na fase F |
| 15 | **U20 vs DOCS:** U20 depende de DOCS como fonte verdadeira, mas DOCS estava na fase F e U20 na fase E | **U20 movido para a fase F (R6)**, após DOCS, com o B5 como primeiro modo catalogado |
| 16 | **U07 vs DOCS:** o placar "substitui a prosa à mão", mas DOCS só fecha na fase F | **Resolvido por sequenciamento, não por bloqueio:** U07 é construído na fase E sobre os dados corrigidos (B5); DOCS, na fase F, passa a citar o placar como fonte — a dependência é de conteúdo final, não de implementação |
| 17 | **H1 vs F4-BASE:** o rascunho 02 lista F4-BASE como dependência de H1 (o desenho do caminho forward substitui o caminho de carga) | **Ordem já consistente:** F4-BASE (fase A) precede H1 (fase D). A decisão DH-§8.3 continua sendo o portão de entrada da fase D, não da fase A |
| 18 | **B5 — mecânica da errata (`learnings` sem coluna `correction_of`):** o rascunho 02 aponta que o padrão `correction_of` existe em trades/evaluations/contexts, mas `learnings` não tem a coluna | **Resolvido por restrição de desenho:** a errata cita o original em `evidence_refs` ou campo equivalente, **sem ALTER TABLE** em tabela existente (padrão I2/I3). O campo exato é definido na implementação e registrado no commit — não é decisão humana, é detalhe de implementação rastreável |

### 10.2 Ambiguidades que exigem decisão humana (não resolvidas aqui)

| # | Ambiguidade | O que falta decidir | Onde decidir |
|---|---|---|---|
| A1 | **SAMP-1 — valor do mínimo global de existência do registro.** A1 = 30 trades já fixa o mínimo para *afirmação*; o piso abaixo do qual `learn()` nem grava aprendizado não está fixado em nenhum documento. O rascunho 03 recusa-se a propor número sem pré-registro | O valor do piso de existência (e se ele existe, ou se `learn()` grava tudo marcado "amostra insuficiente") | DH-C.1 (§4), antes da fase C |
| A2 | **SEL-1 — qual reparo do `== 6`.** As opções (a)–(d) têm consequências diferentes — e a opção (a) é afrouxamento declarado (proporção mínima 67% → 29%) | Escolher (a), (b) (e a fração), (c) ou (d); se (d), aceitar a perda metodológica de WF-1 | DH-B.3 (§4), antes da fase B |
| A3 | **A7-1 — qual reparo do piso do R1.** As opções (a), (b), (c) e (a)+(b) mudam desenho, custo e alfa de formas diferentes; (c) por relaxamento é proibida salvo compensação | Escolher a opção e os valores exatos (N e/ou repartição de alfa) | DH-B.1 (§4), antes da fase B |
| A4 | **H1 — opções A vs B + destino dos testes de regressão.** Validar retroativamente como fato consumado ou exigir `open_holdout` sem validação retroativa; e manter sob sessão / reescrever com fixtures / remover os testes | Escolher A ou B e o destino (i), (ii) ou (iii) dos testes | DH-D.1 (§4), antes da fase D |
| A5 | **FAM-1 — V2 na família global (m=15) ou família separada (m=1).** O diagnóstico registra m=15 como família global real; confirmar é decisão metodológica humana | Confirmar m=15 ou família separada | DH-B.2 (§4), antes da fase B |
| A6 | **BIN-1 — propor um nulo alternativo ou manter o binomial permanentemente como métrica complementar.** Nenhuma hipótese nula alternativa foi proposta em nenhum documento lido | Decidir se o Atlas/Kaua querem que uma seja proposta (novo trabalho pré-registrado) ou se o binomial fica permanentemente rotulado | DH-B.7 (§4); a quarentena entra na fase B sem ela |
| A7 | **U05 / Q1 — limiar de divergência e destino das revisões (incl. volume zero).** O limiar que dispara quarentena e o destino (quarentena/rejeição/novo registro versionado) não estão fixados | Fixar limiar e destino | DH-E.1 e DH-D.2 (§4), antes das fases D/E |
| A8 | **C6 — mapeamento vs ampliação do enum.** Manter `reprovar` via `evidence_summary` (sem mudar contrato) ou ampliar o enum de `action` (mudança de contrato + migração) | Escolher uma das duas formas | DH-B.4 (§4), antes de fechar SEL-2 na fase B |
| A9 | **U13 — mecanismo de âncora externa.** OpenTimestamps, gist ou outro carimbo — até lá o nome correto é "espelho local" | Escolher o mecanismo | DH-E.3 (§4), antes da fase E |
| A10 | **I14 — mudar ou não o contrato `PerformanceSnapshot`.** A solução preferida (ler `evaluations` direto) evita a mudança; se o Atlas preferir campo novo, é mudança de contrato + migração | Confirmar a solução preferida ou exigir campo novo | DH-C.2 (§4), antes da fase C |

---

## Apêndice A — Os 14 aprendizados da errata B5 (referência para a fase A)

Fonte: diagnóstico §5 (verificado no banco, somente leitura). Nenhum texto de errata
foi redigido neste plano — o texto canônico depende de DH-A.1 (DH-§8.2/DH-F4.12).

| seq | learning_id | Estratégia / símbolo / TF / escopo | Bootstrap |
|---|---|---|---|
| 4 | `213ce6d1-66b3-4178-9093-bb01fe4197e8` | macd v1.0.0 BTC 1h (global) | ci_low −0,0059 |
| 5 | `a05653f3-4cae-489c-909d-388f3bc36ae9` | macd v1.0.0 BTC 1h (consolidacao) | ci_low −0,0059 (global) |
| 6 | `589a37db-4927-4ce2-8c3c-cad982ea89c9` | macd v1.0.0 BTC 1h (tendencia) | ci_low −0,0059 (global) |
| 10 | `14801a34-9480-4a97-9f57-6b2025b6dbea` | trend_rsi v1.0.0 BTC 1d (global) | ci_low −0,0171 |
| 11 | `418798c7-6b4d-4db3-9dea-e3a82d591e79` | trend_rsi v1.0.0 BTC 1d (consolidacao) | ci_low −0,0171 (global) |
| 12 | `e4d6161e-84b8-4d5c-a6e8-ef9df3ebde42` | macd v1.0.0 BTC 1d (global) | None (4 meses) |
| 13 | `042a8a87-304f-433d-a98c-75c6a1fb9562` | trend_rsi v1.0.0 ETH 1d (global) | ci_low −0,0455 |
| 14 | `42d2ddd7-0aff-41b5-b17a-deeb09c30d1a` | trend_rsi v1.0.0 ETH 1d (tendencia) | ci_low −0,0455 (global) |
| 15 | `0e5c301e-f135-4c51-b72e-c35b6954bdea` | trend_rsi v1.0.0 ETH 1d (consolidacao) | ci_low −0,0455 (global) |
| 16 | `06ba0c52-bfa8-4666-b88f-63ecafb7b455` | macd v1.0.0 ETH 1d (global) | None (4 meses) |
| 23 | `1dd09e31-c3b5-4513-9fd5-2bf828f5c9f8` | trend_rsi v1.0.0 HGLG11 1d (global) | None (11 meses) |
| 25 | `92259481-1d5c-41ec-8d26-bccd8fba4206` | macd v1.0.0 HGLG11 1d (global) | None (4 meses) |
| 26 | `ac2fe96b-453a-403e-9bec-3b8ba6bcc9bb` | trend_rsi v1.0.0 MXRF11 1d (global) | None (11 meses) |
| 28 | `cbc86d03-1d4a-4cb0-9528-c12cdce3c078` | macd v1.0.0 MXRF11 1d (global) | None (2 meses) |

Subclasse A (6 globais, bootstrap `None`): seq 12, 16, 23, 25, 26, 28.
Subclasse B (8, IC negativo): seq 4, 5, 6, 10, 11, 13, 14, 15.
Agravante: R1 p > 0,05 nos 14. As 2 hipóteses motoras (MACD BTC 1h, `hypotheses`
seq 16–17) derivam dos seq 4–5.

---

*Fim do sequenciamento — Etapa 2, somente plano. Nenhum código, teste ou dado foi
alterado; nenhum commit feito; banco real não escrito; holdout não aberto.*

## Apêndice B — Notas complementares dos rascunhos de especialistas

Conteúdo substantivo dos rascunhos que não foi consolidado na §5–§10, reproduzido
para não se perder. As listas de conflitos dos rascunhos (01 §4, 02 §7, 03 §4)
foram consolidadas e resolvidas na §10 e não são repetidas aqui; a contagem
resumida do rascunho 02 (§6) está consolidada na §7.

### B.1 Pontos de atenção especial (rascunho 01 — cadeia estatística)

#### 3.1 A7-1 — As 3 opções de reparo

| Opção | O que muda | Consequência para o desenho da Fase 4 | Consequência para o marco de 12 meses |
|---|---|---|---|
| **(a) Aumentar as simulações do R1** (ex.: N=1.000 → 10.000) | `LabConfig.r1_n_sims`; piso vai a 1/10.001 ≈ 0,0001; p corrigido mínimo para m=14: 0,0028 | Nenhuma mudança de critério ou de alfa. Custo: R1 fica ~10× mais lento por avaliação. A derivação de seed (`lab.py:377`) depende de N — **todos os p-valores R1 passados mudam** e precisam ser reexecutados como novos registros | Marco 12m passa a ser satisfazível para m ≤ 50 (com N=10.000). Resolve o problema estruturalmente; o teto passa a ser m, não o piso |
| **(b) Mudar a repartição de alfa** (ex.: 0,01/0,04 → 0,03/0,02) | Limiares A7 (§8.1) e o orçamento de erro entre marcos | Muda o desenho: gasta-se mais alfa aos 12m e menos aos 24m; o marco de 24m fica mais exigente. Não muda código de simulação | Com m=14 (piso 0,028), o marco 12m exige alfa > 0,028 — ex.: 0,03 funciona, mas por margem mínima (0,028 < 0,03). **Não resolve estruturalmente:** se m crescer para 20, o piso (0,040) volta a travar o marco |
| **(c) Mudar o A7** (relaxar o limiar, trocar o teste, ou tornar A7 não-decisório aos 12m) | O próprio critério de aceitação (§8.1) | É mudança de critério — exige justificativa metodológica e revalidação do §8. Relaxar o limiar para "caber" no piso é **enfraquecer critério para facilitar aprovação, proibido pelas regras da missão**; só é aceitável se substituir por critério igualmente rigoroso (ex.: outro teste com poder equivalente) ou se endurecer em outra dimensão compensatória, com decisão humana explícita | O marco deixa de ser inalcançável por definição, mas ao preço de mudar o que "aprovar" significa — o veredito de 12m passa a valer menos, ou a valer outra coisa, e isso precisa estar declarado |
| **(a)+(b) combinadas** | N maior + repartição ajustada | Maior margem nos dois marcos; custo computacional de (a) + re-orçamento de (b) | A combinação mais robusta se o Atlas quiser margem nos dois marcos; ainda exige decisão sobre os valores exatos antes do congelamento |

**Nota de processo:** qualquer das três (ou a combinação) deve ser decidida **antes do
congelamento e antes de observar resultados** (DH-§8.4). Decidir depois de ver p-valores é
escolher o teste pelo resultado.

#### 3.2 FAM-1 / U17 — O que o livro-razão registra e o que acontece quando m cresce

**O livro-razão registra, por janela de decisão e por família:**
1. A definição da família: universo de combinações (estratégia × símbolo × timeframe)
   declarado **antes** do fechamento da janela, com `preregistered_at` e quem declarou.
2. `m` no momento da declaração e o método de correção (Bonferroni `p·2m`, decisivo; Holm,
   secundário e reportado — Fase 4 §4.5.3).
3. Por avaliação: `family_m` aplicado, p bruto, p corrigido, limiar do marco, resultado
   (significativo / não significativo).
4. Eventos de crescimento: nova combinação declarada após o fechamento → novo m, timestamp,
   motivo e quem aprovou (a declaração tardia é registrada como evento, nunca silenciosa).
5. O m máximo suportado por marco dado o piso do R1 (dependência de A7-1).

**O que acontece com as significâncias passadas quando m cresce (recorrigição):**
- Todo p corrigido da família é recalculado com o novo m: `p_corr' = min(1, p_bruto × 2m')`.
- Qualquer significância que deixe de passar o limiar do marco **perde o status** — e a perda
  é registrada como **novo registro append-only de revogação** citando a avaliação e o p
  anterior, nunca por UPDATE na linha original.
- Consequência prática imediata (a confirmar com m=15): a V2, hoje com m=1, passa a m=15
  (se confirmada na mesma família) — seu p corrigido multiplica por 15; e o binomial de
  `reevaluate_lab.py` (×14) e de `run_exp2.py` (×1) passam a ×30 (2m com m=15) no Holm —
  hoje o Holm só cobre os 14 binomiais, nunca os 2m=28.
- Aprendizados e hipóteses que nasceram de significâncias revogadas (ex.: as 2 hipóteses
  motoras do MACD BTC 1h) recebem errata/registro de revogação da premissa, no mesmo padrão
  da errata B5 — sem reescrever o aprendizado original.

#### 3.3 SEL-1 — Opções de reparo do `== 6` e efeitos sobre decisões passadas e futuras

| Opção | O que muda | Efeito sobre decisões passadas | Efeito sobre decisões futuras |
|---|---|---|---|
| **(a) `==` → `>=`** (`selector.py:242`) | Uma linha; critério vira "≥ 4 janelas com PF > 1, dado que há ≥ 6 janelas" | Nenhuma aprovação passada surge (seletor 7/7 `ficar_de_fora`; aprovação é conjuntiva). Mas células que antes falhavam o critério 4 por terem 14 janelas passam a passá-lo — a reavaliação das 15 avaliações deve listar as mudanças | Critério passa a ser satisfazível no segmento 4y. **Custo metodológico:** a proporção mínima cai de 4/6 (67%) para 4/14 (29%) — é afrouxamento e precisa ser declarado como tal; sem um piso proporcional, 4 janelas boas em 14 bastam |
| **(b) `>=` + piso proporcional** (ex.: ≥ 4 janelas **e** ≥ 50% ou ≥ 2/3 das janelas com PF > 1) | Critério 4 ganha segundo termo; constantes `MIN_WF_WINDOWS_PF_GT_1` e nova `MIN_WF_WINDOWS_PF_FRACAO` | Mesmo que (a) para o passado, com menos células passando (só as com proporção suficiente) | Preserva a exigência de consistência (não só de contagem) e mantém o critério satisfazível; o valor da fração é decisão humana |
| **(c) Janelas fixas** (sempre 6 janelas, ajustando o passo ao tamanho da série) | `strategies/walkforward.py` (janelamento) + `walk_forward_lab`; `wf_windows` gravados ficam obsoletos | Todos os `wf_windows`/`wf_windows_pf_gt_1` das 15 avaliações precisam ser recomputados (novos registros, nunca UPDATE); decisões passadas baseadas nos valores antigos perdem o suporte numérico | Preserva a proporção 4/6 original; mas muda o que "janela" significa por série (janelas de tamanhos diferentes) — a comparabilidade entre séries piora |
| **(d) Blocos A8 como substituto** (Fase 4 já faz isso no forward) | Critério 4 do dev vira estabilidade em blocos (PF > 1 em ≥ 3/4 blocos trimestrais, ≥ 5 trades) | O critério WF deixa de existir no dev; rejeições passadas motivadas só pelo WF perdem o fundamento — registrar que o fundamento mudou, não que a estratégia passou | Alinha dev e forward num só critério; **perda metodológica registrada em WF-1:** blocos testam consistência do resultado, não do processo de geração de sinal — a substituição precisa declarar essa perda |

#### 3.4 BIN-1 — Gap aberto (registrado, não resolvido)

**Fato:** nenhuma hipótese nula alternativa foi proposta em nenhum documento lido
(diagnóstico, Fase 4, Anexo A). A Fase 4 §4.5.3 admite a limitação ("a hipótese nula do
binomial para estratégias long-only com payoff assimétrico continua metodologicamente
inadequada — registrada como limitação, não resolvida aqui") e mantém o binomial só como
métrica complementar por decisão do Atlas (06/12/2026).

**O que este plano faz:** quarentena verificável (rótulo "complementar", guarda de leitura
no caminho decisório, §1.5). **O que este plano não faz:** inventar um nulo. Direções que
uma proposta futura precisaria enfrentar (não são propostas): p0 derivado de entradas
aleatórias (R1) em vez de 0,5 fixo; p0 ajustado por drift da série; ou abandono do binomial
em favor de teste sobre expectância com payoff. Qualquer uma exige pré-registro, validação
no caso "60×+1% / 40×−3%" (deve **não** declarar vantagem) e decisão humana antes de uso.

---

### B.2 Atenção especial — B5, texto canônico das erratas (rascunho 02)

Este item é **apoio** ao especialista do ciclo (B5 é problema dele); aqui vai só a mecânica de escrita, na cadeia de integridade.

- **O que são as 14 erratas:** um novo `LearningRecord` de correção ("errata B5") por aprendizado afetado (seq 4, 5, 6, 10, 11, 12, 13, 14, 15, 16, 23, 25, 26, 28 — §5 do diagnóstico) + um `AnalysisReport` consolidado citando por `learning_id` cada aprendizado afetado, declarando que a afirmação de vantagem é retirada e que os números pontuais (expectância, PF) permanecem como estavam. Os 14 aprendizados originais **não são editados** (nenhum UPDATE; a memória é append-only — a alternativa de corrigir os textos com UPDATE foi rejeitada na Fase 4 §4.1.3 item 8 porque apagaria a prova de que o motor afirmou vantagem sem IC).
- **Como são escritos de forma append-only:** cada errata é um novo `LearningRecord` appendado pela via normal (`Memory._append`, com `prev_hash`/`record_hash`/`seq` novos), com o campo de correção apontando para o `learning_id` original (o padrão `correction_of` já existente em trades/evaluations/contexts; `learnings` não tem a coluna — a errata deve citar o original em `evidence_refs` ou campo equivalente, a definir na implementação sem ALTER TABLE em tabela existente, seguindo o padrão I2/I3); o `AnalysisReport` consolidado é um novo registro na tabela de relatórios, citando os 14 `learning_id`s. Nenhuma linha existente muda de hash; `verify_integrity()` deve continuar `ok` antes e depois (prova: rodar antes e depois em cópia e comparar `verdict`/`rows_checked`/`mismatches`, como em N1).
- **Texto canônico: DECISÃO HUMANA PENDENTE — não escrito aqui.** O texto canônico das 14 erratas precisa de pré-aprovação humana antes da execução do script one-shot — **D-§8-2** e **F4-§9.5-12**. Nenhum texto de errata foi redigido neste plano. Sem o texto aprovado, a correção não pode rodar.
- **Critério objetivo de resolução (mecânica):** após a execução do script one-shot (com texto aprovado): (1) `SELECT COUNT(*) FROM learnings WHERE statement LIKE '%errata B5%'` (ou o marcador canônico que for definido) = 14; (2) `SELECT COUNT(*) FROM analysis_reports` ≥ 1 com o relatório consolidado citando os 14 `learning_id`s; (3) os 14 aprendizados originais intactos — `SELECT statement FROM learnings WHERE seq IN (4,5,6,10,11,12,13,14,15,16,23,25,26,28)` devolve os textos originais inalterados; (4) `verify_integrity()` = `ok` em cópia. Comportamento observável: quem lê o aprendizado original vê a afirmação retirada apenas pela errata que o cita, nunca por edição do original.

---

### B.3 Ordem sugerida dentro do escopo do ciclo (rascunho 03)

1. **B5 (+ I15, PF-None, B5b)** — pacote único da subfase 4.1, com as 14 erratas (texto pré-aprovado). Trava todo o resto.
2. **EVO-1, EVO-2** — logo após B5, antes de qualquer rodada de evolução.
3. **SEL-PF, SEL-MIX, M11, M12, SAMP-1, I14, MON-1, MON-2** — camada seletor/monitor, junto com U11 e U18.
4. **PERF, TEST-FRACO** — base para U01 (ciclo contínuo) e para rodadas forward baratas.
5. **U01, U02, U07, U08** — ciclo e núcleo competitivo, sobre a base corrigida.
6. **DEP, DOCS** — reprodutibilidade e verdade documental, antes de qualquer pacote de auditoria.
7. **U15, U16, U20, MORTO, DUP, GOD, UNUSED-IMPORTS, NO-FROZENDICT, SLEEPS** — P2, após a rodada decisória.

---

*Fim do plano — Etapa 2, somente plano. Nenhum código, teste ou dado foi alterado;
nenhum commit feito; banco real não escrito; holdout não aberto. Próximo passo:
revisão do Atlas (Etapa 3) e decisões humanas da §8 antes de qualquer
implementação.*
