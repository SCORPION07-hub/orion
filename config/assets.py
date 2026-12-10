"""Lista inicial de ativos do ORION (Fase 1).

Somente a lista. A coleta de dados fica para etapa própria.
"""
CRYPTO = ["BTC", "ETH"]

# B3 via Yahoo Finance (sufixo .SA) — coleta futura, não nesta etapa.
STOCKS_B3 = ["PETR4.SA", "VALE3.SA"]

FIIS = ["HGLG11.SA", "MXRF11.SA"]

ALL_ASSETS = CRYPTO + STOCKS_B3 + FIIS
