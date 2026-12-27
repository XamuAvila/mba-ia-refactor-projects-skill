const { STATUS_CODES } = require("node:http");
const { logger } = require("../config/logger");

const SERVER_ERROR = 500;

const errorHandler = (error, _req, res, next) => {
  if (res.headersSent) {
    next(error);
    return;
  }
  const status = error.status ?? SERVER_ERROR;
  if (status >= SERVER_ERROR) {
    let origin = error;
    while (origin.cause) {
      origin = origin.cause;
    }
    logger.error(`${error.message}: ${origin.stack}`);
  }
  // Só mensagens definidas pela aplicação chegam ao cliente; nunca o texto da exceção.
  res.status(status).send(error.publicMessage ?? STATUS_CODES[status]);
};

module.exports = { errorHandler };
