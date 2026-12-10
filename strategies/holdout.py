"""Holdout limpo com aquecimento (EXP-1, plano §2.1).

O holdout é o trecho final do histórico reservado para validação —
nunca usado no desenvolvimento. O teste recebe o histórico anterior
como aquecimento: os indicadores do holdout são calculados sobre
[início do holdout − warm-up, fim], mas os candles de aquecimento
nunca são avaliados (nenhum trade, retorno ou métrica conta eles).

O mesmo vale para o desenvolvimento (seus indicadores usam o
histórico anterior a ele, quando existir) e para cada janela de
walk-forward (ver `walk_forward_lab`).

Verificação (plano §2.1): alterar um dado do treino fora da janela
de aquecimento não muda nenhum resultado do teste — o holdout só
enxerga os últimos `warm_up` candles antes dele.
"""


def prepare_segment(df, start, end, warm_up):
    """Segmento [start, end) com `warm_up` linhas de aquecimento antes.

    Devolve df[start − warm_up : end]. Exige histórico anterior
    suficiente (start >= warm_up) — sem ele, não há aquecimento.
    """
    if df is None or len(df) == 0:
        raise ValueError("DataFrame vazio para preparar o segmento")
    if warm_up is None:
        warm_up = 0
    warm_up = int(warm_up)
    if warm_up < 0:
        raise ValueError("warm_up não pode ser negativo")
    if start < warm_up:
        raise ValueError(
            f"Sem histórico anterior suficiente para o aquecimento: "
            f"start ({start}) < warm_up ({warm_up})")
    if end <= start:
        raise ValueError("end deve ser maior que start")
    if end > len(df):
        raise ValueError("end além do fim da série")
    return df.iloc[start - warm_up:end].copy()


def holdout_split(df, warm_up, holdout_frac=0.4):
    """Divide a série em desenvolvimento e holdout (com aquecimento).

    cut = int(len(df) * (1 − holdout_frac)). Desenvolvimento =
    df[:cut] (OHLC bruto). Holdout = df[cut − warm_up:] — os
    `warm_up` candles antes do corte são o aquecimento do holdout,
    nunca avaliados. Devolve (dev, holdout, cut).
    """
    if df is None or len(df) == 0:
        raise ValueError("DataFrame vazio para dividir o holdout")
    if not 0 < holdout_frac < 1:
        raise ValueError("holdout_frac deve estar entre 0 e 1")
    warm_up = int(warm_up)
    if warm_up < 0:
        raise ValueError("warm_up não pode ser negativo")
    cut = int(len(df) * (1 - holdout_frac))
    if cut <= warm_up:
        raise ValueError(
            f"Desenvolvimento curto demais para o aquecimento: "
            f"cut ({cut}) <= warm_up ({warm_up})")
    if len(df) - cut < 1:
        raise ValueError("Holdout sem linhas avaliadas")
    dev = df.iloc[:cut].copy()
    holdout = df.iloc[cut - warm_up:].copy()
    return dev, holdout, cut


def split_development(df, warm_up=250, dev_months=24, holdout_months=12):
    """Divide o histórico em desenvolvimento e holdout por calendário.

    Correção do Atlas (06/12/2026): a divisão do experimento de
    4 anos é 24 meses de desenvolvimento e 12 meses de holdout,
    com `warm_up` candles de aquecimento — não 60/40 das linhas
    avaliadas. O holdout são os últimos `holdout_months` do
    histórico; o desenvolvimento, os `dev_months` anteriores a
    ele; o aquecimento são os `warm_up` candles antes do
    desenvolvimento. Devolve (dev_start_idx, dev_end_idx) — o
    desenvolvimento é df[dev_start_idx:dev_end_idx] e o holdout é
    df[dev_end_idx:]. O chamador deve truncar a série em
    dev_end_idx para nunca tocar no holdout.
    """
    import pandas as pd

    if df is None or len(df) == 0:
        raise ValueError("DataFrame vazio para dividir o desenvolvimento")
    warm_up = int(warm_up)
    if warm_up < 0:
        raise ValueError("warm_up não pode ser negativo")
    if dev_months < 1 or holdout_months < 1:
        raise ValueError("dev_months e holdout_months devem ser ao menos 1")
    ts = pd.to_datetime(df["timestamp"], utc=True)
    last = ts.iloc[-1]
    holdout_start = last - pd.DateOffset(months=int(holdout_months))
    dev_start = holdout_start - pd.DateOffset(months=int(dev_months))
    dev_end_idx = int(ts.searchsorted(holdout_start))
    dev_start_idx = int(ts.searchsorted(dev_start))
    if dev_start_idx < warm_up:
        raise ValueError(
            f"Sem histórico anterior suficiente para o aquecimento: "
            f"dev_start_idx ({dev_start_idx}) < warm_up ({warm_up})")
    if dev_end_idx <= dev_start_idx:
        raise ValueError("Desenvolvimento sem linhas avaliadas")
    if dev_end_idx >= len(df):
        raise ValueError("Holdout sem linhas (série curta demais)")
    return dev_start_idx, dev_end_idx
