import math

from src.config.settings import INTEIRO_MAXIMO


def eh_numero(valor):
    """Número que o banco consegue guardar: recusa NaN, infinito e inteiro acima de 64 bits."""
    if isinstance(valor, float):
        return math.isfinite(valor)
    return isinstance(valor, int) and -INTEIRO_MAXIMO <= valor <= INTEIRO_MAXIMO


def eh_referencia(valor):
    """Id recebido do cliente: número ou texto numérico, como a API sempre aceitou."""
    if isinstance(valor, str):
        try:
            valor = float(valor)
        except ValueError:
            return False
    return eh_numero(valor)
