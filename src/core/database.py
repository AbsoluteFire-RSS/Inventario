import duckdb
import os
from datetime import datetime

"""
Módulo de Gestión de Base de Datos DuckDB
---------------------------------------
Este módulo encapsula todas las interacciones con la base de datos DuckDB.
Implementa el patrón Singleton para la conexión y métodos CRUD para las entidades principales:
- Usuarios (users)
- Activos (assets)
- Documentos (documents)
- Auditoría (audit_log)

Maneja la inicialización de tablas y secuencias.
"""

class DatabaseManager:
    """
    Gestor de conexiones y operaciones SQL hacia DuckDB.
    """
    def __init__(self, db_name="inventory.duckdb"):
        self.db_name = db_name
        self.conn = None
        self.cursor = None
        self.init_db()

    def connect(self):
        try:
            self.conn = duckdb.connect(self.db_name)
            self.cursor = self.conn.cursor()
            return True
        except Exception as e:
            print(f"Error conectando a DuckDB: {e}")
            return False

    def close(self):
        if self.conn:
            self.conn.close()

    def init_db(self):
        if self.connect():
            # Crear secuencias para emular AUTOINCREMENT
            self.cursor.execute("CREATE SEQUENCE IF NOT EXISTS seq_users;")
            self.cursor.execute("CREATE SEQUENCE IF NOT EXISTS seq_assets;")
            self.cursor.execute("CREATE SEQUENCE IF NOT EXISTS seq_docs;")
            self.cursor.execute("CREATE SEQUENCE IF NOT EXISTS seq_audit;")
            self.cursor.execute("CREATE SEQUENCE IF NOT EXISTS seq_minutes;")
            self.cursor.execute("CREATE SEQUENCE IF NOT EXISTS seq_images;")
            self.cursor.execute("CREATE SEQUENCE IF NOT EXISTS seq_detailed_audit;")

            # Tabla de Usuarios
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER DEFAULT nextval('seq_users') PRIMARY KEY,
                    username VARCHAR UNIQUE NOT NULL,
                    password_hash VARCHAR NOT NULL,
                    salt VARCHAR NOT NULL,
                    role VARCHAR NOT NULL DEFAULT 'Usuario',
                    first_name VARCHAR,
                    last_name VARCHAR,
                    id_number VARCHAR,
                    email VARCHAR,
                    phone VARCHAR,
                    department VARCHAR
                )
            ''')

            # Tabla de Activos
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS assets (
                    id INTEGER DEFAULT nextval('seq_assets') PRIMARY KEY,
                    asset_type VARCHAR NOT NULL,
                    brand VARCHAR NOT NULL,
                    model VARCHAR NOT NULL,
                    serial_number VARCHAR UNIQUE NOT NULL,
                    status VARCHAR NOT NULL,
                    location VARCHAR NOT NULL,
                    assigned_to VARCHAR,
                    acquisition_date DATE,
                    observations VARCHAR,
                    processor VARCHAR,
                    ram VARCHAR,
                    storage VARCHAR,
                    value DOUBLE DEFAULT 0.0,
                    iso_standard VARCHAR DEFAULT 'N/A',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')

            # Tabla de Documentos (Memos)
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS documents (
                    id INTEGER DEFAULT nextval('seq_docs') PRIMARY KEY,
                    memo_number VARCHAR NOT NULL,
                    memo_date DATE,
                    received_date DATE,
                    sender VARCHAR,
                    importance VARCHAR,
                    observations VARCHAR,
                    is_answered INTEGER DEFAULT 0,
                    pdf_path VARCHAR,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')

            # Tabla de Auditoría
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS audit_log (
                    id INTEGER DEFAULT nextval('seq_audit') PRIMARY KEY,
                    user VARCHAR,
                    action VARCHAR,
                    details VARCHAR,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Tabla de Actas
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS minutes (
                    id INTEGER DEFAULT nextval('seq_minutes') PRIMARY KEY,
                    number VARCHAR UNIQUE NOT NULL,
                    type VARCHAR NOT NULL,
                    date DATE NOT NULL,
                    responsible VARCHAR NOT NULL,
                    receiver VARCHAR NOT NULL,
                    department VARCHAR,
                    items VARCHAR,
                    status VARCHAR DEFAULT 'Activa',
                    pdf_path VARCHAR,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    created_by VARCHAR
                )
            ''')

            # Tabla de Imágenes de Activos
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS asset_images (
                    id INTEGER DEFAULT nextval('seq_images') PRIMARY KEY,
                    asset_id INTEGER NOT NULL,
                    path VARCHAR NOT NULL,
                    description VARCHAR,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY(asset_id) REFERENCES assets(id)
                )
            ''')

            # Tabla de auditoría detallada
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS detailed_audit (
                    id INTEGER DEFAULT nextval('seq_detailed_audit') PRIMARY KEY,
                    user VARCHAR,
                    action VARCHAR,
                    module VARCHAR,
                    details VARCHAR,
                    old_values VARCHAR,
                    new_values VARCHAR,
                    ip_address VARCHAR,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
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
            except Exception as e:
                print(f"Error ejecutando query DuckDB: {e}")
                return None
    
    def fetch_all(self, query, params=()):
        if self.connect():
            try:
                self.cursor.execute(query, params)
                result = self.cursor.fetchall()
                self.close()
                return result
            except Exception as e:
                print(f"Error fetching data DuckDB: {e}")
                self.close()
                return []
        return []

    def get_status_stats(self):
        try:
            res = self.fetch_all("SELECT status, COUNT(*) FROM assets GROUP BY status")
            return {r[0]: r[1] for r in res}
        except Exception:
            return {}

    def get_location_stats(self):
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
            except Exception as e:
                print(f"Error fetching data DuckDB: {e}")
                self.close()
                return None
        return None
