# ORION — Fase 5: Relatório Final de Encerramento

**Data do encerramento:** 11/12/2026 (decisão do proprietário Kauã)
**Branch:** `fase4-motor-binario` · **HEAD na abertura deste relatório:** `ff0c233`
**Hash de congelamento do motor:** `c24ca800f010b9776fb7331db5f6ca1e5dc0f7a7ad9f5a593ac276bb48cd0c7d` (reproduzido e confere no encerramento)

## Veredito

# INCONCLUSIVA — ENCERRADA ADMINISTRATIVAMENTE

Justificativa:

- A Etapa A produziu evidência histórica preliminar, não validação prospectiva.
- O intervalo de confiança de 95% do valor esperado cruza zero: [−1,91%, +2,44%] por operação.
- O teste binomial contra o ponto de equilíbrio não demonstrou vantagem estatística (p = 0,414).
- A coleta prospectiva da Etapa B foi iniciada em 11/12/2026 com autorização expressa do proprietário e encerrada administrativamente no mesmo dia, antes de qualquer marco estatístico e com zero sinais primários acumulados.
- **Não há comprovação de vantagem econômica prospectiva. A rentabilidade não foi comprovada.**

Este encerramento é administrativo, por decisão do proprietário de não aguardar os meses necessários para completar a amostra prospectiva registrada (alvo n_eff = 2.551, teto de 18 meses). Nenhum critério foi flexibilizado, nenhum parâmetro foi alterado e nenhuma evidência foi fabricada para obter resultado positivo. Backtest/triagem histórica não é apresentado como validação prospectiva em nenhuma parte deste relatório.

## 1. Hipótese e desenho congelado

- Ativo ETH-USD, fonte de referência Coinbase, temporalidade M1.
- Estratégia primária: reversão à média com Bollinger Bands (20, 2σ) e RSI14 (30/70).
- Decisões CALL / PUT / AGUARDAR em grade de 5 minutos; entrada no open do candle seguinte; expiração hipotética de 15 minutos; payout de cenário de referência 0,80 (empate devolve stake); ponto de equilíbrio a payout 0,80: 55,56% de acerto decisivo.
- Motor congelado e identificado por hash (acima); registro append-only com decisão antes do desfecho.
- Critérios confirmatórios congelados: teste sequencial O'Brien-Fleming, alfa 0,05 unilateral, marcos em n_eff 638 / 1.276 / 1.913 / 2.551, futilidade por poder condicional < 10% nos marcos de 50% e 75%, teto de 18 meses.
- Pré-registros preservados integralmente: `docs/FASE5_PRE_REGISTRO.md` (V1), `docs/FASE5_PRE_REGISTRO_V2.md` (V2) e `docs/FASE5_PRE_REGISTRO_V3.md` (V3, vigente ao encerramento).

## 2. Estado final de cada etapa

### Etapa A — Triagem histórica: CONCLUÍDA, portão CONTINUA

Executada em 11/12/2026 sobre janela histórica intocada [2023-11-05, 2025-11-05) UTC, anterior ao holdout com margem de 30 dias. Coleta Coinbase M1 ETH completa: 1.052.940 candles, 0 lacunas (completude 100%).

Resultados (payout de cenário 0,80):

| Métrica | Valor |
|---|---|
| Sinais | 7.136 (3.972 wins / 3.159 losses / 5 empates) |
| Win rate decisiva | 55,70% (equilíbrio: 55,56%) |
| EV por operação | +0,2607% |
| IC95 do EV (bootstrap blocos 7d, B=20.000) | [−1,91%, +2,44%] — **cruza zero** |
| n_eff | 6.512 |
| p_R1 (alinhamento temporal, 100.000 sims, seed 20261211) | ≈ 1,0×10⁻⁵ |
| p binomial secundário vs breakeven | 0,414 (não significativo) |
| Concentração máxima por metade | 50,08% |
| EV por metade | +0,3202% / +0,2013% |
| Brier | 0,263 |

Portão V2 §6.1: **CONTINUA** (EV > 0, p_R1 < 0,05, concentração ≤ 70%, n_eff ≥ 1.000; refutação não disparada). Leitura honesta registrada na época e mantida aqui: triagem aprovada não é vantagem demonstrada. O efeito pontual (+0,26%/operação) ficou muito abaixo do efeito de desenho (+4,4%), o IC95 cruza zero, o binomial não é significativo e o R1 significativo indica alinhamento temporal, não vantagem econômica. Sensibilidade a payout: 0,70 → EV −5,31%; 0,75 → −2,52%; 0,85 → +3,04%; 0,90 → +5,83% por operação. Documento: `docs/FASE5_ETAPA_A_RESULTADO.md`; fechamento auditável: `docs/FASE5_ETAPA_A_FECHAMENTO_E_PRONTIDAO_B.md`.

### Etapa B — Coleta prospectiva (forward paper): INICIADA E ENCERRADA ADMINISTRATIVAMENTE

- Autorizada expressamente pelo proprietário em 11/12/2026 às 11:59 (America/Rio_Branco) e iniciada às 12:00 locais (2026-12-11T17:00:05Z), após registro da V3, confirmação de prontidão e sonda de relógio.
- Encerrada administrativamente em 11/12/2026 por decisão do proprietário, antes de qualquer marco estatístico. Nenhum marco O'Brien-Fleming foi atingido; nenhuma estatística de eficácia prospectiva foi calculada ou é reivindicada.
- Registros acumulados no registry append-only (`storage/fase5/etapa_b/registry.jsonl`), preservados sem alteração:
  - 41 registros no total, seq 0–40, hash-chain íntegra (verificação final `ok: true`, 0 erros, cauda parcial 0 bytes);
  - hash final do registry: `bcf749b1b62d76cfd2c6cf2ebb18eba7123f1408a2ef7aa9cefb50932fe9c1c7`;
  - 1 registro de início, 5 retomadas, 5 decisões (todas com sinal primário nulo/AGUARDAR — **zero sinais primários**), 2 desfechos (resultado primário nulo), 4 lacunas (todas `relogio_fora_do_limite`, no bloqueio inicial de relógio), 24 eventos de qualidade, 0 marcos, 0 paradas registradas;
  - primeiro registro: 2026-12-11T17:00:19Z; último registro: seq 40 em 2026-12-11T17:44:59Z;
  - candles armazenados: 341 únicos (365 linhas em `candles.jsonl`, incluindo correções append-only de candles jovens).
- Procedimento de parada: no momento do encerramento (2026-12-11T18:09Z / 13:09 America/Rio_Branco) o serviço já não estava em execução — o processo havia morrido sem registro de parada após o último registro das 17:44:59Z, comportamento já observado em reinício/substituição de VM durante o dia. O comando oficial de parada do supervisor foi executado (`supervisor.sh stop`, retorno "não está rodando", pidfile removido) e o status confirmado como parado. Como o mecanismo de evento de parada exige o serviço vivo e reiniciá-lo criaria registros novos de retomada/grades, nenhum registro foi fabricado: o encerramento administrativo fica documentado neste relatório, com data/hora e último seq (40) acima.
- Acompanhamento desativado: os quatro agendamentos da Etapa B foram removidos um a um e a lista final foi conferida — verificação diária (`orion-fase5-etapa-b-verificacao-diaria`), âncora semanal (`orion-fase5-etapa-b-ancora-semanal`), relatório mensal descritivo (`orion-fase5-etapa-b-relatorio-mensal`) e watchdog horário (`orion-fase5-etapa-b-watchdog-horario`). Nenhum agendamento restante é capaz de reiniciar o serviço. Agendamentos de outros projetos (Analisador BTC) não foram tocados.

### Etapa C — Corretora: REMOVIDA, NÃO EXECUTADA

Removida como dependência operacional por diretriz oficial de 11/12/2026, registrada na V3 antes de qualquer execução afetada. Nenhum OCR, captura de tela, automação de navegador, API não autorizada ou dado da Olymp Trade (ou de qualquer corretora) foi coletado, armazenado ou utilizado. O critério operacional com divergência medida (C-OP3) foi declarado inaplicável na V3, sem substituto por margem presumida.

**Limitação obrigatória:** resultados obtidos com dados de referência da Coinbase não comprovam rentabilidade nem execução real na Olymp Trade ou em qualquer outra corretora. Payouts usados foram cenários hipotéticos documentados, nunca payout observado.

### Etapa D — Avaliação final: PIPELINE PREPARADO, AVALIAÇÃO NÃO EXECUTADA

Pipeline de avaliação (`scripts/fase5/etapa_d/avaliar_etapa_d.py`) preparado e testado com dados sintéticos (17/17 verificações, quatro classificações exercitadas) e dry-run mecânico sobre os sinais já registrados da Etapa A, rotulado sem conclusão. A avaliação confirmatória não foi executada por ausência de amostra prospectiva — executá-la sobre 5 decisões sem sinal primário não teria qualquer significado estatístico.

## 3. Testes e verificações realmente executados na fase

- Etapa A: coleta completa verificada (completude, lacunas, duplicados, OHLC), análise conforme desenho congelado, ledger de valores-p, fechamento auditável com recomputação independente de EV/metades/n_eff a partir dos sinais registrados e reverificação da cadeia do ledger.
- Validação operacional da Etapa B (ambiente isolado, dados sintéticos): 38 verificações, depois 40/40 após a correção da sonda de relógio — reinicialização/retomada idempotente, backup/restauração com manifesto, duas instâncias simultâneas recusadas, falha durante gravação com quarentena de cauda parcial, corrupção bloqueando inicialização, monitor de relógio com desvios simulados de 0,5 s / 1 s / 2 s. Documento: `docs/FASE5_ETAPA_B_VALIDACAO_OPERACIONAL.md`.
- Testes sintéticos da Etapa B e da Etapa D: todos verdes nas execuções registradas.
- Diagnóstico de relógio: desvio real da VM ≈ −0,91 s (dentro do limite de 1 s, margem ~0,1 s) somado a viés de medição da sonda de −0,15 a −0,25 s (proxy/TLS pré-carimbo), corrigido na infraestrutura com keep-alive e mediana de menor RTT, provado com teste. Documento: `docs/FASE5_DIAGNOSTICO_RELOGIO.md`.
- Endurecimento: erro grave de candles jovens incompletos (CDN com `max-age=300`, placeholders volume-zero) que envenenaria 5 horas de grades, corrigido com assentamento de 180 s, cache-bust e correção append-only — nenhum sinal perdido nem fabricado; divergência de símbolo ETH/ETH-USD corrigida na infraestrutura; demais correções de causa raiz com teste. Documento: `docs/FASE5_ENDURECIMENTO.md`.
- Verificação final de encerramento: hash de congelamento reproduzido e confere; registry íntegro (`ok: true`); serviço parado; agendamentos removidos e lista conferida.

## 4. Commits relevantes (branch `fase4-motor-binario`, sem push/merge)

| Commit | Conteúdo |
|---|---|
| `d011499` | Plano de execução da Fase 5 |
| `05a2284` | Pré-registro V1 |
| `a53d289` | Emenda de precisão (piso n_eff, Clopper-Pearson) |
| `c844420` | Análise EV operacional (cobertura e poder simulados) |
| `b72293d` | Pré-registro V2 |
| `35fe3fb` | Prontidão da Etapa A (sem coleta) |
| `6dbdcaa` | Etapa A executada, portão CONTINUA |
| `a8835cf` | Fechamento auditável da Etapa A e prontidão da Etapa B |
| `b8c5d06` | Validação operacional da Etapa B (sem iniciar forward) |
| `6fd5c79` | Pré-registro V3 sem dependência de corretora + pipeline Etapa D |
| `3d732d2` | Relatório de estado, Etapa B iniciada, correção de falha de coleta |
| `b1a8cf3` | Diagnóstico do desvio de relógio e correção do viés da sonda |
| `ff0c233` | Endurecimento final (candles assentados, símbolo, watchdog horário) |

Este relatório é commitado em seguida, como registro documental do encerramento. Quatro arquivos untracked pré-existentes foram preservados sem alteração (`docs/AUDITORIA_AMPLIACAO_ORION.md`, `docs/DIAGNOSTICO_FMP_MCP.md`, `dashboard/SPACE_BUILD.md`, `dashboard/space_data.json`).

## 5. Limitações e pendências (backlog)

- **Amostra prospectiva inexistente para fins confirmatórios:** 5 decisões, zero sinais primários, nenhum marco. Nada sobre desempenho futuro da hipótese foi demonstrado nem refutado prospectivamente.
- **Efeito histórico pequeno e incerto:** EV pontual de +0,26%/operação com IC95 cruzando zero; mesmo se real, seria facilmente consumido por divergência de preços, payout menor que o cenário, latência e custos — nenhum deles medido em corretora.
- **Poder do desenho:** mesmo completando a coleta (~10 meses até n_eff 2.551), o poder era de 80% apenas para EV de +4,4%/operação; para efeito da ordem do observado, o desfecho esperado seria futilidade ou inconclusão.
- **Relógio da VM sem disciplina:** desvio ≈ −0,80 a −0,91 s contra limite de 1 s, sem mecanismo legítimo de correção neste ambiente; bloqueio de decisões poderia voltar legitimamente numa retomada futura.
- **Auto-start pós-reboot não comprovável nesta VM:** systemd de usuário sem barramento; o serviço morreu em reinícios/substituições de VM durante o próprio dia de operação, com retomada manual sem perda e downtime virando lacunas.
- **Fonte de dados sem garantia:** API pública Coinbase; falhas viram AGUARDAR/lacunas registradas, nunca sinais fabricados.
- Pendências documentais herdadas, sem ação neste encerramento: disposição dos 4 arquivos untracked; confirmação OpenTimestamps de checkpoint antigo; correção de escopo MACD no painel Streamlit. Melhorias não críticas permanecem no backlog. Nenhuma Fase 6 foi criada; fases anteriores não foram reabertas.

## 6. Declarações

- **Nenhuma operação real foi executada.** Não houve dinheiro real, ordens, conexão do motor a corretora ou execução automática em nenhum momento da Fase 5. A Etapa B operou exclusivamente em modo paper sobre dados de referência.
- **O holdout não foi acessado.** O diretório protegido permaneceu fechado durante toda a fase; a janela da Etapa A foi anterior a ele, com margem.
- **Nenhum registro foi alterado retroativamente.** Registry e candles da Etapa B permanecem append-only e preservados; correções geraram registros novos.
- **A rentabilidade não foi comprovada.** A hipótese de reversão à média em ETH M1 com expiração de 15 minutos permanece sem vantagem econômica demonstrada: evidência histórica preliminar com IC95 cruzando zero e binomial não significativo, e nenhuma evidência prospectiva.

## 7. Conclusão

A Fase 5 cumpriu o desenho até onde foi executada: pré-registro congelado e versionado, triagem histórica completa com portão aprovado sem mascaramento, infraestrutura prospectiva validada e endurecida, coleta iniciada com autorização expressa e encerrada por decisão do proprietário antes de qualquer marco.

**Veredito final: INCONCLUSIVA — ENCERRADA ADMINISTRATIVAMENTE.**

O que foi demonstrado: a infraestrutura registra decisões antes do desfecho, sobrevive a falhas sem duplicar nem fabricar sinais, e a hipótese não foi refutada na triagem histórica. O que continua sem demonstração: qualquer vantagem econômica, prospectiva ou em corretora. Nada da Fase 5 ficou rodando após este encerramento.
