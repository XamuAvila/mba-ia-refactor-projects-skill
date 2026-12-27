const { randomBytes, scrypt } = require("node:crypto");
const { promisify } = require("node:util");

const scryptAsync = promisify(scrypt);
const SALT_BYTES = 16;
const KEY_BYTES = 64;
const RANDOM_PASSWORD_BYTES = 32;

const randomPassword = () =>
  randomBytes(RANDOM_PASSWORD_BYTES).toString("base64url");

// Texto ou lista de bytes: os formatos de senha que a API aceita.
const isHashable = (raw) => typeof raw === "string" || Array.isArray(raw);

const hashPassword = async (raw) => {
  const salt = randomBytes(SALT_BYTES).toString("hex");
  const key = await scryptAsync(Buffer.from(raw), salt, KEY_BYTES);
  return `${salt}:${key.toString("hex")}`;
};

module.exports = { hashPassword, isHashable, randomPassword };
