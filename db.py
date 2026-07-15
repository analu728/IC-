"""Camada de acesso ao banco SQLite."""

import os
import sqlite3

from flask import g

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE = os.path.join(BASE_DIR, "hotel.db")
SCHEMA = os.path.join(BASE_DIR, "schema.sql")


def get_db():
    """Retorna a conexão SQLite associada ao request atual."""
    if "db" not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


def close_db(exception=None):
    """Fecha a conexão ao final do request."""
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    """Cria as tabelas a partir do schema.sql, se ainda não existirem."""
    db = sqlite3.connect(DATABASE)
    try:
        with open(SCHEMA, encoding="utf-8") as f:
            db.executescript(f.read())

        # Migração simples: bancos criados antes da coluna "quarto_id" existir
        # ganham ela aqui (o CREATE TABLE acima não altera tabelas já existentes).
        colunas = [coluna[1] for coluna in db.execute("PRAGMA table_info(usuarios)")]
        if "quarto_id" not in colunas:
            db.execute("ALTER TABLE usuarios ADD COLUMN quarto_id INTEGER")

        db.commit()
    finally:
        db.close()


def init_app(app):
    """Registra o teardown e garante que o schema exista na inicialização."""
    app.teardown_appcontext(close_db)
    init_db()
