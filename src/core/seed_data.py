import random
import datetime

def populate_if_empty(db):
    # Verificar si ya hay datos
    asset_count = db.fetch_all("SELECT COUNT(*) FROM assets")[0][0]
    doc_count = db.fetch_all("SELECT COUNT(*) FROM documents")[0][0]

    if asset_count == 0:
        print("Base de datos de activos vacía. Cargando 50 bienes modernos...")
        
        types_models = {
            "Computadora de Escritorio": ["Dell OptiPlex 7090", "HP EliteDesk 800 G6", "Lenovo ThinkCentre M70q", "Mac Mini M2"],
            "Laptop": ["MacBook Pro M3", "Dell XPS 15", "HP Spectre x360", "Lenovo ThinkPad X1 Carbon", "ASUS Zenbook S 13"],
            "Servidor": ["PowerEdge R750", "ProLiant DL380 Gen10", "System x3650 M5"],
            "Smartphone": ["iPhone 15 Pro", "Samsung Galaxy S24 Ultra", "Google Pixel 8 Pro", "Xiaomi 14 Ultra"],
            "Tablet": ["iPad Pro 12.9", "Samsung Galaxy Tab S9", "Surface Pro 9"]
        }
        
        locations = ["Piso 1 - Sistemas", "Piso 2 - Administración", "Piso 3 - Auditoría", "Planta Baja - Taquillas", "Sede Central - Caracas"]
        statuses = ["Operativo", "Dañado", "En reparación", "Nuevo"]
        
        for i in range(1, 51):
            a_type = random.choice(list(types_models.keys()))
            model = random.choice(types_models[a_type])
            brand = model.split()[0]
            serial = f"SN-{random.randint(10000, 99999)}-{i:02d}"
            status = random.choice(statuses)
            location = random.choice(locations)
            
            # Specs aleatorias para PCs/Laptops
            processor = random.choice(["Intel i7-13700", "Intel i9-14900K", "Apple M3 Pro", "AMD Ryzen 9 7900X"]) if "Laptop" in a_type or "Escritorio" in a_type else "N/A"
            ram = random.choice(["16GB", "32GB", "64GB"]) if processor != "N/A" else "N/A"
            storage = random.choice(["512GB SSD", "1TB NVMe", "2TB NVMe"]) if processor != "N/A" else "N/A"
            
            value = round(random.uniform(500, 3500), 2)
            
            # Asignar ISO lógica
            if a_type in ["Servidor", "Computadora de Escritorio", "Laptop"]:
                iso = "ISO 27001 (Seguridad)"
            elif a_type in ["Smartphone", "Tablet"]:
                iso = random.choice(["ISO 9001 (Calidad)", "ISO 14001 (Ambiente)"])
            else:
                iso = "ISO 9001 (Calidad)"

            query = '''INSERT INTO assets (asset_type, brand, model, serial_number, status, location, 
                        assigned_to, acquisition_date, observations, processor, ram, storage, value, iso_standard)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)'''
            params = (a_type, brand, model, serial, status, location, 
                      f"Usuario_{random.randint(1, 10)}", datetime.date.today().strftime("%Y-%m-%d"), "Carga inicial automatizada",
                      processor, ram, storage, value, iso)
            db.execute_query(query, params)

    if doc_count == 0:
        print("Base de datos de documentos vacía. Cargando 20 memos de prueba...")
        senders = ["División TIC", "RRHH", "Gerencia General", "Auditoría Interna", "Seguridad IT"]
        importances = ["Alta", "Media", "Normal"]
        
        current_year = datetime.date.today().year
        for i in range(1, 21):
            memo_num = f"MEMO-{current_year}-{i:03d}"
            # Fechas en los últimos meses del año actual/anterior
            # Simplificamos: últimos 5 meses
            month = (datetime.date.today().month - random.randint(0, 4))
            if month <= 0:
                month += 12
                y = current_year - 1
            else:
                y = current_year
                
            day = random.randint(1, 28)
            m_date = f"{y}-{month:02d}-{day:02d}"
            r_date = f"{y}-{month:02d}-{(day+1):02d}"
            
            sender = random.choice(senders)
            imp = random.choice(importances)
            is_ans = random.choice([0, 1])
            obs = f"Asunto relacionado con protocolo {random.randint(100, 999)}"
            
            query = "INSERT INTO documents (memo_number, memo_date, received_date, sender, importance, observations, is_answered) VALUES (?, ?, ?, ?, ?, ?, ?)"
            db.execute_query(query, (memo_num, m_date, r_date, sender, imp, obs, is_ans))

    print("Carga de datos iniciales expandidos completada.")
