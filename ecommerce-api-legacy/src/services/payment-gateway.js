const APPROVED_CARD_PREFIX = "4";
const MIN_CARD_DIGITS = 12;
const VISIBLE_CARD_DIGITS = 4;

const maskCard = (card) => {
  const digits = card.replace(/\D/gu, "");
  return digits.length >= MIN_CARD_DIGITS
    ? `****${digits.slice(-VISIBLE_CARD_DIGITS)}`
    : "****";
};

const createPaymentGateway = ({ apiKey, logger }) => {
  logger.warn(
    apiKey
      ? "gateway de pagamento sem integração real: aprovação simulada"
      : "PAYMENT_GATEWAY_KEY ausente: aprovação simulada"
  );

  return {
    authorize(card) {
      const approved = card.startsWith(APPROVED_CARD_PREFIX);
      logger.info(
        `pagamento ${approved ? "aprovado" : "recusado"} cartao=${maskCard(card)}`
      );
      return approved;
    },
  };
};

module.exports = { createPaymentGateway };
