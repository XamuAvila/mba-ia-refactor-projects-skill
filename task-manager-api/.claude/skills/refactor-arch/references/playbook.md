# Playbook de refatoração (Fase 3)

Cada transformação corrige anti-patterns do catálogo. Os exemplos usam um domínio neutro; adapte nomes e mensagens ao projeto e preserve o contrato da API.

## T-01 Consulta parametrizada (AP-01)

Antes:

```python
cursor.execute("SELECT * FROM items WHERE name = '" + name + "'")
```

Depois:

```python
cursor.execute("SELECT * FROM items WHERE name = ?", (name,))
```

Filtros opcionais: acumule condições e parâmetros em paralelo (`clauses.append("price >= ?"); params.append(value)`). Nome de coluna ou ordenação vindos do cliente passam por lista permitida.

## T-02 Configuração pelo ambiente (AP-02, AP-11)

Antes:

```javascript
const config = { apiKey: "sk_live_abc123", port: 3000 };
app.listen(config.port);
```

Depois:

```javascript
// src/config/settings.js
const DEFAULT_PORT = 3000;
const settings = {
  apiKey: process.env.API_KEY ?? "",
  host: process.env.HOST ?? "127.0.0.1",
  port: Number(process.env.PORT ?? DEFAULT_PORT),
};
module.exports = { settings };
```

```python
# src/config/settings.py
import os
import secrets

SECRET_KEY = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
DEBUG = os.environ.get("DEBUG", "").lower() == "true"
HOST = os.environ.get("HOST", "127.0.0.1")
PORT = int(os.environ.get("PORT", "5000"))
```

## T-03 Separar o god module em camadas (AP-04, AP-19)

Antes:

```python
@app.route("/items/<int:item_id>")
def show(item_id):
    row = db.execute("SELECT * FROM items WHERE id = " + str(item_id)).fetchone()
    if not row:
        return jsonify({"error": "not found"}), 404
    return jsonify({"id": row["id"], "name": row["name"]})
```

Depois:

```python
# src/models/item_model.py
class ItemModel:
    def __init__(self, database):
        self.database = database

    def find(self, item_id):
        row = self.database.execute("SELECT id, name FROM items WHERE id = ?", (item_id,)).fetchone()
        return dict(row) if row else None


# src/controllers/item_controller.py
class ItemController:
    def __init__(self, items):
        self.items = items

    def show(self, item_id):
        item = self.items.find(item_id)
        if item is None:
            return jsonify({"error": "not found"}), 404
        return jsonify(item)


# src/views/routes.py
def register_routes(app, items):
    app.add_url_rule("/items/<int:item_id>", "show_item", items.show)
```

Um model e um controller por entidade. A serialização de linha para objeto fica num só lugar.

## T-04 Armazenamento de senha (AP-05)

Antes:

```python
self.password = hashlib.md5(raw.encode()).hexdigest()
```

Depois (Python, o Werkzeug já vem com o Flask):

```python
from werkzeug.security import check_password_hash, generate_password_hash

self.password = generate_password_hash(raw)
matches = check_password_hash(self.password, raw)
```

Depois (Node, sem dependência nova):

```javascript
const { randomBytes, scryptSync, timingSafeEqual } = require("node:crypto");

const hashPassword = (raw, salt = randomBytes(16).toString("hex")) =>
  `${salt}:${scryptSync(raw, salt, 64).toString("hex")}`;

const matchesPassword = (raw, stored) => {
  const [salt] = stored.split(":");
  return timingSafeEqual(Buffer.from(hashPassword(raw, salt)), Buffer.from(stored));
};
```

Busque o registro só pelo identificador e compare o hash no código. O seed usa a mesma função. Sem senha padrão: se o campo era opcional, gere uma aleatória.

## T-05 Rota perigosa sem autenticação (AP-03, AP-10)

Exigir identidade muda o contrato da API e quebra quem já chama a rota. Não crie token, login, 401 nem 403. O finding continua CRITICAL ou HIGH no relatório, com a recomendação de proteger ou remover a rota, e aparece no resumo como não corrigido. Na refatoração, aplique só o que o cliente não percebe: camadas, transação e registro em log.

Antes:

```python
@app.route("/admin/wipe", methods=["POST"])
def wipe():
    db.execute("DELETE FROM lines")
    db.execute("DELETE FROM sales")
    db.commit()
    return jsonify({"message": "wiped"})
```

Depois:

```python
# src/models/maintenance_model.py
class MaintenanceModel:
    def __init__(self, database):
        self.database = database

    def wipe(self):
        with self.database:  # tudo ou nada
            self.database.execute("DELETE FROM lines")
            self.database.execute("DELETE FROM sales")


# src/controllers/admin_controller.py
class AdminController:
    def __init__(self, maintenance):
        self.maintenance = maintenance

    def wipe(self):
        self.maintenance.wipe()
        logger.warning("base apagada por rota sem autenticação ip=%s", request.remote_addr)
        return jsonify({"message": "wiped"})
```

Rota que executa SQL ou código recebido continua executando: a execução arbitrária é o próprio contrato, sem correção invisível.

## T-06 Regra de negócio fora do handler (AP-07, AP-14)

Antes:

```javascript
app.get("/reports/revenue", (req, res) => {
  db.all("SELECT total FROM sales", [], (error, rows) => {
    const total = rows.reduce((sum, row) => sum + row.total, 0);
    const discount = total > 10000 ? total * 0.1 : 0;
    res.json({ total, discount });
  });
});
```

Depois:

```javascript
// src/models/sale-model.js
const DISCOUNT_THRESHOLD = 10_000;
const DISCOUNT_RATE = 0.1;

const createSaleModel = (database) => ({
  async revenue() {
    const [{ total }] = await database.all("SELECT COALESCE(SUM(total), 0) AS total FROM sales");
    const discount = total > DISCOUNT_THRESHOLD ? total * DISCOUNT_RATE : 0;
    return { discount, total };
  },
});

// src/controllers/report-controller.js
const createReportController = (sales) => ({
  async revenue(_req, res) {
    res.json(await sales.revenue());
  },
});
```

Regra repetida (status derivado, permissão, prazo) vira um método do model e todos os handlers o chamam. Efeito externo (e-mail, SMS) vai para `services/`.

## T-07 Injetar em vez de compartilhar estado global (AP-08)

Antes:

```javascript
let cache = {};
const db = new sqlite3.Database("app.db");
module.exports = { cache, db };
```

Depois:

```javascript
// src/app.js
const database = createDatabase(settings.databaseFile);
const items = createItemModel(database);
const controller = createItemController(items);
app.use(createRoutes(controller));
```

Cache que ninguém lê é removido.

## T-08 Transação em escrita composta (AP-09)

Antes:

```python
cursor.execute("INSERT INTO sales (account_id, total) VALUES (?, ?)", (account_id, total))
for line in lines:
    cursor.execute("UPDATE items SET stock = stock - ? WHERE id = ?", (line["quantity"], line["item_id"]))
db.commit()
```

Depois:

```python
with db:  # commit no sucesso, rollback em exceção
    sale_id = db.execute("INSERT INTO sales (account_id, total) VALUES (?, ?)", (account_id, total)).lastrowid
    for line in lines:
        changed = db.execute(
            "UPDATE items SET stock = stock - ? WHERE id = ? AND stock >= ?",
            (line["quantity"], line["item_id"], line["quantity"]),
        ).rowcount
        if not changed:
            raise OutOfStock(line["item_id"])
```

Valide o que pode recusar a operação antes de criar qualquer registro. Ao excluir o pai, trate os filhos dentro da mesma transação: apague, ou anule a referência se eles forem histórico. Bloquear a exclusão muda o status, então só recomende. Em Node com `sqlite3`, faça um helper `transaction(work)` com `BEGIN`, `COMMIT` e `ROLLBACK`; como a conexão é única, serialize as transações numa fila de promises.

## T-09 Eliminar N+1 (AP-13)

Antes:

```python
for sale in sales:
    sale["lines"] = db.execute("SELECT * FROM lines WHERE sale_id = ?", (sale["id"],)).fetchall()
```

Depois:

```python
rows = db.execute(
    "SELECT s.id, s.total, l.item_id, i.name FROM sales s "
    "LEFT JOIN lines l ON l.sale_id = s.id LEFT JOIN items i ON i.id = l.item_id ORDER BY s.id"
).fetchall()
# agrupe as linhas por s.id em memória
```

Com ORM: `selectinload`/`joinedload` (SQLAlchemy), ou uma consulta agregada com `GROUP BY` para contagens. Mantenha os itens sem filhos (`LEFT JOIN`) e uma ordem fixa.

## T-10 Tratamento central de erros (AP-12, AP-16)

Antes:

```python
def index():
    try:
        return jsonify(items.all())
    except Exception as error:
        return jsonify({"error": str(error)}), 500
```

Depois:

```python
# src/middlewares/error_handler.py
def register_error_handlers(app):
    @app.errorhandler(Exception)
    def unexpected(error):
        if isinstance(error, HTTPException):
            return error
        app.logger.exception("erro não tratado")
        return jsonify({"error": "internal error"}), 500
```

Em Express 4, promises rejeitadas não chegam ao handler sozinhas: embrulhe os handlers `async`.

```javascript
const asyncHandler = (handler) => (req, res, next) => Promise.resolve(handler(req, res, next)).catch(next);

const errorHandler = (error, _req, res, _next) => {
  process.stderr.write(`${error.stack}\n`);
  res.status(error.status ?? 500).json({ error: "internal error" });
};
```

Os `try/except` que só devolviam 500 somem.

## T-11 Mascarar dado sensível em resposta e log (AP-06)

Antes:

```python
def to_dict(self):
    return {"id": self.id, "email": self.email, "password": self.password}
```

Depois:

```python
REDACTED = "***"


def to_dict(self):
    return {"id": self.id, "email": self.email, "password": REDACTED}
```

A chave permanece e só o valor é mascarado: quem consome a resposta continua encontrando o campo. Rotas de saúde mantêm as mesmas chaves, com segredos e caminhos mascarados. Logs nunca recebem cartão, senha, token ou chave.

## T-12 Trocar API deprecated (AP-17)

Antes:

```python
created_at = db.Column(db.DateTime, default=datetime.utcnow)
item = Item.query.get(item_id)
```

Depois:

```python
def utc_now():
    return datetime.now(timezone.utc).replace(tzinfo=None)  # colunas continuam sem timezone


created_at = db.Column(db.DateTime, default=utc_now)
item = db.session.get(Item, item_id)
```

Compare datas sempre no mesmo formato (com ou sem timezone) em todo o projeto.

## T-13 Validação e constantes (AP-12, AP-14, AP-15, AP-18)

Antes:

```javascript
if (req.body.priority < 1 || req.body.priority > 5) { ... }
const approved = req.body.code.startsWith("4");
```

Depois:

```javascript
const PRIORITY_RANGE = { max: 5, min: 1 };
const APPROVED_PREFIX = "4";

const readCode = (body) => {
  if (typeof body?.code !== "string" || !body.code) {
    throw Object.assign(new Error("invalid code"), { status: 400 });
  }
  return body.code;
};
```

Confira presença e tipo antes de usar; faixa, só onde o código original já recusava ou quebrava (veja "Contrato da API" nas guidelines). Uma função de validação por entidade, usada por criação e atualização. Constantes com nome, no model dono da regra.

## T-14 Log estruturado (AP-21)

Antes:

```python
print("item criado: " + str(item_id))
```

Depois:

```python
logger = logging.getLogger(__name__)
logger.info("item criado id=%s", item_id)
```

Em Node, `process.stdout.write` num módulo `logger` basta quando o projeto não tem biblioteca de log. Notificação que só imprimia texto vira um log que diz que o envio não está configurado.
