import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import pandas as pd
import os
from datetime import datetime

class ExcelImportManager:
    """Gestor de importación de datos desde Excel"""
    
    def __init__(self, parent, database_manager, current_user=None, current_user_role=None):
        self.parent = parent
        self.db = database_manager
        self.current_user = current_user
        self.current_user_role = current_user_role
        self.imported_data = None
        
    def show_import_dialog(self):
        """Mostrar diálogo de importación"""
        if not self.current_user_role or 'Administrador' not in self.current_user_role:
            messagebox.showerror("Acceso Denegado", "Solo los administradores pueden importar datos desde Excel")
            return
        
        # Ventana principal de importación
        import_window = tk.Toplevel(self.parent)
        import_window.title("📊 Importar Datos desde Excel")
        import_window.geometry("800x600")
        import_window.configure(bg="white")
        import_window.grab_set()
        
        # Header
        header = tk.Frame(import_window, bg="#27AE60", height=60)
        header.pack(fill="x")
        header.pack_propagate(False)
        
        tk.Label(header, text="📊 Importar Datos de Inventario desde Excel", 
                font=('Arial', 16, 'bold'), fg="white", bg="#27AE60").pack(expand=True)
        
        # Frame principal
        main_frame = tk.Frame(import_window, bg="white")
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Paso 1: Selección de archivo
        step1_frame = tk.Frame(main_frame, bg="#ECF0F1", relief=tk.RIDGE, bd=2)
        step1_frame.pack(fill="x", pady=(0, 20))
        
        tk.Label(step1_frame, text="📁 PASO 1: Seleccionar Archivo Excel", 
                font=('Arial', 12, 'bold'), bg="#ECF0F1").pack(pady=10)
        
        file_frame = tk.Frame(step1_frame, bg="#ECF0F1")
        file_frame.pack(pady=10)
        
        self.file_path_var = tk.StringVar()
        self.file_label = tk.Label(file_frame, text="Ningún archivo seleccionado", 
                                 font=('Arial', 10), bg="#ECF0F1", fg="#666")
        self.file_label.pack(side="left", padx=10)
        
        tk.Button(file_frame, text="📂 Examinar", command=self.select_excel_file,
                 bg="#3498DB", fg="white", font=('Arial', 10, 'bold'),
                 padx=15, pady=8).pack(side="left")
        
        # Paso 2: Vista previa
        step2_frame = tk.Frame(main_frame, bg="#ECF0F1", relief=tk.RIDGE, bd=2)
        step2_frame.pack(fill="both", expand=True, pady=(0, 20))
        
        tk.Label(step2_frame, text="👁️ PASO 2: Vista Previa de Datos", 
                font=('Arial', 12, 'bold'), bg="#ECF0F1").pack(pady=10)
        
        # Frame para la vista previa con scrollbars
        preview_frame = tk.Frame(step2_frame, bg="white")
        preview_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Scrollbars
        v_scrollbar = ttk.Scrollbar(preview_frame, orient="vertical")
        v_scrollbar.pack(side="right", fill="y")
        
        h_scrollbar = ttk.Scrollbar(preview_frame, orient="horizontal")
        h_scrollbar.pack(side="bottom", fill="x")
        
        # Treeview para vista previa
        self.preview_tree = ttk.Treeview(preview_frame, yscrollcommand=v_scrollbar.set, 
                                       xscrollcommand=h_scrollbar.set)
        v_scrollbar.config(command=self.preview_tree.yview)
        h_scrollbar.config(command=self.preview_tree.xview)
        self.preview_tree.pack(fill="both", expand=True, side="left")
        
        # Paso 3: Importación
        step3_frame = tk.Frame(main_frame, bg="#ECF0F1", relief=tk.RIDGE, bd=2)
        step3_frame.pack(fill="x")
        
        tk.Label(step3_frame, text="🚀 PASO 3: Confirmar Importación", 
                font=('Arial', 12, 'bold'), bg="#ECF0F1").pack(pady=10)
        
        # Opciones de importación
        options_frame = tk.Frame(step3_frame, bg="#ECF0F1")
        options_frame.pack(pady=10)
        
        self.skip_duplicates_var = tk.BooleanVar(value=True)
        tk.Checkbutton(options_frame, text="Omitir duplicados (basado en serial)", 
                     variable=self.skip_duplicates_var, bg="#ECF0F1",
                     font=('Arial', 10)).pack(anchor="w", padx=20, pady=5)
        
        self.update_existing_var = tk.BooleanVar(value=False)
        tk.Checkbutton(options_frame, text="Actualizar registros existentes", 
                     variable=self.update_existing_var, bg="#ECF0F1",
                     font=('Arial', 10)).pack(anchor="w", padx=20, pady=5)
        
        # Botones de acción
        button_frame = tk.Frame(import_window, bg="white")
        button_frame.pack(fill="x", padx=20, pady=20)
        
        tk.Button(button_frame, text="📥 Importar Datos", command=self.import_data,
                 bg="#27AE60", fg="white", font=('Arial', 12, 'bold'),
                 padx=20, pady=10).pack(side="left", padx=5)
        
        tk.Button(button_frame, text="📋 Descargar Plantilla", command=self.download_template,
                 bg="#F39C12", fg="white", font=('Arial', 10, 'bold'),
                 padx=15, pady=10).pack(side="left", padx=5)
        
        tk.Button(button_frame, text="❌ Cerrar", command=import_window.destroy,
                 bg="#E74C3C", fg="white", font=('Arial', 12, 'bold'),
                 padx=20, pady=10).pack(side="right", padx=5)
        
        # Center window
        import_window.update_idletasks()
        x = (import_window.winfo_screenwidth() // 2) - (800 // 2)
        y = (import_window.winfo_screenheight() // 2) - (600 // 2)
        import_window.geometry(f"800x600+{x}+{y}")
        
        self.import_window = import_window
    
    def select_excel_file(self):
        """Seleccionar archivo Excel"""
        file_path = filedialog.askopenfilename(
            title="Seleccionar archivo Excel",
            filetypes=[
                ("Archivos Excel", "*.xlsx *.xls"),
                ("Todos los archivos", "*.*")
            ]
        )
        
        if file_path:
            self.file_path_var.set(file_path)
            self.file_label.config(text=os.path.basename(file_path))
            
            # Cargar y mostrar vista previa
            self.load_preview(file_path)
    
    def load_preview(self, file_path):
        """Cargar vista previa del archivo"""
        try:
            # Leer el archivo Excel
            df = pd.read_excel(file_path)
            
            # Guardar datos para importación
            self.imported_data = df
            
            # Limpiar treeview actual
            for item in self.preview_tree.get_children():
                self.preview_tree.delete(item)
            
            # Configurar columnas
            columns = list(df.columns)
            self.preview_tree["columns"] = columns
            self.preview_tree["show"] = "headings"
            
            # Configurar headers
            for col in columns:
                self.preview_tree.heading(col, text=col)
                self.preview_tree.column(col, width=100, minwidth=50)
            
            # Agregar datos (solo primeras 100 filas para vista previa)
            preview_data = df.head(100)
            for _, row in preview_data.iterrows():
                # Convertir todos los valores a string y manejar NaN
                values = [str(val) if pd.notna(val) else "" for val in row]
                self.preview_tree.insert("", "end", values=values)
            
            # Mostrar información del archivo
            info_text = f"📊 {len(df)} filas encontradas | Vista previa: primeras 100 filas"
            messagebox.showinfo("Vista Previa", info_text)
            
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo cargar el archivo: {str(e)}")
    
    def import_data(self):
        """Importar datos a la base de datos"""
        if self.imported_data is None:
            messagebox.showwarning("Sin Datos", "Por favor seleccione un archivo Excel primero")
            return
        
        if not messagebox.askyesno("Confirmar Importación", 
                                  f"¿Está seguro de importar {len(self.imported_data)} registros?\n\n"
                                  "Esta acción modificará la base de datos."):
            return
        
        try:
            # Mapeo de columnas esperadas
            column_mapping = {
                'Tipo': 'asset_type',
                'Marca': 'brand', 
                'Modelo': 'model',
                'Serial': 'serial_number',
                'Estado': 'status',
                'Ubicación': 'location',
                'Asignado a': 'assigned_to',
                'Procesador': 'processor',
                'RAM': 'ram',
                'Almacenamiento': 'storage',
                'Valor': 'value',
                'Norma ISO': 'iso_standard',
                'Observaciones': 'observations',
                'Fecha Adquisición': 'acquisition_date'
            }
            
            # Contadores
            imported_count = 0
            skipped_count = 0
            updated_count = 0
            
            # Procesar cada fila
            for index, row in self.imported_data.iterrows():
                try:
                    # Mapear datos
                    asset_data = {}
                    for excel_col, db_col in column_mapping.items():
                        if excel_col in row.index:
                            value = row[excel_col]
                            if pd.notna(value):
                                asset_data[db_col] = str(value).strip()
                    
                    # Verificar datos mínimos requeridos
                    if not asset_data.get('asset_type') or not asset_data.get('serial_number'):
                        skipped_count += 1
                        continue
                    
                    # Verificar duplicados
                    existing = self.db.fetch_one(
                        "SELECT id FROM assets WHERE serial_number = ?", 
                        (asset_data['serial_number'],)
                    )
                    
                    if existing:
                        if self.update_existing_var.get():
                            # Actualizar registro existente
                            update_fields = []
                            update_values = []
                            
                            for col, value in asset_data.items():
                                if col != 'serial_number':  # No actualizar serial
                                    update_fields.append(f"{col} = ?")
                                    update_values.append(value)
                            
                            if update_fields:
                                update_values.append(asset_data['serial_number'])
                                sql = f"UPDATE assets SET {', '.join(update_fields)} WHERE serial_number = ?"
                                self.db.execute_query(sql, update_values)
                                updated_count += 1
                        else:
                            skipped_count += 1
                    else:
                        # Insertar nuevo registro
                        columns = list(asset_data.keys())
                        placeholders = ['?' for _ in columns]
                        values = list(asset_data.values())
                        
                        sql = f"INSERT INTO assets ({', '.join(columns)}) VALUES ({', '.join(placeholders)})"
                        self.db.execute_query(sql, values)
                        imported_count += 1
                
                except Exception as e:
                    print(f"Error procesando fila {index}: {e}")
                    skipped_count += 1
                    continue
            
            # Generar QR codes para nuevos activos
            if imported_count > 0:
                self.generate_qr_codes_for_new_assets()
            
            # Mostrar resultados
            result_message = f"""
✅ Importación completada exitosamente!

📊 Resumen de la importación:
• Registros importados: {imported_count}
• Registros actualizados: {updated_count}
• Registros omitidos: {skipped_count}
• Total procesados: {len(self.imported_data)}

💡 Los nuevos activos han generado automáticamente sus códigos QR
            """
            
            messagebox.showinfo("Importación Exitosa", result_message)
            
            # Cerrar ventana de importación
            self.import_window.destroy()
            
            # Actualizar vista principal (callback)
            if hasattr(self.parent, 'load_data'):
                self.parent.load_data()
                
        except Exception as e:
            messagebox.showerror("Error de Importación", f"No se pudo completar la importación: {str(e)}")
    
    def generate_qr_codes_for_new_assets(self):
        """Generar QR codes para activos nuevos sin QR"""
        try:
            from src.features.qr_generator import generate_qr_for_asset
            
            # Obtener activos sin QR code
            assets_without_qr = self.db.fetch_all(
                "SELECT id, serial_number FROM assets WHERE qr_code IS NULL OR qr_code = ''"
            )
            
            for asset_id, serial in assets_without_qr:
                if serial:
                    qr_path = generate_qr_for_asset(asset_id, serial)
                    self.db.execute_query(
                        "UPDATE assets SET qr_code = ? WHERE id = ?",
                        (qr_path, asset_id)
                    )
                    
        except Exception as e:
            print(f"Error generando QR codes: {e}")
    
    def download_template(self):
        """Descargar plantilla Excel"""
        try:
            # Crear DataFrame con estructura correcta
            template_data = {
                'Tipo': ['Computadora de Escritorio', 'Laptop', 'Impresora'],
                'Marca': ['HP', 'Dell', 'Brother'],
                'Modelo': ['EliteDesk 800', 'Latitude 5420', 'HL-L2350DW'],
                'Serial': ['SN-001-DEMO', 'SN-002-DEMO', 'SN-003-DEMO'],
                'Estado': ['Operativo', 'Operativo', 'Operativo'],
                'Ubicación': ['Oficina Principal', 'Oficina Principal', 'Oficina Principal'],
                'Asignado a': ['Juan Pérez', 'María López', 'Departamento TI'],
                'Procesador': ['Intel Core i5', 'Intel Core i7', 'N/A'],
                'RAM': ['8GB', '16GB', 'N/A'],
                'Almacenamiento': ['256GB SSD', '512GB SSD', 'N/A'],
                'Valor': [800.00, 1200.00, 150.00],
                'Norma ISO': ['ISO 9001', 'ISO 9001', 'ISO 9001'],
                'Observaciones': ['Computadora nueva', 'Laptop recién llegada', 'Impresora láser'],
                'Fecha Adquisición': ['2024-01-15', '2024-02-20', '2024-03-10']
            }
            
            df_template = pd.DataFrame(template_data)
            
            # Guardar plantilla
            template_filename = f"plantilla_inventario_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
            template_path = os.path.join("excel_imports", template_filename)
            
            df_template.to_excel(template_path, index=False)
            
            # Preguntar si quiere abrir el archivo
            if messagebox.askyesno("Plantilla Creada", 
                                  f"Plantilla guardada en:\n{template_path}\n\n¿Abrir el archivo?"):
                os.startfile(template_path)
                
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo crear la plantilla: {str(e)}")