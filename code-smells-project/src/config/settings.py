"""Único ponto que lê o ambiente."""

import logging
import os
import secrets
from dataclasses import dataclass

VERSAO = "1.0.0"
AMBIENTE = "producao"
MASCARA = "***"
HOST_PADRAO = "127.0.0.1"
PORTA_PADRAO = 5000
BANCO_PADRAO = "loja.db"
INTEIRO_MAXIMO = 2**63 - 1  # maior inteiro que o SQLite guarda

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class Settings:
    secret_key: str
    debug: bool
    host: str
    port: int
    database_path: str


def load_settings():
    secret_key = os.environ.get("SECRET_KEY")
    if not secret_key:
        logger.warning("SECRET_KEY ausente: usando chave aleatória válida só para este processo")
        secret_key = secrets.token_hex(32)

    return Settings(
        secret_key=secret_key,
        debug=os.environ.get("DEBUG", "").lower() == "true",
        host=os.environ.get("HOST", HOST_PADRAO),
        port=int(os.environ.get("PORT", PORTA_PADRAO)),
        database_path=os.environ.get("DATABASE_PATH", BANCO_PADRAO),
    )
