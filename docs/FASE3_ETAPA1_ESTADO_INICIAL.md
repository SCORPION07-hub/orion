# Fase 3 — Etapa 1: estado inicial (Especialista 1 — Infraestrutura, backup e integridade)

Registro do estado do repositório e do banco **antes** de qualquer
correção da Etapa 1 (N1, N2). Branch `fase3-etapa1`, criada a partir
do HEAD `4af852c`.

- Data/hora do registro: 2026-12-10 ~23:17 UTC (18:17 -05)
- Responsável: Especialista 1 (N1, N2)

## Git — estado inicial

- Branch: `fase3-etapa1`
- HEAD: `4af852c` — "ORION: central de controle visual (somente leitura)
  + docs V1/V2/V2.1/V2.2, revisão integrada e auditoria de consolidação"
- HEAD anterior: `104bc33` — "Resposta à revisão da Etapa 3 (Atlas §15):
  14 erratas B5, R1/A7 N=10.000, SAMP-1, impactos, conflitos —
  preparação, sem implementação"
- `git status` no início da Etapa 1 (18:15 -05): limpo, exceto 2
  arquivos untracked — `dashboard/SPACE_BUILD.md` e
  `dashboard/space_data.json` (não tocados, não commitados nesta etapa).

> Observação: durante o backup (23:17 UTC) o `git status` passou a
> mostrar `learning/evolution.py` e `tests/test_learning_evolution.py`
> como modificados. Essas modificações **não** foram feitas pelo
> Especialista 1 (o trabalho deste especialista toca somente
> `core/memory.py`, `core/contracts.py`, `tests/` próprios e este
> documento) — são trabalho paralelo de outro especialista na mesma
> branch. Não foram commitadas aqui.

## Banco real — `storage/memory/orion_memory.sqlite`

- SHA-256 (antes do backup): `223ea6d6e5c237ebb79941bd48e5a523230f75ce23860664fa9ba8e46fdfc891`
- SHA-256 (depois do backup): `223ea6d6e5c237ebb79941bd48e5a523230f75ce23860664fa9ba8e46fdfc891`
  (inalterado — o backup não escreveu no banco real)
- `PRAGMA integrity_check`: `ok`
- `verify_integrity(persist=False)` pré-backup: veredito `ok`,
  `chain_ok=True`, `checkpoint_ok=True`, 21.923 linhas verificadas,
  0 divergências. (`persist=False`: nenhum relatório foi gravado no
  banco real.)
- Tabelas: 17 no `sqlite_master` (16 tabelas de dados + `sqlite_sequence`)

### Contagens por tabela (lidas em modo somente-leitura)

| Tabela | Linhas |
|---|---:|
| analysis_reports | 0 |
| approval_consumptions | 0 |
| approvals | 3 |
| contexts | 21.014 |
| evaluations | 15 |
| experiments | 15 |
| hypotheses | 17 |
| hypothesis_states | 17 |
| integrity_reports | 7 |
| learnings | 28 |
| performance | 15 |
| recommendations | 7 |
| schema_meta | 2 |
| strategy_states | 3 |
| strategy_versions | 3 |
| trades | 779 |
| **Total (tabelas de dados)** | **21.925** |
| sqlite_sequence (interna) | 2 |
| **Total contando sqlite_sequence** | **21.927** |
| **Total append-only** | **21.923** |

(O número "21.927" citado no briefing inclui as 2 linhas de
`sqlite_sequence`; o total das tabelas de dados é 21.925, das quais
21.923 append-only — `schema_meta` tem 2 linhas fora do append-only.)

## Checkpoint vigente

- `storage/memory/checkpoint_state.json`: `checkpoint_id`
  `67a164b8-38a1-45bb-8b3c-1407e0c0214d`, `stage: commit_feito`,
  `last_error: null`, `pending_commits: []`
- Último checkpoint no manifesto (`docs/memory_checkpoints.json`,
  também registrado no sidecar do backup): `56ac1d25-0aee-4df9-9eef-c5fc643ba2bd`
  (integrity_report `24ac8513-1229-4a60-9e90-48f72387a781`)

## Backup (API de backup online do SQLite)

- Caminho: `storage/memory/backups/orion_memory_20261210-231714-559636.sqlite`
  (diretório gitignored; o arquivo não entra no git)
- Sidecar: `storage/memory/backups/orion_memory_20261210-231714-559636.checkpoint.json`
  (checkpoint `56ac1d25-0aee-4df9-9eef-c5fc643ba2bd`, `phase_snapshot: false`)
- SHA-256 do backup: `4b6dfcf61cb9d01ba881e3e80cc434b672567cf2b165bfe50d4c9d1905f2f72a`
- Verificação da cópia (feita pelo próprio `Memory.backup()` e
  reconferida em modo somente-leitura): `PRAGMA integrity_check`
  `ok`, cadeia íntegra, 21.925 linhas — idênticas às do banco real.
- Nenhum restore foi testado no banco real (restore só em cópia
  `/tmp`, se necessário — não foi necessário nesta etapa).
