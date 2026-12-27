const sqlite3 = require("sqlite3");

const openConnection = (filename) =>
  new Promise((resolve, reject) => {
    const connection = new sqlite3.Database(filename, (error) => {
      if (error) {
        reject(error);
      } else {
        resolve(connection);
      }
    });
  });

const query = (connection, method, sql, params) =>
  new Promise((resolve, reject) => {
    connection[method](sql, params, (error, result) => {
      if (error) {
        reject(error);
      } else {
        resolve(result);
      }
    });
  });

const createExecutor = (connection) => ({
  all: (sql, params = []) => query(connection, "all", sql, params),
  get: (sql, params = []) => query(connection, "get", sql, params),
  run: (sql, params = []) =>
    new Promise((resolve, reject) => {
      connection.run(sql, params, function onRun(error) {
        if (error) {
          reject(error);
        } else {
          resolve({ changes: this.changes, lastID: this.lastID });
        }
      });
    }),
});

const createDatabase = async (filename) => {
  const executor = createExecutor(await openConnection(filename));
  let queue = Promise.resolve();

  // Há uma só conexão: consultas soltas e transações esperam na mesma fila,
  // para que nenhuma requisição leia ou grave dentro da transação de outra.
  const enqueue = (task) => {
    const result = queue.then(task);
    queue = Promise.allSettled([result]);
    return result;
  };

  const transaction = (work) =>
    enqueue(async () => {
      await executor.run("BEGIN");
      try {
        const value = await work(executor);
        await executor.run("COMMIT");
        return value;
      } catch (error) {
        await executor.run("ROLLBACK");
        throw error;
      }
    });

  return {
    all: (sql, params) => enqueue(() => executor.all(sql, params)),
    get: (sql, params) => enqueue(() => executor.get(sql, params)),
    run: (sql, params) => enqueue(() => executor.run(sql, params)),
    transaction,
  };
};

module.exports = { createDatabase };
