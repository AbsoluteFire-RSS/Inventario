import sqlite3
import os
from datetime import datetime

"""
Módulo de Gestión de Base de Datos SQLite
---------------------------------------
Este módulo encapsula todas las interacciones con la base de datos SQLite.
Implementa el patrón Singleton para la conexión y métodos CRUD para las entidades principales:
- Usuarios (users)
- Activos (assets)
- Documentos (documents)
- Auditoría (audit_log)

Maneja la inicialización de tablas y migraciones básicas.
"""

class DatabaseManager:
    """
    Gestor de conexiones y operaciones SQL.
    
    Provee métodos seguros para ejecutar consultas, manejar transacciones
    y garantizar la integridad referencial de los datos.
    """
    def __init__(self, db_name="inventory.db"):
        self.db_name = db_name
        self.conn = None
        self.cursor = None
        self.init_db()

    def connect(self):
        try:
            self.conn = sqlite3.connect(self.db_name)
            self.cursor = self.conn.cursor()
            return True
        except sqlite3.Error as e:
            print(f"Error conectando a la base de datos: {e}")
            return False

    def close(self):
        if self.conn:
            self.conn.close()

    def init_db(self):
        if self.connect():
            # Tabla de Usuarios
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE NOT NULL,
                    password_hash TEXT NOT NULL,
                    salt TEXT NOT NULL,
                    role TEXT NOT NULL DEFAULT 'Usuario'
                )
            ''')

            # Tabla de Activos
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS assets (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    asset_type TEXT NOT NULL,
                    brand TEXT NOT NULL,
                    model TEXT NOT NULL,
                    serial_number TEXT UNIQUE NOT NULL,
                    status TEXT NOT NULL,
                    location TEXT NOT NULL,
                    assigned_to TEXT,
                    acquisition_date DATE,
                    observations TEXT,
                    processor TEXT,
                    ram TEXT,
                    storage TEXT,
                    value REAL DEFAULT 0.0,
                    iso_standard TEXT DEFAULT 'N/A',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')

            # Tabla de Documentos (Memos)
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS documents (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    memo_number TEXT NOT NULL,
                    memo_date DATE,
                    received_date DATE,
                    sender TEXT,
                    importance TEXT,
                    observations TEXT,
                    is_answered INTEGER DEFAULT 0,
                    pdf_path TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')

            # Tabla de Auditoría
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS audit_log (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user TEXT,
                    action TEXT,
                    details TEXT,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Tabla de Actas
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS minutes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    number TEXT UNIQUE NOT NULL,
                    type TEXT NOT NULL,
                    date DATE NOT NULL,
                    responsible TEXT NOT NULL,
                    receiver TEXT NOT NULL,
                    department TEXT,
                    items TEXT,
                    status TEXT DEFAULT 'Activa',
                    pdf_path TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    created_by TEXT
                )
            ''')

            # Tabla de Imágenes de Activos
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS asset_images (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    asset_id INTEGER NOT NULL,
                    path TEXT NOT NULL,
                    description TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY(asset_id) REFERENCES assets(id)
                )
            ''')

            
            # Migración: Verificar si faltan columnas (para BD existentes)
            self.cursor.execute("PRAGMA table_info(assets)")
            columns = [info[1] for info in self.cursor.fetchall()]
            
            new_columns = {
                "processor": "TEXT",
                "ram": "TEXT", 
                "storage": "TEXT",
                "value": "REAL DEFAULT 0.0",
                "iso_standard": "TEXT DEFAULT 'N/A'"
            }
            
            for col, dtype in new_columns.items():
                if col not in columns:
                    print(f"Migrando base de datos (assets): Agregando columna {col}...")
                    try:
                        self.cursor.execute(f"ALTER TABLE assets ADD COLUMN {col} {dtype}")
                    except sqlite3.Error as e:
                        print(f"Error agregando columna {col}: {e}")

            # Migración para la tabla de documentos
            self.cursor.execute("PRAGMA table_info(documents)")
            doc_columns = [info[1] for info in self.cursor.fetchall()]
            
            if "is_answered" not in doc_columns:
                print("Migrando base de datos (documents): Agregando columna is_answered...")
                try:
                    self.cursor.execute("ALTER TABLE documents ADD COLUMN is_answered INTEGER DEFAULT 0")
                except sqlite3.Error as e:
                    print(f"Error agregando columna is_answered: {e}")
            
            if "pdf_path" not in doc_columns:
                print("Migrando base de datos (documents): Agregando columna pdf_path...")
                try:
                    self.cursor.execute("ALTER TABLE documents ADD COLUMN pdf_path TEXT")
                except sqlite3.Error as e:
                    print(f"Error agregando columna pdf_path: {e}")

            # Migración para la tabla de usuarios - campos adicionales
            self.cursor.execute("PRAGMA table_info(users)")
            user_columns = [info[1] for info in self.cursor.fetchall()]
            
            user_new_columns = {
                "first_name": "TEXT",
                "last_name": "TEXT",
                "id_number": "TEXT",
                "email": "TEXT",
                "phone": "TEXT",
                "department": "TEXT"
            }
            
            for col, dtype in user_new_columns.items():
                if col not in user_columns:
                    print(f"Migrando base de datos (users): Agregando columna {col}...")
                    try:
                        self.cursor.execute(f"ALTER TABLE users ADD COLUMN {col} {dtype}")
                    except sqlite3.Error as e:
                        print(f"Error agregando columna {col}: {e}")

            # Migración para crear tabla de imágenes si no existe (para usuarios que ya corrieron el código antes)
            self.cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='asset_images'")
            if not self.cursor.fetchone():
                print("Creando tabla asset_images faltante...")
                self.cursor.execute('''
                    CREATE TABLE IF NOT EXISTS asset_images (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        asset_id INTEGER NOT NULL,
                        path TEXT NOT NULL,
                        description TEXT,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        FOREIGN KEY(asset_id) REFERENCES assets(id)
                    )
                ''')

            self.conn.commit()
            self.close()

    def execute_query(self, query, params=()):
        if self.connect():
            try:
                self.cursor.execute(query, params)
                self.conn.commit()
                return self.cursor
            except sqlite3.Error as e:
                print(f"Error ejecutando query: {e}")
                return None
            # Note: Connection is left open for fetching if needed, or caller handles it.
            # Ideally for simple implementation we close or manage via context manager
            # but here we follow a simple pattern.
    
    def fetch_all(self, query, params=()):
        if self.connect():
            try:
                self.cursor.execute(query, params)
                result = self.cursor.fetchall()
                self.close()
                return result
            except Exception as e:
                print(f"Error fetching data: {e}")
                self.close()
                return []
        return []

    def get_status_stats(self):
        """Returns dict {status: count}"""
        try:
            res = self.fetch_all("SELECT status, COUNT(*) FROM assets GROUP BY status")
            return {r[0]: r[1] for r in res}
        except Exception:
            return {}

    def get_location_stats(self):
        """Returns dict {location: count}"""
        try:
            res = self.fetch_all("SELECT location, COUNT(*) FROM assets GROUP BY location")
            return {r[0]: r[1] for r in res}
        except Exception:
            return {}

    def fetch_one(self, query, params=()):
        if self.connect():
            try:
                self.cursor.execute(query, params)
                result = self.cursor.fetchone()
                self.close()
                return result
            except sqlite3.Error as e:
                print(f"Error fetching data: {e}")
                self.close()
                return None
        return None
