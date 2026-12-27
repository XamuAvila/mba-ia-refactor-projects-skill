"""Avisos ao cliente. Nenhum canal de envio está configurado: cada aviso fica registrado em log."""

import logging

from src.models.pedido_model import STATUS_APROVADO, STATUS_CANCELADO

PENDENCIAS_POR_STATUS = {
    STATUS_APROVADO: "preparar envio",
    STATUS_CANCELADO: "devolver estoque manualmente",
}

logger = logging.getLogger(__name__)


class NotificacaoService:
    def pedido_criado(self, pedido_id, usuario_id):
        logger.info(
            "envio de e-mail, SMS e push não configurado: pedido_id=%s usuario_id=%s", pedido_id, usuario_id
        )

    def status_alterado(self, pedido_id, status):
        pendencia = PENDENCIAS_POR_STATUS.get(status)
        if pendencia:
            logger.info("pedido_id=%s status=%s pendencia=%s", pedido_id, status, pendencia)
