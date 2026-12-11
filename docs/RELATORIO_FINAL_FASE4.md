# RELATÓRIO FINAL — FASE 4 DO ORION: MOTOR BINÁRIO

Autorização: Kauã, 11/12/2026 08:28 (prompt oficial de execução da Fase 4).
Branch `fase4-motor-binario` a partir de `02aa5a2` (encerramento da Fase 3).
Sem push, sem merge. Fase 3 não reaberta; nenhum arquivo da Fase 3 alterado.

## 1. Resumo executivo

O Motor Binário foi construído integralmente (módulos A–J), com pesquisa
técnica prévia, pré-registro de hipóteses antes de qualquer experimento,
dados M1 reais coletados, validação científica completa, auditoria
independente e correção de todos os achados importantes.

**Veredito científico: nenhuma estratégia demonstrou vantagem.** No
experimento pré-registrado (24 testes, Holm), 24/24 concluíram "sem
evidência suficiente — AGUARDAR". Tendência, momentum e Donchian em M1
perderam de forma consistente (EV −14% a −21%/trade a payout 0,80).
Reversão à média é a única hipótese não refutada, sem poder estatístico
para alegar vantagem. O comportamento correto do motor hoje é AGUARDAR.

**Veredito técnico: aprovado** nos critérios da Fase 4 (seção 13), sem
qualquer alegação de rentabilidade.

## 2. Arquitetura final

Pacote `binary/` (stdlib; sem dependências novas), detalhado em
`docs/FASE4_ARQUITETURA_MOTOR_BINARIO.md`. Pipeline: normalização (A) →
qualidade (B) → contexto (C) → estratégias (D) → sinais sem dupla
contagem (E) → probabilidade calibrável com IC (F) → EV com gate
`ci_low > p* + margem` (G) → risco obrigatório sem contorno (I) →
decisão CALL/PUT/AGUARDAR com motivos (H) → registro append-only com
hash-chain (J). AGUARDAR é o default; qualquer bloqueio ⇒ AGUARDAR.
Quatro preços separados; preço da corretora desconhecido = `None`, nunca
igualado à referência. Estatística/validação em `stats.py`,
`backtest.py`, `validation.py`, `adapter.py`.

## 3. Componentes implementados

`types`, `normalize`, `quality`, `context`, `strategies`, `signals`,
`probability`, `ev`, `engine`, `risk`, `registry`, `stats`, `backtest`,
`validation`, `adapter` + script de experimento
`scripts/fase4_experimento.py`. Pesquisa:
`docs/FASE4_PESQUISA_TECNICA.md` (1.012 linhas, com rejeitados e motivos).
Pré-registro: `docs/FASE4_PRE_REGISTRO.md` (+ adendos datados pós-auditoria).

## 4. Estratégias e critérios

Hipóteses independentes versionadas, parâmetros fixos pré-registrados,
sem tuning: Donchian 20 (sem favorecimento), EMA9/21+RSI, Bollinger+RSI
(reversão), ROC10. Baselines: sempre-CALL/PUT, aleatório, momentum5.
Critério de vantagem (todos): ci_low > p* + 0,05; p R1 Holm < 0,05;
n_eff ≥ 2.551; Brier < 0,25; maioria dos folds acima do breakeven.
Resultados completos em `docs/FASE4_RESULTADOS_EXPERIMENTO.md` e
`evidencias/fase4_experimento_resultados.json`; ledger de valores-p com
672 registros (rodadas 1+2, incluindo folds) em
`evidencias/fase4_pvalues.jsonl`.

## 5. Fontes de dados e limitações

Coinbase pública M1 BTC/ETH: 45 dias completos, 64.800 candles/ativo,
zero lacunas; profundidade histórica verificada desde 2015/2016
(`docs/FASE4_DADOS_M1.md`). FMP gratuito sem 1min/B3; Brapi sem M1.
Preço Coinbase é **referência**, não preço da Olymp Trade: divergência,
latência, payout efetivo e regras de liquidação da corretora seguem
desconhecidos e modelados como margem/incerteza declarada. Expiração
15 min é hipótese testada junto a 5/10 min, horizontes nunca misturados.

## 6. Testes executados e resultados

- Testes novos do motor: **127** (`tests/test_binary_*.py`), cobrindo
  componentes, integração ponta-a-ponta, causalidade, qualidade, EV
  exato, gate, risco, registry/ledger, rotulagem, walk-forward
  purge/embargo, R1/Holm/binomial e regressões da auditoria.
- Auditoria independente executou **10 mutações** (gate invertido, purge
  removido, Donchian com candle atual, nulo 0,5, risco desligado, Holm
  sem correção, entrada no close, embargo removido, qualidade ignorada,
  broker=referência): **10/10 detectadas** pela suíte.
- Suíte completa (Fase 3 + Fase 4): **1.255 testes, OK, 302,8 s**
  (`python3 -m unittest discover -s tests`, exit 0; 1.128 da Fase 3 +
  127 novos). Nenhum teste ignorado/desativado conhecido nos novos.

## 7. Auditoria e defeitos encontrados

Auditoria independente (agente separado, somente leitura): **0 críticos,
11 importantes**, menores listados. Ciência honesta confirmada (sem
look-ahead, sem alegação indevida, ledger conferindo 1:1 com resultados).
Importantes: risco efêmero sem estado persistente; config sem validação
(margem negativa liberava CALL abaixo do breakeven); calibração por
pooling entre direções; binomial com n bruto sobreposto; R1 com shifts
dentro do horizonte; 480 p-valores de fold fora do ledger; critérios 4/5
fora do veredito e Bonferroni/sensibilidade ausentes do JSON; rotulador
aceitando NaN/buraco pré-entrada; candle recente inválido só avisando;
experimento sem testar o motor; hash-chain sem detectar truncamento e
registry aceitando resultado duplicado.

## 8. Correções realizadas

Todos os 11 importantes corrigidos na causa raiz, com teste de regressão
por achado, e os menores baratos também (payout ilegível, symbol
minúsculo, NaN em breakeven/Brier, semântica de `reference_entry`,
reset diário UTC, divergência EMA+RSI registrada em adendo). Experimento
reexecutado (rodada 2, ledger anexado sem apagar a rodada 1): counts
idênticos, veredito inalterado 24/24 AGUARDAR; p R1 de reversão mudou
levemente com `min_shift` (detalhes no relatório de resultados).

## 9. Limitações conhecidas e backlog

- Sem feed da corretora: divergência/latência/liquidação/payout reais
  desconhecidos; margem é parâmetro declarado, não medição.
- 45 dias de M1 não têm poder para EV pequeno (anos, pela V2.2);
  reversão à média aguarda coleta longa + pré-registro focado.
- Calibração probabilística não demonstrada (Brier ≈ 0,25).
- Hash-chain detecta adulteração interna, não truncamento de sufixo sem
  âncora externa (backlog: ancoragem externa).
- Motor não integrado a dashboard nem a loop forward/paper (backlog;
  forward exige autorização própria).
- Limiares de força/margens/limites são hipóteses declaradas, não
  otimizados. R1 sobre sequência de trades tem limitação residual
  documentada mesmo com `min_shift`.

## 10. Estado do Git

Branch `fase4-motor-binario`, sem push/merge. Commits: `4f553a9` (motor
A–J, validação, pesquisa, dados, pré-registro), `920339b` (experimento
rodada 1 + ledger), commit final de correções pós-auditoria + rodada 2 +
este relatório. Suíte completa: 1.255 testes OK (302,8 s). Diff vs
`02aa5a2`: somente arquivos novos da Fase 4; Fase 3 intacta. Untracked
pré-existentes preservados e não commitados.

## 11. Holdout protegido

Confirmado: `storage/history_4y/` não foi aberto, consultado nem usado
em nenhuma frente, experimento ou auditoria da Fase 4.

## 12. Nenhuma execução real

Confirmado: sem dinheiro real, sem corretora, sem ordens, sem execução
automática, sem alteração autônoma de estratégia. O motor analisa,
simula, registra e recomenda — e, com a evidência atual, recomenda
AGUARDAR.

## 13. Veredito final

**APROVADO tecnicamente** — arquitetura implementada e documentada,
componentes integrados e testados, CALL/PUT/AGUARDAR conforme as regras,
probabilidades com incerteza, EV correto, risco efetivo sem contorno,
histórico íntegro e reproduzível, auditoria sem críticos/importantes
pendentes, limitações documentadas, holdout protegido, sem execução real.

**Rentabilidade: NÃO demonstrada.** Nenhuma estratégia aprovada para
operar; 24/24 AGUARDAR. Aprovação técnica não é promessa de lucro.
Fases posteriores, coleta forward, acesso ao holdout e operações reais
exigem autorização separada do Kauã.
