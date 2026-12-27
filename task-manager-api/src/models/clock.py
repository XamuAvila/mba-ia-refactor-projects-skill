from datetime import datetime, timezone


def utc_now():
    """Agora em UTC sem fuso, o formato das colunas DateTime do banco."""
    return datetime.now(timezone.utc).replace(tzinfo=None)
