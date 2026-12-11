# ORION — Fase 5: relatório consolidado de estado

**Data:** 11/12/2026. **Branch:** `fase4-motor-binario`.
**A Fase 5 NÃO está concluída.** Pelos critérios de encerramento
da diretriz oficial e do pré-registro V3, ela só conclui após a
coleta prospectiva autorizada ser concluída segundo os critérios
registrados (ou interrupção formal documentada), com avaliação
final executada e relatório consolidado entregue. A Etapa B foi
autorizada pelo Kauã em 11/12/2026 às 11:59 e iniciada neste dia;
o veredito está a cerca de 10–12 meses de distância se a
frequência esperada se repetir (alvo n_eff = 2.551, teto de
18 meses).

> **Limitação obrigatória:** a validação usa exclusivamente dados
> de referência da Coinbase e cenários hipotéticos de payout.
> Resultados obtidos com Coinbase não comprovam rentabilidade nem
> execução real na Olymp Trade ou em qualquer outra corretora.
> Payout hipotético nunca é payout observado.

**Declaração explícita:** não houve operação real, ordem,
conexão com corretora, coleta de dados de corretora nem acesso ao
holdout protegido em nenhuma etapa desta fase.

## 1. Estado de cada etapa

| Etapa | Estado |
|---|---|
| A — triagem histórica | **Concluída.** Portão CONTINUA, critérios comprovados por evidência. |
| B — forward paper em referência | **Iniciada em 11/12/2026** após autorização expressa do Kauã; serviço vivo; decisões atualmente bloqueadas pelo relógio (ver §5). |
| C — corretora/demo | **Removida** pela diretriz oficial; não executa, nenhum dado de corretora coletado ou armazenado. |
| D — avaliação final | **Pipeline preparado e testado** (sintético + dry-run mecânico); executa uma única vez após a Etapa B fechar, com autorização separada. |

## 2. Governança e pré-registro V3

`docs/FASE5_PRE_REGISTRO_V3.md` (commit `6fd5c79`), registrado
antes do início da Etapa B, preservando V1
(`docs/FASE5_PRE_REGISTRO.md`) e V2
(`docs/FASE5_PRE_REGISTRO_V2.md`) intactas. Mudanças em relação à
V2, somente as da diretriz oficial:

- Etapa C removida como dependência; proibidos OCR, captura de
  tela, automação de navegador, API não autorizada e
  armazenamento de dados de corretora.
- Validação exclusivamente com referência Coinbase ETH-USD M1 e
  cenários hipotéticos de payout/custos/latência/divergência
  pré-declarados (payout primário 0,80; grade 0,70–0,90;
  divergência hipotética 0–3 pp; custo fixo 0–1% do stake;
  estresse de latência de 1 candle), sem escolher cenário
  favorável.
- C-OP3 com divergência medida deixa de ser aplicável; nenhum
  substituto por margem presumida declara oportunidade
  operacional. Critério confirmatório é o sequencial de
  referência já congelado (O'Brien-Fleming, alfa 0,05 unilateral,
  marcos n_eff 638/1.276/1.913/2.551), com calibração, robustez e
  qualidade nos limiares já registrados.
- Classificações finais restritas ao mercado de referência:
  **VALIDADA / NÃO VALIDADA / INCONCLUSIVA / INTERROMPIDA**.
- Hipótese, estratégia, parâmetros, alfa, alvo, marcos, paradas,
  teto e hash de congelamento inalterados.

## 3. Etapa A — métricas registradas

Janela [2023-11-05, 2025-11-05) UTC, Coinbase ETH-USD M1:
1.052.940 candles, completude de 100%, zero lacunas; 7.136
sinais primários (3.972 wins / 3.159 losses / 5 empates); win
rate decisiva 55,70% contra breakeven de 55,56% a payout 0,80;
EV de referência +0,26%/operação; IC95 bootstrap em blocos de
7 dias [−1,91%, +2,44%], cruzando zero; n_eff = 6.512
(`effective_n_from_entry_times`); p_R1 circular ≈ 1,0×10⁻⁵
(alinhamento temporal, não vantagem econômica); p binomial
secundário = 0,414, não significativo; concentração máxima numa
metade temporal de 50,08%; metades com EV +0,32% e +0,20%.
Portão CONTINUA comprovado por evidência; triagem aprovada não é
vantagem demonstrada. Artefatos em `storage/fase5/etapa_a/` com
manifesto SHA-256 e ledger de valores-p; documentos
`docs/FASE5_ETAPA_A_RESULTADO.md` (`6dbdcaa`) e
`docs/FASE5_ETAPA_A_FECHAMENTO_E_PRONTIDAO_B.md` (`a8835cf`).

## 4. Prontidão e pipeline da Etapa D

- Hash de congelamento reproduzido e confere:
  `c24ca800f010b9776fb7331db5f6ca1e5dc0f7a7ad9f5a593ac276bb48cd0c7d`.
- Validação operacional prévia: 38 verificações, 0 falhas, só
  ambiente isolado/sintético (`b8c5d06`): retomada idempotente,
  backup/restauração com manifesto, duas instâncias recusadas,
  cauda parcial em quarentena, corrupção bloqueia inicialização,
  monitor de relógio com bloqueio ≥ 1 s.
- Teste sintético da Etapa B executado nesta data: todos
  passaram, incluindo a regressão do defeito do §6.
- Pipeline da Etapa D em `scripts/fase5/etapa_d/`
  (`avaliar_etapa_d.py`, `teste_sintetico_d.py`): n/n_eff, win
  rate vs breakeven, EV e intervalos bootstrap em blocos de
  7 dias (B = 20.000, seed 20261211), autocorrelação, concentração
  por metade/mês, tercis de volatilidade, direção, horário,
  calibração (Brier/skill/ECE/inclinação), sensibilidades do §5
  da V3, baselines, binomial e R1 secundários, classificação
  V3. Testado com sinais sintéticos (VALIDADA / INCONCLUSIVA /
  NÃO VALIDADA / INTERROMPIDA exercitadas) e dry-run mecânico
  sobre os sinais da Etapa A (n = 7.136, EV e n_eff conferindo
  com o registrado), rotulado sem conclusão e sem ledger. Modo
  real recusa rodar sem flag de autorização da Etapa D e recusa
  sobrescrever saída.

## 5. Etapa B iniciada — estado na partida

- **Início:** supervisor watchdog iniciado em
  2026-12-11T17:00:05Z (12:00 America/Rio_Branco), primeiro
  registro do registry às 17:00:19Z, com hash de congelamento
  verificado na partida e git_head `6fd5c79`.
- **Mecanismo:** `scripts/fase5/etapa_b/supervisor.sh` (watchdog
  com trava de instância única e reinício automático), porque o
  systemd de usuário não tem barramento nesta VM. Auto-start após
  reboot não é comprovável aqui; após reinicialização é preciso
  start manual, e o downtime vira lacunas registradas.
- **Relógio — bloqueio ativo:** sonda pré-partida e registros do
  serviço mediram offset local − Coinbase HTTPS entre −1,06 s e
  −1,23 s (kernel STA_UNSYNC, UDP NTP bloqueado no ambiente),
  acima do limite de 1 s do desenho. Conforme o protocolo, o
  serviço **bloqueia decisões** e registra lacunas com o desvio;
  retorno somente após duas sondagens seguidas abaixo do limite.
  Nenhum contorno foi aplicado. Enquanto o desvio persistir, o
  forward não acumula sinais — é o comportamento seguro
  desenhado, e um risco operacional real a acompanhar (ver §8).
- **Primeiros registros:** início, eventos de qualidade de
  relógio, retomadas e a primeira grade como lacuna por relógio
  fora do limite; zero decisões, zero desfechos, zero marcos até
  o fechamento deste relatório. Registry íntegro na verificação
  (`verify` OK, hash-chain sem erros, cauda parcial zero).
- **Calendário esperado:** alvo n_eff = 2.551 (≈ 302 dias à
  frequência esperada de 8,4 efetivos/dia, contados a partir do
  acúmulo efetivo de sinais), teto de 18 meses desde o primeiro
  sinal forward; marcos somente em n_eff 638/1.276/1.913/2.551;
  futilidade nos marcos de 50%/75%; avaliação final em até
  2 semanas após o fechamento.

## 6. Problema corrigido na partida

Na primeira partida, um `ReadTimeout` da API pública da Coinbase
derrubou o processo do serviço (o supervisor reiniciou e a
retomada foi idempotente, sem duplicação). Causa raiz:
`buscar_candles_coinbase` não tratava exceção de rede/HTTP.
Correção na infraestrutura (`scripts/fase5/etapa_b/etapa_b.py`,
motor congelado intocado): falha de coleta retorna os candles já
obtidos, registra evento de qualidade com throttle e deixa a
grade virar AGUARDAR por qualidade ou lacuna pelas regras
existentes — nunca sinal fabricado. Coberta por teste sintético
novo; serviço reiniciado para aplicar, retomada sem duplicação e
registry íntegro.

## 7. Acompanhamento agendado

- **Verificação diária** (08:00 America/Rio_Branco): serviço vivo,
  integridade e relógio; reinicia se parado sem parada registrada;
  reporta marco/parada novos e bloqueio de relógio persistente.
- **Âncora externa semanal** (segunda, 09:00): executa `ancora`,
  verifica âncoras e integridade, acrescenta hash final e
  contagem em `docs/FASE5_ETAPA_B_ANCORAS.md` com commit, sem
  push.
- **Relatório mensal descritivo** (dia 1, 09:30): qualidade,
  frequência e calibração descritiva do mês anterior; proibido
  reportar eficácia fora dos marcos pré-registrados.

## 8. Limitações, riscos e pendências reais

- **Relógio fora do limite na partida** (−1,06 s a −1,23 s
  medidos): decisões bloqueadas até o desvio ficar abaixo de 1 s
  em duas sondagens seguidas. Se o desvio for estrutural da VM,
  o forward não anda e isso precisa de decisão do Kauã/Atlas —
  afrouxar o limite seria mudança de critério e exige novo
  pré-registro antes de qualquer dado afetado; não foi feito.
- Auto-start após reboot não comprovável nesta VM; substituição
  de VM em deploy para o serviço até o start manual (lacunas
  registradas, sem perda do registry em `~/workspace`).
- API pública Coinbase sem garantia de longo prazo;
  timeouts/429 viram AGUARDAR/lacunas, nunca dados inventados.
- Poder: com EV da ordem do observado na Etapa A (+0,26%), o
  desfecho esperado é futilidade ou INCONCLUSIVA. O desenho
  detecta vantagem grande em referência (79% de poder a
  +4,4%); vantagem pequena provavelmente não será demonstrada.
- Veredito restrito à referência: divergência, payout, latência
  e liquidação reais de qualquer corretora seguem desconhecidos e
  fora do escopo; cenários hipotéticos não os substituem.
- Pendências: acompanhar o relógio; executar/commitar a âncora
  semanal de fato; ao fechar a Etapa B, autorizar e executar a
  Etapa D uma única vez e entregar o relatório final da fase.

## 9. Commits e arquivos desta entrega

- `6fd5c79` — pré-registro V3 + pipeline da Etapa D e teste.
- Correção de falha de coleta e este relatório: commit seguinte
  na branch `fase4-motor-binario`, sem push/merge.
- Arquivos novos: `docs/FASE5_PRE_REGISTRO_V3.md`,
  `scripts/fase5/etapa_d/avaliar_etapa_d.py`,
  `scripts/fase5/etapa_d/teste_sintetico_d.py`,
  `docs/FASE5_RELATORIO_ESTADO.md`. Arquivos modificados:
  `scripts/fase5/etapa_b/etapa_b.py` e
  `scripts/fase5/etapa_b/teste_sintetico_b.py` (infraestrutura,
  motor congelado intocado). Dados do forward em
  `storage/fase5/etapa_b/` (fora do git, conforme desenho).
- Decisões/resultados prospectivos registrados até aqui: zero
  decisões, zero desfechos; registros de início/retomada/
  qualidade e lacuna de relógio conforme §5.
