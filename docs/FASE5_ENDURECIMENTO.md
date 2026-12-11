# Fase 5 — Endurecimento final da infraestrutura da Etapa B

Data: 11/12/2026. Ordem do Kauã: "termine a fase 5 sem problemas,
corrija os erros, não mascare eles".

**A Fase 5 não está concluída e não pode ser concluída agora.** Ela
só termina quando a coleta prospectiva atingir os critérios
registrados (alvo n_eff = 2.551, teto de 18 meses, marcos
O'Brien-Fleming 638/1.276/1.913/2.551) e a Etapa D for executada.
Encurtar, simular o futuro ou declarar conclusão seria mascaramento.
Este endurecimento elimina os erros e riscos corrigíveis que
poderiam comprometer a coleta até o fim. Motor congelado (`binary/`,
hash `c24ca800f010b9776fb7331db5f6ca1e5dc0f7a7ad9f5a593ac276bb48cd0c7d`),
estratégia, parâmetros e critérios não foram alterados. Sem dinheiro
real, ordens, corretora/Olymp, holdout ou recalibração.

## Erros encontrados e corrigidos (causa raiz + prova)

### 1. Candles buscados logo após o fechamento vêm incompletos — o erro grave

Evidência (primeira hora do forward): 7 de 325 candles armazenados
diferiam dos valores assentados da API, todos coletados poucos
segundos/minutos após o fechamento. Dois eram placeholders com
volume zero e OHLC plano (17:21Z e 17:22Z, preço 1441.47 contra
close real 1439.62/1439.04); outros tinham volume parcial e close
pré-final (ex.: 17:09Z close 1446.17 contra 1448.34 assentado).
O endpoint responde com `Cache-Control: public, max-age=300` no CDN
(`cf-cache-status: HIT` medido), então uma URL buscada enquanto o
candle formava volta com o snapshot incompleto.

Impacto se não corrigido: os placeholders volume-zero envenenam a
janela trailing de 300 min — toda grade por 5 horas sairia
AGUARDAR por qualidade, sem sinal. Já aconteceu: grade 17:25Z
(seq 24) saiu `aguardar_qualidade volume_zero_janela:2`. Além disso,
o close de expiração pré-final poderia inverter desfechos.

Correção (infraestrutura, sem tocar no desenho):
- **Assentamento (`SETTLE_S = 180`)**: candle só é armazenado/usado
  180 s após o fechamento. A grade `t` é decidida em `t+240`, ainda
  muito antes da expiração (`t+960`), com a mesma janela trailing —
  nenhum dado posterior a `t` entra no sinal. Desfecho só reconcilia
  com o candle de expiração assentado (`t+1140`).
- **Cache-bust** em toda busca de candles + sessão HTTPS reutilizada.
- **Correção append-only** dos candles jovens já armazenados: linha
  nova supersede na leitura, original preservada em `candles.jsonl`,
  evento de qualidade `candles_corrigidos_assentados` com
  antes/depois. Decisões já registradas não mudam.
- Quantificação retrospectiva (só medição, sem alterar registros):
  com candles assentados, as grades 17:20Z e 17:25Z também teriam
  sinal primário nulo — nenhum sinal foi perdido nem fabricado.

Prova: testes sintéticos novos (settle, correção preservando
original) + correção real aplicada na retomada (seq 31/33 do
registry, placeholders corrigidos) + grade 17:30Z (seq 34) com
qualidade `ok`.

### 2. Divergência de símbolo 'ETH' != 'ETH-USD' (decisão secundária)

Causa raiz: infraestrutura, não código congelado. `etapa_b.py`
criava os candles da janela com `Candle("ETH", ...)` e chamava
`motor.decide(..., symbol="ETH-USD")`; a normalização do motor
rejeitava todos os registros e a decisão secundária vinha sempre
AGUARDAR por "sem candles" (seq 18). O sinal primário não era
afetado. Correção: constante `SIMBOLO = "ETH-USD"` nos três pontos
(janela da decisão, treino do estimador, chamada ao motor).
Prova: teste sintético novo + grade real seq 34 com decisão do motor
AGUARDAR por motivos legítimos (força agregada e gate EV), sem
rejeição de símbolo.

### 3. Evento de conflito de candle repetido a cada ciclo

Cada busca sobreposta re-reportava os mesmos timestamps conflitantes
(9 eventos na primeira hora; seriam ~430 mil em 10 meses, inchando o
registry). Correção: um evento por timestamp, com o conjunto
semeado do registry na partida. Prova: teste sintético de dedupe.

### 4. Degradação quadrática ao longo de 10 meses

- `estado()` relia e reparseava o registry inteiro várias vezes por
  ciclo. Correção: cache incremental por offset em
  `RegistryB.read_all` (append-only ⇒ só parseia o trecho novo).
- `registrar_candles` lia `candles.jsonl` inteiro a cada chamada só
  para checar a cauda. Correção: leitura só do último bloco.
- Busca de candles de desfecho pendente crescia sem teto se um
  desfecho ficasse pendente (janela de `min(pendentes)` até agora).
  Correção: busca estreita só dos timestamps de entrada/expiração
  que faltam.
- Lacunas de downtime eram registradas uma a uma com `estado()` por
  grade. Correção: lote único.

### 5. Motor treinado a cada construção de serviço

Comandos de leitura (`status`, `verify`, `ancora`) pagavam ~30 s de
treino do estimador e falhariam se o treino falhasse — risco direto
para a âncora semanal. Correção: motor preguiçoso, construído
explicitamente em `iniciar()` (falha de treino aparece na partida,
não no meio de uma grade). A âncora CLI caiu para ~0,3 s.
Junto: o estado de risco do motor (perdas consecutivas, decisões do
dia) zerava a cada reinício; agora é restaurado dos registros
(decisões operativas + desfechos, em ordem de seq). Prova: teste
sintético de restauração.

### 6. Supervisor desistia após 20 falhas somadas em meses

O contador de reinícios nunca zerava: 20 falhas isoladas ao longo de
10 meses encerrariam o watchdog. Correção: contador e backoff zeram
se o serviço rodou ≥ 600 s antes de falhar.

### 7. Âncora semanal não idempotente

Crash entre escrever o arquivo da âncora e registrar no registry
fazia a execução seguinte do mesmo dia falhar com "já existe".
Correção: se o arquivo confere com o prefixo do registry, completa
o registro que faltar e retorna a âncora existente; se não confere,
recusa sem sobrescrever. Prova: teste sintético + execução real em
cópia isolada do registry (duas chamadas, `verificar-ancoras` ok,
registry real intocado).

### 8. Relatório mensal sem lacunas por motivo

O agendamento mensal pede lacunas por motivo, mas
`relatorio_mensal()` não quebrava. Correção: campo
`lacunas_por_motivo` adicionado (descritivo, sem eficácia).

## Relógio: margem de ~0,1 s, sem mecanismo de disciplina

Desvio real medido ≈ −0,90 s (limite 1 s, inalterado). Investigação:
sem chrony/ntpd/systemd-timesyncd instalados, `systemctl --user` e
`timedatectl` sem barramento, UDP NTP bloqueado, kernel STA_UNSYNC,
processo sem CAP_SYS_TIME efetiva. **Não há mecanismo legítimo neste
ambiente para disciplinar o relógio** sem privilégios que não temos;
alterar timestamps registrados está fora de questão. Endurecimento
dentro do desenho: alerta de qualidade `margem_relogio_baixa`
(|offset| ≥ 0,95 s, no máximo 1×/dia) para a verificação diária
enxergar a deriva antes do bloqueio, além do registro horário do
desvio e do bloqueio ≥ 1 s já existentes. Risco residual honesto: se
o relógio derivar mais ~0,1 s, as decisões bloqueiam legitimamente e
as grades viram lacunas até voltar — perda de amostra, nunca sinal
fabricado. Decisão Atlas/Kauã se o bloqueio voltar de forma
persistente (disciplinar a VM pela plataforma ou novo pré-registro;
não afrouxar o limite por conta própria).

## Incidente durante o endurecimento: serviço morto sem registro

~17:35Z o supervisor e o serviço desapareceram sem linha de saída no
log (reinício/substituição da VM), confirmando na prática o limite
conhecido: **não há auto-start após reboot**. Registry íntegro na
retomada manual (37 registros, cadeia ok), nenhuma decisão duplicada.
Mitigação aplicada: novo agendamento **watchdog horário**
(`orion-fase5-etapa-b-watchdog-horario`, goal ORION) que verifica o
serviço a cada hora e reinicia se estiver parado sem parada
registrada — downtime máximo ~1 h em vez de até 24 h da verificação
diária. Os três agendamentos anteriores foram conferidos e estão
ativos: diário 08:00, âncora seg 09:00, mensal dia 1 09:30
(America/Rio_Branco).

## Saúde do serviço e testes

- Serviço vivo via supervisor, registry íntegro (`verify` ok, hash
  de congelamento confere), candles atualizando, sem duplicação.
- `teste_sintetico_b.py`: todos passam, incluindo os 6 testes novos
  de endurecimento.
- `validacao_operacional.py`: 40 verificações, 0 falhas.
- Disco: 148 GB livres; crescimento estimado candles ~80 MB/ano,
  registry muito menor após o dedupe; alerta `disco_baixo` 1×/dia
  se livre < 5 GiB.

## Riscos residuais e backlog (sem ciclo de auditoria)

1. Relógio a ~0,1 s do limite, sem disciplina disponível (acima).
2. Auto-start pós-reboot impossível nesta VM; mitigado pelo watchdog
   horário (downtime ≤ ~1 h vira lacunas registradas).
3. API Coinbase sem garantia; falhas viram AGUARDAR/lacunas.
4. Poder estatístico baixo se o EV real for da ordem do observado
   na Etapa A (+0,26%): desfecho esperado é futilidade/INCONCLUSIVA.
   Isso é o desenho funcionando, não defeito.
5. Backlog cosmético: ledger de p-valores do marco é gravado depois
   do registro do marco (crash entre os dois deixaria o ledger sem a
   entrada; o marco no registry é a fonte primária); `servico.log`
   sem rotação (cresce só em reinícios).

## Calendário até o veredito

Forward iniciado 11/12/2026 12:00 America/Rio_Branco. Alvo
n_eff = 2.551 (≈10 meses à frequência esperada, contado do acúmulo
efetivo de sinais decisivos), teto de 18 meses, marcos em
638/1.276/1.913/2.551 com parada por eficácia/futilidade. Etapa D em
até 2 semanas após o fechamento, com autorização separada. Veredito
possível: VALIDADA / NÃO VALIDADA / INCONCLUSIVA / INTERROMPIDA, no
escopo do mercado de referência Coinbase — sem comprovar
rentabilidade ou execução em corretora alguma.
