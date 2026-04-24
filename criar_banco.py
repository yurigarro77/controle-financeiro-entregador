import os
import sqlite3

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "database.db")

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS usuarios (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nome TEXT NOT NULL,
    sobrenome TEXT NOT NULL,
    data_nascimento TEXT NOT NULL,
    cpf TEXT NOT NULL UNIQUE,
    telefone TEXT NOT NULL UNIQUE,
    email TEXT NOT NULL UNIQUE,
    senha TEXT NOT NULL,
    verificado INTEGER NOT NULL DEFAULT 0,
    codigo_verificacao TEXT,
    metodo_verificacao TEXT
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS registros (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    usuario_id INTEGER NOT NULL,
    data TEXT NOT NULL,
    dia_semana TEXT NOT NULL,
    meta REAL NOT NULL,
    ganho REAL NOT NULL DEFAULT 0,
    observacao TEXT,
    folga INTEGER NOT NULL DEFAULT 0,
    FOREIGN KEY (usuario_id) REFERENCES usuarios(id)
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS antecipacoes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    usuario_id INTEGER NOT NULL,
    valor REAL NOT NULL,
    data_antecipacao TEXT NOT NULL,
    semana_referencia TEXT NOT NULL,
    observacao TEXT,
    FOREIGN KEY (usuario_id) REFERENCES usuarios(id)
)
""")

conn.commit()
conn.close()

print("Banco criado com sucesso em:", DB_PATH)