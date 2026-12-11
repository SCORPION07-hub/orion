# ORION — Fase 6: relatório técnico final consolidado

**Data:** 11/12/2026 · **Branch:** `fase6-integracao` · **Sem push/merge**
(aguardando autorização do proprietário).

> **Declaração central:** a Fase 6 conclui a **engenharia** — sistema
> integrado, funcional e operável em **simulação**. **Sistema funcional
> não é estratégia lucrativa.** Rentabilidade **não está comprovada**:
> a Fase 5 encerrou administrativamente **INCONCLUSIVA**, nenhuma
> vantagem estatística foi demonstrada e o estimador de probabilidade
> não é calibrado, de modo que o motor responde **AGUARDAR**. Nenhuma
> operação real foi executada, nenhuma ordem foi enviada, nenhuma
> corretora foi acessada e o holdout (`storage/history_4y/`) **não foi
> acessado** (nem listado) em nenhuma frente da Fase 6.

## 1. Veredito da Fase 6

**CONCLUÍDA no escopo de engenharia/simulação**, com os limites honestos
da §11. O fluxo completo fonte → validação → contexto/regime →
estratégias → probabilidade → expectativa → risco → decisão
CALL/PUT/AGUARDAR → registro → monitoramento → painel está integrado e
foi exercitado ponta a ponta com serviço real (Coinbase), fixture e
sintético rotulados; a suíte completa passa (1.306 testes); o defeito do
painel clássico foi corrigido na causa raiz; recuperação, concorrência e
desempenho foram demonstrados/medidos. O que a Fase 6 **não** entrega —
porque não era seu escopo e não há evidência — é vantagem estatística
ou rentabilidade.

## 2. Arquitetura final

Mapa completo, responsabilidades, dependências, interfaces,
incompatibilidades e peças desconectadas: **`docs/FASE6_ARQUITETURA.md`**.
Resumo do fluxo:

```mermaid
flowchart TD
    A[Fonte M1 rotulada<br/>Coinbase assentada / fixture / sintética] --> B[Validação de qualidade]
    B --> C[Monitor de saúde]
    C -->|inseguro| G[AGUARDAR registrado c/ bloqueio]
    C -->|seguro| D[binary.BinaryEngine<br/>contexto, estratégias, probabilidade, EV, risco]
    D --> H{Decisão CALL/PUT/AGUARDAR}
    H --> I[Registry append-only hash-chain]
    G --> I
    I --> J[snapshot_estado somente leitura]
    J --> K[Painel Sistema Integrado]
    L[Simulação causal em grade rotulada] --> I
    M[Fase 5 INCONCLUSIVA - histórico] --> J
```

Módulos integrados: novo pacote `sistema/` (config, fontes, monitor,
pipeline, registro, simulacao, estado, cli — 2.491 linhas) reusando
`binary/` como está (sem alterar estratégias/parâmetros/critérios);
painel com página 9 conectada via `snapshot_estado` +
`dashboard/sistema_view.py`; páginas clássicas somente leitura sobre
`core/`/`learning/`/histórico. `learning/`, `data/` spot,
`strategies/`/`indicators/` spot e `scripts/fase5/` permanecem fora do
fluxo integrado, pelos motivos documentados na arquitetura (§5 dela).

## 3. Arquivos criados/modificados nas 3 frentes

**Frente 1 — núcleo (commit `93802b2`, 14 arquivos, +3.344 linhas):**
`sistema/{__init__,__main__,cli,config,estado,fontes,monitor,pipeline,
registro,simulacao}.py`; testes `tests/test_sistema_{config_fontes,
monitor_pipeline,registro,simulacao_estado_cli}.py` (41 testes).

**Frente 2 — painel (commit `0182ff3`, 6 arquivos, +1.328/−24):**
criados `dashboard/pages/9_Sistema_Integrado.py`,
`dashboard/sistema_view.py`, `tests/test_dashboard_sistema.py`
(10 testes); modificados `dashboard/README.md`, `dashboard/app.py`,
`dashboard/data_access.py`.

**Frente 3 — verificação/documentação (esta entrega):** correção do
defeito pyarrow (`requirements.txt`, `dashboard/README.md` — remoção da
nota de limitação que deixou de existir), `docs/FASE6_ARQUITETURA.md`,
`docs/FASE6_RELATORIO_FINAL.md` (este), `README.md` da raiz (seção
Fase 6). PDF fora do repositório, em
`~/workspace/your_files/orion-fase6-relatorio-final.pdf`.

Commits da branch: `93802b2` (frente 1) → `0182ff3` (frente 2) →
commit(s) da frente 3 (hash no relatório de entrega). Base: `a460894`
(encerramento da Fase 5). Os 4 arquivos untracked pré-existentes
(`dashboard/SPACE_BUILD.md`, `dashboard/space_data.json`,
`docs/AUDITORIA_AMPLIACAO_ORION.md`, `docs/DIAGNOSTICO_FMP_MCP.md`)
foram preservados sem commit.

## 4. Dependências

Pin exato em `requirements.txt` (Python 3.12): `numpy==1.26.4`,
`pandas==2.1.4`, `requests==2.31.0`, `streamlit==1.68.0`,
`plotly==7.2.0`, **`pyarrow==25.0.1`** (novo na frente 3, §8.2). O
pacote `sistema/` usa só stdlib + `binary/`; rede apenas na API pública
da Coinbase (sem chave). Sem Binance/CCXT, sem dependência paga, sem
chaves em código/logs/relatórios.

## 5. Instalação, inicialização e uso

Na raiz do repositório (Linux/macOS; Windows em `dashboard/README.md`):

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/streamlit run dashboard/app.py --server.port 8501 --server.address localhost
# abrir http://localhost:8501  (Ctrl+C para parar)
```

CLI do sistema integrado (saída JSON; AGUARDAR é sucesso, exit 0):

```bash
.venv/bin/python -m sistema status          # snapshot somente leitura
.venv/bin/python -m sistema monitorar       # saúde (exit 2 = inseguro)
.venv/bin/python -m sistema analisar        # mercado atual Coinbase, registra decisão
.venv/bin/python -m sistema analisar --fonte sintetico --seed 42 --n 600
.venv/bin/python -m sistema simular --fonte sintetico --seed 42 --n 1500
.venv/bin/python -m sistema simular --fonte fixture caminho/fixture.csv
.venv/bin/python -m sistema verificar       # integridade do registry
.venv/bin/python -m sistema backup DESTINO  # backup c/ manifesto SHA-256
.venv/bin/python -m sistema restaurar ORIGEM
```

**Painel:** página **Sistema Integrado** — ações de simulação (atualizar
análise, simulação sintética/fixture rotulada, verificar integridade,
backup) e seções visão geral, mercado (candles reais da última decisão),
decisão com probabilidade/IC/`n_eff`/calibração/EV/payout de cenário,
desempenho de simulações rotuladas, operação/monitoramento e Fase 5
histórica encerrada. Cada bloco mostra o rótulo de origem; ausência é
"indisponível". Detalhes em `dashboard/README.md`.

**Como simular:** `simular` roda grade causal (5 min, expiração 15 min)
sobre a fonte escolhida e registra decisão antes do desfecho em
`<data-dir>/simulacao`. Sintético e fixture são **encanamento rotulado,
não evidência de mercado**. Fixture CSV/JSON exige colunas
`ts,open,high,low,close,volume` com `ts` em segundos alinhado ao minuto
(grade ancorada no epoch; desalinhado ⇒ 0 decisões, comportamento
correto verificado).

## 6. Testes — comandos, contagens e evidências

Suíte completa executada na frente 3, no `.venv` já com o pin corrigido:

```bash
.venv/bin/python -m unittest discover -s tests
# Ran 1306 tests in 353.567s — OK (exit 0; tempo de parede 5m56s)
```

1.306 testes = 1.255 pré-existentes + 41 da frente 1 + 10 da frente 2.
**Zero falhas**; nenhuma falha pré-existente a documentar. Cobertura por
tipo: unitários, integração, contratos, persistência/integridade,
recuperação, concorrência, falha de API/dados incompletos (mock/fixture
nos testes), ponta a ponta e cenários de bloqueio (relógio, dado
atrasado/jovem, fonte fora, registry corrompido, diretórios protegidos
recusados). Mock/fixture/sintético vivem nos testes e nas simulações
rotuladas; serviço real foi exercitado separadamente (§7).

Prova do painel (AppTest, frente 3): `dashboard/app.py` e páginas 2–9
carregam com **0 exceções**; páginas clássicas renderizam 18
`st.dataframe` + 1 `st.table`. Smoke HTTP real:
`streamlit run dashboard/app.py` respondeu **HTTP 200 em ~4 s**.

Instalação limpa executada literalmente conforme a documentação, em
venv novo (sem destruir o `.venv` existente): `python3 -m venv` (5,5 s)
+ `pip install -r requirements.txt` (2m04s) ⇒ pyarrow 25.0.1, numpy
1.26.4, pandas 2.1.4, streamlit 1.68.0, plotly 7.2.0, requests 2.31.0;
AppTest das páginas e CLI `verificar` OK nesse ambiente. (A primeira
tentativa falhou por `/tmp` cheio — tmpfs de 512 MB da VM; repetida com
diretório no workspace. Limite do ambiente de verificação, não do
produto.)

## 7. Ponta a ponta executado (frente 3, diretório temporário)

| Comando | Origem | Resultado | Tempo |
|---|---|---|---|
| `status` (vazio) | — | snapshot com "indisponível", aviso de rentabilidade | 0,74 s |
| `monitorar` | sonda real Coinbase | `inseguro`, `RELOGIO_FORA_DO_LIMITE` −1,10 s, exit 2 | 2,27 s |
| `analisar` | **Coinbase real** | **AGUARDAR** registrado, alerta de relógio, p nominal 0,5 IC [0,1] não calibrado | 2,71 s |
| `analisar --fonte sintetico --seed 42 --n 600` | sintético rotulado | AGUARDAR (sem calibração), registrado | 0,43 s |
| `simular --fonte sintetico --seed 42 --n 1500` | sintético rotulado | 237 decisões, 237 AGUARDAR, 0 sinais, EV nulo | 1,71 s |
| `simular --fonte fixture` (900 candles alinhados) | fixture rotulada | 117 decisões, 117 AGUARDAR | ~0,5 s |
| `verificar` | registry temp | cadeia íntegra; âncora ausente relatada (§11) | 0,50 s |
| `backup` → `restaurar` → `verificar` | registry temp | manifesto SHA-256 confere, restaurado íntegro | <1 s cada |
| `status` (após registros) | — | estado `ok`, origem `sintetico:seed=42` exibida | 0,49 s |

Separação de origens mantida em tudo: mercado atual real só no
`analisar` Coinbase e na sonda de relógio; o resto é sintético/fixture
rotulado ou leitura local. Nenhum número de simulação foi apresentado
como mercado, prospectivo ou rentabilidade.

## 8. Problemas corrigidos

### 8.1 Paginação Coinbase (frente 1)
API pública limita 300 candles/requisição; a fonte pagina em janelas de
até 300 com cache-bust e só entrega candles fechados/assentados
(≥180 s após o fechamento). Teste dedicado:
`test_paginacao_alem_de_300_assentados`.

### 8.2 pyarrow × numpy — defeito do painel clássico (frente 3, causa raiz)
`st.dataframe`/`st.table` quebravam com `ImportError`: a resolução solta
instalava pyarrow 26.0.1, que exige NumPy ≥ 2, contra o pin
`numpy==1.26.4` (intocável: testes dourados). Metadado do streamlit
1.68.0: `pyarrow!=25.0.0,<27,>=12.0.0`. Verificação empírica no `.venv`:
26.0.0/26.0.1 falham; **25.0.1** (e 24.0.0/23.0.1/22.0.0/21.0.0) importam
com numpy 1.26.4. Correção: **pin exato `pyarrow==25.0.1`** em
`requirements.txt` + instalação no `.venv`, sem afrouxar o numpy e sem
reescrever páginas. Prova: AppTest páginas clássicas 0 exceções com
tabelas renderizadas + instalação limpa reproduzindo. Detalhes em
`docs/FASE6_ARQUITETURA.md` §4.1.

## 9. Recuperação demonstrada (cópias descartáveis)

- **Cauda parcial** (32 bytes sem newline anexados a cópia do registry):
  `verificar` reprova (exit 1) nomeando a cauda; a retomada
  (`analisar` sintético) põe a cauda em quarentena
  (`registry.jsonl.corrompido-<ts>`), continua a cadeia e `verificar`
  volta a exit 0; `seq` [0,1,2] sem duplicação.
- **Kill −9 no meio de appends** (processo escrevendo em loop, morto após
  1,5 s): 9.120 registros íntegros, cadeia válida, retomada sem
  duplicação nem lacuna (`seq` contínuo). O kill caiu entre appends
  (cada append faz `fsync`); a escrita interrompida em si é o caso da
  cauda parcial acima.
- **Backup adulterado** (1 palavra trocada no `registry.jsonl` do
  backup): `restaurar` recusa, exit 1 — "SHA-256 não confere com o
  manifesto". Nada é restaurado.
- **Duas instâncias concorrentes** escrevendo no mesmo registry
  (60 appends cada): 120 registros, `seq` único e contínuo 0–119,
  `verificar` exit 0 (trava `flock` entre processos).

## 10. Desempenho medido (VM de verificação; sem hardware especial)

| Medição | Valor |
|---|---|
| `analisar` mercado atual (rede Coinbase + sonda de relógio) | 2,71 s |
| `analisar` fixture/sintético (sem rede) | 0,43–0,47 s |
| `simular` sintético N=1.500 candles (237 decisões) | 1,71 s |
| `simular` sintético N=5.000 candles (937 decisões) | 5,05 s |
| `snapshot_estado` (mediana de 5) | 0,057 s |
| `status`/`verificar` CLI (incl. subida do Python) | ~0,5 s |
| Subida do painel até HTTP 200 | ~4 s |
| Memória do processo (monitor) | ~49 MB |
| Suíte completa (1.306 testes) | 353,6 s |

Compatível com um computador pessoal comum: tudo roda em segundos, sem
GPU, sem serviços pagos; o gargalo é rede (Coinbase) e a suíte de
testes, que não faz parte do uso normal.

## 11. Problemas restantes, limitações e backlog não bloqueador

**Fatos declarados (não defeitos mascarados):**
- **Relógio da VM ≈ −1,10 s** (limite 1,0 s): monitor inseguro e
  AGUARDAR em mercado atual é o comportamento correto. No computador do
  proprietário, com relógio sincronizado pelo sistema operacional, esse
  bloqueio não deve ocorrer — e se ocorrer, o sistema avisa em vez de
  contornar.
- **Estimador não calibrado** (p nominal 0,5, IC [0,1], `n_eff=0`):
  sozinho já força AGUARDAR sempre. Sem calibração validada não há
  CALL/PUT — e calibrar exige validação própria (atividade separada,
  não autorizada nesta fase).
- **Rentabilidade não comprovada**; Fase 5 INCONCLUSIVA; payout é
  cenário hipotético; preço é referência da Coinbase, não preço de
  corretora (divergência/latência/liquidação de corretora não medidos —
  e medir exigiria corretora, fora dos limites).

**Backlog não bloqueador:**
- Âncora (`ancora.json`) é opcional: `verificar` aprova registry íntegro
  sem âncora, relatando a ausência. Gerar âncora periodicamente é
  reforço futuro.
- Fixture desalinhada da grade ⇒ 0 decisões sem aviso específico;
  um aviso de alinhamento ajudaria o uso.
- `learning/` e aprendizado contínuo seguem desconectados do fluxo
  binário (decisão documentada, §5 da arquitetura).
- Painel clássico e página do sistema têm fontes distintas (histórico
  spot × sistema integrado) — rotulado, mas a unificação visual é
  trabalho futuro.
- Sem serviço contínuo/daemon: análise é sob demanda (CLI/botão);
  monitoramento contínuo exigiria desenho e autorização próprios.

## 12. Critérios de aceitação — um a um

Os 12 itens abaixo enumeram o escopo da ordem oficial da Fase 6
(integração, painel real, monitoramento, memória, simulação, testes,
relatório e limites). Evidência ou limite honesto em cada um:

1. **Arquitetura real levantada** — ✅ `docs/FASE6_ARQUITETURA.md` com
   mapa, responsabilidades, dependências, interfaces e desconexões.
2. **Fluxo completo integrado** (fonte→validação→contexto/regime→
   estratégias→probabilidade→expectativa→risco→decisão→registro→
   monitoramento→painel) — ✅ pacote `sistema/` + `binary/` reusado;
   e2e real executado (§7).
3. **Painel real conectado, sem protótipo nem números inventados** —
   ✅ página 9 sobre `snapshot_estado`; ausência = "indisponível";
   AppTest 0 exceções; smoke HTTP 200.
4. **Distinção histórico × simulação × mercado atual × prospectivo** —
   ✅ origem rotulada em cada registro/bloco; prospectivo não existe
   (Fase 5 encerrada) e nada de simulação é rotulado como prospectivo.
5. **Monitoramento com estado seguro em falha** — ✅ relógio/dado/fonte/
   registry inseguros forçam AGUARDAR registrado; demonstrado com
   relógio real fora do limite (§7) e cenários de bloqueio nos testes.
6. **Memória íntegra append-only** — ✅ hash-chain, trava entre
   processos, `fsync`, quarentena, backup/manifesto/âncora; recuperação
   e concorrência demonstradas (§9).
7. **Simulação reproduzível e rotulada** (sintético/fixture/real
   separados) — ✅ grade causal determinística, `input_hash`, seed;
   sintético/fixture executados (§7); mercado atual só via `analisar`.
8. **Bateria completa de testes** — ✅ 1.306 testes, OK, 353,6 s (§6),
   incluindo integração, contratos, persistência, recuperação,
   concorrência, falha de API, dados incompletos e bloqueios.
9. **Ponta a ponta executado** — ✅ CLI completa em diretório temporário
   + Coinbase real + painel (§§6–7), com comandos e saídas registrados.
10. **Inicialização conforme documentação** — ✅ venv limpo +
    `requirements.txt` + painel + CLI executados literalmente (§6);
    defeito pyarrow corrigido na causa raiz (§8.2).
11. **Relatório técnico consolidado com evidências reproduzíveis** —
    ✅ este relatório + arquitetura + PDF integral.
12. **Limites respeitados** — ✅ somente simulação; sem dinheiro
    real/ordens/corretora; holdout intocado (nem listado); Fase 5 só
    leitura; estratégias/parâmetros/critérios históricos inalterados;
    sem chaves; branch própria sem push/merge; nenhuma Fase 7 criada.

## 13. Declarações finais

- Nenhuma operação real, ordem ou acesso a corretora ocorreu.
- O holdout `storage/history_4y/` não foi acessado em nenhuma frente.
- A Fase 5 permanece encerrada INCONCLUSIVA, somente leitura histórica;
  sua coleta prospectiva não foi reiniciada e simulação não virou
  prospectivo.
- Rentabilidade e vantagem estatística **não** estão comprovadas; este
  relatório não promete acerto nem lucro. Validação de rentabilidade é
  atividade separada, que exigiria desenho e autorização próprios.
- Próximo passo: revisão do proprietário/Atlas sobre a branch
  `fase6-integracao`; push/merge/publicação somente com autorização
  expressa.
