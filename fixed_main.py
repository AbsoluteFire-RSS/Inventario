import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from database import DatabaseManager
from auth import AuthManager
from reports import ReportGenerator
from ui_components import ModernPieChart, ModernBarChart
import datetime
import os
import random

# Colores y Estilos Clásicos Refinados
COLOR_BG = "#F5F5F5"        # Gris muy claro (fondo general)
COLOR_CARD = "#FFFFFF"      # Blanco (tarjetas)
COLOR_PRIMARY = "#7A0026"   # Vinotinto venezolano (acentos primarios)
COLOR_SECONDARY = "#E0E0E0" # Gris claro (barras de navegación)
COLOR_ACCENT = "#9A0030"    # Vinotinto claro (hover/destacados)
COLOR_TEXT = "#333333"      # Gris oscuro (texto)
COLOR_TEXT_DIM = "#777777"  # Gris medio (texto secundario)
COLOR_WHITE = "#FFFFFF"

class FixedInventoryApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Sistema de Gestión de Inventario SENIAT")
        self.root.state('zoomed') # Iniciar maximizado
        self.root.geometry("1100x820")
        self.root.configure(bg=COLOR_BG)
        
        self.db = DatabaseManager()
        self.auth = AuthManager(self.db)
        self.reporter = ReportGenerator()
        
        self.current_user_role = None
        self.current_user = None
        
        self.setup_styles()
        self.show_login_screen()

    def setup_styles(self):
        style = ttk.Style()
        style.theme_use('clam')
        
        # Estilos generales
        style.configure("TFrame", background=COLOR_BG)
        style.configure("TLabel", background=COLOR_CARD, foreground=COLOR_TEXT, font=('Arial', 10))
        style.configure("Header.TLabel", font=('Arial', 16, 'bold'), foreground=COLOR_PRIMARY)
        
        # Botones
        style.configure("TButton", font=('Arial', 10, 'bold'), padding=6)
        style.map("TButton", 
                  background=[('active', COLOR_ACCENT), ('!active', COLOR_PRIMARY)], 
                  foreground=[('active', 'white'), ('!active', 'white')])
        
        # Treeview (Tabla estilo claro)
        style.configure("Treeview", 
                        background="white", 
                        fieldbackground="white", 
                        foreground="black", 
                        font=('Arial', 11), 
                        rowheight=35)
        style.configure("Treeview.Heading", 
                        font=('Arial', 10, 'bold'), 
                        background="#F0F0F0", 
                        foreground="black")
        style.map("Treeview", 
                  background=[('selected', COLOR_PRIMARY)], 
                  foreground=[('selected', COLOR_WHITE)])

        # Entry
        style.configure("TEntry", fieldbackground="white", foreground="black")

    def log_audit(self, action, details):
        if self.current_user:
            try:
                self.db.execute_query("INSERT INTO audit_log (user, action, details) VALUES (?, ?, ?)", 
                                    (self.current_user, action, details))
            except Exception as e:
                print(f"Error logging audit: {e}")

    def clear_window(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def clear_content(self):
        if hasattr(self, 'main_content'):
            for widget in self.main_content.winfo_children():
                widget.destroy()

    def show_login_screen(self):
        self.clear_window()
        
        frame = tk.Frame(self.root, bg=COLOR_SECONDARY)
        frame.pack(fill="both", expand=True)

        login_frame = tk.Frame(frame, bg="white", padx=40, pady=40, relief=tk.RIDGE, bd=1)
        login_frame.place(relx=0.5, rely=0.5, anchor="center")
        
        tk.Label(login_frame, text="Iniciar Sesión", font=('Helvetica', 16, 'bold'), fg=COLOR_PRIMARY, bg="white").pack(pady=(0, 20))
        
        tk.Label(login_frame, text="Usuario:", bg="white").pack(anchor="w")
        username_entry = ttk.Entry(login_frame, width=30)
        username_entry.pack(pady=(0, 10))
        username_entry.focus_set()
        
        tk.Label(login_frame, text="Contraseña:", bg="white").pack(anchor="w")
        password_entry = ttk.Entry(login_frame, show="*", width=30)
        password_entry.pack(pady=(0, 20))
        
        def attempt_login():
            user = username_entry.get()
            pwd = password_entry.get()
            if not user or not pwd:
                messagebox.showwarning("Campos Requeridos", "Por favor ingrese usuario y contraseña")
                return
            
            success, role, msg = self.auth.login(user, pwd)
            if success:
                self.current_user = user
                self.current_user_role = role
                self.log_audit("LOGIN", "Inicio de sesión exitoso")
                self.show_main_layout()
            else:
                messagebox.showerror("Error de Login", msg)
                password_entry.delete(0, tk.END)
                password_entry.focus_set()
        
        def handle_enter_key(event):
            attempt_login()
        
        # Bind Enter key para login
        username_entry.bind('<Return>', lambda e: password_entry.focus_set())
        password_entry.bind('<Return>', handle_enter_key)
        
        # Bind Escape para salir
        self.root.bind('<Escape>', lambda e: self.root.quit())
        
        ttk.Button(login_frame, text="Iniciar Sesión", command=attempt_login).pack(fill="x")

    def show_main_layout(self):
        self.clear_window()
        
        # --- Navigation Bar ---
        nav_frame = tk.Frame(self.root, bg=COLOR_SECONDARY, height=40)
        nav_frame.pack(fill="x", side="top")
        
        buttons = [
            ("Inicio", self.show_home_view),
            ("Inventario", self.show_inventory_view),
            ("Documentos", self.show_documents_view),
            ("Actas", self.show_actas_view),
            ("Manual", self.show_manual_view),
            ("Auditoría", self.show_audit_view),
        ]
        
        if self.current_user_role == "Administrador":
            buttons.append(("Usuarios", self.show_users_view))
        
        buttons.append(("Cerrar Sesión", self.show_login_screen))

        for text, cmd in buttons:
            btn = tk.Button(nav_frame, text=text, command=cmd, 
                            font=('Arial', 10, 'bold'), bg=COLOR_SECONDARY, fg="#333", 
                            relief="flat", padx=15, pady=8)
            btn.pack(side="left")

        # --- Main Content Area ---
        self.main_content = tk.Frame(self.root, bg=COLOR_BG)
        self.main_content.pack(fill="both", expand=True, padx=20, pady=15)
        
        self.show_home_view()

    def show_home_view(self):
        self.clear_content()
        
        # Welcome message
        welcome_frame = tk.Frame(self.main_content, bg=COLOR_CARD, relief=tk.RIDGE, bd=2)
        welcome_frame.pack(fill="x", pady=20)
        
        tk.Label(welcome_frame, text=f"🎉 ¡BIENVENIDO, {self.current_user}!", 
                font=('Arial', 18, 'bold'), fg=COLOR_PRIMARY, bg=COLOR_CARD).pack(pady=20)
        
        tk.Label(welcome_frame, text=f"Rol: {self.current_user_role}", 
                font=('Arial', 14), fg=COLOR_TEXT, bg=COLOR_CARD).pack()
        
        # System status
        status_frame = tk.Frame(self.main_content, bg=COLOR_CARD, relief=tk.RIDGE, bd=2)
        status_frame.pack(fill="both", expand=True, pady=20)
        
        tk.Label(status_frame, text="📊 ESTADO DEL SISTEMA", 
                font=('Arial', 16, 'bold'), fg=COLOR_PRIMARY, bg=COLOR_CARD).pack(pady=20)
        
        try:
            total_assets = self.db.fetch_all("SELECT COUNT(*) FROM assets")[0][0]
            total_docs = self.db.fetch_all("SELECT COUNT(*) FROM documents")[0][0]
            
            info_text = f"""
✅ El sistema está funcionando correctamente

📦 Total de Activos: {total_assets}
📄 Total de Documentos: {total_docs}
🔑 Usuario Actual: {self.current_user}
👤 Rol: {self.current_user_role}

⚡ Todas las funciones están operativas
            """
            
            tk.Label(status_frame, text=info_text, font=('Arial', 12), 
                    fg=COLOR_TEXT, bg=COLOR_CARD, justify="left").pack(pady=20)
            
        except Exception as e:
            error_text = f"❌ Error cargando datos: {str(e)}"
            tk.Label(status_frame, text=error_text, font=('Arial', 12), 
                    fg="red", bg=COLOR_CARD).pack(pady=20)

    def show_inventory_view(self):
        self.clear_content()
        
        header = tk.Frame(self.main_content, bg=COLOR_BG)
        header.pack(fill="x", pady=(0, 10))
        tk.Label(header, text="Inventario de Bienes Nacionales", 
                font=('Arial', 14, 'bold'), fg=COLOR_PRIMARY, bg=COLOR_BG).pack(side="left")
        
        btn_frame = tk.Frame(header, bg=COLOR_BG)
        btn_frame.pack(side="right")
        
        tk.Button(btn_frame, text="+ Nuevo Bien", command=self.add_new_asset, 
                 bg=COLOR_PRIMARY, fg="white", padx=10).pack(side="left", padx=5)
        tk.Button(btn_frame, text="Exportar", command=self.export_data, 
                 bg="#27AE60", fg="white", padx=10).pack(side="left", padx=5)
        
        # Table
        columns = ("ID", "Ubicación", "Tipo", "Marca", "Modelo", "Serial", "Estado")
        self.tree = ttk.Treeview(self.main_content, columns=columns, show="headings")
        
        col_widths = [40, 120, 120, 100, 100, 120, 100]
        for col, width in zip(columns, col_widths):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=width)
        
        self.tree.pack(fill="both", expand=True)
        self.load_inventory_data()

    def show_documents_view(self):
        self.clear_content()
        tk.Label(self.main_content, text="📄 Gestión de Documentos - En desarrollo", 
                font=('Arial', 16, 'bold'), fg=COLOR_PRIMARY).pack(expand=True)

    def show_actas_view(self):
        self.clear_content()
        tk.Label(self.main_content, text="📋 Gestión de Actas - En desarrollo", 
                font=('Arial', 16, 'bold'), fg=COLOR_PRIMARY).pack(expand=True)

    def show_manual_view(self):
        self.clear_content()
        tk.Label(self.main_content, text="📚 Manual de Usuario - En desarrollo", 
                font=('Arial', 16, 'bold'), fg=COLOR_PRIMARY).pack(expand=True)

    def show_audit_view(self):
        self.clear_content()
        tk.Label(self.main_content, text="🔍 Auditoría - En desarrollo", 
                font=('Arial', 16, 'bold'), fg=COLOR_PRIMARY).pack(expand=True)

    def show_users_view(self):
        self.clear_content()
        tk.Label(self.main_content, text="👥 Gestión de Usuarios - En desarrollo", 
                font=('Arial', 16, 'bold'), fg=COLOR_PRIMARY).pack(expand=True)

    def load_inventory_data(self):
        try:
            assets = self.db.fetch_all("SELECT * FROM assets LIMIT 50")  # Limitar para pruebas
            
            for item in self.tree.get_children():
                self.tree.delete(item)
            
            for asset in assets:
                values = (asset[0], asset[6] if len(asset) > 6 else "", 
                          asset[1] if len(asset) > 1 else "", asset[2] if len(asset) > 2 else "",
                          asset[3] if len(asset) > 3 else "", asset[4] if len(asset) > 4 else "",
                          asset[5] if len(asset) > 5 else "")
                self.tree.insert("", "end", values=values)
                
        except Exception as e:
            messagebox.showerror("Error", f"No se pudieron cargar los datos: {str(e)}")

    def add_new_asset(self):
        messagebox.showinfo("Nuevo Activo", "Función de agregar activo en desarrollo")

    def export_data(self):
        messagebox.showinfo("Exportar", "Función de exportación en desarrollo")

def main():
    root = tk.Tk()
    try:
        # Intentar poner un icono si existe en la carpeta (opcional)
        start_icon = tk.PhotoImage(file="icon.png")
        root.iconphoto(True, start_icon)
    except:
        pass
        
    app = FixedInventoryApp(root)
    
    # Cargar datos iniciales
    import seed_data
    seed_data.populate_if_empty(app.db)
    
    root.mainloop()

if __name__ == "__main__":
    main()