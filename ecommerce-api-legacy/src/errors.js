class HttpError extends Error {
  constructor(status, publicMessage, options) {
    super(publicMessage, options);
    this.status = status;
    this.publicMessage = publicMessage;
  }
}

module.exports = { HttpError };
