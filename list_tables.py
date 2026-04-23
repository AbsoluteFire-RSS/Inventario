import sqlite3

conn = sqlite3.connect('inventory.db')
cursor = conn.cursor()

print('Tablas en la base de datos:')
cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
for row in cursor.fetchall():
    print(f'  - {row[0]}')

conn.close()
