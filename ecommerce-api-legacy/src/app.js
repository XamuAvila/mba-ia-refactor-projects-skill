const express = require("express");
const { logger } = require("./config/logger");
const { settings } = require("./config/settings");
const {
  createCheckoutController,
} = require("./controllers/checkout-controller");
const {
  createFinancialReportController,
} = require("./controllers/financial-report-controller");
const { createUserController } = require("./controllers/user-controller");
const { errorHandler } = require("./middlewares/error-handler");
const { createAuditLogModel } = require("./models/audit-log-model");
const { createCourseModel } = require("./models/course-model");
const { createDatabase } = require("./models/database");
const { createEnrollmentModel } = require("./models/enrollment-model");
const {
  createFinancialReportModel,
} = require("./models/financial-report-model");
const { createPaymentModel } = require("./models/payment-model");
const { createSchema, seedDatabase } = require("./models/schema");
const { createUserModel } = require("./models/user-model");
const { createPaymentGateway } = require("./services/payment-gateway");
const { createRoutes } = require("./views/routes");

const createApp = async () => {
  const database = await createDatabase(settings.databaseFile);
  await createSchema(database);

  const auditLogs = createAuditLogModel(database);
  const courses = createCourseModel(database);
  const payments = createPaymentModel(database);
  const users = createUserModel(database);
  const enrollments = createEnrollmentModel({
    auditLogs,
    database,
    payments,
    users,
  });
  const financialReport = createFinancialReportModel(database);
  await seedDatabase({
    database,
    password: settings.seedPassword,
    payments,
    users,
  });

  const paymentGateway = createPaymentGateway({
    apiKey: settings.paymentGatewayKey,
    logger,
  });

  const app = express();
  app.use(express.json());
  app.use(
    createRoutes({
      checkout: createCheckoutController({
        courses,
        enrollments,
        paymentGateway,
        users,
      }),
      financialReport: createFinancialReportController(financialReport),
      users: createUserController(users),
    })
  );
  app.use(errorHandler);
  return app;
};

const start = async () => {
  const app = await createApp();
  app.listen(settings.port, settings.host, () => {
    logger.info(
      `Frankenstein LMS rodando na porta ${settings.port}... (host ${settings.host})`
    );
  });
};

start().catch((error) => {
  logger.error(`falha ao subir a aplicação: ${error.stack}`);
  process.exitCode = 1;
});
