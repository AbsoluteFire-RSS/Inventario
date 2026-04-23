# Análisis del Sistema Integral de Gestión TIC (Inventario SENIAT)

Este documento detalla la arquitectura, módulos principales, y funcionamiento del Sistema de Inventario refactorizado y limpiado. La aplicación original pasó por una reestructuración de "Clean Architecture" para agrupar por dominios los múltiples scripts acumulados.

## 1. Arquitectura de la Aplicación

La aplicación sigue un flujo estructurado modular. 

El **punto de entrada principal** es `main.py` situado en la raíz del proyecto. Este archivo inicializa la base de datos (pasando semilleros si está vacía) y llama a la clase `InventoryApp` que reside en el módulo `ui`.

Los módulos están agrupados dentro de la carpeta `src/`:
- **`src/core/`**: Reglas de negocio y estado global.
  - `database.py`: Gestor central de SQLite3 (`DatabaseManager`).
  - `auth.py`: Control de acceso y encriptado con bcrypt.
  - `audit_manager.py`: Registro y trazabilidad de acciones.
  - `seed_data.py`: Variables por defecto.
- **`src/ui/`**: Interfaz de Usuario e interacciones.
  - `ui.py`: El orquestador general de Tkinter (menús laterales, contenedor central).
  - `ui_components.py`, `dashboard_components.py`, `enhanced_components.py`: Componentes gráficos reutilizables.
- **`src/features/`**: Módulos independientes de funcionalidades complejas.
  - `reports.py`, `advanced_reports.py`: Lógica para generar los análisis en Excel y gráficos.
  - `qr_generator.py`: Lógica de PyZbar para etiquetas de los activos.
  - `excel_import.py`: Cargas masivas desde planillas.
  - `enhanced_user_management.py`: Panel de administración.
  - `fixed_docs_minutes.py`: Control de actas y memos del departamento.
- **`src/utils/`**: Utilidades genéricas.
  - `escape_handler.py`: Interceptación de eventos del teclado.

## 2. Bases de Datos (`inventory.db`)

El sistema cuenta con un archivo local persistente que contiene las siguientes entidades (tablas) primarias:
- `users`: Administra acceso de los empleados (Nombre, Hash Passwords bcrypt, Role, Departamento, Contacto).
- `assets`: Catálogo principal del inventario (categorías, estado mecánico, valor contable, stock, código QR, marca, serial, características avanzadas computacionales como RAM o Disco cuando proceda).
- `documents`: Repositorio lógico de memos con ubicaciones indexadas desde el sistema local (metadata).
- `meeting_minutes`: Actas de reuniones, decisiones y seguimientos.
- `audit_log` / `audit_trail`: Un log invariable para propósitos de seguridad de toda acción realizada (LOGIN_EXITOSO, ITEM_AGGREGADO).

## 3. ¿Cómo Ejecutar y Compilar?

- **Puesta en marcha en Windows**: Simplemente darle doble clic a `INICIAR_SISTEMA.bat`, el cual configura el entorno y ejecuta `python main.py`.
- **Despliegue/Ejecutables**: Todos los archivos `.spec` de PyInstaller (para compilar la aplicación a un archivo .exe independiente) y utilidades de base de datos (`update_db_schema.py`) fueron movidos a la carpeta `scripts/` para que no estorben en la administración del código del día a día.

## 4. Archivos Históricos (`archive/`)

Dada la gran cantidad de variaciones de la UI producidas históricamente (`working_ui.py`, `integrated_ui.py`, y múltiples `tests`), se decidió agrupar en `archive/`. Estos archivos representan pruebas o formas antiguas de procesar el inventario, pero **no** están integradas al flujo de producción de la aplicación y pueden usarse como referencia. Si en el futuro se desea tener un proyecto más liviano, este directorio completo puede ser eliminado con seguridad.
