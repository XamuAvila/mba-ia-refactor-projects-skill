const { hashPassword, randomPassword } = require("./password");

const createUserModel = (database) => ({
  async create({ name, email, password }, executor = database) {
    const passwordHash = await hashPassword(password || randomPassword());
    const { lastID } = await executor.run(
      "INSERT INTO users (name, email, pass) VALUES (?, ?, ?)",
      [name, email, passwordHash]
    );
    return lastID;
  },
  findByEmail: (email, executor = database) =>
    executor.get("SELECT id FROM users WHERE email = ?", [email]),
  // As matrículas e os pagamentos ficam, sem dono: a chave estrangeira zera o user_id.
  remove: (id) => database.run("DELETE FROM users WHERE id = ?", [id]),
});

module.exports = { createUserModel };
