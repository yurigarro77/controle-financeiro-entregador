import sqlite3

conn = sqlite3.connect("database.db")
cursor = conn.cursor()

cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
tabelas = cursor.fetchall()

print("Tabelas do banco:")
for tabela in tabelas:
    print(tabela[0])

conn.close()