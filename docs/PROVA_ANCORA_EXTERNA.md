# Prova da âncora externa (R5) — ORION Fase 2

Data da atestação: 07/12/2026 (após o checkpoint de conclusão da Fase 2).
Atestado por: Debi (implementação), a partir dos arquivos reais.

## 1. O que é a âncora

A âncora externa é o **espelho** do manifesto de checkpoints, publicado
fora do repositório em `~/.orion-anchors/memory_checkpoints.json`. Cada
checkpoint é publicado por um commit git do manifesto
(`docs/memory_checkpoints.json`); o `publication_commit` existe SÓ no
espelho, nunca no manifesto (sem referência circular). O espelho é a
prova de que o checkpoint existia naquele instante e não foi reescrito:
quem tem o manifesto (git) e uma cópia do espelho confere os dois.

## 2. Checkpoints publicados

| Checkpoint | Integrity report | Publicação (git) |
|---|---|---|
| `56ac1d25-0aee-4df9-9eef-c5fc643ba2bd` (A1) | `24ac8513-1229-4a60-9e90-48f72387a781` | `7512d42779f71d1d9a69825103c3cc47804acffe` |
| `7af95d9d-8699-4b67-8d75-fc6ec83e4cc4` (pós-I2/I3) | `efc8bb56-f4ca-4878-95cb-03fde2fc6a50` | `ef0005619537a6700f804f65d52dcf37f7dbbbdd` |
| `cefd9c7b-1656-404b-bbd9-6813169a0860` (conclusão Fase 2) | `91c76267-9455-44b1-8df6-56c703b23d94` | `5c87a97fa2eeffb0c8037c23c8ad3a6580a1844b` |

## 3. Hashes atestados (neste instante)

```
manifesto (docs/memory_checkpoints.json):
  sha256=b66c5aee26ca18f079a68a939bacdf3eaef3f2c9f76fc23a6c73b4617a8cb4c3
espelho (~/.orion-anchors/memory_checkpoints.json):
  sha256=94c7032fe03ece40ae0a68a128337363e8201c80a2444f42d8ab50f03552e8f2
```

Estes hashes estão neste documento, que é versionado em git — a prova
de publicação é o commit que contém este arquivo. Um novo checkpoint
muda os dois arquivos (e os hashes); a atestação vale para o instante
acima e deve ser refeita após cada checkpoint.

## 4. Verificação executada (saída real)

Comando:

```
python scripts/verificar_ancora.py docs/memory_checkpoints.json \
    ~/.orion-anchors/memory_checkpoints.json --repo .
```

Saída:

```
manifesto: docs/memory_checkpoints.json sha256=b66c5aee26ca18f079a68a939bacdf3eaef3f2c9f76fc23a6c73b4617a8cb4c3
espelho:   /home/hatch/.orion-anchors/memory_checkpoints.json sha256=94c7032fe03ece40ae0a68a128337363e8201c80a2444f42d8ab50f03552e8f2
tabelas distintas no manifesto (última entrada por tabela): 15
  (o manifesto é idempotente por (tabela, hash): um checkpoint só acrescenta entradas para as tabelas cuja ponta mudou — as demais mantêm a entrada do checkpoint anterior)

checkpoint 56ac1d25-0aee-4df9-9eef-c5fc643ba2bd
  integrity_report_id: ['24ac8513-1229-4a60-9e90-48f72387a781']
  publication_commit:  ['7512d42779f71d1d9a69825103c3cc47804acffe']
  tabelas no manifesto: 14 | no espelho: 14
  manifesto x espelho: IGUAIS (14 tabelas)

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
  7512d427 (56ac1d25): existe no git log
  ef000561 (7af95d9d): existe no git log
  5c87a97f (cefd9c7b): existe no git log

RESULTADO: OK — âncora confere
```

Leitura: o manifesto cobre 15 tabelas distintas (última entrada por
tabela). Cada checkpoint só acrescenta entradas para as tabelas cuja
ponta mudou desde o anterior — por isso o checkpoint de conclusão tem
1 entrada nova (só `integrity_reports` mudou: o relatório da própria
verificação do checkpoint).

## 5. Como o Luffy confere sozinho

1. Receber o pacote: `docs/memory_checkpoints.json` (manifesto),
   a cópia do espelho e este documento.
2. Rodar: `python scripts/verificar_ancora.py <manifesto> <espelho> --repo <repo>`
   (só stdlib; o script vai no pacote). Saída 0 = confere.
3. Conferir os hashes: `sha256sum` na cópia do espelho recebida e
   comparar com o hash da §3 deste documento (versionado em git).
4. Conferir os commits: cada `publication_commit` existe no `git log`
   do repositório (o script faz isso com `--repo`).

## 6. Limite honesto desta prova

A atestação prova que a cópia do espelho recebida é idêntica ao
arquivo que existia em `~/.orion-anchors` no instante da atestação
(hash publicado em git) e que os commits de publicação existem no
histórico. Ela NÃO prova que o arquivo global não foi substituído
DEPOIS da atestação — isso exigiria um serviço externo de
carimbo de tempo, que o projeto não tem. O que impede a reescrita
silenciosa do passado é a cadeia de hashes: qualquer alteração num
registro antigo invalida a verificação da cadeia e os checkpoints
posteriores que apontam para ele.
