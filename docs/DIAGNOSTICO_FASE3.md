# Diagnóstico crítico da Fase 3 do ORION

**Status:** RASCUNHO — diagnóstico, não correção. Nada foi alterado neste trabalho.
**Data:** 08/12/2026. **Autor:** Debi (coordenadora do diagnóstico; 3 subagentes especialistas revisados).
**Escopo:** somente leitura. Sem alteração de código, sem tocar na Fase 3, sem abrir o holdout, sem escrita no banco real, sem commit.
**Método:** verificação própria da coordenadora (commits, pacotes, código citado) + 3 relatórios de especialistas em `/tmp/diagnostico_fase3/` (`01_pacotes.md`, `02_bootstrap.md`, `03_processo.md`), cujas afirmações mais consequentes foram conferidas por mim antes da integração (ver §9).

## Resumo executivo

A Fase 3, como código, está íntegra: suíte 580/580 (log incluído), 15 experimentos com zero erro de regressão, seletor 7/7 `ficar_de_fora`, cadeia de hashes íntegra e os 4 checkpoints conferem no git e na âncora. **O que falhou foi a entrega e a comunicação da evidência, não o motor.**

Três causas explicam o veredito NÃO VERIFICADO do Luffy, e nenhuma delas é "o código está errado":

1. **O pacote completo nunca chegou ao auditor.** O zip (5,6 MB, 254 arquivos) continha todos os itens P-01 a P-10, mas Kaua não conseguiu enviá-lo. O substituto (slim, 2 partes) excluiu **por desenho** `core/` e `strategies/` — exatamente P-01 e P-03.
2. **O canal do auditor lê só o começo.** O DeepSeek avisou que lê os primeiros 8–11% de uma conversa (Fase 2) e os primeiros 31% do arquivo único (Fase 3). A evidência decisiva foi empacotada **depois** do corte: no arquivo único, o corte de 31% cai na linha 2470, dentro de `core/memory.py`, antes de `_retry_pending_commits` (linha 2713, 33,2%) e antes de contratos, testes, saída 580, verificação do banco, manifesto e relatório. O Luffy nunca viu esses arquivos — e os pediu como "faltantes".
3. **O motor de aprendizado afirma vantagem sem intervalo de confiança.** Seis aprendizados globais dizem "com evidência de vantagem" com bootstrap `None` (ex.: MACD BTC 1d, 4 trades, expectância 13,12%, PF 2,68). O seletor falha fechado corretamente; o motor não. A memória guarda como "evidência" o que o seletor rejeitaria por falta dela.

Em segundo plano, há um padrão sistemático: relatórios escritos à mão a partir de saídas de ferramentas (com omissões e um cabeçalho contraditório), atestação da âncora desatualizada após o checkpoint da Fase 3, artefatos de execução fora do versionamento (`storage/` ignorado, `evidencias/` inexistente no repo) e **nenhum registro de envio** — sem log, é impossível demonstrar o que o auditor recebeu.

## Evidências dos 4 commits (verificação própria, `git log` + `git cat-file`)

Todos existem no histórico, tipo `commit`, HEAD `7a53dd1`, git limpo.

| Hash curto | Hash completo | Data (git log) | Mensagem | O quê |
|---|---|---|---|---|
| `7512d427` | `7512d42779f71d1d9a69825103c3cc47804acffe` | 07/12/2026 09:44 | `checkpoint 56ac1d25-0aee-4df9-9eef-c5fc643ba2bd` | A1 — primeiro checkpoint real + âncora externa |
| `ef000561` | `ef0005619537a6700f804f65d52dcf37f7dbbbdd` | 07/12/2026 19:57 | `checkpoint 7af95d9d-8699-4b67-8d75-fc6ec83e4cc4` | Pós-I2/I3 — 15 tabelas incl. `approval_consumptions` |
| `5c87a97f` | `5c87a97fa2eeffb0c8037c23c8ad3a6580a1844b` | 07/12/2026 20:25 | `checkpoint cefd9c7b-1656-404b-bbd9-6813169a0860` | Conclusão da Fase 2 |
| `df1328c9` | `df1328c9a1e4dd1d3d00d79d4e876b31edc96fb2` | 08/12/2026 02:30 | `checkpoint 67a164b8-38a1-45bb-8b3c-1407e0c0214d` | Primeira carga da Fase 3 (15 → 21.923 linhas) |

Conferência adicional (processo): o manifesto `docs/memory_checkpoints.json` tem 27 entradas / 4 checkpoints / 15 tabelas; `scripts/verificar_ancora.py` retorna OK (exit 0) com os arquivos atuais; os 4 `publication_commit` existem no git log.

---

## Q1 — Por que o primeiro pacote não continha todas as evidências necessárias?

**Resposta curta:** o pacote completo existia e estava certo; ele nunca foi enviado. O que foi enviado foi um recorte que excluiu por desenho os arquivos essenciais, e o resto do veredito é artefato do limite de leitura do canal.

**Fatos (com evidência):**

1. **O zip estava completo.** `~/workspace/your_files/pacote-fase3-luffy/pacote_fase3_luffy.zip` (5.628.359 bytes, 254 arquivos, sha256 `da2bba74…`, `unzip -t` sem erros) contém todos os itens P-01 a P-10, P-07, P-08 e P-09, byte-idênticos ao repo no HEAD `7a53dd1` (`diff -r` idêntico, exceto o README do pacote): `strategies/r1.py` (3.869 b), os 4 arquivos de `core/`, os 7 `test_learning_*.py`, `docs/RELATORIO_FASE3.md` (16.781 b), `docs/FASE3_PROPOSTA_TECNICA.md`, `evidencias/saida_testes_580.txt` ("Ran 580 tests in 24.271s / OK"), snapshot do banco (8.187.904 b; verificado na cópia extraída: `integrity_check` ok, 21.923 linhas), `manifest.json`, `espelho_checkpoint.json`, `reports/cycle.py`, `scripts/walkforward_report.py` completo (3.579 b, termina com `main()`) e o JSON da primeira carga (válido, `publication_commit` completo). Única ausência real no zip: `verificacao_banco_real_luffy.txt`, que só foi criado depois.
2. **O zip nunca foi enviado.** Kaua não conseguiu enviar o zip (limite de anexos do canal); o que seguiu foram as 2 partes slim. Não há log de envio (ver erro B2).
3. **O slim excluiu `core/` e `strategies/` por decisão de montagem.** Listagem de `parte1/` (19 arquivos) e `parte2/` (12 arquivos): nenhum arquivo de `core/` ou `strategies/`; o README do slim justifica "só com o que mudou na Fase 3… o resto é idêntico ao da auditoria da Fase 2" (afirmação falsa como equivalência — ver erro I1). A premissa pressupunha contexto que o auditor não tinha: o veredito veio numa conversa **nova** ("Saudação"), não na conversa da Fase 2.
4. **Parte do veredito é artefato de leitura, não ausência.** `RELATORIO_FASE3.md`, `FASE3_PROPOSTA_TECNICA.md`, `manifest.json`, `espelho_checkpoint.json`, `memory_checkpoints.json` e `saida_testes_580.txt` **estavam** na parte 2 do slim e mesmo assim foram listados como faltantes (P-02, P-06, P-10). O DeepSeek já tinha avisado na Fase 2: "só pode ler os primeiros 8%".
5. **O item 6 (`verificacao_banco_real_luffy.txt`) não existia quando o slim foi montado.** Foi criado depois, para o arquivo único, a partir de cópia do banco real via API de backup. O slim trazia outro arquivo, `verificacao_banco_real.txt` (814 b).

**Hipóteses sem evidência local (não confundir com fato):** a parte 1 do slim pode nunca ter sido anexada (não há registro; se não foi, P-04 e P-07 são ausência real, não artefato de leitura); a ordem de anexação dentro da parte 2 pode ter influenciado o que o DeepSeek leu; o veredito pode ter sido emitido sobre a parte 2 apenas.

## Q2 — Por que arquivos chegaram fragmentados ou foram classificados incorretamente como incompletos?

**Resposta curta:** nenhum arquivo-fonte está fragmentado. Cada fragmentação foi introduzida pelo canal ou pela tentativa de contorná-lo — e cada fragmento perdeu contexto, gerando novos pedidos.

1. **`core/memory.py` "cortado em `_retry_pending_commits`".** O arquivo está íntegro em repo, zip e arquivo único (97.066 b, 2.257 linhas, `_retry_pending_commits` na linha 1822, término normal na linha 2257). Causa provada por posição: 31% do arquivo único = byte 111.692 = **linha 2470**, dentro de `memory.py` (meio de `verify_integrity`); `def _retry_pending_commits` no arquivo único está na linha **2713** (byte ~119.784, **33,2%** — correção da coordenadora ao valor 34,1% do relatório de pacotes). O DeepSeek parou de ler ~2 pontos percentuais antes do método e relatou o corte exatamente ali. Todas as seções seguintes (contracts 40,2%, testes 53–84%, P-05 84,4%, P-06 84,7–91,4%, cycle.py 94,4%, RELATORIO_FASE3 95,3%) estavam além do limite — e todas foram pedidas depois como itens 4–12. Agravante: o arquivo único não tem cercas de código (só 4 ocorrências de `` ``` `` em 8.343 linhas), então não há marcador de "aqui termina o arquivo".
2. **JSON da primeira carga "truncado em `publication_commit`" (P-08 / item 11).** O arquivo não está truncado (16.289 b, JSON válido, `publication_commit` = `df1328c9…` completo, 40 hex). O campo fica no fim (byte 16.129 de 16.289); qualquer leitura parcial nunca chega lá. Além disso o arquivo único **nem inclui** o JSON. Agravante criado pela correção: o grupo E enviou o tail de 160 b como arquivo `.json` standalone — **JSON inválido** (conferido pela coordenadora: `JSONDecodeError: Extra data: line 1 column 25`). Um validador conclui, corretamente, que ele está truncado.
3. **`scripts/walkforward_report.py` "truncado" (P-09 / item 12).** O arquivo não está truncado em lugar nenhum (3.579 b, completo, termina com `if __name__ == "__main__": main()`). Causa **não determinada**: ele nunca tinha sido enviado antes do grupo E (não está no slim nem no arquivo único), e o texto integral do veredito não está nos arquivos consultados. Hipóteses: confusão com o caso do JSON (P-08), ou o Luffy viu uma referência ao arquivo sem o conteúdo.
4. **O padrão se repete:** cada tentativa de contornar um limite do canal (5 arquivos por vez; zip não enviado; leitura parcial) gerou um novo artefato fragmentado — slim em 2 partes → arquivo único de 360 KB → 6 mensagens A–E — e cada fragmento perdeu contexto (cercas, cabeçalhos, arquivos inteiros).

## Q3 — Por que houve divergências entre os relatórios e as evidências disponíveis?

**Resposta curta:** os números centrais batem; as divergências são de processo e documentação — relatórios escritos à mão, atestação fora do checklist de publicação, sobrescrita de artefatos, empacotamento sem contrato e convenções implícitas.

**Números confirmados (sem divergência):** 580 métodos `def test_` contados estaticamente (134 novos: context 21, engine 19, evolution 12, lab 18, monitor 29, selector 32, simulation 3); 15 experimentos, `erros_regressao: []`; 779 trades (soma dos `n_trades`); 28 aprendizados; 2 hipóteses motoras; 7/7 `ficar_de_fora`; tabela §5.3 do relatório confere linha por linha com o JSON até a 4ª casa decimal; pré 15 / pós 21.922 / pós-checkpoint 21.923 linhas; 17.544 contextos BTC 1h; zero ocorrências de `open_holdout` em `learning/` e no script de carga; `git diff 8f36eca..HEAD` (21 arquivos, +5969/−1) só em `learning/`, `reports/`, `scripts/`, `tests/`, `docs/`; os 8 commits de subfase existem.

**Divergências encontradas:**

| # | Divergência | Severidade |
|---|---|---|
| D1 | `RELATORIO_FASE3.md`: cabeçalho (linha 3) diz "aguardando auditoria final (Debi)" enquanto a §6 do mesmo documento já traz a auditoria final do coordenador; o commit `7a53dd1` diz "+ auditoria final". O cabeçalho foi escrito antes da §6 e não foi atualizado. | Importante |
| D2 | `docs/PROVA_ANCORA_EXTERNA.md` lista 3 checkpoints e hashes `b66c5aee…` / `94c7032f…`, mas o estado atual tem 4 checkpoints e hashes `91b2d120…` / `1686131d…` (conferido pela coordenadora via `sha256sum`). A regra de re-atestar a cada checkpoint foi violada na publicação de `67a164b8`. Um terceiro que siga o procedimento do doc falha na comparação, mesmo com manifesto e espelho íntegros. | Importante |
| D3 | O JSON da carga real (`storage/reports/primeira_carga_fase3_2026-12-08.json`) é citado no relatório como evidência ("15 experimentos, zero erros de regressão") mas **não foi enviado** no arquivo único (o `experiment_id` `f8d4663e…` aparece 0 vezes nele). O auditor recebeu a afirmação sem o artefato legível por máquina. Agravante: `storage/` está no `.gitignore` — o JSON só existe nesta máquina e dentro dos zips. | Bloqueador |
| D4 | Ordem do arquivo único põe a evidência decisiva depois do limite de leitura do auditor (ver Q2). Itens genuinamente ausentes do pacote, além de D3: `docs/PROVA_ANCORA_EXTERNA.md`, `scripts/verificar_ancora.py`, `docs/RELATORIO_CONCLUSAO_FASE2.md`, o binário `.sqlite`. | Bloqueador |
| D5 | O JSON do ensaio é a **2ª execução** (15/15 `ja_existia=True`, `aprendizados: 0`) e sobrescreveu a 1ª: o script grava sempre no mesmo nome, sem versionar por execução. Lido sozinho, contradiz a §5.1 ("28 aprendizados"). A 1ª execução ("24 s") não tem JSON sobrevivente; a 2ª durou 17,46 s. O "24 s" é não verificável a partir dos artefatos. | Importante |
| D6 | "21.923 linhas" conta só as 15 tabelas append-only; o banco tem 21.927 em 17 tabelas (`schema_meta: 2`, `sqlite_sequence: 2`). A convenção nunca é declarada. Um auditor que conte todas as tabelas encontra divergência inexistente. | Importante |
| D7 | Ensaio tem `approval_consumptions: 3`; banco real tem 0 — sem menção no relatório. Explicável (o seed do ensaio consome as aprovações; no real não houve consumo retroativo), mas não documentado. | Menor |
| D8 | `RELATORIO_CONCLUSAO_FASE2.md` §13: "Tabelas cobertas: 15" — no manifesto, o checkpoint `cefd9c7b` tem 1 entrada; a cobertura de 15 só vale cumulativamente (delta). A explicação existe só em `PROVA_ANCORA_EXTERNA.md` §4. | Menor |
| D9 | `RELATORIO_FASE3.md` §6 enumera o diff de forma incompleta: omite o próprio `docs/RELATORIO_FASE3.md` (299 linhas) do diff `8f36eca..HEAD`. | Menor |
| D10 | Valores antigos de PF do motor (§3.3: 0,81 vs 0,79; 1,46 vs 1,31) existem só em prosa — nenhum artefato os registra. Não verificável. | Menor |
| D11 | `RELATORIO_CONCLUSAO_FASE2.md` §5: "ef00056" (hash truncado errado; correto `ef000561`) e "o ajuste final está no commit seguinte" sem identificar o commit (é `04d98cd`). | Menor |
| D12 | Evidência de execução dos testes não está no repositório: "Ran 580 tests in 24.271s / OK" existe só no pacote ao Luffy; `evidencias/` não existe no repo. Quem clona o repo não confere o "OK" sem rodar a suíte. | Importante |

**Causas (Q3):** (1) relatórios escritos à mão a partir de saídas de ferramentas — copiar introduz erro de transcrição, omissão e dessincronia temporal; (2) atestação com ciclo de vida próprio, fora do checklist de publicação; (3) sobrescrita de artefatos; (4) empacotamento manual sem contrato (nenhuma lista fechada derivada das citações dos relatórios); (5) convenções implícitas; (6) evidência de execução fora do versionamento.

## Q4 — Por que os resultados `null` do bootstrap foram inicialmente tratados de maneira inadequada?

**Resposta curta:** a especificação diz "erro explícito" abaixo de 12 meses; a Fase 3 converte o erro em `None` silencioso e sem motivo — e o motor de aprendizado trata esse `None` como neutro, afirmando "evidência de vantagem" sem intervalo de confiança. O seletor é o único lugar correto.

**A cadeia do `None` (verificado no código):**

1. `strategies/bootstrap.py`: `MIN_MONTHS = 12` (linha 33); a docstring diz que abaixo de 12 meses o IC colapsa e o critério "limite inferior > 0" passaria trivialmente — por isso, **erro explícito**. A função nunca retorna `None`: levanta `ValueError` (`n_months < MIN_MONTHS` ou listas inválidas).
2. `learning/adapters.py`, `bootstrap_eval` (linhas 194–219): captura **qualquer** `ValueError` e devolve `None` em silêncio, sem registrar o motivo nem o `n_months`. As duas causas de `None` ("sem trades" e "< 12 meses") são indistinguíveis; pior: um erro de programação (listas com tamanhos diferentes) seria reclassificado como falta de evidência.
3. `learning/lab.py` (linhas 389–394, ~413–414): grava `bootstrap_ci_low/high = None` fielmente — até aqui, correto (ausência preservada, não convertida em zero). `LabConfig` fixa `bootstrap_seed = 7`, `bootstrap_n_resamples = 10000`.
4. `learning/selector.py` (linhas 208–215): critério 1 exige `ci_low is not None and ci_low > 0` — `None` → critério falso → `sem_evidencia` → `ficar_de_fora`. **Falha fechado, corretamente.** Ressalvas menores: o motivo não distingue "bootstrap ausente" de "limite inferior ≤ 0"; a ordenação em `recommend` (linhas 348–350) só é segura por invariante implícita (só chegam linhas aprovadas, com `ci_low > 0`).
5. `learning/engine.py` — **aqui está o tratamento inadequado:**
   - `_verdict` (linhas 153–162, conferido pela coordenadora): decide "com evidência de vantagem" só com expectância > 0 e PF > 1 — **ignora completamente o bootstrap**. O statement do aprendizado não menciona o IC.
   - `_global_confidence` (linha 220, conferida): `(_bootstrap_ci_low(ev) or 0) > 0` — `None` convertido em zero. Neste teste não gera falso positivo, mas é a convenção errada que o Atlas apontou. Além disso, confiança `"media"` é o default para n ≥ 30 mesmo com `ci_low` negativo ou ausente (ex.: MACD BTC 1h, `ci_low = -0,0059`, confiança `media`).
   - `simulation.py` (linhas 199–211): propaga `None` fielmente — correto.
6. `reports/cycle.py`: genérico, zero menções a bootstrap; `null` aparece sem explicação. `learning/monitor.py` (`write_monitoring_report`, linhas 247–303) nem inclui bootstrap nas seções.

**Consequência real (verificada no banco, só leitura):** 9 de 15 combinações com `bootstrap_ci_low: null` (60%) — todas com < 12 meses distintos de entrada (2, 4 ou 11 meses); as 6 com IC têm 13–25 meses. Três casos estão a 1 mês do corte (11 meses: VALE3/HGLG11/MXRF11 TrendRSI, 12–13 trades). **Nenhuma** das 6 com IC tem `ci_low > 0` (todos negativos: −0,0036; −0,0059; −0,0048; −0,0171; −0,0455; −0,0541). Seis aprendizados globais afirmam "com evidência de vantagem" com bootstrap `None` (ex.: MACD BTC 1d, 4 trades, expectância 13,12%, PF 2,68; MACD ETH 1d; MACD HGLG11; MACD MXRF11; TrendRSI HGLG11/MXRF11). Atenuante: são confiança `baixa` e não geraram hipóteses motoras. Mas a memória guarda como "evidência" o que o seletor rejeitaria por falta dela — as duas camadas discordam sobre o que `None` significa. As 2 hipóteses motoras (MACD BTC 1h) têm bootstrap calculado, mas com `ci_low` negativo, e o texto da hipótese também não menciona isso.

**Tratamento correto:** `null` = ausência de evidência, não zero, não neutro, não aprovação. Nunca converter `None` em 0; nenhum texto pode afirmar "evidência de vantagem" sem IC (ou deve qualificar: "estimativa pontual positiva, sem intervalo de confiança"); o motivo da ausência deve ser registrado (`sem_trades` vs `< 12 meses: n_months = k`).

**Divergência relatório × evidência (por omissão, não por número errado):** `RELATORIO_FASE3.md` diz corretamente que < 12 meses devolve `None` (linha 291, item 4), mas não lista quais 9 combinações, nem os meses, nem que nenhum `ci_low` é positivo, nem que os aprendizados afirmam vantagem sem IC.

## Q5 — Como garantir que os testes apresentados sejam realmente reproduzíveis?

**Estado atual:**

1. **O bootstrap é determinístico por construção, não por teste.** `bootstrap_seed = 7`, `n_resamples = 10000` (`lab.py` linhas 121–122), `random.Random(seed)` + meses ordenados; o `BootstrapResult` gravado inclui seed, n_resamples, n_months e ci. Mas não há teste que fixe a saída em duas execuções separadas (só `test_bootstrap_poucos_meses_devolve_none`). Determinismo desenhado, não verificado por regressão. E o `except ValueError` genérico significa que uma reexecução com bug de entrada produziria o mesmo `None` "deterministicamente" — determinismo não implica correção.
2. **Só o zip é (em tese) reproduzível.** Tem código, dados, `requirements.txt`, `.env.example` e comandos no README; testes de rede são mockados. Faltam: venv, passo `pip install` no README e `.git` (commits não verificáveis no pacote). E reproduzir exige o holdout (`test_learning_lab.py` lê `storage/history_4y/` no teste de regressão) — o holdout está no zip, então a reprodução é possível, mas ao custo de distribuir o holdout (ver erro I6).
3. **O slim, o arquivo único e os grupos A–E NÃO são reproduzíveis.** O slim não tem `storage/`, `requirements.txt`, comandos, nem `core/`/`strategies/` (a suíte de 580 nem pode ser coletada). Arquivo único e grupos são texto para leitura.
4. **A suíte não foi reexecutada neste diagnóstico** (os testes de regressão leem o holdout, fora do escopo autorizado). A afirmação 580/580 apoia-se no log incluído ("Ran 580 tests in 24.271s / OK"), não em execução própria. A contagem estática (580 métodos `def test_`, 134 novos) confere.

**O que garantir (propostas):** (a) teste de regressão de determinismo do bootstrap (seed 7, 10.000 resamples, saída fixada em duas execuções); (b) pacote único reproduzível por construção — código + dados + `requirements.txt` + venv + comandos + `.git` ou `COMMITS.txt`; (c) separar os testes que leem o holdout do pacote de auditoria (ou entregar hashes + relatório de execução em vez dos CSVs); (d) versionar `evidencias/` no repo com os logs de suíte e o hash do commit testado; (e) nunca afirmar "OK" sem o log bruto anexado.

## Q6 — Como evitar que uma auditoria seja considerada concluída sem todos os arquivos necessários?

**Proposta concreta — manifesto do pacote + recibo do auditor, com "sem recibo, sem veredito":**

1. **Manifesto do pacote gerado por script, não à mão** (`scripts/montar_pacote.py`): entrada = lista de evidências citadas nos relatórios (extraída por grep das citações) + arquivos da fase; saída = `pacote/manifest.json` com, por item, caminho, sha256, tamanho, commit git de origem e **qual afirmação ele sustenta**. O script **falha** se algum arquivo citado num relatório não existir no pacote. Isso teria barrado D3.
2. **Recibo de recebimento assinado pelo auditor antes do veredito:** o auditor confirma item a item (hash por hash) o que recebeu. Veredito sem recibo completo é, por desenho, "NÃO VERIFICADO — pacote incompleto", e o relatório do auditor deve listar **quais hashes faltam**, não apenas "arquivos ausentes". Se uma parte não chega, o recibo mostra exatamente qual — e a equipe reenvia só aquela parte, numerada.
3. **Ordem de leitura resistente a corte + teste de limite:** página 0 do pacote = resumo executivo de 1 página com o veredito pedido, os números centrais e os hashes — tudo que sustenta o veredito cabe no prefixo que o canal comprovadamente lê. Depois: saídas de ferramentas, depois relatórios, por último o código. Antes de enviar, simular o corte (truncar o pacote em 30% ou no limite conhecido do canal) e verificar que resumo + provas continuam legíveis. Isso teria barrado D4.
4. **Pacotes em partes numeradas com manifesto no início de cada parte:** cada parte redeclara o que contém e o que falta nas outras; o auditor confirma parte por parte (o limite de 5 arquivos por vez já era conhecido desde a Fase 2).
5. **Regra do arquivo citado:** todo arquivo citado num relatório deve estar no pacote, ou o relatório deve dizer explicitamente onde ele está e por que não está no pacote (ex.: ".sqlite não enviado por tamanho; verificação textual P-05 em seu lugar, com os dois hashes").

## Q7 — Como melhorar manifestos, checkpoints, hashes e a organização dos pacotes?

1. **Manifesto:** incluir em cada checkpoint um campo `coverage` explícito (`"delta"` hoje) e, por checkpoint, `tables_covered` + `state_hash` (hash do estado completo reconstruído). Alternativa mais simples: cada checkpoint registra **snapshot completo** (15 entradas) em vez de delta — custa 15 linhas por checkpoint e elimina a reconstrução da cadeia. Incluir também o `mirror_sha256` esperado, para o auditor conferir o espelho sem depender do doc de atestação.
2. **Atestação automática e versionada por checkpoint:** o script de publicação do checkpoint deve **regenerar** `docs/PROVA_ANCORA_EXTERNA.md` (ou emitir `docs/PROVA_ANCORA_<checkpoint-curto>.md`) com os hashes correntes e falhar se a atestação não for commitada junto. Nunca atestar à mão (corrige D2).
3. **Hash do manifesto na mensagem do commit de publicação:** ex.: `checkpoint 67a164b8… (manifesto sha256:91b2d120…)` — o commit passa a carregar a prova sem depender de outro documento.
4. **Convenção de contagem declarada num só lugar:** um arquivo `docs/CONVENCOES_CONTAGEM.md` (ou seção fixa dos relatórios) definindo que "linhas" = soma das 15 tabelas append-only, com `schema_meta` e `sqlite_sequence` excluídos; o script de verificação imprime **as duas** contagens. Resolve D6.
5. **Artefatos de carga versionados por execução:** nome com sufixo (`…_exec1.json`, `…_exec2.json`) + campos `execucao_n` e `motivo` dentro do JSON; nunca sobrescrever (corrige D5). O mesmo para `saida_testes_580.txt` — gerar `evidencias/` no repo com o log da suíte e o hash do commit testado (corrige D12).
6. **Pacote:** um diretório `pacote/` por auditoria com `manifest.json` (Q6.1), `README.md` de 1 página, evidências em ordem de veredito, e um script `scripts/verificar_pacote.py` que o auditor roda localmente e diz "COMPLETO/INCOMPLETO" antes de qualquer análise de mérito.
7. **Âncora externa de verdade (médio prazo):** publicar o hash do manifesto fora do controle do operador — hash no corpo de um commit público, gist ou serviço de carimbo de tempo (ex.: OpenTimestamps). Até lá, renomear o documento para "espelho local" onde o texto promete mais do que entrega, e registrar o limite em todo pacote. (O "espelho externo" hoje é `~/.orion-anchors/` — mesma VM, mesmo usuário, mesmo operador; o documento declara o limite honestamente na §6, mas o nome vende mais.)

## Q8 — Como garantir que as próximas entregas não dependam de explicações adicionais?

**Checklist mínimo de pacote autoexplicativo (tudo dentro do pacote, nada presumido do ambiente original):**

1. README de 1 página no topo: o que foi feito, o que se pede ao auditor (veredito), os números centrais e **3 comandos** para verificar tudo (suíte, âncora, banco-cópia). Se o auditor só ler essa página, sabe o que verificar e onde está cada prova.
2. Manifesto com hashes de tudo (Q6.1) — o auditor não precisa acreditar em nenhuma afirmação: cada número aponta para o arquivo + hash que o sustenta.
3. Todos os arquivos citados nos relatórios, nas mesmas versões — inclusive JSONs de carga, logs de testes e scripts de verificação. Nenhuma citação órfã (D3).
4. Saídas de ferramentas coladas, não só "OK": o log bruto ("Ran 580 tests… OK") e a saída do `verificar_ancora.py`, não um resumo em prosa.
5. Scripts executáveis com stdlib para cada verificação (âncora, pacote, integridade), com `exit 0 = confere`.
6. Glossário das convenções no README: contagem de linhas, manifesto delta, seed do ensaio vs banco real (D6, D7, D8).
7. Limitações conhecidas declaradas (holdout parcialmente exposto, âncora sem carimbo externo, `.sqlite` não enviado e por quê, com os hashes da cópia e do original).
8. Nada que exija o ambiente original: sem caminhos absolutos como prova, sem presumir acesso ao repo git ou ao `~/.orion-anchors`; o pacote carrega suas próprias cópias.
9. Ordem resistente a corte (Q6.3): veredito e provas primeiro, código por último; teste de truncamento antes do envio.

---

## Erros de processo encontrados (consolidado, sem corrigir nada)

### Bloqueador

| # | Erro | Evidência | Correção proposta |
|---|---|---|---|
| B1 | O pacote completo (zip) nunca chegou ao auditor; o canal forçou um slim que excluiu por desenho justamente `core/` e `strategies/` (P-01, P-03) | Zip em disco com tudo vs. listagem do slim; "Kaua não conseguiu enviar zip" | Escolher antes o canal que aceite o zip (ou dividir preservando o conjunto pedido). Nunca assumir que o auditor tem o contexto da Fase 2 — a conversa era nova. Se dividir, incluir `core/` e `strategies/` na primeira parte. |
| B2 | Nenhum log de envio: o que foi anexado, quando, em que ordem, em qual conversa | Nenhum registro confirma envio da parte 1 do slim nem dos grupos A–E | Checklist de envio com lista de arquivos + sha256 + data/hora + conversa, assinado pelo Kaua ("já") antes de considerar algo "enviado". Sem isso, "o Luffy não recebeu" é indemonstrável nos dois sentidos. |
| B3 | Evidência decisiva ordenada depois do limite de leitura do canal (~31%); o auditor nunca viu testes, saída 580, verificação do banco, manifesto nem relatório (D4) | Arquivo único: corte 31% = linha 2470, dentro de `memory.py`; seções decisivas em 40–95% | Ordem por importância para o veredito + resumo de 1 página no topo + teste de truncamento antes do envio (Q6.3). |
| B4 | JSON da carga real citado no relatório mas ausente do pacote (D3) | `experiment_id f8d4663e…` aparece 0 vezes no arquivo único | Manifesto do pacote gerado por script que falha se arquivo citado falta (Q6.1). |
| B5 | O motor de aprendizado afirma "com evidência de vantagem" sem intervalo de confiança: 6 aprendizados globais com bootstrap `None` (Q4) | `learning/engine.py` `_verdict` (linhas 153–162) ignora o bootstrap; banco real (só leitura) | `_verdict` deve receber o status do bootstrap e nunca afirmar vantagem sem IC; statement deve citar o IC ou sua ausência. |

### Importante

| # | Erro | Evidência | Correção proposta |
|---|---|---|---|
| I1 | README do slim afirma "os mesmos arquivos do pacote completo" — falso | Faltam `core/`, `strategies/`, `walkforward_report.py`, `requirements.txt`, dados | Listar explicitamente o que foi excluído e por quê; não afirmar equivalência. |
| I2 | Arquivo único sem cercas de código (4 ocorrências de `` ``` `` em 8.343 linhas) e separadores `---` ambíguos (34 para 20 seções); `## ` internos colidem com a estrutura | Contagem direta no arquivo | Regenerar com cercas válidas e delimitador único por seção; validar com parser antes de enviar. |
| I3 | Grupo E envia fragmento de 160 b como `.json` standalone — JSON inválido | `JSONDecodeError: Extra data: line 1 column 25` (conferido pela coordenadora) | Enviar o JSON completo, ou o trecho como `.txt` com cabeçalho explicando o corte. Nunca nomear fragmento como `.json`. |
| I4 | `evidencias/verificacao_banco_real.txt` (zip e slim) termina com Traceback | Últimas linhas: `sqlite3.OperationalError: no such table: performance_snapshots` após o veredito `ok` (conferido pela coordenadora) | Regenerar sem o traceback, ou documentar no próprio arquivo o que o erro significa. Um auditor que lê o fim do arquivo conclui falha. |
| I5 | O sha256 do `.sqlite` enviado (`f041519c…`) não corresponde a nenhum hash do pacote; P-05 cita outros dois (`4b6dfcf6…` cópia, `223ea6d6…` real) | `grep` por sha256 no pacote não retorna o hash do snapshot; `manifest.json` não traz sha256 do `.sqlite` | Incluir o `sha256sum` do snapshot no manifesto e no P-05, gerados no mesmo momento da cópia enviada. (Conteúdo lógico confere: 21.923 linhas nos três — o problema é só a amarração criptográfica.) |
| I6 | O zip distribui o holdout (`storage/history_4y/`, ~3,9 MB de CSVs) a um auditor externo | `unzip -l`: 12 arquivos em `storage/history_4y/` | Decidir e registrar: o auditor pode receber o holdout? Se não, separar os testes de regressão que leem `history_4y` do pacote (ou entregar hashes + relatório de execução). Hoje o "holdout fechado" não se sustenta na distribuição. |
| I7 | Atestação da âncora não refeita após o checkpoint `67a164b8`; doc versionado com hashes errados (D2) | `PROVA_ANCORA_EXTERNA.md` lista 3 checkpoints; hashes atuais `91b2d120…`/`1686131d…` (conferido via `sha256sum`) | Publicação de checkpoint regenera a atestação automaticamente e exige commit conjunto (Q7.2). |
| I8 | Cabeçalho do relatório contradiz a §6 do mesmo documento (D1) | `RELATORIO_FASE3.md` linha 3 vs §6; commit `7a53dd1` | Checklist de fechamento do relatório: status/cabeçalho revisado após o conteúdo final; revisão de coerência interna antes do commit. |
| I9 | Script de carga sobrescreve o JSON do ensaio; 1ª execução sem evidência sobrevivente (D5) | JSON do ensaio é a 2ª execução (`ja_existia: 15/15`) | Nome versionado por execução + campo `execucao_n` (Q7.5). |
| I10 | Sem recibo de recebimento do auditor; veredito "arquivos ausentes" sem listar quais hashes faltam | Veredito NÃO VERIFICADO lista nomes, não hashes | Recibo item a item antes do veredito; "sem recibo, sem veredito" (Q6.2). |
| I11 | Evidência de execução dos testes e JSONs de carga fora do git (D12, D3) | `storage/` ignorado; `evidencias/` inexistente no repo | Versionar `evidencias/` com logs de suíte + JSONs de carga (ou o manifesto com os hashes). |
| I12 | Convenção de contagem de linhas nunca declarada (D6) | "21.923" = 15 tabelas; banco tem 21.927 em 17 tabelas | Documento único de convenções + dupla contagem no script de verificação (Q7.4). |
| I13 | `bootstrap_eval` converte qualquer `ValueError` em `None` silencioso e descarta o `n_months` (Q4) | `learning/adapters.py` linhas 194–219 (conferido) | Capturar só o erro de poucos meses (ou distinguir as causas); registrar `n_months` e o motivo do `None` na avaliação. |
| I14 | Relatórios não explicam os `null`s de bootstrap; monitoramento nem inclui bootstrap (Q4) | `reports/cycle.py` zero menções; `monitor.py` linhas 247–303 sem seção de bootstrap | Relatório/monitoramento devem listar combinações sem IC, com meses e motivo; incluir seção de bootstrap no monitoramento. |
| I15 | `_global_confidence` converte `None` em 0 com `or 0` (Q4) | `learning/engine.py` linha 220 (conferido) | Checagem explícita de `None`; nunca `or 0` para ausência de evidência. |

### Menor

| # | Erro | Evidência | Correção proposta |
|---|---|---|---|
| M1 | Sem `.git/` no zip: commits citados no README não verificáveis | `unzip -l`: 0 ocorrências de `.git/` | Incluir `COMMITS.txt` com `git log --oneline` e `git rev-parse HEAD`. |
| M2 | README do pacote não traz o passo de criação do venv / `pip install` | README traz só os comandos de teste/verificação | Adicionar `python -m venv .venv && .venv/bin/pip install -r requirements.txt`. |
| M3 | Divergência não documentada: `integrity_reports` = 6 no `post_counts` da primeira carga (02:30) vs. 7 no snapshot e no P-05 (11:45) | JSON da primeira carga vs. contagens do snapshot | Documentar qual operação criou o 7º relatório entre 02:30 e 11:45. |
| M4 | `manifest.json` == `docs/memory_checkpoints.json` (duplicado, 10.918 b) e nenhum dos dois traz `publication_commit`; só o espelho traz | `diff` idêntico; `publication_commit` só em `espelho_checkpoint.json` | Documentar a diferença manifesto/espelho ou unificar. |
| M5 | Nenhum grupo contém as linhas 1–1821 de `memory.py` (grupo C só tem o resto) | Grupo C: só linhas 1822–2257 | Incluir `memory.py` completo no grupo C, ou registrar que o item 5 pedia literalmente só o resto. |
| M6 | Manifesto delta sem declarar cobertura por checkpoint; "15 tabelas" só vale cumulativamente (D8) | Checkpoint `cefd9c7b` tem 1 entrada no manifesto | Campo `coverage` + `tables_covered` por checkpoint, ou snapshot completo (Q7.1). |
| M7 | Diferença ensaio × real (`approval_consumptions` 3 vs 0) sem menção no relatório (D7) | Ensaio: 3 consumições do seed; real: 0 | Seção "ensaio × real: diferenças esperadas" no relatório de carga. |
| M8 | Enumeração incompleta do diff na §6 (falta o próprio relatório) (D9) | Diff `8f36eca..HEAD` inclui `docs/RELATORIO_FASE3.md` | Gerar a lista do diff por script em vez de escrever à mão. |
| M9 | Valores antigos de PF só em prosa; hash truncado errado e commit não identificado no relatório Fase 2 (D10, D11) | "ef00056" em vez de `ef000561`; commit `04d98cd` não identificado | Extrair números dos artefatos por script; revisar hashes e referências antes de publicar. |
| M10 | "Âncora externa" é espelho local na mesma VM, sem carimbo de tempo externo (limite declarado) | `~/.orion-anchors/`; `PROVA_ANCORA_EXTERNA.md` §6 declara o limite | Carimbo externo (OpenTimestamps/gist) no médio prazo; até lá, nomear corretamente e declarar o limite em todo pacote (Q7.7). |
| M11 | Motivo do critério 1 do seletor não distingue "bootstrap ausente" de "limite inferior ≤ 0" | `learning/selector.py` linhas 213–215 | Motivo específico quando `ci_low is None`. |
| M12 | Ordenação em `recommend` só é segura por invariante implícita (quebra com `TypeError` se o critério 1 mudar) | `learning/selector.py` linhas 348–350 | Defender explicitamente (`ci_low` não-`None` garantido ou chave segura). |
| M13 | Sem teste de regressão de determinismo do bootstrap | Só existe `test_bootstrap_poucos_meses_devolve_none` | Fixar a saída do bootstrap (seed 7, 10.000 resamples) em duas execuções. |

---

## Itens abertos / não verificados

1. **Envio do relatório ao Atlas via navegador: ABERTO.** A tentativa foi interrompida pelo usuário antes da confirmação. Não foi verificado se foi enviado; este diagnóstico não afirma envio.
2. **Recebimento dos grupos A–E pelo Luffy: sem confirmação.** Não há registro de envio da parte 1 do slim nem dos grupos A–E; resposta final do Luffy pendente.
3. **Texto integral da 3ª auditoria do Luffy:** não estava neste chat; os achados chegaram relayados. O veredito NÃO VERIFICADO da Fase 3 foi verificado via navegador pelo agente principal, mas o texto integral não está nos arquivos.
4. **Convenção de cauda do p-valor de R1 (`strategies/r1.py`):** pedida pelo Luffy (P-01); não verificada neste diagnóstico (fora do escopo dos três especialistas).
5. **Execução da suíte 580/580 e do legacy 14/14:** contagem estática confirma 580 métodos; o "OK" apoia-se no log incluído. A suíte **não foi reexecutada** neste diagnóstico (os testes de regressão leem o holdout, fora do escopo autorizado).
6. **Conteúdo do `.sqlite` de 7,9 MB:** verificado por cópia textual (P-05) e por leitura direta (ro) — o binário não foi enviado ao auditor; um terceiro sem o binário não pode recomputar hashes de linhas.
7. **Causa da classificação de `walkforward_report.py` como "truncado":** não determinada (ver Q2.3).
8. **Caveat de método:** dois subagentes registraram chamadas de ferramenta com falha durante a investigação (2 no de processo/governança, 1 no de pacotes). Os achados entregues foram conferidos pela coordenadora nos pontos mais consequentes (commits, `_verdict`/`or 0`, critério 1 do seletor, `bootstrap_eval`, 9 nulls + 6 ICs negativos no JSON, JSON inválido do grupo E, Traceback no `verificacao_banco_real.txt`, hashes do manifesto/espelho, corte de 31% na linha 2470 e `_retry_pending_commits` na linha 2713 do arquivo único). Onde um número divergiu do relatório do subagente (33,2% em vez de 34,1%), a correção da coordenadora prevalece neste documento.

## Fontes

- `docs/RELATORIO_FASE3.md` (lido na íntegra), `docs/FASE3_PROPOSTA_TECNICA.md` (lido na íntegra), `docs/RELATORIO_CONCLUSAO_FASE2.md`, `docs/PROVA_ANCORA_EXTERNA.md`, `docs/memory_checkpoints.json`, `storage/reports/primeira_carga_fase3_2026-12-08.json`, `storage/reports/primeira_carga_fase3_2026-12-08_ensaio.json`.
- Pacotes: `~/workspace/your_files/pacote-fase3-luffy/pacote_fase3_luffy.zip`, `~/workspace/pacote-fase3-luffy-slim/` (partes 1–2), `~/workspace/your_files/orion-fase3-luffy-arquivo-unico.md`, `~/workspace/pacote-fase3-luffy-grupos/` (A–E).
- Código citado: `learning/engine.py` (linhas 153–162, 176–181, 211–221), `learning/selector.py` (linhas 148–166, 208–215, 348–350), `learning/adapters.py` (linhas 194–219), `learning/lab.py` (linhas 121–122, 389–394), `strategies/bootstrap.py` (linha 33), `reports/cycle.py`, `learning/monitor.py` (linhas 247–303), `core/contracts.py` (linhas 361–368).
- Relatórios dos especialistas: `/tmp/diagnostico_fase3/01_pacotes.md`, `/tmp/diagnostico_fase3/02_bootstrap.md`, `/tmp/diagnostico_fase3/03_processo.md`.
- Git: `git log`/`git cat-file` dos 4 commits; HEAD `7a53dd1`; `git status` limpo.
- Banco real: somente leitura (`mode=ro`) — 21.923 linhas nas 15 tabelas append-only; 9 avaliações com `bootstrap_json` NULL; 14 aprendizados com "com evidência de vantagem" (globais + células de regime).
