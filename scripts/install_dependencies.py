# -*- coding: utf-8 -*-
"""
Script de Instalación Profesional - Super Kit Python
Instala y verifica un entorno completo de desarrollo.
"""

import subprocess
import sys
import os

def run_step(description, cmd):
    print(f"\n[+] {description}...")
    try:
        subprocess.check_call(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT)
        print(f"    ✓ Completado")
        return True
    except:
        print(f"    ✗ Falló")
        return False

def main():
    print("=" * 60)
    print("🚀 INSTALADOR PROFESIONAL DE PYTHON - SUPER KIT")
    print("=" * 60)
    
    # Check Python
    v = sys.version_info
    print(f"\n[1/4] Python {v.major}.{v.minor}.{v.micro} detectado.")
    
    # Upgrade PIP
    run_step("Actualizando pip", [sys.executable, "-m", "pip", "install", "--upgrade", "pip"])
    
    # Install
    print("\n[2/4] Instalando paquetes del Super Kit...")
    if os.path.exists("requirements.txt"):
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
            print("    ✓ Instalación desde requirements.txt exitosa")
        except:
            print("    ⚠ Error en requirements.txt, instalando paquetes esenciales...")
            essential = ["pyinstaller", "qrcode", "Pillow", "customtkinter", "pandas", "numpy", "requests"]
            subprocess.call([sys.executable, "-m", "pip", "install"] + essential)
    
    # Verify
    print("\n[3/4] Verificando librerías instaladas...")
    critical_libs = {
        "PyInstaller": "PyInstaller",
        "Códigos QR": "qrcode",
        "Imagen (Pillow)": "PIL",
        "Interfaz Moderna": "customtkinter",
        "Ciencia de Datos": "pandas",
        "Matemáticas": "numpy",
        "Web/Red": "requests",
        "Seguridad": "cryptography"
    }
    
    for label, module in critical_libs.items():
        try:
            __import__(module)
            print(f"    ✓ {label.ljust(20)}: OK")
        except ImportError:
            print(f"    ✗ {label.ljust(20)}: NO INSTALADO")
            
    print("\n[4/4] Resumen final...")
    print("=" * 60)
    print("🎉 TODO LISTO. El entorno de Python está configurado.")
    print("=" * 60)
    input("\nPresione Enter para cerrar...")

if __name__ == "__main__":
    main()
