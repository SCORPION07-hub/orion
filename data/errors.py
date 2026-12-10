"""Erros de coleta de dados do ORION (Etapa 2)."""
class OrionDataError(Exception):
    """Erro genérico de dados."""
class SourceUnavailable(OrionDataError):
    """Fonte fora do ar, resposta vazia ou formato inesperado."""
class RateLimited(OrionDataError):
    """Fonte respondeu 429 — limite de requisições atingido."""
class InvalidSymbol(OrionDataError):
    """Símbolo não encontrado na fonte."""
