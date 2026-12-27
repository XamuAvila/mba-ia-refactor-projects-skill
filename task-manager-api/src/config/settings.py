"""Único ponto que lê o ambiente."""

import logging
import os
import secrets
from dataclasses import dataclass
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]
DEFAULT_DATABASE_URL = "sqlite:///tasks.db"
DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 5000

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class Settings:
    secret_key: str
    database_url: str
    debug: bool
    host: str
    port: int
    instance_path: str


def load_settings():
    secret_key = os.environ.get("SECRET_KEY")
    if not secret_key:
        secret_key = secrets.token_hex(32)
        logger.warning("SECRET_KEY ausente: usando uma chave aleatória, válida só para este processo")

    return Settings(
        secret_key=secret_key,
        database_url=os.environ.get("DATABASE_URL", DEFAULT_DATABASE_URL),
        debug=os.environ.get("DEBUG", "").lower() == "true",
        host=os.environ.get("HOST", DEFAULT_HOST),
        port=int(os.environ.get("PORT", DEFAULT_PORT)),
        # caminhos SQLite relativos são resolvidos a partir daqui
        instance_path=str(BASE_DIR / "instance"),
    )
