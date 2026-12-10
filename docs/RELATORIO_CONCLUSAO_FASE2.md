# Relatório de conclusão da Fase 2 — ORION

Data: 07/12/2026. Missão de conclusão (diretriz de Kauã, transmitida
por Atlas). Implementação: Debi.

## 1. Resumo executivo

A Fase 2 tinha 7 pendências conhecidas depois das correções I2/I3:
R1 (colisão dos marcadores), R2 (consumo único da abertura do
holdout), A3 (backup com escrita concorrente), A4 (restauração com
escritor externo), R4 (`np.datetime64`), R5 (prova auditável da
âncora externa) e R6 (evidências das sementes). Todas foram
resolvidas — 5 com correção de código, 1 com prova auditável e 1
com avaliação documentada sem alteração de registros (R6).

Resultado: **446/446 testes** (404 anteriores + 42 novos), legacy
**14/14**, banco real íntegro (**15 linhas**, verificação ok),
checkpoint de conclusão `cefd9c7b-1656-404b-bbd9-6813169a0860`
publicado no commit `5c87a97f`, âncora externa verificada
(manifesto × espelho iguais, commits de publicação no git log).

Nenhum registro histórico foi alterado, nenhuma cadeia foi
reescrita, nenhuma estratégia foi modificada, o holdout NÃO foi
aberto (só criado o mecanismo de abertura autorizada) e a Fase 3
NÃO foi iniciada.

## 2. Todos os problemas encontrados

### R1 — Namespace dos marcadores reservados (Luffy)
`action:` e `phase:` dentro de `evidence_refs_json` podiam colidir
com evidências legítimas: `evidence_refs=("action: relatório de
teste",)` seria interpretado como vínculo de ação e sumiria do
round-trip. Além disso, a leitura aceitava silenciosamente
marcadores malformados (valor vazio) e conflitantes (dois valores
distintos para o mesmo vínculo).

### R2 — Consumo único da abertura do holdout (Luffy)
A aprovação de `abertura_holdout` não tinha consumo único. Mais
grave: **não existia ponto de abertura imposto**. O holdout são
arquivos em `storage/history_4y/` e as funções de divisão
(`strategies/holdout.py`) podiam ser chamadas por qualquer um; o
`guard_abertura_holdout` existia, mas nada o chamava e ele não
consumia nada. Não havia definição imposta do que é uma abertura,
uma sessão e uma leitura.

### A3 — Backup com escrita concorrente (Luffy)
`backup()` copiava o arquivo com `shutil.copy2` após um
`wal_checkpoint(TRUNCATE)`. Reproduzido antes da correção: com
escrita concorrente e WAL grande (auto-checkpoint durante a
cópia), **4 de 8 backups saíram rasgados** e foram descartados
(`integrity_check` falhou). A falha era ruidosa (o backup era
descartado, não declarado bom), mas sob carga metade dos backups
falhava. Causa: cópia de arquivo vivo sem garantia de consistência.
Defeito adicional encontrado no mesmo caminho: o nome do backup
usava só segundos (`%Y%m%d-%H%M%S`) — dois backups no mesmo
segundo se sobrescreviam silenciosamente.

### A4 — Restauração com escritor externo aberto (Luffy)
`restore()` não verificava se outro processo mantinha o banco
aberto: ele renomeava o arquivo vivo e copiava o backup por cima,
enquanto um escritor concorrente continuava escrevendo no inode
antigo (perda/divergência silenciosa).

### R4 — Compatibilidade com `np.datetime64` (Luffy/Atlas)
O caminho genérico (`.item()`) era perigoso para datas, provado
empiricamente nesta missão:
- `[ns]` devolve um **inteiro** (nanossegundos desde a época) —
  seria persistido como número, não como data;
- `[D]`/`[Y]`/`[M]`/`[W]` devolvem `date` (o JSON falha) e `Y`/`M`
  inventariam um dia (1º de janeiro / dia 1);
- NaT devolve `None` (ausência silenciosa, como o NaN).

### R5 — Prova auditável da âncora externa (Luffy)
O Luffy conferiu a consistência interna dos arquivos, mas não
conseguiu verificar a âncora global (`~/.orion-anchors`): o espelho
no pacote era uma cópia declarada, sem prova de publicação.

### R6 — Evidências das sementes (Luffy)
As três aprovações iniciais carregam métricas de backtest como
evidências (algumas negativas). Pedido: avaliar a substituição sem
alterar registros históricos ou quebrar hashes.

## 3. Solução aplicada para cada problema

### R1 — Prefixos reservados + validação explícita
Decisão: **manter os prefixos `action:`/`phase:`** (já aprovados
na I2/I3 e presentes no relatório/diff auditados) e fechar a
ambiguidade com validação explícita — a solução preferida pela
missão. Mudar os prefixos agora quebraria a compatibilidade com o
material já auditado sem ganho de segurança (a validação resolve
a colisão). Implementação:
- `ApprovalRecord.__post_init__` rejeita evidências que comecem
  com `action:`/`phase:` (erro com a palavra "reservado" e a
  orientação de usar os campos `action_id`/`phase_id`) e rejeita
  vínculos vazios (`""` ou só espaços).
- `get_approval` rejeita na leitura marcadores malformados (valor
  vazio) e conflitantes (dois valores distintos) — falha fechado,
  nunca adivinha o vínculo. Marcadores idênticos repetidos são
  idempotentes.
- Nenhum registro antigo é alterado: as 3 aprovações da semente
  não usam os prefixos e fazem round-trip exato (testado).

### R2 — `open_holdout()`: o ato de abertura, com consumo único
Identificação do ato real: não havia um. A abertura foi CRIADA
como função em `core/governance.py` (o módulo que já detém a
autorização), com import local de `strategies/holdout.py` para não
criar dependência de módulo entre core e strategies.
Semântica documentada (no código e aqui):
- **ABERTURA**: o ato único de autorizar a avaliação de UM
  candidato no holdout. Consome a aprovação e emite UMA sessão.
- **SESSÃO** (`HoldoutSession`, frozen): o contexto delimitado —
  um candidato (`"estrategia:simbolo:timeframe"`), um período
  (`dev_start_idx`, `dev_end_idx`, `n_rows`). Leituras dentro da
  sessão não precisam de nova autorização, mas não criam outra
  sessão nem reabrem o holdout.
- **LEITURA**: acesso às linhas do holdout dentro de uma sessão:
  `df[dev_end_idx:]` (o aquecimento são os `warm_up` candles antes
  de `dev_end_idx`, nunca avaliados).
Passos de `open_holdout(memory, approval_id, candidate, df,
requested_by, warm_up=250, dev_months=24, holdout_months=12)`:
1. valida o candidato (3 partes não vazias);
2. valida a aprovação: existe, aprovada, escopo `abertura_holdout`,
   vinculada à ação exata `abertura_holdout:<candidato>` — genérica
   ou antiga (sem vínculo) NÃO abre;
3. verifica os dados ANTES de consumir: calcula a divisão (24
   meses dev + 12 holdout) sobre o DataFrame; sem holdout legível,
   a abertura falha e NADA é consumido;
4. numa ÚNICA transação, revalida o não-consumo (fecha a janela de
   corrida) e consome em `approval_consumptions`;
5. emite a sessão.
`guard_abertura_holdout` passa a exigir o vínculo exato quando o
candidato é informado (pré-checagem, sem consumir); sem candidato,
mantém a checagem só de escopo (documentada como fraca — a
imposição real é `open_holdout()`). A recusa levanta `ValueError`
explícito e não consome nada. Não há sessões pré-existentes (nenhuma
foi emitida antes), então nada a preservar.

### A3 — API de backup online do SQLite
`backup()` passa a copiar com `sqlite3.Connection.backup()` (API
online), que produz um snapshot consistente mesmo com escritores
concorrentes (páginas alteradas durante a cópia são re-lidas).
Mantidos: `wal_checkpoint(TRUNCATE)` antes (ordena o WAL), o
sidecar do checkpoint vigente, a verificação posterior da cópia
(defesa em profundidade — cópia ruim continua sendo descartada) e
a retenção. Correções adicionais no mesmo caminho:
- nome do backup com microssegundos (`%Y%m%d-%H%M%S-%f`) — fim
  da sobrescrita silenciosa de dois backups no mesmo segundo;
- `backup()` dentro de uma transação levanta `BackupError`
  explícito (a API exige a conexão fora de transação).
Reprodução: antes, 4/8 backups descartados com carga grande;
depois, 8/8 ok nas duas condições (ver §10).

### A4 — Bloqueio de arquivo (flock) no lockfile
Cada `Memory` detém LOCK_SH no lockfile `<banco>.lock` durante
toda a sua vida (adquirido no `__init__`, antes de conectar;
liberado no `close()`). A restauração exige LOCK_EX
(`_exclusive_restore_lock`) ANTES de tocar em qualquer arquivo:
se outro processo (ou outra Memory no mesmo processo) mantém o
banco aberto, `restore()` levanta `RestoreError` sem tocar em
nada — o banco vivo fica intacto e a Memory recusada continua
utilizável (a conexão nem chega a ser fechada). O flock é
liberado pelo SO se o processo morrer: não há bloqueio órfão.
A abertura de uma Memory durante uma restauração em curso espera
(LOCK_SH bloqueante) e abre o banco já restaurado.
Limitação: sem `fcntl` (ex.: Windows), a guarda não existe —
documentado (ver §15).

### R4 — `datetime64_to_iso`: conversão explícita por unidade
Nova função em `core/contracts.py`, usada nos DOIS pontos de
conversão (`_normalize` em `core/memory.py` e `_canonical_value`
em `core/contracts.py`), antes do `.item()` genérico:
- NaT → `ValueError` (ausência, como o NaN);
- `D` → meia-noite UTC do dia; `h`/`m`/`s`/`ms`/`us` → o instante,
  em UTC (string ISO com `Z`);
- `ns` → só se exato em microssegundos (resto 0 ao dividir por
  1000); senão `ValueError` (perda de precisão);
- `ps`/`fs`/`as` → `ValueError` (sub-nanosegundo não representável);
- `Y`/`M`/`W` → `ValueError` (sem dia exato);
- qualquer outra unidade → `ValueError`.
A forma canônica é a string ISO: determinística, e a leitura
posterior devolve exatamente a string usada no hash.

### R5 — Script de verificação + atestação versionada
- `scripts/verificar_ancora.py` (só stdlib): compara manifesto ×
  espelho por checkpoint e por tabela (campos de conteúdo),
  imprime os SHA-256 dos dois arquivos e, com `--repo`, confere
  que cada `publication_commit` existe no git log. Saída 0 = ok.
- `docs/PROVA_ANCORA_EXTERNA.md`: atestação com os 3 checkpoints,
  os hashes do manifesto e do espelho no instante da atestação e a
  saída real da verificação, mais o procedimento para o Luffy
  conferir sozinho. Limite honesto registrado: a atestação prova
  que a cópia é idêntica ao arquivo global no instante atestado
  (hash publicado em git); não prova que o global não foi
  substituído depois — isso exigiria carimbo de tempo externo.

### R6 — Avaliação: NÃO substituir (documentado)
Conclusão após avaliar:
1. Os registros já estão persistidos no banco real, cobertos pela
   cadeia e pelos checkpoints — alterar o texto quebraria a
   verificação (qualquer mudança num campo persistido muda o hash
   recomputado; provado pelo experimento do `ALTER TABLE`).
2. As métricas são a evidência que JUSTIFICOU o estado registrado
   (é por elas que TrendRSI está REPROVADA e MACD EM
   INVESTIGACAO); removê-las apagaria a justificativa.
3. O escopo `nova_versao` autoriza o REGISTRO, não a performance —
   a métrica é contexto histórico, não endosso.
4. `scripts/seed_library.py` precisa reproduzir a semente
   exatamente (bancos demo devem coincidir com o banco real);
   mudar a evidência faria demos novos divergirem do histórico.
Não existe mecanismo de "correção" para aprovações (o
`correction_of` só existe para trades/contextos/avaliações), e
anexar um `ApprovalRecord` novo só para anotar criaria uma
aprovação que poderia ser confundida com autorização. A semântica
foi documentada no docstring do `seed_library.py` e nesta seção.
Se Atlas/Luffy discordarem, a decisão precisa ser explícita.

## 4. Arquivos modificados

| Arquivo | Mudança |
|---|---|
| `core/contracts.py` | R1: validação de prefixos reservados e vínculos vazios em `ApprovalRecord.__post_init__`; R4: `datetime64_to_iso` + interceptação em `_canonical_value` |
| `core/governance.py` | R2: `HoldoutSession`, `open_holdout()`, `guard_abertura_holdout` com vínculo; docstring atualizada |
| `core/memory.py` | R1: leitura rejeita marcadores malformados/conflitantes; R4: interceptação de datetime64 em `_normalize`; A3: backup pela API online + nome com microssegundos + guarda de transação; A4: lockfile flock (SH na vida, EX na restauração) |
| `scripts/seed_library.py` | R6: documentação da semântica das evidências (só comentário) |
| `scripts/verificar_ancora.py` | NOVO (R5): verificação independente da âncora |
| `tests/test_core_markers.py` | NOVO: 11 testes R1 |
| `tests/test_core_holdout_access.py` | NOVO: 13 testes R2 |
| `tests/test_core_numpy_datetime.py` | NOVO: 11 testes R4 |
| `tests/test_core_backup_concurrent.py` | NOVO: 3 testes A3 |
| `tests/test_core_restore_concurrent.py` | NOVO: 4 testes A4 |
| `docs/PROVA_ANCORA_EXTERNA.md` | NOVO (R5): atestação da âncora |
| `docs/RELATORIO_CONCLUSAO_FASE2.md` | NOVO: este relatório |

NÃO modificados: estratégias v1/MACD/V2, backtest, walk-forward,
R1 (entradas aleatórias), bootstrap, indicadores, coleta de dados,
`risk/`, dados do holdout.

## 5. Commits e hashes

- `c3e7c80` — conclusão Fase 2 (missão): código + testes + script
  de âncora (10 arquivos, +1431/−18).
- `5c87a97f` — checkpoint `cefd9c7b-1656-404b-bbd9-6813169a0860`
  (manifesto publicado).
- `82d1963` — atestação da âncora externa (R5) + este relatório
  (primeira versão). O ajuste final do §5 está no commit seguinte.
- Base: `fb22652` (transcrição das reauditorias do Luffy),
  `9aebdf7` (I2/I3), `b6b8cde` (esclarecimento do legacy),
  `ef00056` (checkpoint `7af95d9d` pós-I2/I3).

## 6. Testes criados

42 testes novos, em 5 arquivos:
- `tests/test_core_markers.py` (R1, 11): colisão `action:`/`phase:`
  (o exemplo do Luffy), construção direta, vínculos vazios,
  preservação exata de evidências legítimas, round-trip da
  aprovação legada, marcadores conflitantes/malformados na leitura
  (via escrita direta), marcadores idênticos idempotentes.
- `tests/test_core_holdout_access.py` (R2, 13): abertura com
  sucesso e consumo, segunda abertura recusada, vínculo com outro
  candidato, aprovação genérica, escopo errado, aprovação
  rejeitada, aprovação inexistente, candidato inválido, série curta
  sem consumo, reutilização simultânea (2 threads, exatamente uma
  vence), sessão frozen, guard com/sem candidato.
- `tests/test_core_numpy_datetime.py` (R4, 11): unidades D/s/ns
  (exato e com micros), forma canônica determinística, aninhado em
  FrozenDict, NaT, ns sub-microssegundo, Y/M/W, ps/fs/as, e o teste
  de que `[ns]` não vira inteiro silenciosamente.
- `tests/test_core_backup_concurrent.py` (A3, 3): processo escritor
  real durante backups, em 3 condições (carga pequena, carga grande
  de 2 KB/linha, lotes de 50 em transação). Cada backup: criado,
  verificado ok, prefixo consistente; o último reabre e verifica.
- `tests/test_core_restore_concurrent.py` (A4, 4): restauração
  recusada com escritor externo aberto, com escritor escrevendo,
  com transação aberta, e com segunda Memory no mesmo processo;
  em todos: banco intacto, sem suspeito, Memory utilizável; após o
  fechamento do escritor, a restauração funciona.

Nota de nome: o "R1" destes arquivos é o item R1 da missão
(marcadores) — NÃO o R1 de entradas aleatórias (`strategies/r1.py`).

## 7. Resultado dos testes individuais

```
test_core_markers:            Ran 11 tests — OK
test_core_holdout_access:     Ran 13 tests — OK
test_core_numpy_datetime:     Ran 11 tests — OK
test_core_backup_concurrent:  Ran 3 tests — OK
test_core_restore_concurrent: Ran 4 tests — OK
```

## 8. Resultado da suíte completa

```
Ran 446 tests in 20.675s
OK
```

446 = 404 (pós-I2/I3) + 42 novos. Nenhum teste antigo foi alterado
para passar (só os de backup ganharam o novo comportamento, sem
mudança de asserção). Legacy:

```
Ran 1 test in 1.180s
OK
```

1 método, 14 comparações (7 ativos × 2 estratégias), todas ok —
a suíte antiga FOI executada.

## 9. Resultado dos testes de concorrência

- R2 (reutilização simultânea): 2 threads com barreira, exatamente
  uma sessão emitida e uma recusa; 1 linha de consumo.
- A3 (backup concorrente): 3 condições, 4 backups cada — todos
  criados e verificados ok; nenhum descartado.
- A4 (restauração concorrente): 4 cenários de recusa segura +
  recuperação após o fechamento do escritor.
- Tempo: os testes de backup concorrente levam ~8–15 s (escrita
  real + cópias); os demais, < 5 s. Os diretórios temporários
  desses testes vão para `~/workspace/.orion-test-tmp` porque o
  `/tmp` deste ambiente é um tmpfs de 512 MB — a primeira execução
  encheu o disco (`database or disk is full`) e o teste foi
  ajustado (escrita ritmada + limite de linhas + diretório no
  workspace). Isso é ambiente, não código.

## 10. Resultado dos testes de backup e restauração

Reprodução A3 (antes da correção, script em `/tmp`, 8 backups por
condição, escritor contínuo):
- carga pequena: 8/8 ok (o WAL pequeno não forçava checkpoint);
- carga grande (2 KB/linha): **4/8 descartados** — cópia rasgada
  (`integrity_check` falhou, `*** in database main ***`).

Após a correção (mesma reprodução): **8/8 ok** nas duas condições.
Teste permanente (`tests/test_core_backup_concurrent.py`): 3
condições, 4 backups cada, todos ok e verificados; o último backup
de cada condição reabre numa Memory nova e verifica ok.

Restauração (`tests/test_core_restore_concurrent.py`): recusa
segura nos 4 cenários; após o fechamento do escritor, a
restauração funciona, o suspeito é preservado e o registro vai
para `docs/memory_restores.md` (cobertura herdada de
`test_core_backup.py`, 9/9 ok).

## 11. Resultado da compatibilidade NumPy

`tests/test_core_numpy_datetime.py`: 11/11 ok.
- Aceitos e convertidos para ISO UTC: `D` (meia-noite),
  `h`/`m`/`s`/`ms`/`us`, `ns` exato em microssegundos (com e sem
  fração de micros).
- Rejeitados com `ValueError` e nada persistido: NaT, `ns` com
  precisão sub-microssegundo, `Y`/`M`/`W`, `ps`/`fs`/`as`.
- Aninhado em `FrozenDict` (parameters de versão): a forma
  canônica é a mesma do hash; a leitura devolve a mesma string;
  `verify_integrity` ok depois.
- Os 6 testes anteriores de coerção NumPy (int/float/bool) seguem
  ok (parte dos 404).

## 12. Verificação do banco real

Somente-leitura (`verify_integrity(persist=False)`), após todas as
correções e antes do checkpoint de conclusão: **ok, 14 linhas**,
`chain_ok: True`, `checkpoint_ok: True`, zero divergências.
Após o checkpoint: **ok, 15 linhas**.

Contagem final: approvals 3, approval_consumptions 0,
strategy_versions 3, strategy_states 3, integrity_reports 6.
Nenhuma linha de negócio foi criada, alterada ou apagada nesta
missão — só relatórios de integridade (o comportamento documentado
da verificação). As 3 aprovações da semente seguem sem vínculo
(`action_id`/`phase_id` None) e não autorizam operações novas.

## 13. Checkpoint atualizado

- checkpoint_id: `cefd9c7b-1656-404b-bbd9-6813169a0860`
- integrity_report_id: `91c76267-9455-44b1-8df6-56c703b23d94`
- publication_commit: `5c87a97fa2eeffb0c8037c23c8ad3a6580a1844b`
- ok: True, pending: False
- Tabelas cobertas: 15 (todas as append-only).
- Entradas novas no manifesto: 1 (`integrity_reports`, seq 6 — a
  única tabela cuja ponta mudou desde o checkpoint anterior; o
  manifesto é idempotente e não duplica entradas inalteradas).
- Verificação pós-checkpoint: ok, 15 linhas.

## 14. Prova da âncora externa

Ver `docs/PROVA_ANCORA_EXTERNA.md` (atestação completa) e
`scripts/verificar_ancora.py` (script reproduzível).

Hashes atestados:
```
manifesto: sha256=b66c5aee26ca18f079a68a939bacdf3eaef3f2c9f76fc23a6c73b4617a8cb4c3
espelho:   sha256=94c7032fe03ece40ae0a68a128337363e8201c80a2444f42d8ab50f03552e8f2
```
Verificação (`verificar_ancora.py --repo .`): 3 checkpoints
conferidos (manifesto × espelho iguais por tabela), 3
`publication_commit` existentes no git log. RESULTADO: OK.

## 15. Riscos que ainda existam

1. **Abertura imposta só na API**: `open_holdout()` é o ato de
   abertura, mas nada impede tecnicamente a leitura direta dos
   arquivos em `storage/history_4y/` pelo sistema de arquivos.
   A imposição é por convenção de código + auditoria, não por
   permissão de SO. (Fora do escopo: mudar permissões de arquivos
   quebraria o fluxo de coleta.)
2. **flock indisponível sem `fcntl`** (ex.: Windows): a guarda A4
   não existe nessas plataformas. O código detecta e segue sem a
   guarda (documentado); a restauração continua verificando o
   backup, mas sem a prova de ausência de escritor.
3. **Restauração de backup adulterado**: a falha é detectada no
   passo 4 (após a troca dos arquivos), e o banco vivo fica com a
   cópia adulterada até decisão humana — comportamento pré-existente,
   fora do escopo desta missão (o teste só exige a recusa).
4. **Atestação da âncora é um instante**: um novo checkpoint muda
   manifesto e espelho (e os hashes). A atestação deve ser refeita
   após cada checkpoint.
5. **`np.timedelta64` não coberto**: fora do escopo de R4; segue
   pelo caminho genérico (`.item()` → int/timedelta).
6. **Testes de concorrência usam bancos temporários**, nunca o
   banco real — por desenho (nunca testar restauração no real).
7. **A3/A4 dependem do comportamento do SQLite/WAL**: a prova é
   empírica (reprodução + testes), não formal.

## 16. O que não foi possível verificar

1. **O texto integral da terceira auditoria do Luffy.** A missão
   (§2) afirma que ela aprovou com ressalvas e lista os achados
   (R1, R2, A3, A4, R4, R5, R6) — foi a partir desses achados,
   transmitidos por Atlas, que trabalhei. O texto completo da
   auditoria não estava neste chat; se existir, deve ser anexado
   ao registro (transcrição em `docs/`) para conferência.
2. **Execução dos testes pelo Luffy**: como nas auditorias
   anteriores, ele não executa a suíte no canal dele — as
   evidências de execução estão neste relatório e no pacote.
3. **Recomputação criptográfica dos hashes pelo auditor**: o
   Luffy verifica estruturalmente; a recomputação independente
   exige o banco e o script (ambos no pacote).
4. **Backup/restauração no banco real**: nunca executados no real
   (só em cópias e bancos temporários), por segurança.

## 17. Instruções reproduzíveis para Luffy auditar

A partir do repositório ORION, no commit `c3e7c80`:

```bash
# 1. Suíte completa (446 testes) e legacy (14 comparações)
.venv/bin/python -m unittest discover -s tests
.venv/bin/python -m unittest tests.test_exp0_legacy

# 2. Só os testes novos da missão
.venv/bin/python -m unittest tests.test_core_markers \
    tests.test_core_holdout_access tests.test_core_numpy_datetime \
    tests.test_core_backup_concurrent tests.test_core_restore_concurrent

# 3. Banco real, somente-leitura (não escreve nada de negócio)
.venv/bin/python -c "
import sys; sys.path.insert(0, '.')
from core.memory import Memory
m = Memory('storage/memory/orion_memory.sqlite')
r = m.verify_integrity(persist=False)
print(r.verdict, r.rows_checked, r.chain_ok, r.checkpoint_ok)
"

# 4. Âncora externa (manifesto + cópia do espelho, ambos no pacote)
python scripts/verificar_ancora.py docs/memory_checkpoints.json \
    <copia-do-espelho>.json --repo .

# 5. Diff completo da missão
git diff fb22652..c3e7c80 --stat
git diff fb22652..c3e7c80 -- core/ scripts/ tests/
```

Pontos de atenção para o auditor (declarados): R1 mantém os
prefixos `action:`/`phase:` com validação (não houve troca de
prefixo); R2 cria o ato de abertura (não existia ponto imposto);
A3 troca a cópia por arquivo pela API de backup online; A4 usa
flock (Linux); R4 rejeita unidades sem conversão exata; R6 é
avaliação documentada, sem alteração de registros; a atestação da
âncora vale para o instante documentado em
`docs/PROVA_ANCORA_EXTERNA.md`.
