const { logger } = require("../config/logger");
const { HttpError } = require("../errors");

const createUserController = (users) => ({
  async remove(req, res) {
    const { changes } = await users.remove(req.params.id).catch((cause) => {
      throw new HttpError(500, "Erro DB", { cause });
    });
    logger.warn(
      `exclusão por rota sem autenticação ip=${req.ip} usuarios_apagados=${changes}`
    );
    res.send(
      "Usuário deletado, mas as matrículas e pagamentos ficaram sujos no banco."
    );
  },
});

module.exports = { createUserController };
