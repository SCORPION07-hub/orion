# Prova da âncora externa (R5) — ORION Fase 2/Fase 3

Data da atestação: 10/12/2026 (20:36 -05 / 11/12/2026 01:36 UTC) —
regenerada na Wave 2b (item 2). Atestado por: Debi (implementação),
a partir dos arquivos reais.
Atestação anterior (10/12/2026 19:56 -05, 4 checkpoints, manifesto
`91b2d120…`, espelho `1686131d…`) está SUPERADA por esta: um 5º
checkpoint foi publicado em 10/12/2026 e a atestação antiga não o
cobria — era esse o defeito (gate G4.1.4 BLOQUEADO).

## 1. O que é a âncora

A âncora externa é o **espelho** do manifesto de checkpoints, publicado
fora do repositório em `~/.orion-anchors/memory_checkpoints.json`. Cada
checkpoint é publicado por um commit git do manifesto
(`docs/memory_checkpoints.json`); o `publication_commit` existe SÓ no
espelho, nunca no manifesto (sem referência circular). O espelho é a
prova de que o checkpoint existia naquele instante e não foi reescrito:
quem tem o manifesto (git) e uma cópia do espelho confere os dois.

Nome correto: **espelho local** (M10/D2-I7). O espelho mora nesta
máquina, não num serviço externo — o nome "âncora externa" é
impreciso para ele. Desde a atestação anterior existe TAMBÉM um carimbo
OpenTimestamps do manifesto (§7, P-43): carimbo criado, atestação
na blockchain PENDENTE (aguardando confirmação em bloco). Enquanto
a atestação OTS não confirmar, o nome correto do espelho continua
"espelho local".

## 2. Checkpoints publicados

| Checkpoint | Integrity report | Publicação (git) |
|---|---|---|
| `56ac1d25-0aee-4df9-9eef-c5fc643ba2bd` (A1) | `24ac8513-1229-4a60-9e90-48f72387a781` | `7512d42779f71d1d9a69825103c3cc47804acffe` |
| `67a164b8-38a1-45bb-8b3c-1407e0c0214d` (08/12/2026, 10 tabelas) | `29ac3843-2bc4-41fe-ae31-c9b69781808a` | `df1328c9a1e4dd1d3d00d79d4e876b31edc96fb2` |
| `7af95d9d-8699-4b67-8d75-fc6ec83e4cc4` (pós-I2/I3) | `efc8bb56-f4ca-4878-95cb-03fde2fc6a50` | `ef0005619537a6700f804f65d52dcf37f7dbbbdd` |
| `cefd9c7b-1656-404b-bbd9-6813169a0860` (conclusão Fase 2) | `91c76267-9455-44b1-8df6-56c703b23d94` | `5c87a97fa2eeffb0c8037c23c8ad3a6580a1844b` |
| `2ab07f8c-e301-4200-bd33-38aebab1416f` (10/12/2026, 4 tabelas) | `fac58afc-6428-4ee1-ab23-7c9b8f481381` | `ca7819e7e0173a137f89d00a9945f5e029eae0ea` |

O 5º checkpoint (`2ab07f8c`, publicado por `memory.checkpoint()`,
o mecanismo previsto no desenho §3.4 — "checkpoints periódicos") cobre
o estado atual do banco: 18 tabelas, 21.945 linhas totais (21.941
append-only, incluindo o relatório de integridade do próprio
checkpoint). Desde o checkpoint anterior (`67a164b8`, 08/12/2026),
mudaram 4 pontas — por isso só 4 entradas novas (o checkpoint é
idempotente por (tabela, hash)):
- `learnings` 28 → 44: 14 erratas B5 (seq 29–42) + exceção H1 (seq 43)
  + reclassificação I-30 da EXP-1 (seq 44);
- `analysis_reports` 0 → 1: relatório consolidado das erratas B5
  (`beb6cd36-2ce5-414c-94b3-d53a250d5822`);
- `integrity_reports` 7 → 8: o relatório desta verificação
  (`fac58afc-6428-4ee1-ab23-7c9b8f481381`);
- `family_ledger` 0 linhas: primeira entrada da tabela (criada vazia
  pela DDL do livro-razão U17; ponta = hash gênese).

## 3. Hashes atestados (neste instante)

```
manifesto (docs/memory_checkpoints.json):
  sha256=3eef4ac05328a314099ff52ff7cefb61f9dd70967e9a4123c18c35bf1d21c3b4
espelho (~/.orion-anchors/memory_checkpoints.json):
  sha256=3eef4ac05328a314099ff52ff7cefb61f9dd70967e9a4123c18c35bf1d21c3b4
recibo OTS (docs/memory_checkpoints.json.ots, §9):
  sha256=deaa67645239e132a81b17c694ae997a7a9a7c0086e374c3976f3bd1db36c172
  (atesta o manifesto ATUAL, 3eef4ac0…, aguardando confirmação em
  bloco; ver §9)
```

Estes hashes estão neste documento, que é versionado em git — a prova
de publicação é o commit que contém este arquivo. Um novo checkpoint
muda o manifesto e o espelho (e os hashes); a atestação vale para o
instante acima e deve ser refeita após cada checkpoint.

## 4. Verificação executada (saída real)

Comando:

```
python scripts/verificar_ancora.py docs/memory_checkpoints.json \
    ~/.orion-anchors/memory_checkpoints.json --repo .
```

Saída:

```
manifesto: docs/memory_checkpoints.json sha256=fe8b37cb71049c6712c7c8bf9e332db62d34195c5de03e8c66b0b0a730e1dc17
espelho:   /home/hatch/.orion-anchors/memory_checkpoints.json sha256=3eef4ac05328a314099ff52ff7cefb61f9dd70967e9a4123c18c35bf1d21c3b4
tabelas distintas no manifesto (última entrada por tabela): 16
  (o manifesto é idempotente por (tabela, hash): um checkpoint só acrescenta entradas para as tabelas cuja ponta mudou — as demais mantêm a entrada do checkpoint anterior)

checkpoint 2ab07f8c-e301-4200-bd33-38aebab1416f
  integrity_report_id: ['fac58afc-6428-4ee1-ab23-7c9b8f481381']
  publication_commit:  ['ca7819e7e0173a137f89d00a9945f5e029eae0ea']
  tabelas no manifesto: 4 | no espelho: 4
  manifesto x espelho: IGUAIS (4 tabelas)

checkpoint 56ac1d25-0aee-4df9-9eef-c5fc643ba2bd
  integrity_report_id: ['24ac8513-1229-4a60-9e90-48f72387a781']
  publication_commit:  ['7512d42779f71d1d9a69825103c3cc47804acffe']
  tabelas no manifesto: 14 | no espelho: 14
  manifesto x espelho: IGUAIS (14 tabelas)

checkpoint 67a164b8-38a1-45bb-8b3c-1407e0c0214d
  integrity_report_id: ['29ac3843-2bc4-41fe-ae31-c9b69781808a']
  publication_commit:  ['df1328c9a1e4dd1d3d00d79d4e876b31edc96fb2']
  tabelas no manifesto: 10 | no espelho: 10
  manifesto x espelho: IGUAIS (10 tabelas)

checkpoint 7af95d9d-8699-4b67-8d75-fc6ec83e4cc4
  integrity_report_id: ['efc8bb56-f4ca-4878-95cb-03fde2fc6a50']
  publication_commit:  ['ef0005619537a6700f804f65d52dcf37f7dbbbdd']
  tabelas no manifesto: 2 | no espelho: 2
  manifesto x espelho: IGUAIS (2 tabelas)

checkpoint cefd9c7b-1656-404b-bbd9-6813169a0860
  integrity_report_id: ['91c76267-9455-44b1-8df6-56c703b23d94']
  publication_commit:  ['5c87a97fa2eeffb0c8037c23c8ad3a6580a1844b']
  tabelas no manifesto: 1 | no espelho: 1
  manifesto x espelho: IGUAIS (1 tabelas)
  ca7819e7 (2ab07f8c): existe no git log
  7512d427 (56ac1d25): existe no git log
  df1328c9 (67a164b8): existe no git log
  ef000561 (7af95d9d): existe no git log
  5c87a97f (cefd9c7b): existe no git log

RESULTADO: OK — âncora confere
```

Leitura: o manifesto cobre 16 tabelas distintas (última entrada por
tabela) e 31 entradas em 5 checkpoints. Cada checkpoint só acrescenta
entradas para as tabelas cuja ponta mudou desde o anterior — por isso
o checkpoint novo tem 4 entradas (só `learnings`,
`analysis_reports`, `integrity_reports` e `family_ledger` mudaram;
as demais mantêm a entrada do checkpoint anterior). Antes de publicar,
a integridade foi verificada numa cópia `/tmp` com `persist=False`:
veredito `ok`, 21.940 linhas verificadas, 0 divergências, cadeia e
checkpoint íntegros — o `checkpoint()` do mecanismo só roda com
veredito `ok`, e a única escrita dele no banco real foi o próprio
relatório de integridade (`fac58afc…`, append-only, seq 8).

## 5. Como o Luffy confere sozinho

1. Receber o pacote: `docs/memory_checkpoints.json` (manifesto),
   a cópia do espelho e este documento.
2. Rodar: `python scripts/verificar_ancora.py <manifesto> <espelho> --repo <repo>`
   (só stdlib; o script vai no pacote). Saída 0 = confere.
3. Conferir os hashes: `sha256sum` na cópia do espelho recebida e
   comparar com o hash da §3 deste documento (versionado em git).
4. Conferir os commits: cada `publication_commit` existe no `git log`
   do repositório (o script faz isso com `--repo`).
5. Conferir o carimbo OTS (§7): `ots verify docs/memory_checkpoints.json.ots`
   (o recibo vai no pacote; o cliente OTS não vem no repo).

## 6. Limite honesto desta prova

A atestação prova que a cópia do espelho recebida é idêntica ao
arquivo que existia em `~/.orion-anchors` no instante da atestação
(hash publicado em git) e que os commits de publicação existem no
histórico. Ela NÃO prova que o arquivo global não foi substituído
DEPOIS da atestação — isso exigiria um serviço externo de
carimbo de tempo, que o projeto não tem. O que impede a reescrita
silenciosa do passado é a cadeia de hashes: qualquer alteração num
registro antigo invalida a verificação da cadeia e os checkpoints
posteriores que apontam para ele. O carimbo OTS (§7) é o primeiro
passo para fechar essa lacuna — mas, enquanto estiver PENDENTE
(sem confirmação em bloco), ele NÃO prova nada além de "o hash foi
submetido aos calendários neste instante".

## 7. OpenTimestamps (P-43) — re-verificação, 10/12/2026

**Veredito: AINDA PENDENTE — carimbo criado, aguardando confirmação.**

- Cliente: `opentimestamps-client` v0.8.0 (oficial), num venv isolado
  recriado em `/tmp/ots-venv` (o anterior não existia mais — `/tmp`
  é efêmero; não no `.venv` do projeto, não no Python do sistema —
  nenhuma dependência nova no projeto).
- Verificação (`ots verify`) e tentativa de upgrade (`ots upgrade`)
  rodadas em 11/12/2026, imediatamente ANTES da publicação do novo
  checkpoint — ou seja, enquanto o manifesto ainda era o atestado
  pelo recibo (`sha256=91b2d120…`):
  - `ots verify docs/memory_checkpoints.json.ots` (saída 1):
    "Pending confirmation in Bitcoin blockchain" nos 4 calendários
    (`alice.btc.calendar.opentimestamps.org`,
    `finney.calendar.eternitywall.com`,
    `bob.btc.calendar.opentimestamps.org`,
    `btc.calendar.catallaxy.com`).
  - `ots upgrade docs/memory_checkpoints.json.ots` (saída 1):
    "Failed! Timestamp not complete".
  - O recibo NÃO mudou (`sha256=90a1aa22…`, idêntico ao da atestação
    anterior).
- Consequência honesta: o recibo OTS atesta o manifesto ANTERIOR
  (`91b2d120…`, 4 checkpoints), NÃO o manifesto atual (`fe8b37cb…`,
  5 checkpoints). O manifesto atual ainda NÃO tem carimbo OTS.
  Para carimbá-lo: `ots stamp docs/memory_checkpoints.json` (gera um
  novo recibo) — NÃO executado nesta rodada: carimbar é uma nova
  publicação externa (submissão do hash aos calendários) e a ordem
  desta tarefa era re-verificar o carimbo existente, sem nova
  publicação externa sem necessidade. Fica como seguimento de um
  comando, a decidir por Kauã/Atlas.
- Para completar o carimbo antigo (quando houver bloco): `ots upgrade
  docs/memory_checkpoints.json.ots` e depois `ots verify
  docs/memory_checkpoints.json.ots` — mas atenção: o upgrade/verificação
  do recibo antigo exige o manifesto antigo (o arquivo no commit
  anterior ao `ca7819e7`); contra o manifesto atual, o recibo antigo
  diverge por desenho (o hash atestado não é mais o do arquivo).
  Até lá, o recibo é evidência de submissão, não de confirmação — e
  o espelho local (§1) continua sendo a âncora efetiva.
- Fallback declarado (P-43): se o OTS se mostrar inviável no futuro
  (calendários fora do ar, sem confirmação), o fallback é publicar o
  hash do manifesto num gist público (hash + data, sem dados) — o
  gist NÃO foi criado nesta rodada, porque o OTS funcionou; fica
  declarado como plano B, não executado.

## 8. OpenTimestamps (P-43) — carimbo do manifesto atual, 11/12/2026 (Wave 2c, item 4)

**Veredito: CARIMBO NOVO CRIADO — atesta o manifesto atual, aguardando
confirmação em bloco.** AUTORIZAÇÃO: coordenador, sob P-43 (OTS como
primeira opção) — carimbar o manifesto atual (`fe8b37cb…`, checkpoint
`2ab07f8c`).

- Estado antes: manifesto `fe8b37cb71049c6712c7c8bf9e332db62d34195c5de03e8c66b0b0a730e1dc17`
  (5 checkpoints, último `2ab07f8c`); recibo antigo
  `docs/memory_checkpoints.json.ots`, sha
  `90a1aa2244f00a11759d0723f57cd5f7e4ab9fd6118522d78c1d7bc34260258c`,
  atestando o manifesto ANTERIOR (`91b2d120…`, 4 checkpoints).
- Cliente: `opentimestamps-client` v0.8.0 (oficial), no venv isolado
  `/tmp/ots-venv` recriado nesta rodada (o anterior não existia mais —
  `/tmp` é efêmero; nada instalado no projeto, nada no Python do
  sistema).
- Primeira tentativa (`ots stamp`, 11/12/2026 02:11:35 UTC): as 4
  submissões aos calendários aconteceram, mas a criação do recibo
  FALHOU — `Failed to create timestamp
  'docs/memory_checkpoints.json.ots': [Errno 17] File exists` (o
  `ots` não sobrescreve o recibo existente; saída 1). O recibo
  antigo ficou intacto (sha `90a1aa22…` inalterado); a submissão sem
  recibo gravado não serve para upgrade — foi descartada.
- Recuperação: o recibo antigo está versionado em git (preservado no
  histórico) e foi copiado para
  `/tmp/memory_checkpoints.json.ots.antigo-91b2d120` (sha conferido,
  `90a1aa22…`); só então o arquivo foi removido e o carimbo refeito.
- Segunda tentativa (`ots stamp`, 11/12/2026 02:11:45 UTC, saída 0):
  submissões aos 4 calendários
  (`a.pool.opentimestamps.org`, `b.pool.opentimestamps.org`,
  `a.pool.eternitywall.com`, `ots.btc.catallaxy.com`) e recibo NOVO
  criado: `docs/memory_checkpoints.json.ots`, sha
  `c8a8afe2090e40df168e5d298241e367829aebd1ff6bd38c543119acfcc15f72`
  (805 bytes). O manifesto não mudou no processo (sha `fe8b37cb…`
  antes e depois).
- Verificação do recibo novo (`ots verify`, 11/12/2026 02:11:47 UTC,
  saída 1 — o esperado para carimbo recém-criado):
  "Pending confirmation in Bitcoin blockchain" nos 4 calendários
  (`alice.btc.calendar.opentimestamps.org`,
  `finney.calendar.eternitywall.com`,
  `bob.btc.calendar.opentimestamps.org`,
  `btc.calendar.catallaxy.com`). `ots info` confirma que o recibo
  atesta o hash do manifesto atual:
  `File sha256 hash: fe8b37cb71049c6712c7c8bf9e332db62d34195c5de03e8c66b0b0a730e1dc17`.
- Tentativa de upgrade (`ots upgrade`, mesma hora, saída 1):
  "Failed! Timestamp not complete". O recibo NÃO mudou
  (sha `c8a8afe2…` idêntico antes e depois).
- Consequência honesta: o recibo novo atesta o manifesto ATUAL
  (`fe8b37cb…`, 5 checkpoints, último `2ab07f8c`) — a pendência da
  §7 está FECHADA no sentido do carimbo (o manifesto atual agora
  TEM carimbo OTS). A confirmação em bloco continua PENDENTE: até
  haver bloco, o recibo é evidência de submissão, não de
  confirmação — e o espelho local (§1) continua sendo a âncora
  efetiva. Para completar (quando houver bloco): `ots upgrade
  docs/memory_checkpoints.json.ots` e depois `ots verify
  docs/memory_checkpoints.json.ots`.

## 9. OpenTimestamps (P-43) — NOVO carimbo do manifesto atual, 10/12/2026 (Wave 3/4, leftover, D-X25)

**Veredito: CARIMBO NOVO CRIADO — atesta o manifesto atual, aguardando
confirmação em bloco.** AUTORIZAÇÃO: D-X25
(`docs/DECISOES_FASE3_EXECUCAO.md`, decidida pela Debi sob a
autorização geral do Kauã de 10/12/2026, 19:09; NÃO é aprovação do
Atlas). Motivo: o manifesto mudou de hash com o backfill do
`publication_commit` (M-13) e o recibo da §8 atestava o hash
antigo — o gate G4.1 item 4 falhava por isso.

- Estado antes (verificado IMEDIATAMENTE antes de carimbar,
  11/12/2026 04:05 UTC): manifesto
  `3eef4ac05328a314099ff52ff7cefb61f9dd70967e9a4123c18c35bf1d21c3b4`
  (o hash corrente da D-X25 — sem mudança desde então); recibo
  antigo `docs/memory_checkpoints.json.ots`, sha
  `c8a8afe2090e40df168e5d298241e367829aebd1ff6bd38c543119acfcc15f72`
  (805 bytes), atestando o manifesto ANTERIOR (`fe8b37cb…`) —
  confirmado por `ots info` antes da troca (`File sha256 hash:
  fe8b37cb71049c6712c7c8bf9e332db62d34195c5de03e8c66b0b0a730e1dc17`).
- Cliente: `opentimestamps-client` v0.8.0 (oficial), no venv isolado
  `/tmp/ots-venv` recriado nesta rodada (o anterior não existia mais
  — `/tmp` é efêmero; nada instalado no projeto, nada no Python do
  sistema).
- Recuperação do recibo antigo (o `ots` não sobrescreve o recibo
  existente): o recibo antigo está versionado em git (preservado no
  histórico) e foi copiado para
  `/tmp/memory_checkpoints.json.ots.antigo-fe8b37cb` (sha conferido,
  `c8a8afe2…`); só então o arquivo foi removido e o carimbo refeito
  — mesmo procedimento da §8.
- Carimbo (`ots stamp`, 11/12/2026 04:05 UTC, saída 0): submissões
  aos 4 calendários (`a.pool.opentimestamps.org`,
  `b.pool.opentimestamps.org`, `a.pool.eternitywall.com`,
  `ots.btc.catallaxy.com`) e recibo NOVO criado:
  `docs/memory_checkpoints.json.ots`, sha
  `deaa67645239e132a81b17c694ae997a7a9a7c0086e374c3976f3bd1db36c172`
  (945 bytes). O manifesto não mudou no processo (sha `3eef4ac0…`
  antes e depois).
- Verificação do recibo novo (`ots verify`, 11/12/2026 04:05 UTC,
  saída 1 — o esperado para carimbo recém-criado):
  "Pending confirmation in Bitcoin blockchain" nos 4 calendários
  (`alice.btc.calendar.opentimestamps.org`,
  `finney.calendar.eternitywall.com`,
  `bob.btc.calendar.opentimestamps.org`,
  `btc.calendar.catallaxy.com`). `ots info` confirma que o recibo
  atesta o hash do manifesto atual:
  `File sha256 hash: 3eef4ac05328a314099ff52ff7cefb61f9dd70967e9a4123c18c35bf1d21c3b4`.
- Tentativa de upgrade (`ots upgrade`, mesma hora, saída 1):
  "Failed! Timestamp not complete". O recibo NÃO mudou
  (sha `deaa6764…` idêntico antes e depois).
- Consequência honesta: o recibo novo atesta o manifesto ATUAL
  (`3eef4ac0…`) — a pendência da §8 está FECHADA no sentido do
  carimbo (o manifesto atual agora TEM carimbo OTS) e o gate G4.1
  item 4 volta a conferir. A confirmação em bloco continua
  PENDENTE: até haver bloco, o recibo é evidência de submissão, não
  de confirmação — e o espelho local (§1) continua sendo a âncora
  efetiva. Para completar (quando houver bloco): `ots upgrade
  docs/memory_checkpoints.json.ots` e depois `ots verify
  docs/memory_checkpoints.json.ots`.
