# -*- coding: utf-8 -*-
"""
Script de compilación para crear ejecutable del Sistema de Inventario SENIAT
Ejecutar este script para generar el archivo .exe
"""

import os
import sys
import shutil
import subprocess

def main():
    print("=" * 60)
    print("COMPILADOR DE SISTEMA DE INVENTARIO SENIAT")
    print("=" * 60)
    print()
    
    # Verificar que PyInstaller esté instalado
    try:
        import PyInstaller
        print("✓ PyInstaller encontrado")
    except ImportError:
        print("✗ PyInstaller no está instalado")
        print("Instalando PyInstaller...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])
        print("✓ PyInstaller instalado correctamente")
    
    print()
    print("Iniciando compilación...")
    print()
    
    # Limpiar compilaciones anteriores
    if os.path.exists("build"):
        shutil.rmtree("build")
        print("✓ Carpeta 'build' limpiada")
    
    if os.path.exists("dist"):
        shutil.rmtree("dist")
        print("✓ Carpeta 'dist' limpiada")
    
    if os.path.exists("Inventario_SENIAT.spec"):
        os.remove("Inventario_SENIAT.spec")
        print("✓ Archivo .spec anterior eliminado")
    
    print()
    
    # Comando de PyInstaller
    cmd = [
        "pyinstaller",
        "--noconsole",              # Sin ventana de consola
        "--onefile",                # Un solo archivo .exe
        "--name=Inventario_SENIAT", # Nombre del ejecutable
        "--add-data=inventory.db;.", # Incluir base de datos
        "main.py"
    ]
    
    print("Ejecutando PyInstaller...")
    print(f"Comando: {' '.join(cmd)}")
    print()
    
    try:
        subprocess.check_call(cmd)
        print()
        print("=" * 60)
        print("✓ COMPILACIÓN EXITOSA")
        print("=" * 60)
        print()
        print("El archivo ejecutable se encuentra en:")
        print(f"  → dist\\Inventario_SENIAT.exe")
        print()
        print("IMPORTANTE:")
        print("  1. Copia el archivo .exe a una carpeta nueva")
        print("  2. Asegúrate de que inventory.db esté en la misma carpeta")
        print("  3. Las carpetas actas_pdfs/ y qr_codes/ se crearán automáticamente")
        print()
        
    except subprocess.CalledProcessError as e:
        print()
        print("=" * 60)
        print("✗ ERROR EN LA COMPILACIÓN")
        print("=" * 60)
        print(f"Error: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
