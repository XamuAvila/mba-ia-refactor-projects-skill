from werkzeug.security import check_password_hash, generate_password_hash

ALGORITMOS = ("scrypt:", "pbkdf2:")


def gerar_hash(senha):
    return generate_password_hash(senha)


def esta_em_hash(valor):
    return isinstance(valor, str) and valor.startswith(ALGORITMOS) and valor.count("$") == 2


def confere(senha, armazenada):
    return esta_em_hash(armazenada) and check_password_hash(armazenada, senha)
