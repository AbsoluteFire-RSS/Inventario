import duckdb
import qrcode
from PIL import Image
import os

def update_database_schema():
    """Actualizar esquema de la base de datos para agregar QR codes"""
    conn = duckdb.connect('inventory.duckdb')
    cursor = conn.cursor()
    
    try:
        # Agregar columna QR code si no existe
        cursor.execute("PRAGMA table_info(assets)")
        columns = [column[1] for column in cursor.fetchall()]
        
        if 'qr_code' not in columns:
            print("Agregando columna 'qr_code' a la tabla assets...")
            cursor.execute("ALTER TABLE assets ADD COLUMN qr_code TEXT")
            print("Columna 'qr_code' agregada exitosamente")
        
        conn.commit()
        
    except Exception as e:
        print(f"Error actualizando la base de datos: {e}")
        conn.rollback()
    finally:
        conn.close()

def generate_qr_codes_for_existing_assets():
    """Generar códigos QR para todos los activos existentes"""
    conn = duckdb.connect('inventory.duckdb')
    cursor = conn.cursor()
    
    try:
        # Crear directorio para QR codes si no existe
        qr_dir = "qr_codes"
        if not os.path.exists(qr_dir):
            os.makedirs(qr_dir)
        
        # Obtener todos los activos sin QR code
        cursor.execute("SELECT id, serial_number FROM assets WHERE qr_code IS NULL OR qr_code = ''")
        assets = cursor.fetchall()
        
        print(f"Generando QR codes para {len(assets)} activos...")
        
        for asset_id, serial in assets:
            # Generar datos para el QR
            qr_data = f"ASSET-{asset_id}-{serial}"
            qr_filename = f"qr_{asset_id}_{serial.replace('/', '_')}.png"
            qr_path = os.path.join(qr_dir, qr_filename)
            
            # Generar QR code
            qr = qrcode.QRCode(
                version=1,
                error_correction=qrcode.ERROR_CORRECT_L,
                box_size=10,
                border=2,
            )
            qr.add_data(qr_data)
            qr.make(fit=True)
            
            # Crear imagen y guardar
            img = qr.make_image(fill_color="black", back_color="white")
            with open(qr_path, 'wb') as f:
                img.save(f)
            
            # Actualizar base de datos
            cursor.execute("UPDATE assets SET qr_code = ? WHERE id = ?", (qr_path, asset_id))
            
            print(f"QR generado para ID {asset_id}: {serial}")
        
        conn.commit()
        print(f"{len(assets)} códigos QR generados exitosamente")
        
    except Exception as e:
        print(f"Error generando QR codes: {e}")
        conn.rollback()
    finally:
        conn.close()

def generate_qr_for_asset(asset_id, serial):
    """Generar QR code para un activo específico"""
    qr_dir = "qr_codes"
    if not os.path.exists(qr_dir):
        os.makedirs(qr_dir)
    
    qr_data = f"ASSET-{asset_id}-{serial}"
    qr_filename = f"qr_{asset_id}_{serial.replace('/', '_')}.png"
    qr_path = os.path.join(qr_dir, qr_filename)
    
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.ERROR_CORRECT_L,
        box_size=10,
        border=2,
    )
    qr.add_data(qr_data)
    qr.make(fit=True)
    
    img = qr.make_image(fill_color="black", back_color="white")
    with open(qr_path, 'wb') as f:
        img.save(f)
    
    return qr_path

if __name__ == "__main__":
    update_database_schema()
    generate_qr_codes_for_existing_assets()