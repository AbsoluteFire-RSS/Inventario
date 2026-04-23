@echo off
chcp 65001 >nul
cls
echo ============================================================
echo SISTEMA DE INVENTARIO SENIAT
echo Iniciando aplicación...
echo ============================================================
echo.

REM Verificar si Python está instalado
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python no está instalado en este sistema
    echo.
    echo Por favor instale Python 3.8 o superior desde:
    echo https://www.python.org/downloads/
    echo.
    pause
    exit /b 1
)

REM Verificar si existe main.py
if not exist "main.py" (
    echo ERROR: No se encuentra el archivo main.py
    echo Asegúrese de estar en la carpeta correcta del proyecto
    echo.
    pause
    exit /b 1
)

REM Ejecutar la aplicación
python main.py

REM Si hay error al ejecutar
if errorlevel 1 (
    echo.
    echo ============================================================
    echo ERROR: La aplicación se cerró con errores
    echo ============================================================
    echo.
    echo Posibles soluciones:
    echo 1. Instalar dependencias: pip install -r requirements.txt
    echo 2. Verificar que inventory.db exista
    echo 3. Revisar permisos de carpeta
    echo.
    pause
)
