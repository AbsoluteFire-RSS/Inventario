# Sistema Integral de Gestión TIC - SENIAT

Bienvenido al **Sistema Integral de Gestión TIC**, una solución robusta y moderna desarrollada para la **División de Diseño Estadístico y Control de Calidad** del SENIAT. Este sistema permite la gestión eficiente, trazabilidad y auditoría de activos tecnológicos, documentos oficiales y procesos administrativos, cumpliendo con los estándares de la Administración Pública Nacional.

![Estado del Proyecto](https://img.shields.io/badge/Estado-Completado-success)
![Python](https://img.shields.io/badge/Python-3.12-blue)
![Licencia](https://img.shields.io/badge/Licencia-Privada-red)

## 📋 Características Principales

### 1. 📦 Gestión de Inventario Avanzada

- **Control Total de Activos:** Registro detallado de hardware con especificaciones técnicas.
- **Códigos QR:** Generación automática y visualización de códigos QR para cada activo.
- **Búsqueda Inteligente:** Filtros avanzados por serial, responsable, ubicación, tipo y **estado** (Operativo, Dañado, etc.).
- **Depreciación:** Cálculo automático del valor actual de los activos.

### 2. 📄 Gestión Documental y Memos

- **Control de Correspondencia:** Registro y seguimiento de Memos y Oficios.
- **Digitalización:** Integración de archivos PDF escaneados.
- **Alertas:** Indicadores visuales de estados (Pendiente, Respondido, Urgente).

### 3. 📊 Informes y Business Intelligence

- **Dashboard Interactivo:** Gráficos en tiempo real sobre la distribución y estado del inventario.
- **Exportación Multi-formato:** Generación de reportes en **PDF** (oficial), **Excel** (analítico) y **Word**.
- **Auditoría:** Logs inmutables de todas las acciones realizadas en el sistema (ISO 27001).

### 4. 🔐 Seguridad y Marco Legal

- **Login Seguro:** Autenticación con hash SHA-256.
- **Roles de Usuario:** Diferenciación entre Administrador y Usuario básico.
- **Cumplimiento Normativo:** Alineado con la CRBV, Ley de Infogobierno y Providencias del SENIAT.

---

## 🛠️ Requisitos del Sistema

- **Sistema Operativo:** Windows 10/11 (Recomendado).
- **Python:** Versión 3.10 o superior.
- **Librerías:** Listadas en `requirements.txt`.

### Dependencias Clave

```bash
pip install tk
pip install pillow
pip install qrcode
pip install matplotlib
pip install reportlab
pip install pandas
pip install openpyxl
pip install python-docx
```

---

## 🚀 Instalación y Ejecución

1. **Clonar o Descargar** el repositorio en su equipo local.
2. **Instalar dependencias**:
    Abra una terminal en la carpeta del proyecto y ejecute:

    ```bash
    pip install pillow qrcode matplotlib reportlab pandas openpyxl python-docx
    ```

3. **Iniciar la Aplicación**:

    ```bash
    python main.py
    ```

4. **Credenciales por Defecto** (Solo para primer uso):
    - **Usuario:** `admin`
    - **Contraseña:** `admin123`
    *Se recomienda cambiar la contraseña inmediatamente desde el módulo de usuarios.*

---

## 📂 Estructura del Proyecto

```plaintext
Inventario/
├── main.py                 # Punto de entrada de la aplicación
├── ui.py                   # Interfaz gráfica principal y lógica de visualización
├── database.py             # Gestión de base de datos SQLite
├── auth.py                 # Sistema de autenticación y seguridad
├── advanced_reports.py     # Módulo de generación de reportes y gráficos
├── documents_manager.py    # Gestor de documentos y PDFs
├── styles.py               # Definiciones de estilos y constantes UI (Matrix Theme)
├── assets/                 # Recursos estáticos (imágenes, iconos)
├── db/                     # Almacenamiento de base de datos (se crea automáticamente)
└── README.md               # Documentación del proyecto
```

---

## ⚖️ Marco Legal

El desarrollo y uso de este sistema se rige por:

- **Constitución de la República Bolivariana de Venezuela (Arts. 110, 141)**
- **Ley de Infogobierno**
- **Ley Especial contra los Delitos Informáticos**
- **Ley Orgánica de Bienes Públicos**

---

## 📞 Soporte

Para asistencia técnica, reportar fallos o solicitar nuevas funcionalidades, contacte a la **División de Diseño Estadístico y Control de Calidad**.

---
© 2026 SENIAT. Todos los derechos reservados.
