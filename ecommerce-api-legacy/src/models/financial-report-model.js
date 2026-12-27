const { PAID_STATUS } = require("./payment-model");

const UNKNOWN_STUDENT = "Unknown";

const REPORT_QUERY = `
  SELECT c.id AS course_id, c.title, e.id AS enrollment_id,
         u.id AS user_id, u.name, p.amount, p.status
  FROM courses c
  LEFT JOIN enrollments e ON e.course_id = c.id
  LEFT JOIN users u ON u.id = e.user_id
  LEFT JOIN payments p ON p.enrollment_id = e.id
  ORDER BY c.id, e.id`;

const createFinancialReportModel = (database) => ({
  async build() {
    const rows = await database.all(REPORT_QUERY);
    const courses = new Map();
    for (const row of rows) {
      const entry = courses.get(row.course_id) ?? {
        course: row.title,
        revenue: 0,
        students: [],
      };
      courses.set(row.course_id, entry);
      if (row.enrollment_id !== null) {
        entry.revenue += row.status === PAID_STATUS ? row.amount : 0;
        entry.students.push({
          student: row.user_id === null ? UNKNOWN_STUDENT : row.name,
          paid: row.amount ?? 0,
        });
      }
    }
    return [...courses.values()];
  },
});

module.exports = { createFinancialReportModel };
