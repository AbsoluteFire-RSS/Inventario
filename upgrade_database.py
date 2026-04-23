import sqlite3
import os

def upgrade_database_schema():
    """Actualizar esquema de base de datos para nuevas funcionalidades"""
    conn = sqlite3.connect('inventory.db')
    cursor = conn.cursor()
    
    try:
        # Verificar tabla actual de users
        cursor.execute("PRAGMA table_info(users)")
        user_columns = [column[1] for column in cursor.fetchall()]
        
        print("Columnas actuales de users:", user_columns)
        
        # Agregar columnas adicionales a users si no existen
        new_user_columns = [
            ("first_name", "TEXT"),
            ("last_name", "TEXT"), 
            ("id_number", "TEXT"),
            ("email", "TEXT"),
            ("phone", "TEXT"),
            ("department", "TEXT")
        ]
        
        for column_name, column_type in new_user_columns:
            if column_name not in user_columns:
                print(f"Agregando columna '{column_name}' a tabla users...")
                cursor.execute(f"ALTER TABLE users ADD COLUMN {column_name} {column_type}")
        
        # Agregar columna acquisition_date si no existe en assets
        cursor.execute("PRAGMA table_info(assets)")
        asset_columns = [column[1] for column in cursor.fetchall()]
        
        if 'acquisition_date' not in asset_columns:
            print("Agregando columna 'acquisition_date' a tabla assets...")
            cursor.execute("ALTER TABLE assets ADD COLUMN acquisition_date DATE")
        
        # Crear tabla para imágenes de activos
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS asset_images (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                asset_id INTEGER NOT NULL,
                image_path TEXT NOT NULL,
                image_description TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                created_by TEXT,
                FOREIGN KEY (asset_id) REFERENCES assets (id) ON DELETE CASCADE
            )
        ''')
        
        # Crear tabla de auditoría detallada si no existe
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
        
        # Crear directorios para almacenamiento
        directories = ['asset_images', 'qr_codes', 'excel_imports', 'audit_exports']
        for directory in directories:
            if not os.path.exists(directory):
                os.makedirs(directory)
                print(f"Directorio creado: {directory}")
        
        conn.commit()
        print("Base de datos actualizada exitosamente")
        
    except Exception as e:
        print(f"Error actualizando base de datos: {e}")
        conn.rollback()
        raise
    finally:
        conn.close()

if __name__ == "__main__":
    upgrade_database_schema()