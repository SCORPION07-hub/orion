"""Backtesting do ORION (Etapa 4, revisão aprovada em 06/12/2026).

Simulação long-only, sem alavancagem, sem short, sem execução real.
Uma única simulação gera trades e equity juntos (antes eram duas).
- Sinal na linha i é executado no close da linha i+1 (sem lookahead).
- BUY só se estiver fora do mercado; SELL só se estiver comprado.
- Ao fim, liquida a posição no último close.
- Warm-up (correção da EXP-0; D-X20, I-70): as primeiras `warm_up`
  linhas são usadas só para calcular os indicadores — nunca são
  pontuadas (nenhum trade, nenhuma métrica, B&H a partir do close
  de `warm_up`). O warm-up é EXPLÍCITO em toda chamada (None =
  ValueError); warm_up=0 só com decisão explícita do chamador.
- O resultado apresenta separadamente o capital final a mercado
  (`final_capital_mark_to_market` = último ponto da equity) e o
  capital após liquidação (`final_capital`), com o custo de saída
  (`liquidation_cost` = MTM − liquidação).
- Métricas: retorno total, nº de trades, taxa de acerto, drawdown máximo,
  capital final e retorno de buy-and-hold para comparação.
- Taxa de acerto é None quando não há trades (0,0% seria enganoso).
- Validação: close sem NaN e > 0, timestamps ordenados e únicos,
  sinais só BUY/SELL/WAIT, um único símbolo e uma única fonte
  (quando essas colunas existem), capital inicial > 0. Volume
  negativo é recusado; volume zero ou ausente põe a linha em
  quarentena (Q1/I-20, P-39): nenhum sinal gerado nela executa e
  nenhuma execução acontece nela — o preço não tem descoberta —, a
  equity carrega o valor anterior em vez de marcar a preço sem
  descoberta, a liquidação usa o último close válido, e o resultado
  registra a quarentena (`quarantine`, com timestamps).
- O resultado pode carregar o eco do manifesto dos dados
  (`data_manifest`: fonte, símbolo, timeframe, proventos, linhas e
  `manifest_sha256`) — T1/I-21: sem ele é impossível reconstruir
  exatamente quais dados geraram a avaliação.
- Custos parametrizáveis (D-X20, M-06/I-70): `fee_pct` é a taxa por
  lado (ex.: 0,001 = 0,1% na entrada e na saída) e `slippage_bps`
  é o deslizamento em pontos-base por execução (compra executa
  pior, venda executa pior). Os três parâmetros (`fee_pct`,
  `slippage_bps`, `warm_up`) são EXPLÍCITOS — None levanta
  ValueError; não há default silencioso de custo zero nem
  warm_up=0. O resultado traz retorno líquido (`total_return`) e
  bruto (`total_return_gross`), além do total de taxas
  (`total_fees`). A equity é líquida; o buy-and-hold continua
  bruto, como referência sem custos.
- Validação fora da amostra: divisão cronológica 70/30 (in-sample /
  out-of-sample), sem embaralhar. Cada parte começa zerada e precisa
  ter ao menos 5 linhas.
"""
import pandas as pd

from data.history import manifest_fingerprint

from .base import Signal
from .metrics import max_drawdown as _max_drawdown

_ALLOWED_SIGNALS = {Signal.BUY.value, Signal.SELL.value, Signal.WAIT.value}
_MIN_ROWS_PER_PART = 5


def _normalize_signals(raw):
    """Converte membros Signal ou strings para 'BUY'/'SELL'/'WAIT'.

    Rejeita qualquer outro valor.
    """
    out = []
    for sig in raw:
        value = sig.value if isinstance(sig, Signal) else str(sig)
        if value not in _ALLOWED_SIGNALS:
            raise ValueError(f"Sinal inválido para backtest: {sig!r}")
        out.append(value)
    return out


def _require_explicit_costs_and_warmup(fee_pct, slippage_bps, warm_up):
    """D-X20 (M-06/I-70): custos e warm-up EXPLÍCITOS, sem default
    silencioso. Ausência falha fechado — custo zero e warm_up=0
    implícitos eram a armadilha: quem chama o backtest direto tem
    de declarar o que está assumindo (o valor pode ser 0, desde
    que EXPLÍCITO e registrado no resultado).
    """
    if fee_pct is None:
        raise ValueError(
            "fee_pct explícito exigido (D-X20): o backtest não assume "
            "custo zero — passe fee_pct (ex.: 0.001 = 0,1%/lado)")
    if slippage_bps is None:
        raise ValueError(
            "slippage_bps explícito exigido (D-X20): o backtest não "
            "assume slippage zero — passe slippage_bps (ex.: 5)")
    if warm_up is None:
        raise ValueError(
            "warm_up explícito exigido (D-X20): o backtest não assume "
            "warm_up=0 — passe warm_up (ex.: 250 no modo lab, 0 só "
            "com decisão explícita)")


# Continuidade temporal (I-31, Wave 4).
_TIMEFRAME_SECONDS = {"1h": 3600, "1d": 86400}
# Universo B3/FIIs do ORION (mesmo de reevaluate.py/ASSETS): o
# mercado é de pregões, não contínuo — feriados e fins de semana
# são calendário, não dado faltante.
_B3_SYMBOLS = {"PETR4", "VALE3", "HGLG11", "MXRF11"}
# B3 1d: o maior feriado observado na série 2y é 5 dias (Carnaval
# 2025: sex 28/02 → qua 05/03); 7 dias é o teto com margem — uma
# ausência maior que uma semana é perda de dado, não feriado.
_B3_1D_MAX_INTERVAL_SECONDS = 7 * 86400


def _continuity_report(df, timestamps, data_manifest=None):
    """Verificação de continuidade temporal e candles (I-31).

    Devolve ``{"gated", "threshold_seconds", "median_interval_seconds",
    "max_interval_seconds", "n_gaps", "missing_periods", "gaps"}``.
    ``gaps`` lista ``{"start", "end", "missing"}`` (no máximo 10).
    ``gated`` é True só com manifesto (frequência declarada): sem
    ele não há frequência a exigir — a verificação é registrada,
    não veta. Com manifesto: cripto veta intervalos > 1,5× a
    granularidade; B3 1d veta intervalos > 7 dias. Candles
    incompletos (OHLC inconsistente) são recusados em ``_validate``.
    """
    diffs = [(b - a).total_seconds()
             for a, b in zip(timestamps, timestamps[1:])]
    positive = sorted(d for d in diffs if d > 0)
    if positive:
        median = positive[len(positive) // 2] \
            if len(positive) % 2 == 1 else (
                positive[len(positive) // 2 - 1]
                + positive[len(positive) // 2]) / 2
    else:
        median = 0.0
    manifest = data_manifest or {}
    granularity = manifest.get("granularity_seconds")
    if granularity is None and manifest.get("timeframe") in _TIMEFRAME_SECONDS:
        granularity = _TIMEFRAME_SECONDS[manifest["timeframe"]]
    if granularity is None:
        granularity = median if median > 0 else None
    symbol = str(manifest.get("symbol") or "").upper()
    is_b3_daily = (symbol in _B3_SYMBOLS
                   and granularity is not None and granularity >= 86400)
    if manifest:
        if is_b3_daily:
            threshold = float(_B3_1D_MAX_INTERVAL_SECONDS)
        elif granularity:
            threshold = 1.5 * float(granularity)
        else:
            threshold = 1.5 * median if median > 0 else None
    else:
        threshold = 1.5 * median if median > 0 else None
    gaps = []
    missing = 0
    if threshold is not None:
        for a, b, diff in zip(timestamps, timestamps[1:], diffs):
            if diff > threshold:
                if is_b3_daily:
                    n_missing = len(pd.bdate_range(
                        a + pd.Timedelta(days=1),
                        b - pd.Timedelta(days=1)))
                elif granularity:
                    n_missing = max(
                        0, round(diff / float(granularity)) - 1)
                else:
                    n_missing = 1
                gaps.append({
                    "start": pd.to_datetime(a, utc=True).isoformat(),
                    "end": pd.to_datetime(b, utc=True).isoformat(),
                    "missing": int(n_missing),
                })
                missing += int(n_missing)
    return {
        "gated": bool(manifest),
        "threshold_seconds": threshold,
        "median_interval_seconds": float(median),
        "max_interval_seconds": float(max(diffs)) if diffs else 0.0,
        "n_gaps": len(gaps),
        "missing_periods": missing,
        "gaps": gaps[:10],
    }


def _validate_costs(fee_pct, slippage_bps):
    """Valida os custos: taxa por lado e slippage em pontos-base."""
    try:
        fee = float(fee_pct)
        slip_bps = float(slippage_bps)
    except (TypeError, ValueError):
        raise ValueError("fee_pct e slippage_bps devem ser números") from None
    if not 0 <= fee < 1:
        raise ValueError("fee_pct deve estar entre 0 e 1 (ex.: 0,001 = 0,1%)")
    if not 0 <= slip_bps < 10000:
        raise ValueError("slippage_bps deve estar entre 0 e 10000")
    return fee, slip_bps / 10000.0


def _validate_warm_up(warm_up, n_rows, min_warm_up=None):
    """Valida o warm-up: inteiro >= 0 e menor que o nº de linhas.

    min_warm_up (modo lab, autorizado pelo Atlas após a auditoria
    do Loide): quando informado, warm_up abaixo dele é erro
    explícito — o modo lab exige aquecimento suficiente (mínimo
    LAB_MIN_WARM_UP = 200). Padrão None: sem mínimo (modo legacy,
    warm_up=0 preservado).
    """
    if warm_up is None:
        warm_up = 0
    try:
        warm_up = int(warm_up)
    except (TypeError, ValueError):
        raise ValueError("warm_up deve ser um inteiro") from None
    if warm_up < 0:
        raise ValueError("warm_up não pode ser negativo")
    if warm_up >= n_rows:
        raise ValueError(
            f"warm_up ({warm_up}) deve ser menor que o nº de linhas ({n_rows})")
    if min_warm_up is not None:
        try:
            min_warm_up = int(min_warm_up)
        except (TypeError, ValueError):
            raise ValueError("min_warm_up deve ser um inteiro") from None
        if warm_up < min_warm_up:
            raise ValueError(
                f"warm_up ({warm_up}) abaixo do mínimo do modo lab "
                f"({min_warm_up}) — indicadores sem aquecimento suficiente")
    return warm_up


# Mínimo de warm-up exigido no modo lab (autorização do Atlas).
LAB_MIN_WARM_UP = 200


def _validate(df, initial_capital):
    """Valida o DataFrame e o capital antes de simular."""
    if df is None or len(df) == 0:
        raise ValueError("DataFrame vazio para backtest")
    for col in ("close", "signal", "timestamp"):
        if col not in df.columns:
            raise ValueError(f"Backtest exige coluna '{col}'")
    if initial_capital is None or float(initial_capital) <= 0:
        raise ValueError("Capital inicial deve ser maior que zero")

    closes = pd.to_numeric(df["close"], errors="coerce")
    if closes.isna().any():
        raise ValueError("Coluna 'close' com NaN ou valor não numérico")
    if (closes <= 0).any():
        raise ValueError("Coluna 'close' com preço zero ou negativo")

    timestamps = pd.to_datetime(df["timestamp"], errors="coerce", utc=True)
    if timestamps.isna().any():
        raise ValueError("Coluna 'timestamp' com valor inválido")
    if not timestamps.is_monotonic_increasing:
        raise ValueError("Timestamps fora de ordem para backtest")
    if timestamps.duplicated().any():
        raise ValueError("Timestamps duplicados para backtest")

    if "symbol" in df.columns and df["symbol"].nunique() > 1:
        raise ValueError("Backtest com símbolos misturados")
    if "source" in df.columns and df["source"].nunique() > 1:
        raise ValueError("Backtest com fontes misturadas")
    if "volume" in df.columns:
        volumes = pd.to_numeric(df["volume"], errors="coerce")
        if (volumes < 0).any():
            raise ValueError("Coluna 'volume' com valor negativo")
    # I-31: candles incompletos — OHLC inconsistente é dado quebrado,
    # não série avaliável. Só vale quando as colunas existem.
    if all(c in df.columns for c in ("open", "high", "low")):
        ohlc = df[["open", "high", "low"]].apply(
            pd.to_numeric, errors="coerce")
        if ohlc.isna().any().any():
            raise ValueError(
                "Candle incompleto: NaN em open/high/low")
        if (ohlc["high"] < ohlc["low"]).any():
            raise ValueError(
                "Candle incompleto: high menor que low")
        if (ohlc["high"] < pd.concat(
                [ohlc["open"], closes], axis=1).max(axis=1)).any():
            raise ValueError(
                "Candle incompleto: high menor que open/close")
        if (ohlc["low"] > pd.concat(
                [ohlc["open"], closes], axis=1).min(axis=1)).any():
            raise ValueError(
                "Candle incompleto: low maior que open/close")
    return closes.tolist(), _normalize_signals(df["signal"].tolist()), timestamps.tolist()


def _quarantine(df):
    """Linhas sem volume válido (zero ou ausente): sem descoberta de
    preço (Q1/I-20, P-39). Devolve (máscara, n_zero, n_missing,
    timestamps_iso). Sem coluna 'volume', nada é posto em quarentena
    (comportamento antigo, preservado).
    """
    if "volume" not in df.columns:
        return [False] * len(df), 0, 0, []
    volumes = pd.to_numeric(df["volume"], errors="coerce")
    zero = volumes == 0
    missing = volumes.isna()
    mask = (zero | missing).tolist()
    rows = [pd.to_datetime(t, utc=True).isoformat()
            for t, q in zip(df["timestamp"], mask) if q]
    return mask, int(zero.sum()), int(missing.sum()), rows


class _Position:
    """Posição aberta de uma simulação (estado interno de ``_run``).

    Extraída de ``_run`` (I-51): abrir com todo o caixa e fechar com
    o trade líquido eram o mesmo código em 3 lugares (BUY, SELL e
    liquidação final) — agora num só, com o comportamento idêntico
    (ver ``tests/test_wave2c_higiene.py::TestBacktestHelpers`` e o
    golden de ``TestGodGoldenEquivalencia``).
    """

    __slots__ = ("shares", "entry_price", "entry_raw_price",
                 "entry_time", "entry_idx", "entry_cash", "entry_fee")

    def __init__(self):
        self.shares = 0.0
        self.entry_price = None
        self.entry_raw_price = None
        self.entry_time = None
        self.entry_idx = None
        self.entry_cash = None
        self.entry_fee = 0.0

    @property
    def is_open(self):
        return self.shares > 0

    def open(self, cash, price, slip, fee, time, idx):
        """Compra com todo o caixa (execução a preço * (1 + slip))."""
        exec_price = price * (1 + slip)
        self.entry_fee = cash * fee
        self.shares = (cash - self.entry_fee) / exec_price
        self.entry_cash = cash
        self.entry_price = exec_price
        self.entry_raw_price = price
        self.entry_time = time
        self.entry_idx = idx

    def close(self, price, slip, fee, time, idx):
        """Vende tudo; devolve (trade, caixa) e zera a posição."""
        exec_price = price * (1 - slip)
        gross = self.shares * exec_price
        exit_fee = gross * fee
        cash = gross - exit_fee
        ret = (cash / self.entry_cash - 1) if self.entry_cash else 0.0
        ret_gross = (price / self.entry_raw_price - 1) \
            if self.entry_raw_price else 0.0
        trade = {
            "entry_time": self.entry_time, "entry_price": self.entry_price,
            "exit_time": time, "exit_price": exec_price,
            "return": ret, "return_gross": ret_gross,
            "fees": self.entry_fee + exit_fee,
            "entry_capital": self.entry_cash, "exit_capital": cash,
            "entry_idx": self.entry_idx, "exit_idx": idx,
        }
        self.__init__()
        return trade, cash


def _summarize(initial_capital, warm_up, cash, trades, equity, closes,
               quarantined, n_zero, n_missing, quarantine_rows,
               data_manifest=None, continuity=None):
    """Resumo de uma simulação (extraído de ``_run``, I-51).

    Puro: capital final (MTM e após liquidação), retornos líquido e
    bruto, taxas, nº de trades, win_rate, drawdown máximo e
    buy-and-hold — mais a quarentena registrada e o eco do manifesto
    (T1/I-21). Nenhum cálculo mudou; só o lugar.
    """
    final_capital = cash
    # Marcação a mercado: último ponto da equity (antes da liquidação).
    # Quando não há posição aberta, é igual ao capital final.
    final_capital_mtm = float(equity[-1]) if equity else float(final_capital)
    liquidation_cost = float(final_capital_mtm - final_capital)
    total_return = (final_capital / initial_capital - 1) if initial_capital else 0.0
    gross_capital = float(initial_capital)
    for t in trades:
        gross_capital *= (1 + t["return_gross"])
    total_return_gross = (gross_capital / initial_capital - 1) \
        if initial_capital else 0.0
    total_fees = sum(t["fees"] for t in trades)
    wins = sum(1 for t in trades if t["return"] > 0)
    win_rate = (wins / len(trades)) if trades else None
    # B&H do primeiro ao último close VÁLIDO a partir do warm-up
    # (linhas em quarentena não têm preço descoberto).
    valid_idx = [k for k in range(len(closes)) if not quarantined[k]]
    bh_start = next((k for k in range(warm_up, len(closes))
                     if not quarantined[k]), None)
    bh_end = valid_idx[-1] if valid_idx else None
    buy_hold = (closes[bh_end] / closes[bh_start] - 1) \
        if bh_start is not None and bh_end is not None \
        and closes[bh_start] else 0.0
    result = {
        "initial_capital": float(initial_capital),
        "final_capital": float(final_capital),
        "final_capital_mark_to_market": final_capital_mtm,
        "liquidation_cost": liquidation_cost,
        "warm_up": warm_up,
        "total_return": float(total_return),
        "total_return_gross": float(total_return_gross),
        "total_fees": float(total_fees),
        "n_trades": len(trades),
        "win_rate": win_rate,
        "max_drawdown": float(_max_drawdown(equity)),
        "buy_and_hold_return": float(buy_hold),
        "trades": trades,
        "equity": equity,
        # I-31 — verificação de continuidade temporal (gaps e
        # candles): registrada em todo resultado; com manifesto,
        # gaps vetam a avaliação (falha fechada em _run).
        "continuity": continuity,
        # Q1/P-39 — quarentena registrada no resultado.
        "quarantine": {
            "n_zero_volume": n_zero,
            "n_missing_volume": n_missing,
            "n_quarantined": n_zero + n_missing,
            "rows": quarantine_rows,
        },
    }
    if data_manifest is not None:
        # T1/I-21 — eco do manifesto: o resultado carrega de quais
        # dados veio, com a impressão canônica para verificação.
        echo = {k: data_manifest[k] for k in (
            "symbol", "source", "timeframe", "proventos", "rows",
            "period_start", "period_end", "collected_at")
            if k in data_manifest}
        echo["manifest_sha256"] = manifest_fingerprint(data_manifest)
        result["data_manifest"] = echo
    return result


def _run(df, initial_capital, fee_pct=None, slippage_bps=None, warm_up=None,
         min_warm_up=None, data_manifest=None):
    """Uma única simulação: executa os sinais e registra trades e equity.

    Custos: a compra executa a preço * (1 + slip) e a venda a
    preço * (1 - slip); a taxa incide sobre o nocional de cada lado.
    O retorno do trade é líquido (após custos); `return_gross` é o
    retorno sem custos, pelos closes brutos.
    Warm-up: as primeiras `warm_up` linhas não são pontuadas — os
    sinais delas não executam, a equity começa na primeira linha
    avaliada e o buy-and-hold vai do close de `warm_up` ao último.
    Quarentena (Q1/P-39): sinais de linhas sem volume válido viram
    WAIT e nenhuma execução acontece numa linha em quarentena; a
    equity dessas linhas carrega o valor anterior.
    D-X20 (M-06/I-70): `fee_pct`, `slippage_bps` e `warm_up` são
    EXPLÍCITOS (None = erro) — sem default silencioso de custo zero
    ou warm_up=0. Continuidade (I-31): com manifesto, gaps vetam a
    avaliação; sem manifesto, a verificação é registrada no
    resultado sem vetar.
    """
    _require_explicit_costs_and_warmup(fee_pct, slippage_bps, warm_up)
    closes, signals, timestamps = _validate(df, initial_capital)
    # I-31: verificação de continuidade ANTES de simular — com
    # manifesto (frequência declarada), gap falha fechado.
    continuity = _continuity_report(df, timestamps, data_manifest)
    if continuity["gated"] and continuity["n_gaps"] > 0:
        first = continuity["gaps"][0]
        raise ValueError(
            "série com gap temporal — avaliação recusada "
            f"(I-31): {continuity['n_gaps']} gap(s), "
            f"{continuity['missing_periods']} período(s) ausente(s); "
            f"primeiro gap {first['start']} -> {first['end']}")
    fee, slip = _validate_costs(fee_pct, slippage_bps)
    warm_up = _validate_warm_up(warm_up, len(df), min_warm_up)
    quarantined, n_zero, n_missing, quarantine_rows = _quarantine(df)
    signals = [Signal.WAIT.value
               if (j >= warm_up and quarantined[j]) else s
               for j, s in enumerate(signals)]
    # M-08 (Wave 4): a liquidação final usa o último close VÁLIDO —
    # abrir posição nele seria liquidá-la no mesmo close (trade de
    # duração zero). Nenhuma abertura acontece na última linha
    # válida; fechar posição antiga nela continua funcionando.
    valid_idx = [k for k in range(len(df)) if not quarantined[k]]
    liq_idx = valid_idx[-1] if valid_idx else len(df) - 1
    cash = float(initial_capital)
    pos = _Position()
    trades = []
    equity = []

    for i in range(len(df)):
        if i > 0 and i > warm_up and not quarantined[i]:
            sig = signals[i - 1]
            price = closes[i]
            time = timestamps[i]
            if (sig == Signal.BUY.value and not pos.is_open
                    and cash > 0 and price > 0 and i < liq_idx):
                pos.open(cash, price, slip, fee, time, i)
                cash = 0.0
            elif (sig == Signal.SELL.value and pos.is_open
                    and price > 0):
                trade, cash = pos.close(price, slip, fee, time, i)
                trades.append(trade)
        if i >= warm_up:
            if quarantined[i]:
                # Sem descoberta de preço: não marcar a equity ao
                # close da linha em quarentena; carregar o anterior.
                equity.append(equity[-1] if equity else cash)
            else:
                equity.append(cash + pos.shares * closes[i])

    # Liquidação final no último close VÁLIDO (também paga custos).
    # Se a última linha está em quarentena, liquida no último close
    # com descoberta de preço — nunca a preço sem volume.
    if pos.is_open:
        trade, cash = pos.close(closes[liq_idx], slip, fee,
                                timestamps[liq_idx], liq_idx)
        trades.append(trade)

    return _summarize(initial_capital, warm_up, cash, trades, equity,
                      closes, quarantined, n_zero, n_missing,
                      quarantine_rows, data_manifest, continuity)


def run_backtest(df, initial_capital=10000.0, fee_pct=None, slippage_bps=None,
                 warm_up=None, min_warm_up=None, data_manifest=None):
    """Roda o backtest no DataFrame com colunas close/signal/timestamp.

    fee_pct: taxa por lado (0,001 = 0,1%). slippage_bps: deslizamento
    por execução em pontos-base (5 = 0,05%). warm_up: nº de linhas
    iniciais usadas só para os indicadores — nunca pontuadas.
    D-X20 (M-06/I-70): os três são EXPLÍCITOS (None = ValueError) —
    não há mais default silencioso de custo zero nem warm_up=0.
    min_warm_up: mínimo exigido no modo lab (LAB_MIN_WARM_UP = 200);
    None desliga a exigência (modo legacy).
    data_manifest: manifesto dos dados (dict, ex.: o de
    data.history.load_history) — ecoado no resultado com
    `manifest_sha256` (T1/I-21) e usado pela verificação de
    continuidade (I-31). None omite o eco e a verificação só
    registra (não veta).
    """
    return _run(df.reset_index(drop=True), initial_capital, fee_pct,
                slippage_bps, warm_up, min_warm_up, data_manifest)


def evaluate_strategy(df_with_signals, initial_capital=10000.0, split=0.7,
                      fee_pct=None, slippage_bps=None, warm_up=None,
                      min_warm_up=None, data_manifest=None):
    """LEGADO — Full + in-sample (70%) + out-of-sample (30%), cronológico.

    Mantido só para os scripts legados (``scripts/reevaluate.py``,
    ``scripts/risk_demo.py``) e para os testes de regressão. O caminho
    canônico é o modo lab (``learning/lab.py::run_experiment`` +
    ``strategies/walkforward.py::walk_forward_lab``), que recalcula
    os indicadores por janela e exige warm-up mínimo de 200. Não
    usar em código novo; a semântica aqui (treino só como
    aquecimento, ``train=None`` nas janelas) difere da do lab.

    D-X20 (M-06/I-70): `fee_pct`, `slippage_bps` e `warm_up` são
    EXPLÍCITOS (None = ValueError) — sem default silencioso.

    O warm-up é excluído antes do split: o 70/30 é calculado sobre
    as linhas avaliadas (após o warm-up). Cada parte começa zerada e
    precisa ter ao menos 5 linhas. O mínimo de warm-up do modo lab
    vale para a avaliação inteira; as partes internas já são
    avaliadas (warm_up=0 nelas).
    """
    _require_explicit_costs_and_warmup(fee_pct, slippage_bps, warm_up)
    if len(df_with_signals) < 10:
        raise ValueError("Dados insuficientes para avaliação 70/30")
    if not 0 < split < 1:
        raise ValueError("split deve estar entre 0 e 1")
    warm_up = _validate_warm_up(warm_up, len(df_with_signals), min_warm_up)
    n_eval = len(df_with_signals) - warm_up
    cut_eval = int(n_eval * split)
    if cut_eval < _MIN_ROWS_PER_PART or n_eval - cut_eval < _MIN_ROWS_PER_PART:
        raise ValueError(
            f"Split 70/30 deixa parte com menos de {_MIN_ROWS_PER_PART} linhas"
        )
    full = run_backtest(df_with_signals, initial_capital, fee_pct,
                        slippage_bps, warm_up, min_warm_up,
                        data_manifest=data_manifest)
    in_sample = run_backtest(
        df_with_signals.iloc[warm_up:warm_up + cut_eval], initial_capital,
        fee_pct, slippage_bps, 0, data_manifest=data_manifest)
    out_sample = run_backtest(
        df_with_signals.iloc[warm_up + cut_eval:], initial_capital,
        fee_pct, slippage_bps, 0, data_manifest=data_manifest)
    return {"full": full, "in_sample": in_sample, "out_sample": out_sample}
