# Fase 5 Etapa B — validação operacional final da infraestrutura

Data: 11/12/2026. Branch `fase4-motor-binario`. Desenho congelado:
`docs/FASE5_PRE_REGISTRO_V2.md`, hash
`c24ca800f010b9776fb7331db5f6ca1e5dc0f7a7ad9f5a593ac276bb48cd0c7d`
(reproduzido e confere; `binary/` intocado).

**Escopo cumprido:** exclusivamente ambiente isolado, dados
sintéticos e cópia descartável do registry. Forward real não
iniciado, nenhuma coleta ao vivo, holdout não acessado, sem Olymp
Trade, sem ordens/dinheiro real, relógio real não alterado.
Correções aplicadas somente em `scripts/fase5/etapa_b/`.

**Veredito:** infraestrutura operacionalmente pronta para o dia da
autorização, com os limites honestos da §5 — em especial: não há
inicialização automática após reboot comprovável nesta VM
(systemd de usuário sem barramento), e a sonda de relógio real
precisa ser confirmada no dia (`etapa_b.py relogio`) porque o UDP
NTP está bloqueado neste ambiente e o kernel marca STA_UNSYNC.

Reprodução completa: `python3 scripts/fase5/etapa_b/validacao_operacional.py`
(38 verificações, 0 falhas na execução registrada) e
`python3 scripts/fase5/etapa_b/teste_sintetico_b.py` (regressão).

## 1. Persistência após reinicialização

Fatos do ambiente, verificados: `systemctl --user` falha
("Failed to connect to bus: No medium found"), `loginctl` e
`timedatectl` também sem barramento, sem `chronyc`/`ntpq`, sem
`crontab`. A unidade systemd preparada é sintaticamente válida
(`systemd-analyze verify`, rc=0), mas **não foi possível provar
inicialização automática após reboot nesta VM** — linger e
sobrevivência do gerenciador de usuário não são verificáveis sem
barramento. O mecanismo real validado é o supervisor
(`supervisor.sh`), reescrito como watchdog:

- instância única por `flock` exclusivo detido pelo watchdog;
  segundo `start` recusado mesmo em corrida;
- reinício automático do serviço em falha, backoff 5→30 s, teto
  de 20 reinícios; saída limpa (código 0, parada registrada) não
  reinicia;
- `stop` só sinaliza processo cuja linha de comando confere
  (proteção contra PID reutilizado).

Teste de reinicialização simulada (processo filho decidindo grades
sintéticas, `kill -9` no meio, retomada após downtime de grades):
cadeia íntegra após o kill; nenhuma decisão duplicada; decisões
anteriores preservadas; grades perdidas registradas como lacunas;
retomada registrada no registry; cadeia íntegra após a retomada.
**Critério atendido** para perda/duplicação/fabricação. O que falta
é só o gatilho automático pós-reboot, que depende do ambiente —
após um reboot real, o `start` manual (ou systemd, se o barramento
existir então) retoma sem perda, com o downtime virando lacunas.

## 2. Persistência após deploy/substituição da VM

Os dados da Etapa B vivem em
`~/workspace/orion/storage/fase5/etapa_b`, dentro do home
persistente (volume btrfs montado em `/home/hatch`), que sobrevive
a reinício/substituição da VM; `/tmp` e diretórios de sistema, não.
Mesmo assim, backup/restauração foram implementados e provados,
porque persistência do home não substitui cópia conferível:

- `etapa_b.py backup <destino>`: copia registry, candles, ledger e
  âncoras com manifesto SHA-256 (hash/tamanho por arquivo, seq e
  hash final do registry, conferência de âncoras); recusa destino
  não vazio e registry/âncoras inválidos.
- `etapa_b.py restaurar <origem>`: só em destino vazio; confere
  manifesto, cadeia, seq/hash final e âncoras **antes** de copiar;
  backup adulterado (1 byte invertido) recusado.
- Simulação de substituição completa: backup feito, original
  destruído, restauração em diretório novo — registros, último
  seq, hash final e âncoras preservados; retomada continua a
  sequência sem duplicar; âncora adulterada detectada por
  `verificar-ancoras`.
- Duas instâncias simultâneas: trava exclusiva de instância
  (`servico.lock`, `flock` não bloqueante) — a segunda
  inicialização é recusada. Appends concorrentes de dois processos
  (400 registros): seq 0..399 único, cadeia íntegra.
- Falha durante a gravação: `kill -9` no meio de appends em loop
  (5 repetições) e cauda parcial fabricada — a cauda sem newline é
  detectada, posta em quarentena (`registry.jsonl.corrompido-*`),
  truncada e registrada como evento de qualidade no próximo
  append; nenhum registro parcial é aceito como válido e nenhum
  seq é duplicado. O mesmo tratamento vale para `candles.jsonl`.
- Corrupção no meio da cadeia: inicialização bloqueada **sem
  escrever nada** (antes, o código tentava registrar a parada no
  próprio registry corrompido e a leitura da cauda quebrava com
  JSON parcial — defeitos corrigidos nesta validação).
- fsync de arquivo e de diretório a cada append.

**Critério atendido:** nenhum registro desaparece silenciosamente,
é sobrescrito ou gera sequência duplicada nos cenários testados.
Truncamento de sufixo inteiro continua detectável somente via
âncora externa semanal commitada (limitação conhecida da
hash-chain, já prevista na V2 §6.2) — a âncora precisa ser
executada e commitada de fato toda semana.

## 3. Monitoramento automático do relógio

Implementado em `etapa_b.py` (`MonitorRelogio`, ativo em `run`):

- Sonda padrão: NTP (UDP/123, cliente mínimo sem dependências,
  offset com correção de metade do RTT); alternativa HTTPS
  `GET /time` da Coinbase — mesma fonte dos candles de referência,
  epoch com fração de segundo, offset corrigido por metade do RTT.
  A flag de sincronização do kernel (`adjtimex`, STA_UNSYNC) é
  registrada junto.
- Registro periódico do desvio no registry (evento de qualidade,
  no máximo a cada hora) e registro imediato em toda transição
  bloquear/desbloquear, com offset, fonte e limite. Cada decisão
  também carrega `offset_relogio_s`.
- **Bloqueio:** desvio ≥ 1 s ou desvio desconhecido (sonda falhou)
  ⇒ nenhuma decisão; a grade vira lacuna registrada com o desvio
  medido. Retorno somente após 2 sondagens seguidas abaixo do
  limite (sincronização confirmada).

Testes com desvios injetados, sem tocar o relógio real: 0,5 s
permite decisão; 1,0 s bloqueia; 2,0 s bloqueia; desconhecido
bloqueia; retorno exige as 2 confirmações (lacuna, lacuna,
decisão). Matemática do pacote NTP e da sonda HTTPS provada com
pacotes/transporte sintéticos (desvios de 0,5 s e 2,0 s medidos com
erro < 0,01 s).

Fato do ambiente que muda a operação: **UDP de saída está
bloqueado** para processos neste sandbox (`Operation not
permitted`) e o kernel marca **STA_UNSYNC** (maxerror 16 s) — a
VM não tem disciplina NTP visível. Na prática, a sonda operativa
será a HTTPS `/time` da Coinbase. No dia da autorização, antes de
iniciar, rodar `python3 scripts/fase5/etapa_b/etapa_b.py relogio`
e confirmar offset medido e fonte; se nenhuma sonda responder, o
serviço bloqueia decisões e registra lacunas — comportamento
seguro, mas o forward não anda até a fonte de tempo responder.

## 4. Defeitos encontrados e corrigidos (só infraestrutura)

1. Leitura do registry quebrava com cauda parcial (kill no meio do
   append) e a inicialização tentava escrever a parada no registry
   corrompido. Agora: quarentena registrada da cauda, recusa sem
   escrita em corrupção de cadeia.
2. Duas instâncias do serviço podiam decidir a mesma grade (a
   trava antiga era só por append). Agora: trava exclusiva de
   instância na inicialização.
3. Sem monitor de relógio (risco nº 3 da prontidão). Implementado
   com bloqueio ≥ 1 s, conforme §3.
4. Supervisor sem reinício automático, com corrida de pidfile e
   risco de sinalizar PID reutilizado. Reescrito como watchdog com
   flock, backoff, teto de reinícios e conferência de cmdline.
5. Candle já conhecido era sempre tratado como conflitante
   (comparação incluía `coletado_em`), gerando eventos de qualidade
   espúrios a cada rebusca. Comparação agora é só OHLCV.
6. Reconciliação rebuscava candles desde a primeira decisão a cada
   ciclo. Agora só das decisões sem desfecho.
7. Unidade systemd sem limite de reinícios (loop infinito em falha
   de integridade). `StartLimitBurst=5`/hora e `time-sync.target`.
8. Sem backup/restauração nem verificação de âncoras. Implementados
   com manifesto SHA-256 e recusa de destino não vazio/adulterado.

## 5. Limites honestos — o que não pôde ser provado aqui

- **Reboot real da VM e deploy real não foram executados** (proibido
  arriscar registros/ambiente). Provados: kill -9 + retomada,
  destruição + restauração de cópia descartável, supervisor com
  reinício. Não provado: algo subir sozinho após reboot — nesta VM
  não há mecanismo verificável para isso hoje.
- **Sonda NTP real não executada** (UDP bloqueado no sandbox;
  kernel STA_UNSYNC). Provadas a matemática e a alternativa HTTPS
  com transporte injetado; a medição real é passo do dia da
  autorização.
- Perda de energia no meio de fsync em hardware real não é
  simulável aqui; a defesa é fsync por registro + quarentena de
  cauda + âncora semanal commitada.
- O estimador continua treinando a cada partida (~30 s); grades do
  intervalo viram lacuna registrada, sem fabricação.
- Poder estatístico inalterado: com EV da ordem do observado na
  Etapa A (+0,26%), o desfecho esperado é futilidade/sem evidência.

## 6. Comandos do dia da autorização (não executados)

```bash
cd ~/workspace/orion
python3 scripts/fase5/etapa_b/validacao_operacional.py
python3 scripts/fase5/etapa_b/etapa_b.py relogio   # confirmar fonte/offset
python3 scripts/fase5/etapa_b/etapa_b.py verify
scripts/fase5/etapa_b/supervisor.sh start          # mecanismo real nesta VM
scripts/fase5/etapa_b/supervisor.sh status
scripts/fase5/etapa_b/supervisor.sh stop
python3 scripts/fase5/etapa_b/etapa_b.py ancora    # semanal + commit
python3 scripts/fase5/etapa_b/etapa_b.py backup <destino-fora-do-home>
```

Etapa B continua **não iniciada**, aguardando autorização expressa
do Kauã. Etapa C bloqueada até esclarecimento formal da Olymp
Trade. Holdout intocado; estratégia, parâmetros, hash e critérios
inalterados.
