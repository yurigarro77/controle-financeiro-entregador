import sqlite3
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "database.db")

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

try:
    cursor.execute("ALTER TABLE usuarios ADD COLUMN codigo_recuperacao TEXT")
except:
    pass

try:
    cursor.execute("ALTER TABLE usuarios ADD COLUMN expira_codigo_recuperacao TEXT")
except:
    pass

conn.commit()
conn.close()

print("Banco atualizado com sucesso.")