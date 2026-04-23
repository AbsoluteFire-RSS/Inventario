import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime
from database import DatabaseManager

class AuditLogViewer:
    """Visor de registro de auditoría para administradores"""
    
    def __init__(self, parent, database_manager, current_user=None):
        self.parent = parent
        self.db = database_manager
        self.current_user = current_user
        self.main_frame = None
        
    def create_view(self):
        """Crear vista principal de auditoría"""
        # Frame principal
        self.main_frame = tk.Frame(self.parent, bg="#F8F9FA")
        
        # Header
        header = tk.Frame(self.main_frame, bg="#8B0000", height=80)
        header.pack(fill="x")
        header.pack_propagate(False)
        
        tk.Label(header, text="🔍 REGISTRO DE AUDITORÍA", 
                font=('Arial', 18, 'bold'), fg="white", bg="#8B0000").pack(expand=True, pady=(10, 0))
        tk.Label(header, text="Control y seguimiento de todas las acciones del sistema", 
                font=('Arial', 11), fg="white", bg="#8B0000").pack(pady=(0, 10))
        
        # Toolbar
        toolbar = tk.Frame(self.main_frame, bg="white", relief=tk.RIDGE, bd=1)
        toolbar.pack(fill="x", padx=10, pady=10)
        
        tk.Button(toolbar, text="🔄 Actualizar", command=self.load_audit_logs,
                 bg="#27AE60", fg="white", font=('Arial', 10, 'bold'), 
                 padx=15, pady=8).pack(side="left", padx=5)
        
        tk.Button(toolbar, text="📊 Exportar CSV", command=self.export_to_csv,
                 bg="#3498DB", fg="white", font=('Arial', 10, 'bold'), 
                 padx=15, pady=8).pack(side="left", padx=5)
        
        tk.Button(toolbar, text="🗑️ Limpiar Logs Antiguos", command=self.clean_old_logs,
                 bg="#E74C3C", fg="white", font=('Arial', 10, 'bold'), 
                 padx=15, pady=8).pack(side="left", padx=5)
        
        # Filter frame
        filter_frame = tk.Frame(toolbar, bg="white")
        filter_frame.pack(side="right", padx=10)
        
        tk.Label(filter_frame, text="🔍 Filtrar:", bg="white", 
                font=('Arial', 10)).pack(side="left", padx=5)
        
        self.filter_var = tk.StringVar()
        self.filter_var.trace('w', lambda *args: self.filter_logs())
        
        filter_entry = ttk.Entry(filter_frame, textvariable=self.filter_var, width=30)
        filter_entry.pack(side="left", padx=5)
        
        tk.Label(filter_frame, text="Usuario:", bg="white", 
                font=('Arial', 10)).pack(side="left", padx=(15, 5))
        
        self.user_filter = ttk.Combobox(filter_frame, width=15, state="readonly")
        self.user_filter.bind("<<ComboboxSelected>>", lambda e: self.filter_logs())
        self.user_filter.pack(side="left")
        
        # Statistics frame
        stats_frame = tk.Frame(self.main_frame, bg="white", relief=tk.RIDGE, bd=1)
        stats_frame.pack(fill="x", padx=10, pady=(0, 10))
        
        self.stats_labels = {}
        stats_container = tk.Frame(stats_frame, bg="white")
        stats_container.pack(fill="x", padx=10, pady=10)
        
        stats_items = [
            ("📊 Total Registros", "total", "#3498DB"),
            ("👤 Usuarios Activos", "users", "#27AE60"),
            ("📝 Acciones Hoy", "today", "#F39C12"),
            ("⚠️ Errores", "errors", "#E74C3C")
        ]
        
        for label, key, color in stats_items:
            frame = tk.Frame(stats_container, bg=color, relief=tk.RAISED, bd=2, width=200)
            frame.pack(side="left", padx=10, fill="both", expand=True)
            frame.pack_propagate(False)
            
            tk.Label(frame, text=label, font=('Arial', 9, 'bold'), 
                    fg="white", bg=color).pack(pady=(5, 0))
            
            value_label = tk.Label(frame, text="0", font=('Arial', 16, 'bold'), 
                                  fg="white", bg=color)
            value_label.pack(pady=(0, 5))
            self.stats_labels[key] = value_label
        
        # Filtro de búsqueda
        search_frame = tk.Frame(filter_frame, bg="white")
        search_frame.pack(side="left", padx=10)
        
        tk.Label(search_frame, text="🔍 Buscar:", bg="white", font=('Arial', 10)).pack(side="left", padx=5)
        
        self.search_var = tk.StringVar()
        self.search_var.trace('w', lambda *args: self.filter_logs())
        ttk.Entry(search_frame, textvariable=self.search_var, width=25).pack(side="left")
        
        # Quick Filters
        quick_filters_frame = tk.Frame(toolbar, bg="white")
        quick_filters_frame.pack(side="left", padx=20)
        
        def set_filter(filter_type):
            self.search_var.set("") # Clear search
            if filter_type == "all":
                self.user_filter.set("Todos") # Changed from "TODOS" to "Todos" to match existing combobox values
                self.filter_logs() # Call filter_logs to refresh with all
            elif filter_type == "errors":
                # This is a bit of a hack since we don't have a dedicated error column, but we search for "error"
                self.user_filter.set("Todos") # Changed from "TODOS" to "Todos"
                self.search_var.set("error") # Trigger search
            elif filter_type == "today":
                # Filter by date today
                today = datetime.now().strftime("%Y-%m-%d")
                self.filter_logs(date_filter=today)

        tk.Button(quick_filters_frame, text="Todos", command=lambda: set_filter("all"),
                 bg="#95A5A6", fg="white", font=('Arial', 8)).pack(side="left", padx=2)
        
        tk.Button(quick_filters_frame, text="⚠️ Errores", command=lambda: set_filter("errors"),
                 bg="#E74C3C", fg="white", font=('Arial', 8)).pack(side="left", padx=2)
                 
        tk.Button(quick_filters_frame, text="📅 Hoy", command=lambda: set_filter("today"),
                 bg="#3498DB", fg="white", font=('Arial', 8)).pack(side="left", padx=2)
        
        # Table frame
        table_frame = tk.Frame(self.main_frame, bg="white", relief=tk.RIDGE, bd=1)
        table_frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        
        # Scrollbars
        v_scroll = ttk.Scrollbar(table_frame, orient="vertical")
        v_scroll.pack(side="right", fill="y")
        
        h_scroll = ttk.Scrollbar(table_frame, orient="horizontal")
        h_scroll.pack(side="bottom", fill="x")
        
        # Treeview
        columns = ("ID", "Fecha/Hora", "Usuario", "Acción", "Detalles")
        
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings",
                                yscrollcommand=v_scroll.set,
                                xscrollcommand=h_scroll.set)
        
        v_scroll.config(command=self.tree.yview)
        h_scroll.config(command=self.tree.xview)
        
        # Configure columns
        col_widths = [60, 150, 120, 200, 400]
        for col, width in zip(columns, col_widths):
            self.tree.heading(col, text=col, command=lambda c=col: self.sort_by_column(c))
            self.tree.column(col, width=width, minwidth=50)
        
        self.tree.pack(fill="both", expand=True, side="left")
        
        # Bindings
        self.tree.bind("<Double-1>", lambda e: self.show_details())
        self.tree.bind("<Button-3>", self.show_context_menu)
        
        # Status bar
        status_frame = tk.Frame(self.main_frame, bg="#34495E", height=30)
        status_frame.pack(fill="x", side="bottom")
        status_frame.pack_propagate(False)
        
        self.status_label = tk.Label(status_frame, text="Listo", 
                                     font=('Arial', 9), fg="white", bg="#34495E")
        self.status_label.pack(side="left", padx=10)
        
        # Load data
        self.load_audit_logs()
        
        return self.main_frame
    
    def load_audit_logs(self):
        """Cargar registros de auditoría desde la base de datos"""
        try:
            # Clear tree
            for item in self.tree.get_children():
                self.tree.delete(item)
            
            # Fetch audit logs
            logs = self.db.fetch_all("""
                SELECT id, timestamp, user, action, details
                FROM audit_log
                ORDER BY timestamp DESC
                LIMIT 1000
            """)
            
            # Populate tree
            for log in logs:
                log_id, timestamp, user, action, details = log
                
                # Format timestamp
                try:
                    dt = datetime.strptime(timestamp, "%Y-%m-%d %H:%M:%S")
                    timestamp_str = dt.strftime("%Y-%m-%d %H:%M:%S")
                except:
                    timestamp_str = timestamp
                
                # Truncate details
                details_str = (details[:100] + "...") if details and len(details) > 100 else (details or "")
                
                values = (log_id, timestamp_str, user or "Sistema", action or "N/A", details_str)
                
                # Add color coding by action type
                tag = ""
                if action and ("error" in action.lower() or "fallo" in action.lower()):
                    tag = "error"
                elif action and ("crear" in action.lower() or "agregar" in action.lower()):
                    tag = "create"
                elif action and ("eliminar" in action.lower() or "borrar" in action.lower()):
                    tag = "delete"
                elif action and ("editar" in action.lower() or "modificar" in action.lower()):
                    tag = "edit"
                else:
                    tag = "normal"
                
                self.tree.insert("", "end", values=values, tags=(tag,))
            
            # Configure tags
            self.tree.tag_configure("error", background="#FFCCCC")
            self.tree.tag_configure("create", background="#CCFFCC")
            self.tree.tag_configure("delete", background="#FFE6CC")
            self.tree.tag_configure("edit", background="#CCE6FF")
            self.tree.tag_configure("normal", background="white")
            
            # Update statistics
            self.update_statistics(logs)
            
            # Update user filter
            users = set(log[2] for log in logs if log[2])
            self.user_filter['values'] = ["Todos"] + sorted(list(users))
            self.user_filter.set("Todos")
            
            # Update status
            count = len(logs)
            self.status_label.config(text=f"Total de registros: {count}")
            
        except Exception as e:
            messagebox.showerror("Error", f"No se pudieron cargar los registros: {str(e)}")
    
    def update_statistics(self, logs):
        """Actualizar estadísticas"""
        try:
            # Total records
            self.stats_labels['total'].config(text=str(len(logs)))
            
            # Unique users
            users = set(log[2] for log in logs if log[2])
            self.stats_labels['users'].config(text=str(len(users)))
            
            # Today's actions
            today = datetime.now().strftime("%Y-%m-%d")
            today_count = sum(1 for log in logs if log[1] and log[1].startswith(today))
            self.stats_labels['today'].config(text=str(today_count))
            
            # Errors
            error_count = sum(1 for log in logs if log[3] and ("error" in log[3].lower() or "fallo" in log[3].lower()))
            self.stats_labels['errors'].config(text=str(error_count))
            
        except Exception as e:
            print(f"Error updating statistics: {e}")
    
    def filter_logs(self, date_filter=None):
        """Filtrar logs según criterios"""
        search_term = self.search_var.get().lower() if hasattr(self, 'search_var') else "" 
        # Fallback if search_var not initialized yet
        
        selected_user = self.user_filter.get()
        
        # Limpiar tree
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Recargar datos si es necesario (para asegurar que tenemos todo antes de filtrar en memoria)
        # En una app real con paginación esto sería diferente, pero aquí cargamos los últimos 1000
        logs = self.db.fetch_all("""
            SELECT id, timestamp, user, action, details
            FROM audit_log
            ORDER BY timestamp DESC
            LIMIT 1000
        """)
        
        filtered = []
        for log in logs:
            # log: id, timestamp, user, action, details
            log_id, timestamp, user, action, details = log
            
            # Check user filter
            if selected_user and selected_user != "Todos" and user != selected_user:
                continue
                
            # Check custom date filter
            if date_filter:
                if date_filter not in str(timestamp):
                    continue

            # Check search term
            searchable = f"{user} {action} {details} {timestamp}".lower()
            if search_term and search_term not in searchable:
                continue
                
            filtered.append(log)
            
        # Update display
        for log in filtered:
            log_id, timestamp, user, action, details = log
            
             # Format and add
            try:
                dt = datetime.strptime(timestamp, "%Y-%m-%d %H:%M:%S")
                timestamp_str = dt.strftime("%Y-%m-%d %H:%M:%S")
            except:
                timestamp_str = timestamp
            
            details_str = (details[:100] + "...") if details and len(details) > 100 else (details or "")
            values = (log_id, timestamp_str, user or "Sistema", action or "N/A", details_str)
            
            tag = ""
            if action and ("error" in action.lower() or "fallo" in action.lower()):
                tag = "error"
            elif action and ("crear" in action.lower() or "agregar" in action.lower()):
                tag = "create"
            elif action and ("eliminar" in action.lower() or "borrar" in action.lower()):
                tag = "delete"
            elif action and ("eliminar" in action.lower() or "borrar" in action.lower()):
                tag = "delete"
            elif action and ("editar" in action.lower() or "modificar" in action.lower()):
                tag = "edit"
            else:
                tag = "normal"
            
            self.tree.insert("", "end", values=values, tags=(tag,))
            
        # Update status
        self.status_label.config(text=f"Registros mostrados: {len(filtered)}")
    
    def show_details(self):
        """Mostrar detalles completos del registro"""
        selection = self.tree.selection()
        if not selection:
            return
        
        values = self.tree.item(selection[0])['values']
        log_id = values[0]
        
        # Fetch full log details
        log = self.db.fetch_one("SELECT * FROM audit_log WHERE id = ?", (log_id,))
        if log:
            log_id, user, action, details, timestamp = log
            
            # Create details window
            detail_window = tk.Toplevel(self.parent)
            detail_window.title("Detalles del Registro")
            detail_window.geometry("600x400")
            detail_window.configure(bg="white")
            
            # Header
            header = tk.Frame(detail_window, bg="#2C3E50", height=50)
            header.pack(fill="x")
            header.pack_propagate(False)
            
            tk.Label(header, text="📋 Detalles del Registro de Auditoría", 
                    font=('Arial', 14, 'bold'), fg="white", bg="#2C3E50").pack(expand=True)
            
            # Content
            content = tk.Frame(detail_window, bg="white")
            content.pack(fill="both", expand=True, padx=20, pady=20)
            
            fields = [
                ("ID:", str(log_id)),
                ("Fecha/Hora:", timestamp),
                ("Usuario:", user or "Sistema"),
                ("Acción:", action or "N/A"),
                ("Detalles:", details or "Sin detalles")
            ]
            
            for i, (label, value) in enumerate(fields):
                tk.Label(content, text=label, font=('Arial', 10, 'bold'), 
                        bg="white").grid(row=i, column=0, sticky="nw", pady=5, padx=5)
                
                if label == "Detalles:":
                    text_widget = tk.Text(content, width=50, height=10, font=('Arial', 10), wrap="word")
                    text_widget.insert("1.0", value)
                    text_widget.config(state="disabled")
                    text_widget.grid(row=i, column=1, pady=5, padx=5, sticky="nsew")
                    content.grid_rowconfigure(i, weight=1)
                else:
                    tk.Label(content, text=value, font=('Arial', 10), 
                            bg="white").grid(row=i, column=1, sticky="w", pady=5, padx=5)
            
            content.grid_columnconfigure(1, weight=1)
            
            # Close button
            tk.Button(detail_window, text="Cerrar", command=detail_window.destroy,
                     bg="#95A5A6", fg="white", font=('Arial', 10, 'bold'),
                     padx=20, pady=10).pack(pady=10)
    
    def export_to_csv(self):
        """Exportar registros a CSV"""
        try:
            filename = filedialog.asksaveasfilename(
                defaultextension=".csv",
                filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
                initialfile=f"audit_log_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            )
            
            if filename:
                logs = self.db.fetch_all("""
                    SELECT id, timestamp, user, action, details
                    FROM audit_log
                    ORDER BY timestamp DESC
                """)
                
                import csv
                with open(filename, 'w', newline='', encoding='utf-8') as f:
                    writer = csv.writer(f)
                    writer.writerow(["ID", "Fecha/Hora", "Usuario", "Acción", "Detalles"])
                    writer.writerows(logs)
                
                messagebox.showinfo("Éxito", f"Registros exportados a:\n{filename}")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo exportar: {str(e)}")
    
    def clean_old_logs(self):
        """Limpiar registros antiguos (más de 1 año)"""
        if messagebox.askyesno("Confirmar", 
                              "¿Está seguro de eliminar registros de más de 1 año?\n\nEsta acción no se puede deshacer."):
            try:
                one_year_ago = datetime.now().replace(year=datetime.now().year - 1).strftime("%Y-%m-%d")
                
                self.db.execute_query("""
                    DELETE FROM audit_log 
                    WHERE timestamp < ?
                """, (one_year_ago,))
                
                messagebox.showinfo("Éxito", "Registros antiguos eliminados correctamente")
                self.load_audit_logs()
            except Exception as e:
                messagebox.showerror("Error", f"No se pudieron eliminar los registros: {str(e)}")
    
    def show_context_menu(self, event):
        """Mostrar menú contextual"""
        item = self.tree.identify_row(event.y)
        if item:
            self.tree.selection_set(item)
            menu = tk.Menu(self.parent, tearoff=0)
            menu.add_command(label="📋 Ver Detalles", command=self.show_details)
            menu.post(event.x_root, event.y_root)
    
    def sort_by_column(self, col):
        """Ordenar por columna"""
        items = [(self.tree.set(item, col), item) for item in self.tree.get_children('')]
        items.sort(reverse=True)  # Most recent first
        
        for index, (val, item) in enumerate(items):
            self.tree.move(item, '', index)
    
    def pack(self, **kwargs):
        """Empaquetar el frame principal"""
        if self.main_frame:
            self.main_frame.pack(**kwargs)
