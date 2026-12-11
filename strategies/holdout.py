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

H1 (P-38, 10/12/2026): `split_development` é o cálculo da divisão —
chamado por `core.governance.open_holdout` (o ato de abertura) e por
testes. Código de produção NÃO o chama direto sobre o DataFrame
inteiro: recebe o segmento da sessão
(`dev_segment_from_session(df, session)`). A leitura das séries de
4 anos passa por `data.history.load_history(period="4y", session=...)`,
que recusa sem sessão.

Wave 2b (W2-F): a sessão nasce NÃO VINCULADA em
`core.governance.mint_holdout_session` (autorização + identidade da
série, sem DataFrame) e é vinculada aqui, em `bind_session`, depois
do carregamento guardado: o vínculo valida a série carregada contra
a sessão (símbolo/timeframe/fonte + cobertura) e recusa divergência.
Os parâmetros da divisão (warm_up/dev_months/holdout_months) são os
declarados NA MINTAGEM, guardados na sessão — nunca valores
escolhidos na hora da carga.
"""


def bind_session(df, session, manifest=None):
    """Vincula uma sessão não vinculada à série carregada.

    Valida, nesta ordem (falha fechada — qualquer divergência levanta
    ``ValueError`` antes de devolver qualquer índice):
    1. ``session`` é uma ``HoldoutSession`` não vinculada (índices
       ``None``); sessão já vinculada ou parcialmente vinculada é
       recusada — um vínculo nunca é refeito nem completado por fora.
    2. Manifesto (quando fornecido): símbolo, timeframe e fonte
       casam com a sessão (fonte comparada sem diferenciar maiúsc./
       minúsc.); ``rows`` do manifesto, quando presente, é igual ao
       nº de linhas carregado. Fonte não declarada na sessão
       (``None``, sessões antigas) pula o cheque de fonte.
    3. A série suporta a divisão declarada na mintagem
       (``split_development`` com os parâmetros da sessão); série
       curta demais é recusada.

    Devolve uma NOVA sessão (a original, frozen, não muda) com
    ``dev_start_idx``/``dev_end_idx``/``n_rows`` preenchidos. O
    vínculo NÃO consome nada — o consumo aconteceu na mintagem.
    """
    from core.governance import HoldoutSession, session_is_bound

    if not isinstance(session, HoldoutSession):
        raise ValueError(
            "vínculo recusado: esperado HoldoutSession de "
            "core.governance.mint_holdout_session (W2-F)")
    if session_is_bound(session):
        raise ValueError(
            "vínculo recusado: sessão já vinculada — um vínculo "
            "nunca é refeito (a sessão vale para a série com que "
            "foi vinculada)")
    idx = (session.dev_start_idx, session.dev_end_idx, session.n_rows)
    if not all(v is None for v in idx):
        raise ValueError(
            "vínculo recusado: sessão parcialmente vinculada "
            "(só alguns índices preenchidos) — estado inválido")
    if manifest:
        simbolo = str(manifest.get("symbol", "")).upper()
        if simbolo and simbolo != str(session.symbol).upper():
            raise ValueError(
                "série carregada diverge da sessão: manifesto declara "
                f"símbolo {simbolo!r}, sessão declara "
                f"{str(session.symbol).upper()!r}")
        timeframe = manifest.get("timeframe")
        if timeframe is not None \
                and str(timeframe) != str(session.timeframe):
            raise ValueError(
                "série carregada diverge da sessão: manifesto declara "
                f"timeframe {timeframe!r}, sessão declara "
                f"{str(session.timeframe)!r}")
        if session.source is not None:
            fonte = manifest.get("source")
            if fonte is not None \
                    and str(fonte).strip().lower() != session.source:
                raise ValueError(
                    "série carregada diverge da sessão: manifesto "
                    f"declara fonte {str(fonte)!r}, sessão declara "
                    f"{session.source!r}")
        linhas = manifest.get("rows")
        if linhas is not None and int(linhas) != len(df):
            raise ValueError(
                "série carregada diverge da sessão: manifesto declara "
                f"{int(linhas)} linhas, carregadas {len(df)}")
    dev_start_idx, dev_end_idx = split_development(
        df, warm_up=session.warm_up, dev_months=session.dev_months,
        holdout_months=session.holdout_months)
    import dataclasses
    return dataclasses.replace(
        session,
        dev_start_idx=int(dev_start_idx),
        dev_end_idx=int(dev_end_idx),
        n_rows=len(df),
    )


def dev_segment_from_session(df, session, warm_up=250):
    """Segmento de desenvolvimento delimitado por uma HoldoutSession.

    Caminho guardado (H1/P-38): o chamador NÃO divide a série por
    conta própria — usa os índices da sessão emitida por
    ``open_holdout``. Devolve ``df[dev_start_idx:dev_end_idx]`` com
    ``warm_up`` linhas de aquecimento antes (via ``prepare_segment``).
    A sessão é validada estruturalmente (precisa trazer os índices);
    a validação da aprovação vive em ``open_holdout``.

    Wave 2b (W2-F): sessão NÃO VINCULADA é recusada — sem índices
    não há segmento a delimitar; primeiro ``bind_session``.
    """
    try:
        start = int(session.dev_start_idx)
        end = int(session.dev_end_idx)
    except (AttributeError, TypeError):
        raise ValueError(
            "sessão do holdout inválida: sem dev_start_idx/dev_end_idx "
            "— o segmento só vem de uma HoldoutSession vinculada "
            "(open_holdout ou mint_holdout_session + bind_session; "
            "sessão não vinculada não delimita nada, W2-F)")
    return prepare_segment(df, start, end, warm_up)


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
