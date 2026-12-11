# Fase 5 — Diagnóstico do desvio de relógio da Etapa B

Data: 11/12/2026. Branch `fase4-motor-binario`. Serviço forward vivo
desde 2026-12-11T17:00:05Z via supervisor; registry em
`storage/fase5/etapa_b`. Critério do desenho (V2 §6.2 / V3):
bloquear decisões com desvio de relógio ≥ 1 s ou desconhecido.
**Nenhum critério, limite ou código de decisão foi alterado neste
diagnóstico, e nenhuma decisão foi desbloqueada manualmente.**

## Veredito

Duas causas somadas:

1. **Desvio real do relógio da VM: ≈ −0,91 s** (relógio local
   atrasado ~0,91 s em relação ao tempo verdadeiro), confirmado
   por fontes independentes. Sozinho, está **dentro** do limite
   de 1 s, mas com margem de apenas ~0,1 s.
2. **Viés de medição da sonda: ≈ −0,15 a −0,25 s**, que empurrava
   o valor medido para −1,05…−1,23 s e cruzava o limite. Causa:
   neste ambiente todo HTTPS sai por proxy de egress
   (`hatch-egress-proxy:3128`); a sonda abria uma conexão nova a
   cada medição, colocando CONNECT do proxy + handshake TLS +
   abertura da conexão do proxy à origem **antes** do carimbo do
   servidor. A correção por metade do RTT total pressupõe carimbo
   no meio do RTT; com o setup pré-carimbo, ela subestima o
   offset em metade do tempo de setup/espera pré-carimbo.

A sonda foi corrigida como infraestrutura (sessão keep-alive
reutilizada + mediana da metade de menor RTT de 5 amostras +
RTT mínimo > 1 s ⇒ offset desconhecido), sem mudar o limite.
Após a correção e reinício pelo supervisor, o serviço mediu
−0,895 s, desbloqueou pelo próprio desenho e registrou a
primeira decisão (seq 18, offset −0,899 s), com registry íntegro
e sem duplicação. Detalhes abaixo.

## 1. Fontes independentes de tempo

Offset = relógio local − fonte (negativo = local atrasado).
Método: amostras repetidas, correção por metade do RTT,
estatística sobre a metade de menor RTT (espera pré-carimbo
infla RTT e desloca o offset medido em −espera/2; amostras de
menor RTT são as menos viesadas).

| Fonte | n | RTT mín/med | Offset estimado |
|---|---|---|---|
| Coinbase `/time` keep-alive | 40 | 0,159/0,178 s | **−0,904 s** (mediana menores RTT) |
| OKX `/api/v5/public/time` (ms) | 11 | 0,205 s | **−0,910 s** |
| KuCoin `/api/v1/timestamp` (ms) | 11 | 0,205 s | **−0,910 s** |
| Google cabeçalho `Date` (intervalo) | 10 | med 0,046 s | **(−0,942, −0,890] s** |
| Microsoft cabeçalho `Date` | 10 | med 0,128 s | (−0,972, −0,855] s |
| Cloudflare cabeçalho `Date` | 10 | med 0,146 s | (−1,041, −0,870] s |
| Coinbase cabeçalho `Date` | 10 | med 0,087 s | (−1,071, −0,777] s |
| Kraken `/0/public/Time` (epoch inteiro) | 1 | 0,709 s | −0,888 s (truncamento de 1 s; fraco) |

Notas de método e descarte:

- Cabeçalho `Date` tem granularidade de 1 s (truncado): cada
  amostra dá um intervalo de largura 1 s; a interseção de 10
  amostras estreita para ~0,05–0,3 s. Incerteza residual da
  assimetria de rede ≤ RTT/2 (Google: ≤ 0,023 s).
- Cloudflare `cdn-cgi/trace` (`ts=`): variância enorme entre
  amostras (−0,87…+0,09 s) — carimbo não confiável, descartado.
- GitHub `Date`: +5,2 s, inconsistente com todas as outras
  (provável cache no caminho) — descartado.
- Gemini `volume.timestamp` é horário do último trade, não do
  servidor — descartado. Bybit retornou 403; Bitstamp 404.
- Outliers de rede são frequentes via proxy: amostras com RTT
  0,67–8,7 s e offset aparente até −5,1 s. É exatamente o modo
  de falha que a sonda antiga, de amostra única, não filtrava.

**Offset verdadeiro estimado: −0,91 ± ~0,03 s.** Deriva medida
em blocos de ~30 s por ~2 min: nenhuma detectável
(< ~3 ms em 124 s). Isso não garante deriva de longo prazo:
sem disciplina NTP (abaixo), a margem de ~0,1 s até o limite
pode ser consumida por deriva futura, e nesse caso o bloqueio
voltará — legitimamente, pelo desenho.

## 2. Auditoria da sonda (MonitorRelogio / sondar_tempo_coinbase)

Implementação anterior: `requests.get` novo a cada sondagem,
amostra única, offset = (t0+t3)/2 − epoch. Problemas medidos:

- **Setup pré-carimbo no RTT.** Decomposição por fases via
  CONNECT manual ao proxy (3 conexões novas): TCP ao proxy
  ~0,001 s, CONNECT 0,051–0,076 s, TLS 0,042–0,044 s (setup
  0,095–0,120 s), e a **primeira** requisição na conexão nova
  teve RTT 0,22–0,41 s contra 0,09–0,20 s das seguintes
  (abertura proxy→origem na primeira requisição). Offset pelo
  método antigo nessas conexões: −1,03…−1,07 s; réplica direta
  da sonda antiga: −1,09…−1,19 s (8 amostras). Keep-alive na
  mesma fonte: −0,904 s. **Viés ≈ −0,15 a −0,25 s.**
- **Inclinação −1/2 confirmada:** nas 40 amostras keep-alive,
  offset aparente cai ~0,5× o RTT excedente (RTT 0,159 s →
  −0,904 s; 0,202 s → −0,920 s; 0,667 s → −1,148 s), assinatura
  de espera pré-carimbo.
- **Amostra única sem teto de RTT:** uma espera pré-carimbo de
  segundos produz offset aparente arbitrariamente negativo
  (visto −2,80 s e −5,13 s) e bloqueia por artefato.
- Granularidade do epoch da Coinbase: milissegundos
  (`1797008969.963`) — irrelevante. Relógio de parede
  (`time.time`) nos dois extremos: correto para offset; um
  salto de relógio no meio da medição contaminaria a amostra,
  e o filtro por RTT/mediana também protege disso.

### Correção aplicada (infraestrutura, limite intacto)

Em `scripts/fase5/etapa_b/etapa_b.py::sondar_tempo_coinbase`:

1. Sessão HTTPS reutilizada entre sondagens (keep-alive): setup
   fora do RTT medido.
2. Cinco amostras por sondagem; offset = mediana da metade de
   menor RTT (descarta espera pré-carimbo).
3. Menor RTT > 1 s ⇒ offset desconhecido (`None`) ⇒ decisões
   bloqueadas pelo desenho (sem precisão para o limite).
4. Menos de 3 amostras válidas ⇒ `None` (bloqueia).

Prova: novos testes em `validacao_operacional.py` (viés
pré-carimbo simulado de 0,5 s com offset verdadeiro −0,91 s é
recuperado como −0,910 s; RTT alto ⇒ `None`); validação
operacional completa **40 verificações, 0 falhas**; testes
sintéticos da Etapa B passando. Sonda corrigida ao vivo:
−0,897 / −0,894 / −0,893 s em três chamadas.

## 3. Sincronização do sistema

- `adjtimex`: retorno 5 (TIME_ERROR), status STA_UNSYNC,
  maxerror/esterror 16 s (teto), offset/freq do kernel zerados,
  sem disciplina PLL. O kernel declara o relógio não
  sincronizado — coerente com o desvio real de ~0,91 s.
- Sem `chronyd`, sem `systemd-timesyncd`, sem barramento
  systemd (`timedatectl`/`systemctl --user` falham), sem RTC
  acessível (`/proc/driver/rtc` ausente, sem `hwclock`).
- UDP de saída bloqueado (`Operation not permitted`): NTP
  clássico (UDP/123) indisponível; a sonda NTP do código
  retorna `None` e cai para HTTPS, como desenhado.
- O processo roda como root com CAP_SYS_TIME no conjunto
  efetivo, ou seja, disciplinar o relógio da VM seria
  tecnicamente possível — mas é mudança de ambiente com efeito
  sobre tudo que roda na máquina, fora do escopo deste
  diagnóstico e **não foi feita**. Fica como opção para decisão
  Atlas/Kauã (seção 5).

## 4. Materialidade de ~1,1 s neste desenho

Análise para decisão, não autorização para afrouxar o limite:

- Grades são alinhadas à epoch pelos timestamps dos candles
  (fonte Coinbase), não pelo relógio local. O relógio local só
  agenda **quando tentar** decidir: grade `t` é decidida quando
  `agora_local ≥ t+60`, buscando candles até `t+60`, entrada no
  open de `t+60`, expiração no close de `t+900`, decisão
  registrada antes de `t+960`.
- Relógio **atrasado** 1,1 s ⇒ tentativa 1,1 s tarde em tempo
  verdadeiro: o candle `t` já fechou há 1,1 s (mais completo,
  sem lookahead), a entrada continua sendo o open de `t+60`
  (preço já fixado) e sobram ~15 min até o desfecho. Impacto
  sobre alinhamento e validade: **desprezível** neste sentido.
- Relógio **adiantado** seria o sentido perigoso (tentar
  decidir antes do fechamento do candle `t`, com candle
  incompleto/conflitante) — não é o caso medido.
- O custo real do episódio foi operacional: 4 grades viraram
  lacuna registrada (t_grade 1797008400…1797009300) enquanto o
  offset medido cruzava o limite. Lacunas são o comportamento
  correto do desenho; o que estava errado era a medição.

## 5. Recomendação e opções

**Feito:** correção da sonda (seção 2), reinício do serviço
pelo supervisor e confirmação de retomada íntegra (seção 6).
O limite de 1 s e todos os critérios permanecem os do desenho
congelado.

**Risco residual:** margem de apenas ~0,1 s entre o desvio
real (−0,91 s) e o limite, sem disciplina de relógio. Se a VM
derivar mais ~0,1 s, o bloqueio volta — corretamente pelo
desenho, mas ao custo de lacunas. Opções para Atlas/Kauã,
nenhuma implementada aqui:

| Opção | Prós | Contras / impacto no desenho |
|---|---|---|
| (a) Manter como está, monitorando | Zero mudança; bloqueio futuro é legítimo e registrado | Lacunas se derivar ≥0,1 s; forward pode travar por relógio |
| (b) Disciplinar o relógio da VM (ajuste único ou daemon via HTTPS/NTS) | Remove a causa; margem volta a ~1 s | Muda ambiente compartilhado; salto de relógio deve ser feito com serviço parado e registrado; governança da máquina |
| (c) Corrigir timestamps pelo offset medido no agendamento | Sem tocar no relógio do sistema | Muda código de decisão/agendamento ⇒ novo pré-registro |
| (d) Novo limite (ex.: 2 s) | Simples | Afrouxa critério congelado ⇒ novo pré-registro; materialidade (seção 4) sugere que 1 s é conservador, mas a decisão é de governança, não técnica |
| (e) Aguardar sincronização espontânea | Nenhum esforço | Sem NTP/daemon, nada indica que vá sincronizar |

Recomendação técnica: (a) agora, com (b) avaliada pelo
proprietário se o bloqueio voltar — é a única que ataca a
causa sem tocar no desenho congelado.

## 6. Reinício e integridade pós-correção

- Supervisor `stop`/`start` pelo procedimento registrado.
- Registry antes do reinício: 14 registros (seq 0–13), 4
  lacunas por relógio, 0 decisões. Depois: retomada seq 14,
  evento `desvio_relogio` seq 15 com offset −0,895 s e
  `bloqueado: false`; primeira decisão seq 18
  (t_grade 1797009600, offset −0,899 s, antes do desfecho).
- Verificação da cadeia: `ok: true`, 19 registros no momento
  da conferência, grades únicas (5/5, sem duplicação),
  hash de congelamento inalterado
  (`c24ca800…d0c7d`).
- Observação fora do escopo, registrada sem ação: a decisão
  secundária do motor veio AGUARDAR por rejeição de símbolo
  (`'ETH' != 'ETH-USD'`) na normalização; o sinal primário da
  grade era nulo de qualquer forma. Não é efeito do relógio;
  fica para decisão separada, sem tocar no desenho aqui.
