"""Leitura e verificação de tipo do que chega na requisição."""

from flask import request

from src.errors import ValidationError

INVALID_DATA = "Dados inválidos"
SQLITE_INTEGER_LIMIT = 2**63


def is_scalar(value):
    """Valor que uma coluna do banco consegue receber."""
    if isinstance(value, int):
        return -SQLITE_INTEGER_LIMIT <= value < SQLITE_INTEGER_LIMIT
    return value is None or isinstance(value, (str, float))


def require_scalar(value, message):
    if not is_scalar(value):
        raise ValidationError(message)
    return value


def read_object():
    data = request.get_json()
    if not data or not isinstance(data, dict):
        raise ValidationError(INVALID_DATA)
    return data


def as_changes(data, fields):
    """Campos a alterar num PUT. Lista ou texto sem nenhum campo conhecido não altera nada."""
    if isinstance(data, dict):
        return data
    if isinstance(data, (list, str)) and not any(field in data for field in fields):
        return {}
    raise ValidationError(INVALID_DATA)


def read_changes(fields):
    data = request.get_json()
    if not data:
        raise ValidationError(INVALID_DATA)
    return as_changes(data, fields)


def check_length(value, minimum, invalid, too_short, maximum=None, too_long=None):
    """Exige texto com tamanho dentro da faixa."""
    if not isinstance(value, (str, list, dict)):
        raise ValidationError(invalid)
    if len(value) < minimum:
        raise ValidationError(too_short)
    if maximum is not None and len(value) > maximum:
        raise ValidationError(too_long)
    if not isinstance(value, str):
        raise ValidationError(invalid)
    return value
