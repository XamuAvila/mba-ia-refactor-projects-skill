const express = require("express");
const { asyncHandler } = require("../middlewares/async-handler");

const createRoutes = ({ checkout, financialReport, users }) => {
  const router = express.Router();
  router.post("/api/checkout", asyncHandler(checkout.create));
  router.get("/api/admin/financial-report", asyncHandler(financialReport.show));
  router.delete("/api/users/:id", asyncHandler(users.remove));
  return router;
};

module.exports = { createRoutes };
