import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime
import os
from database import DatabaseManager

# Colores institucionales
COLOR_PRIMARY = "#7A0026"  # Vinotinto SENIAT
COLOR_SECONDARY = "#2C3E50" # Azul oscuro
COLOR_SUCCESS = "#27AE60"   # Verde
COLOR_DANGER = "#E74C3C"    # Rojo
COLOR_WARNING = "#F39C12"   # Naranja
COLOR_INFO = "#3498DB"      # Azul claro
COLOR_BG = "#F5F5F5"        # Gris claro

class DocumentsManager:
    """Gestor completo de documentos y memos"""
    
    def __init__(self, parent, database_manager, current_user=None):
        self.parent = parent
        self.db = database_manager
        self.current_user = current_user
        self.main_frame = None
        
    def create_view(self):
        """Crear vista principal de documentos"""
        # Frame principal
        self.main_frame = tk.Frame(self.parent, bg="#F8F9FA")
        
        # Header
        header = tk.Frame(self.main_frame, bg="#2C3E50", height=60)
        header.pack(fill="x")
        header.pack_propagate(False)
        
        tk.Label(header, text="📄 Gestión de Documentos y Memos", 
                font=('Arial', 16, 'bold'), fg="white", bg="#2C3E50").pack(expand=True)
        
        # Toolbar
        toolbar = tk.Frame(self.main_frame, bg="white", relief=tk.RIDGE, bd=1)
        toolbar.pack(fill="x", padx=10, pady=10)
        
        tk.Button(toolbar, text="➕ Nuevo Documento", command=self.add_document,
                 bg="#27AE60", fg="white", font=('Arial', 10, 'bold'), 
                 padx=15, pady=8).pack(side="left", padx=5)
        
        tk.Button(toolbar, text="✏️ Editar", command=self.edit_document,
                 bg="#3498DB", fg="white", font=('Arial', 10, 'bold'), 
                 padx=15, pady=8).pack(side="left", padx=5)
        
        tk.Button(toolbar, text="🗑️ Eliminar", command=self.delete_document,
                 bg="#E74C3C", fg="white", font=('Arial', 10, 'bold'), 
                 padx=15, pady=8).pack(side="left", padx=5)
        
        tk.Button(toolbar, text="🔄 Actualizar", command=self.load_documents,
                 bg="#95A5A6", fg="white", font=('Arial', 10, 'bold'), 
                 padx=15, pady=8).pack(side="left", padx=5)
        
        # Search frame avanzado
        search_frame = tk.LabelFrame(toolbar, text="🔍 Búsqueda Avanzada", bg="white", font=('Arial', 9, 'bold'), padx=10, pady=5)
        search_frame.pack(side="right", padx=10, pady=5)
        
        # Filtro Texto
        tk.Label(search_frame, text="Texto:", bg="white", font=('Arial', 9)).grid(row=0, column=0, padx=5)
        self.search_var = tk.StringVar()
        self.search_var.trace('w', lambda *args: self.filter_documents())
        ttk.Entry(search_frame, textvariable=self.search_var, width=20).grid(row=0, column=1, padx=5)
        
        # Filtro Importancia
        tk.Label(search_frame, text="Prioridad:", bg="white", font=('Arial', 9)).grid(row=0, column=2, padx=5)
        self.filter_importance = tk.StringVar(value="Todas")
        cmb_imp = ttk.Combobox(search_frame, textvariable=self.filter_importance, 
                              values=["Todas", "Alta", "Media", "Baja"], width=10, state="readonly")
        cmb_imp.grid(row=0, column=3, padx=5)
        cmb_imp.bind("<<ComboboxSelected>>", lambda e: self.filter_documents())
        
        # Filtro Respondido
        tk.Label(search_frame, text="Estado:", bg="white", font=('Arial', 9)).grid(row=0, column=4, padx=5)
        self.filter_status = tk.StringVar(value="Todos")
        cmb_stat = ttk.Combobox(search_frame, textvariable=self.filter_status, 
                               values=["Todos", "Respondidos", "Pendientes"], width=12, state="readonly")
        cmb_stat.grid(row=0, column=5, padx=5)
        cmb_stat.bind("<<ComboboxSelected>>", lambda e: self.filter_documents())
        
        # Botón limpiar
        tk.Button(search_frame, text="🧹", command=self.clear_search, bg="#F0F0F0", relief="flat").grid(row=0, column=6, padx=5)
        
        # Table frame
        table_frame = tk.Frame(self.main_frame, bg="white", relief=tk.RIDGE, bd=1)
        table_frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        
        # Scrollbars
        v_scroll = ttk.Scrollbar(table_frame, orient="vertical")
        v_scroll.pack(side="right", fill="y")
        
        h_scroll = ttk.Scrollbar(table_frame, orient="horizontal")
        h_scroll.pack(side="bottom", fill="x")
        
        # Treeview
        columns = ("ID", "Número Memo", "Fecha Memo", "Fecha Recibido", 
                  "Remitente", "Importancia", "Respondido", "Observaciones", "PDF")
        
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings",
                                yscrollcommand=v_scroll.set,
                                xscrollcommand=h_scroll.set)
        
        v_scroll.config(command=self.tree.yview)
        h_scroll.config(command=self.tree.xview)
        
        # Configure columns
        col_widths = [50, 110, 90, 90, 140, 90, 80, 180, 50]
        for col, width in zip(columns, col_widths):
            self.tree.heading(col, text=col, command=lambda c=col: self.sort_by_column(c))
            self.tree.column(col, width=width, minwidth=50)
        
        self.tree.pack(fill="both", expand=True, side="left")
        
        # Bindings
        self.tree.bind("<Double-1>", lambda e: self.edit_document())
        self.tree.bind("<Button-3>", self.show_context_menu)
        
        # Status bar
        status_frame = tk.Frame(self.main_frame, bg="#34495E", height=30)
        status_frame.pack(fill="x", side="bottom")
        status_frame.pack_propagate(False)
        
        self.status_label = tk.Label(status_frame, text="Listo", 
                                     font=('Arial', 9), fg="white", bg="#34495E")
        self.status_label.pack(side="left", padx=10)
        
        # Load data
        self.load_documents()
        
        return self.main_frame
    
    def load_documents(self):
        """Cargar documentos desde la base de datos"""
        try:
            # Clear tree
            for item in self.tree.get_children():
                self.tree.delete(item)
            
            # Fetch documents including pdf_path
            documents = self.db.fetch_all("""
                SELECT id, memo_number, memo_date, received_date, 
                       sender, importance, is_answered, observations, pdf_path
                FROM documents
                ORDER BY received_date DESC, memo_number DESC
            """)
            
            # Populate tree
            for doc in documents:
                doc_id, memo_num, memo_date, recv_date, sender, importance, is_answered, obs, pdf_path = doc
                
                # Format dates
                memo_date_str = memo_date if memo_date else "N/A"
                recv_date_str = recv_date if recv_date else "N/A"
                
                # Format answered status
                answered_str = "✓ Sí" if is_answered else "✗ No"
                
                # Truncate observations
                obs_str = (obs[:50] + "...") if obs and len(obs) > 50 else (obs or "")
                
                # PDF Indicator
                pdf_indicator = "✓" if pdf_path else ""
                
                values = (doc_id, memo_num, memo_date_str, recv_date_str, 
                         sender or "N/A", importance or "N/A", answered_str, obs_str, pdf_indicator)
                
                # Add color coding by importance
                tag = "high" if importance == "Alta" else ("medium" if importance == "Media" else "low")
                
                self.tree.insert("", "end", values=values, tags=(tag,))
            
            # Configure tags
            self.tree.tag_configure("high", background="#FFCCCC")
            self.tree.tag_configure("medium", background="#FFFFCC")
            self.tree.tag_configure("low", background="#CCFFCC")
            
            # Update status
            count = len(documents)
            self.status_label.config(text=f"Total de documentos: {count}")
            
        except Exception as e:
            messagebox.showerror("Error", f"No se pudieron cargar los documentos: {str(e)}")
    
    def filter_documents(self):
        """Filtrar documentos según criterios avanzados"""
        search_term = self.search_var.get().lower()
        imp_filter = self.filter_importance.get()
        stat_filter = self.filter_status.get()
        
        # Clear tree
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Fetch data
        documents = self.db.fetch_all("""
            SELECT id, memo_number, memo_date, received_date, 
                   sender, importance, is_answered, observations, pdf_path
            FROM documents
            ORDER BY received_date DESC, memo_number DESC
        """)
        
        visible_count = 0
        for doc in documents:
            doc_id, memo_num, memo_date, recv_date, sender, importance, is_answered, obs, pdf_path = doc
            
            # 1. Filtro por Prioridad
            if imp_filter != "Todas" and importance != imp_filter:
                continue
                
            # 2. Filtro por Estado
            if stat_filter == "Respondidos" and not is_answered: continue
            if stat_filter == "Pendientes" and is_answered: continue
            
            # 3. Filtro por Texto
            searchable = f"{memo_num} {sender or ''} {obs or ''} {memo_date or ''} {recv_date or ''}".lower()
            if search_term and search_term not in searchable:
                continue
            
            # Format and add
            memo_date_str = memo_date if memo_date else "N/A"
            recv_date_str = recv_date if recv_date else "N/A"
            answered_str = "✓ Sí" if is_answered else "✗ No"
            obs_str = (obs[:50] + "...") if obs and len(obs) > 50 else (obs or "")
            pdf_indicator = "✓" if pdf_path else ""
            
            values = (doc_id, memo_num, memo_date_str, recv_date_str, 
                     sender or "N/A", importance or "N/A", answered_str, obs_str, pdf_indicator)
            
            tag = "high" if importance == "Alta" else ("medium" if importance == "Media" else "low")
            self.tree.insert("", "end", values=values, tags=(tag,))
            visible_count += 1
            
        self.status_label.config(text=f"Filtrados: {visible_count} documentos")

    def clear_search(self):
        """Limpiar todos los filtros de búsqueda"""
        self.search_var.set("")
        self.filter_importance.set("Todas")
        self.filter_status.set("Todos")
        self.filter_documents()
    
    def add_document(self):
        """Agregar nuevo documento"""
        self.open_document_modal()
    
    def edit_document(self, event=None):
        """Editar documento seleccionado"""
        try:
            selection = self.tree.selection()
            if selection:
                # Get ID from tree
                tree_values = self.tree.item(selection[0])['values']
                doc_id = tree_values[0]
                # Pass ID only
                self.open_document_modal(doc_id)
        except Exception as e:
            pass # Ignore double click on header or empty area
    
    def delete_document(self):
        """Eliminar documento seleccionado"""
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Sin Selección", "Por favor seleccione un documento para eliminar")
            return
        
        values = self.tree.item(selection[0])['values']
        doc_id = values[0]
        memo_num = values[1]
        
        if messagebox.askyesno("Confirmar Eliminación", 
                              f"¿Está seguro de eliminar el documento '{memo_num}'?\n\nEsta acción no se puede deshacer."):
            try:
                # Get PDF path before deleting from DB
                pdf_path_to_delete = self.db.fetch_one("SELECT pdf_path FROM documents WHERE id = ?", (doc_id,))
                
                self.db.execute_query("DELETE FROM documents WHERE id = ?", (doc_id,))
                
                # Delete associated PDF file if it exists and is in our managed directory
                if pdf_path_to_delete and pdf_path_to_delete[0]:
                    path = pdf_path_to_delete[0]
                    base_dir = os.path.dirname(os.path.abspath(__file__))
                    docs_dir = os.path.join(base_dir, "document_files")
                    if os.path.exists(path) and os.path.abspath(path).startswith(os.path.abspath(docs_dir)):
                        os.remove(path)
                        print(f"Deleted PDF file: {path}")

                messagebox.showinfo("Éxito", "Documento eliminado correctamente")
                self.load_documents()
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo eliminar el documento: {str(e)}")
    
    def open_document_modal(self, doc_id=None):
        """Abrir modal para agregar/editar documento"""
        existing_data = None
        if doc_id:
            existing_data = self.db.fetch_one("""
                SELECT id, memo_number, memo_date, received_date, sender, 
                       importance, observations, is_answered, pdf_path 
                FROM documents WHERE id = ?
            """, (doc_id,))
            if not existing_data:
                messagebox.showerror("Error", "No se encontró el documento")
                return

        modal = tk.Toplevel(self.parent)
        modal.title("Documento" if not existing_data else "Editar Documento")
        modal.geometry("750x800")
        modal.resizable(True, True)
        modal.grab_set()
        
        # Header (Top)
        header = tk.Frame(modal, bg="#2C3E50", height=60)
        header.pack(side="top", fill="x")
        header.pack_propagate(False)
        
        title = "📄 Nuevo Documento" if not existing_data else "✏️ Editar Documento"
        tk.Label(header, text=title, font=('Arial', 14, 'bold'), 
                fg="white", bg="#2C3E50").pack(expand=True)
        
        # Content with Scrollbar (Center)
        # We will pack the canvas after the buttons frame is created but buttons are not yet populated
        canvas = tk.Canvas(modal, bg="white", highlightthickness=0)
        scrollbar = ttk.Scrollbar(modal, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg="white", padx=25, pady=25)

        # Buttons (Bottom) - PACK FIRST at BOTTOM
        btn_frame = tk.Frame(modal, bg="#F9F9F9", pady=15, highlightthickness=1, highlightbackground="#EEE")
        btn_frame.pack(side="bottom", fill="x")

        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        canvas_window = canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        
        def on_canvas_configure(e):
            canvas.itemconfig(canvas_window, width=e.width)
        canvas.bind("<Configure>", on_canvas_configure)

        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        form_frame = scrollable_frame
        
        entries = {}
        
        # Filas con 2 columnas para optimizar espacio
        # Fila 0: Número y Importancia
        tk.Label(form_frame, text="Número de Memo:", bg="white", font=('Arial', 10, 'bold')).grid(row=0, column=0, sticky="w", pady=5)
        ent_memo = ttk.Entry(form_frame, width=25)
        ent_memo.grid(row=0, column=1, sticky="w", pady=5, padx=(0, 20))
        entries['memo_number'] = ent_memo
        
        tk.Label(form_frame, text="Importancia:", bg="white", font=('Arial', 10, 'bold')).grid(row=0, column=2, sticky="w", pady=5)
        cmb_imp = ttk.Combobox(form_frame, values=["Alta", "Media", "Baja"], state="readonly", width=23)
        cmb_imp.set("Media")
        cmb_imp.grid(row=0, column=3, sticky="w", pady=5)
        entries['importance'] = cmb_imp
        
        # Fila 1: Fechas
        tk.Label(form_frame, text="Fecha del Memo:", bg="white", font=('Arial', 10, 'bold')).grid(row=1, column=0, sticky="w", pady=5)
        ent_date = ttk.Entry(form_frame, width=25)
        ent_date.grid(row=1, column=1, sticky="w", pady=5, padx=(0, 20))
        entries['memo_date'] = ent_date
        
        tk.Label(form_frame, text="Fecha Recibido:", bg="white", font=('Arial', 10, 'bold')).grid(row=1, column=2, sticky="w", pady=5)
        ent_recv = ttk.Entry(form_frame, width=25)
        ent_recv.grid(row=1, column=3, sticky="w", pady=5)
        entries['received_date'] = ent_recv
        
        # Fila 2: Remitente
        tk.Label(form_frame, text="Remitente:", bg="white", font=('Arial', 10, 'bold')).grid(row=2, column=0, sticky="w", pady=5)
        ent_sender = ttk.Entry(form_frame, width=65)
        ent_sender.grid(row=2, column=1, columnspan=3, sticky="ew", pady=5)
        entries['sender'] = ent_sender
        
        # Fila 3: Observaciones
        tk.Label(form_frame, text="Observaciones:", bg="white", font=('Arial', 10, 'bold')).grid(row=3, column=0, sticky="nw", pady=5)
        txt_obs = tk.Text(form_frame, width=65, height=4, font=('Arial', 10))
        txt_obs.grid(row=3, column=1, columnspan=3, sticky="ew", pady=5)
        entries['observations'] = txt_obs
        
        pdf_row = 4
        
        # Gestión de PDF mejorada
        pdf_section = tk.LabelFrame(form_frame, text="📄 Gestión de Archivo PDF", bg="white", 
                                   font=('Arial', 10, 'bold'), padx=10, pady=10)
        pdf_section.grid(row=pdf_row, column=0, columnspan=4, sticky="ew", pady=15)
        
        existing_pdf = existing_data[8] if existing_data and len(existing_data) > 8 else None
        pdf_path_var = tk.StringVar(value=existing_pdf or "")
        form_frame.keep = pdf_path_var # Prevent GC
        
        pdf_info_frame = tk.Frame(pdf_section, bg="white")
        pdf_info_frame.pack(fill="x", pady=(0, 10))
        
        pdf_label = tk.Label(pdf_info_frame, text="No hay archivo adjunto" if not pdf_path_var.get() else f"📎 {os.path.basename(pdf_path_var.get())}", 
                            bg="white", fg=COLOR_PRIMARY if pdf_path_var.get() else "#666", 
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
                pdf_path_var.set(file_path)
                # pdf_label.config(text=os.path.basename(file_path)) # Handled by trace
                update_pdf_buttons() # Force update

        def open_pdf():
            path = pdf_path_var.get()
            if path and os.path.exists(path):
                try:
                    os.startfile(path)
                except Exception as e:
                    messagebox.showerror("Error", f"No se pudo abrir el PDF: {e}")
            else:
                messagebox.showerror("Error", "El archivo no existe")

        def download_pdf():
            path = pdf_path_var.get()
            if path and os.path.exists(path):
                save_path = filedialog.asksaveasfilename(
                    title="Guardar PDF como...",
                    defaultextension=".pdf",
                    initialfile=os.path.basename(path),
                    filetypes=[("PDF files", "*.pdf")]
                )
                if save_path:
                    try:
                        import shutil
                        shutil.copy2(path, save_path)
                        messagebox.showinfo("Éxito", "PDF descargado correctamente")
                    except Exception as e:
                        messagebox.showerror("Error", f"No se pudo guardar: {e}")
        
        # Los botones se cargarán dinámicamente en update_pdf_buttons
        pass

        def delete_pdf():
            if messagebox.askyesno("Confirmar", "¿Eliminar PDF adjunto?"):
                pdf_path_var.set("")
                pdf_label.config(text="No seleccionado")
                update_pdf_buttons()

        # El botón de eliminar se maneja dinámicamente en update_pdf_buttons
        pass

        def update_pdf_buttons(*args):
            # Limpiar botones anteriores
            for child in pdf_btn_frame.winfo_children():
                child.destroy()
                
            # Botón Cargar siempre visible
            tk.Button(pdf_btn_frame, text="📂 Cargar documento", command=upload_pdf,
                     bg="#3498DB", fg="white", font=('Arial', 9, 'bold'), padx=15, pady=5).pack(side="left", padx=5)
            
            if pdf_path_var.get():
                # Botones de acción si hay PDF
                tk.Button(pdf_btn_frame, text="👁️ Previsualizar", command=open_pdf, 
                         bg="#27AE60", fg="white", font=('Arial', 9, 'bold'), padx=15, pady=5).pack(side="left", padx=5)
                
                tk.Button(pdf_btn_frame, text="💾 Descargar", command=download_pdf,
                         bg="#E67E22", fg="white", font=('Arial', 9, 'bold'), padx=15, pady=5).pack(side="left", padx=5)
                
                tk.Button(pdf_btn_frame, text="🗑️ Eliminar", command=delete_pdf,
                         bg="#E74C3C", fg="white", font=('Arial', 9, 'bold'), padx=15, pady=5).pack(side="left", padx=5)
                
                pdf_label.config(text=f"📎 {os.path.basename(pdf_path_var.get())}", fg="#7A0026")
            else:
                pdf_label.config(text="No hay archivo adjunto", fg="#666")
        
        # Eliminar lógica de traza antigua y re-vincular
        for trace_id in pdf_path_var.trace_vinfo():
             pdf_path_var.trace_vdelete("w", trace_id[1])
             
        pdf_path_var.trace("w", update_pdf_buttons)
        update_pdf_buttons()  # Estado inicial

        # Checkbox for answered
        answered_var = tk.BooleanVar()
        tk.Checkbutton(form_frame, text="✓ Documento Respondido", 
                      variable=answered_var, bg="white", 
                      font=('Arial', 10, 'bold')).grid(row=pdf_row+1, column=0, 
                                                       columnspan=2, sticky="w", pady=10)
        
        # Load existing data
        if existing_data:
            doc_id, memo_num, memo_date, recv_date, sender, importance, obs, is_answered, pdf_path = existing_data
            
            entries['memo_number'].delete(0, tk.END)
            entries['memo_number'].insert(0, memo_num or "")
            
            entries['memo_date'].delete(0, tk.END)
            entries['memo_date'].insert(0, memo_date or "")
            
            entries['received_date'].delete(0, tk.END)
            entries['received_date'].insert(0, recv_date or "")
            
            entries['sender'].delete(0, tk.END)
            entries['sender'].insert(0, sender or "")
            
            if importance:
                entries['importance'].set(importance)
            
            if obs:
                entries['observations'].delete("1.0", tk.END)
                entries['observations'].insert("1.0", obs)
            
            answered_var.set(bool(is_answered))
            pdf_path_var.set(pdf_path or "")
            update_pdf_buttons()
        
        # Save function
        def save():
            try:
                memo_number = entries['memo_number'].get().strip()
                memo_date = entries['memo_date'].get().strip()
                received_date = entries['received_date'].get().strip()
                sender = entries['sender'].get().strip()
                importance = entries['importance'].get()
                observations = entries['observations'].get("1.0", "end-1c").strip()
                is_answered = 1 if answered_var.get() else 0
                final_pdf = pdf_path_var.get()
                
                # Copiar PDF a almacenamiento local si es nuevo/cambiado
                if final_pdf and final_pdf != (existing_data[8] if existing_data and len(existing_data)>8 else None):
                    import shutil
                    base_dir = os.path.dirname(os.path.abspath(__file__))
                    docs_dir = os.path.join(base_dir, "storage", "documents")
                    if not os.path.exists(docs_dir):
                        os.makedirs(docs_dir, exist_ok=True)
                    
                    filename = f"doc_{memo_number.replace('/', '_')}_{os.path.basename(final_pdf)}"
                    dest_path = os.path.join(docs_dir, filename)
                    
                    try:
                        shutil.copy2(final_pdf, dest_path)
                        final_pdf = dest_path
                    except Exception as copy_err:
                        messagebox.showerror("Error de Archivo", f"No se pudo guardar el PDF en el servidor local:\n{copy_err}")
                        return
                
                # Validation
                if not memo_number:
                    messagebox.showwarning("Campo Requerido", "El número de memo es obligatorio")
                    return
                
                if existing_data:
                    # Update
                    self.db.execute_query("""
                        UPDATE documents 
                        SET memo_number=?, memo_date=?, received_date=?, 
                            sender=?, importance=?, observations=?, is_answered=?, pdf_path=?
                        WHERE id=?
                    """, (memo_number, memo_date, received_date, sender, 
                          importance, observations, is_answered, final_pdf, existing_data[0]))
                    messagebox.showinfo("Éxito", "Documento actualizado correctamente")
                else:
                    # Insert
                    self.db.execute_query("""
                        INSERT INTO documents (memo_number, memo_date, received_date, 
                                             sender, importance, observations, is_answered, pdf_path)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """, (memo_number, memo_date, received_date, sender, 
                          importance, observations, is_answered, final_pdf))
                    messagebox.showinfo("Éxito", "Documento creado correctamente")
                
                self.load_documents()
                modal.destroy()
                
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo guardar el documento: {str(e)}")
        
        # Ahora que save está definida, poblamos el frame de botones
        tk.Button(btn_frame, text="💾 Guardar Cambios", command=save,
                 bg=COLOR_SUCCESS, fg="white", font=('Arial', 11, 'bold'),
                 padx=40, pady=12, relief=tk.RAISED, bd=2).pack(side="left", padx=20)
        
        tk.Button(btn_frame, text="❌ Cancelar", command=modal.destroy,
                 bg=COLOR_DANGER, fg="white", font=('Arial', 11, 'bold'),
                 padx=40, pady=12, relief=tk.RAISED, bd=2).pack(side="left", padx=20)
    
    def show_context_menu(self, event):
        """Mostrar menú contextual"""
        item = self.tree.identify_row(event.y)
        if item:
            self.tree.selection_set(item)
            menu = tk.Menu(self.parent, tearoff=0)
            menu.add_command(label="✏️ Editar", command=self.edit_document)
            menu.add_separator()
            
            # Add PDF options to context menu
            values = self.tree.item(item)['values']
            doc_id = values[0]
            doc = self.db.fetch_one("SELECT pdf_path FROM documents WHERE id = ?", (doc_id,))
            if doc and doc[0]:
                menu.add_command(label="👁️ Ver PDF", command=lambda: self.view_pdf(doc[0]))
                menu.add_command(label="💾 Descargar PDF", command=lambda: self.download_pdf(doc[0]))
                menu.add_separator()
            
            menu.add_command(label="🗑️ Eliminar", command=self.delete_document, foreground="red")
            menu.post(event.x_root, event.y_root)

    def view_pdf(self, path):
         if path and os.path.exists(path):
            try:
                os.startfile(path)
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo abrir el PDF: {e}")
         else:
            messagebox.showerror("Error", "El archivo no existe")

    def download_pdf(self, path):
        if path and os.path.exists(path):
            save_path = filedialog.asksaveasfilename(
                title="Guardar PDF como...",
                defaultextension=".pdf",
                initialfile=os.path.basename(path),
                filetypes=[("PDF files", "*.pdf")]
            )
            if save_path:
                try:
                    import shutil
                    shutil.copy2(path, save_path)
                    messagebox.showinfo("Éxito", "PDF descargado correctamente")
                except Exception as e:
                    messagebox.showerror("Error", f"No se pudo guardar: {e}")
    
    def sort_by_column(self, col):
        """Ordenar por columna"""
        # Simple sort implementation
        items = [(self.tree.set(item, col), item) for item in self.tree.get_children('')]
        items.sort()
        
        for index, (val, item) in enumerate(items):
            self.tree.move(item, '', index)
    
    def pack(self, **kwargs):
        """Empaquetar el frame principal"""
        if self.main_frame:
            self.main_frame.pack(**kwargs)
