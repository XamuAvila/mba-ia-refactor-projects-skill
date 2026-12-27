const { HttpError } = require("../errors");

const createFinancialReportController = (financialReport) => ({
  async show(_req, res) {
    const report = await financialReport.build().catch((cause) => {
      throw new HttpError(500, "Erro DB", { cause });
    });
    res.json(report);
  },
});

module.exports = { createFinancialReportController };
