import sqlite3
import random
from datetime import datetime, timedelta
from database import DatabaseManager

def seed_data():
    db = DatabaseManager()
    print("Iniciando carga de datos aleatorios...")

    # Listas para datos aleatorios
    remitentes = ["División de Operaciones", "Dirección General", "Soporte Técnico", "Recursos Humanos", "Administración", "Control de Bienes"]
    importancias = ["Baja", "Media", "Alta", "Urgente"]
    tipos_acta = ["Entrega", "Salida", "Entrada", "Transferencia", "Donación"]
    responsables = ["Juan Pérez", "María Rodríguez", "Carlos López", "Ana García", "Luis Martínez", "Elena Torres"]
    departamentos = ["Sistemas", "Contabilidad", "Auditoría", "Logística", "Despacho", "Tecnología"]
    observaciones = ["Trámite regular", "Pendiente por revisión", "Aprobado por jefatura", "Documento enviado vía correo", "Requerido para auditoría"]
    items_acta = ["Laptop Core i7", "Monitor 24 pulg", "Teclado Mecánico", "Mouse Ergonómico", "Smartphone Xiaomi", "Impresora Láser"]

    # Generar 50 Documentos (Memos)
    print("Generando 50 documentos...")
    for i in range(1, 51):
        memo_num = f"SN-MEMO-{datetime.now().year}-{random.randint(1000, 9999)}"
        memo_date = (datetime.now() - timedelta(days=random.randint(0, 365))).strftime("%Y-%m-%d")
        received_date = (datetime.strptime(memo_date, "%Y-%m-%d") + timedelta(days=random.randint(0, 3))).strftime("%Y-%m-%d")
        
        db.execute_query("""
            INSERT INTO documents (memo_number, memo_date, received_date, sender, importance, observations, is_answered)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            memo_num, memo_date, received_date, 
            random.choice(remitentes), 
            random.choice(importancias), 
            random.choice(observaciones),
            random.choice([0, 1])
        ))

    # Generar 50 Actas (Minutes)
    print("Generando 50 actas...")
    for i in range(1, 51):
        acta_num = f"ACTA-{2026}-{random.randint(10000, 99999)}"
        # Verificar que no exista por el UNIQUE
        while db.fetch_one("SELECT id FROM minutes WHERE number = ?", (acta_num,)):
            acta_num = f"ACTA-{2026}-{random.randint(10000, 99999)}"
            
        acta_date = (datetime.now() - timedelta(days=random.randint(0, 365))).strftime("%Y-%m-%d")
        
        db.execute_query("""
            INSERT INTO minutes (number, type, date, responsible, receiver, department, items, status, created_by)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            acta_num,
            random.choice(tipos_acta),
            acta_date,
            random.choice(responsables),
            random.choice(responsables),
            random.choice(departamentos),
            f"{random.choice(items_acta)}, {random.choice(items_acta)}",
            random.choice(["Activa", "Cerrada", "Pendiente"]),
            "Admin"
        ))

def seed_assets_100():
    db = DatabaseManager()
    print("Limpiando activos existentes para seeding exacto...")
    db.execute_query("DELETE FROM assets")
    
    print("Generando 100 bienes adicionales (50 históricos, 50 recientes)...")
    
    tipos = ["Laptop", "Monitor", "Teclado", "Mouse", "Smartphone", "Impresora", "Servidor", "Tablet", "Computadora de Escritorio"]
    marcas = ["HP", "Dell", "Lenovo", "Apple", "Logitech", "Epson", "Cisco", "Samsung"]
    modelos = ["Pro", "Elite", "Series X", "Ultra", "V15", "G7", "ThinkPad"]
    ubicaciones = ["Piso 1 - Sistemas", "Piso 2 - Administración", "Piso 3 - Auditoría", "Planta Baaja - Taquillas", "Sede Central - Caracas"]
    estados = ["Operativo", "Dañado", "En reparación", "Desincorporado"]

    for i in range(100):
        tipo = random.choice(tipos)
        marca = random.choice(marcas)
        modelo = random.choice(modelos)
        ubicacion = random.choice(ubicaciones)
        estado = random.choice(estados)
        valor = round(random.uniform(50.0, 5000.0), 2)
        
        # 50 Históricos (2021-2024), 50 Recientes (2025-2026)
        if i < 50:
            dias_atras = random.randint(400, 1500) # Históricos
        else:
            dias_atras = random.randint(0, 399)    # Recientes
            
        fecha_acq = (datetime.now() - timedelta(days=dias_atras)).strftime("%Y-%m-%d")
        
        db.execute_query("""
            INSERT INTO assets (asset_type, brand, model, serial_number, 
                              location, status, value, acquisition_date, observations)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            tipo, marca, modelo, 
            f"SN-{random.randint(100000, 999999)}-{i}",  # Evitar colisión UNIQUE
            ubicacion, estado, valor, fecha_acq,
            f"Bien de prueba {'histórico' if i < 50 else 'reciente'}."
        ))

    print("¡100 bienes insertados correctamente!")

if __name__ == "__main__":
    seed_assets_100()
