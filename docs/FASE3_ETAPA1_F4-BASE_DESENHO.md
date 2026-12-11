# F4-BASE — Desenho da base da Fase 4 (Fase 3, Etapa 1)

**Status:** PREPARAÇÃO — desenho, não implementação. Nenhum diretório,
arquivo ou `.gitignore` foi criado ou alterado para escrevê-lo.
**BLOQUEADO POR DECISÃO: P-01, P-02, P-06–P-10** — nenhuma parte
deste desenho pode ser executada enquanto essas decisões estiverem
pendentes.

**Data:** 10/12/2026. **Autor:** Especialista 4 (Etapa 1 da Fase 3).
**Repositório:** `~/workspace/orion`, branch `fase3-etapa1`, HEAD
`4af852c` (+ commit EVO-1 `09b2b02`).

**Fontes:** `docs/DIAGNOSTICO_ATUALIZACAO_ORION.md` §2 (F4-BASE) e §8;
`docs/PLANO_ATUALIZACAO_ORION.md` §1 (tabela-mestre F4-BASE), §6
fases A (etapa 10.1) e C (C9, C10), §8 DH-§8.1, DH-F4.1, DH-F4.7–F4.9,
DH-F4.13, DH-F4.4; `docs/REVISAO_INTEGRADA_ETAPA3.md` §7 P-01, P-02,
P-06–P-10; `docs/FASE4_ARQUITETURA_TECNICA.md` §4.1.1 (G4.1), §4.1.2,
§4.2.1.2 (congelamento), §4.2.5.1–4.2.5.3, §4.9.2, §10 (etapas
10.1/10.3/10.4). Estado atual verificado neste HEAD (ausências
conferidas por `ls`/`grep`, não herdadas).

**Regra de método deste documento:** os valores `period_end` dos
manifestos de `storage/history_4y/` **não foram lidos** aqui
(proibido nesta tarefa). Os instantes de congelamento citados no §3
vêm da tabela já publicada em FASE4 §4.2.1.2 — a conferência
script × manifesto é trabalho da implementação, após P-06.

---

## 1. O problema (F4-BASE, resumo)

A Fase 4 não tem base no repositório. Verificado neste HEAD, nada
existe de:

- `storage/forward/` (nem `lotes/`);
- `evidencias/`;
- `docs/CONVENCOES_CONTAGEM.md`;
- `docs/FREEZE_FORWARD_v1.json`;
- `scripts/montar_pacote.py`, `scripts/verificar_pacote.py`,
  `scripts/verificar_preparacao_fase4.py`;
- `segment="forward"` em qualquer código (`grep` em `learning/`,
  `core/` retorna zero ocorrências);
- exceção `!storage/forward/` no `.gitignore` — que hoje ignora
  `storage/` integralmente (linha `storage/`), sem exceção.

Não é defeito do sistema atual — é ausência da base da próxima fase.
Bloqueia o início da Fase 4, não a operação atual. E a base só é
criada após o gate morto ser substituído (plano §6, C9): sem P-01,
criar a base seria construir a fundação de uma fase formalmente
bloqueada.

---

## 2. Layout de diretórios (desenho)

```
orion/
├── storage/
│   └── forward/                  # NOVO — dados forward versionados
│       ├── coinbase/             # por fonte
│       │   ├── BTC_1h_forward.csv    # série acumulada (DERIVADA dos lotes)
│       │   ├── BTC_1d_forward.csv
│       │   ├── ETH_1d_forward.csv
│       │   └── lotes/            # fonte de verdade: 1 arquivo imutável por lote
│       │       ├── BTC_1h_<batch_id>.csv
│       │       ├── BTC_1h_<batch_id>.json   # manifesto do lote
│       │       └── ...
│       ├── brapi/
│       │   ├── PETR4_1d_forward.csv
│       │   ├── VALE3_1d_forward.csv
│       │   └── lotes/
│       └── yahoo/
│           ├── HGLG11_1d_forward.csv
│           ├── MXRF11_1d_forward.csv
│           └── lotes/
├── evidencias/                   # NOVO — versionado
│   ├── suite_<AAAAMMDD_HHMMSS>_<commit-curto>.txt   # log bruto da suíte (G4.1 item 2)
│   ├── envios_<fase>.md          # log de envio com confirmação do Kaua ("já")
│   └── preparacao_fase4_<data>.md  # relatório do gate G4.1
├── docs/
│   ├── CONVENCOES_CONTAGEM.md    # NOVO — §3 deste documento (rascunho)
│   └── FREEZE_FORWARD_v1.json    # NOVO — gerado por script, nunca à mão (§4)
├── scripts/
│   ├── montar_pacote.py          # NOVO — §5.1
│   ├── verificar_pacote.py       # NOVO — §5.2
│   └── verificar_preparacao_fase4.py  # NOVO — gate G4.1, §5.3
└── .gitignore                    # ALTERAR — exceção !storage/forward/ (§6)
```

**Regras do layout (FASE4 §4.2.5.1–4.2.5.3):**

- **Lotes são a fonte de verdade.** Cada lote é imutável: nunca
  editado, nunca sobrescrito. O arquivo acumulado
  (`<SIMBOLO>_<tf>_forward.csv`) é **derivado** dos lotes
  (regenerável a partir deles) — só contém candles aceitos, ordenado,
  deduplicado.
- **Separação total dos mundos.** Backtest e laboratório
  (`strategies/`, `learning/lab.py`) leem **somente**
  `storage/history_4y/` e `storage/history/` — os carregadores
  recebem uma lista permitida de diretórios e **recusam** qualquer
  caminho sob `storage/forward/`. Três barreiras: física (diretórios),
  contratual (`data_manifest_ref` obrigatório em todo
  `EvaluationRecord`) e testada (teste de regressão de separação).
  O único fluxo permitido entre os mundos é o warm-up de avaliações
  forward com a cauda do histórico congelado pré-freeze —
  unidirecional (histórico → aquecimento de forward), nunca o inverso.
- **Holdout fora dos pacotes forward.** `storage/history_4y/` **não**
  entra em pacotes forward (I6): o "holdout fechado" não se sustenta
  se ele é distribuído junto.
- **Volume estimado (FASE4 §4.2.5.2):** ~15 mil candles/ano nas 7
  séries; BTC 1h ~8,7 mil linhas/ano, ≈ 600 KB/ano — o versionamento
  em git é viável.

---

## 3. `docs/CONVENCOES_CONTAGEM.md` — rascunho da convenção de contagem

Texto proposto para o documento (a criar na implementação, após
P-01/P-02). Os números abaixo foram **verificados por consulta
somente-leitura (`mode=ro`) ao banco real neste HEAD** — não herdados
de documento anterior.

### 3.1 A convenção

> **Convenção de contagem do ORION (v1).** O banco tem **17 tabelas**.
> Duas contagens são usadas, e nenhuma contradiz a outra:
>
> - **Total geral: 21.927 linhas** — todas as 17 tabelas, incluindo
>   as tabelas de sistema.
> - **Append-only: 21.923 linhas** — as 15 tabelas append-only, que
>   são as que entram na cadeia de hashes e no `verify_integrity()`.
>
> A diferença (4 linhas) são as tabelas de sistema, fora da cadeia:
> `schema_meta` (2 linhas) e `sqlite_sequence` (2 linhas). Quem conta
> "todas as tabelas" encontra 21.927; quem conta "a memória
> append-only" encontra 21.923. Ambas estão certas — e todo relatório
> deve declarar qual contagem está usando.

### 3.2 Contagem por tabela (verificada em 10/12/2026, HEAD `4af852c`)

| Tabela | Linhas | Na cadeia? |
|---|---|---|
| contexts | 21.014 | sim |
| trades | 779 | sim |
| learnings | 28 | sim |
| evaluations | 15 | sim |
| experiments | 15 | sim |
| performance | 15 | sim |
| hypotheses | 17 | sim |
| hypothesis_states | 17 | sim |
| recommendations | 7 | sim |
| integrity_reports | 7 | sim |
| approvals | 3 | sim |
| strategy_versions | 3 | sim |
| strategy_states | 3 | sim |
| approval_consumptions | 0 | sim |
| analysis_reports | 0 | sim |
| **Subtotal append-only (15)** | **21.923** | |
| schema_meta | 2 | não |
| sqlite_sequence | 2 | não |
| **Total geral (17)** | **21.927** | |

### 3.3 Notas que o documento deve conter

1. **Origem do 7º `integrity_reports` (M3, explicado no diagnóstico
   §6):** o JSON da carga registra `integrity_reports: 6` porque o
   7º relatório (`29ac3843…`) é o relatório da verificação do próprio
   checkpoint `67a164b8`, persistido depois da captura do
   `post_counts`. O documento deve declarar isso, para que um auditor
   não tome o 7 como divergência.
2. **Manifesto delta (M6/D8):** o manifesto de checkpoint traz campo
   `coverage` explícito (`delta` vs. completo) e `tables_covered` —
   "15 tabelas" só vale cumulativamente; o checkpoint de conclusão
   tem 1 entrada.
3. **Dupla contagem no gate:** `scripts/verificar_preparacao_fase4.py`
   (G4.1 item 3) imprime as **duas** contagens — 15 tabelas
   append-only **e** total nas 17 tabelas — e falha se divergirem
   desta convenção.
4. **Atualização:** a tabela do §3.2 é um instantâneo datado. O
   documento deve registrar a data e o HEAD da contagem, e a regra de
   atualização (recontar por consulta `mode=ro` a cada checkpoint de
   publicação, nunca editar os números à mão).

---

## 4. `docs/FREEZE_FORWARD_v1.json` — especificação do documento

**Gerado por script, nunca digitado à mão** (FASE4 §4.2.1.2, §10.1).
O script gerador ainda não existe — é o "script do freeze" do P-12
(ver `docs/FASE3_ETAPA1_H1_ANALISE.md` §5). Este desenho especifica
o documento que ele deve gerar.

### 4.1 Conteúdo

```json
{
  "documento": "FREEZE_FORWARD_v1",
  "versao": 1,
  "gerado_por": "scripts/gerar_freeze_forward.py",
  "gerado_em": "<ISO 8601 UTC>",
  "git_commit": "<HEAD no momento da geração>",
  "series": [
    {
      "simbolo": "BTC",
      "timeframe": "1h",
      "fonte": "coinbase",
      "congelamento": "2026-12-06T20:00:00Z",
      "manifesto_sha256": "<sha256 do JSON de manifesto lido>",
      "manifesto_arquivo": "storage/history_4y/coinbase/BTC_1h.json",
      "collected_at": "2026-12-06T21:49:14Z"
    }
  ],
  "sha256": "<sha256 do próprio documento>"
}
```

Uma entrada por série (7 séries). Campos por entrada: `simbolo`,
`timeframe`, `fonte`, `congelamento` (o `period_end` do manifesto),
`manifesto_sha256`, `manifesto_arquivo`, `collected_at`.

### 4.2 Instantes esperados (tabela publicada em FASE4 §4.2.1.2)

| Série | TF | Fonte | Congelamento | `collected_at` |
|---|---|---|---|---|
| BTC | 1h | coinbase | 2026-12-06T20:00:00Z | 2026-12-06T21:49:14Z |
| BTC | 1d | coinbase | 2026-12-05T00:00:00Z | 2026-12-06T21:49:17Z |
| ETH | 1d | coinbase | 2026-12-05T00:00:00Z | 2026-12-06T21:49:22Z |
| PETR4 | 1d | brapi | 2026-12-04T03:00:00Z | 2026-12-06T21:56:46Z |
| VALE3 | 1d | brapi | 2026-12-04T03:00:00Z | 2026-12-06T21:56:47Z |
| HGLG11 | 1d | yahoo | 2026-12-04T13:00:00Z | 2026-12-06T21:56:48Z |
| MXRF11 | 1d | yahoo | 2026-12-04T13:00:00Z | 2026-12-06T21:56:49Z |

**Os valores acima são citados da tabela publicada — não lidos dos
manifestos.** O script gerador deve **conferir** cada `period_end`
lido contra esta tabela e falhar fechado em qualquer divergência.
As séries congelam em instantes **diferentes** — não existe um único
"início do forward" global, e nenhum relatório pode afirmar um.

### 4.3 Regras

- **Definição de forward (D-4.2.1.1):** um candle é forward se e
  somente se o seu `timestamp` for **estritamente maior** que o
  instante de congelamento da sua série. `timestamp <= congelamento`
  é dado histórico e **nunca** é forward, mesmo que coletado ao vivo
  hoje.
- **Convenção B3 1d (D-4.2.1.3):** Brapi marca o pregão às 03:00 UTC
  e o Yahoo às 13:00 UTC — a identidade do pregão é a data em
  `America/Sao_Paulo`, não o instante UTC.
- **Forward recuperável (D-4.2.1.4):** candles com `timestamp >
  congelamento` coletados após o fechamento contam como forward
  (critério é o timestamp), marcados com proveniência `backfill`
  (vs. `ao_vivo`).
- **Imutabilidade:** uma vez gerado e commitado, o documento nunca é
  editado — qualquer correção gera `FREEZE_FORWARD_v2.json` com o
  motivo registrado. O `sha256` do documento é a sua identidade.
- **Dependência de decisão:** a geração exige P-06 (DH-F4.7, os 7
  instantes aprovados) e P-12 (o script do freeze e sua forma de
  leitura dos manifestos). Sem P-06, não há o que congelar; sem P-12,
  não há como gerar sem criar um caminho novo de leitura do holdout
  fora de regra.

---

## 5. Especificação dos scripts

Todos em stdlib apenas (FASE4 §4.9.2, §4.1.1). Nenhum deles autoriza
experimento sozinho; nenhum escreve no banco real.

### 5.1 `scripts/montar_pacote.py` (stdlib, `exit != 0` = pacote inválido)

**Entrada:** lista de evidências citadas nos relatórios (extraída por
grep das citações) + arquivos da fase. **Saída:** diretório `pacote/`
com `manifest.json` e `recibo.md`.

1. **Manifesto gerado, não escrito à mão:** por item — caminho,
   `sha256`, tamanho, commit git de origem e **qual afirmação ele
   sustenta**. **Falha** se algum arquivo citado num relatório não
   existir no pacote.
2. **Recibo do auditor:** `pacote/recibo.md` — o auditor confirma
   item a item, hash por hash, o que recebeu, **antes** do veredito.
   Veredito sem recibo completo é "NÃO VERIFICADO — pacote
   incompleto"; o relatório do auditor lista **quais hashes faltam**.
3. **Ordem resistente a corte:** página 0 = `README.md` de 1 página
   com o veredito pedido, os números centrais e os hashes. Depois:
   saídas brutas; depois relatórios; por último o código. **Teste de
   truncamento antes do envio:** truncar o pacote em 30% e verificar
   que resumo + provas continuam legíveis; o resultado vai para o log
   de envio.
4. **Partes numeradas:** cada parte redeclara o que contém e o que
   falta nas outras; `core/` e `strategies/` vão na **primeira**
   parte. Nunca afirmar equivalência com o pacote completo quando
   houver exclusão — listar o que foi excluído e por quê.
5. **Atestação automática:** a publicação de checkpoint regenera a
   atestação com os hashes correntes e falha se não for commitada
   junto. O manifesto traz, por checkpoint, `coverage` (`delta` vs.
   completo), `tables_covered` e `mirror_sha256`.
6. **Arquivo único, se necessário:** regenerado com cercas de código
   válidas e **um delimitador único por seção**; validado com parser
   antes do envio. Fragmento nunca é nomeado `.json`.
7. **Hashes amarrados:** o `sha256sum` do snapshot `.sqlite` enviado
   vai no manifesto, gerado no mesmo momento da cópia enviada. O
   binário `.sqlite` **não** vai em arquivo de texto.
8. **Holdout no pacote (P-09 / DH-F4.4):** por padrão o pacote
   **não** inclui `storage/history_4y/`. Os testes de regressão que
   leem o holdout ficam fora do pacote; entregam-se hashes +
   relatório de execução. Se o auditor precisar reproduzir, a
   decisão é explícita de Kaua/Atlas e registrada no pacote.
9. **Âncora:** todo pacote declara que o "espelho externo" é local
   (`~/.orion-anchors/`, mesma VM) e que não há carimbo de tempo
   externo. Até haver carimbo externo, o nome correto é "espelho
   local", não "âncora externa".
10. **Checklist de envio com log:** lista de arquivos + `sha256` +
    data/hora + conversa + confirmação do Kaua ("já"), assinada antes
    de qualquer item contar como "enviado". O log fica em
    `evidencias/envios_<fase>.md`, versionado.
11. **Glossário de convenções no README:** contagem de linhas,
    manifesto delta, seed do ensaio vs. banco real, limitações
    conhecidas declaradas.

**Testes de aceitação (FASE4 §4.9.3 item 2):** pacote com arquivo
citado faltando falha; pacote truncado em 30% mantém resumo legível.

### 5.2 `scripts/verificar_pacote.py` (stdlib)

**Função:** o auditor roda localmente e o script responde
**"COMPLETO" ou "INCOMPLETO"** antes de qualquer análise de mérito —
não audita mérito.

1. Lê `pacote/manifest.json`; para cada item, verifica existência,
   `sha256` e tamanho.
2. Verifica que o recibo (`pacote/recibo.md`) existe e lista todos os
   hashes do manifesto (recibo incompleto → INCOMPLETO).
3. Verifica que `scripts/verificar_ancora.py` está incluído no pacote
   (com `exit 0 = confere`).
4. Saída: `COMPLETO` (exit 0) ou `INCOMPLETO` + lista exata dos itens
   faltantes/divergentes (exit != 0). Nunca um veredito de mérito.
5. Não lê `storage/history_4y/` nem o banco real — só o pacote.

**Testes de aceitação:** responde COMPLETO no pacote íntegro e
INCOMPLETO com a lista exata quando falta um arquivo ou um hash
diverge.

### 5.3 `scripts/verificar_preparacao_fase4.py` — gate G4.1 (stdlib, `exit 0 = pronto`)

**Função:** gate de integridade — falha fechado; qualquer item
reprovado bloqueia 4.2+. Itens, **nesta ordem** (FASE4 §4.1.1):

1. **Git:** `git rev-parse HEAD` registrado no relatório de
   preparação; `git status --porcelain` vazio. O commit testado é o
   commit congelado — nunca "o código atual, seja ele qual for".
2. **Suíte:** execução completa com log bruto gravado em
   `evidencias/suite_<AAAAMMDD_HHMMSS>_<commit-curto>.txt`
   (versionado). Exigência: 580/580 + legacy 14/14, **ou o número
   vigente após as correções de 4.1** — o número novo passa a ser o
   piso, registrado no relatório, nunca afirmado de memória.
   *(Nota: a suíte medida nesta Etapa 1 foi 581 testes com 1 falha
   pré-existente em `test_structure` — streamlit no requirements.txt
   — ver relatório EVO-1. O piso vigente precisa ser redefinido na
   implementação do gate, não assumido como 580.)*
3. **Banco:** cópia via API online de backup (A3, nunca cópia de
   arquivo com WAL aberto); `PRAGMA integrity_check` = `ok`;
   `PRAGMA foreign_key_check` sem violações; `verify_integrity()`
   com veredito `ok`. Contagem **dupla** impressa: linhas nas 15
   tabelas append-only **e** total nas 17 tabelas (convenção §3).
4. **Cadeia e checkpoints:** último checkpoint presente na cadeia;
   manifesto confere com o espelho (`mirror_sha256` incluído);
   atestação da âncora **regenerada automaticamente** — se
   `docs/PROVA_ANCORA_EXTERNA.md` estiver desatualizada em relação
   ao checkpoint corrente, o gate falha (corrige D2/I7).
5. **Biblioteca:** as 3 versões registradas com os estados atuais
   conferidos contra o log `strategy_states`: `trend_rsi v1.0.0`
   REPROVADA, `macd v1.0.0` EM INVESTIGACAO, `trend_rsi_breakout
   v2.0.0` REPROVADA. Nenhuma transição pendente sem
   `ApprovalRecord`.
6. **Ponto de partida do bootstrap:** o relatório de preparação lista
   explicitamente as 9 avaliações com IC `null` (com `n_months` e
   motivo) e as 6 com IC (hoje todas com `ci_low < 0`). Nada sobre
   bootstrap é assumido — é listado.
7. **Congelamento forward confirmado (§4.2.1.2):** os 7 instantes de
   congelamento conferidos contra os manifestos JSON de
   `storage/history_4y/` (campo `period_end`) antes da primeira
   coleta. Resolução registrada: o último contexto no banco é
   2025-12-06 (fim da janela de desenvolvimento, não o
   congelamento) — o congelamento vem dos manifestos dos arquivos
   de 4 anos, não do banco.

**Saída:** relatório `evidencias/preparacao_fase4_<data>.md` + exit 0
(pronto) ou != 0 (bloqueado, com o item reprovado nomeado). O gate
**não autoriza experimento sozinho** — a autorização continua sendo
a decisão humana P-02 por experimento.

---

## 6. `.gitignore` — alteração desenhada (NÃO aplicar sem P-07)

Estado atual (verificado): `storage/` ignorado integralmente, sem
exceção; `*.csv` e `*.parquet` ignorados globalmente.

Alteração proposta (FASE4 §4.2.5.2):

```gitignore
storage/*
!storage/forward/
!storage/forward/**
```

**Cuidados registrados (plano §1, GITIGNORE):**

- A exceção `!storage/forward/` precisa vir **depois** da regra
  `storage/` e ser testada (`git check-ignore` / `git status` após
  criar um lote de ensaio) — a ordem das regras decide se a exceção
  vale.
- `*.csv` global continua ignorando CSVs fora de `storage/forward/`
  — verificar que a exceção de diretório prevalece sobre a regra de
  extensão para os lotes (testar com um CSV de ensaio antes de
  commitar dados reais).
- `evidencias/` é **versionado** por desenho (FASE4 §4.9.1) — **não**
  deve ser ignorado. A correção GITIGNORE (cobrir `*.sqlite` fora de
  `storage/` e `*.log`) deve ser aplicada junto, sem conflitar com a
  exceção.
- **Retenção dos lotes (P-07):** confirmar a retenção — os lotes são
  imutáveis e versionados; nada os apaga. A decisão deve dizer se há
  limite de retenção (não proposto: retenção total, volume ~600
  KB/ano em BTC 1h).

---

## 7. Emenda de vocabulário `forward` (P-08 / DH-F4.13)

- O vocabulário de segmentos ganha `forward` (além de
  `desenvolvimento`, `validacao`, `holdout`). A emenda é **aditiva**:
  `learning/lab.py` passa a aceitar `segment="forward"` e as tabelas
  existentes (`experiments`, `trades`, `evaluations`, `contexts`)
  passam a registrar linhas forward — nunca tabelas separadas
  (`forward_trades` etc. foi rejeitado: duplicaria o esquema de
  auditoria sem ganho de prova).
- O laboratório continua recusando `holdout`.
- Sinais e trades forward usam as tabelas existentes com
  `segment="forward"` — e nunca as tabelas de desenvolvimento. A
  separação é por segmento, testada por regressão: nenhuma função de
  backtest/walk-forward/R1/bootstrap aceita um DataFrame cuja origem
  seja forward.
- **Sem P-08, nenhum `segment="forward"` pode ser escrito** — o
  vocabulário congelado (C-?) não admite o valor.

---

## 8. Quais decisões destravam cada parte

| Parte da base | Decisão que destrava | Decisor | Estado |
|---|---|---|---|
| Toda a base (criação de diretórios, docs e scripts) | **P-01** (DH-§8.1 / DH-F4.2) — substituir o gate morto do Luffy | Kauã/Atlas | **Pendente** |
| Toda a base (qualquer implementação da Fase 4) | **P-02** (DH-F4.1) — autorizar o início da Fase 4; **Kauã NÃO autorizou iniciar a Fase 4 em 10/12/2026** | Kauã | **Pendente — negado por ora** |
| `docs/FREEZE_FORWARD_v1.json` + script gerador | **P-06** (DH-F4.7) — aprovar os 7 instantes de congelamento por série | Kauã/Atlas | **Pendente** |
| Exceção `!storage/forward/` no `.gitignore` + retenção dos lotes | **P-07** (DH-F4.8) | Kauã/Atlas | **Pendente** |
| `segment="forward"` (emenda aditiva do vocabulário) | **P-08** (DH-F4.13) | Kauã/Atlas | **Pendente** |
| Holdout no pacote de auditoria (padrão: não; hashes + relatório) | **P-09** (DH-F4.4) | Kauã/Atlas | **Pendente** |
| Coleta forward (cron; sem ela o patamar 0 nunca é atingido) | **P-10** (DH-F4.9) — hospedagem do agendador de coleta | Kauã/Atlas | **Pendente** |
| Script do freeze (leitura dos manifestos do holdout) | **P-12** (E12) — incluir o script no inventário H1; sessão com aprovação ou leitura só de manifestos | Kauã/Atlas | **Pendente** |

**Ordem de destravamento (plano §6):** P-01 → P-02 → (P-06, P-07,
P-08, P-09 em qualquer ordem entre si, todas antes da primeira
coleta) → P-10 (decidir; implementação na Fase 4). P-12 pode ser
decidida junto com P-06, pois o script do freeze é quem gera o
documento que P-06 aprova.

**Gate de saída da fundação (FASE4 §10.1):** DDL abre banco de teste;
`verify_integrity()` ok; freeze confere com os manifestos de 4 anos.
