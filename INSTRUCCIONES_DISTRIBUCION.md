# INSTRUCCIONES DE DISTRIBUCIÓN

# Sistema de Inventario SENIAT

## OPCIÓN 1: Compilar a .exe (RECOMENDADO)

### Paso 1: Compilar el programa

1. Hacer doble clic en `COMPILAR.bat`
2. Esperar a que termine el proceso
3. El archivo .exe se creará en la carpeta `dist/`

### Paso 2: Preparar para distribución

1. Crear una carpeta nueva (ejemplo: "Inventario_SENIAT_Portable")
2. Copiar el archivo `dist/Inventario_SENIAT.exe` a esa carpeta
3. Copiar el archivo `inventory.db` a esa carpeta
4. (Opcional) Copiar las carpetas `actas_pdfs/` y `qr_codes/` si ya tienes datos

### Paso 3: Distribuir

- Comprime la carpeta en un archivo .zip
- Envía el .zip a cualquier PC
- Descomprime y ejecuta `Inventario_SENIAT.exe`
- ¡No necesita Python instalado!

---

## OPCIÓN 2: Ejecutar con Python (Para desarrollo)

### Requisitos

- Python 3.8 o superior
- Instalar dependencias: `pip install -r requirements.txt`

### Ejecutar

```bash
python main.py
```

---

## Estructura de Archivos para Distribución

```
Inventario_SENIAT_Portable/
├── Inventario_SENIAT.exe    # Ejecutable principal
├── inventory.db              # Base de datos (se crea automáticamente si no existe)
├── actas_pdfs/              # Carpeta para PDFs de actas (se crea automáticamente)
├── qr_codes/                # Carpeta para códigos QR (se crea automáticamente)
└── asset_images/            # Carpeta para imágenes de activos (se crea automáticamente)
```

---

## Notas Importantes

1. **Base de Datos:** El archivo `inventory.db` contiene todos los datos. Haz backups regularmente.

2. **Primera Ejecución:** Si no existe `inventory.db`, se creará automáticamente con:
   - Usuario por defecto: `admin`
   - Contraseña por defecto: `admin`
   - **IMPORTANTE:** Cambia la contraseña después del primer inicio de sesión

3. **Carpetas:** Las carpetas `actas_pdfs/`, `qr_codes/` y `asset_images/` se crean automáticamente al usar esas funciones.

4. **Antivirus:** Algunos antivirus pueden marcar el .exe como sospechoso (falso positivo). Esto es normal con PyInstaller. Agrega una excepción si es necesario.

5. **Actualizaciones:** Para actualizar el sistema:
   - Reemplaza solo el archivo .exe
   - NO reemplaces `inventory.db` (perderías los datos)

---

## Solución de Problemas

### El .exe no inicia

- Verifica que `inventory.db` esté en la misma carpeta
- Ejecuta como administrador
- Revisa el antivirus

### Error de base de datos

- Asegúrate de que `inventory.db` no esté corrupto
- Restaura desde un backup si es necesario

### Falta un PDF o imagen

- Verifica que las carpetas `actas_pdfs/` y `asset_images/` existan
- Verifica que los archivos no se hayan movido

---

## Contacto y Soporte

Sistema desarrollado por: División de Diseño Estadístico y Control de Calidad - SENIAT
Año: 2026
