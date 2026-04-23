import sqlite3

# Conectar a la base de datos
conn = sqlite3.connect('inventory.db')
cursor = conn.cursor()

# Crear tabla detailed_audit si no existe
cursor.execute('''
    CREATE TABLE IF NOT EXISTS detailed_audit (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user TEXT NOT NULL,
        action TEXT NOT NULL,
        module TEXT NOT NULL,
        details TEXT,
        old_values TEXT,
        new_values TEXT,
        ip_address TEXT,
        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
''')

conn.commit()
print("OK - Tabla 'detailed_audit' creada exitosamente")

# Verificar que se creó
cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='detailed_audit'")
result = cursor.fetchone()
if result:
    print(f"OK - Confirmado: tabla '{result[0]}' existe en la base de datos")
    
    # Verificar estructura
    cursor.execute("PRAGMA table_info(detailed_audit)")
    print("\nColumnas de la tabla detailed_audit:")
    for row in cursor.fetchall():
        print(f"  {row[1]} ({row[2]})")
else:
    print("ERROR - La tabla no se creo correctamente")

conn.close()
