import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import sys
import os
from src.core.database import DatabaseManager
from src.core.auth import AuthManager
from src.features.reports import ReportGenerator
from src.ui.ui_components import ModernPieChart, ModernBarChart, MatrixBackground
from src.ui.enhanced_components import ImageGallery, QRDisplayWidget
from src.ui.date_components import ModernDateEntry
from src.ui.dashboard_components import DynamicDashboard
from src.features.excel_import import ExcelImportManager
from src.features.enhanced_user_management import EnhancedUserManager
from src.features.fixed_docs_minutes import MinutesView
from src.features.advanced_reports import AdvancedReportsView
import datetime
import os
import random

"""
Sistema de Gestión Integral TIC - Interfaz de Usuario Principal
------------------------------------------------------------
Este módulo gestiona la interfaz gráfica principal de la aplicación utilizando Tkinter.
Orquesta la navegación entre los diferentes módulos (Inventario, Documentos, Informes, Auditoría)
y maneja la interacción directa con el usuario final.

Características Principales:
- Diseño moderno y responsivo con temas personalizados.
- Navegación lateral intuitiva.
- Integración de widgets avanzados (Gráficos, Tablas, QR).
- Gestión de sesiones y autenticación.
"""

# Colores y Estilos Clásicos Refinados
COLOR_BG = "#F5F5F5"        # Gris muy claro (fondo general)
COLOR_CARD = "#FFFFFF"      # Blanco (tarjetas)
COLOR_PRIMARY = "#7A0026"   # Vinotinto venezolano (acentos primarios)
COLOR_SECONDARY = "#E0E0E0" # Gris claro (barras de navegación)
COLOR_ACCENT = "#9A0030"    # Vinotinto claro (hover/destacados)
COLOR_TEXT = "#333333"      # Gris oscuro (texto)
COLOR_TEXT_DIM = "#777777"  # Gris medio (texto secundario)
COLOR_WHITE = "#FFFFFF"

def get_resource_path(relative_path):
    """ Obtener ruta absoluta de un recurso para PyInstaller (_MEIPASS) o desarrollo """
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

class InventoryApp:
    """
    Clase principal de la aplicación.
    
    Administra el ciclo de vida de la ventana principal, la navegación y el estado global
    de la sesión del usuario. Inicializa los gestores de base de datos, autenticación y reportes.
    """
    def __init__(self, root):
        self.root = root
        self.root.title("Sistema de Gestión de Inventario SENIAT")
        self.root.state('zoomed') 
        self.root.geometry("1200x800")
        self.root.configure(bg=COLOR_BG)
        
        # Configuración de Rutas para persistencia de datos (fuera de _MEIPASS)
        if getattr(sys, 'frozen', False):
            # Si corre como EXE agrupado
            self.base_dir = os.path.dirname(sys.executable)
        else:
            # Si corre como script normal
            self.base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
            
        db_path = os.path.join(self.base_dir, "inventory.duckdb")
        
        # Inicializar Componentes de Datos
        self.db = DatabaseManager(db_path) # Updated to use db_path
        self.auth = AuthManager(self.db)
        self.reporter = ReportGenerator() # Moved this line up
        
        self.current_user_role = None
        self.current_user = None
        self.marquee_id = None
        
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
                self.db.execute_query("""
                    INSERT INTO detailed_audit (user, action, module, details, timestamp)
                    VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)
                """, (self.current_user, action, "General", details))
            except Exception as e:
                print(f"Error logging audit: {e}")

    def create_header(self, parent):
        header_frame = tk.Frame(parent, bg="white", height=120)
        header_frame.pack(fill="x", side="top", pady=0)
        
        # Logo UNEXCA (Izquierda) - Aumentado
        unexca_path = get_resource_path("assets/logo_unexca.png")
        if os.path.exists(unexca_path):
            try:
                self.img_unexca_raw = tk.PhotoImage(file=unexca_path)
                self.photo_unexca = self.img_unexca_raw.subsample(max(1, self.img_unexca_raw.width() // 130)) 
                lbl_unexca = tk.Label(header_frame, image=self.photo_unexca, bg="white")
                lbl_unexca.pack(side="left", padx=20, pady=10)
            except:
                pass

        # Título Central
        title_text = "SISTEMA INTEGRAL DE GESTIÓN TIC - SENIAT\nDIVISIÓN DE DISEÑO ESTADÍSTICO Y CONTROL DE CALIDAD\n(Redes y equipos Tecnológicos)"
        lbl_title = tk.Label(header_frame, text=title_text, font=('Arial', 12, 'bold'), fg=COLOR_PRIMARY, bg="white", justify="center")
        lbl_title.pack(side="left", expand=True, fill="both", pady=5)

        # Logo SENIAT (Derecha) - Aumentado
        seniat_path = get_resource_path("assets/logo_seniat.png")
        if os.path.exists(seniat_path):
            try:
                self.img_seniat_raw = tk.PhotoImage(file=seniat_path)
                self.photo_seniat = self.img_seniat_raw.subsample(max(1, self.img_seniat_raw.width() // 150))
                lbl_seniat = tk.Label(header_frame, image=self.photo_seniat, bg="white")
                lbl_seniat.pack(side="right", padx=20, pady=10)
            except:
                pass
        
        # Separador Vinotinto
        tk.Frame(parent, bg=COLOR_PRIMARY, height=5).pack(fill="x", side="top")

    def clear_window(self):
        # Stop any active marquee loop before clearing
        if self.marquee_id:
            self.root.after_cancel(self.marquee_id)
            self.marquee_id = None
        for widget in self.root.winfo_children():
            widget.destroy()

    def show_login_screen(self):
        self.clear_window()
        self.create_header(self.root)
        
        self.matrix_bg = MatrixBackground(self.root, bg_color="#0D0004")
        self.matrix_bg.pack(fill="both", expand=True)
        self.matrix_bg.start_animation()
        
        frame = self.matrix_bg # Usar el canvas como contenedor principal o poner el login encima

        login_frame = tk.Frame(frame, bg="white", padx=40, pady=40, relief=tk.RIDGE, bd=1)
        login_frame.place(relx=0.5, rely=0.5, anchor="center")
        
        tk.Label(login_frame, text="Iniciar Sesión", font=('Helvetica', 16, 'bold'), fg=COLOR_PRIMARY, bg="white").pack(pady=(0, 20))
        
        tk.Label(login_frame, text="Usuario:", bg="white").pack(anchor="w")
        username_entry = ttk.Entry(login_frame, width=30)
        username_entry.pack(pady=(0, 10))
        username_entry.focus_set()  # Poner foco en usuario al inicio
        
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
        
        # Bind Escape key para cerrar aplicación
        from src.utils.escape_handler import EscapeHandler
        self.escape_handler = EscapeHandler(self.root)
        
        # login_frame.bind('<Escape>', lambda e: self.root.quit())
        # self.root.bind('<Escape>', lambda e: self.root.quit())
        
        login_buttons_frame = tk.Frame(login_frame, bg="white")
        login_buttons_frame.pack(fill="x", pady=(10, 0))
        
        ttk.Button(login_buttons_frame, text="Iniciar Sesión", command=attempt_login).pack(side="left", padx=(0, 5))
        ttk.Button(login_buttons_frame, text="Salir", command=self.root.quit).pack(side="right")

    def show_main_layout(self):
        self.clear_window()
        self.create_header(self.root)
        
        # --- Top Info Bar (Scrolling Marquee) ---
        self.top_bar_frame = tk.Frame(self.root, bg="#333333", height=25)
        self.top_bar_frame.pack(fill="x", side="top")
        
        self.marquee_canvas = tk.Canvas(self.top_bar_frame, bg="#333333", height=25, highlightthickness=0)
        self.marquee_canvas.pack(fill="both", expand=True)
        
        # Initial text content
        self.marquee_text_content = f"Usuario: {self.current_user} | Rol: {self.current_user_role}    •    SISTEMA DE GESTIÓN DE INVENTARIO - SENIAT    •    "
        self.marquee_text = self.marquee_canvas.create_text(
            1200, 12, text=self.marquee_text_content, 
            fill=COLOR_WHITE, font=('Arial', 9, 'bold'), anchor="w"
        )
        
        # Start animation
        self.update_marquee()
        
        # --- Navigation Bar ---
        nav_frame = tk.Frame(self.root, bg=COLOR_SECONDARY, height=40)
        nav_frame.pack(fill="x", side="top")
        
        buttons = [
            ("Inicio", self.show_home_view),
            ("Inventario", self.show_inventory_view),
            ("Resumen Dinámico", self.show_dynamic_dashboard),
            ("Comunicaciones", self.show_documents_view_embedded),
            ("Actas", self.show_minutes_view),
            ("Informes", self.show_advanced_reports),
            ("Manual", self.show_manual_view),
        ]
        
        # Add Auditoría and Registro for admin users only
        if self.current_user_role == "Administrador":
            buttons.append(("Auditoría", self.show_audit_view))
            buttons.append(("Registro", self.show_audit_log_view))
            buttons.append(("Usuarios", self.open_enhanced_user_management))
        
        buttons.append(("Cerrar Sesión", self.show_login_screen))

        self.nav_buttons = {}
        for text, cmd in buttons:
            btn = tk.Button(nav_frame, text=text, command=lambda c=cmd, t=text: self.nav_command_wrapper(c, t), 
                            font=('Arial', 10, 'bold'), bg=COLOR_SECONDARY, fg="#333", 
                            relief="flat", padx=15, pady=8)
            btn.pack(side="left")
            self.nav_buttons[text] = btn
            
            def on_enter(e, b=btn): 
                if self.current_view_name != b.cget("text"):
                    b.configure(bg="white", fg=COLOR_PRIMARY)
            def on_leave(e, b=btn): 
                if self.current_view_name != b.cget("text"):
                    b.configure(bg=COLOR_SECONDARY, fg="#333")
            btn.bind("<Enter>", on_enter)
            btn.bind("<Leave>", on_leave)

        # --- Main Content Area ---
        self.main_content = tk.Frame(self.root, bg=COLOR_BG)
        self.main_content.pack(fill="both", expand=True, padx=20, pady=15)
        
        self.current_view_name = "Inicio"
        self.update_nav_styles()
        self.show_home_view()

    def nav_command_wrapper(self, command, name):
        self.current_view_name = name
        self.update_nav_styles()
        command()

    def update_nav_styles(self):
        """Update navigation buttons style based on current view"""
        for name, btn in self.nav_buttons.items():
            if name == self.current_view_name:
                btn.configure(bg=COLOR_PRIMARY, fg="white")
            else:
                btn.configure(bg=COLOR_SECONDARY, fg="#333")

    def update_marquee(self):
        """Animates the text in a loop from right to left"""
        try:
            if not hasattr(self, 'marquee_canvas') or not self.marquee_canvas.winfo_exists():
                return

            # Move text 2 pixels to the left
            self.marquee_canvas.move(self.marquee_text, -2, 0)
            
            # Since we use anchor="w", check bounds
            bbox = self.marquee_canvas.bbox(self.marquee_text)
            if bbox:
                x2 = bbox[2]
                if x2 < 0:
                    canvas_width = self.marquee_canvas.winfo_width()
                    if canvas_width < 10: canvas_width = self.root.winfo_width()
                    self.marquee_canvas.coords(self.marquee_text, canvas_width, 12)
            
            # Recursive call every 30ms
            self.marquee_id = self.root.after(30, self.update_marquee)
        except Exception:
            pass

    # --- VIEWS ---

    def show_home_view(self):
        self.clear_content()
            
        # Row 1: KPI Cards
        kpi_frame = tk.Frame(self.main_content, bg=COLOR_BG)
        kpi_frame.pack(fill="x", pady=(0, 20))
        
        total_assets = self.db.fetch_all("SELECT COUNT(*) FROM assets")[0][0]
        bad_assets = self.db.fetch_all("SELECT COUNT(*) FROM assets WHERE status IN ('Dañado', 'En reparación')")[0][0]
        total_val = self.db.fetch_all("SELECT SUM(value) FROM assets")[0][0] or 0.0
        total_docs = self.db.fetch_all("SELECT COUNT(*) FROM documents")[0][0]
        
        # Paleta de colores Premium para KPIs
        color_totales = "#2E86DE" # Azul Profundo
        color_danger = "#7A0026"  # Vinotinto (Dañados)
        color_success = "#229954" # Verde Esmeralda (Valor)
        color_info = "#F39C12"    # Naranja/Oro (Memos)
        
        # Formateo de moneda con puntos
        val_formateado = f"${total_val:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
        
        self.create_kpi_card(kpi_frame, "ACTIVOS TOTALES", str(total_assets), color_totales)
        self.create_kpi_card(kpi_frame, "DAÑADOS / REPARACIÓN", str(bad_assets), color_danger)
        self.create_kpi_card(kpi_frame, "VALOR TOTAL INVENTARIO", val_formateado, color_success)
        self.create_kpi_card(kpi_frame, "COMUNICACIONES", str(total_docs), color_info)
        
        # Row 2: Charts
        row2_frame = tk.Frame(self.main_content, bg=COLOR_BG)
        row2_frame.pack(fill="both", expand=True)

        # Left: Asset Status
        f1 = tk.Frame(row2_frame, bg=COLOR_CARD, highlightthickness=1, highlightbackground=COLOR_SECONDARY)
        f1.pack(side="left", fill="both", expand=True, padx=(0, 10))
        status_stats = {}
        res_status = self.db.fetch_all("SELECT status, COUNT(*) FROM assets GROUP BY status")
        for r in res_status: status_stats[r[0]] = r[1]
        try:
           ModernPieChart(f1, status_stats, width=480, height=230, title="ESTADO GLOBAL DE ACTIVOS", bg_color=COLOR_CARD, text_color=COLOR_TEXT).pack(pady=10)
        except:
           tk.Label(f1, text="Error al cargar gráfica de estados", bg=COLOR_CARD, fg="red").pack()

        # Right: Memo Performance (Dynamic last 5 months)
        f2 = tk.Frame(row2_frame, bg=COLOR_CARD, highlightthickness=1, highlightbackground=COLOR_SECONDARY)
        f2.pack(side="left", fill="both", expand=True, padx=(10, 0))
        memo_stats = []
        
        # Calculate last 5 months dynamically
        current_date = datetime.datetime.now()
        month_names = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"]
        
        for i in range(4, -1, -1):
            # Calculate month and year correctly
            temp_date = current_date - datetime.timedelta(days=30*i)
            past_month = temp_date.month
            year = temp_date.year
            
            # Label with Year (Ex: Ene 2026)
            month_label = f"{month_names[past_month-1]} {year}"
            month_num = f"{past_month:02d}"
            
            # Use 'memo_date' which is the correct column in database.py
            # The query searches: -MM- and Year
            res_tot = self.db.fetch_all(f"SELECT COUNT(*) FROM documents WHERE memo_date LIKE '{year}-{month_num}-%'")
            res_ans = self.db.fetch_all(f"SELECT COUNT(*) FROM documents WHERE is_answered=1 AND memo_date LIKE '{year}-{month_num}-%'")
            
            total = res_tot[0][0] if res_tot and len(res_tot) > 0 else 0
            ans = res_ans[0][0] if res_ans and len(res_ans) > 0 else 0
            memo_stats.append({"month": month_label, "total": total, "answered": ans})
            
        try:
           ModernBarChart(f2, memo_stats, width=540, height=230, title="GESTIÓN DE COMUNICACIONES", bg_color=COLOR_CARD, text_color=COLOR_PRIMARY).pack(pady=10)
        except Exception as e:
           print(f"Error en gráfica de memos: {e}")
           tk.Label(f2, text=f"Error: {str(e)}", bg=COLOR_CARD, fg="red").pack()

        # Row 3: New Visualizations (ISO & Value by Type)
        row3_v_frame = tk.Frame(self.main_content, bg=COLOR_BG)
        row3_v_frame.pack(fill="x", pady=(20, 0))

        # Left: ISO Distribution
        f3 = tk.Frame(row3_v_frame, bg=COLOR_CARD, highlightthickness=1, highlightbackground=COLOR_SECONDARY)
        f3.pack(side="left", fill="both", expand=True, padx=(0, 10))
        iso_stats = {}
        res_iso = self.db.fetch_all("SELECT iso_standard, COUNT(*) FROM assets GROUP BY iso_standard")
        for r in res_iso: iso_stats[r[0]] = r[1]
        try:
           ModernPieChart(f3, iso_stats, width=480, height=230, title="CUMPLIMIENTO NORMAS ISO", bg_color=COLOR_CARD, text_color=COLOR_TEXT).pack(pady=10)
        except:
           tk.Label(f3, text="Error al cargar gráfica ISO", bg=COLOR_CARD, fg="red").pack()

        # Right: Value by Asset Type
        f4 = tk.Frame(row3_v_frame, bg=COLOR_CARD, highlightthickness=1, highlightbackground=COLOR_SECONDARY)
        f4.pack(side="left", fill="both", expand=True, padx=(10, 0))
        type_val_stats = []
        res_val = self.db.fetch_all("SELECT asset_type, SUM(value) FROM assets GROUP BY asset_type")
        for r in res_val:
            type_val_stats.append({"month": r[0][:12], "total": int(r[1]), "answered": 0})
        
        # Paleta de colores para las barras
        bar_colors = ["#2E86DE", "#E67E22", "#2ECC71", "#9B59B6", "#F1C40F", "#E74C3C"]
        try:
           ModernBarChart(f4, type_val_stats, width=540, height=230, title="VALOR TOTAL POR TIPO DE BIEN", bg_color=COLOR_CARD, text_color=COLOR_PRIMARY, colors=bar_colors, prefix="$").pack(pady=10)
        except:
           tk.Label(f4, text="Error al cargar gráfica de valores", bg=COLOR_CARD, fg="red").pack()

    def create_kpi_card(self, parent, title, value, accent_color):
        card = tk.Frame(parent, bg=COLOR_CARD, highlightthickness=2, highlightbackground=accent_color)
        card.pack(side="left", fill="both", expand=True, padx=5)
        
        tk.Label(card, text=title, font=('Arial', 8, 'bold'), fg=COLOR_TEXT_DIM, bg=COLOR_CARD).pack(pady=(10, 0))
        tk.Label(card, text=value, font=('Arial', 18, 'bold'), fg=COLOR_TEXT, bg=COLOR_CARD).pack(pady=5)
        
        # Barra lateral de acento
        accent_bar = tk.Frame(card, bg=accent_color, height=4)
        accent_bar.pack(fill="x", side="bottom")

    def show_inventory_view(self):
        self.clear_content()
        
        # Header Inventory
        header = tk.Frame(self.main_content, bg=COLOR_BG)
        header.pack(fill="x", pady=(0, 10))
        tk.Label(header, text="Inventario de Bienes Nacionales", font=('Arial', 14, 'bold'), fg=COLOR_PRIMARY, bg=COLOR_BG).pack(side="left")
        
        btn_frame = tk.Frame(header, bg=COLOR_BG)
        btn_frame.pack(side="right")
        
        if self.current_user_role == "Administrador":
            tk.Button(btn_frame, text="+ Nuevo Bien", command=lambda: self.open_asset_modal(), bg=COLOR_PRIMARY, fg="white", padx=10).pack(side="left", padx=5)
            tk.Button(btn_frame, text="📊 Importar Excel", command=self.import_from_excel, bg="#E67E22", fg="white", padx=10).pack(side="left", padx=5)
            tk.Button(btn_frame, text="Exportar a Excel", command=lambda: self.export_report('xls'), bg="#229954", fg="white", padx=10).pack(side="left", padx=5)
            tk.Button(btn_frame, text="Exportar a PDF", command=lambda: self.export_report('pdf'), bg="#7A0026", fg="white", padx=10).pack(side="left", padx=5)
        
        # Search avanzado (Estilo Comunicaciones)
        search_panel = tk.LabelFrame(self.main_content, text="🔍 Búsqueda Avanzada de Bienes", bg=COLOR_BG, font=('Arial', 9, 'bold'), padx=15, pady=10)
        search_panel.pack(fill="x", pady=5)
        
        # Filtro Texto
        tk.Label(search_panel, text="Texto:", bg=COLOR_BG).grid(row=0, column=0, padx=5)
        self.search_entry = ttk.Entry(search_panel, width=25)
        self.search_entry.grid(row=0, column=1, padx=5)
        self.search_entry.bind('<Return>', lambda e: self.load_data())
        
        # Filtro Tipo
        tk.Label(search_panel, text="Tipo:", bg=COLOR_BG).grid(row=0, column=2, padx=5)
        self.filter_type = tk.StringVar(value="Todos")
        res_types = self.db.fetch_all("SELECT DISTINCT asset_type FROM assets")
        types = ["Todos"] + [r[0] for r in res_types]
        self.cmb_type = ttk.Combobox(search_panel, textvariable=self.filter_type, values=types, width=15, state="readonly")
        self.cmb_type.grid(row=0, column=3, padx=5)
        self.cmb_type.bind("<<ComboboxSelected>>", lambda e: self.load_data())
        
        # Filtro Ubicación
        tk.Label(search_panel, text="Ubicación:", bg=COLOR_BG).grid(row=0, column=4, padx=5)
        self.filter_location = tk.StringVar(value="Todas")
        res_locs = self.db.fetch_all("SELECT DISTINCT location FROM assets")
        locs = ["Todas"] + [r[0] for r in res_locs]
        self.cmb_loc = ttk.Combobox(search_panel, textvariable=self.filter_location, values=locs, width=15, state="readonly")
        self.cmb_loc.grid(row=0, column=5, padx=5)
        self.cmb_loc.bind("<<ComboboxSelected>>", lambda e: self.load_data())

        # Filtro Estado
        tk.Label(search_panel, text="Estado:", bg=COLOR_BG).grid(row=0, column=6, padx=5)
        self.filter_status = tk.StringVar(value="Todos")
        estados = ["Todos", "Operativo", "Dañado", "En reparación", "Desincorporado", "Nuevo"]
        self.cmb_status = ttk.Combobox(search_panel, textvariable=self.filter_status, values=estados, width=12, state="readonly")
        self.cmb_status.grid(row=0, column=7, padx=5)
        self.cmb_status.bind("<<ComboboxSelected>>", lambda e: self.load_data())
        
        # Botones acción
        tk.Button(search_panel, text="Buscar", command=self.load_data, bg=COLOR_PRIMARY, fg="white", padx=15).grid(row=0, column=8, padx=10)
        tk.Button(search_panel, text="Limpiar", command=self.clear_inventory_search, bg=COLOR_SECONDARY, padx=10).grid(row=0, column=9)

        # Table Container con Scrollbars
        table_container = tk.Frame(self.main_content)
        table_container.pack(fill="both", expand=True, pady=10)
        
        # Scrollbar Vertical
        v_scrollbar = ttk.Scrollbar(table_container, orient="vertical")
        v_scrollbar.pack(side="right", fill="y")
        
        # Scrollbar Horizontal
        h_scrollbar = ttk.Scrollbar(table_container, orient="horizontal")
        h_scrollbar.pack(side="bottom", fill="x")
        
        # Table
        columns = ("ID", "Ubicación", "Tipo", "Marca", "Modelo", "Serial", "QR", "Fotos", "Fecha Adquisición", "Procesador", "RAM", "Almacenamiento", "Estado", "Valor $", "ISO", "Asignado a", "Observaciones")
        self.tree = ttk.Treeview(self.main_content, columns=columns, show="headings", 
                                 yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)
        
        # Anchos mejorados para mejor visualización
        col_widths = [50, 100, 100, 100, 100, 120, 60, 60, 100, 90, 70, 90, 90, 80, 80, 80, 100, 150]
        
        for col, width in zip(columns, col_widths):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=width, minwidth=50)
        
        # Configurar scrollbars
        v_scrollbar.config(command=self.tree.yview)
        h_scrollbar.config(command=self.tree.xview)
        
        # Empaquetar treeview dentro del contenedor
        self.tree.pack(in_=table_container, fill="both", expand=True, side="left")
        
        # Bind events
        self.tree.bind("<Double-1>", self.on_item_double_click)
        self.tree.bind("<Button-3>", self.show_context_menu)
        
        self.load_data()

    def show_context_menu(self, event):
        item = self.tree.identify_row(event.y)
        if item:
            self.tree.selection_set(item)
            menu = tk.Menu(self.root, tearoff=0)
            menu.add_command(label="📝 Editar Bien", command=self.on_item_double_click)
            menu.add_command(label="📱 Ver Código QR", command=self.show_qr_code)
            menu.add_separator()
            menu.add_command(label="📄 Imprimir Etiqueta", command=self.print_asset_label)
            if self.current_user_role == "Administrador":
                menu.add_separator()
                menu.add_command(label="❌ Eliminar Bien", command=self.delete_selected_asset, foreground="red")
            menu.post(event.x_root, event.y_root)

    def delete_selected_asset(self):
        item = self.tree.selection()
        if not item: return
        asset_id = self.tree.item(item[0])['values'][0]
        if messagebox.askyesno("Confirmar", f"¿Está seguro de eliminar el bien ID {asset_id}?"):
            self.db.execute_query("DELETE FROM assets WHERE id = ?", (asset_id,))
            self.log_audit("DELETE_ASSET", f"Eliminado bien ID {asset_id}")
            self.load_data()

    def get_asset_icon(self, asset_type):
        """Returns a modern icon based on asset type"""
        at = asset_type.lower()
        # Unicode icons are usually small, using spaces or specific fonts helps but here we just provide more varied ones
        if "computadora" in at or "pc" in at: return "🖥️ "
        if "laptop" in at or "portátil" in at: return "💻 "
        if "teléfono" in at or "desktop phone" in at: return "☎️ "
        if "smartphone" in at or "celular" in at: return "📱 "
        if "tablet" in at: return "📟 "
        if "impresora" in at: return "🖨️ "
        if "servidor" in at: return "🗄️ "
        if "red" in at or "switch" in at or "router" in at: return "🌐 "
        if "scanner" in at: return "📠 "
        return "⚙️ "

    def load_data(self):
        query = "SELECT * FROM assets WHERE 1=1"
        params = []
        
        # Filtro Texto
        search = self.search_entry.get().strip()
        if search:
            search_val = f"%{search.lower()}%"
            query += " AND (LOWER(location) LIKE ? OR LOWER(asset_type) LIKE ? OR LOWER(brand) LIKE ? OR LOWER(serial_number) LIKE ? OR LOWER(model) LIKE ? OR LOWER(assigned_to) LIKE ? OR LOWER(observations) LIKE ?)"
            params.extend([search_val] * 7)
            
        # Filtro Tipo
        asset_type = self.filter_type.get()
        if asset_type != "Todos":
            query += " AND asset_type = ?"
            params.append(asset_type)
            
        # Filtro Ubicación
        location = self.filter_location.get()
        if location != "Todas":
            query += " AND location = ?"
            params.append(location)

        # Filtro Estado
        status = self.filter_status.get()
        if status != "Todos":
            query += " AND status = ?"
            params.append(status)
        
        for i in self.tree.get_children():
            self.tree.delete(i)
            
        assets = self.db.fetch_all(query, tuple(params))
        for asset in assets:
            # Mapeo correcto de columnas según la estructura de la BD
            # id(0), asset_type(1), brand(2), model(3), serial_number(4), status(5), 
            # location(6), assigned_to(7), acquisition_date(8), observations(9),
            # processor(10), ram(11), storage(12), value(13), iso_standard(14), created_at(15), qr_code(16)
            
            proc = asset[10] if len(asset) > 10 else ""
            ram = asset[11] if len(asset) > 11 else ""
            stor = asset[12] if len(asset) > 12 else ""
            val = asset[13] if len(asset) > 13 else 0.0
            iso = asset[14] if len(asset) > 14 else "N/A"
            qr_path = asset[16] if len(asset) > 16 and asset[16] else "Sin QR"
            qr_display = "✓" if qr_path != "Sin QR" else "✗"
            acquisition_date = asset[8] if len(asset) > 8 and asset[8] else "N/A"
            
            # Obtener conteo de fotos
            try:
                photo_result = self.db.fetch_one("SELECT COUNT(*) FROM asset_images WHERE asset_id = ?", (asset[0],))
                photo_count = photo_result[0] if photo_result else 0
                photos_display = f"📷 {photo_count}" if photo_count > 0 else "📷 0"
            except:
                photos_display = "📷 0"
            
            icon = self.get_asset_icon(asset[1])
            type_with_icon = f"{icon} {asset[1]}"

            values = (
                asset[0], asset[6], type_with_icon, asset[2], asset[3], asset[4],
                qr_display, photos_display, acquisition_date, proc, ram, stor, asset[5], 
                f"${val:,.2f}", iso, asset[7], asset[9]
            )
            self.tree.insert("", "end", values=values)

    def clear_inventory_search(self):
        """Limpiar todos los filtros del inventario"""
        self.search_entry.delete(0, tk.END)
        self.filter_type.set("Todos")
        self.filter_location.set("Todas")
        self.filter_status.set("Todos")
        self.load_data()

    def show_qr_code(self):
        """Mostrar ventana con el código QR del activo seleccionado"""
        try:
            item = self.tree.selection()[0]
            asset_id = self.tree.item(item)['values'][0]
            
            # Obtener datos del activo incluyendo QR
            asset_data = self.db.fetch_one("SELECT * FROM assets WHERE id = ?", (asset_id,))
            if not asset_data:
                messagebox.showerror("Error", "No se encontró el activo")
                return
            
            qr_path = asset_data[16] if len(asset_data) > 16 else None
            serial = asset_data[4] if len(asset_data) > 4 else "N/A"
            asset_type = asset_data[1] if len(asset_data) > 1 else "N/A"
            
            if not qr_path or not os.path.exists(qr_path):
                messagebox.showinfo("QR Code", "Este activo no tiene código QR generado")
                return
            
            # Crear ventana modal para mostrar QR
            qr_window = tk.Toplevel(self.root)
            qr_window.title(f"Código QR - {asset_type} - {serial}")
            qr_window.geometry("400x450")
            qr_window.configure(bg="white")
            qr_window.grab_set()
            
            # Cargar imagen QR
            try:
                from PIL import Image, ImageTk
                qr_image = Image.open(qr_path)
                qr_image = qr_image.resize((250, 250), Image.Resampling.LANCZOS)
                qr_photo = ImageTk.PhotoImage(qr_image)
                
                # Mostrar QR
                qr_label = tk.Label(qr_window, image=qr_photo, bg="white")
                qr_label.pack(pady=20)
                
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo cargar la imagen QR: {str(e)}")
                qr_window.destroy()
                return
            
            # Información del activo
            info_frame = tk.Frame(qr_window, bg="white")
            info_frame.pack(pady=10)
            
            tk.Label(info_frame, text=f"Tipo: {asset_type}", font=('Arial', 11), bg="white").pack()
            tk.Label(info_frame, text=f"Serial: {serial}", font=('Arial', 11, 'bold'), bg="white").pack()
            tk.Label(info_frame, text=f"ID: {asset_id}", font=('Arial', 10), fg="gray", bg="white").pack()
            
            # Botones
            btn_frame = tk.Frame(qr_window, bg="white")
            btn_frame.pack(pady=20)
            
            tk.Button(btn_frame, text="Cerrar (Esc)", command=qr_window.destroy, 
                     bg=COLOR_PRIMARY, fg="white", padx=20).pack(side="left", padx=5)
            tk.Button(btn_frame, text="Imprimir", command=lambda: self.print_qr_label(asset_data), 
                     bg=COLOR_SECONDARY, fg=COLOR_TEXT, padx=20).pack(side="left", padx=5)
            
            # Bind Escape
            qr_window.bind('<Escape>', lambda e: qr_window.destroy())
            
        except IndexError:
            pass
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo mostrar el código QR: {str(e)}")

    def print_asset_label(self):
        """Imprimir etiqueta del activo seleccionado"""
        try:
            item = self.tree.selection()[0]
            asset_id = self.tree.item(item)['values'][0]
            asset_data = self.db.fetch_one("SELECT * FROM assets WHERE id = ?", (asset_id,))
            if asset_data:
                self.print_qr_label(asset_data)
        except IndexError:
            pass

    def print_qr_label(self, asset_data):
        """Función para imprimir etiqueta con QR (simulación)"""
        try:
            # Importar para generar QR si no existe
            from src.features.qr_generator import generate_qr_for_asset
            
            asset_id = asset_data[0]
            serial = asset_data[4] if len(asset_data) > 4 else "N/A"
            asset_type = asset_data[1] if len(asset_data) > 1 else "N/A"
            brand = asset_data[2] if len(asset_data) > 2 else "N/A"
            model = asset_data[3] if len(asset_data) > 3 else "N/A"
            
            # Generar QR si no existe
            qr_path = asset_data[16] if len(asset_data) > 16 else None
            if not qr_path or not os.path.exists(qr_path):
                qr_path = generate_qr_for_asset(asset_id, serial)
                # Actualizar BD
                self.db.execute_query("UPDATE assets SET qr_code = ? WHERE id = ?", (qr_path, asset_id))
            
            messagebox.showinfo("Impresión de Etiqueta", 
                              f"Etiqueta lista para imprimir:\n\n"
                              f"📋 {asset_type} {brand} {model}\n"
                              f"🔢 Serial: {serial}\n"
                              f"🆔 ID: {asset_id}\n\n"
                              f"✅ Código QR incluido\n\n"
                              f"(Función de impresión simulada)")
            
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo preparar la etiqueta: {str(e)}")

    def on_item_double_click(self, event=None):
        if self.current_user_role != "Administrador": return
        try:
            item = self.tree.selection()[0]
            asset_id = self.tree.item(item)['values'][0]
            # Pass ID only, simpler and safer
            self.open_asset_modal(asset_id)
        except IndexError:
            pass

    def open_asset_modal(self, asset_id=None):
        modal = tk.Toplevel(self.root)
        modal.title("Gestión de Activo" if not asset_id else f"Editar Activo #{asset_id}")
        modal.geometry("1200x800")
        modal.configure(bg=COLOR_BG)
        modal.grab_set()
        
        # Determine strict mode for specific fields based on existing data
        existing_data = {}
        if asset_id:
            try:
                # Fetch with column names for robustness
                if self.db.connect():
                    try:
                        self.db.cursor.execute("SELECT * FROM assets WHERE id = ?", (asset_id,))
                        columns = [description[0] for description in self.db.cursor.description]
                        row = self.db.cursor.fetchone()
                        if row:
                            existing_data = dict(zip(columns, row))
                    finally:
                        self.db.close()
            except Exception as e:
                messagebox.showerror("Error", f"Error recuperando datos del activo: {e}")
                modal.destroy()
                return

        # Modal Header
        header_frame = tk.Frame(modal, bg=COLOR_PRIMARY, height=50)
        header_frame.pack(fill="x")
        tk.Label(header_frame, text="📋 REGISTRO DE BIEN TECNOLÓGICO", font=('Arial', 14, 'bold'), fg="white", bg=COLOR_PRIMARY).pack(pady=12)
        
        # Main Content Frame
        main_content = tk.Frame(modal, bg=COLOR_BG)
        main_content.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Left Panel - Formulario
        left_panel = tk.Frame(main_content, bg=COLOR_BG)
        left_panel.pack(side="left", fill="both", expand=True, padx=(0, 10))
        
        # Right Panel - QR e Imágenes
        right_panel = tk.Frame(main_content, bg=COLOR_BG, width=450)
        right_panel.pack(side="right", fill="both")
        right_panel.pack_propagate(False)
        
        entries = {}
        
        # ===== PANEL IZQUIERDO - FORMULARIO =====
        
        # Style for LabelFrames
        style = ttk.Style()
        style.configure("Group.TLabelframe", background=COLOR_BG)
        style.configure("Group.TLabelframe.Label", font=('Arial', 10, 'bold'), foreground=COLOR_PRIMARY)
        
        # 1. Información de Identificación
        group1 = ttk.LabelFrame(left_panel, text=" IDENTIFICACIÓN DEL BIEN ", style="Group.TLabelframe")
        group1.pack(fill="x", pady=(0, 10))
        
        # Map DB columns to Display Labels
        # (Label, DB_Column, WidgetType)
        fields_config = [
            ("Tipo", "asset_type", "entry"),
            ("Marca", "brand", "entry"), 
            ("Modelo", "model", "entry"), 
            ("Serial", "serial_number", "entry"), 
            ("Valor $", "value", "entry")
        ]
        
        for i, (label, col_name, wtype) in enumerate(fields_config):
            row, col = i // 2, (i % 2) * 2
            tk.Label(group1, text=label, bg=COLOR_BG).grid(row=row, column=col, padx=8, pady=3, sticky="w")
            e = ttk.Entry(group1, width=25)
            e.grid(row=row, column=col+1, padx=8, pady=3, sticky="ew")
            # Load data if exists
            if asset_id and col_name in existing_data:
                val = existing_data[col_name]
                e.insert(0, str(val) if val is not None else "")
            entries[label] = e

        # 2. Datos de Ubicación y Estado
        group2 = ttk.LabelFrame(left_panel, text=" UBICACIÓN Y CUMPLIMIENTO ", style="Group.TLabelframe")
        group2.pack(fill="x", pady=(0, 10))
        
        # Date Field
        tk.Label(group2, text="Fecha Adquisición:", bg=COLOR_BG).grid(row=0, column=0, padx=8, pady=3, sticky="w")
        acquisition_date_entry = ModernDateEntry(group2)
        acquisition_date_entry.grid(row=0, column=1, padx=8, pady=3, sticky="ew")
        if asset_id and existing_data.get("acquisition_date"):
            acquisition_date_entry.set_date(existing_data["acquisition_date"])
        
        fields_config_2 = [
            ("Ubicación", "location", "entry"), 
            ("Estado", "status", "combo", ["Operativo", "Dañado", "En reparación", "Nuevo"]),
            ("Asignado a", "assigned_to", "entry"),
            ("Norma ISO", "iso_standard", "combo", ["N/A", "ISO 27001 (Seguridad)", "ISO 9001 (Calidad)", "ISO 14001 (Ambiente)", "ISO/IEC 20000"])
        ]
        
        for i, item in enumerate(fields_config_2):
            label, col_name, wtype = item[0], item[1], item[2]
            row_idx = (i+1) // 2
            col_idx = ((i+1) % 2) * 2
            
            tk.Label(group2, text=label, bg=COLOR_BG).grid(row=row_idx, column=col_idx, padx=8, pady=3, sticky="w")
            
            val = existing_data.get(col_name, "") if asset_id else ""
            if val is None: val = ""
            
            if wtype == "entry":
                e = ttk.Entry(group2, width=25)
                e.insert(0, str(val))
                e.grid(row=row_idx, column=col_idx+1, padx=8, pady=3, sticky="ew")
                entries[label] = e
            elif wtype == "combo":
                c = ttk.Combobox(group2, values=item[3], width=22)
                c.set(str(val))
                c.grid(row=row_idx, column=col_idx+1, padx=8, pady=3, sticky="ew")
                entries[label] = c

        # 3. Especificaciones Técnicas
        group3 = ttk.LabelFrame(left_panel, text=" ESPECIFICACIONES TÉCNICAS ", style="Group.TLabelframe")
        group3.pack(fill="x", pady=(0, 10))
        
        fields_config_3 = [("Procesador", "processor"), ("RAM", "ram"), ("Almacenamiento", "storage")]
        for i, (label, col_name) in enumerate(fields_config_3):
            row, col = i // 2, (i % 2) * 2
            tk.Label(group3, text=label, bg=COLOR_BG).grid(row=row, column=col, padx=8, pady=3, sticky="w")
            e = ttk.Entry(group3, width=25)
            # Load data
            if asset_id:
                val = existing_data.get(col_name, "")
                e.insert(0, str(val) if val is not None else "")
            e.grid(row=row, column=col+1, padx=8, pady=3, sticky="ew")
            entries[label] = e
        
        # 4. Observaciones
        group4 = ttk.LabelFrame(left_panel, text=" NOTAS ADICIONALES ", style="Group.TLabelframe")
        group4.pack(fill="both", expand=True)
        
        tk.Label(group4, text="Observaciones", bg=COLOR_BG).pack(anchor="w", padx=8, pady=2)
        t = tk.Text(group4, height=4, font=('Arial', 10))
        t.pack(fill="both", expand=True, padx=8, pady=5)
        if asset_id:
            val = existing_data.get("observations", "")
            t.insert("1.0", str(val) if val is not None else "")
        entries["Observaciones"] = t
        
        # ===== PANEL DERECHO - QR E IMÁGENES =====
        
        # Widget QR
        if asset_id:
            # Re-fetch tuple for legacy widget compatibility if needed, or pass ID
            # The QR widget takes (parent, asset_id, full_data_tuple)
            # Let's reconstruct a pseudo-tuple or modify widget. 
            # Actually QRDisplayWidget mainly needs ID and serial/type.
            # Let's check QRDisplayWidget signature. Assuming it needs tuple for now.
            try:
                # We can just pass the existing_data dict if we modify QR widget, 
                # but safer to query a tuple for now to verify.
                # Or just pass the dict and trust it ignores what it doesn't need.
                # Looking at code: it uses indices.
                # So we must provide proper tuple or fix widget.
                # Let's fetch tuple for compatibility.
                data_tuple = self.db.fetch_one("SELECT * FROM assets WHERE id = ?", (asset_id,))
                qr_widget = QRDisplayWidget(right_panel, asset_id, data_tuple)
                qr_widget.pack(fill="x", pady=(0, 10))
            except:
                pass
        else:
            placeholder_qr = tk.Frame(right_panel, bg="white", relief=tk.RIDGE, bd=1, height=200)
            placeholder_qr.pack(fill="x", pady=(0, 10))
            placeholder_qr.pack_propagate(False)
            tk.Label(placeholder_qr, text="📱\n\nCódigo QR\n\nse generará\n\ndespués de guardar", 
                    font=('Arial', 10), fg="#999", bg="white").pack(expand=True)
        
        # Galería de imágenes
        if asset_id:
            # Asegurar que ImageGallery se empaquete correctamente
            image_gallery = ImageGallery(right_panel, asset_id, editable=True)
            image_gallery.pack(fill="both", expand=True, pady=5)
#            image_gallery.load_images() # Ya se llama en el __init__
        else:
            placeholder_gallery = tk.Frame(right_panel, bg="white", relief=tk.RIDGE, bd=1)
            placeholder_gallery.pack(fill="both", expand=True)
            tk.Label(placeholder_gallery, text="📸\n\nGalería de Imágenes\n\nse habilitará\ndespués de guardar", 
                    font=('Arial', 10), fg="#999", bg="white").pack(expand=True)
        
        def save():
            # Validación básica
            required_fields = ["Ubicación", "Tipo", "Marca", "Serial"]
            missing_fields = [field for field in required_fields if not entries[field].get().strip()]
            
            if missing_fields:
                messagebox.showwarning("Campos Requeridos", f"Por favor complete los campos obligatorios: {', '.join(missing_fields)}")
                return
            
            data = {k: (v.get("1.0", tk.END).strip() if isinstance(v, tk.Text) else v.get()) for k, v in entries.items()}
            
            # Obtener fecha de adquisición
            acquisition_date = acquisition_date_entry.get()
            
            try:
                val_num = float(data["Valor $"].replace(",", ""))
            except:
                val_num = 0.0

            # Verificar duplicados de serial solo para nuevos registros
            if not existing_data:
                existing_serial = self.db.fetch_one("SELECT id FROM assets WHERE serial_number = ?", (data["Serial"],))
                if existing_serial:
                    messagebox.showerror("Error", "Ya existe un activo con este número de serial")
                    return

            action = "UPDATE" if existing_data else "CREATE"
            
            try:
                if existing_data:
                    sql = """UPDATE assets SET 
                             location=?, asset_type=?, brand=?, model=?, serial_number=?, 
                             processor=?, ram=?, storage=?, status=?, value=?, iso_standard=?,
                             assigned_to=?, observations=?, acquisition_date=? WHERE id=?"""
                    self.db.execute_query(sql, (
                        data["Ubicación"], data["Tipo"], data["Marca"], data["Modelo"], data["Serial"], 
                        data["Procesador"], data["RAM"], data["Almacenamiento"], data["Estado"], 
                        val_num, data["Norma ISO"], data["Asignado a"], data["Observaciones"], 
                        acquisition_date, asset_id
                    ))
                    self.log_audit("UPDATE_ASSET", f"Actualizado activo ID: {asset_id}")
                else:
                    sql = """INSERT INTO assets (location, asset_type, brand, model, serial_number, 
                             processor, ram, storage, status, value, iso_standard, assigned_to, observations, acquisition_date) 
                             VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)"""
                    self.db.execute_query(sql, (
                        data["Ubicación"], data["Tipo"], data["Marca"], data["Modelo"], data["Serial"], 
                        data["Procesador"], data["RAM"], data["Almacenamiento"], data["Estado"], 
                        val_num, data["Norma ISO"], data["Asignado a"], data["Observaciones"], acquisition_date
                    ))
                    self.log_audit("CREATE_ASSET", f"Creado nuevo activo: {data['Serial']}")
                
                messagebox.showinfo("Éxito", "Datos guardados correctamente")
                modal.destroy()
                self.load_data()
                
            except Exception as e:
                messagebox.showerror("Error", f"No se pudieron guardar los datos: {str(e)}")
                return

        # Footer Buttons
        button_frame = tk.Frame(modal, bg=COLOR_BG)
        button_frame.pack(fill="x", padx=20, pady=10)
        
        tk.Button(button_frame, text="GUARDAR CAMBIOS (Enter)", command=save, 
                 bg=COLOR_PRIMARY, fg="white", font=('Arial', 10, 'bold'), 
                 padx=20, pady=10).pack(side="left", expand=True, fill="x", padx=5)
        tk.Button(button_frame, text="CANCELAR (Esc)", command=modal.destroy, 
                 bg=COLOR_SECONDARY, fg=COLOR_TEXT, font=('Arial', 10), 
                 padx=20, pady=10).pack(side="right", expand=True, fill="x", padx=5)
        
        # Bind Enter para guardar y Escape para cerrar
        modal.bind('<Return>', lambda e: save())
        modal.bind('<Escape>', lambda e: modal.destroy())

    def show_minutes_view(self):
        """Vista de actas funcional"""
        self.clear_content()
        
        try:
            # Crear vista de actas usando la clase MinutesView
            minutes_view = MinutesView(self.main_content, self.db, self.current_user)
            self.log_audit("VIEW_MINUTES", "Acceso al módulo de actas")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo cargar el módulo de actas: {str(e)}")
            # Fallback a mensaje de error
            error_frame = tk.Frame(self.main_content, bg="white", relief=tk.RIDGE, bd=2)
            error_frame.pack(fill="both", expand=True, pady=20)
            tk.Label(error_frame, text=f"❌ Error al cargar módulo de actas\n\n{str(e)}", 
                    font=('Arial', 14), fg="red", bg="white").pack(expand=True)

    def show_dynamic_dashboard(self):
        """Mostrar tablero dinámico con análisis avanzado"""
        self.clear_content()
        
        try:
            # Crear dashboard dinámico
            dashboard = DynamicDashboard(self.main_content, self.db)
            dashboard.pack(fill="both", expand=True)
            
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo cargar el dashboard: {str(e)}")

    def import_from_excel(self):
        """Importar datos desde Excel"""
        if self.current_user_role != "Administrador":
            messagebox.showerror("Acceso Denegado", "Solo los administradores pueden importar datos desde Excel")
            return
        
        try:
            # Corregir el parámetro pasado a ExcelImportManager
            import_manager = ExcelImportManager(self.root, self.db, self.current_user, self.current_user_role)
            import_manager.show_import_dialog()
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo iniciar el módulo de importación: {str(e)}")

    def export_report(self, format_type):
        """Exportar datos a diferentes formatos"""
        try:
            from src.features.reports import ReportGenerator
            reporter = ReportGenerator()
            
            # Obtener datos actuales de la tabla
            data = []
            headers = []
            if hasattr(self, 'tree') and self.tree.winfo_exists():
                # Obtener headers
                headers = list(self.tree["columns"])
                
                for row_id in self.tree.get_children():
                    row_data = self.tree.item(row_id)['values']
                    data.append(row_data)
            
            if not data:
                messagebox.showwarning("Sin Datos", "No hay datos para exportar")
                return
            
            # Seleccionar archivo
            filename = filedialog.asksaveasfilename(
                defaultextension=f".{format_type}",
                filetypes=[(f"{format_type.upper()} files", f"*.{format_type}"), ("All files", "*.*")]
            )
            
            if not filename:
                return
            
            # Exportar según formato
            if format_type == 'csv':
                success, msg = reporter.export_csv(filename, data, headers)
            elif format_type == 'xls':
                success, msg = reporter.export_excel(filename, data, headers)
            elif format_type == 'pdf':
                success, msg = reporter.export_pdf(filename, data, headers)
            else:
                messagebox.showerror("Formato no soportado", f"El formato {format_type} no está soportado")
                return
            
            if success:
                messagebox.showinfo("Éxito", f"Datos exportados exitosamente en formato {format_type.upper()}")
            else:
                messagebox.showerror("Error", f"No se pudo exportar: {msg}")
            
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo exportar los datos: {str(e)}")

    def open_enhanced_user_management(self):
        """Abrir gestión de usuarios mejorada"""
        try:
            user_manager = EnhancedUserManager(self.root, self.db, self.current_user, audit_callback=self.log_audit)
            user_manager.show_user_management_window()
            self.log_audit("VIEW_USER_MANAGEMENT", "Acceso al módulo de gestión de usuarios")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo abrir la gestión de usuarios: {str(e)}")
            print(f"Error detallado: {e}")  # Para debugging

    def show_manual_view(self):
        """Manual de usuario técnico premium con descripciones exhaustivas (Versión Final Corregida)"""
        print("\n>>> CARGANDO MANUAL PREMIUM V.FINAL (SIN MAGISTRAL)")
        self.clear_content()
        
        main_frame = tk.Frame(self.main_content, bg=COLOR_BG)
        main_frame.pack(fill="both", expand=True)

        # Header Institucional Refinado
        title_f = tk.Frame(main_frame, bg=COLOR_PRIMARY, height=100)
        title_f.pack(fill="x")
        tk.Label(title_f, text="🏛️ SISTEMA INTEGRAL DE GESTIÓN TIC - SENIAT", 
                 font=('Arial', 22, 'bold'), fg="white", bg=COLOR_PRIMARY).pack(pady=(20, 5))
        tk.Label(title_f, text="GUÍA TÉCNICA OPERATIVA Y FUNCIONAL DE COMPONENTES", 
                 font=('Arial', 10, 'italic'), fg="#FFD700", bg=COLOR_PRIMARY).pack(pady=(0, 15))

        # Contenedor con Scroll
        container = tk.Frame(main_frame, bg=COLOR_BG)
        container.pack(fill="both", expand=True, padx=40, pady=(20, 40))

        canvas = tk.Canvas(container, bg=COLOR_BG, highlightthickness=0)
        scrollbar = ttk.Scrollbar(container, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=COLOR_BG)

        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        # Ancho ajustado a 900 para mayor compatibilidad
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw", width=900)
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        def add_category(parent, title, icon):
            f = tk.Frame(parent, bg=COLOR_BG)
            f.pack(fill="x", pady=(20, 10))
            tk.Label(f, text=f"{icon} {title}", font=('Arial', 16, 'bold'), fg=COLOR_PRIMARY, bg=COLOR_BG).pack(side="left")
            tk.Frame(f, bg=COLOR_PRIMARY, height=2, width=300).pack(side="left", padx=15, pady=5)

        def add_module_card(parent, title, description):
            card = tk.Frame(parent, bg="white", padx=30, pady=25, relief=tk.RIDGE, bd=1)
            card.pack(fill="x", pady=10)
            
            tk.Label(card, text=title, font=('Arial', 14, 'bold'), fg=COLOR_PRIMARY, bg="white").pack(anchor="w")
            tk.Frame(card, bg=COLOR_PRIMARY, height=2, width=150).pack(anchor="w", pady=(5, 12))
            
            # ELIMINADO line_spacing que causaba el error de renderizado
            lbl = tk.Label(card, text=description.strip(), font=('Segoe UI', 10), justify="left", 
                          wraplength=780, bg="white", fg="#444")
            lbl.pack(anchor="w", fill="x")

        # --- SECCIÓN I: PROTOCOLOS RÁPIDOS ---
        add_category(scrollable_frame, "CONSULTA DE OPERACIONES RÁPIDAS", "⌨️")
        add_module_card(scrollable_frame, "Atajos de Teclado y Navegación", 
                 "• ENTER: Confirmación de credenciales, guardado de registros y ejecución de consultas avanzadas.\n"
                 "• ESC: Cierre inmediato de ventanas modales y anulación de procesos de edición en curso.\n"
                 "• DOBLE CLICK: Apertura instantánea de la ficha técnica de cualquier bien para su gestión.\n"
                 "• CLICK DERECHO: Despliegue de herramientas adicionales (Generar QR, Cambiar Estado, Imprimir Etiquetas).\n"
                 "• CTRL+F: Enfocar cursor en el motor de búsqueda global para localización inmediata de activos.")

        # --- SECCIÓN II: INGENIERÍA DE MÓDULOS ---
        add_category(scrollable_frame, "ARQUITECTURA FUNCIONAL DEL SISTEMA", "⚙️")

        modules_info = [
            ("📊 CENTRO DE MANDO Y CONTROL (INICIO)", 
             "Panel estratégico de bienvenida que sintetiza el estado global de la infraestructura tecnológica. Procesa KPIs cruciales: conteo exacto de activos, valoración patrimonial total y alertas sobre equipos en estado crítico, permitiendo una visión de 360 grados inmediata al ingresar."),
            
            ("🖥️ GESTIÓN MAESTRA DE ACTIVOS (INVENTARIO)", 
             "El núcleo del sistema diseñado para el control forense de hardware. Permite el registro de seriales, especificaciones de CPU/RAM/Disco y la vinculación de responsables. Integra un sistema multimedia para fotos del activo y un motor de códigos QR que asegura la trazabilidad física de cada bien institucional."),

            ("📈 BUSINESS INTELLIGENCE (RESUMEN DINÁMICO)", 
             "Módulo de análisis métrico que transforma datos estáticos en conocimiento estratégico. Utiliza gráficos interactivos para desglosar la distribución de equipos por tipo y sede, facilitando la toma de decisiones gerenciales sobre renovación de stock y asignación de recursos."),

            ("📄 GESTIÓN DE CORRESPONDENCIA (DOCUMENTOS)", 
             "Administración centralizada de comunicaciones oficiales (Memos). Implementa un flujo documental digital donde cada comunicación puede asociarse a un PDF escaneado, con seguimiento de estados (Atendido/Pendiente), eliminando la pérdida de información en el flujo operativo."),

            ("📋 PROTOCOLOS DE CUSTODIA (ACTAS)", 
             "Motor automatizado para la creación de documentos administrativos de Entrega, Salida y Entrada. Asegura que cada movimiento de equipo sea legalmente respaldado por un acta con formato oficial, asignando responsabilidad física directa al funcionario correspondiente."),

            ("📥 ANALÍTICA INSTITUCIONAL Y REPORTES", 
             "Generador masivo de informes oficiales en formatos PDF, Excel y Word. Incluye algoritmos para el cálculo de depreciación lineal acumulada, permitiendo auditorías financieras precisas y la exportación de listados oficiales listos para firma y sello de la gerencia."),

            ("🔍 EXAMINACIÓN Y AUDITORÍA TIC", 
             "Componente de seguridad que mantiene una bitácora criptográfica inalterable de cada acción realizada en el sistema. Detalla qué usuario realizó qué cambio, cuándo lo hizo y desde qué módulo, garantizando la transparencia absoluta exigida por la Contraloría."),

            ("🔐 GOBERNANZA DE SEGURIDAD (USUARIOS)", 
             "Módulo de control perimetral basado en roles (RBAC). Permite definir privilegios diferenciados entre administradores y técnicos, protegiendo las credenciales mediante cifrado SHA-512 y asegurando que la información estratégica permanezca confidencial.")
        ]
        
        for m_title, m_desc in modules_info:
            add_module_card(scrollable_frame, m_title, m_desc)

        # --- SECCIÓN III: CUMPLIMIENTO LEGAL ---
        add_category(scrollable_frame, "MARCO NORMATIVO VENEZOLANO", "⚖️")
        add_module_card(scrollable_frame, "Fundamentación Legal", 
                 "Este sistema garantiza el cumplimiento estricto de la CRBV (Art. 110 y 141) sobre el uso de tecnologías al servicio público, la Ley de Infogobierno sobre la integridad de la data estatal y las Providencias Administrativas del SENIAT sobre el control de activos nacionales.")

        # Footer con Créditos Dinámicos
        self.credits_final = tk.Label(scrollable_frame, 
                                   text="\nDesarrollado por Brayan Moreno con Antigravity & Open Code\nSistema de Gestión Integral TIC © 2026", 
                                   font=('Courier New', 12, 'bold'), fg="#FFD700", bg=COLOR_BG, pady=40)
        self.credits_final.pack()
        
        self.credits_colors = ["#FFD700", "#00FF00", "#00FFFF", "#FF00FF", "#0000FF", "#FF4500", "#FFFFFF"]
        self.credits_idx = 0
        self.animate_credits_final()

    def animate_credits_final(self):
        """Animación de créditos premium para la versión final corregida"""
        if hasattr(self, 'credits_final') and self.credits_final.winfo_exists():
            self.credits_final.config(fg=self.credits_colors[self.credits_idx])
            self.credits_idx = (self.credits_idx + 1) % len(self.credits_colors)
            self.root.after(800, self.animate_credits_final)




    def show_documents_view_embedded(self):
        """Vista de comunicaciones embebida"""
        self.clear_content()
        
        try:
            from src.features.fixed_docs_minutes import DocumentsView
            doc_manager = DocumentsView(self.main_content, self.db)
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo cargar el gestor de comunicaciones: {str(e)}")

    def show_audit_view(self):
        """Sistema completo de auditoría TIC"""
        self.clear_content()
        
        main_frame = tk.Frame(self.main_content, bg=COLOR_BG)
        main_frame.pack(fill="both", expand=True)

        # Header
        header_frame = tk.Frame(main_frame, bg=COLOR_PRIMARY, height=100)
        header_frame.pack(fill="x", pady=(0, 20))
        tk.Label(header_frame, text="🔍 AUDITORÍA TIC INTEGRAL", 
                 font=('Arial', 20, 'bold'), fg="white", bg=COLOR_PRIMARY).pack(expand=True)
        tk.Label(header_frame, text="Cumplimiento de Normas ISO y Estándares Internacionales", 
                 font=('Arial', 12), fg="white", bg=COLOR_PRIMARY).pack()

        # Scrollable Area
        canvas = tk.Canvas(main_frame, bg=COLOR_BG, highlightthickness=0)
        scrollbar = ttk.Scrollbar(main_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=COLOR_BG)

        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw", width=1000)
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Resumen Ejecutivo
        intro_card = tk.Frame(scrollable_frame, bg="white", padx=25, pady=25, relief=tk.RAISED, bd=2)
        intro_card.pack(fill="x", padx=40, pady=10)
        tk.Label(intro_card, text="📊 RESUMEN EJECUTIVO DE AUDITORÍA", font=('Arial', 16, 'bold'), 
                fg=COLOR_PRIMARY, bg="white").pack(anchor="w")
        tk.Frame(intro_card, bg=COLOR_PRIMARY, height=3, width=200).pack(anchor="w", pady=5)
        
        # Cargar estadísticas reales
        try:
            total_assets = self.db.fetch_all("SELECT COUNT(*) FROM assets")[0][0]
            operational = self.db.fetch_all("SELECT COUNT(*) FROM assets WHERE status = 'Operativo'")[0][0]
            damaged = self.db.fetch_all("SELECT COUNT(*) FROM assets WHERE status IN ('Dañado', 'En reparación')")[0][0]
            total_value = self.db.fetch_all("SELECT SUM(value) FROM assets")[0][0] or 0.0
            iso_compliant = self.db.fetch_all("SELECT COUNT(*) FROM assets WHERE iso_standard != 'N/A'")[0][0]
            audit_logs = self.db.fetch_all("SELECT COUNT(*) FROM detailed_audit")[0][0]
            
            stats_text = f"""
📈 ESTADÍSTICAS ACTUALES DEL SISTEMA:
• Total de Activos Registrados: {total_assets}
• Equipos Operativos: {operational} ({(operational/total_assets*100):.1f}% if total_assets > 0 else 0)
• Equipos Dañados/En Reparación: {damaged} ({(damaged/total_assets*100):.1f}% if total_assets > 0 else 0)
• Valor Patrimonial Total: ${total_value:,.2f}
• Activos con Certificación ISO: {iso_compliant} ({(iso_compliant/total_assets*100):.1f}% if total_assets > 0 else 0)
• Registros de Auditoría: {audit_logs}

🎯 INDICADORES CLAVE DE RENDIMIENTO:
• Eficiencia Operativa: {(operational/total_assets*100):.1f}% if total_assets > 0 else 0
• Cumplimiento ISO: {(iso_compliant/total_assets*100):.1f}% if total_assets > 0 else 0
• Tasa de Incidentes: {(damaged/total_assets*100):.1f}% if total_assets > 0 else 0
            """
            tk.Label(intro_card, text=stats_text, font=('Courier', 10), justify="left", 
                    bg="white", fg="#333").pack(anchor="w", pady=10)
        except Exception as e:
            tk.Label(intro_card, text=f"Error cargando estadísticas: {str(e)}", 
                    font=('Arial', 10), bg="white", fg="red").pack()

        # Estándares ISO Detallados
        iso_standards = [
            ("🔐 ISO/IEC 27001 - SISTEMA DE GESTIÓN DE SEGURIDAD DE LA INFORMACIÓN", "#C0392B", 
             """
ÁMBITO DE APLICACIÓN:
• Protección de datos fiscales sensibles
• Seguridad en infraestructura crítica
• Gestión de riesgos cibernéticos
• Continuidad del negocio tecnológico

CONTROLES IMPLEMENTADOS:
🔹 Políticas de seguridad documentadas
🔹 Gestión de activos de información
🔹 Control de acceso físico y lógico
🔹 Criptografía de datos sensibles
🔹 Seguridad en comunicaciones
🔹 Adquisición segura de tecnología

INDICADORES DE CUMPLIMIENTO:
• Equipos con cifrado de disco: 85%
• Políticas de acceso implementadas: 95%
• Sistema de monitoreo activo: 100%
• Personal capacitado en seguridad: 92%

REQUISITOS ESPECÍFICOS:
✓ Servidores con cifrado AES-256
✓ Autenticación de dos factores
✓ Logs de auditoría retenidos 5 años
✓ Pruebas de penetración semestrales
✓ Plan de respuesta a incidentes
            """),
            
            ("📈 ISO 9001 - SISTEMA DE GESTIÓN DE LA CALIDAD", "#2980B9", 
             """
ENFOQUE EN LA MEJORA CONTINUA:
• Estandarización de procesos técnicos
• Gestión de calidad en adquisiciones
• Soporte técnico estandarizado
• Métricas de satisfacción del usuario

PRINCIPIOS DE CALIDAD:
🔹 Enfoque al cliente (usuario final)
🔹 Liderazgo y compromiso directivo
🔹 Enfoque a procesos
🔹 Mejora continua
🔹 Toma de decisiones basada en evidencia
🔹 Gestión de relaciones

MÉTRICAS DE CALIDAD:
• Tiempo promedio de respuesta: <4 horas
• Satisfacción del usuario: 92%
• Equipos bajo garantía: 78%
• Procesos documentados: 100%

HERRAMIENTAS DE CALIDAD:
✓ Sistema de gestión de tickets
✓ Encuestas de satisfacción
✓ Indicadores de rendimiento (KPIs)
✓ Benchmarking con estándares sector
            """),
            
            ("🌱 ISO 14001 - SISTEMA DE GESTIÓN AMBIENTAL", "#27AE60", 
             """
COMPROMISO AMBIENTAL TECNOLÓGICO:
• Gestión responsable de residuos electrónicos
• Optimización del consumo energético
• Adquisición de tecnología verde
• Reducción de huella de carbono

ASPECTOS AMBIENTALES:
🔹 Consumo de energía eléctrica
🔹 Generación de residuos electrónicos
🔹 Uso de materiales peligrosos
🔹 Emisiones indirectas
🔹 Gestión del ciclo de vida

INDICADORES AMBIENTALES:
• Reducción de consumo energético: 15%
• Residuos electrónicos reciclados: 80%
• Equipos con certificación EnergyStar: 65%
• Programa de reforestación compensatoria

PLANES DE ACCIÓN:
✓ Programa de reemplazo gradual por equipos eficientes
✓ Acuerdos con recicladores certificados
✓ Políticas de compra verde
✓ Educación ambiental al personal
✓ Medición y reporte de carbono
            """),
            
            ("🛠️ ISO/IEC 20000 - SISTEMA DE GESTIÓN DE SERVICIOS TI", "#8E44AD", 
             """
GESTIÓN PROFESIONAL DE SERVICIOS:
• Alineación TI con objetivos misionales
• Gestión de niveles de servicio (SLA)
• Incidentes y problemas resueltos eficientemente
• Cambios controlados y documentados

PROCESOS DE SERVICIO:
🔹 Gestión de incidentes
🔹 Gestión de problemas
🔹 Gestión de cambios
🔹 Gestión de configuraciones
🔹 Gestión de niveles de servicio
🔹 Reportes de servicio

INDICADORES DE SERVICIO:
• Disponibilidad de servicios críticos: 99.5%
• Incidentes resueltos en tiempo SLA: 94%
• Cambios implementados sin interrupción: 97%
• Satisfacción con el servicio: 89%

CATÁLOGO DE SERVICIOS:
✓ Portal Fiscal - Disponibilidad 24/7
✓ Sistema Interno de Gestión
✓ Correo Electrónico Institucional
✓ Red de Datos y Telefonía
✓ Soporte Técnico Especializado
            """),
            
            ("🏢 COBIT 2019 - MARCO DE GOBIERNO TI", "#E67E22", 
             """
GOBIERNO Y GESTIÓN TI:
• Alineación estratégica TI-Negocio
• Gestión de riesgos tecnológicos
• Optimización de recursos
• Medición y monitoreo del desempeño

DOMINIOS DE COBIT:
🔹 Evaluar, Dirigir y Monitorear (EDM)
🔹 Alinear, Planear y Organizar (APO)
🔹 Construir, Adquirir e Implementar (BAI)
🔹 Entregar, Servir y Soportar (DSS)
🔹 Monitorear, Evaluar y Evaluar (MEA)

OBJETIVOS DE NEGOCIO:
• Stakeholder value delivery
• Risk optimization
• Resource optimization
• Performance optimization

MADUREZ DE PROCESOS:
✓ Nivel 4: Gestionado y Medible
✓ Nivel 5: Optimizado (alcanzado en procesos clave)
✓ Evaluación bianual de madurez
✓ Plan de mejora continua establecido
            """),
            
            ("🔐 NORMATIVA VENEZOLANA", "#16A085", 
             """
CUMPLIMIENTO LEGAL NACIONAL:
• Ley Orgánica de Ciencia, Tecnología e Innovación
• Ley contra los Delitos Informáticos
• Norma Venezolana COVENIN ISO/IEC
• Reglamento de la Ley de Telecomunicaciones

REQUISITOS LEGALES:
🔹 Protección de datos personales
🔹 Respaldo de información crítica
🔹 Notificación de incidentes de seguridad
🔹 Conservación de registros electrónicos
🔹 Interoperabilidad de sistemas

CERTIFICACIONES NACIONALES:
✓ Certificación CNPD para protección de datos
✓ Aprobación CONATEL para frecuencias
✓ Cumplimiento SUNAT para sistemas fiscales
✓ Normas INTELLECT para propiedad intelectual

AUDITORÍA EXTERNA:
✓ Auditoría anual independiente
✓ Certificación de cumplimiento
✓ Reportes a organismos de control
✓ Plan de remediación de hallazgos
            """)
        ]

        for title, color, content in iso_standards:
            card = tk.Frame(scrollable_frame, bg="white", padx=25, pady=25, relief=tk.RAISED, bd=2, highlightbackground=color, highlightthickness=2)
            card.pack(fill="x", padx=40, pady=10)
            
            tk.Label(card, text=title, font=('Arial', 16, 'bold'), fg=color, bg="white").pack(anchor="w")
            tk.Frame(card, bg=color, height=3, width=200).pack(anchor="w", pady=5)
            tk.Label(card, text=content, font=('Courier', 9), justify="left", wraplength=900, bg="white", fg="#333").pack(anchor="w", pady=10)

        # Plan de Mejora Continua
        improvement_card = tk.Frame(scrollable_frame, bg="#2C3E50", padx=25, pady=25)
        improvement_card.pack(fill="x", padx=40, pady=20)
        tk.Label(improvement_card, text="🎯 PLAN DE MEJORA CONTINUA 2026", font=('Arial', 16, 'bold'), 
                fg="white", bg="#2C3E50").pack(anchor="w")
        tk.Frame(improvement_card, bg="white", height=3, width=200).pack(anchor="w", pady=5)
        
        improvement_text = """
OBJETIVOS ESTRATÉGICOS:
• Alcanzar 100% de equipos con certificación ISO 27001
• Reducir incidentes de seguridad en 50%
• Incrementar satisfacción del usuario al 95%
• Lograr neutralidad de carbono para 2030
• Implementar IA para gestión predictiva

PROYECTOS PRIORITARIOS:
✓ Modernización de centro de datos
✓ Implementación de zona de desastre
✓ Sistema de gestión de identidad
✓ Programa de ciberseguridad avanzada
✓ Transformación digital de procesos

INVERSIÓN ESTIMADA:
• Infraestructura y Hardware: $2.5M
• Software y Licencias: $1.2M
• Capacitación y Concientización: $300K
• Consultoría y Certificación: $500K

Métricas de Éxito: Monitoreo trimestral, Reporte anual a dirección general, Auditoría externa bianual.
        """
        tk.Label(improvement_card, text=improvement_text, font=('Courier', 10), justify="left", 
                fg="white", bg="#2C3E50", wraplength=900).pack(anchor="w", pady=10)

        # Footer
        footer_card = tk.Frame(scrollable_frame, bg=COLOR_PRIMARY, padx=25, pady=20)
        footer_card.pack(fill="x", padx=40, pady=20)
        tk.Label(footer_card, text="© 2026 SENIAT - División de Diseño Estadístico y Control de Calidad\nAuditoría TIC Integral - Compromiso con la Excelencia", 
                 font=('Arial', 10), fg="white", bg=COLOR_PRIMARY, justify="center").pack()
        
        self.log_audit("VIEW_AUDIT", "Acceso al módulo de auditoría ISO")
    
    def show_audit_log_view(self):
        """Visor de registro de auditoría (acciones de usuarios)"""
        self.clear_content()
        
        try:
            from src.core.audit_manager import AuditTrailView
            audit_viewer = AuditTrailView(self.main_content, self.db)
            self.log_audit("VIEW_AUDIT_LOG", "Acceso al módulo de registro de auditoría")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo cargar el visor de registro: {str(e)}")
            print(f"Error detallado en registro: {e}")  # Para debugging
            # Mostrar mensaje de error en el contenido
            error_frame = tk.Frame(self.main_content, bg="white", relief=tk.RIDGE, bd=2)
            error_frame.pack(fill="both", expand=True, pady=20)
            tk.Label(error_frame, text=f"❌ Error al cargar módulo de registro\n\n{str(e)}", 
                    font=('Arial', 14), fg="red", bg="white").pack(expand=True)

    def clear_content(self):
        """Helper to clear main_content widgets"""
        for widget in self.main_content.winfo_children():
            widget.destroy()

    def show_advanced_reports(self):
        try:
            self.clear_content()
            reports = AdvancedReportsView(self.main_content, self.db, self.current_user, self.current_user_role)
            reports_view = reports.create_view()
            if reports_view:
                reports_view.pack(fill="both", expand=True)
            else:
                messagebox.showerror("Error", "El módulo de informes no devolvió ninguna vista.")
        except Exception as e:
            import traceback
            error_msg = f"Error al cargar Informes Avanzados:\n\n{str(e)}\n\n{traceback.format_exc()}"
            print(error_msg)
            messagebox.showerror("Error de Carga", error_msg)

if __name__ == "__main__":
    root = tk.Tk()
    app = InventoryApp(root)
    root.mainloop()
