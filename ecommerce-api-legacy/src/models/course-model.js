const createCourseModel = (database) => ({
  findActive: (id) =>
    database.get(
      "SELECT id, title, price FROM courses WHERE id = ? AND active = 1",
      [id]
    ),
});

module.exports = { createCourseModel };
