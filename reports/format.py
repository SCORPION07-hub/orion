"""Formatação compartilhada de relatórios (Wave 2c, I-06/DUP).

Antes, ``_fmt``/``verdict``/``_jsonable`` existiam copiados e
byte-idênticos em ``scripts/reevaluate.py``, ``scripts/reevaluate_lab.py``
e ``scripts/run_exp2.py``; ``scripts/walkforward_report.py`` tinha uma
variante de ``_fmt`` sem o ramo ``inf`` — que dá o mesmo resultado,
porque ``f"{float('inf'):.4f}" == "inf"`` (ver
``tests/test_wave2c_higiene.py``, que prova a equivalência nas três
cópias legadas e no canônico).

Canônico aqui; os scripts permitidos importam daqui. Os dois scripts
proibidos (``reevaluate_lab.py``, ``run_exp2.py``) mantêm a cópia
local até a migração do outro especialista — a equivalência continua
provada pelo mesmo teste.
"""
import math


def fmt_number(x, digits=4):
    """Número formatado: None -> "None", inf -> "inf", senão f-string."""
    if x is None:
        return "None"
    if isinstance(x, float) and math.isinf(x):
        return "inf"
    return f"{x:.{digits}f}"


def verdict_walkforward(summary):
    """Veredito sobre o walk-forward (amostra do teste).

    - 0 trades no teste -> DESCARTAR
    - < 20 trades -> SEM EVIDÊNCIA (amostra pequena, PF alto não prova nada)
    - >= 20 trades, PF > 1,2, retorno médio > 0 e maioria das janelas
      lucrativas -> EVIDÊNCIA DE VANTAGEM
    - >= 20 trades, PF < 1 e retorno médio < 0 -> DESCARTAR
    - demais casos -> INVESTIGAR
    """
    n = summary["test_total_trades"]
    if n == 0:
        return "DESCARTAR — 0 trades no teste"
    if n < 20:
        return "SEM EVIDÊNCIA — amostra pequena (< 20 trades)"
    pf = summary["test_pooled_profit_factor"]
    mean_ret = summary["test_mean_return"]
    prof = summary["test_profitable_windows"]
    n_windows = summary["n_windows"]
    if pf is not None and pf > 1.2 and mean_ret > 0 and prof * 2 > n_windows:
        return "EVIDÊNCIA DE VANTAGEM"
    if pf is not None and pf < 1.0 and mean_ret < 0:
        return "DESCARTAR — PF < 1 e retorno médio negativo"
    return "INVESTIGAR — resultado misto ou inconsistente"


def jsonable(obj):
    """Torna um objeto serializável em JSON (inf -> "inf", resto -> None)."""
    if isinstance(obj, float) and (math.isinf(obj) or math.isnan(obj)):
        return "inf" if math.isinf(obj) and obj > 0 else None
    if isinstance(obj, tuple):
        return [jsonable(v) for v in obj]
    if isinstance(obj, dict):
        return {k: jsonable(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [jsonable(v) for v in obj]
    if hasattr(obj, "isoformat"):
        return obj.isoformat()
    return obj
