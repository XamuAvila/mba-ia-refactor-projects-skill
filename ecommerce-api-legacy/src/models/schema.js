const { PAID_STATUS } = require("./payment-model");

const STATEMENTS = [
  "PRAGMA foreign_keys = ON",
  "CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, name TEXT, email TEXT UNIQUE, pass TEXT)",
  "CREATE TABLE IF NOT EXISTS courses (id INTEGER PRIMARY KEY, title TEXT, price REAL, active INTEGER)",
  "CREATE TABLE IF NOT EXISTS enrollments (id INTEGER PRIMARY KEY, user_id INTEGER REFERENCES users (id) ON DELETE SET NULL, course_id INTEGER REFERENCES courses (id))",
  "CREATE TABLE IF NOT EXISTS payments (id INTEGER PRIMARY KEY, enrollment_id INTEGER UNIQUE REFERENCES enrollments (id), amount REAL, status TEXT)",
  "CREATE TABLE IF NOT EXISTS audit_logs (id INTEGER PRIMARY KEY, action TEXT, created_at DATETIME)",
];

const SEED_BUYER = { email: "leonan@fullcycle.com.br", name: "Leonan" };
const SEED_COURSES = [
  { price: 997, title: "Clean Architecture" },
  { price: 497, title: "Docker" },
];

// A fila da conexão executa os comandos na ordem em que foram pedidos.
const createSchema = (database) =>
  Promise.all(STATEMENTS.map((statement) => database.run(statement)));

const seedDatabase = ({ database, users, payments, password }) =>
  database.transaction(async (transaction) => {
    const { total } = await transaction.get(
      "SELECT COUNT(*) AS total FROM courses"
    );
    if (total > 0) {
      return;
    }
    await transaction.run(
      `INSERT INTO courses (title, price, active) VALUES ${SEED_COURSES.map(() => "(?, ?, 1)").join(", ")}`,
      SEED_COURSES.flatMap((course) => [course.title, course.price])
    );
    const userId = await users.create({ ...SEED_BUYER, password }, transaction);
    const { lastID } = await transaction.run(
      "INSERT INTO enrollments (user_id, course_id) VALUES (?, 1)",
      [userId]
    );
    await payments.create(
      {
        amount: SEED_COURSES[0].price,
        enrollmentId: lastID,
        status: PAID_STATUS,
      },
      transaction
    );
  });

module.exports = { createSchema, seedDatabase };
