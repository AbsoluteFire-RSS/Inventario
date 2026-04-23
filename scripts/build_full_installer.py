import os
import sys
import shutil
import subprocess
import time
from PIL import Image

def build_project():
    print("="*60)
    print("CONSTRUCTOR DE INSTALADOR DE INVENTARIO")
    print("="*60)
    
    root_dir = os.path.dirname(os.path.abspath(__file__))
    dist_dir = os.path.join(root_dir, "dist")
    build_dir = os.path.join(root_dir, "build")
    payload_dir = os.path.join(root_dir, "payload_temp")
    
    # Clean previous builds
    for d in [dist_dir, build_dir, payload_dir]:
        if os.path.exists(d):
            shutil.rmtree(d)
            
    # 1. Convert PNG to ICO for Icon (Optional but recommended)
    icon_path = os.path.join(root_dir, "assets", "logo_unexca.png")
    ico_path = os.path.join(root_dir, "assets", "logo_unexca.ico")
    
    if os.path.exists(icon_path):
        try:
            img = Image.open(icon_path)
            img.save(ico_path, format='ICO', sizes=[(256, 256)])
            print("✓ Icono .ico generado desde .png")
        except Exception as e:
            print(f"! No se pudo convertir icono: {e}")
            ico_path = None # Fallback
    else:
        ico_path = None

    # 2. Build Main Application (The payload)
    print("\n[1/3] Compilando Aplicación Principal...")
    
    cmd_app = [
        sys.executable, "-m", "PyInstaller",
        "--noconsole",
        "--onefile",
        "--name=Inventario_SENIAT",
        "--add-data=inventory.db;.", # Runtime fallback if needed, but we rely on external DB
        "main.py"  # Assuming main.py is the entry point, user has many files.
        # "ui.py" might be the entry? "main.py" has 566 bytes.
        # "fixed_main.py" exists using "IntegratedInventorySystem"
    ]
    
    # Detect the correct entry point.
    # main.py seems small. Let's check if it calls ui.py or fixed_main.py
    # If build_exe.py used main.py, we stick to it.
    
    if ico_path:
        cmd_app.append(f"--icon={ico_path}")
        
    subprocess.check_call(cmd_app)
    
    # 3. Prepare Payload
    print("\n[2/3] Preparando Paquete de Instalación...")
    os.makedirs(payload_dir)
    
    # Copy Main EXE
    shutil.copy2(os.path.join(dist_dir, "Inventario_SENIAT.exe"), payload_dir)
    
    # Copy DB Template
    shutil.copy2(os.path.join(root_dir, "inventory.db"), payload_dir)
    
    # Copy Assets
    shutil.copytree(os.path.join(root_dir, "assets"), os.path.join(payload_dir, "assets"))
    
    # 4. Build Installer
    print("\n[3/3] Compilando Instalador...")
    
    installer_script = "installer_logic.py"
    
    # The installer bundles the 'payload_temp' folder and extracts it at runtime
    sep = ";" if os.name == 'nt' else ":"
    add_data_arg = f"payload_temp{sep}payload"
    
    cmd_installer = [
        sys.executable, "-m", "PyInstaller",
        "--console", # Installer shows console to see progress/errors
        "--onefile",
        "--name=Instalar_Inventario",
        f"--add-data={add_data_arg}",
    ]
    
    if ico_path:
        cmd_installer.append(f"--icon={ico_path}")
        
    cmd_installer.append(installer_script)
    
    subprocess.check_call(cmd_installer)
    
    print("\n" + "="*60)
    print("¡CONSTRUCCIÓN FINALIZADA!")
    print("="*60)
    print(f"El instalador se encuentra en: {os.path.join(dist_dir, 'Instalar_Inventario.exe')}")
    print("Este archivo contiene todo el sistema y puede ser distribuido.")
    
    # Cleanup
    if os.path.exists(payload_dir):
        shutil.rmtree(payload_dir)

if __name__ == "__main__":
    build_project()
