"""Semente da biblioteca de estratégias (Fase 2, §4.4).

Registra as três estratégias existentes com o estado atual,
exatamente como estão nos registros de 06/12/2026 — sem modificar
o código delas:

- ``trend_rsi`` / ``v1.0.0`` -> REPROVADA (EXP-1)
- ``macd`` / ``v1.0.0`` -> EM INVESTIGACAO (EXP-1)
- ``trend_rsi_breakout`` / ``v2.0.0`` -> REPROVADA (EXP-2)

Cada registro é UM ÚNICO ATO atômico (linha da versão + primeiro
evento de estado, ``old_state = None``), coberto por UM ÚNICO
``ApprovalRecord`` de escopo ``nova_versao`` (a aprovação da
semente: Kaua/Atlas, Fase 1 aprovada em 06/12/2026, plano §9.15).

R6 (07/12/2026, missão de conclusão): as evidências das três
aprovações carregam as métricas de backtest (algumas negativas).
Avaliação: NÃO substituir. (1) Os registros já estão persistidos
no banco real e cobertos pela cadeia de hashes e pelos checkpoints
— alterar o texto quebraria a verificação (qualquer mudança num
campo persistido muda o hash recomputado). (2) As métricas são a
evidência que JUSTIFICOU o estado registrado (é por elas que
TrendRSI está REPROVADA e MACD EM INVESTIGACAO); removê-las
apagaria a justificativa. (3) O escopo ``nova_versao`` autoriza
o REGISTRO, não a performance — a métrica é contexto histórico,
não endosso. (4) Este script precisa reproduzir a semente
exatamente (bancos demo devem coincidir com o banco real); mudar
a evidência aqui faria demos novos divergirem do histórico real.
A semântica fica documentada aqui e no relatório final da Fase 2.

M-09 (Wave 4): ``warm_up_lookback`` NÃO é o warm-up do lab — é
o lookback dos indicadores da estratégia (o maior lookback entre
os indicadores que ela usa): trend_rsi 21 = max(EMA 21, RSI 14);
macd 26 = max(12, 26, 9); trend_rsi_breakout 21 = max(EMA 21,
RSI 14, Donchian 20). Os valores conferem com
``indicators.warmup.STRATEGY_MAX_LOOKBACK``. O warm-up do lab é
outra quantidade — ``LabConfig`` (mínimo 200, padrão 250) — e
sempre cobre o lookback: o portão do lab (``learning/lab.py``,
I-70) recusa avaliações com ``warm_up < warm_up_lookback`` da
versão registrada. Os valores da semente NÃO mudam (R6 acima: o
banco real já os tem; mudar faria demos divergirem do histórico).

Uso: ``python scripts/seed_library.py`` (idempotente: versões já
registradas são puladas). O banco vive em
``storage/memory/orion_memory.sqlite`` (fora do git).
"""
import subprocess
import sys
from dataclasses import replace
from datetime import datetime, timezone
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from core.contracts import StrategyVersion  # noqa: E402
from core.governance import authorize  # noqa: E402
from core.library import register_version  # noqa: E402
from core.memory import Memory  # noqa: E402

# Data histórica dos registros (EXP-1 encerrada e EXP-2 descartada
# em 06/12/2026; Fase 1 aprovada no mesmo dia). O `created_at` é
# gerado pela memória no momento do append; o `decided_at` aqui é
# o fato histórico, não o instante da escrita.
SEED_DECIDED_AT = datetime(2026, 12, 6, 20, 0, tzinfo=timezone.utc)

SEED_STRATEGIES = (
    {
        "version": StrategyVersion(
            strategy_name="trend_rsi",
            version="v1.0.0",
            rule_text=("BUY: EMA9 > EMA21 e 30 < RSI14 < 70 e "
                       "volume_ratio >= 0,5; SELL: EMA9 < EMA21; "
                       "NaN -> WAIT"),
            parameters={"ema_fast": 9, "ema_slow": 21, "rsi_period": 14,
                        "rsi_low": 30, "rsi_high": 70,
                        "min_volume_ratio": 0.5},
            required_indicators=("ema9", "ema21", "rsi14", "volume_ratio"),
            signal_fn="strategies.trend_rsi.generate_signals",
            warm_up_lookback=21,
            git_commit="",  # preenchido em seed() com o HEAD atual
            created_at=SEED_DECIDED_AT,
        ),
        "initial_state": "REPROVADA",
        "evidence": ("EXP-1: dev -53,64%, PF 0,79, 379 trades, "
                     "expectância -0,17%, R1 p = 0,5055, bootstrap "
                     "IC 90% [-0,36%, +0,03%]"),
    },
    {
        "version": StrategyVersion(
            strategy_name="macd",
            version="v1.0.0",
            rule_text=("BUY: MACD cruza de baixo para cima do sinal E "
                       "MACD > 0; SELL: MACD cruza de cima para baixo do "
                       "sinal E MACD < 0; cruzamento usa a linha anterior"),
            parameters={"macd_fast": 12, "macd_slow": 26,
                        "macd_signal": 9},
            required_indicators=("macd", "macd_signal"),
            signal_fn="strategies.macd.generate_signals",
            warm_up_lookback=26,
            git_commit="",
            created_at=SEED_DECIDED_AT,
        ),
        "initial_state": "EM INVESTIGACAO",
        "evidence": ("EXP-1: dev +48,27%, PF 1,31, 72 trades, "
                     "expectância +0,73%, R1 p = 0,2517; WF 53 trades, "
                     "PF 1,70, 2/6 janelas; bootstrap [-0,59%, +2,14%] — "
                     "sem vantagem demonstrada"),
    },
    {
        "version": StrategyVersion(
            strategy_name="trend_rsi_breakout",
            version="v2.0.0",
            rule_text=("BUY: EMA9 > EMA21 e 30 < RSI14 < 70 e "
                       "volume_ratio >= 0,5 e close > max(high dos 20 "
                       "períodos anteriores); SELL: EMA9 < EMA21; "
                       "NaN -> WAIT"),
            parameters={"ema_fast": 9, "ema_slow": 21, "rsi_period": 14,
                        "rsi_low": 30, "rsi_high": 70,
                        "min_volume_ratio": 0.5, "donchian_period": 20},
            required_indicators=("ema9", "ema21", "rsi14", "volume_ratio",
                                 "close", "high"),
            signal_fn="strategies.trend_rsi_breakout.generate_signals",
            warm_up_lookback=21,
            git_commit="",
            created_at=SEED_DECIDED_AT,
        ),
        "initial_state": "REPROVADA",
        "evidence": ("EXP-2: 224 trades, -44,31%, PF 0,73, expectância "
                     "-0,23%, R1 p = 0,7433; WF 163 trades, PF 0,82, "
                     "2/6 janelas"),
    },
)


def _git_head() -> str:
    out = subprocess.run(["git", "-C", str(PROJECT_ROOT), "rev-parse",
                          "HEAD"], check=True, capture_output=True,
                         text=True)
    return out.stdout.strip()


def seed(memory: Memory, git_commit: str | None = None) -> list:
    """Registra as 3 estratégias-semente (idempotente).

    Devolve ``(eventos_criados, relatorio_de_integridade)``: a lista
    dos eventos de estado criados (vazia para as versões já
    registradas) e o relatório da verificação rodada ao fim.
    """
    commit = git_commit or _git_head()
    created = []
    for item in SEED_STRATEGIES:
        version = item["version"]
        existing = memory.get_strategy_version(version.strategy_name,
                                               version.version)
        if existing is not None:
            print(f"já registrada: {version.strategy_name} "
                  f"{version.version} — pulando")
            continue
        approval_id = authorize(
            memory, "nova_versao", requested_by="Kaua",
            decided_by="Atlas",
            evidence_refs=("docs/FASE1_DESENHO_TECNICO.md",
                           "docs/PLANO_EXPERIMENTOS.md §9.15",
                           item["evidence"]),
            decided_at=SEED_DECIDED_AT,
            # I2/I3 (07/12/2026): a aprovação da semente vincula-se
            # à ação exata de registro desta versão e à Fase 2.
            action_id=(f"nova_versao:{version.strategy_name}:"
                       f"{version.version}"),
            phase_id="Fase 2")
        # O git_commit é do código no momento do registro.
        version = replace(version, git_commit=commit)
        event = register_version(memory, version, item["initial_state"],
                                 approval_id,
                                 decided_at=SEED_DECIDED_AT)
        print(f"registrada: {version.strategy_name} {version.version} "
              f"-> {event.new_state} (state_id={event.state_id})")
        created.append(event)
    report = memory.verify_integrity()
    print(f"integridade: {report.verdict} "
          f"({report.rows_checked} linhas verificadas)")
    return created, report


def main() -> int:
    db_path = PROJECT_ROOT / "storage" / "memory" / "orion_memory.sqlite"
    memory = Memory(db_path, project_root=PROJECT_ROOT)
    try:
        seed(memory)
    finally:
        memory.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
