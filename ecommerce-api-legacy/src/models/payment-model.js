const PAID_STATUS = "PAID";

const createPaymentModel = (database) => ({
  create: ({ enrollmentId, amount, status }, executor = database) =>
    executor.run(
      "INSERT INTO payments (enrollment_id, amount, status) VALUES (?, ?, ?)",
      [enrollmentId, amount, status]
    ),
});

module.exports = { createPaymentModel, PAID_STATUS };
