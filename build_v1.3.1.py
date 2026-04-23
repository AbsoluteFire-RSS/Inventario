import os
import sys
import shutil
import subprocess
from PIL import Image

def build_v1_3_1():
    print("="*60)
    print("SISTEMA DE INVENTARIO SENIAT - CONSTRUCTOR v1.3.1")
    print("="*60)
    
    root_dir = os.path.dirname(os.path.abspath(__file__))
    dist_dir = os.path.join(root_dir, "dist")
    build_dir = os.path.join(root_dir, "build")
    payload_dir = os.path.join(root_dir, "payload_v1.3.1")
    
    # Limpiar compilaciones anteriores
    for d in [dist_dir, build_dir, payload_dir]:
        if os.path.exists(d):
            print(f"Limpiando {os.path.basename(d)}...")
            shutil.rmtree(d)

    # 1. Preparar Icono
    ico_path = os.path.join(root_dir, "assets", "logo_unexca.ico")
    if not os.path.exists(ico_path):
        png_path = os.path.join(root_dir, "assets", "logo_unexca.png")
        if os.path.exists(png_path):
            try:
                img = Image.open(png_path)
                img.save(ico_path, format='ICO', sizes=[(256, 256)])
                print("✓ Icono generado.")
            except:
                ico_path = None
    
    # 2. Compilar Aplicación Principal (AUTO-EJECUTABLE PORTABLE)
    print("\n[1/2] Generando Inventario_SENIAT_v1.3.1.exe...")
    
    cmd_portable = [
        sys.executable, "-m", "PyInstaller",
        "--noconsole",
        "--onefile",
        "--name=Inventario_SENIAT_v1.3.1",
        "--add-data=assets;assets",
        "--add-data=inventory.db;.",
        "main.py"
    ]
    
    if ico_path:
        cmd_portable.append(f"--icon={ico_path}")
        
    subprocess.check_call(cmd_portable)
    print("✓ Ejecutable portable generado en dist/")

    # 3. Preparar e Iniciar Instalador
    print("\n[2/2] Generando Instalador_Inventario_v1.3.1.exe...")
    
    os.makedirs(payload_dir)
    # Copiar el binario recién creado al payload del instalador
    output_exe = os.path.join(dist_dir, "Inventario_SENIAT_v1.3.1.exe")
    shutil.copy2(output_exe, os.path.join(payload_dir, "Inventario_SENIAT.exe")) # Rename internal to generic
    shutil.copy2(os.path.join(root_dir, "inventory.db"), payload_dir)
    shutil.copytree(os.path.join(root_dir, "assets"), os.path.join(payload_dir, "assets"))

    # Compilar script de lógica de instalación
    cmd_installer = [
        sys.executable, "-m", "PyInstaller",
        "--console",
        "--onefile",
        "--name=Instalador_Inventario_v1.3.1",
        f"--add-data={payload_dir};payload",
    ]
    
    if ico_path:
        cmd_installer.append(f"--icon={ico_path}")
        
    cmd_installer.append("installer_logic.py")
    
    subprocess.check_call(cmd_installer)
    
    print("\n" + "="*60)
    print("¡PROCESO FINALIZADO EXITOSAMENTE!")
    print("="*60)
    print(f"Directorio de salida: {dist_dir}")
    print("1. Inventario_SENIAT_v1.3.1.exe (Portable)")
    print("2. Instalador_Inventario_v1.3.1.exe (Instalador)")

    # Limpiar temporales
    if os.path.exists(payload_dir):
        shutil.rmtree(payload_dir)

if __name__ == "__main__":
    build_v1_3_1()
