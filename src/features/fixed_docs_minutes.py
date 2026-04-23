import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from src.core.database import DatabaseManager
import datetime
import os
import shutil
import subprocess
import platform

DEPARTMENTS = [
    "01 DIRECCION DEL DESPACHO DE SUPERINTENDENCIA",
    "03 INTENDENCIA NACIONAL DE TRIBUTOS INERNOS",
    "04 OFICINA DE AUDITORIA INTERNA",
    "05 GERENCIA GENERAL DE GESTION HUMANA",
    "06 OFICINA DE RELACIONES INSTITUCIONALES",
    "07 OFICINA DE PLANIFICACIÒN Y PRESUPUESTO",
    "08 OFI. DE INV. PROTECCION Y CUSTODIA",
    "09 OFICINA DE LEGITIMACION DE CAPITALES",
    "10 OFIC. ESTAD. ESTUDIOS ECONOMICOS",
    "11 GERENCIA GRAL. DE ADMINISTRACION",
    "12 GERENCIA FINANCIERA ADMIN.",
    "13 DIVISION DE TRANSPORTE",
    "14 GERENCIA DE FISCALIZACION",
    "15 GERENCIA GRAL DE TECNOL. DE INFORMACIÒN Y COMUNICACIONES",
    "16 ADUANA SANTA ELENA DE UAIREN",
    "16 ADUANA CARUPANO",
    "16 ADUANA EL GUAMACHE",
    "16 ADUANA GUANTA PUERTO LA CRUZ",
    "16 ADUANA GUIRIA",
    "16 ADUANA LAS PIEDRAS PARAGUANA",
    "16 ADUANA MERIDA",
    "16 ADUANA PPAL. CTRO. OCCIDENTAL",
    "16 ADUANA PUERTO AYACUCHO",
    "16 ADUANA PUERTO CABELLO",
    "16 ADUANA SAN ANTONIO DEL TACHIRA",
    "16 AEREA MAIQUETIA",
    "16 GERENCIA DE ADUANAS PRINCIPALES Y SUBALTERNAS",
    "17 REGION CENTRAL",
    "17 REGION GUAYANA",
    "17 REGION INSULAR",
    "17 REGION LOS ANDES",
    "17 REGION LOS LLANOS",
    "17 REGION NOR - ORIENTAL",
    "17 REGION ZULIA",
    "18 GERENCIA GENERAL DE INFRAESTRUCTURA",
    "19 OFI. CENTRO ESTUDIO FISCALES",
    "20 COMUNICACIONES VARIAS DE LAS INSTITUCIONES DE LA REPÙBLICA"
]

class DocumentsView:
    """Vista funcional de documentos (Comunicaciones)"""
    
    def __init__(self, parent, database_manager):
        self.parent = parent
        self.db = database_manager
        self.departamentos = DEPARTMENTS
        self.setup_view()
    
    def setup_view(self):
        """Configurar vista de documentos"""
        # Header
        header = tk.Frame(self.parent, bg="#2C3E50", height=60)
        header.pack(fill="x")
        header.pack_propagate(False)
        
        tk.Label(header, text="📄 GESTIÓN DE COMUNICACIONES", 
                 font=('Arial', 16, 'bold'), fg="white", bg="#2C3E50").pack(expand=True)
        
        # Contenido principal
        content_frame = tk.Frame(self.parent, bg="#F5F5F5")
        content_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Botones de acción
        btn_frame = tk.Frame(content_frame, bg="white", relief=tk.RIDGE, bd=1)
        btn_frame.pack(fill="x", pady=(0, 20))
        
        tk.Label(btn_frame, text="Acciones Rápidas:", font=('Arial', 12, 'bold'), 
                bg="white").pack(anchor="w", padx=10, pady=10)
        
        actions_container = tk.Frame(btn_frame, bg="white")
        actions_container.pack(padx=10, pady=5)
        
        tk.Button(actions_container, text="📝 Nueva Comunicación", command=self.new_memo,
                 bg="#27AE60", fg="white", font=('Arial', 10, 'bold'), 
                 padx=15, pady=8).pack(side="left", padx=5)
        
        tk.Button(actions_container, text="📊 Estadísticas", command=self.show_stats,
                 bg="#3498DB", fg="white", font=('Arial', 10, 'bold'), 
                 padx=15, pady=8).pack(side="left", padx=5)
        
        tk.Button(actions_container, text="📥 Exportar", command=self.export_docs,
                 bg="#E67E22", fg="white", font=('Arial', 10, 'bold'), 
                 padx=15, pady=8).pack(side="left", padx=5)
        
        # Área de contenido con scrollbar
        docs_container = tk.Frame(content_frame, bg="white", relief=tk.RIDGE, bd=1)
        docs_container.pack(fill="both", expand=True)
        
        # Scrollbar
        v_scrollbar = ttk.Scrollbar(docs_container, orient="vertical")
        v_scrollbar.pack(side="right", fill="y")
        
        h_scrollbar = ttk.Scrollbar(docs_container, orient="horizontal")
        h_scrollbar.pack(side="bottom", fill="x")
        
        # Treeview para comunicaciones
        columns = ("ID", "Número", "Fecha", "Departamento", "Tipo", "Observaciones")
        self.docs_tree = ttk.Treeview(docs_container, columns=columns, show="headings",
                                     yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)
        
        col_widths = [40, 100, 100, 150, 80, 200]
        for col, width in zip(columns, col_widths):
            self.docs_tree.heading(col, text=col)
            self.docs_tree.column(col, width=width, minwidth=50)
        
        v_scrollbar.config(command=self.docs_tree.yview)
        h_scrollbar.config(command=self.docs_tree.xview)
        self.docs_tree.pack(side="left", fill="both", expand=True)
        
        # Cargar datos
        self.load_documents()
        
        # Bind doble click
        self.docs_tree.bind("<Double-1>", self.edit_document)
        self.docs_tree.bind("<Button-3>", self.show_context_menu)
    
    def load_documents(self):
        """Cargar documentos desde BD"""
        try:
            # Limpiar tree
            for item in self.docs_tree.get_children():
                self.docs_tree.delete(item)
            
            # Cargar comunicaciones
            documents = self.db.fetch_all("""
                SELECT id, memo_number, memo_date, sender, importance, observations 
                FROM documents 
                ORDER BY memo_date DESC
                LIMIT 100
            """)
            
            for doc in documents:
                values = (doc[0], doc[1] or "N/A", doc[2] or "N/A", 
                          doc[3] or "N/A", doc[4] or "Desconocido", (doc[5] or "")[:50] + "..." if doc[5] and len(doc[5]) > 50 else (doc[5] or ""))
                self.docs_tree.insert("", "end", values=values)
                
        except Exception as e:
            print(f"Error cargando documentos: {e}")
    
    def new_memo(self):
        """Crear nueva comunicación"""
        dialog = tk.Toplevel(self.parent)
        dialog.title("Registrar Comunicación")
        dialog.geometry("500x500")
        dialog.transient(self.parent)
        dialog.grab_set()

        form_frame = tk.Frame(dialog, padx=20, pady=20)
        form_frame.pack(fill="both", expand=True)

        tk.Label(form_frame, text="Número Comunicación:").pack(anchor="w")
        entry_number = tk.Entry(form_frame, width=40)
        entry_number.pack(fill="x", pady=5)

        tk.Label(form_frame, text="Fecha (YYYY-MM-DD):").pack(anchor="w")
        entry_date = tk.Entry(form_frame, width=40)
        entry_date.insert(0, datetime.datetime.now().strftime("%Y-%m-%d"))
        entry_date.pack(fill="x", pady=5)

        tk.Label(form_frame, text="Tipo:").pack(anchor="w")
        tipo_combo = ttk.Combobox(form_frame, values=["ENVIADA", "RECIBIDA"], state="readonly")
        tipo_combo.set("ENVIADA")
        tipo_combo.pack(fill="x", pady=5)

        tk.Label(form_frame, text="Departamento / Organismo:").pack(anchor="w")
        dept_combo = ttk.Combobox(form_frame, values=self.departamentos, state="readonly")
        dept_combo.pack(fill="x", pady=5)

        tk.Label(form_frame, text="Observaciones:").pack(anchor="w")
        entry_obs = tk.Text(form_frame, height=4)
        entry_obs.pack(fill="x", pady=5)

        file_path_var = tk.StringVar()
        def select_file():
            filename = filedialog.askopenfilename(filetypes=[("PDF files", "*.pdf")])
            if filename:
                file_path_var.set(filename)

        tk.Button(form_frame, text="📂 Adjuntar PDF Físico", command=select_file).pack(anchor="w", pady=5)
        tk.Label(form_frame, textvariable=file_path_var, fg="blue", wraplength=450).pack(anchor="w")

        def save():
            number = entry_number.get()
            date = entry_date.get()
            tipo = tipo_combo.get()
            dept = dept_combo.get()
            obs = entry_obs.get("1.0", tk.END).strip()
            source_pdf = file_path_var.get()

            if not number or not dept:
                messagebox.showerror("Error", "Faltan campos obligatorios", parent=dialog)
                return

            year_str = datetime.datetime.now().strftime("%Y")
            try:
                if date and len(date) >= 4:
                    year_str = date[:4]
            except:
                pass

            dest_pdf = ""
            if source_pdf and os.path.exists(source_pdf):
                base_docs_dir = os.path.join(os.path.expanduser("~"), "Documents", "Comunicaciones")
                year_folder = f"AÑO {year_str}"
                
                dept_folder = f"{dept} {year_str}" if not dept.endswith(year_str) else dept

                target_dir = os.path.join(base_docs_dir, year_folder, dept_folder, tipo)
                os.makedirs(target_dir, exist_ok=True)

                filename = os.path.basename(source_pdf)
                nospace_num = number.replace("/", "-").replace("\\", "-")
                final_name = f"{nospace_num}_{filename}"
                dest_pdf = os.path.join(target_dir, final_name)

                try:
                    shutil.copy2(source_pdf, dest_pdf)
                except Exception as e:
                    messagebox.showerror("Error de Copia", f"No se pudo guardar PDF: {e}", parent=dialog)
                    return

            try:
                # Insert explicitly mapping to DB schema
                self.db.execute_query('''
                    INSERT INTO documents (memo_number, memo_date, sender, importance, observations, pdf_path)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (number, date, dept, tipo, obs, dest_pdf))
                
                dialog.destroy()
                self.load_documents()
                messagebox.showinfo("Éxito", f"Comunicación guardada correctamente.\nSe ha archivado en: {dest_pdf if dest_pdf else 'Solo BD'}")
            except Exception as e:
                messagebox.showerror("BD Error", f"Excepción guardando registro: {e}", parent=dialog)

        tk.Button(form_frame, text="Guardar Comunicación", command=save, bg="#27AE60", fg="white", font=('Arial', 10, 'bold'), pady=10).pack(fill="x", pady=15)
    
    def show_stats(self):
        """Mostrar estadísticas"""
        try:
            total = self.db.fetch_one("SELECT COUNT(*) FROM documents")[0]
            answered = self.db.fetch_one("SELECT COUNT(*) FROM documents WHERE is_answered = 1")[0]
            pending = total - answered
            
            stats_text = f"""
📊 ESTADÍSTICAS DE DOCUMENTOS

📄 Total de Documentos: {total}
✅ Documentos Respondidos: {answered}
⏳ Documentos Pendientes: {pending}
📈 Tasa de Respuesta: {(answered/total*100):.1f}% if total > 0 else 0
            """
            
            messagebox.showinfo("Estadísticas", stats_text)
            
        except Exception as e:
            messagebox.showerror("Error", f"No se pudieron cargar las estadísticas: {str(e)}")
    
    def export_docs(self):
        """Exportar documentos"""
        messagebox.showinfo("Exportar", "Función de exportación en desarrollo")
    
    def edit_document(self, event=None):
        """Editar documento seleccionado"""
        try:
            selection = self.docs_tree.selection()
            if selection:
                doc_id = self.docs_tree.item(selection[0])['values'][0]
                messagebox.showinfo("Editar", f"Editar documento ID: {doc_id}")
        except:
            pass
    
    def show_context_menu(self, event):
        """Menú contextual"""
        item = self.docs_tree.identify_row(event.y)
        if item:
            self.docs_tree.selection_set(item)
            menu = tk.Menu(self.parent, tearoff=0)
            menu.add_command(label="✏️ Editar", command=self.edit_document)
            menu.add_separator()
            menu.add_command(label="📄 Ver Detalles", command=self.view_details)
            menu.post(event.x_root, event.y_root)
    
    def view_details(self):
        """Ver detalles del documento"""
        try:
            selection = self.docs_tree.selection()
            if selection:
                doc_id = self.docs_tree.item(selection[0])['values'][0]
                messagebox.showinfo("Detalles", f"Ver detalles del documento ID: {doc_id}")
        except:
            pass


class MinutesView:
    """Vista completa de gestión de actas"""
    
    def __init__(self, parent, database_manager, current_user="Sistema"):
        self.parent = parent
        self.db = database_manager
        self.current_user = current_user
        self.pdf_directory = os.path.join(os.path.dirname(os.path.abspath(__file__)), "storage", "minutes")
        
        # Crear directorio para PDFs si no existe
        if not os.path.exists(self.pdf_directory):
            os.makedirs(self.pdf_directory)
        
        self.setup_view()
    
    def setup_view(self):
        """Configurar vista completa de actas"""
        # Header
        header = tk.Frame(self.parent, bg="#8E44AD", height=60)
        header.pack(fill="x")
        header.pack_propagate(False)
        
        tk.Label(header, text="📋 Gestión de Actas", 
                font=('Arial', 18, 'bold'), fg="white", bg="#8E44AD").pack(expand=True)
        
        # Contenido principal
        content_frame = tk.Frame(self.parent, bg="#F5F5F5")
        content_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Frame de filtros y botones
        top_frame = tk.Frame(content_frame, bg="white", relief=tk.RIDGE, bd=1)
        top_frame.pack(fill="x", pady=(0, 10))
        
        # Filtros
        filter_frame = tk.Frame(top_frame, bg="white")
        filter_frame.pack(side="left", padx=10, pady=10)
        
        tk.Label(filter_frame, text="Filtros:", font=('Arial', 10, 'bold'), bg="white").pack(side="left", padx=5)
        
        tk.Label(filter_frame, text="Tipo:", bg="white").pack(side="left", padx=5)
        self.type_filter = ttk.Combobox(filter_frame, values=["TODAS", "Entrega", "Salida", "Entrada"], 
                                        width=12, state="readonly")
        self.type_filter.set("TODAS")
        self.type_filter.pack(side="left", padx=5)
        
        tk.Label(filter_frame, text="Estado:", bg="white").pack(side="left", padx=5)
        self.status_filter = ttk.Combobox(filter_frame, values=["TODAS", "Activa", "Cerrada"], 
                                          width=12, state="readonly")
        self.status_filter.set("TODAS")
        self.status_filter.pack(side="left", padx=5)
        
        tk.Button(filter_frame, text="🔄 Actualizar", command=self.load_minutes,
                 bg="#95A5A6", fg="white", font=('Arial', 9, 'bold'),
                 padx=10, pady=5).pack(side="left", padx=5)
        
        # Botones de acción
        btn_frame = tk.Frame(top_frame, bg="white")
        btn_frame.pack(side="right", padx=10, pady=10)
        
        tk.Button(btn_frame, text="📋 Nueva Acta", command=self.new_minute,
                 bg="#8E44AD", fg="white", font=('Arial', 10, 'bold'),
                 padx=15, pady=8).pack(side="left", padx=5)
        
        tk.Button(btn_frame, text="📊 Generar Reporte", command=self.generate_report,
                 bg="#3498DB", fg="white", font=('Arial', 10, 'bold'),
                 padx=15, pady=8).pack(side="left", padx=5)
        
        # Tabla de actas
        table_frame = tk.Frame(content_frame, bg="white", relief=tk.RIDGE, bd=1)
        table_frame.pack(fill="both", expand=True)
        
        # Scrollbars
        v_scrollbar = ttk.Scrollbar(table_frame, orient="vertical")
        v_scrollbar.pack(side="right", fill="y")
        
        h_scrollbar = ttk.Scrollbar(table_frame, orient="horizontal")
        h_scrollbar.pack(side="bottom", fill="x")
        
        # Treeview
        columns = ("ID", "Número", "Tipo", "Fecha", "Responsable", "Receptor", "Departamento", "Items", "Estado", "PDF")
        self.minutes_tree = ttk.Treeview(table_frame, columns=columns, show="headings",
                                        yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)
        
        col_widths = [40, 120, 80, 90, 120, 120, 120, 80, 80, 50]
        for col, width in zip(columns, col_widths):
            self.minutes_tree.heading(col, text=col)
            self.minutes_tree.column(col, width=width, minwidth=40)
        
        v_scrollbar.config(command=self.minutes_tree.yview)
        h_scrollbar.config(command=self.minutes_tree.xview)
        self.minutes_tree.pack(side="left", fill="both", expand=True)
        
        # Bind eventos
        self.minutes_tree.bind("<Double-1>", self.edit_minute)
        self.minutes_tree.bind("<Button-3>", self.show_context_menu)
        
        # Cargar datos
        self.load_minutes()
    
    def generate_minute_number(self):
        """Generar número automático de acta"""
        try:
            year = datetime.datetime.now().year
            # Obtener el último número del año
            last_minute = self.db.fetch_one(
                "SELECT number FROM minutes WHERE number LIKE ? ORDER BY id DESC LIMIT 1",
                (f"ACTA-{year}-%",)
            )
            
            if last_minute:
                # Extraer el número y sumar 1
                last_num = int(last_minute[0].split('-')[-1])
                new_num = last_num + 1
            else:
                new_num = 1
            
            return f"ACTA-{year}-{new_num:03d}"
        except Exception as e:
            print(f"Error generando número de acta: {e}")
            return f"ACTA-{datetime.datetime.now().year}-001"
    
    def load_minutes(self):
        """Cargar actas desde BD con filtros"""
        try:
            # Limpiar tree
            for item in self.minutes_tree.get_children():
                self.minutes_tree.delete(item)
            
            # Construir query con filtros
            query = "SELECT * FROM minutes WHERE 1=1"
            params = []
            
            type_filter = self.type_filter.get()
            if type_filter != "TODAS":
                query += " AND type = ?"
                params.append(type_filter)
            
            status_filter = self.status_filter.get()
            if status_filter != "TODAS":
                query += " AND status = ?"
                params.append(status_filter)
            
            query += " ORDER BY date DESC"
            
            # Ejecutar query
            minutes = self.db.fetch_all(query, params) if params else self.db.fetch_all(query)
            
            for minute in minutes:
                # minute: id, number, type, date, responsible, receiver, department, items, status, pdf_path, created_at, created_by
                pdf_indicator = "✓" if minute[9] else ""
                values = (
                    minute[0],  # ID
                    minute[1],  # Número
                    minute[2],  # Tipo
                    minute[3],  # Fecha
                    minute[4],  # Responsable
                    minute[5],  # Receptor
                    minute[6] or "",  # Departamento
                    (minute[7] or "")[:30] + "..." if minute[7] and len(minute[7]) > 30 else (minute[7] or ""),  # Items
                    minute[8],  # Estado
                    pdf_indicator  # PDF
                )
                self.minutes_tree.insert("", "end", values=values)
                
        except Exception as e:
            messagebox.showerror("Error", f"Error cargando actas: {str(e)}")
            print(f"Error detallado: {e}")
    
    def new_minute(self):
        """Abrir formulario para nueva acta"""
        self.minute_form(mode="new")
    
    def edit_minute(self, event=None):
        """Editar acta seleccionada"""
        selection = self.minutes_tree.selection()
        if not selection:
            return
        
        minute_id = self.minutes_tree.item(selection[0])['values'][0]
        self.minute_form(mode="edit", minute_id=minute_id)
    
    def minute_form(self, mode="new", minute_id=None):
        """Formulario para crear/editar acta"""
        # Ventana modal
        form_window = tk.Toplevel(self.parent)
        form_window.title("Nueva Acta" if mode == "new" else "Editar Acta")
        form_window.geometry("750x800")
        form_window.resizable(True, True)
        form_window.grab_set()
        
        # Header (Top)
        header = tk.Frame(form_window, bg="#8E44AD", height=60)
        header.pack(side="top", fill="x")
        header.pack_propagate(False)
        
        title = "📋 Nueva Acta" if mode == "new" else "✏️ Editar Acta"
        tk.Label(header, text=title, font=('Arial', 14, 'bold'), 
                fg="white", bg="#8E44AD").pack(expand=True)
        
        # Action Buttons (Bottom) - PACK FIRST at BOTTOM
        btn_frame = tk.Frame(form_window, bg="#F9F9F9", pady=15, highlightthickness=1, highlightbackground="#EEE")
        btn_frame.pack(side="bottom", fill="x")

        # Content with Scrollbar (Center)
        canvas = tk.Canvas(form_window, bg="white", highlightthickness=0)
        scrollbar = ttk.Scrollbar(form_window, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg="white", padx=25, pady=25)

        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        canvas_window = canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        
        def on_canvas_configure(e):
            canvas.itemconfig(canvas_window, width=e.width)
        canvas.bind("<Configure>", on_canvas_configure)

        canvas.configure(yscrollcommand=scrollbar.set)
        
        scrollbar.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)
        
        content = scrollable_frame
        
        # Cargar datos si es edición
        minute_data = None
        if mode == "edit" and minute_id:
            minute_data = self.db.fetch_one("SELECT * FROM minutes WHERE id = ?", (minute_id,))
        
        # Campos del formulario
        row = 0
        
        # Filas con 2 columnas para optimizar espacio
        # Fila 0: Número y Tipo
        tk.Label(content, text="Número:", font=('Arial', 10, 'bold'), bg="white").grid(row=row, column=0, sticky="w", pady=5)
        number_var = tk.StringVar(value=minute_data[1] if minute_data else self.generate_minute_number())
        tk.Entry(content, textvariable=number_var, width=25, state="readonly", font=('Arial', 10)).grid(row=row, column=1, sticky="w", pady=5, padx=(0, 20))
        
        tk.Label(content, text="Tipo:*", font=('Arial', 10, 'bold'), bg="white").grid(row=row, column=2, sticky="w", pady=5)
        type_var = tk.StringVar(value=minute_data[2] if minute_data else "Entrega")
        ttk.Combobox(content, textvariable=type_var, values=["Entrega", "Salida", "Entrada"], 
                    width=23, state="readonly", font=('Arial', 10)).grid(row=row, column=3, sticky="w", pady=5)
        row += 1
        
        # Fila 1: Fecha y Departamento
        tk.Label(content, text="Fecha:*", font=('Arial', 10, 'bold'), bg="white").grid(row=row, column=0, sticky="w", pady=5)
        date_var = tk.StringVar(value=minute_data[3] if minute_data else datetime.date.today().strftime("%Y-%m-%d"))
        tk.Entry(content, textvariable=date_var, width=25, font=('Arial', 10)).grid(row=row, column=1, sticky="w", pady=5, padx=(0, 20))
        
        tk.Label(content, text="Departamento:", font=('Arial', 10, 'bold'), bg="white").grid(row=row, column=2, sticky="w", pady=5)
        department_var = tk.StringVar(value=minute_data[6] if minute_data and minute_data[6] else "")
        tk.Entry(content, textvariable=department_var, width=25, font=('Arial', 10)).grid(row=row, column=3, sticky="w", pady=5)
        row += 1
        
        # Fila 2: Responsable y Receptor
        tk.Label(content, text="Responsable:*", font=('Arial', 10, 'bold'), bg="white").grid(row=row, column=0, sticky="w", pady=5)
        responsible_var = tk.StringVar(value=minute_data[4] if minute_data else "")
        tk.Entry(content, textvariable=responsible_var, width=25, font=('Arial', 10)).grid(row=row, column=1, sticky="w", pady=5, padx=(0, 20))
        
        tk.Label(content, text="Receptor:*", font=('Arial', 10, 'bold'), bg="white").grid(row=row, column=2, sticky="w", pady=5)
        receiver_var = tk.StringVar(value=minute_data[5] if minute_data else "")
        tk.Entry(content, textvariable=receiver_var, width=25, font=('Arial', 10)).grid(row=row, column=3, sticky="w", pady=5)
        row += 1
        
        # Fila 3: Items (Ancho completo)
        tk.Label(content, text="Items/Descripción:", font=('Arial', 10, 'bold'), bg="white").grid(row=row, column=0, sticky="nw", pady=5)
        items_text = tk.Text(content, width=65, height=6, font=('Arial', 10))
        items_text.grid(row=row, column=1, columnspan=3, sticky="ew", pady=5)
        if minute_data and minute_data[7]:
            items_text.insert("1.0", minute_data[7])
        row += 1
        
        # Fila 4: Estado
        tk.Label(content, text="Estado:", font=('Arial', 10, 'bold'), bg="white").grid(row=row, column=0, sticky="w", pady=5)
        status_var = tk.StringVar(value=minute_data[8] if minute_data else "Activa")
        ttk.Combobox(content, textvariable=status_var, values=["Activa", "Cerrada"], 
                    width=23, state="readonly", font=('Arial', 10)).grid(row=row, column=1, sticky="w", pady=5)
        row += 1
        
        # Fila 5: PDF (Ancho completo)
        pdf_path_var = tk.StringVar(value=minute_data[9] if minute_data and minute_data[9] else "")
        pdf_section = tk.LabelFrame(content, text="📄 Gestión de Archivo PDF", bg="white", 
                                   font=('Arial', 10, 'bold'), padx=10, pady=10)
        pdf_section.grid(row=row, column=0, columnspan=4, sticky="ew", pady=15)

        pdf_info_frame = tk.Frame(pdf_section, bg="white")
        pdf_info_frame.pack(fill="x", pady=(0, 10))

        pdf_label = tk.Label(pdf_info_frame, text="No hay archivo adjunto" if not pdf_path_var.get() else f"📎 {os.path.basename(pdf_path_var.get())}", 
                            bg="white", fg="#7A0026" if pdf_path_var.get() else "#666", 
                            font=('Arial', 9, 'italic' if not pdf_path_var.get() else 'bold'))
        pdf_label.pack(side="left")

        pdf_btn_frame = tk.Frame(pdf_section, bg="white")
        pdf_btn_frame.pack(fill="x")

        def upload_pdf():
            file_path = filedialog.askopenfilename(
                title="Seleccionar PDF",
                filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")]
            )
            if file_path:
                if not file_path.lower().endswith('.pdf'):
                    messagebox.showwarning("Advertencia", "Por favor seleccione un archivo PDF")
                    return
                pdf_path_var.set(file_path)

        def delete_pdf():
            if messagebox.askyesno("Confirmar", "¿Eliminar PDF adjunto?"):
                pdf_path_var.set("")
                update_pdf_buttons()

        def update_pdf_buttons(*args):
            for child in pdf_btn_frame.winfo_children():
                child.destroy()
            
            tk.Button(pdf_btn_frame, text="📂 Cargar documento", command=upload_pdf,
                     bg="#3498DB", fg="white", font=('Arial', 9, 'bold'), padx=15, pady=5).pack(side="left", padx=5)
            
            if pdf_path_var.get():
                tk.Button(pdf_btn_frame, text="👁️ Previsualizar", command=lambda: self.open_pdf(pdf_path_var.get()), 
                         bg="#27AE60", fg="white", font=('Arial', 9, 'bold'), padx=15, pady=5).pack(side="left", padx=5)
                
                def download_pdf():
                    save_path = filedialog.asksaveasfilename(
                        title="Guardar PDF como...",
                        defaultextension=".pdf",
                        initialfile=os.path.basename(pdf_path_var.get()),
                        filetypes=[("PDF files", "*.pdf")]
                    )
                    if save_path:
                        try:
                            shutil.copy2(pdf_path_var.get(), save_path)
                            messagebox.showinfo("Éxito", "PDF descargado correctamente")
                        except Exception as e:
                            messagebox.showerror("Error", f"No se pudo guardar: {e}")

                tk.Button(pdf_btn_frame, text="💾 Descargar", command=download_pdf,
                         bg="#E67E22", fg="white", font=('Arial', 9, 'bold'), padx=15, pady=5).pack(side="left", padx=5)
                
                tk.Button(pdf_btn_frame, text="🗑️ Eliminar", command=delete_pdf,
                         bg="#E74C3C", fg="white", font=('Arial', 9, 'bold'), padx=15, pady=5).pack(side="left", padx=5)
                
                pdf_label.config(text=f"📎 {os.path.basename(pdf_path_var.get())}", fg="#7A0026")
            else:
                pdf_label.config(text="No hay archivo adjunto", fg="#666")

        pdf_path_var.trace("w", update_pdf_buttons)
        update_pdf_buttons()
        row += 1
        
        # El frame de botones se poblará al final para asegurar que save_minute esté definida
        pass
        
        def save_minute():
            # Validar campos obligatorios
            if not responsible_var.get() or not receiver_var.get():
                messagebox.showwarning("Advertencia", "Por favor complete los campos obligatorios (*)") 
                return
            
            try:
                # Copiar PDF si se seleccionó uno nuevo
                final_pdf_path = None
                if pdf_path_var.get():
                    if mode == "new" or pdf_path_var.get() != (minute_data[9] if minute_data else None):
                        # Es un archivo nuevo
                        filename = f"{number_var.get().replace('/', '_')}_{os.path.basename(pdf_path_var.get())}"
                        dest_path = os.path.join(self.pdf_directory, filename)
                        try:
                            shutil.copy2(pdf_path_var.get(), dest_path)
                            final_pdf_path = dest_path
                        except Exception as copy_err:
                            messagebox.showerror("Error de Archivo", f"No se pudo copiar el PDF al servidor local:\n{copy_err}")
                            # Continuar sin PDF para no perder el registro? 
                            # Mejor abortar si es crítico
                            return
                    else:
                        # Mantener el PDF existente
                        final_pdf_path = pdf_path_var.get()
                
                items_value = items_text.get("1.0", "end-1c")
                
                if mode == "new":
                    # Insertar nueva acta
                    self.db.execute_query("""
                        INSERT INTO minutes (number, type, date, responsible, receiver, department, items, status, pdf_path, created_by)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, (number_var.get(), type_var.get(), date_var.get(), responsible_var.get(), 
                          receiver_var.get(), department_var.get(), items_value, status_var.get(), 
                          final_pdf_path, self.current_user))
                    messagebox.showinfo("Éxito", "Acta creada exitosamente")
                else:
                    # Actualizar acta existente
                    self.db.execute_query("""
                        UPDATE minutes 
                        SET type=?, date=?, responsible=?, receiver=?, department=?, items=?, status=?, pdf_path=?
                        WHERE id=?
                    """, (type_var.get(), date_var.get(), responsible_var.get(), receiver_var.get(),
                          department_var.get(), items_value, status_var.get(), final_pdf_path, minute_id))
                    messagebox.showinfo("Éxito", "Acta actualizada exitosamente")
                
                form_window.destroy()
                self.load_minutes()
                
            except Exception as e:
                messagebox.showerror("Error", f"Error guardando acta: {str(e)}")
                print(f"Error detallado: {e}")
        
        # Ahora que save_minute está definida, poblamos el frame de botones
        tk.Button(btn_frame, text="💾 Guardar Cambios", command=save_minute,
                 bg="#27AE60", fg="white", font=('Arial', 11, 'bold'),
                 padx=40, pady=12, relief=tk.RAISED, bd=2).pack(side="left", padx=20)
        
        tk.Button(btn_frame, text="❌ Cancelar", command=form_window.destroy,
                 bg="#E74C3C", fg="white", font=('Arial', 11, 'bold'),
                 padx=40, pady=12, relief=tk.RAISED, bd=2).pack(side="left", padx=20)
        
        # El contenido de esta función ya no requiere botones aquí
        pass
    
    def open_pdf(self, pdf_path):
        """Abrir PDF con el visor predeterminado"""
        try:
            if platform.system() == 'Windows':
                os.startfile(pdf_path)
            elif platform.system() == 'Darwin':  # macOS
                subprocess.call(['open', pdf_path])
            else:  # Linux
                subprocess.call(['xdg-open', pdf_path])
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo abrir el PDF: {str(e)}")
    
    def show_context_menu(self, event):
        """Menú contextual"""
        item = self.minutes_tree.identify_row(event.y)
        if item:
            self.minutes_tree.selection_set(item)
            menu = tk.Menu(self.parent, tearoff=0)
            menu.add_command(label="✏️ Editar", command=self.edit_minute)
            menu.add_separator()
            menu.add_command(label="👁️ Ver PDF", command=self.view_pdf_from_selection)
            menu.add_separator()
            menu.add_command(label="🗑️ Eliminar", command=self.delete_minute)
            menu.post(event.x_root, event.y_root)
    
    def view_pdf_from_selection(self):
        """Ver PDF de la acta seleccionada"""
        selection = self.minutes_tree.selection()
        if not selection:
            return
        
        minute_id = self.minutes_tree.item(selection[0])['values'][0]
        minute = self.db.fetch_one("SELECT pdf_path FROM minutes WHERE id = ?", (minute_id,))
        
        if minute and minute[0]:
            if os.path.exists(minute[0]):
                self.open_pdf(minute[0])
            else:
                messagebox.showerror("Error", "El archivo PDF no existe")
        else:
            messagebox.showinfo("Info", "Esta acta no tiene PDF adjunto")
    
    def delete_minute(self):
        """Eliminar acta seleccionada"""
        selection = self.minutes_tree.selection()
        if not selection:
            return
        
        minute_id = self.minutes_tree.item(selection[0])['values'][0]
        minute_number = self.minutes_tree.item(selection[0])['values'][1]
        
        if messagebox.askyesno("Confirmar", f"¿Está seguro de eliminar el acta {minute_number}?"):
            try:
                # Obtener ruta del PDF antes de eliminar
                minute = self.db.fetch_one("SELECT pdf_path FROM minutes WHERE id = ?", (minute_id,))
                
                # Eliminar de BD
                self.db.execute_query("DELETE FROM minutes WHERE id = ?", (minute_id,))
                
                # Eliminar PDF si existe
                if minute and minute[0] and os.path.exists(minute[0]):
                    try:
                        os.remove(minute[0])
                    except:
                        pass
                
                messagebox.showinfo("Éxito", "Acta eliminada exitosamente")
                self.load_minutes()
                
            except Exception as e:
                messagebox.showerror("Error", f"Error eliminando acta: {str(e)}")
    
    def generate_report(self):
        """Generar reporte de actas"""
        try:
            total = self.db.fetch_one("SELECT COUNT(*) FROM minutes")[0]
            activas = self.db.fetch_one("SELECT COUNT(*) FROM minutes WHERE status = 'Activa'")[0]
            cerradas = self.db.fetch_one("SELECT COUNT(*) FROM minutes WHERE status = 'Cerrada'")[0]
            
            entrega = self.db.fetch_one("SELECT COUNT(*) FROM minutes WHERE type = 'Entrega'")[0]
            salida = self.db.fetch_one("SELECT COUNT(*) FROM minutes WHERE type = 'Salida'")[0]
            entrada = self.db.fetch_one("SELECT COUNT(*) FROM minutes WHERE type = 'Entrada'")[0]
            
            report_text = f"""
📊 REPORTE DE ACTAS

📋 Total de Actas: {total}
✅ Activas: {activas}
🔒 Cerradas: {cerradas}

POR TIPO:
📤 Entrega: {entrega}
📥 Entrada: {entrada}
🚪 Salida: {salida}
            """
            
            messagebox.showinfo("Reporte de Actas", report_text)
            
        except Exception as e:
            messagebox.showerror("Error", f"Error generando reporte: {str(e)}")