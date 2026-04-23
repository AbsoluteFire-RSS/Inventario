@echo off
chcp 65001 >nul
cls
echo ============================================================
echo 🚀 SUPER KIT DE INSTALACIÓN - PYTHON PROFESIONAL
echo ============================================================
echo Este script convertirá esta PC en un entorno de desarrollo
echo completo, instalando librerías esenciales y avanzadas.
echo ============================================================
echo.
pause

REM 1. Verificar Python
echo [1/5] Verificando instalación de Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo.
    echo ✗ ERROR: Python NO está instalado.
    echo Por favor instale Python 3.8+ desde https://www.python.org/
    echo Marque "Add Python to PATH" durante la instalación.
    echo.
    pause
    exit /b 1
)
echo ✓ Python detectado correctamente.
echo.

REM 2. Preparar pip
echo [2/5] Optimizando gestor de paquetes (pip)...
python -m pip install --upgrade pip >nul 2>&1
echo ✓ pip actualizado.
echo.

REM 3. Instalación Masiva
echo [3/5] Descargando e instalando el Super Kit de Librerías...
echo.
echo INSTALANDO CATEGORÍAS:
echo   - Núcleo del Proyecto (PyInstaller, QR, UI Moderna)
echo   - Ciencia de Datos (Pandas, Numpy, Matplotlib)
echo   - Automatización Office (Excel, Word)
echo   - Web y Redes (Requests, BeautifulSoup)
echo   - Seguridad y Sistema (Cryptography, Psutil)
echo.

if exist "requirements.txt" (
    echo Instalando desde requirements.txt...
    python -m pip install -r requirements.txt
    if errorlevel 1 (
        echo.
        echo ⚠ Algunos paquetes fallaron. Intentando instalación forzada...
        python -m pip install pyinstaller qrcode Pillow customtkinter numpy pandas matplotlib seaborn scipy openpyxl python-docx requests beautifulsoup4 psutil cryptography rich tqdm colorama python-dotenv
    )
) else (
    echo ✗ Error: requirements.txt no encontrado. Usando lista manual...
    python -m pip install pyinstaller qrcode Pillow customtkinter numpy pandas matplotlib seaborn scipy openpyxl python-docx requests beautifulsoup4 psutil cryptography rich tqdm colorama python-dotenv
)

echo.
echo [4/5] Verificando componentes críticos...
python -c "import PIL, qrcode, pandas, numpy, requests, cryptography; print('✓ Verificación de librerías críticas: EXITOSA')" || echo ✗ Error en verificación.

echo.
echo [5/5] Finalizando...
echo ============================================================
echo 🎉 ¡INSTALACIÓN COMPLETADA!
echo ============================================================
echo Esta PC ahora cuenta con un entorno de Python PROFESIONAL.
echo.
echo Puedes:
echo   1. Ejecutar el Inventario: INICIAR_SISTEMA.bat
echo   2. Compilar a .exe: COMPILAR.bat
echo   3. Programar cualquier cosa con las nuevas herramientas.
echo ============================================================
pause
