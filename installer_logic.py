import os
import sys
import shutil
import ctypes
from pathlib import Path

def get_resource_path(relative_path):
    """ Get absolute path to resource, works for dev and for PyInstaller """
    try:
        # PyInstaller creates a temp folder and stores path in _MEIPASS
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")

    return os.path.join(base_path, relative_path)

def create_shortcut(target_path, shortcut_path, icon_path=None, work_dir=None):
    """ Create Windows Shortcut using VBScript to avoid dependencies """
    vbs_script = f"""
    Set oWS = WScript.CreateObject("WScript.Shell")
    sLinkFile = "{shortcut_path}"
    Set oLink = oWS.CreateShortcut(sLinkFile)
    oLink.TargetPath = "{target_path}"
    """
    
    if work_dir:
        vbs_script += f'oLink.WorkingDirectory = "{work_dir}"\n'
    
    if icon_path and os.path.exists(icon_path):
        # Windows shortcuts prefer .ico, .exe, .dll. 
        # If png is passed, it might not work, but we try if it's an ico or exe.
        if icon_path.lower().endswith('.ico') or icon_path.lower().endswith('.exe'):
            vbs_script += f'oLink.IconLocation = "{icon_path}"\n'
    
    vbs_script += "oLink.Save"
    
    vbs_path = os.path.join(os.environ['TEMP'], "create_shortcut.vbs")
    with open(vbs_path, "w") as f:
        f.write(vbs_script)
        
    os.system(f'cscript /nologo "{vbs_path}"')
    if os.path.exists(vbs_path):
        os.remove(vbs_path)

def install():
    print("="*60)
    print("INSTALADOR SISTEMA DE INVENTARIO SENIAT")
    print("="*60)
    
    # 1. Define Paths
    user_data_dir = os.environ.get('LOCALAPPDATA') # C:\Users\Use\AppData\Local
    if not user_data_dir:
        user_data_dir = os.path.expanduser('~\\AppData\\Local')
        
    install_dir = os.path.join(user_data_dir, "Inventario")
    payload_dir = get_resource_path("payload")
    
    print(f"\nInstalando en: {install_dir}...")
    
    # 2. Create Directory
    if not os.path.exists(install_dir):
        os.makedirs(install_dir)
        print("✓ Directorio creado")
        
    # 3. Copy Files
    # We expect 'payload' folder to contain: Inventario_SENIAT.exe, inventory.db, assets/
    
    # Copy Executable
    exe_name = "Inventario_SENIAT.exe"
    src_exe = os.path.join(payload_dir, exe_name)
    dst_exe = os.path.join(install_dir, exe_name)
    
    if os.path.exists(src_exe):
        shutil.copy2(src_exe, dst_exe)
        print(f"✓ Ejecutable copiado: {exe_name}")
    else:
        print(f"✗ ERROR: No se encontró {exe_name} en el paquete de instalación.")
        input("Presione Enter para salir...")
        return

    # Copy Database (Safe)
    db_name = "inventory.db"
    src_db = os.path.join(payload_dir, db_name)
    dst_db = os.path.join(install_dir, db_name)
    
    if os.path.exists(dst_db):
        print(f"! La base de datos ya existe. No se sobrescribirá para proteger sus datos.")
    elif os.path.exists(src_db):
        shutil.copy2(src_db, dst_db)
        print(f"✓ Base de datos inicial creada")
        
    # Copy Assets folder
    src_assets = os.path.join(payload_dir, "assets")
    dst_assets = os.path.join(install_dir, "assets")
    
    if os.path.exists(src_assets):
        if os.path.exists(dst_assets):
            try:
                shutil.rmtree(dst_assets) # Update assets
            except:
                pass
        shutil.copytree(src_assets, dst_assets, dirs_exist_ok=True)
        print("✓ Carpeta de recursos (assets) actualizada")
        
    # Create subdirs
    os.makedirs(os.path.join(install_dir, "actas_pdfs"), exist_ok=True)
    os.makedirs(os.path.join(install_dir, "qr_codes"), exist_ok=True)
    
    # 4. Create Desktop Shortcut
    desktop = os.path.join(os.path.expanduser("~"), "Desktop")
    shortcut_path = os.path.join(desktop, "Inventario UNEXCA.lnk")
    
    # Icon selection: Prefer .ico in assets, else Executable itself
    icon_path = dst_exe # Default to EXE
    
    # Check for specific icon
    possible_ico = os.path.join(dst_assets, "logo_unexca.ico")
    if os.path.exists(possible_ico):
        icon_path = possible_ico
    
    create_shortcut(dst_exe, shortcut_path, icon_path, install_dir)
    print(f"✓ Acceso directo creado en el Escritorio")

    # 5. Create Start Menu Shortcut
    start_menu = os.path.join(os.environ['APPDATA'], "Microsoft", "Windows", "Start Menu", "Programs")
    start_shortcut_path = os.path.join(start_menu, "Inventario UNEXCA.lnk")
    
    try:
        create_shortcut(dst_exe, start_shortcut_path, icon_path, install_dir)
        print(f"✓ Acceso directo creado en el Menú Inicio")
    except Exception as e:
        print(f"! No se pudo crear acceso en Menú Inicio: {e}")
    
    print("\n" + "="*60)
    print("¡INSTALACIÓN COMPLETADA EXITOSAMENTE!")
    print("="*60)
    print(f"Ubicación: {install_dir}")
    print("Puede iniciar el programa desde el acceso directo en el Escritorio.")
    print()
    input("Presione Enter para finalizar...")

if __name__ == "__main__":
    try:
        install()
    except Exception as e:
        print(f"\nERROR CRÍTICO: {e}")
        import traceback
        traceback.print_exc()
        input("Presione Enter para salir...")
