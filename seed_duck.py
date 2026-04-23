import os
import sys

# Permitir importar desde src
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.core.database import DatabaseManager
from src.core.auth import AuthManager

def seed():
    print("Conectando a DuckDB para inyectar datos semilla...")
    db = DatabaseManager()
    auth = AuthManager(db)
    
    # 1. Crear usuarios de prueba 
    print("Creando Usuarios...")
    auth.create_user("admin", "admin123", "Administrador")
    auth.create_user("tecnico1", "tec123", "Tecnico")
    auth.create_user("operario1", "ope123", "Usuario")
    
    # 2. Activos
    print("Creando Activos...")
    db.execute_query("""
        INSERT INTO assets (asset_type, brand, model, serial_number, status, location, assigned_to, value, iso_standard) 
        VALUES ('Laptop', 'Dell', 'Latitude 5000', 'DELL-1234', 'Operativo', 'Piso 1 - Sistemas', 'admin', 1200.00, 'ISO 27001 (Seguridad)')
    """)
    db.execute_query("""
        INSERT INTO assets (asset_type, brand, model, serial_number, status, location, assigned_to, value, iso_standard) 
        VALUES ('Servidor', 'HP', 'Proliant', 'HP-9999', 'Operativo', 'Data Center', 'tecnico1', 5000.00, 'ISO 27001 (Seguridad)')
    """)
    db.execute_query("""
        INSERT INTO assets (asset_type, brand, model, serial_number, status, location, assigned_to, value, iso_standard) 
        VALUES ('Monitor', 'Samsung', '24inch', 'SAM-4567', 'Dañado', 'Depósito', 'operario1', 150.00, 'ISO 14001 (Ambiente)')
    """)
    
    # 3. Documentos
    print("Creando Documentos...")
    db.execute_query("""
        INSERT INTO documents (memo_number, sender, observations, is_answered) 
        VALUES ('MEMO-001', 'Gerencia', 'Documento de prueba inicial', 0)
    """)
    db.execute_query("""
        INSERT INTO documents (memo_number, sender, observations, is_answered) 
        VALUES ('MEMO-002', 'RRHH', 'Solicitud de equipos nuevos', 1)
    """)
    db.execute_query("""
        INSERT INTO documents (memo_number, sender, observations, is_answered) 
        VALUES ('MEMO-003', 'Contabilidad', 'Auditoria anual TI', 0)
    """)
    
    # 4. Actas
    print("Creando Actas...")
    db.execute_query("""
        INSERT INTO minutes (number, type, date, responsible, receiver, items, status) 
        VALUES ('ACTA-2026-001', 'Entrega', '2026-04-17', 'admin', 'tecnico1', 'Entrega laptop Dell', 'Cerrada')
    """)
    db.execute_query("""
        INSERT INTO minutes (number, type, date, responsible, receiver, items, status) 
        VALUES ('ACTA-2026-002', 'Salida', '2026-04-17', 'tecnico1', 'operario1', 'Salida monitor Samsung', 'Activa')
    """)
    db.execute_query("""
        INSERT INTO minutes (number, type, date, responsible, receiver, items, status) 
        VALUES ('ACTA-2026-003', 'Entrada', '2026-04-17', 'operario1', 'admin', 'Devolucion de servidor HP por reemplazo', 'Activa')
    """)
    
    print("¡Inicialización de la Base de Datos DuckDB completada exitosamente!")
    
if __name__ == "__main__":
    seed()
