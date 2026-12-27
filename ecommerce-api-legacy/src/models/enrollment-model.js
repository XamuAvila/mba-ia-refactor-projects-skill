const { logger } = require("../config/logger");
const { PAID_STATUS } = require("./payment-model");

class CheckoutStepError extends Error {
  constructor(step, options) {
    super(`falha na etapa ${step} do checkout`, options);
    this.step = step;
  }
}

const inStep = async (step, operation) => {
  try {
    return await operation();
  } catch (error) {
    throw new CheckoutStepError(step, { cause: error });
  }
};

const createEnrollmentModel = ({ database, users, payments, auditLogs }) => ({
  // Usuário, matrícula e pagamento entram juntos ou não entram.
  enroll: ({ buyer, course }) =>
    database.transaction(async (transaction) => {
      const userId = await inStep("user", async () => {
        const known = await users.findByEmail(buyer.email, transaction);
        return known ? known.id : users.create(buyer, transaction);
      });
      const enrollmentId = await inStep("enrollment", async () => {
        const { lastID } = await transaction.run(
          "INSERT INTO enrollments (user_id, course_id) VALUES (?, ?)",
          [userId, course.id]
        );
        return lastID;
      });
      await inStep("payment", () =>
        payments.create(
          { amount: course.price, enrollmentId, status: PAID_STATUS },
          transaction
        )
      );
      // Falha na auditoria não desfaz uma compra aprovada; fica registrada no log.
      try {
        await auditLogs.record(
          `Checkout curso ${course.id} por ${userId}`,
          transaction
        );
      } catch (error) {
        logger.error(`auditoria do checkout não gravada: ${error.message}`);
      }
      return enrollmentId;
    }),
});

module.exports = { createEnrollmentModel };
