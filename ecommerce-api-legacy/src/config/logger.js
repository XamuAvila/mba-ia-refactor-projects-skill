const write = (stream, level, message) => {
  stream.write(`${new Date().toISOString()} ${level} ${message}\n`);
};

const logger = Object.freeze({
  error: (message) => write(process.stderr, "ERROR", message),
  info: (message) => write(process.stdout, "INFO", message),
  warn: (message) => write(process.stderr, "WARN", message),
});

module.exports = { logger };
