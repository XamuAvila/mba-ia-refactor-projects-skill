"""Script para popular o banco com dados iniciais"""

from datetime import timedelta

from src.app import create_app
from src.models import Category, Task, User
from src.models.clock import utc_now
from src.models.database import db

USERS = [
    ("João Silva", "joao@email.com", "1234", "admin"),
    ("Maria Santos", "maria@email.com", "abcd", "user"),
    ("Pedro Oliveira", "pedro@email.com", "pass", "manager"),
]

CATEGORIES = [
    ("Backend", "Tarefas de backend", "#3498db"),
    ("Frontend", "Tarefas de frontend", "#2ecc71"),
    ("DevOps", "Tarefas de infraestrutura", "#e74c3c"),
    ("Bug", "Correção de bugs", "#e67e22"),
]


def _create_users():
    users = []
    for name, email, password, role in USERS:
        user = User(name=name, email=email, role=role)
        user.set_password(password)
        users.append(user)
    db.session.add_all(users)
    return users


def _create_categories():
    categories = [
        Category(name=name, description=description, color=color) for name, description, color in CATEGORIES
    ]
    db.session.add_all(categories)
    return categories


def _create_tasks(users, categories):
    joao, maria, pedro = users
    backend, frontend, devops, bug = categories
    now = utc_now()
    tasks_data = [
        {
            "title": "Implementar autenticação JWT",
            "description": "Adicionar autenticação real com JWT",
            "status": "pending",
            "priority": 1,
            "user_id": joao.id,
            "category_id": backend.id,
            "due_date": now - timedelta(days=3),
        },
        {
            "title": "Criar tela de login",
            "description": "Tela de login responsiva",
            "status": "in_progress",
            "priority": 2,
            "user_id": maria.id,
            "category_id": frontend.id,
            "due_date": now + timedelta(days=5),
        },
        {
            "title": "Configurar CI/CD",
            "description": "Pipeline com GitHub Actions",
            "status": "done",
            "priority": 2,
            "user_id": pedro.id,
            "category_id": devops.id,
            "tags": "devops,ci,github",
        },
        {
            "title": "Corrigir bug no filtro de busca",
            "description": "Filtro não funciona com caracteres especiais",
            "status": "pending",
            "priority": 1,
            "user_id": joao.id,
            "category_id": bug.id,
            "due_date": now - timedelta(days=1),
        },
        {
            "title": "Adicionar paginação na API",
            "description": "Endpoints retornam todos os registros",
            "status": "pending",
            "priority": 3,
            "user_id": joao.id,
            "category_id": backend.id,
            "due_date": now + timedelta(days=10),
        },
        {
            "title": "Escrever testes unitários",
            "description": "Cobertura mínima de 80%",
            "status": "pending",
            "priority": 2,
            "user_id": maria.id,
            "category_id": backend.id,
        },
        {
            "title": "Documentar API com Swagger",
            "description": "Gerar documentação automática",
            "status": "cancelled",
            "priority": 4,
            "user_id": pedro.id,
            "category_id": backend.id,
        },
        {
            "title": "Refatorar models",
            "description": "Melhorar organização dos models",
            "status": "in_progress",
            "priority": 3,
            "user_id": maria.id,
            "category_id": backend.id,
            "tags": "refactor,tech-debt",
        },
        {
            "title": "Configurar monitoramento",
            "description": "Prometheus + Grafana",
            "status": "pending",
            "priority": 4,
            "user_id": pedro.id,
            "category_id": devops.id,
            "due_date": now + timedelta(days=20),
        },
        {
            "title": "Melhorar validações de input",
            "description": "Usar marshmallow ou pydantic",
            "status": "pending",
            "priority": 3,
            "user_id": joao.id,
            "category_id": backend.id,
            "tags": "improvement,validation",
        },
    ]
    db.session.add_all([Task(**task_data) for task_data in tasks_data])


def seed_data():
    app = create_app()
    with app.app_context():
        # uma transação só: ou o banco é recriado por inteiro, ou nada muda
        with db.session.begin():
            Task.query.delete()
            User.query.delete()
            Category.query.delete()
            users = _create_users()
            categories = _create_categories()
            db.session.flush()
            _create_tasks(users, categories)

        print("Seed concluído com sucesso!")
        print(f"  {User.count()} usuários")
        print(f"  {Category.count()} categorias")
        print(f"  {Task.count()} tasks")


if __name__ == "__main__":
    seed_data()
