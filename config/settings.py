"""Configurações gerais do ORION.

Fase 1: somente leitura de ambiente e caminhos. Sem segredo hardcoded,
sem coleta de dados, sem indicadores.
"""
import os
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "storage"
RAW_DIR = DATA_DIR / "raw"
CACHE_DIR = DATA_DIR / "cache"
HISTORY_DIR = DATA_DIR / "history"
HISTORY_4Y_DIR = DATA_DIR / "history_4y"  # EXP-1: coleta de ~4 anos
CACHE_TTL_SECONDS = int(os.getenv("CACHE_TTL_SECONDS", "900"))  # 15 minutos

# Fuso do usuário (Acre) e fuso da B3.
TIMEZONE = os.getenv("TIMEZONE", "America/Rio_Branco")
MARKET_TIMEZONE = os.getenv("MARKET_TIMEZONE", "America/Sao_Paulo")

# Janela de operação usada no Analisador BTC v1 (referência do projeto).
# Não executa nada — só define o horário de análise.
WINDOW_START_HOUR = int(os.getenv("WINDOW_START_HOUR", "11"))
WINDOW_END_HOUR = int(os.getenv("WINDOW_END_HOUR", "17"))
