# Fase 5 — Fechamento auditável da Etapa A e prontidão operacional da Etapa B

Instrução do Atlas/Kauã de 11/12/2026. Desenho congelado:
`docs/FASE5_PRE_REGISTRO_V2.md` (commit `b72293d`), hash de
congelamento
`c24ca800f010b9776fb7331db5f6ca1e5dc0f7a7ad9f5a593ac276bb48cd0c7d`
(reproduzido nesta auditoria pelo algoritmo da V2 §8.1 — confere).
Etapa A executada sob autorização do Kauã (resultado em
`docs/FASE5_ETAPA_A_RESULTADO.md`, commit `6dbdcaa`).

**A Etapa B NÃO foi iniciada.** Este documento entrega o fechamento
auditável do portão A e a preparação técnica da B. O forward só
começa com autorização expressa do Kauã. Etapa C segue bloqueada até
esclarecimento formal claro da Olymp Trade e autorização específica.
Holdout não acessado; sem ordens nem dinheiro real.

---

## 1. Parecer final do portão da Etapa A (V2 §6.1)

Verificações pontuais feitas nesta auditoria, sem repetir coleta nem
reexecutar a análise inteira: SHA-256 dos artefatos conferidos contra
o documento de resultado; EV, metades, concentração e n_eff
recomputados a partir de `sinais.csv` salvo; cadeia do ledger de
p-valores reverificada (`PValueLedger.verify()` = True, 2 registros);
hash de congelamento reproduzido.

| # | Critério do portão (continua) | Limiar exigido | Resultado observado | Evidência |
|---|---|---|---|---|
| 1 | EV_ref pontual a payout 0,80 | > 0 | **+0,2607%/trade** | `resultados.json: ev_ref_payout_0_80 = 0.0026065022`; recomputado de `sinais.csv` (7.136 sinais): média do pnl = 0,0026065022, idêntico |
| 2 | p_R1 circular | < 0,05 | **≈ 1,0×10⁻⁵** (piso da simulação) | `resultados.json: r1.p_value = 9.9999e-06`; ledger seq 0 (abaixo) |
| 3 | Concentração numa metade temporal | ≤ 70% do lucro bruto | **50,08%** (máxima) | `resultados.json: concentracao_max_metade = 0.50076`; recomputado abaixo |
| 4 | n_eff | ≥ 1.000 | **6.512** | `resultados.json: n_eff = 6512.0`; recomputado abaixo |

Critérios de refutação (nenhum disparado): IC95 do EV
[−1,91%, +2,44%] não está inteiramente abaixo de zero; EV
+0,26% > −2%/trade. Qualidade: completude 100% ≥ 99,9%
(`qualidade.json`, SHA do CSV `f85b292e…` conferido).

**Parecer: CONTINUA — os quatro critérios estão comprovados por
evidência, nenhum por inferência.** Ressalva de leitura, registrada
sem maquiagem: continuar é passar na triagem, não vantagem
demonstrada. O IC95 cruza zero e o teste binomial contra o breakeven
não é significativo (p = 0,414). O efeito (+0,26%) está muito abaixo
do efeito de desenho (+4,4%).

### 1.1 n_eff: valor e método

- **n_eff = 6.512** sobre 7.131 sinais decisivos (7.136 − 5 empates).
- Método congelado: `binary.stats.effective_n_from_entry_times` —
  contagem gulosa de janelas de expiração de 15 min mutuamente não
  sobrepostas a partir dos instantes reais de entrada. É um piso de
  não-sobreposição, não garantia de independência sob correlação
  serial/regime (limitação declarada no próprio código congelado).
- Recomputado nesta auditoria a partir de `sinais.csv` (entradas
  decisivas): **6.512,0**, idêntico ao registrado. Ao lado, o
  divisor simples n/1,11 = 6.424 (`resultados.json: n_sobre_1_11`).

### 1.2 R1 versus binomial — não confundir

- **p_R1 ≈ 1,0×10⁻⁵**: teste circular de deslocamento
  (`r1_circular_shift`), 100.000 simulações, `min_shift = 3` grades,
  seed `20261211`, 7.129 deslocamentos permitidos, acertos observados
  3.972/7.136. É o piso da simulação (1/(100.000+1) ≈ 10⁻⁵): nenhum
  deslocamento sorteado atingiu o observado. Mede alinhamento
  temporal dos sinais contra a referência deslocada.
- **p binomial = 0,414**: secundário, contra o breakeven de payout
  0,80 sobre n_eff. Mede lucratividade contra o equilíbrio — e não é
  significativo. Os dois números respondem perguntas diferentes; o
  portão usa o R1, e o binomial é a razão da leitura honesta acima.

Registro no ledger append-only (`storage/fase5/etapa_a/pvalues.jsonl`,
SHA-256 `88f41b1a…`, cadeia reverificada nesta auditoria):

```json
{"seq":0,"hypothesis":"fase5:etapa_a:eth_reversao_15min","method":"r1_circular_shift","p_value":9.99990000099999e-06,"context":{"hash_congelamento":"c24ca800…","min_shift":3,"n":7136,"n_sims":100000,"seed":20261211},"prev_hash":"0000…0000","hash":"489d1349…"}
{"seq":1,"hypothesis":"fase5:etapa_a:eth_reversao_15min","method":"binomial_vs_breakeven","p_value":0.4140743898664205,"context":{"hash_congelamento":"c24ca800…","n_eff":6512.0},"prev_hash":"489d1349…","hash":"4d38a526…"}
```

### 1.3 Metades temporais: EV e participação no lucro bruto

Conforme registrado em `resultados.json` e recomputado de
`sinais.csv`:

| Metade | n | EV/trade | Lucro bruto (stake=1) | Participação |
|---|---:|---:|---:|---:|
| 1ª | 3.560 | **+0,3202%** | 1.586,4 | 49,92% |
| 2ª | 3.576 | **+0,2013%** | 1.591,2 | **50,08%** |

Nota de auditoria, sem efeito no portão: o script dividiu as metades
no ponto médio epoch da janela (2024-11-04 12:00 UTC), rotulando-as
pelos anos civis da V2 ([2023-11-05, 2024-11-05) e
[2024-11-05, 2025-11-05)). Recomputando pela divisão civil exata da
V2: 1ª metade n=3.563, EV +0,3368%, bruto 1.588,0 (49,98%); 2ª
metade n=3.573, EV +0,1847%, bruto 1.589,6 (50,02%). A concentração
máxima continua ≈ 50%, muito abaixo dos 70% — o critério está
comprovado nas duas divisões; a imprecisão é de rótulo, não de
resultado, e fica registrada aqui em vez de corrigida retroativamente.

### 1.4 Artefatos conferidos (SHA-256)

| Arquivo | SHA-256 (conferido nesta auditoria) |
|---|---|
| `storage/fase5/etapa_a/ETH-USD_1m.csv` | `f85b292ef8b50194e5a51afa2d5712d349fdc2f398a41b1c73b8f80c9366a2a7` |
| `storage/fase5/etapa_a/manifesto.json` | `a8bda5b30b417a9a9ca3fe3207f3081a053976649c46dd309c724628a28b03b1` |
| `storage/fase5/etapa_a/qualidade.json` | `24c56ed461aeecd211f23a0d29444aa5d261875ebb44e82225422baec5e798de` |
| `storage/fase5/etapa_a/resultados.json` | `4c950d44072c95458b431e111f64741953bae627719fc887ecabc85d8ecd0049` |
| `storage/fase5/etapa_a/sinais.csv` | `5ac3d2340ce0e26eb8cd4d807473973e7314c37c2673256a1b6ba4ea20edbb76` |
| `storage/fase5/etapa_a/pvalues.jsonl` | `88f41b1abaa56771db22cefb3cfb1f1ce7de91c31c1b748b434726256d82043d` |

---

## 2. Prontidão técnica da Etapa B (preparada, NÃO iniciada)

Implementação em `scripts/fase5/etapa_b/` (código novo de
coleta/operação; `binary/` congelado intocado):

- `etapa_b.py` — serviço e CLI (`run`, `status`, `verify`, `ancora`,
  `relatorio-mensal`). O subcomando `run` **recusa rodar sem
  `--confirmo-autorizacao-kaua`** (verificado: exit 2, nenhum diretório
  de dados criado).
- `teste_sintetico_b.py` — testes só com dados sintéticos locais,
  sem rede (resultados na §5).
- `orion-fase5-etapa-b.service` — unidade systemd de usuário
  preparada, **não instalada nem habilitada**.
- `supervisor.sh` — alternativa start/stop/status se o systemd de
  usuário estiver indisponível, **não executado**.

Desenho implementado conforme a V2 §6.2/§7/§8:

- **Motor congelado:** hash de congelamento verificado na
  inicialização e em toda retomada; divergência registra parada por
  dano de processo e recusa rodar. Estratégia
  `MeanReversionBollingerRsi(20, 2σ, RSI14, 30/70)` sem alterações;
  decisão do `BinaryEngine` (4 estratégias) registrada como
  secundária, sem retirar sinal primário da amostra (V2 §1.3).
- **Estimador de probabilidade** treinado uma única vez, na
  inicialização, só com outcomes anteriores ao forward: sinais da
  Etapa A + 45 dias da Fase 4 recomputados dos candles salvos, nessa
  ordem (V2 §1.4). Sem recalibração durante o forward.
- **Grade e tempos:** decisão a cada 5 min alinhados à epoch UTC,
  trailing de 300 candles M1 fechados, entrada open t+1, expiração
  15 min, payout de cenário 0,80. Candle incompleto nunca gera sinal.
- **Qualidade:** lacuna ou volume zero na janela trailing ⇒
  AGUARDAR rotulado por qualidade, sem sinal primário (mesma regra
  travada da Etapa A).
- **Registry append-only** (`storage/fase5/etapa_b/registry.jsonl`,
  criado só no início autorizado): hash-chain com fsync por registro
  e trava de arquivo entre processos; decisão registrada antes do
  desfecho (incl. AGUARDAR e motivos); desfecho em registro novo
  ligado por `decision_id`; correção somente como registro novo;
  decisão tardia vira lacuna registrada, nunca decisão retroativa.
- **Alvo e teto:** n_eff = 2.551 sinais primários elegíveis; teto de
  18 meses desde o primeiro início; sem alvo e sem parada válida ⇒
  fecha sem poder, sem prorrogação automática.
- **Marcos e paradas como regras verificáveis:** marcos
  O'Brien-Fleming em n_eff 638/1.276/1.913/2.551 com fronteiras Z
  3,755/2,545/2,020/1,725; parada por eficácia ao cruzar fronteira;
  futilidade nos marcos de 50%/75% se poder condicional sob tendência
  observada < 10% (fórmula browniana registrada no código, conferida
  contra os limiares aproximados da V2: Z≈0,58 e Z≈0,94 ⇒ CP≈10%);
  dano de processo (hash, cadeia, decisão tardia) pausa a etapa.
  Cada marco grava registro `marco` e o p-valor nominal no ledger
  append-only da Etapa B. Fora dos marcos, nenhuma estatística de
  eficácia é calculada pelo serviço.
- **Monitoramento mensal** (`relatorio-mensal AAAA MM`): completude
  de minutos, decisões/lacunas, frequência de sinais e Brier
  descritivo — sem Z, sem EV, sem p-valor (teste sintético verifica
  a ausência desses campos).
- **Âncora externa semanal** (`ancora`): hash final + contagem do
  registry em `storage/fase5/etapa_b/ancoras/AAAA-MM-DD.json`, para
  commit semanal, fechando a limitação de truncamento de sufixo da
  hash-chain. Recusa sobrescrever âncora do mesmo dia.

## 3. Comandos exatos (somente após autorização expressa do Kauã)

```bash
cd ~/workspace/orion

# 1) testes sintéticos e integridade (sem rede, sem iniciar nada)
python3 scripts/fase5/etapa_b/teste_sintetico_b.py
python3 scripts/fase5/etapa_b/etapa_b.py verify

# 2) iniciar o forward 24/7 — opção systemd de usuário
mkdir -p ~/.config/systemd/user
cp scripts/fase5/etapa_b/orion-fase5-etapa-b.service ~/.config/systemd/user/
systemctl --user daemon-reload
systemctl --user enable --now orion-fase5-etapa-b.service

#    ou, sem systemd de usuário:
scripts/fase5/etapa_b/supervisor.sh start

# 3) acompanhar
python3 scripts/fase5/etapa_b/etapa_b.py status
systemctl --user status orion-fase5-etapa-b.service   # ou supervisor.sh status

# 4) interromper
systemctl --user stop orion-fase5-etapa-b.service     # ou supervisor.sh stop

# 5) rotinas durante o forward
python3 scripts/fase5/etapa_b/etapa_b.py ancora                 # semanal + commit
python3 scripts/fase5/etapa_b/etapa_b.py relatorio-mensal 2027 1  # mensal
python3 scripts/fase5/etapa_b/etapa_b.py verify                 # integridade
```

## 4. Procedimento de recuperação (energia, rede ou máquina)

1. **Retomada é idempotente por construção:** na inicialização o
   serviço reverifica hash de congelamento e cadeia do registry,
   registra `retomada` e reconstrói o estado do próprio registry —
   grades já decididas ou marcadas como lacuna nunca são duplicadas
   (testado sinteticamente, inclusive com duas instâncias).
2. **Grades perdidas durante a queda** são registradas como
   `lacuna` (decisão não tomada, com motivo), nunca fabricadas
   retroativamente; entram na completude mensal e, se o mês ficar
   abaixo de 95%, é marcado degradado e estratificado (V2 §6.2).
3. **Desfechos pendentes** são reconciliados quando os candles de
   entrada/expiração estiverem disponíveis, em registro novo; o
   registro da decisão nunca é editado.
4. **Candles** são append-only com fsync; candle conflitante para um
   timestamp já registrado é ignorado e gera evento de qualidade,
   nunca sobrescreve o anterior.
5. **Se a integridade falhar** (hash divergente ou cadeia quebrada),
   o serviço registra parada por dano de processo e não decide nada
   até auditoria — conforme a V2 §7.4, o período violado é marcado e
   excluído da amostra confirmatória por regra prévia, com o fato
   reportado.
6. **Relógio:** decisões usam timestamps de grade alinhados à epoch
   UTC; desvio de relógio da máquina acima de 1 s deve ser tratado
   como falha de qualidade do mês (ver riscos, §6).

## 5. Testes de integridade executados (só dados sintéticos)

`python3 scripts/fase5/etapa_b/teste_sintetico_b.py` — todos
passaram, sem rede e sem tocar dados de forward (inexistentes):

- hash de congelamento reproduzido e confere;
- decisão registrada antes do desfecho; mesma grade não duplica;
- AGUARDAR por qualidade registrado sem sinal primário;
- decisão tardia convertida em lacuna, nunca retroativa;
- reconciliação append-only (prefixo do registry intacto) e sem
  desfecho duplicado;
- retomada por nova instância sem duplicar; `verify` da cadeia OK;
- âncora sintética confere com o hash final; relatório mensal sem
  campos de eficácia;
- adulteração interna de registro detectada pela cadeia;
- matemática dos marcos: poder condicional ≈10% em Z=0,58 (50%) e
  Z=0,94 (75%); desfechos eficácia/futilidade/fecha-sem-eficácia
  corretos nos casos sintéticos.

O teste encontrou e a preparação corrigiu um defeito real antes de
qualquer forward: duas instâncias anexando ao registry geravam `seq`
duplicado. Correção: trava exclusiva de arquivo + releitura da cauda
a cada append (CLI de âncora/status ao lado do serviço não corrompe a
cadeia). Também verificado: `etapa_b.py run` sem a flag de
autorização sai com código 2 e não cria diretório de dados.

## 6. Riscos operacionais ainda não resolvidos

1. **Supervisão 24/7 nesta VM:** `systemctl --user` não respondeu
   nesta sessão (sem barramento de usuário), embora o PID 1 seja
   systemd. A unidade está preparada, mas habilitar serviço de
   usuário que sobreviva a logout/reinício (linger) precisa ser
   confirmado no dia da autorização; o `supervisor.sh` é o plano B,
   sem restart automático em caso de morte do processo.
2. **Substituição da VM em deploys:** se a máquina for substituída, o
   serviço para até ser reinstalado; o desenho absorve isso como
   lacunas registradas, mas lacunas longas consomem o teto de
   18 meses e a completude mensal. Âncora semanal commitada é a
   proteção contra perda silenciosa do registry — ela precisa ser
   de fato executada e commitada toda semana.
3. **Relógio da máquina:** o serviço confia no relógio local para
   decidir quando uma grade fechou; desvio > 1 s viola o critério de
   qualidade mensal da V2. Não há ainda medição automática de desvio
   contra fonte externa — preparar NTP/verificação no dia da
   autorização.
4. **Coinbase ao vivo:** rate limit (429) e indisponibilidade geram
   AGUARDAR por qualidade/lacunas; o polling é de 1 requisição por
   grade mais reconciliação, muito abaixo do uso da Etapa A, mas
   comportamento de longo prazo da API pública não é garantido.
5. **Disco e crescimento:** registry + candles crescem ~288
   decisões/dia e 1.440 candles/dia; em 18 meses, ordem de
   centenas de MB — folga atual é ampla (148 GB livres), mas sem
   rotação por desenho (append-only não rotaciona).
6. **Estimador na inicialização:** o treino recomputa os outcomes da
   Fase 4 a cada partida (~30 s medidos no teste sintético); é só
   atraso de retomada, sem efeito estatístico, mas grades que
   fecharem nesse intervalo viram lacuna registrada.
7. **Poder:** mesmo executando perfeitamente, o desenho detecta
   vantagem grande; com EV verdadeiro da ordem do observado na
   Etapa A (+0,26%), o desfecho esperado da Etapa B é futilidade ou
   sem evidência — isso é propriedade do desenho aprovado, não
   defeito operacional.

---

**Estado final:** portão da Etapa A fechado e auditado — CONTINUA,
com os quatro critérios comprovados por evidência. Etapa B preparada
tecnicamente e **não iniciada**, aguardando autorização expressa do
Kauã. Etapa C bloqueada até esclarecimento formal claro da Olymp
Trade e autorização específica. Nenhuma alteração em estratégia,
parâmetros, hash ou critérios; resultados da Etapa A não foram usados
para ajustar nada.
