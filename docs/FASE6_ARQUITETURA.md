# ORION — Arquitetura real e integração da Fase 6

Data: 11/12/2026. Branch `fase6-integracao`. Este documento descreve a
arquitetura **como ela é no código** (levantamento executado, não desenho
aspiracional), incluindo o que ficou desconectado e por quê.

> **Sistema funcional ≠ estratégia lucrativa.** A Fase 6 integra e torna
> operável, em **simulação**, o que já existia. Rentabilidade **não** está
> comprovada: a Fase 5 encerrou administrativamente **INCONCLUSIVA** e o
> estimador de probabilidade não é calibrado — por isso o motor responde
> AGUARDAR. Nenhuma parte deste sistema executa ordens, fala com corretora
> ou usa dinheiro real.

## 1. Mapa de módulos

### 1.1 Pré-existentes (não alterados pela Fase 6, salvo onde indicado)

| Pacote | Arquivos / linhas (aprox.) | Responsabilidade | Papel na Fase 6 |
|---|---|---|---|
| `binary/` | 16 / 3.501 | Motor binário: contexto/regime, estratégias, probabilidade, EV, risco, decisão CALL/PUT/AGUARDAR, validação estatística, registry histórico | **Reusado como está** pelo `sistema/` (`BinaryEngine`, `EngineConfig`, `ProbabilityEstimator`, `BinaryRiskState`). Nenhuma estratégia/parâmetro/critério alterado. |
| `data/` | 11 / 1.105 | Coleta/cache/armazenamento (Coinbase, Brapi, Yahoo), schemas | Fonte histórica/spot; o `sistema/` tem fonte M1 própria (ver §3.2). Não é dependência do fluxo integrado. |
| `core/` | 6 / 4.488 | Núcleo de inteligência: contratos, memória SQLite append-only hash-chain, governança, biblioteca | Base das Fases 2/3; lido pelo painel clássico. Não é o registry do sistema integrado. |
| `learning/` | 10 / 5.408 | Laboratório, seletor, motor de aprendizado, monitor, evolução, simulação contínua (spot) | Desconectado do fluxo binário integrado (ver §5). |
| `risk/` | 5 / 489 | Gestão de risco spot (guards, sizing, manager) | O risco binário vive em `binary/risk.py`; `risk/` segue para o painel clássico/spot. |
| `indicators/`, `strategies/` | 7+11 / 2.488 | Indicadores e estratégias spot (TrendRSI, MACD) + backtest | Histórico spot; sem papel no fluxo integrado. |
| `dashboard/` | app + 8 páginas + `data_access.py` | Central de Controle Visual (Streamlit+Plotly) | Ganhou a página 9 (Sistema Integrado) e `sistema_view.py` na frente 2. Páginas clássicas somente leitura. |
| `scripts/fase5/` | — | Scripts históricos da Fase 5 (Etapas A/B/D) | **Somente leitura histórica.** Não são dependência do `sistema/`; padrões aprendidos foram reimplementados. |
| `config/`, `reports/` | 3+3 | Configuração geral e relatórios | Sem mudança na Fase 6. |

### 1.2 Novo na Fase 6: pacote `sistema/` (frente 1, commit `93802b2`)

| Módulo | Linhas | Responsabilidade | Interface principal |
|---|---|---|---|
| `sistema/config.py` | 140 | `SystemConfig`: símbolo (ETH-USD), payout de cenário 0,80, expiração 15 min, grade 5 min, assentamento 180 s, limite de relógio 1 s; overrides `ORION_*` (nenhuma chave aceita) | `SystemConfig.from_env()` |
| `sistema/fontes.py` | 446 | Fontes de candles M1 com origem rotulada em cada candle: Coinbase pública (cache-bust, só candles fechados e assentados, paginação em janelas de até 300), fixture CSV/JSON, sintética com seed | `CandleSource.fetch_candles(symbol, limit)`, `health()` |
| `sistema/monitor.py` | 326 | Saúde: relógio (sonda HTTPS Coinbase keep-alive, mediana dos menores RTT), dado atrasado/incompleto/jovem, disco, memória, registry, heartbeat. Veredito ternário `ok`/`degradado`/`inseguro` | `HealthMonitor.check(...) -> seguro_para_decidir` |
| `sistema/pipeline.py` | 315 | Fluxo de análise: fonte → qualidade → monitor → `binary.BinaryEngine` → registro antes de qualquer desfecho. Estado inseguro ou falha de fonte ⇒ AGUARDAR registrado com bloqueio/alerta | `analisar_agora(config, fonte)` |
| `sistema/registro.py` | 479 | Registry próprio append-only JSONL com hash-chain: trava `flock` entre processos, `fsync` arquivo+diretório, quarentena de cauda parcial, backup com manifesto SHA-256, âncora. Recusa diretórios em `storage/fase5/` e `storage/history_4y/` | `SystemRegistry.append/verify/backup/restore` |
| `sistema/simulacao.py` | 247 | Simulação causal em grade (âncora no epoch): decisão só com candles até o fechamento da grade, entrada no open seguinte, expiração no close de +15 min, decisão registrada antes do desfecho | `run_simulation(config, candles, origem)` |
| `sistema/estado.py` | 272 | Snapshot somente leitura para o painel: nunca escreve, nunca busca rede, ausência = `None`/"indisponível", Fase 5 lida como histórico | `snapshot_estado(config) -> dict` |
| `sistema/cli.py` | 222 | CLI `python -m sistema {status,analisar,simular,verificar,backup,restaurar,monitorar}`, saída JSON; exit 0 sucesso (AGUARDAR é sucesso), 1 erro/verificação reprovada, 2 uso inválido ou monitor inseguro | `main(argv)` |

### 1.3 Painel (frente 2, commit `0182ff3`; correção frente 3)

- `dashboard/pages/9_Sistema_Integrado.py` (330 linhas): renderiza o
  snapshot e expõe as únicas ações de escrita permitidas — atualizar
  análise (mercado atual, registra decisão de simulação), simulação
  sintética/fixture rotulada, verificar integridade, backup. Sem ordens,
  sem corretora, aviso permanente de rentabilidade não comprovada.
- `dashboard/sistema_view.py` (609 linhas): camada pura snapshot →
  exibição, testável sem Streamlit; tabelas em markdown.
- Páginas clássicas (`app.py`, páginas 2–8): somente leitura sobre
  `core/`/`learning/`/histórico; tabelas via `st.dataframe`/`st.table`
  (defeito pyarrow corrigido na frente 3 — ver §4.1).

## 2. Fluxo integrado

```mermaid
flowchart TD
    A[Fonte de candles M1<br/>Coinbase assentada / fixture / sintética rotulada] --> B[Validação de qualidade<br/>assentamento, atraso, completude]
    B --> C[Monitor de saúde<br/>relógio, disco, memória, registry]
    C -->|inseguro| G[AGUARDAR registrado<br/>com bloqueio e alerta]
    C -->|seguro| D[Contexto/regime + estratégias<br/>binary.BinaryEngine]
    D --> E[Probabilidade + IC + n_eff<br/>EV vs payout de cenário]
    E --> F[Risco binário<br/>binary.risk]
    F --> H{Decisão<br/>CALL / PUT / AGUARDAR}
    H --> I[Registro append-only hash-chain<br/>storage/sistema/registry.jsonl]
    G --> I
    I --> J[snapshot_estado<br/>somente leitura, sem rede]
    J --> K[Painel Sistema Integrado<br/>origem rotulada em cada bloco]
    L[Simulação causal em grade<br/>sintética/fixture/histórica rotulada] --> I
    M[Fase 5 encerrada INCONCLUSIVA<br/>somente leitura histórica] --> J
```

Texto equivalente: fonte rotulada → validação de qualidade → monitor de
saúde (inseguro força AGUARDAR registrado) → contexto/regime e estratégias
do `binary/` → probabilidade com intervalo e `n_eff` → expectativa vs.
payout de cenário → risco → decisão CALL/PUT/AGUARDAR → registro
append-only **antes** de qualquer desfecho → snapshot somente leitura →
painel. A simulação em grade alimenta o mesmo registry, em diretório
próprio (`<data-dir>/simulacao`), sempre rotulada pela origem.

## 3. Dependências e interfaces

### 3.1 Dependências de runtime (pin exato em `requirements.txt`)

`numpy==1.26.4`, `pandas==2.1.4`, `requests==2.31.0`,
`streamlit==1.68.0`, `plotly==7.2.0`, `pyarrow==25.0.1` (frente 3, §4.1).
O pacote `sistema/` usa apenas stdlib + `binary/`; rede somente na fonte
Coinbase e na sonda de relógio (API pública, sem chave). Sem Binance, sem
CCXT, sem dependência paga.

### 3.2 Interfaces entre camadas

- `sistema/` → `binary/`: somente `BinaryEngine`, `EngineConfig`,
  `ProbabilityEstimator`, `BinaryRiskState` (imports em `pipeline.py` e
  `simulacao.py`). Nenhum outro pacote pré-existente é importado pelo
  fluxo integrado — a integração é por adaptador, sem tocar o motor.
- Painel → `sistema/`: `snapshot_estado()` para leitura; ações chamam as
  mesmas funções da CLI (`analisar_agora`, `run_simulation`, `verify`,
  `backup`). `sistema_view.py` não importa Streamlit.
- Persistência: `storage/sistema/` (registry principal),
  `storage/sistema/simulacao/` (simulações), backups com manifesto em
  diretório escolhido/`storage/sistema_backups/`. Fora do git.

## 4. Incompatibilidades encontradas e como foram tratadas

### 4.1 pyarrow × numpy (defeito do painel clássico — corrigido na frente 3)

- **Sintoma:** `st.dataframe`/`st.table` levantavam `ImportError` no
  `.venv`; as tabelas das páginas clássicas quebravam.
- **Causa raiz (provada):** a resolução solta da dependência transitiva
  instalava `pyarrow 26.0.1`, que exige NumPy ≥ 2 em runtime
  (`ImportError: pyarrow requires NumPy 2.0 or newer, found 1.26.4`),
  enquanto o projeto pina `numpy==1.26.4` (pin do qual os testes dourados
  dependem; afrouxá-lo foi proibido e não foi feito).
- **Compatibilidade real verificada:** o metadado do `streamlit 1.68.0`
  exige `pyarrow!=25.0.0,<27,>=12.0.0`. Testadas empiricamente no `.venv`
  (Python 3.12.3, numpy 1.26.4): 26.0.0 e 26.0.1 **falham**; 25.0.1,
  24.0.0, 23.0.1, 22.0.0 e 21.0.0 importam. Logo, **25.0.1 é a versão
  mais nova compatível com numpy 1.26.4 e com o streamlit pinado**.
- **Correção:** pin exato `pyarrow==25.0.1` em `requirements.txt` (com a
  justificativa em comentário) + instalação no `.venv`. Nenhuma página
  precisou ser reescrita; a renderização markdown da página 9 permanece
  (funciona e é testável sem Streamlit).
- **Prova:** AppTest carregando `app.py` e páginas 2–9 sem nenhuma
  exceção, com dataframes/tabelas renderizados (18 dataframes + 1 tabela
  nas clássicas); instalação limpa em venv novo a partir do
  `requirements.txt` reproduz as versões e renderiza as páginas.

### 4.2 Paginação da Coinbase (frente 1)

A API pública devolve no máximo 300 candles por requisição; pedir mais
truncava silenciosamente a janela. A fonte pagina em janelas de até 300
candles, da mais recente para trás, com cache-bust (o CDN serve candles
jovens incompletos com `max-age=300` — lição da Fase 5) e só entrega
candles fechados e assentados (`ts + 60 + 180s <= agora`). Coberto por
`test_paginacao_alem_de_300_assentados`.

### 4.3 Relógio da VM fora do limite (fato, não defeito mascarável)

Na verificação da frente 3 o desvio medido foi ≈ −1,10 s (limite 1,0 s):
o monitor declara `inseguro`, `monitorar` sai com código 2 e `analisar`
(mercado atual real) registra **AGUARDAR** com o alerta
`RELOGIO_FORA_DO_LIMITE`. É o comportamento correto — nenhum contorno foi
aplicado. Num computador com relógio sincronizado (NTP do sistema
operacional), o bloqueio não ocorre; o estimador não calibrado continua,
sozinho, forçando AGUARDAR.

### 4.4 Fixture fora da grade

A simulação ancora a grade no epoch (`ts % 300 == 0` para grade de
5 min). Fixture com `ts` não alinhado ao minuto/grade produz 0 decisões
(verificado: 900 candles desalinhados → 0 decisões; alinhados → 117).
É comportamento causal correto, mas exige fixture com `ts` em segundos
alinhados ao minuto — documentado no relatório final.

### 4.5 Âncora ausente não reprova `verificar`

`verificar` retorna exit 0 com registry íntegro mesmo sem `ancora.json`
(a âncora é relatada como ausente no JSON). A âncora é um reforço
opcional de integridade; a cadeia de hashes é a verificação principal.
Registrado como comportamento conhecido/backlog, não escondido.

## 5. O que ficou desconectado e por quê

| Peça | Estado | Motivo |
|---|---|---|
| `learning/` (aprendizado/seletor spot) | Desconectado do fluxo binário | Foi desenhado para o núcleo spot das Fases 2/3; conectá-lo ao motor binário sem validação contaminaria decisões com aprendizado não auditado para este domínio. O painel clássico continua exibindo seu estado. |
| `data/` (Coinbase spot/Brapi/Yahoo) | Fora do fluxo integrado | O sistema binário precisa de M1 assentado com semântica própria (cache-bust, assentamento); reusar o coletor spot misturaria granularidades e fontes. Brapi/Yahoo seguem no painel clássico. |
| `strategies/` + `indicators/` (spot) | Histórico | Estratégias spot descartadas/sem evidência (decisões registradas); o motor binário tem estratégias próprias em `binary/strategies.py`. |
| `scripts/fase5/` | Somente leitura histórica | Fase 5 encerrada INCONCLUSIVA; seus scripts são evidência congelada, não dependência. Padrões (assentamento, quarentena, âncora) foram reimplementados em `sistema/`. |
| Estimador de probabilidade calibrado | **Ausente** | Não há calibração validada; o estimador nominal (p=0,5, IC [0,1], `n_eff=0`, `calibrated=false`) força AGUARDAR. Calibrar exige validação própria, fora do escopo da Fase 6. |
| Corretora / ordens / dinheiro real | **Inexistente por desenho** | Proibido pelos limites da fase. Não há código de execução; payout é cenário hipotético. |
| Holdout `storage/history_4y/` | Intocado | Nenhuma leitura; o registry recusa diretórios dentro dele. |
| Coleta prospectiva (forward) | Não reiniciada | Era da Fase 5, encerrada; simulação não é prospectivo e não é rotulada como tal. |

## 6. Garantias estruturais

- **Origem sempre rotulada:** cada candle/decisão/simulação carrega
  `origem` (`mercado_atual`, `fixture`, `sintetico`, histórico da
  Fase 5); o painel exibe o rótulo em cada bloco e ausência vira
  "indisponível", nunca número inventado.
- **Registro antes do desfecho:** decisão e desfecho são registros
  separados; o desfecho referencia `decision_id`. Nada é reescrito —
  correção é registro novo (append-only com hash-chain).
- **Estado seguro em falha:** fonte fora, dado atrasado/incompleto/jovem,
  relógio fora do limite ou desconhecido, registry corrompido ⇒
  AGUARDAR registrado com bloqueio, nunca sinal fabricado nem exceção
  silenciosa.
- **Sem segredos:** nenhuma chave é aceita ou necessária; configuração
  só por variáveis `ORION_*` não sensíveis.
