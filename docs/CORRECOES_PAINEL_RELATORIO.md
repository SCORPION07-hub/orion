# Correções da auditoria de funcionamento do painel — relatório de alterações

Data: 11/12/2026. Branch: `fase6-integracao`. Base: auditoria
`docs/AUDITORIA_FUNCIONAMENTO_PAINEL.md` (HEAD `3edb013`).
Autorização: Kauã/Atlas, desenvolvimento e correção — nenhuma
operação financeira real ativada, nenhuma ordem, nenhuma corretora,
holdout não acessado, coleta da Fase 5 não reiniciada, estratégias,
critérios e resultados históricos intactos.

## O que foi corrigido (causa raiz, sem mascaramento)

1. **Política de dados ausentes e demonstração.** A camada de dados
   (`dashboard/data_access.py`) agora declara a fonte efetiva em
   `get_data_source_status()`: `real`, `ausente` (clone limpo sem
   `storage/` local — esperado, explicado na tela, sem contador
   inventado e sem criar arquivo) ou `demonstracao`. O interruptor
   "Demonstração sintética" na barra lateral (todas as páginas
   clássicas, via `dashboard/common.py`) liga o pacote sintético de
   `dashboard/demo_data.py`: dados fictícios gerados em código,
   gravados em diretório temporário fora de `storage/`, rotulados
   **DEMONSTRAÇÃO SINTÉTICA** em banner, fonte e registros. Nunca
   escreve sobre dados reais nem se apresenta como banco oficial.
   A tela principal não nasce mais vazia e muda.
2. **Páginas clássicas atualizadas ao estado verdadeiro.** Fim dos
   textos de 10/12/2026 como estado atual: motor binário construído
   (Fase 4), Fase 5 encerrada **INCONCLUSIVA**, sistema integrado em
   simulação (Fase 6), rentabilidade não comprovada. Fonte única do
   estado das fases: `get_project_state()`, exibida igual em todas
   as páginas (ponte entre painel clássico e Sistema Integrado).
3. **Contadores derivados ou rotulados.** Seletor derivado das
   recomendações da fonte atual (sem banco: "indisponível neste
   clone", sem subtítulo fixo 7/7); aprendizados contados ao vivo;
   achado B5 (14) e auditoria de consolidação (112 problemas, 52
   decisões) exibidos como **retrato histórico de 10/12/2026** com
   fonte e data; contador de testes medido no código (funções
   `test_*`) com a última execução documentada ao lado — fim do
   "580 testes" fixo.
4. **Estado dos módulos honesto.** `get_module_status()` declara a
   base de cada estado (`basis`: presença de fonte, presença de
   código ou contagem viva). Core/data sem dados locais dizem
   "sem dados locais neste clone", não "parado". Módulos binary e
   sistema integrado incluídos. Risco exibe os dois fatos: proteção
   ativa em simulação (risco obrigatório que bloqueia decisão) e
   nenhuma operação real autorizada — fim do "SEM PROTEÇÃO ATIVA"
   absoluto.
5. **Robustez.** Imports das páginas uniformizados
   (`from dashboard import common, data_access`, raiz do repo em
   `sys.path`); `sistema/config.py` ancora `data_dir` na raiz do
   repositório (padrão e valores relativos), então CLI e painel leem
   o mesmo registry de qualquer diretório de execução.

## Arquivos modificados/criados

- Novos: `dashboard/common.py`, `dashboard/demo_data.py`,
  `tests/test_dashboard_correcoes.py`, este relatório.
- Alterados: `dashboard/data_access.py`, `dashboard/app.py`,
  `dashboard/pages/2_Mercado.py`, `3_Inteligencia_Sinais.py`,
  `4_Estrategias.py`, `5_Aprendizado.py`, `6_Gestao_Risco.py`,
  `7_Auditoria.py`, `8_Sobre.py`, `dashboard/README.md`,
  `README.md`, `sistema/config.py`,
  `tests/test_sistema_config_fontes.py` (expectativa do `data_dir`
  ancorado).
- Preservados sem commit (pré-existentes): `dashboard/SPACE_BUILD.md`,
  `dashboard/space_data.json`, `docs/AUDITORIA_AMPLIACAO_ORION.md`,
  `docs/DIAGNOSTICO_FMP_MCP.md`.

## Testes executados e resultados

- Novos (`tests/test_dashboard_correcoes.py`, 10 testes): clone
  limpo explica ausência sem criar arquivo; demonstração rotulada e
  separada (hash do banco real idêntico antes/depois); seletor e
  contadores derivados; textos obsoletos ausentes; risco com os
  dois fatos; `data_dir` ancorado independente do CWD; páginas
  clássicas via AppTest sem exceção nos cenários ausente,
  demonstração e fonte presente. **10/10 OK.**
- Relacionados: `test_dashboard_sistema` +
  `test_sistema_config_fontes` + novos = **33 testes OK**.
- Suíte completa: primeira execução integral registrou 1.316
  testes com 2 falhas cuja identificação se perdeu (saída truncada
  e reinício de VM); a reexecução completa em três lotes cobrindo
  os mesmos 1.316 testes terminou **toda verde** (352 + 532 + 432).
  As 2 falhas iniciais são tratadas como intermitentes sob carga
  (não reproduzidas), declarado aqui em vez de escondido.
- Clone limpo equivalente ao PC do proprietário (cópia sem
  `storage/` de dados, venv novo, `pip install -r requirements.txt`
  dos pins: streamlit 1.68.0, pandas 2.1.4, numpy 1.26.4,
  pyarrow 25.0.1): fonte declarada `ausente` com explicação,
  seletor "indisponível neste clone", 9/9 páginas sem exceção sem
  dados e com demonstração, nenhum arquivo criado em `storage/`,
  servidor Streamlit respondeu **HTTP 200**, CLI
  `python -m sistema status` funcionou de outro diretório lendo o
  registry ancorado.

## Dados reais

Preservados, sem migração: banco de memória, histórico, registries
e holdout não foram tocados (leitura somente; hash do banco real
conferido no teste de demonstração). Nenhum dado real, chave ou
registry sobe no push; o pacote de demonstração é código gerador
sintético rotulado.

## Problemas ainda existentes / limites

- Sem cópia manual de `storage/`, o clone do proprietário continua
  sem os contadores reais das páginas clássicas — agora explicado
  na tela, com demonstração rotulada; é decisão de segurança, não
  defeito.
- Relógio da máquina de desenvolvimento fora do limite de 1 s segue
  bloqueando decisões de simulação até ser disciplinado (fato
  declarado, sem contorno).
- Estimador de probabilidade não calibrado; rentabilidade não
  comprovada; nenhuma estratégia aprovada. Correção de painel não
  muda o veredito científico.
- A prova binária `docs/memory_checkpoints.json.ots` não sobe pelo
  conector de snapshot (só UTF-8), como no push anterior; continua
  preservada localmente.

## Como atualizar no PC do proprietário

```powershell
cd C:\Users\victo\orion
git pull
.venv\Scripts\streamlit run dashboard/app.py --server.port 8501 --server.address localhost
```

Diferença visível: a Visão Geral abre explicando a ausência dos
dados locais, com o interruptor de demonstração sintética na barra
lateral; textos das Fases 4–6 atuais em todas as páginas; seletor e
módulos com estado honesto; página Sistema Integrado inalterada no
funcionamento.
