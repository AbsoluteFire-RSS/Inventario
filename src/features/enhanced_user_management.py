import tkinter as tk
from tkinter import ttk, messagebox
from src.core.database import DatabaseManager

class EnhancedUserManager:
    """Gestión de usuarios mejorada con campos adicionales"""
    
    def __init__(self, parent, database_manager, current_user=None, audit_callback=None):
        self.parent = parent
        self.db = database_manager
        self.current_user = current_user
        self.audit_callback = audit_callback  # Callback to log audit events
        
    def show_user_management_window(self):
        """Mostrar ventana de gestión de usuarios mejorada"""
        modal = tk.Toplevel(self.parent)
        modal.title("👥 Gestión de Usuarios")
        modal.geometry("900x700")
        modal.configure(bg="white")
        modal.grab_set()
        
        # Header
        header = tk.Frame(modal, bg="#2C3E50", height=60)
        header.pack(fill="x")
        header.pack_propagate(False)
        
        tk.Label(header, text="👥 Gestión de Usuarios y Permisos", 
                font=('Arial', 16, 'bold'), fg="white", bg="#2C3E50").pack(expand=True)
        
        # Main container
        main_frame = tk.Frame(modal, bg="white")
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Left panel - User list
        left_panel = tk.Frame(main_frame, bg="white")
        left_panel.pack(side="left", fill="both", expand=True, padx=(0, 10))
        
        tk.Label(left_panel, text="Lista de Usuarios Registrados", 
                font=('Arial', 12, 'bold'), bg="white").pack(anchor="w", pady=(0, 10))
        
        # Table with scrollbars
        table_container = tk.Frame(left_panel)
        table_container.pack(fill="both", expand=True)
        
        # Scrollbar
        v_scrollbar = ttk.Scrollbar(table_container, orient="vertical")
        v_scrollbar.pack(side="right", fill="y")
        
        # Treeview
        columns = ("ID", "Usuario", "Nombre", "Apellido", "Cédula", "Rol", "Email", "Teléfono", "Dependencia")
        self.user_tree = ttk.Treeview(table_container, columns=columns, show="headings",
                                     yscrollcommand=v_scrollbar.set)
        
        col_widths = [40, 100, 120, 120, 100, 80, 150, 100, 120]
        for col, width in zip(columns, col_widths):
            self.user_tree.heading(col, text=col)
            self.user_tree.column(col, width=width, minwidth=50)
        
        v_scrollbar.config(command=self.user_tree.yview)
        self.user_tree.pack(fill="both", expand=True, side="left")
        
        # Bind double click for edit
        self.user_tree.bind("<Double-1>", lambda e: self.edit_user())
        self.user_tree.bind("<Button-3>", self.show_user_context_menu)
        
        # Right panel - User form
        right_panel = tk.Frame(main_frame, bg="#F8F9FA", relief=tk.RIDGE, bd=2, width=350)
        right_panel.pack(side="right", fill="y")
        right_panel.pack_propagate(False)
        
        tk.Label(right_panel, text="📝 Formulario de Usuario", 
                font=('Arial', 12, 'bold'), bg="#F8F9FA").pack(pady=10)
        
        # Form fields
        form_frame = tk.Frame(right_panel, bg="#F8F9FA")
        form_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Campo ID (readonly)
        tk.Label(form_frame, text="ID:", bg="#F8F9FA", font=('Arial', 9, 'bold')).grid(row=0, column=0, sticky="w", pady=3)
        self.user_id_var = tk.StringVar()
        self.user_id_entry = ttk.Entry(form_frame, textvariable=self.user_id_var, state="readonly", width=30)
        self.user_id_entry.grid(row=0, column=1, pady=3, padx=5)
        
        # Campos del usuario
        fields = [
            ("Usuario:", "username", "entry"),
            ("Contraseña:", "password", "password"),
            ("Nombre:", "first_name", "entry"),
            ("Apellido:", "last_name", "entry"),
            ("Cédula:", "id_number", "entry"),
            ("Email:", "email", "entry"),
            ("Teléfono:", "phone", "entry"),
            ("Dependencia:", "department", "entry"),
            ("Rol:", "role", "combo", ["Usuario", "Administrador"])
        ]
        
        self.user_entries = {}
        
        for i, (label, field_name, field_type, *options) in enumerate(fields, start=1):
            tk.Label(form_frame, text=label, bg="#F8F9FA", font=('Arial', 9)).grid(row=i, column=0, sticky="w", pady=3)
            
            if field_type == "entry":
                entry = ttk.Entry(form_frame, width=30)
            elif field_type == "password":
                entry = ttk.Entry(form_frame, show="*", width=30)
            elif field_type == "combo":
                entry = ttk.Combobox(form_frame, values=options[0], width=28, state="readonly")
            
            entry.grid(row=i, column=1, pady=3, padx=5)
            self.user_entries[field_name] = entry
        
        # Buttons
        button_frame = tk.Frame(right_panel, bg="#F8F9FA")
        button_frame.pack(fill="x", padx=20, pady=10)
        
        tk.Button(button_frame, text="👤 Nuevo Usuario", command=self.clear_form,
                 bg="#27AE60", fg="white", font=('Arial', 9, 'bold'), width=15).pack(side="left", padx=5)
        tk.Button(button_frame, text="💾 Guardar", command=self.save_user,
                 bg="#3498DB", fg="white", font=('Arial', 9, 'bold'), width=15).pack(side="left", padx=5)
        tk.Button(button_frame, text="🗑️ Eliminar", command=self.delete_user,
                 bg="#E74C3C", fg="white", font=('Arial', 9, 'bold'), width=15).pack(side="left", padx=5)
        
        # Close button
        tk.Button(modal, text="CERRAR", command=modal.destroy,
                 bg="#95A5A6", fg="white", font=('Arial', 10, 'bold'), 
                 padx=20, pady=10).pack(pady=10)
        
        # Load initial data
        self.load_users()
        
        self.modal = modal
    
    def load_users(self):
        """Cargar usuarios desde la base de datos"""
        try:
            # Clear tree
            for item in self.user_tree.get_children():
                self.user_tree.delete(item)
            
            # Load users with enhanced fields
            users = self.db.fetch_all("""
                SELECT id, username, first_name, last_name, id_number, 
                       role, email, phone, department 
                FROM users 
                ORDER BY username
            """)
            
            for user in users:
                values = tuple(str(val) if val is not None else "N/A" for val in user)
                self.user_tree.insert("", "end", values=values)
                
        except Exception as e:
            messagebox.showerror("Error", f"No se pudieron cargar los usuarios: {str(e)}")
    
    def clear_form(self):
        """Limpiar formulario para nuevo usuario"""
        self.user_id_var.set("")
        for entry in self.user_entries.values():
            if isinstance(entry, ttk.Combobox):
                entry.set("")
            else:
                entry.delete(0, tk.END)
    
    def load_selected_user(self):
        """Cargar datos del usuario seleccionado"""
        selection = self.user_tree.selection()
        if not selection:
            return
        
        user_data = self.user_tree.item(selection[0])['values']
        
        # Load into form
        self.user_id_var.set(user_data[0])
        
        # For Entry widgets, use delete + insert
        self.user_entries['username'].delete(0, tk.END)
        self.user_entries['username'].insert(0, user_data[1] if user_data[1] != 'N/A' else '')
        
        self.user_entries['first_name'].delete(0, tk.END)
        self.user_entries['first_name'].insert(0, user_data[2] if user_data[2] != 'N/A' else '')
        
        self.user_entries['last_name'].delete(0, tk.END)
        self.user_entries['last_name'].insert(0, user_data[3] if user_data[3] != 'N/A' else '')
        
        self.user_entries['id_number'].delete(0, tk.END)
        self.user_entries['id_number'].insert(0, user_data[4] if user_data[4] != 'N/A' else '')
        
        # For Combobox, use set
        self.user_entries['role'].set(user_data[5] if user_data[5] != 'N/A' else 'Usuario')
        
        self.user_entries['email'].delete(0, tk.END)
        self.user_entries['email'].insert(0, user_data[6] if user_data[6] != 'N/A' else '')
        
        self.user_entries['phone'].delete(0, tk.END)
        self.user_entries['phone'].insert(0, user_data[7] if user_data[7] != 'N/A' else '')
        
        self.user_entries['department'].delete(0, tk.END)
        self.user_entries['department'].insert(0, user_data[8] if user_data[8] != 'N/A' else '')
        
        # Clear password for security
        self.user_entries['password'].delete(0, tk.END)
    
    def save_user(self):
        """Guardar usuario nuevo o existente"""
        try:
            user_id = self.user_id_var.get().strip()
            username = self.user_entries['username'].get().strip()
            password = self.user_entries['password'].get().strip()
            first_name = self.user_entries['first_name'].get().strip()
            last_name = self.user_entries['last_name'].get().strip()
            id_number = self.user_entries['id_number'].get().strip()
            role = self.user_entries['role'].get().strip()
            email = self.user_entries['email'].get().strip()
            phone = self.user_entries['phone'].get().strip()
            department = self.user_entries['department'].get().strip()
            
            # Validations
            if not username or not first_name or not last_name:
                messagebox.showwarning("Campos Requeridos", "Usuario, Nombre y Apellido son obligatorios")
                return
            
            if user_id:
                # Update existing user
                if password:
                    # Update with new password
                    from src.core.auth import AuthManager
                    auth = AuthManager(self.db)
                    password_hash, salt = auth.hash_password(password)
                    
                    self.db.execute_query("""
                        UPDATE users SET username=?, password_hash=?, salt=?, first_name=?, 
                        last_name=?, id_number=?, role=?, email=?, phone=?, department=?
                        WHERE id=?
                    """, (username, password_hash, salt, first_name, last_name, 
                          id_number, role, email, phone, department, user_id))
                else:
                    # Update without password change
                    self.db.execute_query("""
                        UPDATE users SET username=?, first_name=?, last_name=?, id_number=?, 
                        role=?, email=?, phone=?, department=? WHERE id=?
                    """, (username, first_name, last_name, id_number, role, 
                          email, phone, department, user_id))
                
                # Log audit
                if self.audit_callback:
                    self.audit_callback("EDITAR_USUARIO", f"Usuario actualizado: {username} (ID: {user_id})")
                
                messagebox.showinfo("Éxito", "Usuario actualizado correctamente")
            else:
                # New user
                if not password:
                    messagebox.showwarning("Contraseña Requerida", "La contraseña es obligatoria para nuevos usuarios")
                    return
                
                from src.core.auth import AuthManager
                auth = AuthManager(self.db)
                success, msg = auth.create_user(
                    username, password, role
                )
                
                if success:
                    # Update additional fields
                    new_user_id = self.db.fetch_one("SELECT id FROM users WHERE username = ?", (username,))[0]
                    self.db.execute_query("""
                        UPDATE users SET first_name=?, last_name=?, id_number=?, 
                        email=?, phone=?, department=? WHERE id=?
                    """, (first_name, last_name, id_number, email, phone, department, new_user_id))
                    
                    # Log audit
                    if self.audit_callback:
                        self.audit_callback("CREAR_USUARIO", f"Usuario creado: {username} ({role})")
                    
                    messagebox.showinfo("Éxito", "Usuario creado correctamente")
                else:
                    messagebox.showerror("Error", msg)
                    return
            
            self.load_users()
            self.clear_form()
            
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo guardar el usuario: {str(e)}")
    
    def delete_user(self):
        """Eliminar usuario seleccionado"""
        selection = self.user_tree.selection()
        if not selection:
            messagebox.showwarning("Sin Selección", "Por favor seleccione un usuario para eliminar")
            return
        
        user_data = self.user_tree.item(selection[0])['values']
        user_id = user_data[0]
        username = user_data[1]
        
        if username == "admin":
            messagebox.showerror("Protegido", "No se puede eliminar el usuario administrador principal")
            return
        
        if messagebox.askyesno("Confirmar Eliminación", 
                              f"¿Está seguro de eliminar al usuario '{username}'?\n\nEsta acción no se puede deshacer."):
            try:
                self.db.execute_query("DELETE FROM users WHERE id = ?", (user_id,))
                
                # Log audit
                if self.audit_callback:
                    self.audit_callback("ELIMINAR_USUARIO", f"Usuario eliminado: {username} (ID: {user_id})")
                
                messagebox.showinfo("Éxito", "Usuario eliminado correctamente")
                self.load_users()
                self.clear_form()
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo eliminar el usuario: {str(e)}")
    
    def edit_user(self):
        """Editar usuario seleccionado"""
        self.load_selected_user()
    
    def show_user_context_menu(self, event):
        """Mostrar menú contextual para usuarios"""
        item = self.user_tree.identify_row(event.y)
        if item:
            self.user_tree.selection_set(item)
            menu = tk.Menu(self.modal, tearoff=0)
            menu.add_command(label="✏️ Editar", command=self.edit_user)
            menu.add_separator()
            menu.add_command(label="🗑️ Eliminar", command=self.delete_user, foreground="red")
            menu.post(event.x_root, event.y_root)