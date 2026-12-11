# ORION — Fase 4: arquitetura técnica (validação forward)

**Missão:** Fase 4 — planejamento, implementação, validação e entrega final (missão de Atlas e Kauã, 08/12/2026).
**Estado:** PROPOSTA — desenho técnico, aguardando revisão do Atlas e decisão do Kauã.
**Escopo desta missão:** desenho e documentação APENAS. Nenhum código foi modificado. Nenhum dado foi alterado. Holdout fechado. Nenhuma operação real. Nenhuma estratégia alterada. Nenhum commit feito por este desenho (o diagnóstico da Fase 3 está no commit `cf581c1`).
**Base:** o diagnóstico crítico da Fase 3 (`docs/DIAGNOSTICO_FASE3.md`, ler integralmente), a proposta técnica revisada da Fase 3 (`docs/FASE3_PROPOSTA_TECNICA.md`), a arquitetura do Núcleo de Inteligência (`docs/ARQUITETURA_NUCLEO_INTELIGENCIA.md`) e o desenho técnico da Fase 1 (`docs/FASE1_DESENHO_TECNICO.md`).
**Método:** coordenação com 3 especialistas (coleta/dados, motor/estatística, governança/monitoramento/seletor/pacote), revisados antes da integração. O desenho detalhado do motor forward e da estatística está no Anexo A (`docs/FASE4_4.4_4.5_MOTOR_FORWARD_ESTATISTICA.md`).

---

## 1. Visão geral e princípios

### 1.1 O que a Fase 4 prova

A Fase 4 transforma as hipóteses do ORION em **evidências obtidas por validação forward, fora da janela do holdout**. Ela prova — ou refuta — se alguma estratégia previamente registrada demonstra vantagem estatística sustentável diante de dados novos, sem depender dos resultados usados durante o desenvolvimento.

O que a Fase 4 entrega ao final:
1. Um sistema capaz de acompanhar dados novos de mercado (coleta ao vivo, validada, rastreável).
2. Um processo de validação forward confiável (sem lookahead, reproduzível, com custos).
3. Um laboratório de experimentos reproduzíveis (identidade determinística, sem duplicatas, com correção de múltiplas comparações).
4. Estratégias avaliadas sem vazamento de informações futuras.
5. Resultados considerando custos reais estimados (congelados antes dos experimentos).
6. Métricas estatísticas e de risco confiáveis (bootstrap com IC, R1, PF, drawdown, estabilidade entre blocos e regimes).
7. Monitoramento de degradação (com limiares declarados e ação só por humano).
8. Memória de experimentos, decisões e resultados (append-only, com cadeia de hashes).
9. Aprendizado baseado em evidências (sem reescrever o passado; correções por novos registros).
10. Um seletor que recomenda validação adicional, reprovação ou ficar de fora — e cujo default é ficar de fora.
11. Relatórios completos e rastreáveis.
12. Testes automatizados abrangentes (5 camadas).
13. Documentação técnica atualizada.
14. Um pacote completo para auditoria independente, desenhado com as lições do diagnóstico da Fase 3.

### 1.2 O que a Fase 4 NÃO prova — e não promete

- **Não prova que uma estratégia é lucrativa para sempre.** A validação forward cobre janelas finitas (12 e 24 meses); o veredito vale para a janela avaliada, com os custos declarados, e é revisado a cada nova rodada decisória.
- **Não prova nada antes de ~dez/2027.** O primeiro veredito estatisticamente válido exige 12 meses distintos de entrada (bootstrap `MIN_MONTHS = 12`). Meses de entrada são meses de relógio: BTC 1h não "acelera" o bootstrap. Qualquer afirmação de vantagem antes disso é descritiva, não evidência.
- **Não transforma backtest em validação.** Desempenho em desenvolvimento não aprova nem reprova no forward (§4.5.5). Uma estratégia reprovada no dev que passe em A1–A12 no forward segue para validação adicional — e uma aprovada no dev que falhe no forward é reprovada no forward.
- **Não autoriza operação real.** Nenhum resultado da Fase 4 — nem `aprovar_para_validacao_adicional` — autoriza dinheiro real, corretora ou ativação de estratégia. O próximo passo de uma aprovação é **mais validação** (forward/paper).
- **Não promete encontrar uma estratégia vencedora.** O resultado mais importante é um ORION capaz de provar quando uma estratégia merece confiança e de reconhecer quando ainda não sabe o suficiente.

### 1.3 Princípios (herdados e novos)

1. **Fail-closed em tudo.** Ausência de dado, de IC, de amostra ou de aprovação = ficar de fora / inconclusivo / recusa. Nunca o contrário.
2. **`None` = ausência de evidência, não zero, não neutro, não aprovação.** Nenhum código converte ausência em número; nenhum texto afirma vantagem sem IC (correção do bloqueador B5).
3. **Pré-registro antes de observar.** Hipótese, critérios, custos e período são registrados antes de qualquer teste; mudar depois de observar exige nova hipótese.
4. **Forward por timestamp, não por momento de coleta.** Um candle é forward se e somente se seu timestamp for estritamente maior que o instante de congelamento da sua série (§4.2.1).
5. **Nada de holdout.** O holdout está permanentemente fechado; nenhum dado dele alimenta a validação forward; `open_holdout` não é chamado em nenhuma subfase.
6. **Append-only sempre.** Correções são novos registros, nunca edição ou reescrita. Artefatos de execução são versionados por execução, nunca sobrescritos.
7. **Separação total entre mundos.** Backtest/desenvolvimento e forward vivem em diretórios, tabelas e segmentos distintos, com barreiras físicas, contratuais e testadas (§4.2.5).
8. **O auditor não precisa acreditar em nada.** Cada número aponta para o arquivo + hash que o sustenta; o pacote é autoexplicativo e resistente a corte (§4.9.2).
9. **Nenhuma aprovação automática.** Toda transição de estado ou de hipótese exige humano com aprovação vinculada de uso único.
10. **Qualidade acima da velocidade.** A Fase 4 leva o tempo que levar — 12 meses de relógio para o primeiro veredito estatístico — e publica boletins honestos enquanto aguarda.

### 1.4 Estado de partida (verificado em 08/12/2026)

- Fase 3 implementada: pacote `learning/` (ctx-v1, laboratório, motor, seletor, monitor, evolução, simulação), suíte 580/580, legacy 14/14, HEAD `cf581c1`, git limpo.
- Banco real: 21.923 linhas nas 15 tabelas append-only (21.927 em 17 tabelas, com `schema_meta` 2 + `sqlite_sequence` 2 — convenção de contagem declarada em §4.9.1); 15 avaliações, todas em desenvolvimento; 9 com `bootstrap_json` NULL; 14 aprendizados com o texto "com evidência de vantagem" (6 globais + 8 células de regime) — todos incorretos na forma, por B5; 17 hipóteses, todas em `proposta`; 7 recomendações; 3 aprovações, 0 consumos.
- Biblioteca: `trend_rsi v1.0.0` REPROVADA, `macd v1.0.0` EM INVESTIGACAO, `trend_rsi_breakout v2.0.0` REPROVADA. Único candidato vivo: MACD v1.0.0 (e só com o diagnóstico autorizado — EXP-1 está encerrada).
- Auditoria da Fase 3: **NÃO VERIFICADO** (veredito anterior do Luffy, auditor que saiu da operação em 08/12/2026 — o veredito permanece como estado da auditoria independente da Fase 3 até nova revisão); grupos A–E preparados para reenvio ao novo auditor. A Fase 4 **não depende do veredito para o desenho**, mas a implementação dos experimentos forward (4.2+) fica bloqueada até veredito favorável do Atlas (auditor atual) ou decisão explícita de Kaua de prosseguir com ressalvas registradas (§9.1). A correção B5 em 4.1 pode começar antes, por ser defeito real independente do veredito — só com autorização explícita de Kaua/Atlas.
- `risk/` implementado, **NÃO aprovado** — não integrado, não ativado, não citado como mecanismo de decisão em nenhuma subfase.
- Dados: histórico de 4 anos termina em 04–06/dez/2026 (ver §4.2.1.2); hoje é 08/12/2026. Não existe dado em arquivo posterior à janela do holdout.

---

## 2. Módulos novos e alterados

### 2.1 Mapa geral

| Módulo | Tipo | O que faz | O que NÃO faz |
|---|---|---|---|
| `forward/` (novo pacote) | Novo | Coleta ao vivo, validação de candles, congelamento de rodadas, motor forward, laboratório de comparação forward, boletins | Não executa ordens; não toca no holdout; não altera estratégias; não aprova nada |
| `forward/collector.py` | Novo | Agendamento, retry, backfill, manifesto de execução | Não inventa dado; não preenche lacuna; não edita candle aceito |
| `forward/validate.py` | Novo | Portão V1–V9 por candle + validação de lote | Não corrige dado; não decide sobre quarentena (só a registra) |
| `forward/freeze.py` | Novo | Congela rodadas (snapshots mensais) com manifesto e hashes | Não reabre janela congelada; não mistura forward com histórico |
| `forward/engine.py` | Novo | Reavaliação em lote sobre snapshots congelados, reuso de `learning/lab.py` | Não é motor ao vivo separado; não decide sozinho |
| `forward/compare.py` | Novo | Comparação entre hipóteses, referências, múltiplas comparações | Não escolhe vencedor por maior retorno |
| `learning/engine.py` | Alterado (4.1) | Correção B5: `_verdict` recebe status do bootstrap; sem `or 0` | Não reescreve aprendizados gravados |
| `learning/adapters.py` | Alterado (4.1) | `bootstrap_eval_detailed` com status/motivo; erro de entrada levanta | Não silencia erro de programação |
| `strategies/bootstrap.py` | Alterado (4.1) | Erros tipados `BootstrapMesesInsuficientes` / `BootstrapEntradaInvalida` | Nenhuma mudança de seed, resamples ou IC |
| `learning/lab.py` | Alterado (4.1) | Persiste `bootstrap_status/n_months/reason` no `result_summary`; segmento `forward` | Não muda contratos congelados |
| `learning/selector.py` | Alterado (4.8) | Decisões forward via `evidence_summary`; motivo distingue IC ausente de IC ≤ 0; guarda explícita na ordenação | Não muda o contrato C6 (salvo decisão humana em contrário, §4.8.2) |
| `learning/monitor.py` | Alterado (4.6) | Limiares novos (regime, custos, qualidade de dados, divergência) + seção de bootstrap | Não modifica estratégia automaticamente |
| `reports/cycle.py` | Alterado (4.9) | Relatórios versionados por execução, com manifesto de entrada e convenções | Não sobrescreve relatório |
| `scripts/montar_pacote.py` | Novo | Manifesto de pacote gerado por script; falha se arquivo citado falta | Não escreve relatório à mão |
| `scripts/verificar_pacote.py` | Novo | Responde COMPLETO/INCOMPLETO antes de qualquer análise de mérito | Não audita mérito |
| `scripts/verificar_preparacao_fase4.py` | Novo | Gate G4.1 (integridade da Fase 3 + congelamento); falha fechado | Não autoriza experimento sozinho |
| `scripts/reproduzir_forward.py` | Novo | Reexecuta avaliação forward a partir de CSVs congelados | Não usa API como fonte de reprodução |
| `core/` | **Intocado** | Memória, governança, biblioteca, contratos | Nenhuma alteração de contrato ou tabela existente |
| `risk/` | **Intocado e inativo** | Nada | Não integrado, não ativado |
| `strategies/` (backtest, R1, walk-forward) | Reuso por adaptador | Mesmas funções, mesmos seeds | Nenhuma mudança de regra ou parâmetro |

### 2.2 Novas tabelas (aditivas — zero ALTER TABLE em tabelas existentes)

`ALTER TABLE` em tabela existente quebra os hashes das linhas (provado empiricamente na Fase 2, I2/I3). Por isso a Fase 4 **só cria tabelas novas**, seguindo o mesmo padrão (id, campos de negócio, `created_at`, `prev_hash`, `record_hash`, `seq`), cobertas por `verify_integrity()` e pelos checkpoints. Quatro tabelas novas (16ª–19ª):

| Tabela | Conteúdo (um registro por…) | Campos essenciais |
|---|---|---|
| `forward_batches` | lote de coleta aceito (parcial ou total) | `batch_id`, série, timeframe, fonte, `period_start`, `period_end`, `n_candles`, `n_rejeitados`, `n_quarentena`, `sha256_lote`, `manifesto_ref`, `coletado_em`, `execucao_n` |
| `forward_gaps` | lacuna detectada (intervalo esperado ausente) | série, `esperado_de`, `esperado_ate`, motivo, tentativas, `resolvido_em` (nulo até backfill aceitar; a resolução é um **novo** registro, nunca edição), `batch_id_resolucao` |
| `forward_runs` | rodada de validação congelada (snapshot mensal) | `run_id`, período, séries incluídas, `sha256` de cada CSV congelado, `batch_id`s incluídos, `git_commit`, `manifesto_ref` |
| `forward_decisions` | decisão humana (quarentena, custos, proposta do seletor) | `decision_id`, tipo (`quarentena`/`custos`/`proposta_seletor`), referência, decisão, justificativa, quem aprovou, `approval_id`, `approved_by` (NULL até decisão humana) |

**Reconciliação registrada:** os desenhos de coleta e de motor propuseram `forward_decisions` com conteúdos diferentes (quarentena/custos vs. propostas do seletor). A integração unifica numa só tabela com campo `tipo` — uma decisão humana é uma decisão humana, qualquer que seja o objeto. `forward_runs` (snapshot de rodada) e `forward_batches` (lote de coleta) são coisas distintas e ambas necessárias: o lote é a unidade de proveniência da coleta; a rodada é a unidade de congelamento da avaliação.

### 2.3 Reuso por adaptadores (sem modificar o existente)

- **Backtest / walk-forward / R1 / bootstrap (`strategies/`):** reutilizados tal como estão, com os mesmos seeds (R1 `seed_base = 42` + offset por estratégia, 1.000 simulações; bootstrap seed 7, 10.000 resamples, IC 90%). A única parte "ao vivo" da Fase 4 é a coleta; a validação é reavaliação em lote sobre snapshots congelados.
- **Laboratório (`learning/lab.py`):** reutilizado, com a extensão aditiva do segmento `forward` no vocabulário de segmentos e das chaves `bootstrap_status/n_months/reason` no `result_summary` (constante de código, não contrato).
- **Contexto (`learning/context.py`, ctx-v1):** reutilizado sem mudança — ADX 14 Wilder, limiar 25, vol realizada 20 log-retornos, volume/SMA20. Mudança exigiria `ctx-v2` com aprovação; contextos antigos continuam válidos sob `ctx-v1`.
- **Monitor / evolução / simulação (`learning/`):** reutilizados com as extensões desenhadas em §4.6–§4.7. A evolução continua Nível 2 (só propõe).
- **Memória / governança / biblioteca (`core/`):** reutilizadas sem alteração. Os métodos de escrita para todo o ciclo já existem; a Fase 4 usa os mesmos escritores e leitores.

### 2.4 O que a Fase 4 NÃO cria

- Nenhuma tabela de preços por candle no banco (a memória é trilha de auditoria, não data warehouse — a prova é o hash do lote, §4.2.4).
- Nenhum conector de corretora, nenhuma ordem, nenhum modo de execução real.
- Nenhuma estratégia nova e nenhuma alteração de parâmetro de estratégia existente. Hipóteses novas chegam só por pré-registro (§4.3) ou por proposta da evolução (Nível 2).
- Nenhuma integração com `risk/`.

---

## 3. Contratos e dados

### 3.1 Contratos existentes — o que muda e o que não muda

- **C1–C15 (contratos congelados da Fase 1/2): não mudam.** Nenhum campo é adicionado, removido ou renomeado em contrato existente. A única exceção em discussão é o enum de `action` em C6 (§4.8.2) — e a recomendação deste desenho é **não mudar**: a decisão forward viaja em `evidence_summary` + `risk_note`, sem tocar no contrato.
- **Emendas aditivas (não são mudanças de contrato):**
  - Vocabulário de segmentos ganha `forward` (além de `desenvolvimento`, `validacao`, `holdout`). O laboratório continua recusando `holdout`.
  - Novo dataclass congelado `BootstrapOutcome` (em `core/contracts.py`, aditivo): `status` (`ok` | `sem_trades` | `poucos_meses` | `entrada_invalida`), `n_months`, `reason`, `result` (só quando `status == "ok"`).
  - `result_summary` do `ExperimentRecord` ganha as chaves `bootstrap_status`, `bootstrap_n_months`, `bootstrap_reason` (extensão de `_SUMMARY_KEYS`, constante de código).
  - `EvaluationRecord` ganha `data_manifest_ref` obrigatório — o manifesto do histórico congelado ou o `batch_id`/manifesto forward. Avaliação sem referência de dados é inválida (mesmo padrão do `Costs` obrigatório, Fase 1 D9).
- **Decisão humana pendente:** se o Atlas preferir ampliar o enum de `action` em C6 para incluir os três resultados do seletor, isso é mudança de contrato + migração documentada + aprovação explícita. Registrado como pendente (§9.3).

### 3.2 Pré-registro forward (contrato de hipótese)

Ver §4.3. Em resumo: um pré-registro é um `HypothesisRecord` (C5) completo antes de qualquer teste, com `hypothesis_id`, statement falsificável, estratégia congelada por hash, ativos/timeframes, regimes esperados, período de validação (fora do holdout), método, custos com versão, métricas e critérios de aprovação/reprovação. O laboratório relê o registro armazenado por `hypothesis_id` e compara campo a campo; divergência = recusa com registro da tentativa negada.

### 3.3 Sinais e operações simuladas — sem misturar com backtest

- Sinais e trades forward são registrados nas **mesmas tabelas** (`experiments`, `trades`, `evaluations`) com `segment="forward"` — e nunca nas tabelas de desenvolvimento. A separação é por segmento, testada por regressão: nenhuma função de backtest/walk-forward/R1/bootstrap aceita um DataFrame cuja origem seja forward.
- A agregação de trades é por **escopo no experimento forward mais recente por combinação** (mudança obrigatória do motor da Fase 3 — sem ela, snapshots cumulativos duplicariam trades).
- Posição aberta no corte da janela: liquidação hipotética, como no backtest, sinalizada em `result_summary` (`corte_liquidacao_forcada`).
- Rodadas sem trades são experimentos válidos e registrados (não são falha, não são ausência de registro).

### 3.4 Custos, taxas, spread e slippage — congelados antes dos experimentos

- Os custos são uma versão imutável (`forward_costs_v1`), registrada em `forward_decisions` e em `config/forward_costs_v1.json`, com fonte da estimativa e data de congelamento. Qualquer mudança cria `v2` e re-rotula as avaliações subsequentes; avaliações citam a versão de custos usada (campo obrigatório). Nenhum experimento forward roda sem versão de custos declarada.
- Valores propostos (a confirmar por decisão humana, §9.3):

| Mercado | `fee_pct` (por lado) | `slippage_bps` (por execução) | Fonte / justificativa |
|---|---|---|---|
| Cripto (BTC, ETH) | 0,001 (0,1%) | 5 bps | Idênticos a EXP-1/EXP-2 e `LabConfig` — continuidade e comparabilidade direta com o backtest |
| B3 ações (PETR4, VALE3) | 0,0005 (0,05%) | 10 bps | Corretagem zero + emolumentos B3 (~0,03%, **a confirmar**); slippage dobrado: spread maior, leilão e menor profundidade em 1d |
| FIIs (HGLG11, MXRF11) | 0,0005 (0,05%) | 10 bps | Mesmo racional de B3; FIIs têm liquidez menor e negociação concentrada — 10 bps é conservador |

- **Spread não é modelado separadamente.** O `close` é o preço de execução e o slippage absorve o spread (e o efeito de leilão no fechamento B3). Simplificação **documentada** no congelamento de custos, com a ressalva de que o close de 1d B3 pode não ser executável ao preço de fechamento — os 10 bps são a provisão para isso. Se no futuro houver dados de spread (book), cria-se `v2` com modelo explícito.
- **Proventos (B3/FIIs) — ponto em aberto, default proposto:** séries B3/FIIs forward usam preços **ajustados por proventos** (Yahoo `adjusted=True` na primária); quando o fallback Brapi entregar `price_only`, a avaliação é marcada `proventos=price_only` e **não é comparável** com avaliações ajustadas até que os proventos do período sejam lançados como eventos separados. FIIs distribuem rendimento mensal — ignorar proventos subestima o retorno total sistematicamente. Misturar ajustado e não-ajustado na mesma série é proibido.
- **Sensibilidade:** toda avaliação forward do patamar estatístico é acompanhada de uma linha de sensibilidade — resultado com custos zerados vs. custos congelados. Se o veredito depende dos custos para existir, isso é declarado no relatório.

---

## 4. Subfases

### 4.1 Preparação e congelamento

#### 4.1.1 Gate de integridade G4.1 — nada de experimento antes de passar

O gate é um script (`scripts/verificar_preparacao_fase4.py`, stdlib, `exit 0 = pronto`), e falha fechado: qualquer item reprovado bloqueia 4.2+. Itens, nesta ordem:
1. **Git:** `git rev-parse HEAD` registrado no relatório de preparação; `git status --porcelain` vazio. O commit testado é o commit congelado — nunca "o código atual, seja ele qual for".
2. **Suíte:** execução completa com log bruto gravado em `evidencias/suite_<AAAAMMDD_HHMMSS>_<commit-curto>.txt` (versionado no repo). Exigência: 580/580 + legacy 14/14, ou o número vigente após as correções de 4.1 (o número novo passa a ser o piso, registrado no relatório — nunca afirmado de memória).
3. **Banco:** cópia via API online de backup (A3, nunca cópia de arquivo com WAL aberto); `PRAGMA integrity_check` = `ok`; `PRAGMA foreign_key_check` sem violações; `verify_integrity()` com veredito `ok`. Contagem **dupla** impressa: linhas nas 15 tabelas append-only **e** total nas 17 tabelas. A convenção "linhas = 15 tabelas" está declarada em `docs/CONVENCOES_CONTAGEM.md`, criado nesta subfase.
4. **Cadeia e checkpoints:** último checkpoint presente na cadeia; manifesto confere com o espelho (`mirror_sha256` incluído); atestação da âncora **regenerada automaticamente** — se `docs/PROVA_ANCORA_EXTERNA.md` estiver desatualizada em relação ao checkpoint corrente, o gate falha (corrige D2/I7, violado na publicação de `67a164b8`).
5. **Biblioteca:** as 3 versões registradas com os estados atuais conferidos contra o log `strategy_states` (nunca contra cache): `trend_rsi v1.0.0` REPROVADA, `macd v1.0.0` EM INVESTIGACAO, `trend_rsi_breakout v2.0.0` REPROVADA. Nenhuma transição pendente sem `ApprovalRecord`.
6. **Ponto de partida do bootstrap (Q4):** o relatório de preparação lista explicitamente as 9 avaliações com IC `null` (com `n_months` e motivo) e as 6 com IC (hoje todas com `ci_low < 0`). Nada sobre bootstrap é assumido — é listado.
7. **Congelamento forward confirmado (4.2.1.2):** os 7 instantes de congelamento conferidos contra os manifestos JSON de `storage/history_4y/` (campo `period_end`) antes da primeira coleta. **Resolução registrada:** o último contexto no banco é 2025-12-06 (fim da janela de desenvolvimento, não o congelamento) — o congelamento vem dos manifestos dos arquivos de 4 anos, não do banco.

#### 4.1.2 O que é congelado e onde

| Item | Onde é registrado | Identidade |
|---|---|---|
| Versão de estratégia (regra + parâmetros) | `strategy_versions` (C12): `rule_text`, `parameters` (FrozenDict), `signal_fn`, `git_commit` | `(strategy_name, version)` + `record_hash` da linha |
| Critérios do seletor | Constantes em `learning/selector.py`, versão `criterios-v1` + hash do arquivo no relatório de congelamento | `criterios-v1`, `sha256(selector.py)` |
| Critérios forward (A1–A12, R1–R4) | Constantes no módulo forward, versão `criterios-forward-v1` + hash no relatório | `criterios-forward-v1` |
| Limiares do monitor | Constantes em `learning/monitor.py`, versão `monitor-v1` | `monitor-v1`, `sha256(monitor.py)` |
| Contexto | `features_version = "ctx-v1"` (congelado desde a Fase 3) | `ctx-v1` |
| Custos | `Costs(fee_pct, slippage_bps)` por avaliação + `forward_costs_v1` | valores + `experiment_id` |
| Congelamento forward | `docs/FREEZE_FORWARD_v1.json` (gerado por script a partir dos manifestos, nunca digitado à mão) | `sha256` do documento |
| Documento de congelamento | `docs/FASE4_CONGELAMENTO_<exec>.md` + JSON canônico com `git_commit`, `sha256` de cada arquivo de estratégia, hash do manifesto, contagens do banco | `sha256` do próprio documento, citado no manifesto do pacote |

**Regra de mudança:** qualquer alteração de parâmetro, regra, limiar ou critério cria **nova versão** (`nova_versao`, escopo de governança, aprovação humana vinculada, consumo único). Nunca se edita um valor congelado em vigor. Mudança de limiar do seletor/monitor exige nova versão de critérios e re-avaliação das combinações afetadas — nunca aplicação retroativa a avaliações já gravadas.

#### 4.1.3 Correção B5 dentro de 4.1 (defeito real do diagnóstico)

B5 — o motor afirma "com evidência de vantagem" sem intervalo de confiança — é corrigido **nesta subfase**, antes de qualquer experimento, com teste de regressão e registro. Sem reescrever aprendizados gravados (a memória é append-only; reescrita é proibida):

1. **`strategies/bootstrap.py` — erros tipados (compatível com o existente).** Duas subclasses de `ValueError` (o genérico continua capturável, nenhum chamador existente quebra): `BootstrapMesesInsuficientes` (carrega `n_months`) e `BootstrapEntradaInvalida` (listas vazias ou tamanhos diferentes, ou `ci` fora de (0,1)). Nenhuma outra mudança: seed 7, 10.000 resamples, IC 90%, blocos por mês de entrada.
2. **`learning/adapters.py` — distinguir as causas, sem silêncio.** Nova função `bootstrap_eval_detailed(...) -> BootstrapOutcome` (dataclass congelado aditivo em `core/contracts.py`): `status` (`ok` | `sem_trades` | `poucos_meses` | `entrada_invalida`), `n_months`, `reason` (ex.: `"poucos_meses: n_months=4 < 12"`), `result` (só quando `status == "ok"`). `bootstrap_eval` é mantida como wrapper fino, marcada "não usar em código novo". `bootstrap_eval_detailed` **nunca** engole `BootstrapEntradaInvalida` em `None`: erro de entrada é erro de programação e levanta — o experimento falha antes de gravar (rollback). Só `sem_trades` e `poucos_meses` produzem `BootstrapOutcome` com `result=None`. Rejeitado: classificar a causa por casamento de string da mensagem do `ValueError` — frágil; a tipagem do erro é o contrato.
3. **`learning/lab.py` — persistir o motivo, sem tocar nos contratos congelados.** `run_experiment` usa `bootstrap_eval_detailed` e estende o `result_summary` com `bootstrap_status`, `bootstrap_n_months`, `bootstrap_reason`. `EvaluationRecord.bootstrap` continua `None` quando ausente (o NULL no banco é preservado como ausência). O `evidence_table` do seletor passa a expor os três campos por linha.
4. **`learning/engine.py::_verdict` — recebe o status do bootstrap.** Nova assinatura: `_verdict(expectancy, profit_factor, bootstrap_status, ci_low)` — os dois últimos **obrigatórios** (sem default que permita esquecer). Vocabulário fechado de três veredictos: (1) `"com evidência de vantagem"` — SOMENTE se expectância > 0 E (PF > 1 ou PF indefinido por ausência de perdas) E `bootstrap_status == "ok"` E `ci_low > 0`; (2) `"sem intervalo de confiança"` — estimativas pontuais positivas mas `bootstrap_status != "ok"`, com o motivo obrigatoriamente no statement; (3) `"sem evidência de vantagem"` — todos os demais casos; quando `status == "ok"` e `ci_low <= 0`, o statement registra que o IC 90% inclui zero ou é negativo.
5. **`_global_confidence`:** checagem explícita de `None`; **proibido `or 0`** para ausência de evidência (I15). Confiança `media` passa a exigir bootstrap `ok` com `ci_low > 0` (mudança deliberada); célula de regime no máximo `media`, declarando "IC global, sem IC próprio".
6. **Testes de regressão (9, obrigatórios):** (a) aprendizado com bootstrap `None` não contém "com evidência de vantagem"; (b) determinismo do bootstrap — seed 7, 10.000 resamples, saída fixada em duas execuções, inclusive em processos separados (M13); (c) `ValueError` de entrada inválida não é convertido em `None`; (d) matriz de `_verdict` nos 3 valores do vocabulário; (e) `bootstrap_eval_detailed` distingue `sem_trades` de `poucos_meses` com `n_months` correto; (f) integridade da cadeia antes/depois da correção; (g) célula de regime sem IC próprio declara "IC global, sem IC próprio"; (h) `media` exige IC positivo; (i) wrapper `bootstrap_eval` continua compatível. **Alerta:** testes existentes que afirmam `media` sem bootstrap positivo mudarão **por desenho** — devem ser enumerados na correção, não ajustados silenciosamente.
7. **Registro da correção sem reescrita:** os 14 aprendizados afetados (6 globais + 8 células de regime) **não são editados**. A correção é registrada como: um novo `LearningRecord` de correção ("errata B5") por aprendizado + um `AnalysisReport` consolidado citando por `learning_id` cada aprendizado afetado, declarando que a afirmação de vantagem é retirada e que os números pontuais (expectância, PF) permanecem como estavam. O texto canônico das erratas é pré-aprovado por humano antes da execução (script one-shot). Os estados da biblioteca não mudam. A errata entra no pacote de auditoria da Fase 4 como evidência de que o defeito foi reconhecido e tratado, não escondido.
8. **Alternativa rejeitada:** corrigir os textos dos aprendizados com UPDATE. Rejeitada porque apagaria a prova de que o motor afirmou vantagem sem IC — exatamente o tipo de reescrita que a cadeia de hashes existe para impedir.

### 4.2 Coleta e validação de dados forward

#### 4.2.1 Definição precisa de "dado forward"

**Decisão D-4.2.1.1 — Dado forward é definido por timestamp, não por momento de coleta.** Um candle é *forward* se e somente se o seu `timestamp` (UTC, tz-aware, convenção da série) for **estritamente maior** que o instante de congelamento da sua série. Candle com `timestamp <= congelamento` é dado histórico (desenvolvimento ou holdout) e **nunca** é forward, mesmo que seja coletado ao vivo hoje.

**Decisão D-4.2.1.2 — Instantes de congelamento (autoridade: os JSONs de manifesto de `storage/history_4y/`, campo `period_end`, verificados em 08/12/2026).** Um candle por série, congelado neste documento e a ser registrado por script em `docs/FREEZE_FORWARD_v1.json` (gerado por script a partir dos manifestos, nunca digitado à mão):

| Série | Timeframe | Fonte do congelado | Congelamento (último candle do arquivo) | `collected_at` do arquivo |
|---|---|---|---|---|
| BTC | 1h | coinbase | **2026-12-06T20:00:00Z** (domingo) | 2026-12-06T21:49:14Z |
| BTC | 1d | coinbase | **2026-12-05T00:00:00Z** (sábado) | 2026-12-06T21:49:17Z |
| ETH | 1d | coinbase | **2026-12-05T00:00:00Z** (sábado) | 2026-12-06T21:49:22Z |
| PETR4 | 1d | brapi | **2026-12-04T03:00:00Z** (sexta-feira) | 2026-12-06T21:56:46Z |
| VALE3 | 1d | brapi | **2026-12-04T03:00:00Z** (sexta-feira) | 2026-12-06T21:56:47Z |
| HGLG11 | 1d | yahoo | **2026-12-04T13:00:00Z** (sexta-feira) | 2026-12-06T21:56:48Z |
| MXRF11 | 1d | yahoo | **2026-12-04T13:00:00Z** (sexta-feira) | 2026-12-06T21:56:49Z |

**Decisão D-4.2.1.3 — Regra de rejeição.** Todo candle candidato a forward passa por um portão único, antes de qualquer uso: se `timestamp <= congelamento_da_série`, **rejeitar** (não armazenar como forward, não usar, registrar a rejeição no log da coleta com série, timestamp e motivo `antes_ou_no_congelamento`). A comparação usa o `timestamp` UTC canônico armazenado. Exceção de convenção, só para B3 1d: Brapi marca o pregão às 03:00 UTC (00:00 BRT) e o Yahoo às 13:00 UTC — a *identidade do pregão* é a data em `America/Sao_Paulo`, não o instante UTC. Na comparação com o congelamento e na deduplicação, um candle B3 1d é identificado por `(símbolo, data_pregao_SP)`; dois candles de fontes diferentes com a mesma `data_pregao_SP` são o **mesmo** pregão, e vale o primeiro aceito. O `timestamp` UTC original da fonte é sempre preservado no registro.

**Decisão D-4.2.1.4 — Sobreposição com o fim do holdout: não existe, por construção.** O holdout cobre dez/2025–dez/2026 e os arquivos congelados terminam no fim dessa janela (04–06/dez/2026, conforme a série). Como o congelamento é o último candle do arquivo, e o holdout termina no último candle do arquivo, **todo candle forward é posterior ao fim do holdout em sua série**. Consequências: (a) não há "zona cinzenta" de calendário — a fronteira é um instante por série, não uma data redonda; (b) as séries congelam em instantes **diferentes** — não existe um único "início do forward" global, e nenhum relatório pode afirmar um; cada série tem seu próprio marco; (c) o intervalo entre o congelamento e hoje (08/12/2026) — pregões B3 de 07/dez e 08/dez e candles BTC 1h de 06/dez 21:00 em diante — é **forward recuperável**: candles com `timestamp > congelamento` coletados agora pela API (backfill do passado recente) contam como forward, pois o critério é o timestamp. Eles são marcados com proveniência `backfill` (coletado após o fechamento + atraso) em oposição a `ao_vivo` (coletado dentro da janela de coleta regular) — a distinção é de proveniência, não de elegibilidade; (d) **nenhum** candle forward pode ser usado como aquecimento (warm-up) de backtest nem entrar no laboratório de desenvolvimento — o aquecimento de avaliações forward usa **somente** o histórico congelado pré-freeze, no mesmo padrão de `strategies/holdout.py:prepare_segment` (indicadores calculados sobre `[início − warm-up, fim]`, sem avaliar os candles de aquecimento).

**Justificativa.** Definir forward por timestamp elimina qualquer ambiguidade de calendário e torna a fronteira verificável por máquina (um `assert` por candle). Definir por momento de coleta seria falsificável: um candle antigo recoletado hoje pareceria "novo". A assimetria por série é um fato dos arquivos, não uma escolha — escondê-la atrás de uma data única global criaria rejeições erradas.

**Alternativas rejeitadas.** (i) *Congelamento único global em 2026-12-06T20:00Z para todas as séries*: rejeitada — descartaria candles B3/cripto-1d legítimos entre 04 e 06/dez e trataria como forward candles BTC 1h de 05/dez que estão dentro do holdout. (ii) *Forward definido como "coletado após 08/12/2026"*: rejeitada — um candle de 07/dez coletado em 09/dez seria forward pelo critério errado e histórico pelo certo; e um candle antigo recoletado passaria. (iii) *Reabrir o fim do holdout para alinhar as séries*: rejeitada — proibido pela missão (holdout permanentemente fechado).

#### 4.2.2 Fontes por série, frequência de coleta e falhas

**Decisão D-4.2.2.1 — Fontes (herdadas da Etapa 2, sem troca).** Cripto (BTC 1h, BTC 1d, ETH 1d): **Coinbase**, única fonte; sem fallback automático para cripto — se a Coinbase falhar, registra-se lacuna. B3/FIIs (PETR4, VALE3, HGLG11, MXRF11, 1d): **Yahoo primária → Brapi fallback** (ordem já implementada em `data/collector.py:collect`; Stooq segue descartado — exige verificação por JavaScript, 06/12/2026). O token Brapi vive no Secure Vault (`custom.brapi`); a coleta nunca registra, imprime ou versiona o token.

**Decisão D-4.2.2.2 — Frequência e agendamento (sem depender de presença humana).** A coleta roda por **agendador do ambiente (cron)**, executando um script de coleta por série, sem interação humana e sem depender do navegador do usuário:

| Série | Cadência | Janela de coleta | Regra de fechamento |
|---|---|---|---|
| BTC 1h | a cada 30 min, no minuto 05 e 35 | contínua, 24/7 | só candles com `timestamp <= agora − 1h` (intervalo fechado); o candle da hora corrente **nunca** é usado |
| BTC 1d, ETH 1d | 1×/dia, 00:10 UTC | após 00:00 UTC | só o candle do dia anterior, fechado à 00:00 UTC |
| PETR4, VALE3, HGLG11, MXRF11 (1d) | 1×/dia, 22:00 UTC (19:00 BRT) | após o fechamento da B3 | só o pregão do dia, fechado; em dia sem pregão (fim de semana/feriado) a ausência é **esperada**, não é lacuna |

Cada execução de coleta produz um **manifesto de execução versionado por execução** (`coleta_<serie>_<execucao_n>_<timestamp>.json`, nunca sobrescrito): `execucao_n`, série, fonte usada, `coletado_em`, candles novos aceitos, rejeitados, em quarentena, lacunas detectadas, duração, e uma linha final de veredito (`ok` / `parcial` / `falha`) sem traceback (evidência nunca termina em traceback sem explicação — I4).

**Decisão D-4.2.2.3 — Retry.** Por execução: até 3 tentativas por fonte, com espera exponencial (5 s, 30 s, 120 s) e respeito a `Retry-After` quando presente (Yahoo 429). Entre execuções: a próxima execução regular tenta novamente os intervalos em falta (backfill automático dos candles com `timestamp > congelamento` ainda ausentes). Limite: nenhuma tentativa de backfill pode reescrever um candle já aceito.

**Decisão D-4.2.2.4 — Falha de fonte: lacuna registrada, nunca preenchimento artificial.** Se primária e fallback falharem (ou a Coinbase falhar): (a) nenhum dado é inventado, interpolado, copiado de outra série ou repetido do candle anterior; (b) registra-se uma **lacuna** (`forward_gaps`) com série, intervalo esperado, motivo e tentativas; (c) a avaliação forward posterior declara a cobertura (candles aceitos / candles esperados) e a lacuna consta no relatório; (d) a coleta seguinte retenta o intervalo como backfill. Yahoo instável (429, volume zero no último candle) e token Brapi expirado são os modos de falha esperados, não exceções: o relatório de saúde da coleta os lista como estado, não como surpresa.

**Alternativas rejeitadas.** (i) *Coleta contínua por websocket/streaming*: rejeitada — complexidade e custo operacional sem benefício para granularidades 1h/1d; polling agendado basta e é auditável. (ii) *Preencher lacunas por interpolação*: rejeitada — dado inventado contamina todas as métricas a jusante e é indetectável depois. (iii) *Fallback de cripto para outra exchange (ex.: Binance)*: rejeitada — proibição expressa (sem Binance API); e trocar de fonte no meio da série quebra a comparabilidade dos preços.

#### 4.2.3 Validação de cada candle/lote antes de uso

Portão único, aplicado na ordem abaixo, a **cada candle candidato** (inclusive backfill) antes de armazenamento como forward. A ordem importa: um candle só avança ao próximo teste se passar no anterior. Toda decisão (aceito / rejeitado / quarentena) é registrada com série, timestamp, fonte, motivo e hash do lote.

| # | Teste | Regra | Destino se falhar |
|---|---|---|---|
| V1 | Timestamp presente e parseável (UTC, tz-aware) | sem timestamp válido, sem identidade | **Rejeitar** (`timestamp_invalido`) |
| V2 | Vazamento de futuro | `timestamp > agora + 60 s` (tolerância de relógio) | **Rejeitar** (`timestamp_futuro`) |
| V3 | Congelamento | `timestamp <= congelamento_da_série` | **Rejeitar** (`antes_ou_no_congelamento`) |
| V4 | Candle fechado | intervalo do candle já terminou (`timestamp + granularidade <= agora`) | **Aguardar** (não é rejeição nem quarentena: o candle incompleto fica fora do lote e é retentado na próxima execução) |
| V5 | OHLC estrutural | `open, high, low, close > 0` e finitos; `low <= open <= high`; `low <= close <= high`; `high >= low` | **Rejeitar** (`ohlc_invalido`) |
| V6 | Volume | `volume >= 0` e finito | `volume < 0` → **Rejeitar** (`volume_negativo`). `volume == 0` em candle fechado → **Quarentena** (`volume_zero`) com flag, nunca aceito silenciosamente (preferência registrada do Atlas, 06/12/2026) |
| V7 | Duplicado | mesmo `(série, timestamp)` — ou mesma `data_pregao_SP` para B3 1d — já aceito | valores idênticos → **deduplicar silenciosamente** (contar como `duplicado_identico`). Valores divergentes → **Quarentena** (`duplicado_conflitante`): o aceito permanece, o divergente vai para quarentena com os dois valores e hashes; nunca sobrescrever |
| V8 | Continuidade / lacuna | `timestamp` esperado na sequência (1h ou 1 pregão) ausente | não é falha do candle: registra-se **lacuna** (`forward_gaps`) e o lote segue; a avaliação declara a cobertura |
| V9 | Descontinuidade de preço | variação do close vs. candle anterior aceito além do limiar de alerta (proposto: ±30% em 1h cripto; ±25% em 1d — **a confirmar por decisão humana**) | **Aceitar com flag** (`salto_de_preco`, para revisão humana posterior). Não rejeitar: crashes reais existem — o próprio histórico congelado tem BTC 1d caindo de 52.753 para 45.442 (−14%) em 04/dez/2026 e ETH −12% no mesmo período |

**Decisão D-4.2.3.1 — Rejeição vs. quarentena.** *Rejeitar* = impossibilidade estrutural (V1, V2, V3, V5, V6-negativo): o dado não pode ser verdadeiro; descarta-se com registro. *Quarentena* = dado possível mas suspeito (V6-zero, V7-conflitante): o dado fica retido fora do conjunto avaliável, com registro completo, aguardando decisão humana documentada; a quarentena nunca alimenta avaliação, e a decisão humana (aceitar com justificativa ou rejeitar) é ela própria um registro append-only em `forward_decisions`. *Aguardar* (V4) não é punição: é o estado normal do candle em formação.

**Decisão D-4.2.3.2 — Validação de lote.** Além do candle, o lote (uma execução de coleta) é validado como unidade: (a) todos os candles do lote têm a mesma série, timeframe e fonte declarada; (b) nenhum candle do lote viola V1–V6; (c) o lote recebe `batch_id` (UUID), `sha256` do conteúdo canônico (JSON canônico, mesma convenção de `core/contracts.py:canonical_json`) e contagem de candles; (d) lote com qualquer candle em quarentena é armazenado como **parcial**: os candles válidos entram, os em quarentena ficam retidos, e o manifesto do lote declara ambos. Lote nunca é "meio aceito" sem declarar o que ficou de fora.

**Decisão D-4.2.3.3 — O que é registrado em cada caso.** Rejeição: série, timestamp, fonte, teste que falhou (V1–V6), valores recebidos, `batch_id`, `coletado_em`, hash do lote. Quarentena: o mesmo, mais os valores conflitantes (V7) ou o flag (V6) e o estado `aguardando_decisao`. Lacuna: série, intervalo esperado, motivo, tentativas feitas. Aceitação: série, timestamp, fonte, `batch_id`, `coletado_em`, hash do lote. Todos os registros vão para as tabelas novas de §4.2.4 e para o manifesto de execução versionado.

**Decisão D-4.2.3.4 — Regra de ouro da validação.** Nenhum candle forward entra em avaliação sem ter passado por V1–V9 e sem um `batch_id` com hash verificável. O seletor e o laboratório só leem candles aceitos; qualquer caminho que leia dados forward deve exigir o manifesto do lote. Falha fechada, como o critério 1 do seletor.

**Alternativas rejeitadas.** (i) *Rejeitar candles com salto de preço*: rejeitada — apagaria crashes reais. (ii) *Aceitar volume zero com flag silenciosa*: rejeitada — viola a preferência registrada do Atlas e esconde falha de fonte. (iii) *Corrigir OHLC inválido (ex.: trocar high/low)*: rejeitada — "correção" de dado de mercado é invenção; rejeita-se.

#### 4.2.4 Rastreabilidade

**Decisão D-4.2.4.1 — Três camadas de rastreabilidade, nenhuma alterando tabelas existentes.** Ver §2.2 para as 4 tabelas novas. O manifesto de checkpoint ganha o campo `tables_covered` por checkpoint (cobertura explícita, nunca implícita — M6/D8).

**Decisão D-4.2.4.2 — O que fica no arquivo e o que fica no banco.** O **conteúdo** (candles) vive em arquivos versionados (§4.2.5); o banco guarda **proveniência em nível de lote**, não candle a candle: `batch_id`, hash do lote, intervalo, contagens, fonte e `coletado_em`. Justificativa: (a) a memória é trilha de auditoria, não data warehouse — 8.760 candles/ano só de BTC 1h como linhas individuais inchariam a cadeia de hashes e os checkpoints sem agregar prova (a prova é o hash do lote); (b) o hash do lote amarra o arquivo ao banco: qualquer cópia do arquivo pode ser verificada contra o `sha256_lote` registrado; (c) o padrão já existe — o `SeriesManifest` (C1) registra manifesto/qualidade por série, não por candle.

**Decisão D-4.2.4.3 — Identificação do lote.** `batch_id` UUID v4 por execução de coleta e série; o manifesto de execução (`coleta_<serie>_<execucao_n>_<timestamp>.json`) carrega o mesmo `batch_id` e o `sha256_lote`. O manifesto é gerado **por script** a partir dos dados coletados (nunca escrito à mão), e o script **falha** se um arquivo citado não existir. O hash do lote é calculado no mesmo momento da escrita do arquivo (o sha256 do snapshot deve corresponder ao arquivo enviado, sem divergência de momento — I5).

**Alternativas rejeitadas.** (i) *Adicionar colunas às 15 tabelas existentes*: rejeitada — quebra hashes (Fase 2, I2/I3). (ii) *Uma linha por candle no banco*: rejeitada — custo de cadeia e de checkpoint sem ganho de prova. (iii) *Rastreabilidade só em arquivos, sem banco*: rejeitada — o banco é a única trilha que sobrevive a perda de arquivos e que o auditor verifica por `verify_integrity()`; arquivo sem amarração no banco é alegação, não prova.

#### 4.2.5 Armazenamento dos dados forward e separação do backtest

**Decisão D-4.2.5.1 — Onde vivem.** `storage/forward/<fonte>/<SIMBOLO>_<tf>_forward.csv` (série acumulada, só candles aceitos, ordenada, deduplicada) + um arquivo imutável por lote `storage/forward/<fonte>/lotes/<SIMBOLO>_<tf>_<batch_id>.csv` + manifesto JSON por lote. O arquivo acumulado é **derivado** dos lotes (regenerável a partir deles); os lotes são a fonte de verdade. Cada lote é imutável: nunca editado, nunca sobrescrito.

**Decisão D-4.2.5.2 — Versionamento em git (exceção explícita ao `.gitignore`).** `storage/forward/` é versionado (exceção documentada no `.gitignore`: `storage/*` ignorado, `!storage/forward/` incluído), com os manifestos JSON sempre commitados junto. Justificativa: (a) o diagnóstico (D3/I11) mostrou que evidência fora do git não chega ao auditor e não sobrevive a perda da máquina; (b) o volume é pequeno (~15 mil candles/ano nas 7 séries; BTC 1h ~8,7 mil linhas/ano, ≈ 600 KB/ano); (c) os hashes no banco permitem verificar qualquer cópia, mas só o versionamento garante que a cópia exista. Os arquivos do holdout (`storage/history_4y/`) **não** entram em pacotes forward (o "holdout fechado" não se sustenta se ele é distribuído junto — I6). **Decisão humana pendente:** confirmar a exceção ao `.gitignore` e a retenção dos lotes.

**Decisão D-4.2.5.3 — Separação total do laboratório de backtest.** Três barreiras, em camadas: (1) **física**: o backtest e o laboratório (`strategies/`, `learning/lab.py`) leem **somente** `storage/history_4y/` e `storage/history/` — os carregadores de dados recebem uma lista permitida de diretórios e **recusam** qualquer caminho sob `storage/forward/`; (2) **contratual**: todo `EvaluationRecord` cita `data_manifest_ref` (§3.1); avaliação sem referência de dados é inválida; (3) **verificação**: um teste de regressão afirma que nenhuma função de backtest/walk-forward/R1/bootstrap aceita um DataFrame cuja origem seja forward — a separação é testada, não apenas documentada. O warm-up de avaliações forward usa o congelado pré-freeze (§4.2.1.4), e esse é o **único** fluxo permitido entre os dois mundos — unidirecional (histórico → aquecimento de forward), nunca o inverso.

**Decisão D-4.2.5.4 — Correção de candle já aceito (revisão da fonte).** Fontes revisam candles (Yahoo ajusta histórico por proventos; Brapi corrige). Regra: **imutabilidade** — o candle aceito nunca é editado. Se a fonte devolver valor diferente para um timestamp já aceito, o novo valor vai para **quarentena** como `correcao_fonte` (V7-conflitante), com os dois valores e hashes; a decisão humana (manter o original ou aceitar a correção como novo registro versionado) é registrada em `forward_decisions`. A série acumulada, se corrigida por decisão, ganha uma nova versão do arquivo (nunca edição silenciosa) e o manifesto declara a correção.

**Alternativas rejeitadas.** (i) *Forward no mesmo diretório/arquivo do histórico, com flag*: rejeitada — mistura os mundos no mesmo artefato e um único `load` errado contamina o backtest. (ii) *Só banco, sem arquivos*: rejeitada — o banco guarda proveniência, não séries temporais. (iii) *Sobrescrever o candle quando a fonte corrige*: rejeitada — destrói a reprodutibilidade e viola o princípio append-only.

#### 4.2.6 Insuficiência de dados: reconhecer e aguardar

**Decisão D-4.2.6.1 — O sistema reconhece e aguarda; não conclui antes da hora.** A validação forward tem três patamares, pré-registrados antes da primeira coleta, e o código falha fechado em cada um (nenhum veredito acima do patamar atingido). Os patamares mapeiam para os estágios de evidência F0–F3 do motor (§4.4.5):

| Patamar | Condição (por série/timeframe) | O que é publicado | O que é proibido |
|---|---|---|---|
| **0 — Operacional** (F0) | coleta ativa, ≥ 1 lote aceito | boletim de saúde dos dados: cobertura, lacunas, fonte, candles coletados, quarentenas | qualquer afirmação sobre estratégia |
| **1 — Descritivo** (F1) | ≥ 30 candles forward aceitos **e** ≥ 30 dias de cobertura (o que ocorrer por último) | relatório descritivo mensal: paper trades (sinais que *teriam* ocorrido), retornos brutos e líquidos, sem métricas de significância, rotulado "descritivo, sem validade estatística" | qualquer palavra de vantagem, aprovação, "evidência" ou recomendação |
| **2 — Estatístico** (F2→F3) | ≥ 12 meses distintos de entrada (bootstrap `MIN_MONTHS = 12`) **e** ≥ 30 trades global / ≥ 30 por célula de regime **e** `ci_low > 0` | avaliação completa com bootstrap, R1 e métricas; só aqui um veredito pode existir | afirmar vantagem com `bootstrap_ci_low = None` ou `<= 0` |

**Decisão D-4.2.6.2 — Consequência temporal honesta.** Meses de entrada são meses de calendário: 12 meses distintos exigem **12 meses de relógio**, qualquer que seja o timeframe — BTC 1h não "acelera" o bootstrap. Para as séries 1d, 12 meses ≈ 252 pregões (B3) / 365 dias (cripto). Portanto **o primeiro veredito estatisticamente válido de forward não pode existir antes de ~dez/2027**. Isso é declarado no documento de arquitetura e em todo boletim, não escondido. O patamar 1 existe justamente para que o ano de espera produza publicação útil (saúde dos dados + descritivo) sem produzir falsa conclusão.

**Decisão D-4.2.6.3 — O que é publicado enquanto aguarda.** Mensalmente, um **boletim de dados forward** (ordem resistente a corte: veredito de dados e números centrais na primeira página): (a) cobertura por série (aceitos/esperados, %); (b) lacunas abertas e resolvidas; (c) fonte em uso por série e trocas de fallback; (d) quarentenas pendentes; (e) contagem de candles e `batch_id`s do mês com hashes; (f) a partir do patamar 1, o descritivo de paper trades. Convenção de contagem declarada num só lugar: "candles" = candles fechados aceitos; lacunas e quarentenas nunca contam como candles; cobertura = aceitos / esperados no período.

**Decisão D-4.2.6.4 — Anti-conclusão prematura (trava de processo).** Além das travas de código (seletor critério 1 já falha fechado), o relatório descritivo (patamar 1) carrega um carimbo fixo — "SEM VALIDADE ESTATÍSTICA — NÃO APROVA ESTRATÉGIA" — e o motor de aprendizado **não** gera aprendizados do tipo "com evidência de vantagem" a partir de dados forward abaixo do patamar 2 (a correção do B5, feita na 4.1, aplica-se aqui por desenho: `_verdict` recebe o status do bootstrap e nunca afirma vantagem sem IC; o motivo da ausência — `sem_trades` vs. `< 12 meses: n_months = k` — é registrado).

**Alternativas rejeitadas.** (i) *Reduzir `MIN_MONTHS` para 6 para "acelerar"*: rejeitada — o corte de 12 existe porque abaixo dele o IC colapsa e o critério "limite inferior > 0" passaria trivialmente; baixar o corte é fabricar significância. (ii) *Usar os 12 meses do holdout como "meses de entrada" do forward*: rejeitada — é exatamente o vazamento que a missão proíbe. (iii) *Publicar só quando houver veredito*: rejeitada — um ano de silêncio esconde falhas de coleta; o boletim mensal de dados é o que prova que o sistema está vivo e honesto.

### 4.3 Pré-registro de hipóteses

#### 4.3.1 Conteúdo obrigatório do pré-registro

Um pré-registro é um `HypothesisRecord` (C5) completo **antes** de qualquer teste (`preregistered_at` anterior a qualquer `experiment_id` que o cite). Campos obrigatórios, sem exceção:

- **Identificação:** `hypothesis_id` (UUID), título, `statement` falsificável no formato "Em <escopo>, <efeito> quando <condição>, medido por <métrica>", `origin` (`motor` | `humano`).
- **Estratégia congelada:** `(strategy_name, strategy_version)` existente em `strategy_versions`, com `record_hash` da linha e `git_commit`.
- **Ativos/timeframes:** símbolos e timeframes exatos (ex.: `MACD v1.0.0`, `BTC`, `1h`).
- **Condições de entrada/saída:** referência à regra registrada (`rule_text` + `parameters` congelados) — o pré-registro não reescreve a regra, aponta para ela por hash.
- **Regimes esperados:** regimes `ctx-v1` onde se espera vantagem (`tendencia` / `consolidacao` / `indefinido`), ou "global, sem afirmação por regime".
- **Período de validação:** datas exatas de início e fim, **fora da janela do holdout** e fora dos dados usados para formular a hipótese (validação forward). Fonte dos dados, `collected_at` e manifesto da série (regra do Atlas: origem e horário de cada cotação registrados; volume zero sinalizado como inconsistência, nunca tratado como dado válido).
- **Método:** `walk_forward_lab` (padrão) ou `backtest`, com `warm_up`, `family_m` declarado **antes** (tamanho da família controlada: 2m), custos (`fee_pct`, `slippage_bps`) com versão (`forward_costs_v1`).
- **Métricas:** expectância líquida, PF, win rate, drawdown máximo, Calmar, R1 (p bruto + correção), bootstrap (IC 90%, seed 7, 10.000 resamples, `n_months`).
- **Critérios de aprovação/reprovação:** os critérios forward A1–A12 / R1–R4 (§8), com limiares numéricos explícitos — e o critério de reprovação (evidência suficiente contra: IC todo negativo, PF < 0,8, drawdown ≥ 50%, ou falha consistente em todos os blocos).

#### 4.3.2 Validação contra o armazenado (lição da Fase 3)

O laboratório, ao executar um experimento, **relê o `HypothesisRecord` do banco por `hypothesis_id`** e compara campo a campo (statement, estratégia/versão, período, método, custos, `family_m`, critérios) com o pedido de execução. Divergência em qualquer campo = recusa com erro explícito e registro da tentativa negada; o experimento não roda. A validação é contra a linha armazenada (com seu `record_hash`), nunca contra o objeto recebido pelo chamador — a lição da Fase 3 é que o objeto recebido pode divergir do que foi pré-registrado sem ninguém notar.

O `ExperimentRecord` grava `hypothesis_id` **e** o hash canônico do pré-registro (`canonical_json` do statement + critérios) em `result_summary_json`, de modo que qualquer auditor pode recomputar e conferir que o experimento testou exatamente o que foi pré-registrado.

#### 4.3.3 Impedimento de modificação silenciosa

- O pré-registro nunca é editado: não existe UPDATE em `hypotheses`. Mudar qualquer campo depois de observar resultados exige **nova hipótese** (novo `hypothesis_id`, novo `preregistered_at`), e a antiga recebe um evento de estado (`refutada` ou substituída, com aprovação de escopo `mudanca_estado_hipotese` e o motivo registrado).
- Resultados observados não podem alterar critérios: re-executar com critérios diferentes é um experimento distinto, com pré-registro distinto, e o relatório deve declarar que os critérios foram alterados após observação — o que, por si só, invalida qualquer aprovação decorrente (a aprovação exige pré-registro anterior à observação).
- A ordem temporal é verificável: `preregistered_at` < `created_at` do primeiro experimento que cita a hipótese; o gate de 4.9 verifica essa desigualdade para cada hipótese avaliada.

### 4.4 Motor de validação forward

#### 4.4.1 Princípio central: forward é reavaliação em lote sobre dados congelados, não um motor ao vivo separado

A única parte "ao vivo" da Fase 4 é a coleta (§4.2). A validação roda em **rodadas mensais sobre snapshots congelados**: a cada mês, os candles aceitos do mês são congelados num snapshot imutável (`forward_runs`, com `run_id`, `sha256` de cada CSV, `batch_id`s incluídos, `git_commit` e manifesto), e o motor reexecuta `run_experiment` com o mesmo descritor sobre o snapshot. O motor **reutiliza** o laboratório, o backtest, o R1 e o bootstrap existentes — não há um segundo motor com regras próprias. Vantagens: (a) a regra de execução é idêntica à do backtest, logo comparável; (b) a rodada é reproduzível por terceiros a partir dos CSVs congelados (§4.4.7); (c) não há decisão tomada sobre dado que ainda pode mudar (o candle em formação nunca entra numa rodada).

#### 4.4.2 Coleta ao vivo e congelamento

- A coleta roda por cron (§4.2.2.2). O congelamento de rodada roda 1×/mês (dia 1, 00:30 UTC), sobre os lotes aceitos do mês anterior.
- O congelamento **falha fechado** se: algum lote do período estiver sem manifesto; algum `sha256_lote` não conferir com o arquivo; houver quarentena pendente que afete o período sem decisão registrada (a rodada registra a quarentena como limitação, não a ignora).
- O snapshot congelado é imutável: nunca editado, nunca acrescido. Uma correção de fonte posterior (§4.2.5.4) gera um **novo** snapshot com novo `run_id` e o manifesto declara a correção e o snapshot substituído — o substituído permanece no histórico.

#### 4.4.3 Warm-up, lookahead e a regra de execução

- **Regra de execução idêntica ao backtest:** sinal na linha *i* executa no fechamento de *i+1*. Nenhuma outra regra de execução existe no forward.
- **Warm-up de 250 candles**, semeado com a **cauda do histórico congelado** (pré-freeze), nunca pontuado. O warm-up existe só para estabilizar os indicadores (EMA/RSI/MACD) no início da janela forward; nenhum trade do warm-up é avaliado.
- **Teste de borda de fronteira obrigatório (implementação):** um teste de regressão afirma que nenhum candle com `timestamp <= congelamento` entra na janela avaliada e que o primeiro candle avaliado é o primeiro com `timestamp > congelamento`. **Off-by-one aqui é lookahead silencioso** — é o risco técnico nº 2 desta fase (§9.2).
- **Vazamento de futuro:** o motor nunca lê candle com `timestamp > agora` (V2 já o rejeita na coleta) e nunca usa `close` do candle corrente para decidir sobre o candle corrente (regra de execução i→i+1).

#### 4.4.4 Entradas, saídas e posição aberta no corte

- Sinais, entradas e saídas seguem as regras congeladas da estratégia (TrendRSI v1, MACD v1, V2 — nenhuma muda). Custos por execução: `forward_costs_v1` (§3.4).
- **Posição aberta no corte da janela:** liquidação hipotética, como no backtest, sinalizada em `result_summary` (`corte_liquidacao_forcada`). A liquidação forçada é contabilizada como trade com o preço de fechamento do último candle da janela.
- **Agregação com escopo no experimento forward mais recente por combinação** (mudança obrigatória em relação ao motor da Fase 3 — sem ela, snapshots cumulativos duplicariam trades).
- **Rodadas sem trades são experimentos válidos e registrados.** Não são falha, não são ausência de registro, não geram aprendizado de vantagem.

#### 4.4.5 Cadência das rodadas e estágios de evidência

- **Rodadas mensais são descritivas, "não decisórias".** Cada rodada mensal produz: sinais que teriam ocorrido, paper trades, retornos brutos e líquidos, cobertura e lacunas. Nenhuma rodada mensal decide nada.
- **Olhares decisórios só aos 12 e 24 meses** (marcos de decisão, com alfa repartido — §4.5.3). Entre marcos, o seletor só emite `ficar_de_fora` com o motivo do estágio.
- **Estágios de evidência (mapeados aos patamares de §4.2.6):**

| Estágio | Condição | O que pode ser afirmado |
|---|---|---|
| F0 — sem dados | 0 candles forward aceitos | Nada; só saúde da coleta |
| F1 — descritivo | 1–29 trades | Descritivo mensal; nenhuma métrica de significância |
| F2 — sem IC | ≥ 30 trades, < 12 meses distintos | Estimativas pontuais com o carimbo "sem intervalo de confiança"; nenhuma afirmação de vantagem |
| F3 — decidível | ≥ 12 meses distintos, IC disponível | Único estágio em que um veredito (aprovar/reprovar/inconclusivo) pode existir |

- **Falta de evidência vs. evidência negativa:** IC ausente ou largo (`ci_low ≤ 0 ≤ ci_high`) = falta de evidência → `inconclusivo`. IC todo negativo (`ci_high < 0`), PF < 0,8 ou falha em todos os blocos = evidência negativa → `reprovar` (critérios R1–R4, §8.2). `inconclusivo` é o default fail-closed: em dúvida entre `inconclusivo` e `reprovar`, fica `inconclusivo`; em dúvida entre `inconclusivo` e aprovar, fica `inconclusivo`.

#### 4.4.6 Tabelas: reutilizar com marcador de segmento; tabelas novas

- Sinais, trades e avaliações forward usam as tabelas existentes com `segment="forward"` (§3.3). A emenda de vocabulário é aditiva e é decisão humana pendente (§9.3) — a alternativa (tabelas separadas `forward_trades` etc.) foi rejeitada porque duplicaria o esquema de auditoria sem ganho de prova: o segmento já separa os mundos, e o teste de regressão de separação (§4.2.5.3) garante a barreira.
- Tabelas novas: `forward_batches`, `forward_gaps`, `forward_runs`, `forward_decisions` (§2.2).

#### 4.4.7 O que o motor consome dos contextos ctx-v1

- O motor consome os contextos `ctx-v1` exatamente como a Fase 3: ADX 14, limiar 25, vol realizada 20 log-retornos, volume/SMA20. Contextos forward são registrados em `contexts` com o mesmo `features_version = "ctx-v1"` e `segment="forward"`.
- Regime `indefinido` (ADX NaN/ausente) nunca gera afirmação de regime; células de regime com < 30 trades são "sem evidência".

#### 4.4.8 Seletor forward — interface mínima neste desenho

O seletor forward é o seletor da Fase 3 operando sobre a tabela de evidências do segmento `forward` (ver §4.8 para as decisões completas). Desenvolvimento gera hipóteses, nunca aprovação: uma combinação que passa nos critérios só em desenvolvimento recebe `ficar_de_fora` com o motivo "critérios atendidos apenas em desenvolvimento".

### 4.5 Laboratório de comparação

#### 4.5.1 Períodos e condições comparáveis

- **Comparável só na mesma janela congelada** (mesmo `run_id` / sha256 dos CSVs). Comparar hipóteses em janelas diferentes é comparar climas diferentes — o laboratório recusa a comparação e registra a recusa.
- Mesma versão de custos (`forward_costs_v1`), mesmos limiares de monitor, mesmo `ctx-v1`, mesmas regras de execução. Qualquer divergência é declarada na comparação ou a comparação não acontece.

#### 4.5.2 Identidade determinística de experimento forward

- Identidade UUID5 reaproveitada da Fase 3, com o descritor estendido: descritor canônico + `forward_run_id` + sha256 do CSV congelado. Mesmo descritor → mesmo `experiment_id` → mesmos números (reprodução verificada por igualdade de `experiment_id` + métricas até a 4ª casa decimal + IC do bootstrap).
- Duplicata verificada antes e dentro da transação; experimento + avaliação + trades numa única `memory.transaction()` (mesmo padrão da Fase 3).

#### 4.5.3 Múltiplas comparações e o problema do olhar sequencial

- **Família única forward:** `m` = número de combinações (estratégia × símbolo × timeframe) declaradas **antes do fechamento da janela**. A correção é `p_corrigido = min(1, p_bruto × 2m)` (Bonferroni sobre a família 2m, como na Fase 3). **Crescimento de `m` recorrigi tudo** — declarar uma nova combinação depois do fechamento da janela pode revogar significância já obtida. Por isso `m` é declarado no pré-registro e congelado por janela.
- **Holm** como correção secundária (reportada, não decisória). **Bonferroni decide.**
- **Olhares decisórios com alfa repartido:** os marcos de 12 e 24 meses repartem o alfa global de 0,05 em **0,01 (12m) / 0,04 (24m)**. É por isso que o critério A7 exige R1 corrigido < 0,01 no marco de 12 meses e < 0,04 no de 24 meses. Rodadas mensais intermediárias são descritivas e **não** gastam alfa — mas também **não** decidem: qualquer "olhar" mensal que influencie a decisão é olhar decisório e deve ser contabilizado.
- **Teste binomial de 50%:** só métrica complementar, nunca critério de aprovação (decisão do Atlas, 06/12/2026). A hipótese nula do binomial para estratégias long-only com payoff assimétrico continua metodologicamente inadequada — registrada como limitação, não resolvida aqui.

#### 4.5.4 Controle de seleção oportunista (cherry-picking)

- Todas as janelas registradas (inclusive as sem trades e as negativas); fronteiras de janela fixas por calendário; parâmetros congelados; nenhuma re-execução com parâmetros diferentes sem novo pré-registro.
- O relatório de comparação lista **todas** as combinações da família, não só as vencedoras. Resultados negativos e experimentos inconclusivos são registrados com o mesmo status que os positivos.
- **Não se escolhe uma estratégia porque apresentou o maior retorno.** A escolha segue os critérios A1–A12 (§8.1), conjuntivos.

#### 4.5.5 Referências adequadas de comparação

- **Buy-and-hold diluído** (definido pelos intervalos realmente investidos, bruto de custos, com tempo no mercado reportado) — a estratégia precisa bater o B&H diluído (critério A10, `outperformance_diluted > 0`).
- **Entradas aleatórias R1 forward** — mesma construção da Fase 3 (seed 42 + offset, 1.000 simulações), sobre os dados forward.
- **Caixa (ficar de fora)** — retorno zero, drawdown zero: a referência que o seletor precisa bater para justificar qualquer exposição.
- **Desenvolvimento como referência: rejeitado.** O desempenho em desenvolvimento não é referência para o forward — é a hipótese que está sendo testada.

### 4.6 Monitoramento contínuo

#### 4.6.1 O que é monitorado

Sobre cada combinação (estratégia, versão, símbolo, timeframe), por janela de observação (padrão: janela móvel de 30 dias de candles, ou o segmento de validação corrente):

| Dimensão | Fonte | O que se mede |
|---|---|---|
| Mudança de regime | `contexts` (ctx-v1) | distribuição de regimes na janela vs. baseline (avaliação de referência) |
| Degradação | `performance` (snapshots) | expectância, PF, drawdown vs. baseline (regras v1 mantidas, §4.6.2) |
| Drawdown | `evaluations` / snapshots | drawdown máximo corrente vs. baseline e vs. limite de 30% |
| Volatilidade | `contexts.realized_vol_20` | volatilidade realizada corrente vs. baseline |
| Consistência | trades por janela | PF e expectância por janela; fração de janelas com PF > 1 |
| Custos | trades (`fees`, `return_net` vs `return_gross`) | custos realizados vs. custos declarados no pré-registro |
| Qualidade de dados | manifesto da série + `MarketBar` | gaps, candles com volume zero, troca de fonte, proventos |
| Divergência esperado × observado | avaliação de referência vs. janela corrente | expectância observada dentro ou fora do IC 90% da referência |

O relatório de monitoramento ganha a **seção de bootstrap** que faltava (I14): para cada combinação, lista se há IC, com `n_months` e motivo da ausência quando não há.

#### 4.6.2 Detecção de degradação — regras e limiares

Mantêm-se as regras v1 de `detect_degradation` (já testadas, 29 testes) e acrescentam-se as novas, todas com justificativa declarada e versão `monitor-v1`:

- **Crítica (existentes):** expectância virou negativa com baseline positiva; drawdown subiu > 10 pontos percentuais. Justificativa: inversão de sinal e salto de drawdown são os dois modos de falha que destroem capital antes de qualquer outro sinal.
- **Atenção (existentes):** PF caiu abaixo de 1,0 com baseline > 1,2; expectância caiu > 50% com baseline > 0. Justificativa: PF < 1 significa perder dinheiro em média; queda de 50% da expectância indica que a vantagem medida está se desfazendo, mesmo sem inverter.
- **Atenção (nova — mudança de regime):** fração de candles no regime dominante muda > 25 pontos percentuais em relação à baseline. Justificativa: o seletor qualifica afirmações por regime (§7.2 item 8 da Fase 3); se o regime mudou, a qualificação por regime da avaliação de referência deixa de valer.
- **Atenção (nova — custos):** custos realizados superam os declarados em > 20%. Justificativa: custos são o critério A12 do seletor; subestimar custos infla PF e expectância — a vantagem aparente pode ser artefato de custo.
- **Atenção / crítica (nova — qualidade de dados):** > 5% de candles com gap ou volume zero na janela → atenção; > 20% → crítica **e suspensão da avaliação da janela**. Justificativa: dados inválidos não geram evidência (regra do Atlas desde a Etapa 2); avaliar sobre eles é inventar resultado.
- **Atenção (nova — divergência):** expectância observada fora do IC 90% da avaliação de referência. Justificativa: o IC existe para isso — fora dele, o observado é incompatível com o esperado, e a hipótese precisa ser revisitada.
- **Amostra insuficiente (regra de guarda, em todas):** janela com < 30 trades não gera veredicto de degradação — devolve "amostra insuficiente para comparar", como já faz `check_degradation` com < 2 snapshots. Justificativa: mesma regra de amostra do seletor; julgar degradação com pouca amostra é o erro simétrico de aprovar com pouca amostra.

Valores `None` continuam sendo "sem informação": nunca geram alerta sozinhos e nunca são convertidos em zero.

#### 4.6.3 O que o sistema faz — e o que nunca faz

O monitor **só lê avaliações e snapshots e escreve snapshots e relatórios**. Diante de degradação, ele: (1) grava o `PerformanceSnapshot`; (2) registra o alerta no relatório de monitoramento com severidade, motivos e valores; (3) **recomenda** uma ação em texto (ex.: "suspender simulação desta combinação até revisão humana", "reavaliar em validação", "investigar qualidade de dados"). Ele **NUNCA** modifica estratégia, parâmetro, estado ou critério automaticamente. Transição de estado decorrente de degradação (ex.: `VALIDADA` → `EM MONITORAMENTO`) só acontece por humano, via `library.change_state`, com escopo `mudanca_estado_estrategia` e aprovação de uso único vinculada à transição exata. Degradação crítica em 2 janelas consecutivas é **critério de reprovação** no seletor (§8.2, R4), não ação automática do monitor.

### 4.7 Aprendizado e avaliação

#### 4.7.1 O ciclo rastreável

Evidências → motor → aprendizado → evolução (proposta) → pré-registro → laboratório → avaliação → seletor → decisão humana. Cada elo cita o anterior por ID, e a cadeia inteira é auditável por `record_hash`:

- `LearningRecord.evidence_refs` cita os `evaluation_id` que sustentam o aprendizado;
- a proposta de evolução (`HypothesisRecord` origem `motor`) cita o aprendizado de origem no título/descrição e nas evidências;
- o `ExperimentRecord` cita `hypothesis_id` + hash do pré-registro (§4.3.2);
- a `EvaluationRecord` cita `experiment_id`;
- o `RecommendationRecord.evidence_summary` cita `evaluation_id` e os valores dos critérios A1–A12.

Atualizações de hipóteses, padrões de falha e condições de funcionamento são registrados como novos `LearningRecord`s (com confiança pelas regras corrigidas de B5) e novos eventos em `hypothesis_states` — nunca por edição. Condições em que a estratégia funciona ou não são registradas **por célula de regime** (≥ 30 trades por célula para afirmação; < 30 = "sem evidência", nunca afirmação). Novos experimentos propostos chegam **só** via evolução (Nível 2, que só propõe) ou por humano — nunca por execução direta do motor.

#### 4.7.2 O que o sistema NÃO faz sozinho — o caminho de aprovação humana

O motor nunca transforma hipótese em estratégia aprovada. O caminho completo, com escopos de governança (taxonomia §2.7 do desenho da Fase 1, não-transitividade):

1. **Proposta:** motor grava `HypothesisRecord` + evento inicial `proposta` com `approval_id=None` (único evento sem aprovação, como na Fase 3).
2. **Em validação:** humano decide `proposta` → `em_validacao`, com `ApprovalRecord` de escopo `mudanca_estado_hipotese`, vinculado à ação exata `mudanca_estado_hipotese:<hypothesis_id>:em_validacao`, consumo único.
3. **Experimento:** humano aprova a execução do experimento pré-registrado, escopo `experimento`, vinculado ao `experiment_id`/hipótese — sem essa aprovação, `require()` recusa e registra a negação.
4. **Confirmada / refutada:** humano decide, com novo `ApprovalRecord` do mesmo escopo, vinculado à transição exata. Sem decisão humana, a hipótese permanece `em_validacao` indefinidamente — o sistema não decide por omissão.
5. **Estratégia VALIDADA:** só via `library.change_state` com escopo `mudanca_estado_estrategia`, aprovação vinculada `mudanca_estado_estrategia:<nome>:<versao>:VALIDADA`, consumo único. E "VALIDADA" na Fase 4 significa "validada para validação adicional" (ver §4.8) — o nome do estado é legado e o relatório deve qualificá-lo, nunca tratá-lo como "pronta para operar".

**Não existe aprovação automática em nenhum ponto.** Sem `ApprovalRecord` aprovado por humano (Kaua/Atlas), nenhuma transição acontece. A tentativa sem aprovação é recusada por `PermissionError` e registrada como `ApprovalRecord` rejeitado — a negação também fica na cadeia.

### 4.8 Seletor e decisão

#### 4.8.1 Os três resultados definitivos

| Resultado | Significado | Exige |
|---|---|---|
| `aprovar_para_validacao_adicional` | Passou em todos os critérios A1–A12 (§8.1) **na validação forward** (segmento `forward`, fora da janela do holdout), com IC positivo, R1 corrigido dentro do alfa do marco, estabilidade em blocos e entre regimes, custos declarados | Próximo passo é **mais validação** (forward/paper) — nunca operação real; registro da decisão com todos os critérios e valores; transição de estado só por humano (§4.7.2 passo 5) |
| `reprovar` | Evidência suficiente **contra**: um dos critérios R1–R4 (§8.2) preenchido integralmente, em estágio F3 | Registro dos motivos; proposta de transição para REPROVADA por humano (REPROVADA é final para a versão) |
| `ficar_de_fora` | Ausência de evidência suficiente em qualquer direção — o **default** | Nada além do registro; nenhuma transição de estado |

#### 4.8.2 Compatibilidade com os contratos existentes

**Decisão: não alterar o contrato C6 (`RecommendationRecord`).** O campo `action` continua aceitando `simular | recomendar | ficar_de_fora`, e a decisão da Fase 4 viaja em `evidence_summary` (FrozenDict) + `risk_note`:

- `aprovar_para_validacao_adicional` → `action="simular"`, `evidence_summary.decision="aprovar_para_validacao_adicional"`, `risk_note` explícito ("aprovada para validação adicional — não é autorização para operar; próximo passo é forward/paper").
- `reprovar` → `action="ficar_de_fora"`, `evidence_summary.decision="reprovar"` + motivos.
- `ficar_de_fora` → `action="ficar_de_fora"`, `evidence_summary.decision="ficar_de_fora"` + motivo ("sem evidência").

**Alternativa rejeitada (por enquanto):** ampliar o enum de `action` em C6 para incluir os três resultados. Rejeitada porque quebraria a compatibilidade com as 7 recomendações já gravadas e com o seletor da Fase 3, exigindo migração de contrato e de dados históricos por um ganho puramente cosmético — o `evidence_summary` já comporta a decisão sem mudar o contrato. **Se o Atlas preferir o enum novo**, isso é mudança de contrato C6 e exige nova versão de contrato + migração documentada + aprovação explícita — decisão humana pendente (§9.3).

O seletor 4.8 roda **somente** sobre a tabela de evidências do segmento `forward`. Desenvolvimento gera hipóteses, nunca aprovação: uma combinação que passa nos critérios só em desenvolvimento recebe `ficar_de_fora` com o motivo "critérios atendidos apenas em desenvolvimento".

#### 4.8.3 Ausência de evidência = ficar_de_fora, nunca aprovação forçada

- Critério A3 exige `ci_low is not None and ci_low > 0`. Bootstrap ausente → critério falso → `ficar_de_fora`. O motivo distingue "bootstrap ausente" de "limite inferior ≤ 0" (M11).
- Nenhum critério pode ser "passado por padrão" quando o dado falta. `None` nunca vira 0 (I15); amostra < 30 nunca é arredondada para 30; walk-forward incompleto nunca conta como completo.
- A biblioteca tem precedência sobre os números, como na Fase 3: estratégia REPROVADA nunca é aprovada, por melhores que sejam os números.
- A ordenação entre aprovadas (maior `ci_low`, desempate maior PF) é defendida explicitamente: só chegam à ordenação linhas com `ci_low` não-`None` (M12) — a invariante implícita da Fase 3 vira guarda explícita.

### 4.9 Relatórios e rastreabilidade

#### 4.9.1 Relatórios

Todo relatório (ciclo, monitoramento, carga, decisão do seletor, preparação, boletim de dados forward) sai em JSON + TXT via `reports/cycle.py::write_cycle_report` (nunca sobrescreve: versiona `_2`, `_3`...). Campos obrigatórios: título, `generated_at`, `git_commit`, manifesto de entrada (hashes dos artefatos de origem), `execucao_n`, motivo da execução, convenções aplicadas (contagem de linhas, seeds), limitações declaradas. Artefatos de execução são versionados por execução (`..._exec<N>.json` + campo `execucao_n` dentro do JSON) — nunca sobrescrever (corrige D5, em que a 2ª execução apagou a evidência da 1ª).

Reprodutibilidade: todo relatório cita commit, seeds (bootstrap 7, R1 seed 42 + offset), versões de Python/pandas e os hashes dos dados de entrada. `evidencias/` é versionado no repo com logs de suíte e JSONs de carga (I11/D12) — quem clona o repo confere o "OK" sem rodar a suíte. Números são extraídos dos artefatos por script, nunca copiados à mão (M9); a lista de arquivos do diff é gerada por script (M8); o relatório passa por checklist de fechamento (cabeçalho coerente com o conteúdo final, I8/D1) antes do commit.

Convenção de contagem declarada num só lugar (`docs/CONVENCOES_CONTAGEM.md`, criado na 4.1): "linhas" = soma das 15 tabelas append-only, com `schema_meta` e `sqlite_sequence` excluídos; o script de verificação imprime **as duas** contagens (Q7.4/D6).

#### 4.9.2 Pacote de auditoria — desenho completo (todas as lições do diagnóstico)

**`scripts/montar_pacote.py`** (stdlib, `exit != 0` = pacote inválido):

1. **Manifesto gerado, não escrito à mão (Q6.1/B4):** entrada = lista de evidências citadas nos relatórios (extraída por grep das citações) + arquivos da fase. Saída: `pacote/manifest.json` com, por item, caminho, `sha256`, tamanho, commit git de origem e **qual afirmação ele sustenta**. O script **falha** se algum arquivo citado num relatório não existir no pacote. Isso teria barrado D3.
2. **Recibo do auditor (Q6.2/I10):** `pacote/recibo.md` — o auditor confirma item a item, hash por hash, o que recebeu, **antes** do veredito. Veredito sem recibo completo é, por desenho, "NÃO VERIFICADO — pacote incompleto", e o relatório do auditor deve listar **quais hashes faltam**, não apenas nomes de arquivos. Se uma parte não chega, o recibo mostra exatamente qual — e a equipe reenvia só aquela parte, numerada.
3. **Ordem resistente a corte (Q6.3/B3):** página 0 = `README.md` de 1 página com o veredito pedido, os números centrais e os hashes — tudo que sustenta o veredito cabe no prefixo que o canal comprovadamente lê. Depois: saídas brutas de ferramentas; depois relatórios; por último o código. **Teste de truncamento antes do envio:** truncar o pacote em 30% (limite conhecido do canal) e verificar que resumo + provas continuam legíveis; o resultado do teste vai para o log de envio.
4. **Partes numeradas (Q6.4/B1):** cada parte redeclara o que contém e o que falta nas outras; `core/` e `strategies/` vão na **primeira** parte. Nunca afirmar equivalência com o pacote completo quando houver exclusão — listar explicitamente o que foi excluído e por quê (I1).
5. **Atestação automática (Q7.2/I7):** a publicação de checkpoint regenera `docs/PROVA_ANCORA_<checkpoint-curto>.md` com os hashes correntes e falha se a atestação não for commitada junto. O hash do manifesto vai na mensagem do commit de publicação (Q7.3). O manifesto traz, por checkpoint, campo `coverage` explícito (`delta` vs. completo), `tables_covered` e `mirror_sha256` esperado (Q7.1/M6); `manifest.json` e `espelho_checkpoint.json` deixam de ser duplicados sem diferença documentada (M4).
6. **Arquivo único, se necessário (I2):** regenerado com cercas de código válidas e **um delimitador único por seção**; validado com parser antes do envio. Fragmento nunca é nomeado `.json` (I3): JSON completo, ou trecho como `.txt` com cabeçalho explicando o corte. Arquivo de verificação sem Traceback no fim (I4) — ou o erro é documentado no próprio arquivo.
7. **Hashes amarrados (I5):** o `sha256sum` do snapshot `.sqlite` enviado vai no manifesto e no P-05, gerado no mesmo momento da cópia enviada. O binário `.sqlite` (7,9 MB) **não** vai em arquivo de texto; a verificação textual P-05 o substitui, com os dois hashes (cópia e original).
8. **Holdout no pacote (I6):** por padrão o pacote **não** inclui `storage/history_4y/`. Os testes de regressão que leem o holdout ficam fora do pacote; entregam-se hashes + relatório de execução. Se o auditor precisar reproduzir, a decisão é explícita de Kaua/Atlas e registrada no pacote — o "holdout fechado" não se sustenta distribuindo o holdout.
9. **Âncora (Q7.7/M10):** todo pacote declara que o "espelho externo" é local (`~/.orion-anchors/`, mesma VM, mesmo operador) e que não há carimbo de tempo externo. Médio prazo: carimbo externo (OpenTimestamps/gist). Até lá, o nome correto no pacote é "espelho local", não "âncora externa".
10. **Checklist de envio com log (B2):** lista de arquivos + `sha256` + data/hora + conversa + confirmação do Kaua ("já"), assinada antes de qualquer item contar como "enviado". Sem log, "o Atlas não recebeu" é indemonstrável nos dois sentidos. O log fica em `evidencias/envios_<fase>.md`, versionado.
11. **Verificação local pelo auditor (Q7.6):** `scripts/verificar_pacote.py` (stdlib) que o auditor roda e que responde "COMPLETO/INCOMPLETO" antes de qualquer análise de mérito; `scripts/verificar_ancora.py` incluído no pacote, com `exit 0 = confere`.
12. **Glossário de convenções no README (Q8):** contagem de linhas, manifesto delta, seed do ensaio vs. banco real (D6, D7, D8), limitações conhecidas declaradas (holdout parcialmente exposto, âncora sem carimbo externo, `.sqlite` não enviado e por quê).

#### 4.9.3 Plano de testes em 5 camadas (critérios de desenho, não execução)

1. **Código:** contratos congelados (C1–C15) respeitados; nenhum caminho de código para corretoras, execução de ordens ou ativação de `risk/`; `require()` recusa sem aprovação e registra a negação; `open_holdout` não é chamado em nenhuma subfase da Fase 4.
2. **Testes:** suíte completa + legacy 14/14 com log bruto versionado; novos testes de regressão B5 (9 testes, §4.1.3), determinismo do bootstrap (M13), pré-registro validado contra o armazenado (divergência = recusa), seletor com os 3 resultados (incluindo o mapeamento via `evidence_summary` sem mudar C6), `montar_pacote.py` falhando quando falta arquivo citado, `verificar_pacote.py` respondendo COMPLETO/INCOMPLETO.
3. **Cenários adversos:** bootstrap `None` (as 3 causas), n < 30 global e por célula, IC negativo, dados com gaps/volume zero (> 5% e > 20%), regime `indefinido`, aprovação consumida e reutilizada (uso único), tentativa de reescrever pré-registro após observar resultados, checkpoint com atestação desatualizada, pacote truncado em 30%, recibo incompleto (veredito deve ser "NÃO VERIFICADO — pacote incompleto").
4. **Estatística:** bootstrap IC 90% com seed fixo (7, 10.000 resamples); R1 com correção de Bonferroni, família 2m, α = 0,05 repartido 0,01/0,04 entre os marcos; walk-forward substituído por estabilidade em blocos (§8.1, A8); nenhuma afirmação de vantagem sem IC; teste binomial só como métrica complementar, nunca como critério de aprovação (decisão do Atlas, 06/12/2026).
5. **Revisão final:** auditoria do Atlas com recibo hash por hash antes do veredito; checklist de fechamento de relatório (I8); diff gerado por script (M8); números extraídos de artefatos (M9); declaração explícita de limitações em todo pacote (Q8). **Ressalva registrada:** o Atlas audita decisões que ele próprio propôs; não há auditor independente neste ciclo — a independência repousa em Kaua como autoridade final.

---

## 8. Critérios quantitativos de aceitação (pré-registrados antes dos experimentos)

Aplicam-se no marco decisório (12 ou 24 meses), por combinação, sobre a avaliação forward mais recente. **Todos os critérios de aprovação são conjuntivos.** `ficar_de_fora` (inconclusivo) é o default; aprovação e reprovação são exceções que exigem evidência positiva ou negativa.

### 8.1 Aprovar para validação adicional — todos obrigatórios (A1–A12)

| # | Critério | Limite | Justificativa |
|---|---|---|---|
| A1 | Amostra global forward | n_trades ≥ 30 | Precedente Fase 3 (§7.2 crit. 6). Abaixo de 30, PF e expectância são dominados por 1–2 trades; o erro-padrão da expectância (~σ/√n) é grande demais para qualquer afirmação. |
| A2 | Cobertura temporal | n_months ≥ 12 | Portão do bootstrap (MIN_MONTHS=12). Precedente Fase 3: 9/15 combinações sem IC tinham 2–11 meses. Sem 12 meses não há IC — e sem IC não há aprovação (B5). |
| A3 | Expectância + IC | expectância > 0 E IC 90% com ci_low > 0 | Precedente Fase 3 (§7.2 crit. 1). É o critério que o B5 protege: a estimativa pontual positiva sem IC não vale nada. |
| A4 | Relevância econômica | expectância ≥ 0,2% por trade | Piso de materialidade: o custo de ida-e-volta é ~0,3% (0,1%/lado + 5 bps/lado). Um edge líquido médio abaixo de 0,2%/trade não sobrevive a um aumento moderado de custos nem a erro de execução não modelado. Abaixo disso, mesmo com ci_low > 0, o ganho é estatístico mas não econômico. |
| A5 | Profit Factor | PF > 1,2 | Precedente Fase 3 (§7.2 crit. 2): margem, não só > 1. |
| A6 | Robustez a custos | PF > 1,0 com custos ×1,5 (taxa 0,15%/lado + 7,5 bps) | Teste de estresse: a aprovação não pode depender da hipótese exata de custos. Se o edge some com +50% de custos, ele é frágil. (Sensibilidade calculada na rodada decisória, sem re-testar hipóteses.) |
| A7 | R1 corrigido | p_corrigido < 0,01 (marco 12m) ou < 0,04 (marco 24m), com p_corrigido = min(1, p_bruto × 2m) | Precedente Fase 3 (§7.2 crit. 3) + repartição de alfa entre os dois marcos (§4.5.3). m = família forward declarada. N do R1 = 100.000 (Fase 3 Etapa 2, P-13). **Limitação formal de resolução (revisão integrada §3.4.5):** a decisão no limiar é sobre uma grade discreta e ruidosa — com N=100.000 e m=15, a aprovação exige k ≤ 32 aos 12m (k=32 → p_corr = 0,0099; k=33 → 0,0102) e k ≤ 132 aos 24m; o k é parte do veredito (um p_corr = 0,0099 com k=32 não é a mesma evidência que um p_corr = 0,0003 com k=0); P(passar \| exatamente no limiar) ≈ 0,45–0,48 (estrutural de teste por limiar com estimador de Monte Carlo — nenhum N finito elimina); banda de fragilidade 12m k ∈ [25, 32] e 24m k ∈ [110, 132] (vereditos de fronteira, rotulados no relatório, sem mudar quem passa); N e alfa não mudam depois de observar resultados. |
| A8 | Estabilidade entre blocos | PF > 1 em ≥ 3 dos 4 blocos trimestrais da janela, cada bloco com ≥ 5 trades | **SUBSTITUI o walk-forward 4/6 da Fase 3 no forward.** Justificativa aritmética (WF-1, Fase 3 Etapa 2): o WF da Fase 3 (treino 4320 + teste 2160, 6 janelas) exige ~17.530 linhas — ≈ 2,00 anos para BTC 1h, ≈ 48,0 anos para 1d cripto (365 dias/ano) e ≈ 69,6 anos para 1d B3 (252 pregões/ano). É inviável como critério forward. **Perda metodológica dos blocos:** os blocos repartem os trades de um único backtest global — testam a consistência do RESULTADO no tempo, não do PROCESSO DE GERAÇÃO DE SINAL (o WF recalcula os indicadores por janela; os blocos reutilizam os sinais do backtest global). A8 é substituto parcial do WF, nunca equivalente. Os 4 blocos trimestrais testam a mesma coisa que o WF testava (consistência no tempo, não só no total), com blocos de calendário fixos. Blocos com < 5 trades são "sem avaliação" (não contam nem a favor nem contra); se ≥ 2 blocos forem sem avaliação, o critério é inconclusivo, não aprovado. |
| A9 | Drawdown | drawdown máximo < 30% | Precedente Fase 3 (§7.2 crit. 5). Nota de interface: o módulo de risco (Etapa 5) tem circuito de drawdown de 10% — em operação real ele limitaria antes; o seletor não muda por isso, mas o relatório forward registra os dois números. |
| A10 | Referência de mercado | outperformance_diluted > 0 | A estratégia precisa bater o B&H diluído (§4.5.5). Sem isso, comprar e segurar (diluído pelo tempo fora do mercado) seria melhor. |
| A11 | Estabilidade entre regimes | expectância > 0 em ≥ 2 regimes com ≥ 10 trades cada | Anti-concentração: impede aprovar um resultado global dirigido por um único regime. Se só um regime tem ≥ 10 trades, a aprovação — se ocorrer — é ROTULADA como restrita àquele regime, não global (o seletor registra `regime_evidence` e o escopo no `forward_decisions`). Precedente: §7.2 item 8 (30 trades por célula para afirmação de regime); aqui o limiar é 10 para o teste de estabilidade, não 30, porque é um teste de não-concentração, não uma afirmação sobre o regime. |
| A12 | Custos incluídos | todos os números líquidos (fee + slippage) | Precedente Fase 3 (§7.2 crit. 7). Nenhum número bruto alimenta decisão. |

### 8.2 Reprovar — basta UM, desde que em estágio F3 (IC disponível)

| # | Critério | Limite | Justificativa |
|---|---|---|---|
| R1 | IC todo negativo | ci_high < 0, com n ≥ 30 e n_months ≥ 12 | Evidência negativa direta: o intervalo inteiro está abaixo de zero. É o espelho do critério A3. |
| R2 | PF claramente negativo | PF < 0,8, com n ≥ 30 e n_months ≥ 12 | Simétrico ao A5 com margem: abaixo de 0,8 o edge negativo não é ruído de amostra pequena. |
| R3 | Drawdown catastrófico | drawdown ≥ 50%, com n ≥ 30 | Acima de qualquer tolerância (o limite de aprovação é 30%); uma estratégia que perde metade do capital no forward não é candidata, qualquer que seja o resto. |
| R4 | Falha consistente no tempo | 0 de 4 blocos com PF > 1 E expectância < 0, com n ≥ 30 e n_months ≥ 12 | Espelho do A8: falha em todos os blocos é evidência contra, não azar de um trimestre ruim. |

### 8.3 Inconclusivo (`ficar_de_fora`) — todo o resto

- Estágios F0–F2 (antes dos 12 meses ou sem IC): sempre inconclusivo, qualquer que seja a estimativa pontual.
- Em F3: IC cruzando zero (`ci_low ≤ 0 ≤ ci_high`); PF em [0,8; 1,2]; R1 sem significância após correção; blocos mistos (1–2 de 4 com PF > 1); drawdown em [30%, 50%); `outperformance_diluted ≤ 0` com o resto passando (falha A10 sem evidência negativa — inconclusivo, não reprovado).
- **Regra de desempate:** em dúvida entre `inconclusivo` e `reprovar`, fica `inconclusivo` — a reprovação exige um dos critérios R1–R4 preenchido integralmente. Em dúvida entre `inconclusivo` e aprovar, fica `inconclusivo` — a aprovação exige TODOS os A1–A12.

### 8.4 O que NÃO é critério (rejeitado explicitamente)

- Desempenho em desenvolvimento: não aprova nem reprova no forward (§4.5.5).
- Taxa de acerto (win rate) isolada: não há limiar de win rate; uma estratégia pode ter win rate baixo e PF alto (e vice-versa). O Wilson da win rate é reportado, não decisório.
- Sharpe/Sortino/Calmar/CAGR: reportados, não decisórios nesta fase — são monotônicos com os critérios acima na maioria dos casos e adicionariam portões sem poder adicional. Podem virar critérios na Fase 5, com pré-registro.
- "A estratégia já foi reprovada no dev, logo reprovar no forward": proibido — o forward é independente; uma estratégia reprovada no dev que passe em A1–A12 no forward segue para validação adicional (o estado na biblioteca só muda por decisão humana, §4.7.2).

### 8.5 O que muda em relação aos 8 critérios da Fase 3 (mapeamento)

| Fase 3 (desenvolvimento) | Fase 4 (forward) | Mudança e motivo |
|---|---|---|
| 1. Expectância > 0 com ci_low > 0 | A3 (igual) + A4 (≥ 0,2%/trade) | A4 é o piso de materialidade econômica, novo. |
| 2. PF > 1,2 | A5 (igual) + A6 (PF > 1 com custos ×1,5) | A6 é o estresse de custos, novo. |
| 3. R1 corrigido < 0,05 | A7 (< 0,01 em 12m; < 0,04 em 24m) | Alfa repartido entre os dois marcos decisórios. |
| 4. WF PF > 1 em ≥ 4/6 janelas | A8 (PF > 1 em ≥ 3/4 blocos trimestrais) | WF inviável no forward (aritmética em A8). |
| 5. Drawdown < 30% | A9 (igual) + R3 (≥ 50% reprova) | R3 é o espelho negativo, novo. |
| 6. ≥ 30 trades | A1 (igual) + A2 (≥ 12 meses) | A2 é o portão temporal do bootstrap. |
| 7. Custos incluídos | A12 (igual) + A6 | — |
| 8. ≥ 30 trades por célula (regime) | A11 (expectância > 0 em ≥ 2 regimes, ≥ 10 trades) | 10 trades é teste de não-concentração, não afirmação de regime (que segue exigindo 30). |

**Decisão humana pendente:** os pisos A4 (0,2%/trade), A6 (custos ×1,5) e a repartição de alfa 0,01/0,04 são propostas com justificativa — o Atlas pode alterá-los antes do congelamento, nunca depois de observar resultados.

---

## 9. Dependências, riscos e conflitos com fases anteriores

### 9.1 Dependências

| Dependência | Estado | Efeito se não resolvida |
|---|---|---|
| Veredito sobre a Fase 3 (auditoria do Atlas; veredito anterior do Luffy: NÃO VERIFICADO) | Pendente (NÃO VERIFICADO; grupos A–E para reenvio ao Atlas) | Experimentos forward (4.2+) **bloqueados** até veredito favorável do Atlas ou decisão explícita de Kaua de prosseguir com ressalvas registradas. A 4.1 (preparação + correção B5) pode começar antes, por ser defeito real independente do veredito — só com autorização explícita de Kaua/Atlas. |
| Autorização humana para a Fase 4 | Pendente (escopo `fase`, `phase_id="Fase 4"`) | Nada de implementação sem ela; o desenho não é autorização. |
| Custos B3/FIIs e proventos (§3.4) | Propostos, a confirmar | Sem `forward_costs_v1` congelado, nenhum experimento forward roda. |
| Hospedagem do agendador de coleta | A confirmar (cron nesta VM, que precisa permanecer ligada, ou outro host) | Sem coleta contínua, não há dados forward; o patamar 0 nunca é atingido. |
| Decisão C6 (§4.8.2) | Pendente (manter mapeamento vs. ampliar enum) | Bloqueia só a forma do registro da decisão, não a coleta nem a avaliação. |

### 9.2 Os 3 maiores riscos

1. **Amostras forward pequenas por ~12 meses — e a pressão para baixar a barra (risco metodológico — o maior).** Nenhum veredito estatístico é possível antes de ~dez/2027, e a pressão para baixar o corte do bootstrap, aceitar descritivo como evidência ou "aproveitar" os 12 meses do holdout como se fossem forward será real — é exatamente o erro B5 da Fase 3, repetido com mais tempo em jogo. Mitigação: patamares pré-registrados (§4.2.6), travas fail-closed no seletor e no motor, carimbo fixo nos relatórios descritivos, boletim mensal que mantém o trabalho visível sem produzir falsa conclusão. Residual: nenhuma trava de código impede uma decisão humana de ignorar o patamar — por isso a violação, se ocorrer, deve ser registrada como exceção explícita em `forward_decisions`, nunca silenciosa.
2. **Vazamento na fronteira warm-up/corte (risco técnico).** A semeadura do warm-up com a cauda do histórico congelado é correta, mas um off-by-one na fronteira (um candle de holdout entrando na janela avaliada, ou o primeiro candle forward ficando no warm-up) é lookahead silencioso — indetectável nos números, só no teste de borda. Mitigação: teste de regressão de fronteira obrigatório (§4.4.3), freeze por timestamp com `assert` por candle, `data_manifest_ref` obrigatório. Residual: o teste prova a fronteira do código testado, não de cada execução — o manifesto de cada rodada deve declarar os timestamps de fronteira.
3. **O canal do auditor repetir o NÃO VERIFICADO por processo (risco de entrega).** O limite de leitura do DeepSeek (8–31%) é externo e fora de controle; nenhuma ordem de pacote elimina o risco de o auditor não ler a evidência decisiva. Mitigação: ordem resistente a corte + resumo de 1 página + recibo hash por hash + teste de truncamento antes do envio (§4.9.2). Residual: se o canal cortar antes mesmo do resumo, o veredito será novamente artefato do canal — e o recibo é a única prova disso.

### 9.3 Outros riscos relevantes

- **Yahoo instável + token Brapi (operacional).** Yahoo já deu 429 e volume zero; o token pode expirar sem aviso. Se ambos falharem por dias, as 4 séries B3/FIIs acumulam lacunas que adiam o patamar 2 dessas séries. Mitigação: fallback, backfill automático, lacuna registrada, boletim mensal. Residual: lacuna de vários dias em B3 é plausível e não tem mitigação técnica dentro das fontes gratuitas — só detecção rápida e registro honesto.
- **Revisão silenciosa de candles pela fonte (reprodutibilidade).** Yahoo e Brapi revisam candles passados. Sem imutabilidade + quarentena de correção (§4.2.5.4), dois auditores reproduziriam resultados diferentes do mesmo `batch_id` sem saber por quê. Mitigação: imutabilidade, hash de lote, quarentena de divergência. Residual: a detecção depende de recoletar e comparar — recomenda-se re-verificação trimestral por amostragem (a definir na implementação).
- **Reincidência do padrão B5 por outra via.** A prosa pode divergir do seletor novamente (ex.: confiança de célula, relatório). Mitigação: vocabulário fechado de veredictos (§4.1.3), statements gerados a partir dos valores (nunca escritos à mão), checklist de fechamento de relatório (§4.9.1).
- **Reprovação da Fase 3 por mérito contaminar a base da Fase 4.** O motor que a Fase 4 usaria é o mesmo que o Atlas pode reprovar em nova revisão — e B5 prova que o defeito é real, não só de processo. Mitigação: 4.1 corrige B5 com regressão antes de qualquer experimento; experimentos bloqueados até veredito favorável do Atlas ou decisão explícita de Kaua. Residual: se o Atlas apontar defeito estrutural no motor (não só B5), a Fase 4 pode precisar de redesenho, não só de correção.
- **Aprovação forçada por pressão de resultado.** A ausência de evidência pode ser lida como "quase aprovado" quando há expectativa de encontrar uma estratégia vencedora — e a Fase 4 é a primeira fase que pode produzir um "aprovar". Mitigação: o default `ficar_de_fora` está codificado no seletor, nenhuma aprovação é automática, e toda transição exige humano com aprovação vinculada de uso único. Residual: é humano, não técnico — nenhum código impede um humano de aprovar contra a evidência; só o registro (a aprovação fica na cadeia, com o nome de quem decidiu) cria o custo de fazê-lo.

### 9.4 Conflitos com fases anteriores (resolvidos neste desenho)

- **Holdout parcialmente exposto:** validação é forward/paper, nunca holdout. `open_holdout` não é usado na Fase 4; nenhuma aprovação de escopo `abertura_holdout` é pedida.
- **Estados REPROVADA são finais:** `trend_rsi v1.0.0` e `trend_rsi_breakout v2.0.0` não voltam sem nova versão registrada (`nova_versao` + aprovação). O único candidato vivo é `macd v1.0.0` (EM INVESTIGACAO), e só com o diagnóstico autorizado — EXP-1 está encerrada.
- **`risk/` não aprovado:** não integrado, não ativado, não citado como mecanismo de decisão. Qualquer uso futuro exige escopo `ativacao_risco` + autorização formal do Atlas.
- **Aprendizados com defeito B5:** permanecem no banco com errata (§4.1.3); nenhum experimento da Fase 4 pode citar os 14 aprendizados afetados como evidência de vantagem sem referenciar a errata.
- **Convenção de contagem (D6):** resolvida por `docs/CONVENCOES_CONTAGEM.md` + contagem dupla (§4.9.1).
- **Atestação desatualizada (D2/I7):** resolvida por regeneração automática no gate G4.1 e na publicação de checkpoint (§4.9.2 item 5).
- **Artefatos sobrescritos (D5/I9):** resolvido por versionamento por execução em tudo (§4.2.2.2, §4.4.2, §4.9.1).
- **Evidência fora do git (D3/I11):** resolvido por `evidencias/` versionado + `storage/forward/` versionado (§4.2.5.2, §4.9.1).

### 9.5 Decisões que dependem de humanos (Kaua/Atlas) — lista consolidada

1. Autorizar o início da Fase 4 (escopo `fase`, `phase_id="Fase 4"`) e cada experimento (escopo `experimento`).
2. Veredito do Atlas sobre a Fase 3 (nova revisão; o veredito anterior do Luffy, NÃO VERIFICADO, permanece até ela) — e, se reprovar por mérito, quais correções entram antes dos experimentos. (Decisão P-01, 10/12/2026, Debi sob autorização geral do Kauã: Atlas como auditor, Kauã como autoridade final; ver docs/DECISOES_FASE3_EXECUCAO.md.)
3. Contrato C6: manter o mapeamento via `evidence_summary` (§4.8.2) ou ampliar o enum de `action` (mudança de contrato + migração).
4. Holdout no pacote de auditoria: sim ou não (padrão do desenho: não; hashes + relatório de execução).
5. Limiares novos do monitor v1 (§4.6.2) e critérios do seletor forward (§8) — aprovar os valores ou alterá-los antes do congelamento. Inclui os pisos A4 (0,2%/trade), A6 (custos ×1,5) e a repartição de alfa 0,01/0,04.
6. Custos B3/FIIs (§3.4): confirmar emolumentos (~0,03%) e slippage de 10 bps; definir o tratamento de proventos (ajustado como default, ou eventos separados).
7. Tabela de congelamento (§4.2.1.2): aprovar os 7 instantes por série como autoridade do início do forward.
8. Versionamento de `storage/forward/` em git (§4.2.5.2): confirmar a exceção ao `.gitignore` e a retenção dos lotes.
9. Hospedagem do agendador (§4.2.2.2): cron nesta VM ou outro host; quem é alertado quando a coleta falha.
10. Publicação descritiva antes do patamar 2 (§4.2.6.1): paper trades descritivos mensais, rotulados sem validade estatística, ou silêncio total até ~dez/2027.
11. Limiar de alerta de salto de preço V9 (§4.2.3): ±30% (1h cripto) / ±25% (1d) propostos, ou outros valores.
12. Texto canônico das 14 erratas B5 (§4.1.3 item 7): pré-aprovar antes da execução do script one-shot.
13. Emenda de vocabulário do segmento `forward` (§3.1): confirmar a abordagem aditiva.
14. Envio ao auditor: anexação + confirmação ("já") do Kaua, com log de envio assinado (§4.9.2 item 10).

---

## 10. Plano de implementação (etapas pequenas e verificáveis — NÃO executar agora)

Ordem da missão (Parte 7): diagnóstico → registro de erros → commits → arquitetura → dependências/riscos → critérios → implementação → testes → integração → adversos → revisão → correção → retestes → pacote → entrega. Os passos 1–6 estão neste documento (o passo 5 está em §9; o passo 6, em §8). Os passos 7–15 são o plano abaixo, **a executar só após autorização explícita**.

| Etapa | Escopo | Verificação de saída (gate) |
|---|---|---|
| 10.1 | Fundação: 4 tabelas novas + `docs/CONVENCOES_CONTAGEM.md` + `docs/FREEZE_FORWARD_v1.json` (gerado por script) + exceção `storage/forward/` no `.gitignore` | DDL abre banco de teste; `verify_integrity()` ok; freeze confere com os manifestos de 4 anos |
| 10.2 | Correção B5 (§4.1.3): erros tipados, `bootstrap_eval_detailed`, `_verdict`, `_global_confidence`, 9 testes de regressão, erratas dos 14 aprendizados + `AnalysisReport` | 9 testes novos passam; suíte completa + legacy ok; cadeia íntegra antes/depois; erratas citam os 14 `learning_id`s |
| 10.3 | Gate G4.1 (`scripts/verificar_preparacao_fase4.py`) + documento de congelamento | Gate passa no estado corrente; relatório de preparação lista as 9 avaliações com IC null |
| 10.4 | Coleta forward (4.2): `forward/collector.py`, `forward/validate.py`, portão V1–V9, lotes + manifestos, cron | Coleta de ensaio em banco temporário: candles aceitos/rejeitados/quarentena/lacuna conforme a matriz V1–V9; nenhum candle ≤ congelamento aceito |
| 10.5 | Congelamento de rodadas (4.4.2) + motor forward (4.4.3–4.4.6) + teste de borda de fronteira | Rodada de ensaio sobre snapshot congelado reproduz `experiment_id` + métricas; fronteira sem off-by-one |
| 10.6 | Laboratório de comparação (4.5): identidade UUID5 estendida, família 2m, alfa repartido, referências | Experimento duplicado recusado; R1 corrigido com família declarada; B&H diluído e caixa reportados |
| 10.7 | Pré-registro (4.3): validação contra o armazenado, recusa de divergência, ordem temporal verificada | Tentativa com objeto divergente recusada e registrada; hipótese sem pré-registro não roda |
| 10.8 | Monitoramento (4.6): limiares v1, seção de bootstrap, suspensão por qualidade de dados | Degradação detectada nos cenários de teste; janela com < 30 trades devolve "amostra insuficiente" |
| 10.9 | Aprendizado (4.7) + seletor (4.8): os 3 resultados, mapeamento via `evidence_summary`, guarda de ordenação | Seletor decide os 3 resultados nos cenários; REPROVADA nunca aprovada; IC ausente → ficar_de_fora |
| 10.10 | Relatórios (4.9.1) + pacote (4.9.2): `montar_pacote.py`, `verificar_pacote.py`, `reproduzir_forward.py`, checklist de envio | Pacote com arquivo citado faltando falha no `montar_pacote.py`; pacote truncado em 30% mantém resumo legível |
| 10.11 | Integração completa + rodada mensal de ensaio (patamar 0/1, dados sintéticos + coleta real de poucos dias) | Ciclo completo fim a fim em banco temporário; boletim mensal emitido |
| 10.12 | Testes adversos (5 camadas, §4.9.3) + revisão independente do próprio código + correções + suíte completa | Zero falhas conhecidas sem justificativa; todos os critérios de aceitação da entrega (§11) atendidos |
| 10.13 | Pacote de auditoria completo + envio ao Atlas (com recibo) + entrega final | Pacote verificado por `verificar_pacote.py` = COMPLETO; recibo assinado antes do veredito |

**Regra de etapa:** nenhuma etapa começa sem o gate da anterior passar. Se uma etapa encontrar uma falha, corrige-se, repetem-se os testes afetados e executa-se novamente a suíte completa — nunca se marca como concluída com teste falhando.

---

## 11. Condições para entrega (da missão, Parte 8 — checklist)

A Fase 4 **não** é entregue como concluída enquanto existir: teste falhando; erro conhecido sem solução ou justificativa aceita; arquivo essencial ausente; divergência entre código e documentação; resultado estatístico não reproduzível; problema de integridade; falha de segurança ou governança; critério de aceitação não atendido; evidência necessária não disponível.

A entrega conterá: código completo; estrutura de diretórios; documentação técnica; relatório de implementação; relatório de testes; logs completos; evidências de validação forward; banco e verificações de integridade; manifesto e checkpoints; hashes; histórico de versões; lista de limitações conhecidas; instruções para reprodução; pacote completo para o Atlas auditar.

Peça-se auditoria ao Atlas somente quando o pacote estiver completo e organizado — com recibo hash por hash antes do veredito. Não se enviam fragmentos esperando que ele reconstrua o projeto. Se o auditor encontrar problemas, corrigem-se e reenviam-se as evidências pertinentes.

---

## Anexos

- **Anexo A:** `docs/FASE4_4.4_4.5_MOTOR_FORWARD_ESTATISTICA.md` — desenho detalhado do motor forward e da estatística (798 linhas): correção B5 item a item, coleta e congelamento, warm-up e lookahead, entradas/saídas e corte, cadência e estágios, tabelas, laboratório de comparação, critérios A1–A12/R1–R4, reprodutibilidade, riscos e decisões humanas. Este documento integra suas decisões; em caso de divergência entre o Anexo A e este documento, **prevalece este documento**, e a divergência deve ser registrada como item aberto antes da implementação.
- **Anexo B (a criar na implementação):** `docs/FASE4_CONGELAMENTO_<exec>.md` — documento de congelamento da 4.1.2.
- **Anexo C (a criar na 4.1):** `docs/CONVENCOES_CONTAGEM.md` — convenção única de contagem.
- **Anexo D (a criar na 4.1):** `docs/FREEZE_FORWARD_v1.json` — instantes de congelamento por série, gerado por script.

## Fontes

- `docs/DIAGNOSTICO_FASE3.md` (commit `cf581c1`) — lido integralmente; base de todas as correções de processo deste desenho.
- `docs/FASE3_PROPOSTA_TECNICA.md` — proposta revisada (commit `8f36eca`); critérios conjuntivos do seletor, ctx-v1, identidade determinística, transação atômica.
- `docs/ARQUITETURA_NUCLEO_INTELIGENCIA.md` — arquitetura do núcleo aprovada por Kauã (06/12/2026).
- `docs/FASE1_DESENHO_TECNICO.md` — desenho aprovado da Fase 1; contratos C1–C15, cadeia de hashes, governança.
- `docs/RELATORIO_FASE3.md` (commit `7a53dd1`) — relatório consolidado da implementação da Fase 3.
- `docs/RELATORIO_CONCLUSAO_FASE2.md`, `docs/PROVA_ANCORA_EXTERNA.md`, `docs/memory_checkpoints.json` — memória, âncora e checkpoints.
- Código consultado (só leitura): `learning/{context,lab,engine,selector,monitor,evolution,simulation,adapters}.py`, `strategies/{backtest,bootstrap,walkforward,r1}.py`, `core/{contracts,memory,governance,library}.py`, `data/{collector,coinbase,yahoo,brapi,schemas,storage}.py`, `reports/cycle.py`, `scripts/verificar_ancora.py`.
- Banco real: somente leitura — 21.923 linhas (15 tabelas), 15 avaliações em desenvolvimento, 9 bootstrap NULL, 14 aprendizados "com evidência de vantagem" (B5).
- Dados: manifestos JSON de `storage/history_4y/` (campo `period_end`), verificados em 08/12/2026.
