const DEFAULT_PORT = 3000;

const settings = Object.freeze({
  databaseFile: process.env.DATABASE_FILE || ":memory:",
  host: process.env.HOST || "127.0.0.1",
  paymentGatewayKey: process.env.PAYMENT_GATEWAY_KEY || "",
  port: Number(process.env.PORT || DEFAULT_PORT),
  seedPassword: process.env.SEED_PASSWORD || "",
});

module.exports = { settings };
