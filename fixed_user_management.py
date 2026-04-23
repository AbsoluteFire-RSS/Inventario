import tkinter as tk
from tkinter import ttk, messagebox
from database import DatabaseManager
from auth import AuthManager

class FixedUserManager:
    """Gestión de usuarios funcional y corregida"""
    
    def __init__(self, parent, database_manager, current_user_role="Usuario"):
        self.parent = parent
        self.db = database_manager
        self.auth = AuthManager(database_manager)
        self.current_user_role = current_user_role
        self.current_user = "admin"  # Por defecto
        
        # Variables para el formulario
        self.user_vars = {
            'id': tk.StringVar(),
            'username': tk.StringVar(),
            'password': tk.StringVar(),
            'password2': tk.StringVar(),
            'first_name': tk.StringVar(),
            'last_name': tk.StringVar(),
            'id_number': tk.StringVar(),
            'email': tk.StringVar(),
            'phone': tk.StringVar(),
            'department': tk.StringVar(),
            'role': tk.StringVar(value="Usuario")
        }
        
        # Entry widgets
        self.entries = {}
        
        # Crear ventana
        self.create_user_window()
    
    def create_user_window(self):
        """Crear ventana de gestión de usuarios"""
        self.window = tk.Toplevel(self.parent)
        self.window.title("👥 Gestión de Usuarios")
        self.window.geometry("900x700")
        self.window.configure(bg="white")
        self.window.grab_set()
        
        # Header
        header = tk.Frame(self.window, bg="#2C3E50", height=60)
        header.pack(fill="x")
        header.pack_propagate(False)
        
        tk.Label(header, text="👥 GESTIÓN DE USUARIOS", 
                font=('Arial', 16, 'bold'), fg="white", bg="#2C3E50").pack(expand=True)
        
        # Botones rápidos
        quick_btn_frame = tk.Frame(header, bg="#2C3E50")
        quick_btn_frame.pack(expand=True)
        
        tk.Button(quick_btn_frame, text="📝 Nuevo", command=self.clear_form,
                 bg="white", fg="#2C3E50", font=('Arial', 10, 'bold'), 
                 padx=15, pady=5).pack(side="left", padx=5)
        
        tk.Button(quick_btn_frame, text="🔄 Actualizar", command=self.load_users,
                 bg="white", fg="#2C3E50", font=('Arial', 10, 'bold'), 
                 padx=15, pady=5).pack(side="left", padx=5)
        
        tk.Button(quick_btn_frame, text="📊 Estadísticas", command=self.show_stats,
                 bg="white", fg="#2C3E50", font=('Arial', 10, 'bold'), 
                 padx=15, pady=5).pack(side="right", padx=5)
        
        # Contenedor principal
        main_container = tk.Frame(self.window, bg="white")
        main_container.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Panel izquierdo - Formulario
        left_panel = tk.Frame(main_container, bg="white")
        left_panel.pack(side="left", fill="both", expand=True, padx=(0, 10))
        
        # Panel derecho - Lista de usuarios
        right_panel = tk.Frame(main_container, bg="white")
        right_panel.pack(side="right", fill="both", expand=True)
        
        # Crear formulario
        self.create_user_form(left_panel)
        
        # Crear lista de usuarios
        self.create_user_list(right_panel)
        
        # Botón cerrar
        close_frame = tk.Frame(self.window, bg="#F5F5F5")
        close_frame.pack(fill="x", padx=20, pady=10)
        
        tk.Button(close_frame, text="CERRAR", command=self.window.destroy,
                 bg="#95A5A6", fg="white", font=('Arial', 10, 'bold'), 
                 padx=20, pady=10).pack()
        
        # Cargar usuarios iniciales
        self.load_users()
    
    def create_user_form(self, parent):
        """Crear formulario de usuario"""
        # Título del formulario
        form_title = tk.Label(parent, text="📝 Formulario de Usuario", 
                              font=('Arial', 14, 'bold'), fg="#2C3E50", bg="white")
        form_title.pack(anchor="w", pady=(0, 20))
        
        # Campos del formulario
        form_fields = [
            ("ID del Usuario:", "id", "readonly", 30),
            ("Nombre de Usuario:", "username", "entry", 30),
            ("Contraseña:", "password", "password", 30),
            ("Confirmar Contraseña:", "password2", "password", 30),
            ("Nombre:", "first_name", "entry", 30),
            ("Apellido:", "last_name", "entry", 30),
            ("Cédula:", "id_number", "entry", 30),
            ("Correo Electrónico:", "email", "entry", 30),
            ("Teléfono:", "phone", "entry", 30),
            ("Departamento:", "department", "entry", 30),
            ("Rol:", "role", "combo", 30, ["Usuario", "Administrador"])
        ]
        
        for i, (label, var_name, field_type, *options) in enumerate(form_fields):
            row = i // 2
            col = (i % 2) * 2
            
            tk.Label(parent, text=label, bg="white", font=('Arial', 10)).grid(row=row, column=col, sticky="w", padx=10, pady=5)
            
            if field_type == "readonly":
                entry = ttk.Entry(parent, textvariable=self.user_vars[var_name], 
                                   state="readonly", width=30)
            elif field_type == "password":
                entry = ttk.Entry(parent, textvariable=self.user_vars[var_name], 
                                   show="*", width=30)
            elif field_type == "combo":
                entry = ttk.Combobox(parent, textvariable=self.user_vars[var_name], 
                                       values=options[0] if options else ["Usuario", "Administrador"], 
                                       state="readonly", width=27)
            else:  # entry normal
                entry = ttk.Entry(parent, textvariable=self.user_vars[var_name], width=30)
            
            entry.grid(row=row, column=col+1, padx=10, pady=5, sticky="ew")
            
            # Guardar referencia al entry para validaciones posteriores
            self.entries[var_name] = entry
        
        # Configurar columnas para expansión
        parent.grid_columnconfigure(1, weight=1)
        
        # Botones de acción
        button_frame = tk.Frame(parent, bg="white")
        button_frame.grid(row=len(form_fields), column=0, columnspan=2, pady=20, sticky="ew")
        
        tk.Button(button_frame, text="💾 GUARDAR USUARIO", command=self.save_user,
                 bg="#27AE60", fg="white", font=('Arial', 10, 'bold'), 
                 padx=15, pady=8).pack(side="left", expand=True, fill="x", padx=5)
        
        tk.Button(button_frame, text="🗑️ ELIMINAR", command=self.delete_user,
                 bg="#E74C3C", fg="white", font=('Arial', 10, 'bold'), 
                 padx=15, pady=8).pack(side="right", expand=True, fill="x", padx=5)
    
    def create_user_list(self, parent):
        """Crear lista de usuarios"""
        # Título
        list_title = tk.Label(parent, text="📋 Usuarios Registrados", 
                             font=('Arial', 14, 'bold'), fg="#2C3E50", bg="white")
        list_title.pack(anchor="w", pady=(0, 10))
        
        # Frame con scrollbar
        list_container = tk.Frame(parent, bg="white")
        list_container.pack(fill="both", expand=True)
        
        # Scrollbar
        v_scrollbar = ttk.Scrollbar(list_container, orient="vertical")
        v_scrollbar.pack(side="right", fill="y")
        
        # Treeview para usuarios
        columns = ("ID", "Usuario", "Nombre", "Apellido", "Cédula", "Rol", "Email", "Teléfono", "Departamento")
        self.users_tree = ttk.Treeview(list_container, columns=columns, show="headings",
                                       yscrollcommand=v_scrollbar.set)
        
        # Configurar columnas
        col_widths = [50, 100, 120, 120, 100, 80, 150, 100, 120]
        for col, width in zip(columns, col_widths):
            self.users_tree.heading(col, text=col)
            self.users_tree.column(col, width=width, minwidth=50)
        
        v_scrollbar.config(command=self.users_tree.yview)
        self.users_tree.pack(side="left", fill="both", expand=True)
        
        # Bind eventos
        self.users_tree.bind("<Double-1>", self.edit_user)
        self.users_tree.bind("<Button-3>", self.show_context_menu)
    
    def clear_form(self):
        """Limpiar formulario para nuevo usuario"""
        for var in self.user_vars.values():
            var.set("")
        
        self.user_vars['role'].set("Usuario")
        self.entries['username'].focus_set()
    
    def save_user(self):
        """Guardar usuario nuevo o existente"""
        try:
            # Validar campos requeridos
            required_fields = ['username', 'first_name', 'last_name']
            missing_fields = []
            
            for field in required_fields:
                if not self.user_vars[field].get().strip():
                    missing_fields.append(field)
            
            if missing_fields:
                messagebox.showwarning("Campos Requeridos", 
                                  f"Por favor complete: {', '.join(missing_fields)}")
                return
            
            # Validar contraseñas
            password = self.user_vars['password'].get()
            password2 = self.user_vars['password2'].get()
            
            user_id = self.user_vars['id'].get().strip()
            username = self.user_vars['username'].get().strip()
            first_name = self.user_vars['first_name'].get().strip()
            last_name = self.user_vars['last_name'].strip()
            id_number = self.user_vars['id_number'].get().strip()
            email = self.user_vars['email'].get().strip()
            phone = self.user_vars['phone'].get().strip()
            department = self.user_vars['department'].get().strip()
            role = self.user_vars['role'].get()
            
            # Validar contraseña si es nuevo usuario
            if not user_id:
                if not password:
                    messagebox.showwarning("Contraseña Requerida", "La contraseña es obligatoria para nuevos usuarios")
                    return
                
                if password != password2:
                    messagebox.showerror("Error", "Las contraseñas no coinciden")
                    return
            
            # Validar email si se proporciona
            if email and "@" not in email:
                messagebox.showwarning("Email Inválido", "Por favor ingrese un email válido")
                return
            
            # Guardar usuario
            if user_id:
                # Actualizar usuario existente
                update_fields = ["first_name", "last_name", "id_number", "email", "phone", "department", "role"]
                update_values = [first_name, last_name, id_number, email, phone, department, role]
                update_placeholders = ["?"] * len(update_fields)
                
                update_query = """
                    UPDATE users SET first_name=?, last_name=?, id_number=?, email=?, phone=?, department=?, role=?
                    WHERE id=?
                """
                
                self.db.execute_query(update_query, update_values + [user_id])
                messagebox.showinfo("Éxito", "Usuario actualizado correctamente")
                
            else:
                # Crear nuevo usuario
                success, msg = self.auth.create_user(username, password, role)
                
                if success:
                    # Obtener ID del nuevo usuario
                    new_user_id = self.db.fetch_one("SELECT id FROM users WHERE username = ?", (username,))[0]
                    
                    # Actualizar campos adicionales
                    additional_fields = ["first_name", "last_name", "id_number", "email", "phone", "department"]
                    additional_values = [first_name, last_name, id_number, email, phone, department]
                    additional_placeholders = ["?"] * len(additional_fields)
                    
                    update_query = """
                        UPDATE users SET first_name=?, last_name=?, id_number=?, email=?, phone=?, department=?
                        WHERE id=?
                    """
                    
                    self.db.execute_query(update_query, additional_values + [new_user_id])
                    messagebox.showinfo("Éxito", f"Usuario '{username}' creado correctamente")
                else:
                    messagebox.showerror("Error", msg)
            
            # Limpiar formulario y recargar lista
            self.clear_form()
            self.load_users()
            
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo guardar el usuario: {str(e)}")
    
    def delete_user(self):
        """Eliminar usuario seleccionado"""
        selection = self.users_tree.selection()
        if not selection:
            messagebox.showwarning("Sin Selección", "Por favor seleccione un usuario para eliminar")
            return
        
        user_data = self.users_tree.item(selection[0])['values']
        user_id = user_data[0]
        username = user_data[1]
        role = user_data[5]
        
        if username == "admin":
            messagebox.showerror("Protegido", "No se puede eliminar el usuario administrador principal")
            return
        
        if messagebox.askyesno("Confirmar Eliminación", 
                              f"¿Está seguro de eliminar al usuario '{username}'? Esta acción no se puede deshacer."):
            try:
                self.db.execute_query("DELETE FROM users WHERE id = ?", (user_id,))
                messagebox.showinfo("Éxito", "Usuario eliminado correctamente")
                self.load_users()
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo eliminar el usuario: {str(e)}")
    
    def edit_user(self):
        """Cargar datos del usuario seleccionado en el formulario"""
        selection = self.users_tree.selection()
        if not selection:
            return
        
        user_data = self.users_tree.item(selection[0])['values']
        
        # Cargar datos en el formulario
        self.user_vars['id'].set(str(user_data[0]))
        self.user_vars['username'].set(user_data[1])
        self.user_vars['first_name'].set(user_data[2] if user_data[2] else "")
        self.user_vars['last_name'].set(user_data[3] if user_data[3] else "")
        self.user_vars['id_number'].set(user_data[4] if user_data[4] else "")
        self.user_vars['email'].set(user_data[6] if user_data[6] else "")
        self.user_vars['phone'].set(user_data[7] if user_data[7] else "")
        self.user_vars['department'].set(user_data[8] if user_data[8] else "")
        self.user_vars['role'].set(user_data[5])
        
        # Limpiar campos de contraseña
        self.user_vars['password'].set("")
        self.user_vars['password2'].set("")
    
    def load_users(self):
        """Cargar usuarios desde la base de datos"""
        try:
            # Limpiar tree
            for item in self.users_tree.get_children():
                self.users_tree.delete(item)
            
            # Cargar usuarios
            users = self.db.fetch_all("""
                SELECT id, username, first_name, last_name, id_number, role, email, phone, department 
                FROM users 
                ORDER BY username
            """)
            
            for user in users:
                values = tuple(str(val) if val is not None else "N/A" for val in user)
                self.users_tree.insert("", "end", values=values)
                
        except Exception as e:
            messagebox.showerror("Error", f"No se pudieron cargar los usuarios: {str(e)}")
    
    def show_stats(self):
        """Mostrar estadísticas de usuarios"""
        try:
            users = self.db.fetch_all("""
                SELECT COUNT(*) as total,
                       COUNT(CASE WHEN role = 'Administrador' THEN 1 ELSE 0 END) as admin_count,
                       COUNT(CASE WHEN role = 'Usuario' THEN 1 ELSE 0 END) as user_count
                FROM users
            """)[0]
            
            total_users = users[0] if users else 0
            admin_users = users[1] if len(users) > 1 else 0
            regular_users = users[2] if len(users) > 2 else 0
            
            stats_text = f"""
📊 ESTADÍSTICAS DE USUARIOS

👥 Total de Usuarios: {total_users}
🔑 Administradores: {admin_users}
👥 Usuarios Regulares: {regular_users}

📈 Tasa de Administración: {f"{(admin_users/total_users*100):.1f}%" if total_users > 0 else "0%"}
            """
            
            messagebox.showinfo("Estadísticas", stats_text)
            
        except Exception as e:
            messagebox.showerror("Error", f"No se pudieron cargar las estadísticas: {str(e)}")
    
    def show_context_menu(self, event):
        """Mostrar menú contextual para usuarios"""
        item = self.users_tree.identify_row(event.y)
        if item:
            self.users_tree.selection_set(item)
            menu = tk.Menu(self.window, tearoff=0)
            menu.add_command(label="✏️ Editar", command=self.edit_user)
            menu.add_separator()
            menu.add_command(label="🗑️ Eliminar", command=self.delete_user, foreground="red")
            menu.post(event.x_root, event.y_root)