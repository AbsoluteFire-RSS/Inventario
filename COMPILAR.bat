@echo off
chcp 65001 >nul
echo ============================================================
echo COMPILADOR DE SISTEMA DE INVENTARIO SENIAT
echo ============================================================
echo.
echo Este script creará un archivo .exe del sistema
echo.
pause
echo.
python build_exe.py
echo.
echo ============================================================
echo PROCESO COMPLETADO
echo ============================================================
echo.
pause
