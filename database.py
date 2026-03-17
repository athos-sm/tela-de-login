import sqlite3
import hashlib

# ─────────────────────────────────────────────
#  CONFIGURAÇÃO DO BANCO DE DADOS
#  Por padrão usa SQLite (arquivo local).
#  Caso queira usar MySQL/PostgreSQL, adapte
#  apenas a função get_connection() abaixo.
# ─────────────────────────────────────────────

DB_PATH = "usuarios.db"   # caminho do arquivo SQLite


def get_connection():
    """Retorna uma conexão com o banco de dados SQLite."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row   # acesso por nome de coluna
    return conn


def criar_tabelas():
    """Cria as tabelas necessárias caso ainda não existam."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS usuarios (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            nome       TEXT    NOT NULL,
            email      TEXT    UNIQUE NOT NULL,
            usuario    TEXT    UNIQUE NOT NULL,
            senha      TEXT    NOT NULL,
            criado_em  TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS cadastros (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            nome        TEXT    NOT NULL,
            quantidade  INTEGER NOT NULL DEFAULT 1,
            criado_em   TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()


# ─────────────────────────────────────────────
#  UTILITÁRIO: HASH DE SENHA
# ─────────────────────────────────────────────

def hash_senha(senha: str) -> str:
    """Retorna o hash SHA-256 da senha fornecida."""
    return hashlib.sha256(senha.encode("utf-8")).hexdigest()


# ─────────────────────────────────────────────
#  OPERAÇÕES DE USUÁRIO
# ─────────────────────────────────────────────

def cadastrar_usuario(nome: str, email: str, usuario: str, senha: str):
    """
    Cadastra um novo usuário.
    Retorna (True, mensagem) em caso de sucesso ou
    (False, mensagem_de_erro) em caso de falha.
    """
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO usuarios (nome, email, usuario, senha) VALUES (?, ?, ?, ?)",
            (nome.strip(), email.strip().lower(), usuario.strip(), hash_senha(senha))
        )
        conn.commit()
        conn.close()
        return True, "Cadastro realizado com sucesso!"

    except sqlite3.IntegrityError as e:
        erro = str(e).lower()
        if "email" in erro:
            return False, "E-mail já cadastrado!"
        if "usuario" in erro:
            return False, "Nome de usuário já em uso!"
        return False, "Erro de integridade no banco de dados."

    except Exception as e:
        return False, f"Erro inesperado: {e}"


def excluir_usuario(usuario: str):
    """
    Remove o usuário do banco de dados.
    Retorna (True, mensagem) ou (False, mensagem_de_erro).
    """
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM usuarios WHERE usuario = ?", (usuario.strip(),))
        afetados = cursor.rowcount
        conn.commit()
        conn.close()
        if afetados == 0:
            return False, "Usuário não encontrado no banco."
        return True, "Conta excluída com sucesso."
    except Exception as e:
        return False, f"Erro ao excluir: {e}"


# ─────────────────────────────────────────────
#  OPERAÇÕES DE CADASTROS (lista de itens)
# ─────────────────────────────────────────────

def adicionar_item(nome: str, quantidade: int):
    """Insere um item na lista. Retorna (True, id) ou (False, erro)."""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO cadastros (nome, quantidade) VALUES (?, ?)",
            (nome.strip(), quantidade)
        )
        novo_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return True, novo_id
    except Exception as e:
        return False, str(e)


def listar_itens():
    """Retorna lista de dicts com todos os itens cadastrados."""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, nome, quantidade FROM cadastros ORDER BY id")
        rows = [{"id": r["id"], "nome": r["nome"], "quantidade": r["quantidade"]} for r in cursor.fetchall()]
        conn.close()
        return rows
    except Exception:
        return []


def excluir_item(item_id: int):
    """Remove um item pelo id. Retorna (True, msg) ou (False, erro)."""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM cadastros WHERE id = ?", (item_id,))
        conn.commit()
        conn.close()
        return True, "Item excluído."
    except Exception as e:
        return False, str(e)


def verificar_login(usuario: str, senha: str):
    """
    Verifica as credenciais de login.

    Retorna:
      (True,  nome_do_usuario)  → login correto
      (False, 'usuario_nao_encontrado')  → usuário inexistente
      (False, 'senha_incorreta')          → senha errada
      (False, 'erro: ...')                → erro inesperado
    """
    try:
        conn = get_connection()
        cursor = conn.cursor()

        # Verifica se o usuário existe
        cursor.execute(
            "SELECT id, nome, senha FROM usuarios WHERE usuario = ?",
            (usuario.strip(),)
        )
        row = cursor.fetchone()
        conn.close()

        if row is None:
            return False, "usuario_nao_encontrado"

        # Compara hash da senha digitada com o hash armazenado
        if row["senha"] == hash_senha(senha):
            return True, row["nome"]
        else:
            return False, "senha_incorreta"

    except Exception as e:
        return False, f"erro: {e}"
