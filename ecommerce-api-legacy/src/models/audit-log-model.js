const createAuditLogModel = (database) => ({
  record: (action, executor = database) =>
    executor.run(
      "INSERT INTO audit_logs (action, created_at) VALUES (?, datetime('now'))",
      [action]
    ),
});

module.exports = { createAuditLogModel };
