// Express 4 não encaminha promises rejeitadas ao tratamento de erros sozinho.
const asyncHandler = (handler) => (req, res, next) =>
  Promise.resolve(handler(req, res, next)).catch(next);

module.exports = { asyncHandler };
